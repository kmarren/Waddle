from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User

# Custom user creation form with unique email and username validation
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    # Validate that the email is unique
    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

    # Validate that the username is unique
    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("This username is already taken.")
        return username

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

# Custom password change form that prevents reusing the old password
class CustomPasswordChangeForm(PasswordChangeForm):
    def clean_new_password1(self):
        old_password = self.cleaned_data.get('old_password')
        new_password = self.cleaned_data.get('new_password1')

        if old_password and new_password and old_password == new_password:
            raise ValidationError("Your new password cannot be the same as your current password.")
        return new_password
