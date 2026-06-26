from django.apps import AppConfig


class CandidatesConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.candidates'
    verbose_name = 'Candidatos'

    def ready(self):
        # Conecta los signals (bootstrap de verificación de cédula profesional).
        from . import signals  # noqa: F401
