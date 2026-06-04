from django.contrib import admin
from .models import UserProfile

# Register the UserProfile model with custom admin settings
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    # Fields to display in the admin list view
    list_display = ('user'),
    # Fields to enable search functionality in admin
    search_fields = ('interests'),
