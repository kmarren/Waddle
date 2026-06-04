import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from mapapp.models import Event
from tagapp.models import Tag
from .forms import CustomUserCreationForm
from .models import UserProfile
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
from django.contrib.auth.models import User

def landing_page(request):
    # Redirect authenticated users to the map page
    if request.user.is_authenticated:
        return redirect('map')  # or dashboard
    return render(request, 'users/landing.html')

def register(request):
    # Handle user registration
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful. You are now logged in.')
            request.session['show_onboarding'] = True # Set a session variable to show onboarding modal
            return redirect('map')  # Redirect to map view
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {'form': form})

@require_GET
def check_email_availability(request):
    # Check if the email is already registered
    email = request.GET.get('email', '')
    is_taken = User.objects.filter(email__iexact=email).exists()
    return JsonResponse({'available': not is_taken})

@require_GET
def check_username_availability(request):
    # Check if the username is available
    username = request.GET.get('username', '').strip()
    is_available = not User.objects.filter(username__iexact=username).exists()
    return JsonResponse({'available': is_available})

@login_required
def account_modal(request):
    # Display user's profile and saved events
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    tags = Tag.objects.all()
    saved_events = profile.saved_events.all()
    saved_event_ids = list(saved_events.values_list('id', flat=True))
    
    return render(request, 'users/account_modal.html', {
        'user': request.user,
        'tags': tags,
        'user_tags': profile.interests.all(),
        'saved_events': saved_events,
        'saved_event_ids': json.dumps(saved_event_ids),
    })

@login_required
def update_interests(request):
    # Update the user's selected tags (interests)
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    selected = request.POST.getlist('tags')
    if "none" in selected:
        profile.interests.clear()  # Clear interests if 'none' is selected
    else:
        profile.interests.set(Tag.objects.filter(id__in=selected))  # Set selected tags
    profile.save()
    return JsonResponse({'status': 'ok'})

@login_required
@require_POST
def toggle_save_event(request):
    # Toggle event save state for the user
    event_id = request.POST.get('event_id')
    try:
        event = Event.objects.get(pk=event_id)
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        if event in profile.saved_events.all():
            profile.saved_events.remove(event)  # Remove from saved events
            return JsonResponse({'status': 'removed'})
        else:
            profile.saved_events.add(event)  # Add to saved events
            return JsonResponse({'status': 'saved'})
    except Event.DoesNotExist:
        return JsonResponse({'error': 'Event not found'}, status=404)

@login_required
def onboarding_modal(request):
    # Render onboarding modal with available tags
    tags = Tag.objects.all()
    tag_json = list(tags.values("id", "tag"))  # Prepare data for JS
    return render(request, 'users/onboarding_modal.html', {
        'tags': tags,
        'tag_json': json.dumps(tag_json),  # Pass tags as JSON to JS
    })

@login_required
@require_POST
def submit_onboarding(request):
    # Submit onboarding with the selected interests (tags)
    selected_ids = request.POST.getlist('interests[]')
    tags = Tag.objects.filter(id__in=selected_ids)[:3]
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    profile.interests.set(tags)

    summary = ", ".join([tag.tag for tag in tags])
    return JsonResponse({'status': 'ok', 'summary': summary})


@require_POST
@login_required
def change_password_ajax(request):
    # Change the user's password via AJAX
    form = PasswordChangeForm(user=request.user, data=request.POST)

    if form.is_valid():
        old_password = form.cleaned_data['old_password']
        new_password = form.cleaned_data['new_password1']

        # Check if new password is the same as current
        if request.user.check_password(new_password):
            return JsonResponse({
                'status': 'error',
                'errors': ['Your new password cannot be the same as your current password.']
            }, status=400)

        try:
            validate_password(new_password, user=request.user)
        except DjangoValidationError as e:
            return JsonResponse({'status': 'error', 'errors': e.messages}, status=400)

        user = form.save()
        update_session_auth_hash(request, user)
        return JsonResponse({'status': 'ok'})
    else:
        # Specific error for incorrect current password
        errors = []
        for field, field_errors in form.errors.items():
            for error in field_errors:
                if field == "old_password":
                    errors.append("Current password is incorrect. Please contact us at <a href='mailto:austinws@email.sc.edu'>austinws@email.sc.edu</a> if you've forgotten it.")
                else:
                    errors.append(error)
        return JsonResponse({'status': 'error', 'errors': errors}, status=400)

    
@login_required
@require_POST
def delete_account(request):
    # Delete the user's account
    user = request.user
    user.delete()
    return redirect('login')
