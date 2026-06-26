from django.apps import AppConfig


class ProfilesConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.profiles'
    verbose_name = 'Perfiles'
    
    def ready(self):
        """Registrar signals cuando la app esté lista"""
        import apps.profiles.signals  # ← AGREGAR ESTA LÍNEA