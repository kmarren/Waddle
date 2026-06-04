from django.urls import include, path
from . import views

urlpatterns = [
    path('map/', views.map_view, name='map'),
    path('map/events-json/', views.events_json, name='events_json'),
    path('event/<int:pk>/delete/', views.event_delete, name='event_delete'),
]
