"""
Configuración de la app de notificaciones.
"""
from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'apps.notifications'
    verbose_name = 'Notificaciones'
    
    def ready(self):
        """
        Se ejecuta cuando Django inicia.
        Importa los signals y sincroniza plantillas.
        """
        import sys
        # Importar signals para que se registren
        import apps.notifications.signals
        
        # No sincronizar plantillas durante migraciones
        if 'migrate' in sys.argv or 'makemigrations' in sys.argv:
            return
        
        # Sincronizar plantillas del filesystem a la DB
        try:
            from apps.notifications.signals import sync_templates_from_files
            sync_templates_from_files()
        except Exception as e:
            print(f"⚠️ Error al sincronizar plantillas: {e}")