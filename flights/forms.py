from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Airport, Passenger


class CustomUserCreationForm(UserCreationForm):
    # Explicitly define the fields to make them required and customize their widgets/help text.
    first_name = forms.CharField(max_length=150, required=True, help_text='First name')
    last_name = forms.CharField(max_length=150, required=True, help_text='Last name')
    email = forms.EmailField(required=True, help_text='Required. A valid email address.')

    class Meta(UserCreationForm.Meta):
        model = User
        # Add the new fields to the list of fields that the ModelForm should handle.
        fields = UserCreationForm.Meta.fields + ('email', 'first_name', 'last_name')

    def clean_email(self):
        """Validate that the email is unique (case-insensitive)."""
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email__iexact=email).exists():
            raise ValidationError("A user with that email address already exists.")
        return email


class FlightSearchForm(forms.Form):
    origin = forms.ModelChoiceField(
        queryset=Airport.objects.all(),
        required=False,
        label="Origin Airport",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    destination = forms.ModelChoiceField(
        queryset=Airport.objects.all(),
        required=False,
        label="Destination Airport",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    departure_date = forms.DateField(
        required=False,
        label="Departure Date",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )


class PassengerProfileForm(forms.ModelForm):
    class Meta:
        model = Passenger
        fields = ['first_name', 'last_name', 'seat_preference']
