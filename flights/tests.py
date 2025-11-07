from django.test import TestCase, Client
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from .models import Airport, Flight, Passenger, Booking
from django.contrib.auth.models import User
from datetime import timedelta
from django.utils import timezone
from django.urls import reverse
from .forms import CustomUserCreationForm


class AirportModelTests(TestCase):

    def test_airport_creation(self):
        """ Test that an airport can be created with valid data. """
        airport = Airport.objects.create(code="JFK", city="New York", name="John F. Kennedy International Airport")
        self.assertEqual(airport.code, "JFK")
        self.assertEqual(airport.city, "New York")
        self.assertEqual(str(airport), "JFK - New York")

    def test_airport_code_uniqueness(self):
        """ Test that airport codes are unique. """
        Airport.objects.create(code="LHR", city="London", name="Heathrow Airport")
        with self.assertRaises(IntegrityError):
            Airport.objects.create(code="LHR", city="London", name="Another London Airport")


class FlightModelTests(TestCase):

    def setUp(self):
        """ Set up initial data for flight tests. """
        self.jfk = Airport.objects.create(code="JFK", city="New York", name="John F. Kennedy International Airport")
        self.lhr = Airport.objects.create(code="LHR", city="London", name="Heathrow Airport")
        self.now = timezone.now()

    def test_flight_creation(self):
        """ Test that a flight can be created with valid data. """
        flight = Flight.objects.create(
            origin=self.jfk,
            destination=self.lhr,
            duration=420,
            departure_time=self.now + timedelta(hours=1),
            arrival_time=self.now + timedelta(hours=8)
        )
        self.assertEqual(flight.origin, self.jfk)
        self.assertEqual(flight.destination, self.lhr)
        self.assertEqual(flight.duration, 420)

    def test_flight_invalid_destination(self):
        """ Test that a flight cannot have the same origin and destination. """
        with self.assertRaises(ValidationError):
            Flight.objects.create(
                origin=self.jfk,
                destination=self.jfk,
                duration=120,
                departure_time=self.now + timedelta(hours=1),
                arrival_time=self.now + timedelta(hours=3)
            )


class BookingModelTests(TestCase):

    def setUp(self):
        """ Set up data for booking tests. """
        self.now = timezone.now()
        self.jfk = Airport.objects.create(code="JFK", city="New York", name="JFK Airport")
        self.lhr = Airport.objects.create(code="LHR", city="London", name="Heathrow")
        self.flight = Flight.objects.create(
            origin=self.jfk,
            destination=self.lhr,
            duration=420,
            departure_time=self.now + timedelta(days=1),
            arrival_time=self.now + timedelta(days=1, hours=7),
            seat_capacity=2
        )
        self.passenger = Passenger.objects.create(first_name="John", last_name="Doe", email="johndoe@example.com")

    def test_booking_creation(self):
        """ Test that a booking can be created. """
        booking = Booking.objects.create(flight=self.flight, passenger=self.passenger)
        self.assertEqual(booking.flight, self.flight)
        self.assertEqual(booking.passenger, self.passenger)

    def test_duplicate_booking_prevention(self):
        """ Test that a passenger cannot book the same flight twice. """
        Booking.objects.create(flight=self.flight, passenger=self.passenger)
        with self.assertRaises(ValidationError):
            booking2 = Booking(flight=self.flight, passenger=self.passenger)
            booking2.full_clean()   # This will raise the ValidationError

    def test_seat_capacity_enforcement(self):
        """ Test that a booking cannot be made on a full flight. """
        passenger2 = Passenger.objects.create(first_name="Jane", last_name="Doe", email="janedoe@example.com")
        passenger3 = Passenger.objects.create(first_name="Peter", last_name="Jones", email="peter@example.com")
        Booking.objects.create(flight=self.flight, passenger=self.passenger)
        Booking.objects.create(flight=self.flight, passenger=passenger2)
        with self.assertRaises(ValidationError):
            Booking.objects.create(flight=self.flight, passenger=passenger3)


