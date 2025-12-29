"""
Signals para perfiles
Detecta eventos y dispara notificaciones automáticamente
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Profile, ProfileStatusHistory
from apps.notifications.client_notifications import ClientNotificationService
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Profile)
def notify_client_on_profile_created(sender, instance, created, **kwargs):
    """
    Envía notificación al cliente cuando se crea un perfil nuevo
    
    Args:
        sender: Modelo Profile
        instance: Instancia del perfil creado
        created: True si es nuevo
        kwargs: Argumentos adicionales
    """
    if created:
        logger.info(f"✅ Perfil #{instance.id} creado, programando notificación al cliente")
        
        # Usar transaction.on_commit para asegurar que el perfil esté guardado completamente
        from django.db import transaction
        transaction.on_commit(
            lambda: ClientNotificationService.notify_profile_created(instance)
        )


@receiver(post_save, sender=ProfileStatusHistory)
def notify_client_on_status_change(sender, instance, created, **kwargs):
    """
    Envía notificación al cliente cuando cambia el estado del perfil
    
    Args:
        sender: Modelo ProfileStatusHistory
        instance: Instancia del historial de cambio
        created: True si es nuevo
        kwargs: Argumentos adicionales
    """
    if created:
        logger.info(
            f"✅ Cambio de estado en perfil #{instance.profile.id}: "
            f"{instance.from_status} → {instance.to_status}, "
            f"programando notificación al cliente"
        )
        
        # Usar transaction.on_commit para asegurar que el cambio esté guardado
        from django.db import transaction
        transaction.on_commit(
            lambda: ClientNotificationService.notify_profile_status_changed(
                profile=instance.profile,
                old_status=instance.from_status,
                new_status=instance.to_status,
                notes=instance.notes or ''
            )
        )