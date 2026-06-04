from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from tagapp.models import Tag


class Event(models.Model):
    title = models.CharField(max_length=200)
    popup_description = models.TextField(blank=True, null=True, default = '')
    date = models.DateField()
    time = models.CharField(max_length=50, blank=True, null=True)
    location = models.CharField(max_length=200)
    admission_cost = models.CharField(max_length=100, blank=True, null=True)
    link = models.URLField(blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    tags = models.ManyToManyField(Tag, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='events')
    created_at = models.DateTimeField(auto_now_add=True)
    saved_by = models.ManyToManyField(User, related_name='saved_events', blank=True) 
    image_url = models.URLField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # Ensure timezone-aware datetime on save
        if self.date and timezone.is_naive(timezone.make_aware(timezone.datetime.combine(self.date, timezone.datetime.min.time()))):
            self.date = timezone.make_aware(
                timezone.datetime.combine(self.date, timezone.datetime.min.time())
            ).date()

        if self.created_at and timezone.is_naive(self.created_at):
            self.created_at = timezone.make_aware(self.created_at)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
