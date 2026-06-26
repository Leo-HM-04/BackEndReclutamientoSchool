from django.apps import AppConfig


class MeetingsConfig(AppConfig):
    # MongoDB: la PK es un ObjectId, no un BigAutoField de PostgreSQL.
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.meetings'
    verbose_name = 'Reuniones y Entrevistas'
