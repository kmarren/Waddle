# mapapp/admin.py

from django.contrib import admin
from .models import Event

# Register the Event model with custom admin settings
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'date')
    search_fields = ('title', 'popup_description', 'date')
    list_filter = ('created_at',)