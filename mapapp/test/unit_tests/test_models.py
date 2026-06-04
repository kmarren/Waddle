from django.test import TestCase
from tagapp.models import Tag
from users.models import UserProfile
from mapapp.models import Event
import datetime
from django.contrib.auth.models import User


class EventModelTest(TestCase):

    def setUp(self):
        pass

    @classmethod
    def setUpTestData(cls):
        # Set up non-modified objects used by all test methods
        test_user = User.objects.create_user(username='testuser', password='testpass')
        Event.objects.create(
            title='TestEvent',
            date = datetime.date.today(),
            location = "Russell House Ballroom",
            latitude = 33.9968685869468,
            longitude = -81.02717691305318,
            created_by = test_user,
        )


    # field: title
    def test_title_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('title').verbose_name
        self.assertEqual(field_label, 'title')

    def test_title_max_length(self):
        event = Event.objects.get(id=1)
        max_length = event._meta.get_field('title').max_length
        self.assertEqual(max_length, 200)


    # field: popup_description
    def test_popup_description_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('popup_description').verbose_name
        self.assertEqual(field_label, 'popup description')

    def test_popup_description_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('popup_description').blank
        self.assertEqual(blank, True)

    def test_popup_description_null(self):
        event = Event.objects.get(id=1)
        null = event._meta.get_field('popup_description').null
        self.assertEqual(null, True)

    def test_popul_description_default(self):
        event = Event.objects.get(id=1)
        default = event._meta.get_field('popup_description').default
        self.assertEqual(default, '')


    # field: date
    def test_date_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('date').verbose_name
        self.assertEqual(field_label, 'date')


    # field: time
    def test_time_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('time').verbose_name
        self.assertEqual(field_label, 'time')

    def test_time_max_length(self):
        event = Event.objects.get(id=1)
        max_length = event._meta.get_field('time').max_length
        self.assertEqual(max_length, 50)

    def test_time_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('time').blank
        self.assertEqual(blank, True)

    def test_time_null(self):
        event = Event.objects.get(id=1)
        null = event._meta.get_field('time').null
        self.assertEqual(null, True)


    # field: location
    def test_location_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('location').verbose_name
        self.assertEqual(field_label, 'location')

    def test_location_max_length(self):
        event = Event.objects.get(id=1)
        max_length = event._meta.get_field('location').max_length
        self.assertEqual(max_length, 200)


    # field: admission_cost
    def test_admission_cost_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('admission_cost').verbose_name
        self.assertEqual(field_label, 'admission cost')

    def test_admission_cost_max_length(self):
        event = Event.objects.get(id=1)
        max_length = event._meta.get_field('admission_cost').max_length
        self.assertEqual(max_length, 100)

    def test_admission_cost_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('admission_cost').blank
        self.assertEqual(blank, True)

    def test_admission_cost_null(self):
        event = Event.objects.get(id=1)
        null = event._meta.get_field('admission_cost').null
        self.assertEqual(null, True)


    # field: link
    def test_link_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('link').verbose_name
        self.assertEqual(field_label, 'link')

    def test_link_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('link').blank
        self.assertEqual(blank, True)

    def test_link_null(self):
        event = Event.objects.get(id=1)
        null = event._meta.get_field('link').null
        self.assertEqual(null, True)


    # field: latitude
    def test_latitude_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('latitude').verbose_name
        self.assertEqual(field_label, 'latitude')

    def test_latitude_max_digits(self):
        event = Event.objects.get(id=1)
        max_digits = event._meta.get_field('latitude').max_digits
        self.assertEqual(max_digits, 9)

    def test_latitude_decimal_places(self):
        event = Event.objects.get(id=1)
        decimal_places = event._meta.get_field('latitude').decimal_places
        self.assertEqual(decimal_places, 6)


    # field: longitude
    def test_longitude_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('longitude').verbose_name
        self.assertEqual(field_label, 'longitude')

    def test_longitude_max_digits(self):
        event = Event.objects.get(id=1)
        max_digits = event._meta.get_field('longitude').max_digits
        self.assertEqual(max_digits, 9)

    def test_longitude_decimal_places(self):
        event = Event.objects.get(id=1)
        decimal_places = event._meta.get_field('longitude').decimal_places
        self.assertEqual(decimal_places, 6)


    # field: tags
    def test_tags_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('tags').verbose_name
        self.assertEqual(field_label, 'tags')

    def test_tags_to(self):
        event = Event.objects.get(id=1)
        to = event._meta.get_field('tags').related_model
        self.assertEqual(to, Tag)

    def test_tags_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('tags').blank
        self.assertEqual(blank, True)


    # field: created_by
    def test_created_by_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('created_by').verbose_name
        self.assertEqual(field_label, 'created by')

    def test_created_by_relations(self):
        event = Event.objects.get(id=1)
        relation = event._meta.get_field('created_by').many_to_one
        related_model = event._meta.get_field('created_by').related_model
        self.assertEqual(relation, True)
        self.assertEqual(related_model, User)

    # field: created_at
    def test_created_at_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('created_at').verbose_name
        self.assertEqual(field_label, 'created at')

    def test_created_at_auto_now_add(self):
        event = Event.objects.get(id=1)
        auto_now_add = event._meta.get_field('created_at').auto_now_add

        self.assertEqual(auto_now_add, True)

    def test_created_at_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('created_at').blank
        self.assertEqual(blank, True)

    def test_created_at_editable(self):
        event = Event.objects.get(id=1)
        editable = event._meta.get_field('created_at').editable
        self.assertEqual(editable, False)


    # field: saved_by
    def test_saved_by_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('saved_by').verbose_name
        self.assertEqual(field_label, 'saved by')

    def test_saved_by_relations(self):
        event = Event.objects.get(id=1)
        is_relation = event._meta.get_field('saved_by').is_relation
        many_to_many = event._meta.get_field('saved_by').many_to_many
        related_model = event._meta.get_field('saved_by').related_model
        self.assertEqual(is_relation, True)
        self.assertEqual(many_to_many, True)
        self.assertEqual(related_model, User)


    def test_saved_by_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('created_at').blank
        self.assertEqual(blank, True)


    # field: image_url
    def test_image_url_label(self):
        event = Event.objects.get(id=1)
        field_label = event._meta.get_field('image_url').verbose_name
        self.assertEqual(field_label, 'image url')

    def test_image_url_blank(self):
        event = Event.objects.get(id=1)
        blank = event._meta.get_field('image_url').blank
        self.assertEqual(blank, True)

    def test_image_url_null(self):
        event = Event.objects.get(id=1)
        null = event._meta.get_field('image_url').null
        self.assertEqual(null, True)

    # method: __str__
    def test_object_name_is_title(self):
        event = Event.objects.get(id=1)
        expected_object_name = f'{event.title}'
        self.assertEqual(str(event), expected_object_name)




class UserProfileModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Set up non-modified objects used by all test methods
        test_user = User.objects.create_user(username='testuser1', password='testpass1')

    # field: user
    def test_user_label(self):
        userProfile = UserProfile.objects.get(id=1)
        field_label = userProfile._meta.get_field('user').verbose_name
        self.assertEqual(field_label, 'user')

    def test_user_relations(self):
        userProfile = UserProfile.objects.get(id=1)
        is_relation = userProfile._meta.get_field('user').is_relation
        one_to_one = userProfile._meta.get_field('user').one_to_one
        related_model = userProfile._meta.get_field('user').related_model
        self.assertEqual(is_relation, True)
        self.assertEqual(one_to_one, True)
        self.assertEqual(related_model, User)

    
    # field: interests
    def test_interests_label(self):
        userProfile = UserProfile.objects.get(id=1)
        field_label = userProfile._meta.get_field('interests').verbose_name
        self.assertEqual(field_label, 'interests')

    def test_interests_relations(self):
        userProfile = UserProfile.objects.get(id=1)
        is_relation = userProfile._meta.get_field('interests').is_relation
        many_to_many = userProfile._meta.get_field('interests').many_to_many
        related_model = userProfile._meta.get_field('interests').related_model
        self.assertEqual(is_relation, True)
        self.assertEqual(many_to_many, True)
        self.assertEqual(related_model, Tag)

    def test_interests_blank(self):
        userProfile = UserProfile.objects.get(id=1)
        blank = userProfile._meta.get_field('interests').blank
        self.assertEqual(blank, True)


    # field: saved_events
    def test_saved_events_label(self):
        userProfile = UserProfile.objects.get(id=1)
        field_label = userProfile._meta.get_field('saved_events').verbose_name
        self.assertEqual(field_label, 'saved events')

    def test_saved_events_relations(self):
        userProfile = UserProfile.objects.get(id=1)
        is_relation = userProfile._meta.get_field('saved_events').is_relation
        many_to_many = userProfile._meta.get_field('saved_events').many_to_many
        related_model = userProfile._meta.get_field('saved_events').related_model
        self.assertEqual(is_relation, True)
        self.assertEqual(many_to_many, True)
        self.assertEqual(related_model, Event)

    def test_saved_events_blank(self):
        userProfile = UserProfile.objects.get(id=1)
        blank = userProfile._meta.get_field('saved_events').blank
        self.assertEqual(blank, True)

    
    # method: __str__
    def test_object_name_is_username(self):
        userProfile = UserProfile.objects.get(id=1)
        expected_object_name = f'{userProfile.user.username}'
        self.assertEqual(str(userProfile), expected_object_name)




class TagModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        Tag.objects.create(tag = 'test_tag')

    
    # field: tag
    def test_tag_label(self):
        tag = Tag.objects.get(id=1)
        field_label = tag._meta.get_field('tag').verbose_name
        self.assertEqual(field_label, 'tag')

    def test_tag_max_length(self):
        tag = Tag.objects.get(id=1)
        max_length = tag._meta.get_field('tag').max_length
        self.assertEqual(max_length, 200)


    # method: __str__
        tag = Tag.objects.get(id=1)
        expected_object_name = f'{tag.tag}'
        self.assertEqual(str(tag), expected_object_name)
