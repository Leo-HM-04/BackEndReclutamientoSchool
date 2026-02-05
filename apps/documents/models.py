"""
Modelos para la gestión de Documentos y Generación de PDFs
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.profiles.models import Profile
from apps.candidates.models import Candidate

User = get_user_model()


class DocumentTemplate(models.Model):
    """
    Plantillas para generar diferentes tipos de documentos PDF
    """
    
    # Tipos de documento
    TYPE_PROFILE = 'profile'  # Perfil de reclutamiento
    TYPE_CANDIDATE_REPORT = 'candidate_report'  # Reporte de candidato
    TYPE_COMPARISON = 'comparison'  # Comparación de candidatos
    TYPE_FINAL_REPORT = 'final_report'  # Reporte final
    TYPE_CLIENT_REPORT = 'client_report'  # Reporte para cliente
    TYPE_CUSTOM = 'custom'  # Personalizado
    
    TYPE_CHOICES = [
        (TYPE_PROFILE, 'Perfil de Reclutamiento'),
        (TYPE_CANDIDATE_REPORT, 'Reporte de Candidato'),
        (TYPE_COMPARISON, 'Comparación de Candidatos'),
        (TYPE_FINAL_REPORT, 'Reporte Final'),
        (TYPE_CLIENT_REPORT, 'Reporte para Cliente'),
        (TYPE_CUSTOM, 'Personalizado'),
    ]
    
    # Campos básicos
    name = models.CharField(
        max_length=200,
        verbose_name='Nombre de la Plantilla'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )
    document_type = models.CharField(
        max_length=50,
        choices=TYPE_CHOICES,
        default=TYPE_CUSTOM,
        verbose_name='Tipo de Documento'
    )
    
    # Configuración de la plantilla
    header_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Texto del Encabezado'
    )
    footer_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Texto del Pie de Página'
    )
    logo = models.ImageField(
        upload_to='templates/logos/',
        blank=True,
        null=True,
        verbose_name='Logo de la Empresa'
    )
    
    # Configuración de estilo (JSON)
    # Ejemplo: {"font": "Helvetica", "color": "#333333", "margins": {"top": 50, "bottom": 50}}
    style_config = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Configuración de Estilo'
    )
    
    # Secciones a incluir (JSON)
    # Ejemplo: ["company_info", "position_details", "requirements", "skills"]
    sections = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Secciones del Documento'
    )
    
    # Estado
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )
    is_default = models.BooleanField(
        default=False,
        verbose_name='Plantilla por Defecto'
    )
    
    # Auditoría
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_templates',
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización'
    )
    
    class Meta:
        verbose_name = 'Plantilla de Documento'
        verbose_name_plural = 'Plantillas de Documentos'
        ordering = ['document_type', 'name']
        indexes = [
            models.Index(fields=['document_type', 'is_active']),
            models.Index(fields=['is_default']),
        ]
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Si se marca como default, desmarcar las otras del mismo tipo
        if self.is_default:
            DocumentTemplate.objects.filter(
                document_type=self.document_type,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class GeneratedDocument(models.Model):
    """
    Documentos PDF generados por el sistema
    """
    
    # Estados del documento
    STATUS_PENDING = 'pending'
    STATUS_GENERATING = 'generating'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_GENERATING, 'Generando'),
        (STATUS_COMPLETED, 'Completado'),
        (STATUS_FAILED, 'Fallido'),
    ]
    
    # Campos básicos
    title = models.CharField(
        max_length=200,
        verbose_name='Título del Documento'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )
    
    # Plantilla utilizada
    template = models.ForeignKey(
        DocumentTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_documents',
        verbose_name='Plantilla'
    )
    
    # Relaciones opcionales
    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='generated_documents',  # Cambiado para evitar conflicto con ProfileDocument
        verbose_name='Perfil Relacionado'
    )
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='generated_documents',  # Cambiado para evitar conflicto con CandidateDocument
        verbose_name='Candidato Relacionado'
    )
    
    # Datos personalizados para el documento (JSON)
    # Contiene toda la información que se usará para generar el PDF
    custom_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Datos Personalizados'
    )
    
    # Archivo generado
    file = models.FileField(
        upload_to='generated_documents/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='Archivo PDF'
    )
    file_size = models.IntegerField(
        default=0,
        verbose_name='Tamaño del Archivo (bytes)'
    )
    
    # Estado y control
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name='Estado'
    )
    error_message = models.TextField(
        blank=True,
        verbose_name='Mensaje de Error'
    )
    
    # Estadísticas
    generation_time = models.FloatField(
        default=0,
        verbose_name='Tiempo de Generación (segundos)'
    )
    download_count = models.IntegerField(
        default=0,
        verbose_name='Número de Descargas'
    )
    last_downloaded_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Última Descarga'
    )
    
    # Versionamiento
    version = models.IntegerField(
        default=1,
        verbose_name='Versión'
    )
    parent_document = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='versions',
        verbose_name='Documento Padre'
    )
    
    # Auditoría
    generated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_documents',
        verbose_name='Generado por'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Generación'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización'
    )
    
    class Meta:
        verbose_name = 'Documento Generado'
        verbose_name_plural = 'Documentos Generados'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['profile']),
            models.Index(fields=['candidate']),
            models.Index(fields=['generated_by', '-created_at']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"
    
    def increment_download_count(self):
        """Incrementa el contador de descargas"""
        from django.utils import timezone
        self.download_count += 1
        self.last_downloaded_at = timezone.now()
        self.save(update_fields=['download_count', 'last_downloaded_at'])
    
    def create_new_version(self, user):
        """Crea una nueva versión del documento"""
        new_version = GeneratedDocument.objects.create(
            title=self.title,
            description=self.description,
            template=self.template,
            profile=self.profile,
            candidate=self.candidate,
            custom_data=self.custom_data,
            version=self.version + 1,
            parent_document=self.parent_document or self,
            generated_by=user
        )
        return new_version


class DocumentSection(models.Model):
    """
    Secciones reutilizables para documentos
    Permite crear bloques de contenido predefinidos
    """
    
    # Campos básicos
    name = models.CharField(
        max_length=200,
        verbose_name='Nombre de la Sección'
    )
    code = models.SlugField(
        max_length=100,
        unique=True,
        verbose_name='Código'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Descripción'
    )
    
    # Contenido de la sección (puede ser HTML o Markdown)
    content = models.TextField(
        verbose_name='Contenido'
    )
    
    # Configuración
    order = models.IntegerField(
        default=0,
        verbose_name='Orden'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )
    
    # Variables disponibles en esta sección (JSON)
    # Ejemplo: ["company_name", "position_title", "salary_range"]
    available_variables = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Variables Disponibles'
    )
    
    # Auditoría
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización'
    )
    
    class Meta:
        verbose_name = 'Sección de Documento'
        verbose_name_plural = 'Secciones de Documentos'
        ordering = ['order', 'name']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class DocumentLog(models.Model):
    """
    Log de actividades relacionadas con documentos
    """
    
    # Tipos de acción
    ACTION_GENERATED = 'generated'
    ACTION_DOWNLOADED = 'downloaded'
    ACTION_SHARED = 'shared'
    ACTION_DELETED = 'deleted'
    ACTION_REGENERATED = 'regenerated'
    
    ACTION_CHOICES = [
        (ACTION_GENERATED, 'Generado'),
        (ACTION_DOWNLOADED, 'Descargado'),
        (ACTION_SHARED, 'Compartido'),
        (ACTION_DELETED, 'Eliminado'),
        (ACTION_REGENERATED, 'Regenerado'),
    ]
    
    # Campos
    document = models.ForeignKey(
        GeneratedDocument,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name='Documento'
    )
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
        verbose_name='Acción'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Usuario'
    )
    details = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Detalles'
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='Dirección IP'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha'
    )
    
    class Meta:
        verbose_name = 'Log de Documento'
        verbose_name_plural = 'Logs de Documentos'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['document', '-created_at']),
            models.Index(fields=['action']),
        ]
    
    def __str__(self):
        return f"{self.document.title} - {self.get_action_display()} por {self.user}"


class DocumentShareLink(models.Model):
    """
    Enlaces públicos para que candidatos suban sus documentos
    
    Permite a reclutadores generar links seguros para que candidatos
    suban documentos específicos sin necesidad de autenticarse.
    """
    
    # Estados del link
    STATUS_ACTIVE = 'active'
    STATUS_EXPIRED = 'expired'
    STATUS_REVOKED = 'revoked'
    STATUS_COMPLETED = 'completed'
    
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Activo'),
        (STATUS_EXPIRED, 'Expirado'),
        (STATUS_REVOKED, 'Revocado'),
        (STATUS_COMPLETED, 'Completado'),
    ]
    
    # Token único seguro (32 bytes = 64 caracteres hex)
    token = models.CharField(
        max_length=64,
        unique=True,
        verbose_name='Token de Acceso',
        help_text='Token único de acceso al link'
    )
    
    # Candidato al que se le solicitan los documentos
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='document_share_links',
        verbose_name='Candidato'
    )
    
    # Tipos de documentos solicitados (JSON array)
    # Ejemplo: ["ine_pasaporte", "curp", "comprobante_domicilio"]
    requested_document_types = models.JSONField(
        default=list,
        verbose_name='Tipos de Documentos Solicitados',
        help_text='Lista de tipos de documentos que el candidato debe subir'
    )
    
    # Documentos subidos a través de este link (JSON array de IDs)
    uploaded_documents = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Documentos Subidos',
        help_text='IDs de los documentos subidos por este link'
    )
    
    # Estado del link
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ACTIVE,
        verbose_name='Estado'
    )
    
    # Configuración de expiración
    expires_at = models.DateTimeField(
        verbose_name='Fecha de Expiración',
        help_text='El link dejará de funcionar después de esta fecha'
    )
    
    # Mensaje personalizado para el candidato
    message = models.TextField(
        blank=True,
        verbose_name='Mensaje para el Candidato',
        help_text='Instrucciones o mensaje adicional para el candidato'
    )
    
    # Configuración adicional (JSON)
    config = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Configuración',
        help_text='Configuración adicional del link'
    )
    
    # Auditoría
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_document_share_links',
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización'
    )
    
    # Rastreo de uso
    access_count = models.IntegerField(
        default=0,
        verbose_name='Número de Accesos'
    )
    last_accessed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Último Acceso'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Completado'
    )
    
    class Meta:
        verbose_name = 'Link de Documentos Compartido'
        verbose_name_plural = 'Links de Documentos Compartidos'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['status']),
            models.Index(fields=['candidate']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"Link para {self.candidate.full_name} - {self.get_status_display()}"
    
    def save(self, *args, **kwargs):
        # Generar token si no existe
        if not self.token:
            import secrets
            self.token = secrets.token_hex(32)
        super().save(*args, **kwargs)
    
    @property
    def is_expired(self):
        """Verifica si el link ha expirado"""
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    @property
    def is_usable(self):
        """Verifica si el link puede ser usado"""
        return self.status == self.STATUS_ACTIVE and not self.is_expired
    
    @property
    def progress_percentage(self):
        """Calcula el porcentaje de documentos subidos"""
        if not self.requested_document_types:
            return 0
        uploaded_count = len(self.uploaded_documents) if self.uploaded_documents else 0
        return int((uploaded_count / len(self.requested_document_types)) * 100)
    
    @property
    def pending_document_types(self):
        """Retorna los tipos de documentos pendientes por subir"""
        if not self.requested_document_types:
            return []
        uploaded_types = []
        from apps.candidates.models import CandidateDocument
        for doc_id in (self.uploaded_documents or []):
            try:
                doc = CandidateDocument.objects.get(id=doc_id)
                uploaded_types.append(doc.document_type)
            except CandidateDocument.DoesNotExist:
                pass
        return [dt for dt in self.requested_document_types if dt not in uploaded_types]
    
    def increment_access_count(self):
        """Incrementa el contador de accesos"""
        from django.utils import timezone
        self.access_count += 1
        self.last_accessed_at = timezone.now()
        self.save(update_fields=['access_count', 'last_accessed_at'])
    
    def mark_as_completed(self):
        """Marca el link como completado"""
        from django.utils import timezone
        self.status = self.STATUS_COMPLETED
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'completed_at', 'updated_at'])
    
    def revoke(self):
        """Revoca el link"""
        self.status = self.STATUS_REVOKED
        self.save(update_fields=['status', 'updated_at'])
    
    def check_and_update_expiration(self):
        """Verifica y actualiza el estado si ha expirado"""
        if self.status == self.STATUS_ACTIVE and self.is_expired:
            self.status = self.STATUS_EXPIRED
            self.save(update_fields=['status', 'updated_at'])
            return True
        return False