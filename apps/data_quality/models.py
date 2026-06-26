"""
Modelos del módulo Data Quality.

Persisten:
  • ImportJob       — corridas de importación (CSV/XLSX) con auditoría
  • CleaningScan    — escaneos de calidad ejecutados sobre una entidad
  • DataQualityIssue— problemas individuales detectados por un scan
  • KDDRun          — corridas explícitas del pipeline KDD

Todos heredan ObjectIdAutoField vía AppConfig para coexistir con
django-mongodb-backend.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


# ════════════════════════════════════════════════════════════════════
# Constantes compartidas
# ════════════════════════════════════════════════════════════════════

ENTITY_CANDIDATE = 'candidate'
ENTITY_CLIENT = 'client'
ENTITY_PROFILE = 'profile'

ENTITY_CHOICES = [
    (ENTITY_CANDIDATE, 'Candidate'),
    (ENTITY_CLIENT, 'Client'),
    (ENTITY_PROFILE, 'Profile'),
]

NULL_STRATEGY_DROP = 'drop_nulls'
NULL_STRATEGY_KEEP = 'keep_and_flag'
NULL_STRATEGY_IMPUTE = 'impute_defaults'

NULL_STRATEGY_CHOICES = [
    (NULL_STRATEGY_DROP, 'Drop rows with nulls'),
    (NULL_STRATEGY_KEEP, 'Keep nulls and flag them'),
    (NULL_STRATEGY_IMPUTE, 'Impute safe defaults'),
]

JOB_STATUS_PENDING = 'pending'
JOB_STATUS_RUNNING = 'running'
JOB_STATUS_COMPLETED = 'completed'
JOB_STATUS_FAILED = 'failed'
JOB_STATUS_CANCELLED = 'cancelled'

JOB_STATUS_CHOICES = [
    (JOB_STATUS_PENDING, 'Pending'),
    (JOB_STATUS_RUNNING, 'Running'),
    (JOB_STATUS_COMPLETED, 'Completed'),
    (JOB_STATUS_FAILED, 'Failed'),
    (JOB_STATUS_CANCELLED, 'Cancelled'),
]

ISSUE_SEVERITY_INFO = 'info'
ISSUE_SEVERITY_WARNING = 'warning'
ISSUE_SEVERITY_ERROR = 'error'
ISSUE_SEVERITY_CRITICAL = 'critical'

ISSUE_SEVERITY_CHOICES = [
    (ISSUE_SEVERITY_INFO, 'Info'),
    (ISSUE_SEVERITY_WARNING, 'Warning'),
    (ISSUE_SEVERITY_ERROR, 'Error'),
    (ISSUE_SEVERITY_CRITICAL, 'Critical'),
]

# Tipos canónicos de problema. Cualquier valor extra se acepta como string.
ISSUE_TYPE_MISSING_REQUIRED = 'missing_required'
ISSUE_TYPE_INVALID_EMAIL = 'invalid_email'
ISSUE_TYPE_INVALID_PHONE = 'invalid_phone'
ISSUE_TYPE_DUPLICATE_EXACT = 'duplicate_exact'
ISSUE_TYPE_DUPLICATE_PROBABLE = 'duplicate_probable'
ISSUE_TYPE_MOJIBAKE = 'mojibake_detected'
ISSUE_TYPE_OUT_OF_RANGE = 'out_of_range'
ISSUE_TYPE_UNNORMALIZED = 'unnormalized_text'


# ════════════════════════════════════════════════════════════════════
# ImportJob — auditoría de importaciones
# ════════════════════════════════════════════════════════════════════

class ImportJob(models.Model):
    """
    Una corrida de importación CSV/XLSX. Persiste:
      • archivo origen, usuario, timestamps
      • entidad destino (candidate / client / profile)
      • estrategia de nulos elegida
      • mapeo de columnas
      • contadores (filas, creadas, actualizadas, omitidas, erróneas)
      • resumen de errores y trazabilidad
    """

    entity = models.CharField(max_length=32, choices=ENTITY_CHOICES)
    status = models.CharField(
        max_length=20, choices=JOB_STATUS_CHOICES, default=JOB_STATUS_PENDING
    )

    source_filename = models.CharField(max_length=255)
    source_format = models.CharField(
        max_length=10,
        choices=[('csv', 'CSV'), ('xlsx', 'XLSX')],
    )

    # Configuración de la corrida
    column_mapping = models.JSONField(
        default=dict,
        help_text='Mapa de columna en archivo → campo del modelo Django.',
    )
    null_strategy = models.CharField(
        max_length=32,
        choices=NULL_STRATEGY_CHOICES,
        default=NULL_STRATEGY_KEEP,
    )
    dedupe_policy = models.CharField(
        max_length=20,
        choices=[
            ('skip', 'Skip duplicates'),
            ('update', 'Update existing'),
        ],
        default='skip',
    )

    # Resultados
    rows_total = models.IntegerField(default=0)
    rows_created = models.IntegerField(default=0)
    rows_updated = models.IntegerField(default=0)
    rows_skipped = models.IntegerField(default=0)
    rows_errors = models.IntegerField(default=0)

    # Resumen estructurado de errores (lista de {row, field, message})
    errors_summary = models.JSONField(default=list, blank=True)

    # Auditoría
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='import_jobs_created',
    )
    created_at = models.DateTimeField(default=timezone.now)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    elapsed_seconds = models.FloatField(default=0.0)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Import Job'
        verbose_name_plural = 'Import Jobs'

    def __str__(self):
        return f'ImportJob({self.entity}, {self.status}, {self.source_filename})'


# ════════════════════════════════════════════════════════════════════
# CleaningScan — escaneo de calidad sobre una entidad
# ════════════════════════════════════════════════════════════════════

class CleaningScan(models.Model):
    """
    Un escaneo de calidad de datos sobre una entidad existente del
    sistema. No modifica datos (read-only). Persiste métricas globales
    y se asocia a los DataQualityIssue detectados.
    """

    entity = models.CharField(max_length=32, choices=ENTITY_CHOICES)
    status = models.CharField(
        max_length=20, choices=JOB_STATUS_CHOICES, default=JOB_STATUS_PENDING
    )

    # Resumen
    total_records = models.IntegerField(default=0)
    issues_total = models.IntegerField(default=0)
    completeness_pct = models.FloatField(
        default=100.0,
        help_text='% de campos críticos completos en promedio.',
    )

    # Conteos por tipo de issue (diccionario libre {tipo: cantidad})
    issue_counts_by_type = models.JSONField(default=dict, blank=True)
    # Conteos por severidad
    issue_counts_by_severity = models.JSONField(default=dict, blank=True)

    # Configuración usada
    config = models.JSONField(default=dict, blank=True)

    # Auditoría
    triggered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='cleaning_scans_triggered',
    )
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    elapsed_seconds = models.FloatField(default=0.0)

    class Meta:
        ordering = ['-started_at']
        verbose_name = 'Cleaning Scan'
        verbose_name_plural = 'Cleaning Scans'

    def __str__(self):
        return f'CleaningScan({self.entity}, {self.status}, issues={self.issues_total})'


# ════════════════════════════════════════════════════════════════════
# DataQualityIssue — un problema concreto detectado
# ════════════════════════════════════════════════════════════════════

class DataQualityIssue(models.Model):
    """
    Un problema concreto detectado por un scan o por un import.
    Apunta opcionalmente al registro origen (id del candidato/cliente
    como string para evitar acoplamiento por FK al ser MongoDB).
    """

    scan = models.ForeignKey(
        CleaningScan,
        on_delete=models.CASCADE,
        related_name='issues',
        null=True,
        blank=True,
    )
    import_job = models.ForeignKey(
        ImportJob,
        on_delete=models.CASCADE,
        related_name='issues',
        null=True,
        blank=True,
    )

    entity = models.CharField(max_length=32, choices=ENTITY_CHOICES)
    entity_object_id = models.CharField(
        max_length=64, blank=True,
        help_text='id (string) del objeto afectado, vacío para filas de import.',
    )
    row_number = models.IntegerField(
        null=True, blank=True,
        help_text='Número de fila (1-based) en el archivo origen, si aplica.',
    )

    issue_type = models.CharField(max_length=64)
    severity = models.CharField(
        max_length=20,
        choices=ISSUE_SEVERITY_CHOICES,
        default=ISSUE_SEVERITY_WARNING,
    )
    field_name = models.CharField(max_length=128, blank=True)
    message = models.CharField(max_length=512)
    suggested_fix = models.CharField(max_length=512, blank=True)
    raw_value = models.TextField(blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['entity', 'issue_type']),
            models.Index(fields=['severity']),
            models.Index(fields=['resolved']),
        ]
        verbose_name = 'Data Quality Issue'
        verbose_name_plural = 'Data Quality Issues'

    def __str__(self):
        return f'{self.severity}/{self.issue_type} on {self.entity}#{self.entity_object_id}'


# ════════════════════════════════════════════════════════════════════
# KDDRun — pipeline KDD explícito y reutilizable
# ════════════════════════════════════════════════════════════════════

KDD_STEP_SELECTION = 'selection'
KDD_STEP_CLEANING = 'cleaning'
KDD_STEP_TRANSFORMATION = 'transformation'
KDD_STEP_MINING = 'data_mining'
KDD_STEP_EVALUATION = 'evaluation'

KDD_STEP_CHOICES = [
    (KDD_STEP_SELECTION, 'Selection'),
    (KDD_STEP_CLEANING, 'Cleaning'),
    (KDD_STEP_TRANSFORMATION, 'Transformation'),
    (KDD_STEP_MINING, 'Data Mining'),
    (KDD_STEP_EVALUATION, 'Evaluation / Presentation'),
]


class KDDRun(models.Model):
    """
    Corrida explícita del pipeline KDD aplicada al dataset de candidatos
    (o similar). Persiste parámetros, estado y resultados por paso.

    Cada paso reporta:
      • duración
      • cuenta de filas antes/después
      • notas (limpieza aplicada, métrica, etc.)
    """

    entity = models.CharField(max_length=32, choices=ENTITY_CHOICES, default=ENTITY_CANDIDATE)
    algorithm = models.CharField(
        max_length=64,
        choices=[
            ('regression', 'Regresión Lineal'),
            ('decision_tree', 'Árbol de Decisión'),
            ('kmeans', 'K-Means'),
            ('quality_only', 'Solo Calidad (sin mining)'),
        ],
        default='quality_only',
    )

    status = models.CharField(
        max_length=20, choices=JOB_STATUS_CHOICES, default=JOB_STATUS_PENDING
    )
    null_strategy = models.CharField(
        max_length=32, choices=NULL_STRATEGY_CHOICES,
        default=NULL_STRATEGY_KEEP,
    )
    params = models.JSONField(default=dict, blank=True)

    # Resumen por paso (lista de dicts)
    step_results = models.JSONField(default=list, blank=True)

    # Resumen global / outcome
    summary = models.JSONField(default=dict, blank=True)

    triggered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='kdd_runs_triggered',
    )
    started_at = models.DateTimeField(default=timezone.now)
    finished_at = models.DateTimeField(null=True, blank=True)
    elapsed_seconds = models.FloatField(default=0.0)

    class Meta:
        ordering = ['-started_at']
        verbose_name = 'KDD Run'
        verbose_name_plural = 'KDD Runs'

    def __str__(self):
        return f'KDDRun({self.algorithm}, {self.status})'
