import os, json
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from .models import Event
from users.models import UserProfile
from .forms import EventForm
from django.contrib.auth.models import User
from django.utils.timezone import localdate

# For AJAX and preserving states
@require_GET
@login_required
def events_json(request):
    events = Event.objects.filter(date__gte=localdate())
    data = [
        {
            "id": event.id,
            "title": event.title or "",
            "latitude": float(event.latitude),
            "longitude": float(event.longitude),
            "popup_description": event.popup_description or "",
            "date": event.date.strftime('%Y-%m-%d'),
            "time": event.time or "",
            "location": event.location or "",
            "admission_cost": event.admission_cost or "",
            "link": event.link or "",
            "created_by": event.created_by.id,
            "tags": list(event.tags.values_list('id', flat=True)),
            "tag_names": list(event.tags.values_list('tag', flat=True)),
            "image_url": event.image_url or "",
            
            
        }
        for event in events
    ]
    return JsonResponse(data, safe=False)

@login_required
@login_required
def map_view(request):
    events = Event.objects.filter(date__gte=localdate())
    admin_ids = list(User.objects.filter(is_staff=True).values_list('id', flat=True))

    events_data = [
        {
            "id": event.id,
            "title": event.title or "",
            "latitude": float(event.latitude),
            "longitude": float(event.longitude),
            "popup_description": event.popup_description or "",
            "date": event.date.strftime('%Y-%m-%d'),
            "time": event.time or "",
            "location": event.location or "",
            "admission_cost": event.admission_cost or "",
            "link": event.link or "",
            "created_by": event.created_by.id,
            "tags": list(event.tags.values_list('id', flat=True)),
            "tag_names": list(event.tags.values_list('tag', flat=True)),
            "image_url": event.image_url or "",


        } for event in events
    ]

    locations_path = os.path.join('mapapp', 'fixtures', 'event_locations.json')
    try:
        with open(locations_path, 'r') as f:
            locations_data = json.load(f)
            predefined_locations = [loc['fields']['name'] for loc in locations_data]
    except FileNotFoundError:
        predefined_locations = []

    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        if event_id:
            event = get_object_or_404(Event, id=event_id)
            if not (event.created_by == request.user or request.user.is_staff):
                return JsonResponse({'error': 'Unauthorized'}, status=403)
            instance = event
            form = EventForm(request.POST, instance=instance)
        else:
            form = EventForm(request.POST)

        if form.is_valid():
            event = form.save(commit=False)
            if not event_id:
                event.created_by = request.user

            selected_location = form.cleaned_data['location']
            for loc in locations_data:
                if loc['fields']['name'] == selected_location:
                    event.latitude = loc['fields']['latitude']
                    event.longitude = loc['fields']['longitude']
                    break

            event.save()
            form.save_m2m()
            return JsonResponse({'event_id': event.id})
        else:
            errors = []
            for field, field_errors in form.errors.items():
                for error in field_errors:
                    errors.append(f"{field}: {error}")
            return JsonResponse({'error': " | ".join(errors)}, status=400)
    else:
        form = EventForm()

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    saved_event_ids = list(profile.saved_events.values_list('id', flat=True))
    user_interest_ids = list(profile.interests.values_list('id', flat=True))
    show_onboarding = request.session.pop('show_onboarding', False)

    context = {
        'events_data': json.dumps(events_data, cls=DjangoJSONEncoder),
        'MAPBOX_ACCESS_TOKEN': settings.MAPBOX_ACCESS_TOKEN,
        'center_event_id': request.GET.get('event_id'),
        'form': form,
        'predefined_locations': predefined_locations,
        'saved_event_ids': json.dumps(saved_event_ids),
        'user_interest_ids': json.dumps(user_interest_ids),
        'user_is_admin': request.user.is_staff,
        'admin_ids': json.dumps(admin_ids),
        'show_onboarding': show_onboarding,
    }
    return render(request, 'mapapp/map.html', context)


@require_POST
@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.created_by != request.user and not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    event.delete()
    return JsonResponse({'status': 'ok'})