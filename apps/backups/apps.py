from django.apps import AppConfig


class BackupsConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.backups'
    verbose_name = 'Sistema de Respaldos'
