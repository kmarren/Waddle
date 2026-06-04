import os, json, re
from django import forms
from .models import Event
from django.db.models import Case, When
from tagapp.models import Tag
from better_profanity import profanity
from django.utils.timezone import localdate

# Load profanity filter once
profanity.load_censor_words()

class EventForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['title'].required = True
        self.fields['popup_description'].required = True
        self.fields['date'].required = True
        self.fields['time'].required = True
        self.fields['admission_cost'].required = True
        self.fields['tags'].required = False

        # === Placeholders inside form fields ===
        self.fields['title'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'e.g. Spring Music Festival'
        })
        
        self.fields['popup_description'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'A short summary for the map popup'
        })
        self.fields['time'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'e.g. 6PM to 9PM'
        })
        self.fields['admission_cost'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'e.g. Free, $5, etc.'
        })
        self.fields['link'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Optional: https://...'
        })
        self.fields['image_url'] = forms.URLField(
            required=False,
            label='Image URL',
            widget=forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Optional: https://example.com/image.jpg'
            })
        )

        # === Load locations ===
        locations_path = os.path.join('mapapp', 'fixtures', 'event_locations.json')
        try:
            with open(locations_path, 'r') as f:
                locations_data = json.load(f)
                location_choices = [
                    (loc['fields']['name'], loc['fields']['name']) for loc in locations_data
                ]
        except FileNotFoundError:
            location_choices = []

        self.fields['location'] = forms.ChoiceField(
            choices=location_choices,
            label='Location',
            required=True,
            widget=forms.Select(attrs={
                'class': 'form-control',
                'id': 'id_location',
            })
        )

        # === Ordered Tags (optional) ===
        selected_tags = []
        if 'instance' in kwargs and kwargs['instance']:
            selected_tags = list(kwargs['instance'].tags.values_list('id', flat=True))

        ordered_tags = Tag.objects.annotate(
            priority=Case(
                *[When(id=tag_id, then=0) for tag_id in selected_tags],
                default=1
            )
        ).order_by('priority', 'tag')

        self.fields['tags'] = forms.ModelMultipleChoiceField(
            queryset=ordered_tags,
            required=False,
            widget=forms.SelectMultiple(attrs={
                'class': 'form-control',
                'id': 'id_tags',
                'placeholder': 'Optional: Add tags to categorize the event'
            }),
            label="Tags"
        )


    class Meta:
        model = Event
        fields = [
            'title', 'popup_description',
            'date', 'time', 'location', 'admission_cost',
            'link', 'tags', 'image_url'
        ]

    def profanity_check(self, field_name):
        value = self.cleaned_data.get(field_name)
        if value and profanity.contains_profanity(value):
            raise forms.ValidationError(
                f"Inappropriate language detected in {field_name.replace('_', ' ').capitalize()}."
            )
        return value

    def clean_title(self):
        return self.profanity_check('title')

    def clean_popup_description(self):
        return self.profanity_check('popup_description')

    def clean_time(self):
        time = self.cleaned_data.get('time')
        if not time:
            return time

        # Profanity must not be present anywhere
        if profanity.contains_profanity(time):
            raise forms.ValidationError("Use only time-related text like '6PM to 9PM', 'noon', or 'all day'.")

        # Strip whitespace for matching
        normalized = time.lower().replace(" ", "")

        # This allows combinations of time-related terms only
        valid_pattern = re.compile(
            r'^[\d:apmnoonmidnighteveningmorningafternoonalldaylatenighttountilfromtill\-–]+$'
        )

        if not valid_pattern.fullmatch(normalized):
            raise forms.ValidationError("Use only time-related text like '6PM to 9PM', 'noon', or 'all day'.")

        return time


    def clean_admission_cost(self):
        cost = self.cleaned_data.get('admission_cost')
        if not cost:
            return cost

        # Profanity check first
        if profanity.contains_profanity(cost):
            raise forms.ValidationError("Enter a valid admission cost like 'Free', '$5', or 'Donation'.")

        normalized = cost.lower().replace(" ", "")

        # Valid components only: digits, $, free, donation, etc.
        valid_pattern = re.compile(
            r'^[\$0-9\.freenonedonationpaywhatyouwantsuggested\--]+$'
        )

        if not valid_pattern.fullmatch(normalized):
            raise forms.ValidationError("Enter a valid admission cost like 'Free', '$5', or 'Donation'.")

        return cost


    def clean_location(self):
        location = self.cleaned_data.get('location')
        if not location:
            raise forms.ValidationError("You must select a valid location.")
        return self.profanity_check('location')

    def clean_popup_description(self):
        return self.profanity_check('popup_description')
    
    def clean_link(self):
        link = self.cleaned_data.get('link')
        if not link:
            return link

        # Profanity check (explicit language in the URL)
        if profanity.contains_profanity(link):
            raise forms.ValidationError("This link contains inappropriate content.")

        # Basic URL format validation
        url_pattern = re.compile(
            r'^(https?://)?(www\.)?[a-z0-9\-]+\.[a-z]{2,}.*$', re.IGNORECASE
        )
        if not url_pattern.match(link):
            raise forms.ValidationError("Enter a valid link (e.g. https://example.com).")

        # Lowercase for consistent checks
        lower_link = link.lower()

        # Block adult/shady keyword patterns
        banned_keywords = [
            'porn', 'sex', 'xxx', 'tube', 'xvideos', 'xhamster',
            'onlyfans', 'strip', 'escort', 'livejasmin', 'nsfw', 'gore'
        ]

        if any(keyword in lower_link for keyword in banned_keywords):
            raise forms.ValidationError("This link contains inappropriate or unsafe content.")

        # Block known URL shorteners
        shorteners = [
            'bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'ow.ly', 'buff.ly',
            'adf.ly', 'shorte.st', 'cutt.ly', 'shorturl.at', 'rebrand.ly'
        ]

        if any(shortener in lower_link for shortener in shorteners):
            raise forms.ValidationError("URL shorteners are not allowed. Please use the original link.")

        return link
    
    
    def clean_image_url(self):
        url = self.cleaned_data.get('image_url')
        if not url:
            return url

        # Profanity check
        if profanity.contains_profanity(url):
            raise forms.ValidationError("Image URLs must not contain inappropriate content.")

        # URL format check: must start with https and contain no spaces
        image_url_pattern = re.compile(
            r'^https:\/\/[^\s]+$',  # Starts with https:// and contains no whitespace
            re.IGNORECASE
        )

        if not image_url_pattern.match(url):
            raise forms.ValidationError("Please enter a valid image URL that starts with https and ends in .jpg, .png, etc.")

        # Lowercase version for keyword checks
        lower_url = url.lower()

        # Block known URL shorteners
        shorteners = [
            'bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'ow.ly', 'buff.ly',
            'adf.ly', 'shorte.st', 'cutt.ly', 'shorturl.at', 'rebrand.ly'
        ]

        if any(shortener in lower_url for shortener in shorteners):
            raise forms.ValidationError("URL shorteners are not allowed. Please use the full image link.")

        return url


    def clean(self):
        cleaned_data = super().clean()

        title = cleaned_data.get('title', '').strip()
        date = cleaned_data.get('date')
        location = cleaned_data.get('location', '').strip()
        event_date = cleaned_data.get('date')
        
         # Prevent past dates
        if event_date and event_date < localdate():
            raise forms.ValidationError("⛔ You cannot create an event in the past." + localdate)

        if not self.instance.pk and title and date and location:
            duplicate_exists = Event.objects.filter(
                title__iexact=title,
                date=date,
                location__iexact=location
            ).exists()

            if duplicate_exists:
                raise forms.ValidationError("An event with this title, date, and location already exists.")

        return cleaned_data