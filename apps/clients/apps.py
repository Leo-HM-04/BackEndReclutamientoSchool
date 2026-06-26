from django.apps import AppConfig


class ClientsConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.clients'
    verbose_name = 'Clientes'
