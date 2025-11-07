# Flight & Passenger Manager - Implementation Steps

## Prerequisites
- Python 3.14 installed on Windows
- uv (Python package and environment manager)
- Git (optional, for version control)
- Code editor (VS Code, PyCharm, etc.)

---

## Phase 1: Project Initialization (Week 1)

### Step 1: Environment Setup
```bash
# Create project directory
mkdir flight_manager
cd flight_manager

# Create virtual environment
uv venv

# Activate virtual environment (Windows)
.venv\Scripts\activate

# Install Django
uv pip install django

# Create requirements.txt
uv pip freeze > requirements.txt
```

### Step 2: Create Django Project
```bash
# Create Django project
django-admin startproject airline .

# Create flights app
python manage.py startapp flights

# Test initial setup
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` to confirm Django is running.

### Step 3: Configure Project Settings
**File: `airline/settings.py`**

Add to `INSTALLED_APPS`:
```python
INSTALLED_APPS = [
    'flights',  # Add this
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]
```

### Step 4: Define Models
**File: `flights/models.py`**

Create four models:
1. **Airport** - code, city, name
2. **Flight** - origin, destination, duration, departure_time, arrival_time, seat_capacity
3. **Passenger** - first_name, last_name, email (NO user field per your requirement)
4. **Booking** - Through model with flight, passenger, seat_number, booked_at

Key considerations:
- Airport code should be unique (3-letter IATA codes)
- Flight should have ForeignKey to Airport for origin and destination
- Add validation to prevent origin = destination
- Booking should enforce unique constraint (passenger + flight)
- Add `__str__` methods for readable admin display

### Step 5: Create and Apply Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser
```bash
python manage.py createsuperuser
```
Follow prompts to set username, email, and password.

### Step 7: Register Models in Admin
**File: `flights/admin.py`**

Register all models with customized admin displays:
- Use `list_display` to show relevant fields
- Add `list_filter` for flights (by origin, destination)
- Add `search_fields` for passengers (by name, email)
- Customize Booking inline display on Flight detail page

