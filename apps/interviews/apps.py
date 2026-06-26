from django.apps import AppConfig


class InterviewsConfig(AppConfig):
    # MongoDB: la PK es un ObjectId, no un BigAutoField de PostgreSQL.
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.interviews'
    verbose_name = 'Entrevistas Bot'
