from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.utils import timezone
from django.contrib.auth.models import User


class Airport(models.Model):
    """
    Represents an airport with a unique IATA code.
    """
    code = models.CharField(
        max_length=3,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^[A-Z]{3}$',
                message='Airport code must be exactly 3 uppercase letters (IATA format)',
                code='invalid_airport_code'
            )
        ],
        help_text='3-letter IATA airport code (e.g., JFK, LAX, ORD)'
    )
    city = models.CharField(
        max_length=64,
        help_text='City where the airport is located'
    )
    name = models.CharField(
        max_length=128,
        help_text='Full name of the airport'
    )

    class Meta:
        ordering = ['code']
        verbose_name = 'Airport'
        verbose_name_plural = 'Airports'

    def __str__(self):
        return f"{self.code} - {self.city}"


class Flight(models.Model):
    """
    Represents a flight between two airports with scheduling and capacity information.
    """
    origin = models.ForeignKey(
        Airport,
        on_delete=models.CASCADE,
        related_name='departures',
        help_text='Departure airport'
    )
    destination = models.ForeignKey(
        Airport,
        on_delete=models.CASCADE,
        related_name='arrivals',
        help_text='Arrival airport'
    )
    duration = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text='Flight duration in minutes'
    )
    departure_time = models.DateTimeField(
        help_text='Scheduled departure date and time'
    )
    arrival_time = models.DateTimeField(
        help_text='Scheduled arrival date and time'
    )
    seat_capacity = models.IntegerField(
        validators=[MinValueValidator(1)],
        default=100,
        help_text='Total number of seats available on this flight'
    )
    passengers = models.ManyToManyField(
        'Passenger',
        through='Booking',
        related_name='flights',
        blank=True
    )

    class Meta:
        ordering = ['departure_time']
        verbose_name = 'Flight'
        verbose_name_plural = 'Flights'

    def clean(self):
        """
        Model-level validation to ensure data integrity.
        """
        # Prevent origin and destination from being the same
        if self.origin == self.destination:
            raise ValidationError({
                'destination': 'Destination airport cannot be the same as origin airport.'
            })

        # Ensure departure time is before arrival time
        if self.departure_time and self.arrival_time:
            if self.departure_time >= self.arrival_time:
                raise ValidationError({
                    'arrival_time': 'Arrival time must be after departure time.'
                })

        # Validate that duration makes sense with departure/arrival times
        if self.departure_time and self.arrival_time and self.duration:
            calculated_duration = (self.arrival_time - self.departure_time).total_seconds() / 60
            if abs(calculated_duration - self.duration) > 1:  # Allow 1 minute tolerance for rounding
                raise ValidationError({
                    'duration': f'Duration ({self.duration} min) does not match the time difference between departure and arrival ({int(calculated_duration)} min).'
                })

    def save(self, *args, **kwargs):
        """
        Override save to ensure clean() is called.
        """
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Flight {self.id}: {self.origin.code} → {self.destination.code} on {self.departure_time.strftime('%Y-%m-%d %H:%M')}"

    def available_seats(self):
        """
        Calculate the number of available seats on this flight.
        """
        booked_count = self.bookings.count()
        return self.seat_capacity - booked_count

    def is_full(self):
        """
        Check if the flight is at capacity.
        """
        return self.available_seats() <= 0

    def is_past(self):
        """
        Check if the flight has already departed.
        """
        return self.departure_time < timezone.now()

    def duration_display(self):
        """
        Return duration in human-readable format.

        Returns:
            String in format "Xh Ym" or just "Ym" if less than an hour

        Examples:
            360 minutes -> "6h 0m"
            195 minutes -> "3h 15m"
            45 minutes -> "45m"
        """
        hours = self.duration // 60
        mins = self.duration % 60

        if hours > 0:
            return f"{hours}h {mins}m"
        else:
            return f"{mins}m"

class Passenger(models.Model):
    """
    Represents a passenger who can book flights.
    Now linked to a user account.
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='passenger_profile'
    )
    first_name = models.CharField(
        max_length=64,
        help_text='Passenger first name'
    )
    last_name = models.CharField(
        max_length=64,
        help_text='Passenger last name'
    )
    email = models.EmailField(
        unique=True,
        help_text='Passenger email address'
    )

    class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = 'Passenger'
        verbose_name_plural = 'Passengers'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    def full_name(self):
        """
        Return the passenger's full name.
        """
        return f"{self.first_name} {self.last_name}"


class Booking(models.Model):
    """
    Through model representing a passenger's booking on a specific flight.
    Enforces unique constraint to prevent duplicate bookings.
    """
    flight = models.ForeignKey(
        Flight,
        on_delete=models.CASCADE,
        related_name='bookings',
        help_text='The flight being booked'
    )
    passenger = models.ForeignKey(
        Passenger,
        on_delete=models.CASCADE,
        related_name='bookings',
        help_text='The passenger making the booking'
    )
    seat_number = models.CharField(
        max_length=4,
        blank=True,
        null=True,
        help_text='Assigned seat number (e.g., 12A, 5C)'
    )
    booked_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when the booking was created'
    )

    class Meta:
        ordering = ['flight', 'seat_number']
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        # Enforce unique constraint: one passenger cannot book the same flight twice
        constraints = [
            models.UniqueConstraint(
                fields=['flight', 'passenger'],
                name='unique_flight_passenger'
            )
        ]

    def clean(self):
        """
        Model-level validation for bookings.
        """
        # Check if flight is at capacity
        if self.flight.is_full() and not self.pk:  # Only check for new bookings
            raise ValidationError({
                'flight': f'Flight {self.flight} is fully booked.'
            })

        # Check if flight has already departed
        if self.flight.is_past():
            raise ValidationError({
                'flight': 'Cannot book a flight that has already departed.'
            })

        # Validate seat number format if provided
        if self.seat_number:
            import re
            if not re.match(r'^\d{1,2}[A-F]$', self.seat_number):
                raise ValidationError({
                    'seat_number': 'Seat number must be in format: 1-99 followed by A-F (e.g., 12A, 5C)'
                })

    def save(self, *args, **kwargs):
        """
        Override save to ensure clean() is called and to auto-assign seat number.
        """
        # Auto-assign seat number if not provided
        if not self.seat_number:
            self.seat_number = self._generate_seat_number()

        self.full_clean()
        super().save(*args, **kwargs)

    def _generate_seat_number(self):
        """
        Generate the next available seat number for this flight.
        """
        existing_bookings = self.flight.bookings.count()
        row = (existing_bookings // 6) + 1  # 6 seats per row (A-F)
        seat_letter = chr(65 + (existing_bookings % 6))  # A=65 in ASCII
        return f"{row}{seat_letter}"

    def __str__(self):
        seat_info = f" (Seat {self.seat_number})" if self.seat_number else ""
        return f"{self.passenger.full_name()} on {self.flight.origin.code}→{self.flight.destination.code}{seat_info}"