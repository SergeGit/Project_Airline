from django.shortcuts import render, get_object_or_404, redirect
from django.http import Http404, HttpResponseForbidden
from .models import Flight, Booking, Passenger
from .forms import CustomUserCreationForm, FlightSearchForm, PassengerProfileForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.utils import timezone
from django.db.models import Count, Sum, F
from django.db.models.functions import TruncDay
import json


def index(request):
    """
    Display a list of all flights, with optional filtering.
    """
    flights = Flight.objects.select_related('origin', 'destination').order_by('departure_time')
    form = FlightSearchForm(request.GET)

    if form.is_valid():
        origin = form.cleaned_data.get('origin')
        destination = form.cleaned_data.get('destination')
        departure_date = form.cleaned_data.get('departure_date')

        if origin:
            flights = flights.filter(origin=origin)
        if destination:
            flights = flights.filter(destination=destination)
        if departure_date:
            flights = flights.filter(departure_time__date=departure_date)

    context = {
        'flights': flights,
        'form': form
    }
    return render(request, 'flights/index.html', context)


def flight_detail(request, flight_id):
    """
    Display detailed information about a specific flight,
    including a seat selection map.
    """
    flight = get_object_or_404(Flight.objects.select_related('origin', 'destination'), pk=flight_id)
    passengers = flight.bookings.select_related('passenger__user').order_by('seat_number')
    booked_seats = set(flight.bookings.values_list('seat_number', flat=True))

    seat_map = []
    for row_num in range(1, (flight.seat_capacity // 6) + 2):
        row = []
        for i in range(6):
            seat_char = chr(ord('A') + i)
            seat_number = f"{row_num}{seat_char}"
            row.append({
                'number': seat_number,
                'booked': seat_number in booked_seats
            })
        seat_map.append(row)

    context = {
        'flight': flight,
        'passengers': passengers,
        'seat_map': seat_map,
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
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    form = AuthenticationForm()
    return render(request, "flights/login.html", {"form": form})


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
            'flight__origin', 'flight__destination'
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
    seat_number = request.POST.get('seat_number')

    if not seat_number:
        messages.error(request, "You must select a seat.")
        return redirect('flight_detail', flight_id=flight.id)

    if flight.is_full():
        messages.error(request, "This flight is fully booked.")
        return redirect('flight_detail', flight_id=flight.id)

    if Booking.objects.filter(flight=flight, seat_number=seat_number).exists():
        messages.error(request, f"Seat {seat_number} is already booked.")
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
        Booking.objects.create(flight=flight, passenger=passenger, seat_number=seat_number)
        messages.success(request, f"You have successfully booked seat {seat_number} on this flight.")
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


@login_required
def dashboard(request):
    """
    Display a dashboard with booking statistics.
    """
    # Most popular routes
    popular_routes = Flight.objects.annotate(
        booking_count=Count('bookings')
    ).select_related('origin', 'destination').order_by('-booking_count')[:5]

    # Overall flight utilization
    total_capacity = Flight.objects.aggregate(total=Sum('seat_capacity'))['total'] or 0
    total_bookings = Booking.objects.count()
    utilization = (total_bookings / total_capacity) * 100 if total_capacity > 0 else 0

    # Booking trends
    bookings_by_day = Booking.objects.annotate(
        day=TruncDay('booked_at')
    ).values('day').annotate(
        count=Count('id')
    ).order_by('day')

    chart_labels = [b['day'].strftime('%Y-%m-%d') for b in bookings_by_day]
    chart_data = [b['count'] for b in bookings_by_day]

    context = {
        'popular_routes': popular_routes,
        'total_capacity': total_capacity,
        'total_bookings': total_bookings,
        'utilization': utilization,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
    }
    return render(request, 'flights/dashboard.html', context)


@login_required
def profile(request):
    """
    Allow users to view and update their passenger profile.
    """
    try:
        passenger = request.user.passenger_profile
    except Passenger.DoesNotExist:
        passenger = Passenger.objects.create(user=request.user, email=request.user.email)

    if request.method == 'POST':
        form = PassengerProfileForm(request.POST, instance=passenger)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('profile')
    else:
        form = PassengerProfileForm(instance=passenger)

    return render(request, 'flights/profile.html', {'form': form})
