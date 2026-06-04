# events/tests/test_event_creation.py

from django.test import TestCase
from django.contrib.auth.models import User
from mapapp.models import Event
from tagapp.models import Tag
from datetime import date
from decimal import Decimal

class EventCreationTest(TestCase):

    # Set up test data before each test
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')  
        self.tag = Tag.objects.create(tag='Music')  

    # Test creating an event with all required fields
    def test_create_event_with_required_fields(self):
        event = Event.objects.create(
            title='Sample Event', 
            popup_description='This is a popup description.', 
            date=date.today(), 
            time='6:00 PM', 
            location='123 Main St, Anytown, USA',  
            admission_cost='Free', 
            link='https://example.com',
            latitude=Decimal('37.774929'),
            longitude=Decimal('-122.419416'),
            created_by=self.user, 
            image_url='https://example.com/image.jpg',
        )
        event.tags.add(self.tag)  # Add the 'Music' tag to the event

        # Assert that the event was created successfully
        self.assertEqual(Event.objects.count(), 1)  
        self.assertEqual(event.title, 'Sample Event')  
        self.assertEqual(event.created_by.username, 'testuser') 
        self.assertIn(self.tag, event.tags.all())  
        self.assertEqual(event.location, '123 Main St, Anytown, USA') 
        self.assertIsNotNone(event.created_at) 

    # Test the string representation of an event
    def test_event_str_method(self):
        event = Event.objects.create(
            title='String Test Event', 
            date=date.today(), 
            location='Test Location', 
            latitude=Decimal('0.000000'), 
            longitude=Decimal('0.000000'), 
            created_by=self.user,
        )
        # Assert that the string representation of the event is the title
        self.assertEqual(str(event), 'String Test Event') 

    # Test that the created_at field is set by default
    def test_event_default_created_at(self):
        event = Event.objects.create(
            title='Default Value Event', 
            date=date.today(), 
            location='Nowhere',
            latitude=Decimal('0.0'), 
            longitude=Decimal('0.0'),
            created_by=self.user,
        )
        # Ensure the created_at field is set by default
        self.assertIsNotNone(event.created_at) 

    # Test for missing required fields when creating an event
    def test_event_missing_required_fields(self):
        event = Event(
            title='', 
            date=date.today(),  
            location='Somewhere', 
            latitude=Decimal('0.0'),  
            longitude=Decimal('0.0'),
            created_by=self.user
        )
        # Ensure an exception is raised when trying to save an incomplete event
        with self.assertRaises(Exception): 
            event.full_clean()
            event.save()

    # Test that the link field accepts a valid URL
    def test_event_link_field_accepts_url(self):
        event = Event.objects.create(
            title='Link Test',
            date=date.today(),
            location='Net',
            latitude=Decimal('1.0'),
            longitude=Decimal('1.0'),
            created_by=self.user,
            link='https://valid.url'
        )
        # Assert that the link starts with "https://"
        self.assertTrue(event.link.startswith('https://'))  # Ensure the URL is valid (starts with 'https://')
