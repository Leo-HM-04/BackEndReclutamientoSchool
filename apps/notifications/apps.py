"""
Configuración de la app de notificaciones.
"""
from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.notifications'
    verbose_name = 'Notificaciones'
    
    def ready(self):
        """
        Se ejecuta cuando Django inicia.
        Importa los signals y sincroniza plantillas.
        """
        # Importar signals para que se registren
        import apps.notifications.signals
        
        # Sincronizar plantillas del filesystem a la DB
        # Solo en desarrollo o cuando sea necesario
        try:
            from apps.notifications.signals import sync_templates_from_files
            sync_templates_from_files()
        except Exception as e:
            print(f"⚠️ Error al sincronizar plantillas: {e}")