# mapapp/tests/test_views.py

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from mapapp.models import Event
from tagapp.models import Tag
from users.models import UserProfile
from datetime import date
from decimal import Decimal
import json

class MapAppViewsTest(TestCase):

    # Set up test data before each test
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password')  # Regular user
        self.admin_user = User.objects.create_user(username='adminuser', password='adminpass', is_staff=True)  # Admin user
        self.tag = Tag.objects.create(tag='TestTag')  # Event tag

        # Create an event and add a tag to it
        self.event = Event.objects.create(
            title='Test Event',
            popup_description='Popup',
            date=date.today(),
            time='12:00 PM',
            location='Test Location',
            admission_cost='Free',
            link='https://example.com',
            latitude=Decimal('10.000000'),
            longitude=Decimal('20.000000'),
            created_by=self.user,
            image_url='https://example.com/image.jpg'
        )
        self.event.tags.add(self.tag)

    # Test JSON response for events when user is authenticated
    def test_events_json_authenticated(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('events_json'))
        self.assertEqual(response.status_code, 200)  # Should return 200 OK
        data = response.json()
        self.assertTrue(isinstance(data, list))  # Response should be a list
        self.assertTrue(any(event['title'] == 'Test Event' for event in data))  # Event title should be in JSON

    # Test map view loads properly when user is authenticated
    def test_map_view_get_authenticated(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('map'))
        self.assertEqual(response.status_code, 200)  # Should return 200 OK
        self.assertTemplateUsed(response, 'mapapp/map.html')  # Should use correct template

    # Test that event creator can delete their own event
    def test_event_delete_by_creator(self):
        self.client.login(username='testuser', password='password')
        response = self.client.post(reverse('event_delete', args=[self.event.pk]))
        self.assertEqual(response.status_code, 200)  # Should return 200 OK
        self.assertEqual(response.json()['status'], 'ok')  # JSON should confirm deletion
        self.assertFalse(Event.objects.filter(pk=self.event.pk).exists())  # Event should be deleted

    # Test that a non-creator cannot delete the event
    def test_event_delete_by_non_creator(self):
        other_user = User.objects.create_user(username='otheruser', password='password')  # Different user
        self.client.login(username='otheruser', password='password')
        response = self.client.post(reverse('event_delete', args=[self.event.pk]))
        self.assertEqual(response.status_code, 403)  # Should return 403 Forbidden
        self.assertIn('error', response.json())  # Should contain error message
        self.assertTrue(Event.objects.filter(pk=self.event.pk).exists())  # Event should still exist

    # Test that an admin user can delete any event
    def test_event_delete_by_admin(self):
        self.client.login(username='adminuser', password='adminpass')
        response = self.client.post(reverse('event_delete', args=[self.event.pk]))
        self.assertEqual(response.status_code, 200)  # Should return 200 OK
        self.assertEqual(response.json()['status'], 'ok')  # JSON should confirm deletion
        self.assertFalse(Event.objects.filter(pk=self.event.pk).exists())  # Event should be deleted
