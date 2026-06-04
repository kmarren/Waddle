from django.urls import path

from users.forms import CustomPasswordChangeForm
from . import views
from django.contrib.auth import views as auth_views

# Define URL patterns for the users app
urlpatterns = [
    # Landing page and user-related views
    path('', views.landing_page, name='landing'),
    path('account/', views.account_modal, name='account_modal'),
    path('account/update-interests/', views.update_interests, name='update_interests'),
    path('account/toggle-save-event/', views.toggle_save_event, name='toggle_save_event'),
    path('account/delete-account/', views.delete_account, name='delete_account'),

    # Onboarding-related views
    path('onboarding/', views.onboarding_modal, name='onboarding_modal'),
    path('onboarding/submit/', views.submit_onboarding, name='submit_onboarding'),

    # Password change-related views
    path('account/change-password/', views.change_password_ajax, name='change_password_ajax'),
    path('accounts/password_change/done/', auth_views.PasswordChangeDoneView.as_view(), name='password_change_done'),
    
    # Username and email availability checks
    path('check-username/', views.check_username_availability, name='check_username'),
    path('account/check-email/', views.check_email_availability, name='check_email'),
]
