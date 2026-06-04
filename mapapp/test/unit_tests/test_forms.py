from django.test import TestCase
from mapapp.forms import EventForm
from mapapp.models import Event
from django.forms.widgets import TextInput, Textarea, DateInput, URLInput, Select, SelectMultiple
from django.forms.fields import CharField, DateField, ChoiceField, URLField
from django.forms.models import ModelMultipleChoiceField

class EventFormTest(TestCase):

    # field: title
    def test_title_field_label(self):
        form = EventForm()
        self.assertTrue(form.fields['title'].label is None or form.fields['title'].label == 'Title')

    def test_title_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['title'].__class__, CharField)

    def test_title_field_required(self):
        form = EventForm()
        self.assertTrue(form.fields['title'].required)

    def test_title_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['title'].widget.__class__, TextInput)

    def test_title_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['title'].widget.attrs,
                             {
                                 'maxlength': '200',
                                 'class': 'form-control',
                                 'placeholder': 'e.g. Spring Music Festival',
                             })


    # field: popup_description
    def test_popup_description_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['popup_description'].label is None or form.fields['popup_description'].label == 'Popup description')

    def test_popup_description_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['popup_description'].__class__, CharField)

    def test_popup_description_field_required(self):
        form = EventForm()
        self.assertTrue(form.fields['popup_description'].required)

    def test_popup_description_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['popup_description'].widget.__class__, Textarea)

    def test_popup_description_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['popup_description'].widget.attrs,
                             {
                                 'cols': '40',
                                 'class': 'form-control',
                                 'placeholder': 'A short summary for the map popup',
                                 'rows': '10',
                             })


    # field: date
    def test_date_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['date'].label is None or form.fields['date'].label == 'Date')

    def test_date_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['date'].__class__, DateField)

    def test_date_field_required(self):
        form = EventForm()
        self.assertTrue(form.fields['date'].required)

    def test_date_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['date'].widget.__class__, DateInput)

    def test_date_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['date'].widget.attrs, {})


    # field: time
    def test_time_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['time'].label is None or form.fields['time'].label == 'Time')

    def test_time_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['time'].__class__, CharField)

    def test_time_field_required(self):
        form = EventForm()
        self.assertTrue(form.fields['time'].required)

    def test_time_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['time'].widget.__class__, TextInput)

    def test_time_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['time'].widget.attrs,
                             {
                                 'maxlength': '50',
                                 'class': 'form-control',
                                 'placeholder': 'e.g. 6PM to 9PM',
                             })


    # field: location
    def test_location_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['location'].label is None or form.fields['location'].label == 'Location')

    def test_location_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['location'].__class__, ChoiceField)

    def test_location_field_required(self):
        form = EventForm()
        self.assertTrue(form.fields['location'].required)

    def test_location_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['location'].widget.__class__, Select)

    def test_location_widget_attrs(self):
        form = EventForm()
        self.assertEqual(form.fields['location'].widget.attrs['class'], 'form-control')
        self.assertEqual(form.fields['location'].widget.attrs['id'], 'id_location')
        self.assertDictEqual(form.fields['location'].widget.attrs,
                             {
                                 'class': 'form-control',
                                 'id': 'id_location',
                             })


    # field: admission_cost
    def test_admission_cost_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['admission_cost'].label is None or form.fields['admission_cost'].label == 'Admission cost')

    def test_admission_cost_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['admission_cost'].__class__, CharField)

    def test_admission_cost_field_required(self):
        form = EventForm()
        self.assertTrue(form.fields['admission_cost'].required)

    def test_admission_cost_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['admission_cost'].widget.__class__, TextInput)

    def test_admission_cost_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['admission_cost'].widget.attrs,
                             {
                                 'maxlength': '100',
                                 'class': 'form-control',
                                 'placeholder': 'e.g. Free, $5, etc.',
                             })


    # field: link
    def test_link_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['link'].label is None or form.fields['link'].label == 'Link')

    def test_link_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['link'].__class__, URLField)

    def test_link_field_required(self):
        form = EventForm()
        self.assertFalse(form.fields['link'].required)

    def test_link_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['link'].widget.__class__, URLInput)

    def test_link_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['link'].widget.attrs,
                             {
                                 'maxlength': '200',
                                 'class': 'form-control',
                                 'placeholder': 'Optional: https://...',
                             })


    # field: tags
    def test_tags_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['tags'].label is None or form.fields['tags'].label == 'Tags')

    def test_tags_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['tags'].__class__, ModelMultipleChoiceField)

    def test_tags_field_required(self):
        form = EventForm()
        self.assertFalse(form.fields['tags'].required)

    def test_tags_field_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['tags'].widget.__class__, SelectMultiple)

    def test_tags_field_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['tags'].widget.attrs,
                             {
                                 'class': 'form-control',
                                 'id': 'id_tags',
                                 'placeholder': 'Optional: Add tags to categorize the event',
                             })


    # field: image_url
    def test_image_url_field_label(self):
        form = EventForm() 
        self.assertTrue(form.fields['image_url'].label is None or form.fields['image_url'].label == 'Image URL')

    def test_image_url_field_class(self):
        form = EventForm()
        self.assertEqual(form.fields['image_url'].__class__, URLField)

    def test_image_url_field_required(self):
        form = EventForm()
        self.assertFalse(form.fields['image_url'].required)

    def test_image_url_widget_class(self):
        form = EventForm()
        self.assertEqual(form.fields['image_url'].widget.__class__, URLInput)

    def test_image_url_widget_attrs(self):
        form = EventForm()
        self.assertDictEqual(form.fields['image_url'].widget.attrs,
                             {
                                 'class': 'form-control',
                                 'placeholder': 'Optional: https://example.com/image.jpg',
                             })
        
    # class: meta
    def test_meta_class_model(self):
        form = EventForm()
        # print(form._meta.model)
        self.assertEqual(form._meta.model, Event)

    def test_meta_class_fields(self):
        form = EventForm()
        # print(form._meta.fields)
        self.assertListEqual(form._meta.fields,
                             [
                                 'title', 'popup_description',
                                 'date', 'time', 'location', 'admission_cost',
                                 'link', 'tags', 'image_url'
                             ])
        
