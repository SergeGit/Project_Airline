from django.contrib import admin
from .models import Airport, Flight, Passenger, Booking


@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    """
    Customized admin interface for Airport model.
    """
    list_display = ('code', 'city', 'name')
    search_fields = ('code', 'city', 'name')
    ordering = ('code',)
    list_per_page = 25


class BookingInline(admin.TabularInline):
    """
    Inline admin interface for managing bookings directly from Flight detail page.
    Allows admins to add/remove passengers from a flight.
    """
    model = Booking
    extra = 1  # Number of empty forms to display
    fields = ('passenger', 'seat_number', 'booked_at')
    readonly_fields = ('booked_at',)
    autocomplete_fields = ['passenger']  # Enables search for passengers


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    """
    Customized admin interface for Flight model.
    Includes inline booking management and filtering options.
    """
    list_display = (
        'id',
        'origin',
        'destination',
        'departure_time',
        'arrival_time',
        'duration_display',
        'seat_capacity',
        'available_seats_display',
        'is_full_display'
    )
    list_filter = (
        'origin',
        'destination',
        'departure_time',
    )
    search_fields = (
        'origin__code',
        'origin__city',
        'destination__code',
        'destination__city'
    )
    ordering = ('departure_time',)
    date_hierarchy = 'departure_time'
    list_per_page = 20

    # Fields to display in the detail/edit form
    fieldsets = (
        ('Route Information', {
            'fields': ('origin', 'destination')
        }),
        ('Schedule', {
            'fields': ('departure_time', 'arrival_time', 'duration')
        }),
        ('Capacity', {
            'fields': ('seat_capacity',)
        }),
    )

    # Inline bookings
    inlines = [BookingInline]

    # Enable autocomplete for foreign keys
    autocomplete_fields = ['origin', 'destination']

    def duration_display(self, obj):
        """
        Display duration in hours and minutes format.
        """
        hours = obj.duration // 60
        minutes = obj.duration % 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"

    duration_display.short_description = 'Duration'

    def available_seats_display(self, obj):
        """
        Display available seats with color coding.
        """
        available = obj.available_seats()
        if available == 0:
            return f"🔴 {available}/{obj.seat_capacity}"
        elif available < obj.seat_capacity * 0.2:  # Less than 20% available
            return f"🟡 {available}/{obj.seat_capacity}"
        else:
            return f"🟢 {available}/{obj.seat_capacity}"

    available_seats_display.short_description = 'Available Seats'

    def is_full_display(self, obj):
        """
        Display a boolean indicator if flight is full.
        """
        return obj.is_full()

    is_full_display.short_description = 'Full?'
    is_full_display.boolean = True


@admin.register(Passenger)
class PassengerAdmin(admin.ModelAdmin):
    """
    Customized admin interface for Passenger model.
    """
    list_display = ('last_name', 'first_name', 'email', 'booking_count')
    search_fields = ('first_name', 'last_name', 'email')
    ordering = ('last_name', 'first_name')
    list_per_page = 25

    # Fields to display in the detail/edit form
    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name')
        }),
        ('Contact', {
            'fields': ('email',)
        }),
    )

    def booking_count(self, obj):
        """
        Display the total number of bookings for this passenger.
        """
        count = obj.bookings.count()
        return count

    booking_count.short_description = 'Total Bookings'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """
    Customized admin interface for Booking model.
    """
    list_display = (
        'id',
        'passenger',
        'flight_route',
        'seat_number',
        'booked_at',
        'flight_departure'
    )
    list_filter = (
        'flight__origin',
        'flight__destination',
        'booked_at',
        'flight__departure_time'
    )
    search_fields = (
        'passenger__first_name',
        'passenger__last_name',
        'passenger__email',
        'seat_number'
    )
    ordering = ('-booked_at',)
    date_hierarchy = 'booked_at'
    list_per_page = 25

    # Enable autocomplete for foreign keys
    autocomplete_fields = ['flight', 'passenger']

    # Fields to display in the detail/edit form
    fieldsets = (
        ('Booking Details', {
            'fields': ('flight', 'passenger')
        }),
        ('Seat Assignment', {
            'fields': ('seat_number',)
        }),
        ('Metadata', {
            'fields': ('booked_at',),
            'classes': ('collapse',)  # This section is collapsed by default
        }),
    )

    readonly_fields = ('booked_at',)

    def flight_route(self, obj):
        """
        Display the flight route in a readable format.
        """
        return f"{obj.flight.origin.code} → {obj.flight.destination.code}"

    flight_route.short_description = 'Route'

    def flight_departure(self, obj):
        """
        Display the flight's departure time.
        """
        return obj.flight.departure_time.strftime('%Y-%m-%d %H:%M')

    flight_departure.short_description = 'Departure'
