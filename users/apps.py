from django.apps import AppConfig


# Configuration class for the users app
class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'

    # Import signals when the app is ready
    def ready(self):
        import users.signals
