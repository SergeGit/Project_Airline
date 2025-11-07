# Flight & Passenger Manager

## Project Overview

This is a Django-based web application designed to manage flights and passenger bookings. It provides functionalities for users to browse available flights, register, log in, book seats on flights, view their bookings, and cancel them. Administrators can manage airports, flights, passengers, and bookings through the Django admin interface.

## Features

-   **User Authentication**: Secure registration, login, and logout.
-   **Flight Browsing**: View a list of all available flights.
-   **Flight Search & Filtering**: Filter flights by origin, destination, and departure date.
-   **Flight Details**: View detailed information about a specific flight, including booked passengers.
-   **Real-time Seat Selection**: Interactive seat map for selecting seats during booking.
-   **Booking Management**: Book and cancel flights.
-   **User Profile**: View and update personal information and seat preferences.
-   **Booking Dashboard**: Overview of booking statistics and trends.
-   **Admin Interface**: Comprehensive management of all data models.

## Prerequisites

Before you begin, ensure you have the following installed:

-   **Python 3.14**
-   **uv**: A fast Python package and environment manager.
-   **Git** (optional, for version control)
-   A code editor (e.g., VS Code, PyCharm)

## Installation

Follow these steps to get the project up and running on your local machine:

1.  **Clone the repository** (if using Git):
    ```bash
    git clone <repository-url>
    cd flight_manager
    ```
    If not using Git, create a project directory and navigate into it.

2.  **Create and activate a virtual environment using `uv`**:
    ```bash
    uv venv
    .venv\Scripts\activate  # On Windows
    # source .venv/bin/activate # On macOS/Linux
    ```

3.  **Install project dependencies**:
    ```bash
    uv pip install django
    uv pip install django-debug-toolbar
    # If you encounter issues with django-ratelimit, install directly from GitHub:
    # uv pip install git+https://github.com/jsocol/django-ratelimit.git
    ```

4.  **Generate `requirements.txt`**:
    ```bash
    uv pip freeze > requirements.txt
    ```

5.  **Apply database migrations**:
    ```bash
    python manage.py makemigrations flights
    python manage.py migrate
    ```

6.  **Create a superuser** (for admin access):
    ```bash
    python manage.py createsuperuser
    ```
    Follow the prompts to set up your admin credentials.

7.  **Load sample data (fixtures)**:
    ```bash
    python manage.py loaddata flights/fixtures/initial_data.json
    ```

## How to Run the Project

1.  **Activate your virtual environment** (if not already active):
    ```bash
    .venv\Scripts\activate  # On Windows
    # source .venv/bin/activate # On macOS/Linux
    ```

2.  **Start the Django development server**:
    ```bash
    python manage.py runserver
    ```

3.  Open your web browser and navigate to `http://127.0.0.1:8000/`.

## User Guide

### Browsing Flights
-   The homepage (`/flights/`) displays all available flights.
-   Use the search form at the top to filter flights by origin, destination, and departure date.
-   Click "View Details" to see more information about a specific flight.

### Authentication
-   **Register**: Create a new user account via `/flights/register/`.
-   **Login**: Access your account via `/flights/login/`.
-   **Logout**: Log out from the navigation bar.

### Booking Flights
-   On the flight detail page, if logged in and seats are available, you will see a seat map.
-   Click on an available seat to select it, then click "Book Selected Seat".
-   You will receive a success message upon successful booking.

### My Flights
-   Access your booked flights via "My Flights" in the navigation bar.
-   View upcoming and past bookings.

### Profile Management
-   Access your profile via the dropdown menu next to your username in the navigation bar.
-   Update your first name, last name, and seat preference.

### Booking Dashboard
-   Access the dashboard via "Dashboard" in the navigation bar.
-   View statistics on popular routes, overall utilization, and booking trends.

## Admin Guide

Access the Django admin interface at `http://127.0.0.1:8000/admin/` using the superuser credentials you created during installation. Here, you can:

-   Manage **Airports**: Add, edit, or delete airport records.
-   Manage **Flights**: Create new flights, set their routes, times, and capacity.
-   Manage **Passengers**: View and edit passenger details.
-   Manage **Bookings**: View, add, or remove bookings for flights.

## Known Issues / Limitations

-   **Seat Assignment**: While seat selection is visual, the system currently assigns seats sequentially if a preferred seat is unavailable. More advanced seat assignment logic (e.g., blocking certain seats, dynamic pricing) is not yet implemented.
-   **Time Zones**: All times are currently handled in UTC. Localized time zone display is not implemented.
-   **Rate Limiting**: Rate limiting for booking actions is not currently enabled.

## Future Enhancements

-   Implement email confirmations for bookings and cancellations.
-   Add more advanced search filters (e.g., by airline, price range).
-   Develop a more sophisticated seat assignment algorithm.
-   Integrate with a payment gateway for real-world transactions.
-   Improve UI/UX with more interactive elements and animations.
-   Add comprehensive error logging and monitoring.

