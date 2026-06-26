from django.apps import AppConfig


class DataQualityConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.data_quality'
    verbose_name = 'Data Quality & KDD'
