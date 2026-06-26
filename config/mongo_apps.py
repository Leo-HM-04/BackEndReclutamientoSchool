"""
Custom AppConfig overrides for third-party apps to use ObjectIdAutoField with MongoDB.
"""
from django.contrib.admin.apps import AdminConfig as DjangoAdminConfig
from django.contrib.auth import apps as auth_apps
from django.contrib.contenttypes import apps as ct_apps


class MongoAdminConfig(DjangoAdminConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'


class MongoAuthConfig(auth_apps.AuthConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'


class MongoContentTypesConfig(ct_apps.ContentTypesConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'


try:
    from django_celery_beat.apps import BeatConfig

    class MongoCeleryBeatConfig(BeatConfig):
        default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
except ImportError:
    pass


try:
    from django_celery_results.apps import CeleryResultConfig

    class MongoCeleryResultsConfig(CeleryResultConfig):
        default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
except ImportError:
    pass
