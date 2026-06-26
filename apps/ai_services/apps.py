"""
Configuración de la app AI Services
"""
from django.apps import AppConfig


class AiServicesConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.ai_services'
    verbose_name = 'Servicios de IA'