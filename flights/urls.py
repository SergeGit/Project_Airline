from django.urls import path
from . import views

urlpatterns = [
    # Flight browsing URLs (Step 11-12)
    path('', views.index, name='index'),
    path('<int:flight_id>/', views.flight_detail, name='flight_detail'),

    # Authentication URLs (Step 14-16)
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # User flight management URLs (Step 17-19)
    path('myflights/', views.my_flights, name='my_flights'),
    path('<int:flight_id>/book/', views.book_flight, name='book_flight'),
    path('<int:flight_id>/unbook/', views.unbook_flight, name='unbook_flight'),

    # Dashboard URL (Step 28)
    path('dashboard/', views.dashboard, name='dashboard'),

    # Profile URL (Step 28)
    path('profile/', views.profile, name='profile'),
]