import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

# Custom password validator to enforce specific password rules
class CustomPasswordValidator:
    def validate(self, password, user=None):
        errors = []
        # Check if password length is at least 8 characters
        if len(password) < 8:
            errors.append(_('Password must be at least 8 characters long.'))
        # Check if password contains at least one uppercase letter
        if not re.search(r'[A-Z]', password):
            errors.append(_('Password must contain at least one uppercase letter.'))
        # Check if password contains at least one lowercase letter
        if not re.search(r'[a-z]', password):
            errors.append(_('Password must contain at least one lowercase letter.'))
        # Check if password contains at least one number
        if not re.search(r'[0-9]', password):
            errors.append(_('Password must contain at least one number.'))
        # Check if password contains at least one special character
        if not re.search(r'[\W_]', password):
            errors.append(_('Password must contain at least one special character.'))

        # Raise validation error if any checks fail
        if errors:
            raise ValidationError(errors)

    # Provide help text describing the password requirements
    def get_help_text(self):
        return _('Your password must be at least 8 characters and contain uppercase, lowercase, number, and special character.')