### Step 8: Test Admin Interface
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/admin/` and verify:
- Can create airports
- Can create flights with origin/destination
- Can create passengers
- Can create bookings

**Deliverable Check:** Database models working, admin interface functional.

---

## Phase 2: Core Views & Templates (Week 2)

### Step 9: Create URL Configuration
**File: `flights/urls.py`** (create new file)

Define URL patterns:
```python
urlpatterns = [
    path('', views.index, name='index'),
    path('<int:flight_id>/', views.flight_detail, name='flight_detail'),
]
```

**File: `airline/urls.py`** (modify existing)
```python
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('flights/', include('flights.urls')),
    path('', lambda request: redirect('flights/')),  # Redirect root to flights
]
```

### Step 10: Create Base Template
**File: `flights/templates/flights/layout.html`**

Create base template with:
- Bootstrap 5 CDN links
- Navigation bar
- Main content block
- Footer
- Consistent styling

### Step 11: Create Flight List View
**File: `flights/views.py`**

Create `index` view:
- Query all flights ordered by departure_time
- Pass to template context
- Handle empty state

**File: `flights/templates/flights/index.html`**

Display flight list with:
- Table or card layout
- Origin → Destination
- Departure/arrival times
- Available seats (capacity - booked)
- Link to detail page

### Step 12: Create Flight Detail View
**File: `flights/views.py`**

Create `flight_detail` view:
- Get specific flight by ID
- Query all bookings for that flight
- Calculate available seats
- Pass passenger list to template
- Handle 404 for invalid flight_id

**File: `flights/templates/flights/flight_detail.html`**

Display:
- Flight information (origin, destination, times, duration)
- Seat availability indicator
- List of booked passengers
- Booking form (if user is logged in and seats available)

### Step 13: Add Static Files
**File: `flights/static/flights/styles.css`**

Create custom CSS for:
- Card layouts
- Color scheme
- Button styling
- Responsive design

Update `settings.py` to configure static files if needed.

**Deliverable Check:** Users can browse flights and view details.

---

## Phase 3: Authentication & Booking Logic (Week 3)

### Step 14: Create Authentication URLs
**File: `flights/urls.py`** (update)

Add URL patterns:
```python
path('register/', views.register, name='register'),
path('login/', views.login_view, name='login'),
path('logout/', views.logout_view, name='logout'),
path('myflights/', views.my_flights, name='my_flights'),
```

### Step 15: Create Registration View
**File: `flights/views.py`**

Create `register` view:
- Use Django's `UserCreationForm`
- On success, auto-login and redirect to flights
- Handle validation errors

**File: `flights/templates/flights/register.html`**

Registration form with:
- Username, email, password, password confirmation
- CSRF token
- Link to login page

### Step 16: Create Login/Logout Views
**File: `flights/views.py`**

Create `login_view` and `logout_view`:
- Use Django's `authenticate` and `login`
- Redirect after successful login
- Handle invalid credentials
- Logout and redirect to home

**File: `flights/templates/flights/login.html`**

Login form with username/password fields.

### Step 17: Create Booking Logic
**File: `flights/views.py`**

Create `book_flight` view (POST only):
- Require login with `@login_required` decorator
- Get flight and passenger from POST data
- Check seat availability
- Check for duplicate booking
- Create Booking instance
- Assign seat number (sequential or user-selected)
- Redirect to flight detail with success message

### Step 18: Create Unbooking Logic
**File: `flights/views.py`**

Create `unbook_flight` view (POST only):
- Require login
- Verify booking exists
- Delete booking
- Redirect with success message

### Step 19: Create My Flights View
**File: `flights/views.py`**

Create `my_flights` view:
- Require login
- Query all bookings for passengers (needs discussion - see note below)
- Display upcoming vs past flights
- Show booking details (seat number, etc.)

**File: `flights/templates/flights/my_flights.html`**

Display user's bookings with cancel option.

**Important Note:** Since Passenger and User are separate, you need a strategy:
- Option A: Let users link themselves to a passenger during booking
- Option B: Create Passenger record automatically when User registers
- Option C: Add optional `user` ForeignKey to Passenger model

**Recommended:** Add optional `user` ForeignKey to Passenger (nullable). Admins can create unlinked passengers, but when users book, they're linked to or create a Passenger automatically.

### Step 20: Update Models for User Integration
**File: `flights/models.py`**

Add to Passenger model:
```python
user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
```

Create new migration:
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 21: Add Form Validation
**File: `flights/forms.py`** (create new file)

Create custom forms:
- `BookingForm` - Select passenger or create new
- Validation for seat capacity
- Validation for duplicate bookings

### Step 22: Update Templates with Messages
Add Django messages framework to templates:
- Success messages for bookings
- Error messages for validation failures
- Info messages for navigation

Update `layout.html` to display messages.

**Deliverable Check:** Users can register, login, book flights, and cancel bookings.

---

## Phase 4: Testing & Documentation (Week 4)

### Step 23: Write Unit Tests
**File: `flights/tests.py`**

Create test cases for:
1. **Model Tests:**
   - Airport creation
   - Flight validation (origin ≠ destination)
   - Booking unique constraint
   - Seat capacity enforcement

2. **View Tests:**
   - Flight list view returns 200
   - Flight detail view with valid/invalid ID
   - Booking requires authentication
   - Duplicate booking prevention

3. **Form Tests:**
   - BookingForm validation
   - User registration form

### Step 24: Write Integration Tests
Test complete workflows:
- User registration → login → book flight → view my flights → cancel
- Admin creates flight → user books → admin views bookings
- Seat capacity limit enforcement

### Step 25: Run Tests
```bash
python manage.py test flights
```

Fix any failing tests.

### Step 26: Add Data Validation
Add model-level validation:
- Departure time < arrival time
- Duration > 0
- Seat capacity > 0
- Email validation for passengers

### Step 27: Create Fixtures (Sample Data)
**File: `flights/fixtures/initial_data.json`**

Create sample data:
- 5-10 airports (JFK, LAX, ORD, ATL, etc.)
- 10-15 flights
- 5 passengers

Load fixtures:
```bash
python manage.py loaddata initial_data
```

### Step 28: Personal Touch Features (Choose 1-2)

**Option 1: Flight Search & Filtering**
- Add search form to filter flights by:
  - Origin airport
  - Destination airport
  - Date range
  - Available seats only

**Option 2: Booking History Dashboard**
- Create statistics page showing:
  - Most popular routes
  - Booking trends (chart.js or similar)
  - Flight utilization percentage

**Option 3: Email Confirmations**
- Send email on booking confirmation
- Send reminder 24 hours before flight
- Use Django's email backend

**Option 4: Passenger Profiles**
- Let users create/edit their passenger profile
- Save preferences (seat preference, meal choice)
- View booking history with analytics

**Option 5: Real-time Seat Selection**
- Visual seat map (grid layout)
- Show available/booked seats
- Let users select specific seat

**Recommended:** Option 1 (Search) + Option 4 (Profiles) - Most practical and impressive.

### Step 29: Polish UI/UX
- Add loading spinners for actions
- Improve error messages
- Add confirmation dialogs for cancellations
- Improve mobile responsiveness
- Add breadcrumb navigation
- Improve color scheme and typography

### Step 30: Security Hardening
- Verify all forms use CSRF tokens
- Add rate limiting for booking actions
- Sanitize user inputs
- Add permission checks on all sensitive views
- Use `@login_required` and `@user_passes_test` decorators

### Step 31: Performance Optimization
- Add `select_related()` and `prefetch_related()` to queries
- Add database indexes on frequently queried fields
- Enable Django query debugging to identify N+1 queries
- Add caching for flight list (optional)

### Step 32: Create Documentation

**File: `README.md`**

Include:
1. Project overview
2. Installation instructions
3. How to run the project
4. How to create sample data
5. User guide (with screenshots)
6. Admin guide
7. API documentation (if applicable)
8. Known issues / limitations
9. Future enhancements

**File: `CHANGELOG.md`**

Document what was built each week.

### Step 33: Code Quality Checks
```bash
# Install flake8
uv pip install flake8

