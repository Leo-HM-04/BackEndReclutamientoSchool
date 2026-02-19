"""
Modelos para el sistema de respaldos de base de datos
"""
from django.db import models
from django.conf import settings


class BackupLog(models.Model):
    """Registro de respaldos realizados"""

    class BackupType(models.TextChoices):
        FULL = 'full', 'Completo'
        INCREMENTAL = 'incremental', 'Incremental'
        DIFFERENTIAL = 'differential', 'Diferencial'

    class BackupOperation(models.TextChoices):
        BACKUP = 'backup', 'Respaldo'
        RESTORE = 'restore', 'Restauracion'

    class BackupStatus(models.TextChoices):
        STARTED = 'started', 'Iniciado'
        IN_PROGRESS = 'in_progress', 'En Proceso'
        SUCCESS = 'success', 'Exitoso'
        FAILED = 'failed', 'Fallido'
        VERIFIED = 'verified', 'Verificado'

    backup_type = models.CharField(
        max_length=20,
        choices=BackupType.choices,
        default=BackupType.FULL,
        verbose_name='Tipo de respaldo',
    )
    operation = models.CharField(
        max_length=20,
        choices=BackupOperation.choices,
        default=BackupOperation.BACKUP,
        verbose_name='Operacion',
    )
    file_path = models.CharField(max_length=500, blank=True, verbose_name='Ruta del archivo')
    file_name = models.CharField(max_length=255, blank=True, verbose_name='Nombre del archivo')
    size_bytes = models.BigIntegerField(default=0, verbose_name='Tamano en bytes')
    hash_sha256 = models.CharField(max_length=64, blank=True, verbose_name='Hash SHA-256')
    status = models.CharField(
        max_length=20,
        choices=BackupStatus.choices,
        default=BackupStatus.STARTED,
        verbose_name='Estado',
    )
    executed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='backups',
        verbose_name='Ejecutado por',
    )
    started_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha inicio')
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name='Fecha fin')
    records_count = models.IntegerField(null=True, blank=True, verbose_name='Registros respaldados')
    tables_count = models.IntegerField(null=True, blank=True, verbose_name='Tablas respaldadas')
    notes = models.TextField(blank=True, verbose_name='Observaciones')
    error_message = models.TextField(blank=True, verbose_name='Mensaje de error')
    notify_email = models.BooleanField(default=False, verbose_name='Notificar por email')

    class Meta:
        db_table = 'backups_log'
        ordering = ['-started_at']
        verbose_name = 'Respaldo'
        verbose_name_plural = 'Respaldos'
        indexes = [
            models.Index(fields=['backup_type', 'started_at'], name='idx_backup_type_date'),
            models.Index(fields=['status'], name='idx_backup_status'),
            models.Index(fields=['executed_by'], name='idx_backup_user'),
        ]

    def __str__(self):
        return f"{self.get_backup_type_display()} - {self.started_at:%Y-%m-%d %H:%M} - {self.get_status_display()}"

    @property
    def size_display(self):
        """Tamano legible para humanos"""
        if self.size_bytes < 1024:
            return f"{self.size_bytes} B"
        elif self.size_bytes < 1024 * 1024:
            return f"{self.size_bytes / 1024:.1f} KB"
        elif self.size_bytes < 1024 * 1024 * 1024:
            return f"{self.size_bytes / (1024 * 1024):.2f} MB"
        return f"{self.size_bytes / (1024 * 1024 * 1024):.2f} GB"

    @property
    def duration_seconds(self):
        """Duracion en segundos"""
        if self.finished_at and self.started_at:
            return (self.finished_at - self.started_at).total_seconds()
        return None

    @property
    def duration_display(self):
        """Duracion legible"""
        secs = self.duration_seconds
        if secs is None:
            return 'N/A'
        if secs < 60:
            return f"{secs:.1f}s"
        mins = int(secs // 60)
        remaining = secs % 60
        return f"{mins}m {remaining:.0f}s"
