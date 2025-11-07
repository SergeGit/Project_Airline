# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Week 4: Quality & Features (In Progress)

-   **Added Documentation**: Created `README.md` and `CHANGELOG.md`.
-   **Performance Optimization**: Added `select_related` and `prefetch_related` to queries and database indexes to frequently queried fields.
-   **Security Hardening**: Reviewed and confirmed the use of CSRF tokens, `@login_required` decorators, and other security best practices.
-   **Added Personal Touch Features**:
    -   Implemented a flight search and filtering system.
    -   Created a booking history dashboard with statistics and charts.
    -   Added passenger profiles with seat preferences.
    -   Implemented a real-time seat selection map.
-   **UI/UX Polish**: Added a confirmation modal for booking cancellations.

### Week 3: Functionality

-   **Implemented Authentication**: Created registration, login, and logout views and templates.
-   **Implemented Booking Logic**: Created views to handle flight booking and cancellation.
-   **Created "My Flights" Page**: Added a view for users to see their booked flights.
-   **Integrated User and Passenger Models**: Linked the `User` and `Passenger` models to associate bookings with user accounts.
-   **Added Form Validation**: Created a custom registration form to include first/last name and email.
-   **Added Django Messages**: Integrated the messages framework for user feedback.

### Week 2: User Interface

-   **Created Core Views**: Implemented views to display a list of all flights and detailed information for a single flight.
-   **Developed Templates**: Created a base layout template and templates for the flight list and detail pages.
-   **Added Static Files**: Included custom CSS for styling.
-   **Set Up URL Configuration**: Defined URL patterns for the `flights` app.

### Week 1: Foundation

-   **Project Initialization**: Set up the Django project and virtual environment.
-   **Defined Models**: Created the `Airport`, `Flight`, `Passenger`, and `Booking` models.
-   **Applied Migrations**: Created and applied initial database migrations.
-   **Set Up Admin Interface**: Registered models with the Django admin and customized their display.

