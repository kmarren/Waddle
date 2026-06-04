from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from mapapp.models import Event
from tagapp.models import Tag

# Model representing additional profile information for a user
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    interests = models.ManyToManyField(Tag, blank=True)
    saved_events = models.ManyToManyField(Event, blank=True)

    # String representation of the user profile
    def __str__(self):
        return f"{self.user.username}"
