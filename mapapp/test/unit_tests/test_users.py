# events/tests/test_users.py

from django.test import TestCase
from django.contrib.auth.models import User
from users.models import UserProfile
from tagapp.models import Tag
from mapapp.models import Event
import datetime

class UserProfileTests(TestCase):

    # Set up test data before each test
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')  # Create a test user
        
        self.tag1 = Tag.objects.create(tag='Music')  # First interest tag
        self.tag2 = Tag.objects.create(tag='Art')  # Second interest tag
        
        date1 = datetime.date(2025, 4, 16)
        date2 = datetime.date(2025, 4, 17)
        
        self.event1 = Event.objects.create(  # First event
            title='Concert', 
            popup_description='Music event', 
            date=date1,
            location='New York',
            latitude=40.7128, 
            longitude=-74.0060,
            created_by=self.user
        )
        self.event2 = Event.objects.create(  # Second event
            title='Art Show', 
            popup_description='Art event', 
            date=date2, 
            location='Los Angeles',
            latitude=34.0522, 
            longitude=-118.2437,
            created_by=self.user
        )

    # Test if UserProfile is automatically created with the User
    def test_user_profile_creation(self):
        user_profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(user_profile.user, self.user)

    # Test the __str__ method of UserProfile
    def test_user_profile_str_method(self):
        user_profile = UserProfile.objects.get(user=self.user)
        self.assertEqual(str(user_profile), 'testuser')

    # Test assigning and retrieving user interests (tags)
    def test_user_profile_interests(self):
        user_profile = UserProfile.objects.get(user=self.user)
        user_profile.interests.add(self.tag1, self.tag2)
        user_profile.save()

        self.assertIn(self.tag1, user_profile.interests.all())
        self.assertIn(self.tag2, user_profile.interests.all())

    # Test assigning and retrieving saved events
    def test_user_profile_saved_events(self):
        user_profile = UserProfile.objects.get(user=self.user)
        user_profile.saved_events.add(self.event1, self.event2)
        user_profile.save()

        self.assertIn(self.event1, user_profile.saved_events.all())
        self.assertIn(self.event2, user_profile.saved_events.all())

    # Test automatic profile creation when a new user is created
    def test_user_profile_signal_on_user_creation(self):
        new_user = User.objects.create_user(username='newuser', password='newpassword')
        user_profile = UserProfile.objects.get(user=new_user)
        self.assertEqual(user_profile.user, new_user)

    # Test updating interests: add new, remove old
    def test_user_profile_update_interests(self):
        user_profile = UserProfile.objects.get(user=self.user)
        user_profile.interests.add(self.tag1, self.tag2)
        user_profile.save()

        self.assertIn(self.tag1, user_profile.interests.all())
        self.assertIn(self.tag2, user_profile.interests.all())
        
        tag3 = Tag.objects.create(tag='Sports')  # New tag to add
        user_profile.interests.remove(self.tag2)
        user_profile.interests.add(tag3)
        user_profile.save()

        self.assertNotIn(self.tag2, user_profile.interests.all())
        self.assertIn(tag3, user_profile.interests.all())

# Test if profile is deleted when user is deleted
def test_profile_cleanup_on_user_delete(self):
    self.user.delete()
    profiles = UserProfile.objects.filter(user=self.user)
    self.assertEqual(profiles.count(), 0)