class FlightViewTests(TestCase):

    def setUp(self):
        """ Set up data for view tests. """
        self.client = Client()
        self.now = timezone.now()
        self.jfk = Airport.objects.create(code="JFK", city="New York", name="JFK Airport")
        self.lhr = Airport.objects.create(code="LHR", city="London", name="Heathrow")
        self.flight = Flight.objects.create(
            origin=self.jfk,
            destination=self.lhr,
            duration=420,
            departure_time=self.now + timedelta(days=1),
            arrival_time=self.now + timedelta(days=1, hours=7)
        )
        self.user = User.objects.create_user(username='testuser', password='password123')

    def test_index_view(self):
        """ Test that the flight list view returns a 200 status code. """
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

    def test_flight_detail_view_valid(self):
        """ Test that the flight detail view returns a 200 for a valid flight. """
        response = self.client.get(reverse('flight_detail', args=[self.flight.id]))
        self.assertEqual(response.status_code, 200)

    def test_flight_detail_view_invalid(self):
        """ Test that the flight detail view returns a 404 for an invalid flight. """
        response = self.client.get(reverse('flight_detail', args=[999]))
        self.assertEqual(response.status_code, 404)

    def test_booking_requires_authentication(self):
        """ Test that a user must be logged in to book a flight. """
        response = self.client.post(reverse('book_flight', args=[self.flight.id]))
        self.assertEqual(response.status_code, 302)     # Should redirect to login
        self.assertIn(reverse('login'), response.url)

    def test_unbooking_requires_authentication(self):
        """ Test that a user must be logged in to unbook a flight. """
        response = self.client.post(reverse('unbook_flight', args=[self.flight.id]))
        self.assertEqual(response.status_code, 302)     # Should redirect to login
        self.assertIn(reverse('login'), response.url)


class UserAuthTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.password = 'a-strong-password123'
        self.user = User.objects.create_user(username='testuser', password=self.password)

    def test_registration_form_valid(self):
        """ Test that the registration form is valid with all fields. """
        form = CustomUserCreationForm(data={
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': self.password,
            'password2': self.password
        })
        if not form.is_valid():
            print(form.errors.as_json())
        self.assertTrue(form.is_valid())

    def test_user_registration(self):
        """ Test that a new user can register. """
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': self.password,
            'password2': self.password
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_login_view_success(self):
        """ Test that a user can log in with correct credentials. """
        response = self.client.post(reverse('login'), {'username': 'testuser', 'password': self.password})
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_view_fail(self):
        """ Test that a user cannot log in with incorrect credentials. """
        response = self.client.post(reverse('login'), {'username': 'testuser', 'password': 'wrongpassword'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)


class IntegrationTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.now = timezone.now()
        self.jfk = Airport.objects.create(code="JFK", city="New York", name="JFK Airport")
        self.lhr = Airport.objects.create(code="LHR", city="London", name="Heathrow")
        self.flight = Flight.objects.create(
            origin=self.jfk,
            destination=self.lhr,
            duration=420,
            departure_time=self.now + timedelta(days=1),
            arrival_time=self.now + timedelta(days=1, hours=7)
        )

    def test_full_user_workflow(self):
        """ Test the full user workflow: register, login, book, view, and cancel. """
        # 1. Register a new user
        username = 'workflowuser'
        password = 'a-strong-password123'
        self.client.post(reverse('register'), {
            'username': username,
            'first_name': 'Workflow',
            'last_name': 'User',
            'email': 'workflow@example.com',
            'password1': password,
            'password2': password
        })

        # 2. Login
        self.client.login(username=username, password=password)

        # 3. Book a flight
        self.client.post(reverse('book_flight', args=[self.flight.id]))

        # 4. View My Flights page
        response = self.client.get(reverse('my_flights'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.flight.origin.code)

        # 5. Cancel the booking
        self.client.post(reverse('unbook_flight', args=[self.flight.id]))
        response = self.client.get(reverse('my_flights'))
        self.assertNotContains(response, self.flight.origin.code)
