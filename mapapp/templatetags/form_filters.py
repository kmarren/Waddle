# Custom template filter to add CSS classes in forms
# Dont worry about this, leave for now
from django import template

register = template.Library()

@register.filter(name='add_class')
def add_class(value, css_class):
    return value.as_widget(attrs={'class': css_class})