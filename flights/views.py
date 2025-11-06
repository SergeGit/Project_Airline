from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404, HttpResponseForbidden
from .models import Flight, Booking, Passenger
from .forms import CustomUserCreationForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.utils import timezone


def index(request):
    """
    Display a list of all flights ordered by departure time.
    """
    # Query all flights, ordered by departure time (soonest first)
    flights = Flight.objects.all().order_by('departure_time')

    # Use select_related to optimize database queries
    # This prevents N+1 queries when accessing origin/destination in templates
    flights = flights.select_related('origin', 'destination')

    # Pass flights to the template
    context = {
        'flights': flights,
    }

    return render(request, 'flights/index.html', context)


def flight_detail(request, flight_id):
    """
    Display detailed information about a specific flight,
    including the list of passengers booked on that flight.

    Args:
        flight_id: The ID of the flight to display

    Returns:
        Rendered flight detail page with flight info and passenger list

    Raises:
        Http404: If the flight with the given ID does not exist
    """
    # Get the flight or return 404 if it doesn't exist
    flight = get_object_or_404(Flight, pk=flight_id)

    # Use select_related to optimize foreign key queries
    flight = Flight.objects.select_related('origin', 'destination').get(pk=flight_id)

    # Get all bookings for this flight with passenger information
    # Use select_related to avoid N+1 queries when accessing passenger data
    passengers = Booking.objects.filter(flight=flight).select_related('passenger').order_by('seat_number')

    # Prepare context data for the template
    context = {
        'flight': flight,
        'passengers': passengers,  # This is actually a queryset of Booking objects
    }

    return render(request, 'flights/flight_detail.html', context)


def register(request):
    """
    User registration view.
    - Handles user registration using a custom form to include first/last name and email.
    - On successful registration, logs the user in and redirects to the flights index.
    - If the form is invalid, it re-renders the registration page with error messages.
    """
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful.")
            return redirect('index')
        else:
            messages.error(request, "Unsuccessful registration. Please correct the errors below.")
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'flights/register.html', {'form': form})


def login_view(request):
    """
    User login view.
    - Handles user authentication using Django's AuthenticationForm.
    - On successful login, redirects to the previous page or the flights index.
    - If the form is invalid, it re-renders the login page with an error message.
    """
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f"You are now logged in as {username}.")
                return redirect('index')
            else:
                messages.error(request,"Invalid username or password.")
        else:
            messages.error(request,"Invalid username or password.")
    form = AuthenticationForm()
    return render(request, "flights/login.html", {"form":form})


def logout_view(request):
    """
    User logout view.
    - Logs the user out and redirects to the flights index page with a message.
    """
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('index')

@login_required
def my_flights(request):
    """
    Display all flight bookings for the currently logged-in user.
    - Separates bookings into upcoming and past flights.
    """
    try:
        passenger = request.user.passenger_profile
    except Passenger.DoesNotExist:
        passenger = None

    if passenger:
        now = timezone.now()
        bookings = Booking.objects.filter(passenger=passenger).select_related(
            'flight', 'flight__origin', 'flight__destination'
        ).order_by('flight__departure_time')
        upcoming_flights = bookings.filter(flight__departure_time__gte=now)
        past_flights = bookings.filter(flight__departure_time__lt=now)
    else:
        upcoming_flights = Booking.objects.none()
        past_flights = Booking.objects.none()

    context = {
        'upcoming_flights': upcoming_flights,
        'past_flights': past_flights,
    }
    return render(request, 'flights/my_flights.html', context)

@login_required
def book_flight(request, flight_id):
    """
    Handle flight booking for a logged-in user.
    - POST only.
    - Finds or creates a Passenger record for the user.
    - Checks for seat availability and duplicate bookings.
    - Creates a new Booking and redirects to flight detail page.
    """
    if request.method != 'POST':
        return HttpResponseForbidden()

    flight = get_object_or_404(Flight, pk=flight_id)

    if flight.is_full():
        messages.error(request, "This flight is fully booked.")
        return redirect('flight_detail', flight_id=flight.id)

    try:
        passenger = request.user.passenger_profile
    except Passenger.DoesNotExist:
        passenger = None

    if not passenger:
        try:
            unlinked_passenger = Passenger.objects.filter(email=request.user.email, user__isnull=True).first()
            if unlinked_passenger:
                passenger = unlinked_passenger
                passenger.user = request.user
                passenger.first_name = request.user.first_name or passenger.first_name
                passenger.last_name = request.user.last_name or passenger.last_name
                passenger.save()
            else:
                passenger = Passenger.objects.create(
                    user=request.user,
                    first_name=request.user.first_name or "",
                    last_name=request.user.last_name or "",
                    email=request.user.email
                )
        except IntegrityError:
            messages.error(request, "A passenger profile with this email already exists and is linked to another user.")
            return redirect('flight_detail', flight_id=flight.id)

    if Booking.objects.filter(flight=flight, passenger=passenger).exists():
        messages.warning(request, "You are already booked on this flight.")
        return redirect('flight_detail', flight_id=flight.id)

    try:
        Booking.objects.create(flight=flight, passenger=passenger)
        messages.success(request, "You have successfully booked your flight.")
    except IntegrityError:
        messages.warning(request, "You are already booked on this flight.")
    except Exception as e:
        messages.error(request, f"An error occurred while booking: {e}")

    return redirect('flight_detail', flight_id=flight.id)

@login_required
def unbook_flight(request, flight_id):
    """
    Handle flight cancellation for a logged-in user.
    - POST only.
    - Verifies that the booking exists and belongs to the user.
    - Deletes the booking and redirects to the flight detail page.
    """
    if request.method != 'POST':
        return HttpResponseForbidden()

    flight = get_object_or_404(Flight, pk=flight_id)
    
    try:
        passenger = Passenger.objects.get(user=request.user)
    except Passenger.DoesNotExist:
        messages.error(request, "No passenger profile found for your account.")
        return redirect('flight_detail', flight_id=flight.id)

    try:
        booking = Booking.objects.get(flight=flight, passenger=passenger)
        booking.delete()
        messages.success(request, "Your booking has been successfully cancelled.")
    except Booking.DoesNotExist:
        messages.error(request, "You do not have a booking for this flight.")
    except Exception as e:
        messages.error(request, f"An error occurred during cancellation: {e}")

    return redirect('flight_detail', flight_id=flight.id)
