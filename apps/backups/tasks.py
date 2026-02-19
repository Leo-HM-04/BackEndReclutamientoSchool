"""
Tareas asincronas de Celery para respaldos
"""
import logging
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, name='apps.backups.tasks.run_backup_task')
def run_backup_task(self, backup_id: int):
    """
    Ejecuta un respaldo en segundo plano.
    """
    from .models import BackupLog
    from .services import create_backup, get_disk_usage
    from .email_service import notify_backup_success, notify_backup_failed, notify_disk_warning

    try:
        backup = BackupLog.objects.get(id=backup_id)
    except BackupLog.DoesNotExist:
        logger.error(f"BackupLog {backup_id} no encontrado")
        return

    backup = create_backup(backup)

    # Notificaciones por email
    if backup.notify_email:
        if backup.status == BackupLog.BackupStatus.SUCCESS:
            notify_backup_success(backup)
        elif backup.status == BackupLog.BackupStatus.FAILED:
            notify_backup_failed(backup)

    # Verificar espacio en disco
    try:
        disk = get_disk_usage()
        if disk['disk_percent'] > 85:
            notify_disk_warning(backup, disk)
    except Exception:
        pass

    return {
        'backup_id': backup.id,
        'status': backup.status,
    }


@shared_task(bind=True, name='apps.backups.tasks.run_restore_task')
def run_restore_task(self, source_backup_id: int, restore_log_id: int):
    """
    Restaura la base de datos en segundo plano.
    """
    from .models import BackupLog
    from .services import restore_backup
    from .email_service import notify_restore_success

    try:
        source = BackupLog.objects.get(id=source_backup_id)
        restore_log = BackupLog.objects.get(id=restore_log_id)
    except BackupLog.DoesNotExist:
        logger.error(f"BackupLog no encontrado: source={source_backup_id}, restore={restore_log_id}")
        return

    restore_log = restore_backup(source, restore_log)

    if restore_log.status == BackupLog.BackupStatus.SUCCESS:
        notify_restore_success(restore_log)

    return {
        'restore_log_id': restore_log.id,
        'status': restore_log.status,
    }


@shared_task(name='apps.backups.tasks.scheduled_backup')
def scheduled_backup():
    """
    Tarea programada para respaldos automaticos.
    Ejecuta un respaldo completo con notificacion.
    """
    from .models import BackupLog
    from .services import create_backup
    from .email_service import notify_backup_success, notify_backup_failed

    backup = BackupLog.objects.create(
        backup_type=BackupLog.BackupType.FULL,
        operation=BackupLog.BackupOperation.BACKUP,
        notify_email=True,
        notes='Respaldo automatico programado',
    )

    backup = create_backup(backup)

    if backup.status == BackupLog.BackupStatus.SUCCESS:
        notify_backup_success(backup)
    else:
        notify_backup_failed(backup)

    return {'backup_id': backup.id, 'status': backup.status}


@shared_task(name='apps.backups.tasks.cleanup_old_backups_task')
def cleanup_old_backups_task(retention_days=30):
    """
    Limpia respaldos antiguos.
    """
    from .services import cleanup_old_backups
    deleted = cleanup_old_backups(retention_days)
    logger.info(f"Limpieza de respaldos: {deleted} eliminados")
    return {'deleted': deleted}