# Run linter
flake8 flights/ airline/

# Fix any style issues
```

### Step 34: Final Testing Checklist
- [ ] All unit tests pass
- [ ] All integration tests pass
- [ ] Manual testing of all user flows
- [ ] Manual testing of all admin flows
- [ ] Test on different browsers (Chrome, Firefox, Edge)
- [ ] Test responsive design on mobile
- [ ] Verify no console errors
- [ ] Check for broken links
- [ ] Verify all forms validate correctly
- [ ] Test edge cases (no flights, no bookings, full flights)

### Step 35: Deployment Preparation
```bash
# Update requirements.txt with all packages
uv pip freeze > requirements.txt

# Create .gitignore
# Collect static files
python manage.py collectstatic

# Run final checks
python manage.py check
python manage.py check --deploy
```

**Deliverable Check:** Fully tested application with documentation.

---

## Project Structure (Final)

```
flight_manager/
├── airline/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── flights/
│   ├── migrations/
│   ├── static/
│   │   └── flights/
│   │       ├── styles.css
│   │       └── scripts.js
│   ├── templates/
│   │   └── flights/
│   │       ├── layout.html
│   │       ├── index.html
│   │       ├── flight_detail.html
│   │       ├── my_flights.html
│   │       ├── register.html
│   │       └── login.html
│   ├── fixtures/
│   │   └── initial_data.json
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── .venv/
├── db.sqlite3
├── manage.py
├── requirements.txt
├── README.md
├── CHANGELOG.md
└── .gitignore
```

---

## Daily Breakdown (4 Weeks)

### Week 1: Foundation
- **Day 1-2:** Steps 1-5 (Setup, models, migrations)
- **Day 3:** Steps 6-7 (Admin integration)
- **Day 4:** Step 8 (Testing admin, add sample data manually)

### Week 2: User Interface
- **Day 1:** Steps 9-10 (URLs, base template)
- **Day 2:** Steps 11-12 (Flight views)
- **Day 3:** Step 13 (Static files, styling)
- **Day 4:** Polish UI, fix any issues

### Week 3: Functionality
- **Day 1:** Steps 14-16 (Authentication)
- **Day 2:** Steps 17-18 (Booking logic)
- **Day 3:** Steps 19-21 (My flights, forms)
- **Day 4:** Step 22 (Messages, polish)

### Week 4: Quality & Features
- **Day 1:** Steps 23-25 (Testing)
- **Day 2:** Steps 26-27 (Validation, fixtures)
- **Day 3:** Step 28 (Personal touch features)
- **Day 4:** Steps 29-31 (Polish, security, optimization)
- **Day 5:** Steps 32-35 (Documentation, final testing)

---

## Common Pitfalls to Avoid

1. **Migration Issues:** Always run `makemigrations` and `migrate` after model changes
2. **CSRF Tokens:** Don't forget `{% csrf_token %}` in all forms
3. **Login Required:** Use `@login_required` decorator for protected views
4. **Static Files:** Run `collectstatic` in production
5. **Time Zones:** Use Django's timezone-aware datetimes
6. **N+1 Queries:** Use `select_related()` and `prefetch_related()`
7. **Raw Queries:** Prefer ORM over raw SQL
8. **Hardcoded URLs:** Use `{% url 'name' %}` in templates and `reverse()` in views

---

## Success Criteria

✅ All models created and functioning
✅ Admin interface fully configured
✅ Users can browse and book flights
✅ Authentication system working
✅ Seat capacity enforced
✅ No duplicate bookings allowed
✅ Tests passing with >80% coverage
✅ Professional UI with Bootstrap
✅ Complete documentation
✅ Personal touch feature implemented
✅ Code follows Django best practices

---

## Next Steps After Completion

1. Deploy to PythonAnywhere or Heroku
2. Add Django REST Framework for API
3. Implement email notifications
4. Add flight search with filters
5. Create booking analytics dashboard
6. Add payment integration (Stripe)
7. Implement real-time updates with Django Channels
8. Add multi-language support (i18n)
9. Create mobile app with React Native/Flutter
10. Add automated flight schedule imports

---

## Resources

- **Django Documentation:** https://docs.djangoproject.com/
- **Django Tutorial:** https://docs.djangoproject.com/en/5.0/intro/tutorial01/
- **Bootstrap Docs:** https://getbootstrap.com/docs/
- **Django Testing:** https://docs.djangoproject.com/en/5.0/topics/testing/
- **Django Best Practices:** https://django-best-practices.readthedocs.io/
