"""
Modelos para la gestión de Candidatos
"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.profiles.models import Profile

User = get_user_model()


class Candidate(models.Model):
    """
    Modelo principal para Candidatos
    Representa una persona que aplica a una o más posiciones
    """
    
    # Estados del candidato
    STATUS_NEW = 'new'  # Nuevo
    STATUS_SCREENING = 'screening'  # En revisión inicial
    STATUS_QUALIFIED = 'qualified'  # Calificado
    STATUS_INTERVIEW = 'interview'  # En entrevista
    STATUS_OFFER = 'offer'  # Oferta extendida
    STATUS_HIRED = 'hired'  # Contratado
    STATUS_REJECTED = 'rejected'  # Rechazado
    STATUS_WITHDRAWN = 'withdrawn'  # Retirado
    
    STATUS_CHOICES = [
        (STATUS_NEW, 'Nuevo'),
        (STATUS_SCREENING, 'En Revisión'),
        (STATUS_QUALIFIED, 'Calificado'),
        (STATUS_INTERVIEW, 'En Entrevista'),
        (STATUS_OFFER, 'Oferta Extendida'),
        (STATUS_HIRED, 'Contratado'),
        (STATUS_REJECTED, 'Rechazado'),
        (STATUS_WITHDRAWN, 'Retirado'),
    ]
    
    # Información personal
    first_name = models.CharField(
        max_length=100,
        verbose_name='Nombre(s)'
    )
    last_name = models.CharField(
        max_length=100,
        verbose_name='Apellido(s)'
    )
    email = models.EmailField(
        unique=True,
        verbose_name='Correo Electrónico'
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Teléfono'
    )
    alternative_phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Teléfono Alternativo'
    )
    
    # Ubicación
    city = models.CharField(
        max_length=100,
        verbose_name='Ciudad'
    )
    state = models.CharField(
        max_length=100,
        verbose_name='Estado'
    )
    country = models.CharField(
        max_length=100,
        default='México',
        verbose_name='País'
    )
    address = models.TextField(
        blank=True,
        verbose_name='Dirección Completa'
    )
    
    # Información profesional
    current_position = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Posición Actual'
    )
    current_company = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Empresa Actual'
    )
    years_of_experience = models.IntegerField(
        default=0,
        verbose_name='Años de Experiencia'
    )
    education_level = models.CharField(
        max_length=100,
        verbose_name='Nivel de Estudios'
    )
    university = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Universidad'
    )
    degree = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Carrera/Título'
    )
    
    # Historial laboral y educativo (JSON arrays para múltiples entradas)
    work_history = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Historial Laboral',
        help_text='Lista de experiencias laborales [{position, company, years}]'
    )
    education_history = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Historial Educativo',
        help_text='Lista de educación [{level, university, degree}]'
    )
    
    # Habilidades y competencias (JSON field)
    skills = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Habilidades',
        help_text='Lista de habilidades del candidato'
    )
    languages = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Idiomas',
        help_text='Lista de idiomas con nivel'
    )
    certifications = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Certificaciones',
        help_text='Lista de certificaciones'
    )
    
    # Expectativas salariales
    salary_expectation_min = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Expectativa Salarial Mínima'
    )
    salary_expectation_max = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Expectativa Salarial Máxima'
    )
    salary_currency = models.CharField(
        max_length=3,
        default='MXN',
        verbose_name='Moneda'
    )
    
    # Perfiles a los que aplica
    profiles = models.ManyToManyField(
        Profile,
        through='CandidateProfile',
        related_name='candidates',
        verbose_name='Perfiles'
    )
    
    # Gestión
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        verbose_name='Estado'
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_candidates',
        verbose_name='Asignado a'
    )
    source = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Fuente de Reclutamiento',
        help_text='Ej: LinkedIn, Portal de empleo, Referido, etc.'
    )
    
    # Análisis de IA (generado por Claude)
    ai_summary = models.TextField(
        blank=True,
        verbose_name='Resumen generado por IA'
    )
    ai_match_score = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Puntuación de Coincidencia IA',
        help_text='Puntuación de 0 a 100'
    )
    ai_analysis = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Análisis Completo de IA',
        help_text='Análisis detallado generado por IA'
    )
    
    # Notas internas
    internal_notes = models.TextField(
        blank=True,
        verbose_name='Notas Internas'
    )
    
    # Disponibilidad
    available_from = models.DateField(
        null=True,
        blank=True,
        verbose_name='Disponible desde'
    )
    notice_period_days = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Días de Preaviso'
    )
    
    # Redes sociales
    linkedin_url = models.URLField(
        blank=True,
        verbose_name='LinkedIn'
    )
    portfolio_url = models.URLField(
        blank=True,
        verbose_name='Portafolio'
    )
    github_url = models.URLField(
        blank=True,
        verbose_name='GitHub'
    )
    
    # Metadatos
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_candidates',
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
        verbose_name = 'Candidato'
        verbose_name_plural = 'Candidatos'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['last_name', 'first_name']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def full_name(self):
        """Retorna el nombre completo"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def salary_expectation_range(self):
        """Retorna el rango salarial esperado formateado"""
        if self.salary_expectation_min and self.salary_expectation_max:
            return f"${self.salary_expectation_min:,.2f} - ${self.salary_expectation_max:,.2f} {self.salary_currency}"
        return "No especificado"
    
    @property
    def active_applications(self):
        """Cuenta las aplicaciones activas"""
        return self.candidate_profiles.exclude(
            status__in=['rejected', 'withdrawn']
        ).count()


class CandidateProfile(models.Model):
    """
    Modelo intermedio para la relación Candidato-Perfil
    Representa una aplicación específica de un candidato a un perfil
    """
    
    # Estados de la aplicación
    STATUS_APPLIED = 'applied'  # Aplicó
    STATUS_SCREENING = 'screening'  # En revisión
    STATUS_SHORTLISTED = 'shortlisted'  # Pre-seleccionado
    STATUS_INTERVIEW_SCHEDULED = 'interview_scheduled'  # Entrevista agendada
    STATUS_INTERVIEWED = 'interviewed'  # Entrevistado
    STATUS_OFFERED = 'offered'  # Oferta extendida
    STATUS_ACCEPTED = 'accepted'  # Oferta aceptada
    STATUS_REJECTED = 'rejected'  # Rechazado
    STATUS_WITHDRAWN = 'withdrawn'  # Retirado
    
    STATUS_CHOICES = [
        (STATUS_APPLIED, 'Aplicó'),
        (STATUS_SCREENING, 'En Revisión'),
        (STATUS_SHORTLISTED, 'Pre-seleccionado'),
        (STATUS_INTERVIEW_SCHEDULED, 'Entrevista Agendada'),
        (STATUS_INTERVIEWED, 'Entrevistado'),
        (STATUS_OFFERED, 'Oferta Extendida'),
        (STATUS_ACCEPTED, 'Oferta Aceptada'),
        (STATUS_REJECTED, 'Rechazado'),
        (STATUS_WITHDRAWN, 'Retirado'),
    ]
    
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='candidate_profiles',
        verbose_name='Candidato'
    )
    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='profile_candidates',
        verbose_name='Perfil'
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_APPLIED,
        verbose_name='Estado de la Aplicación'
    )
    
    # Puntuación y evaluación
    match_percentage = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='Porcentaje de Coincidencia',
        help_text='0-100'
    )
    overall_rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Calificación General',
        help_text='0.00 - 5.00'
    )
    
    # Notas específicas para esta aplicación
    notes = models.TextField(
        blank=True,
        verbose_name='Notas'
    )
    rejection_reason = models.TextField(
        blank=True,
        verbose_name='Razón de Rechazo'
    )
    
    # Fechas importantes
    applied_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Aplicación'
    )
    interview_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Entrevista'
    )
    offer_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Oferta'
    )
    
    class Meta:
        verbose_name = 'Aplicación de Candidato'
        verbose_name_plural = 'Aplicaciones de Candidatos'
        unique_together = ['candidate', 'profile']
        ordering = ['-applied_at']
    
    def __str__(self):
        return f"{self.candidate.full_name} → {self.profile.position_title}"


class CandidateDocument(models.Model):
    """
    Modelo para documentos de candidatos (expediente completo)
    Incluye documentos de:
    - Sección 1: Documentación (estudios, exámenes)
    - Sección 2: Información Personal (INE, CURP, etc.)
    - Sección 3: Información de Grado Académico (título, cédula, CV)
    """
    
    # ==== SECCIÓN 1: DOCUMENTACIÓN ====
    DOCUMENT_TYPE_ESTUDIO_SOCIOECONOMICO = 'estudio_socioeconomico'
    DOCUMENT_TYPE_ESTUDIO_LABORATORIO = 'estudio_laboratorio'
    DOCUMENT_TYPE_ESTUDIO_PSICOMETRICO = 'estudio_psicometrico'
    DOCUMENT_TYPE_ENTREVISTAS_EXAMENES = 'entrevistas_examenes'
    
    # ==== SECCIÓN 2: INFORMACIÓN PERSONAL ====
    DOCUMENT_TYPE_INE_PASAPORTE = 'ine_pasaporte'
    DOCUMENT_TYPE_ACTA_NACIMIENTO = 'acta_nacimiento'
    DOCUMENT_TYPE_COMPROBANTE_DOMICILIO = 'comprobante_domicilio'
    DOCUMENT_TYPE_SITUACION_FISCAL = 'situacion_fiscal'
    DOCUMENT_TYPE_CURP = 'curp'
    DOCUMENT_TYPE_NSS = 'nss'
    DOCUMENT_TYPE_ESTADO_CUENTA = 'estado_cuenta'
    DOCUMENT_TYPE_CARTAS_RECOMENDACION = 'cartas_recomendacion'
    
    # ==== SECCIÓN 3: INFORMACIÓN DE GRADO ACADÉMICO ====
    DOCUMENT_TYPE_TITULO_PROFESIONAL = 'titulo_profesional'
    DOCUMENT_TYPE_CEDULA_PROFESIONAL = 'cedula_profesional'
    DOCUMENT_TYPE_CV = 'cv'
    DOCUMENT_TYPE_CARTAS_TRABAJOS = 'cartas_trabajos_anteriores'
    
    # Legacy types (mantener por compatibilidad)
    DOCUMENT_TYPE_COVER_LETTER = 'cover_letter'
    DOCUMENT_TYPE_CERTIFICATE = 'certificate'
    DOCUMENT_TYPE_PORTFOLIO = 'portfolio'
    DOCUMENT_TYPE_OTHER = 'other'
    
    DOCUMENT_CHOICES = [
        # Sección 1: Documentación
        ('━━━ DOCUMENTACIÓN ━━━', (
            (DOCUMENT_TYPE_ESTUDIO_SOCIOECONOMICO, 'Estudio socioeconómico'),
            (DOCUMENT_TYPE_ESTUDIO_LABORATORIO, 'Estudio de laboratorio'),
            (DOCUMENT_TYPE_ESTUDIO_PSICOMETRICO, 'Estudio psicométrico'),
            (DOCUMENT_TYPE_ENTREVISTAS_EXAMENES, 'Entrevistas y exámenes'),
        )),
        # Sección 2: Información Personal
        ('━━━ INFORMACIÓN PERSONAL ━━━', (
            (DOCUMENT_TYPE_INE_PASAPORTE, 'Identificación oficial INE o pasaporte (no IFE)'),
            (DOCUMENT_TYPE_ACTA_NACIMIENTO, 'Acta de nacimiento'),
            (DOCUMENT_TYPE_COMPROBANTE_DOMICILIO, 'Comprobante de domicilio'),
            (DOCUMENT_TYPE_SITUACION_FISCAL, 'Constancia de situación fiscal'),
            (DOCUMENT_TYPE_CURP, 'CURP'),
            (DOCUMENT_TYPE_NSS, 'Numero de Seguridad Social NSS'),
            (DOCUMENT_TYPE_ESTADO_CUENTA, 'Estado de cuenta bancario'),
            (DOCUMENT_TYPE_CARTAS_RECOMENDACION, 'Dos cartas de recomendación con números telefónicos'),
        )),
        # Sección 3: Información de Grado Académico
        ('━━━ INFORMACIÓN DE GRADO ACADÉMICO ━━━', (
            (DOCUMENT_TYPE_TITULO_PROFESIONAL, 'Título profesional'),
            (DOCUMENT_TYPE_CEDULA_PROFESIONAL, 'Cédula profesional'),
            (DOCUMENT_TYPE_CV, 'CV'),
            (DOCUMENT_TYPE_CARTAS_TRABAJOS, 'Cartas de anteriores trabajos'),
        )),
        # Legacy (ocultos en UI, pero válidos para migración)
        ('Otros', (
            (DOCUMENT_TYPE_COVER_LETTER, 'Carta de Presentación'),
            (DOCUMENT_TYPE_CERTIFICATE, 'Certificado'),
            (DOCUMENT_TYPE_PORTFOLIO, 'Portafolio'),
            (DOCUMENT_TYPE_OTHER, 'Otro'),
        )),
    ]
    
    # Lista plana para validación
    DOCUMENT_TYPE_CHOICES_FLAT = [
        (DOCUMENT_TYPE_ESTUDIO_SOCIOECONOMICO, 'Estudio socioeconómico'),
        (DOCUMENT_TYPE_ESTUDIO_LABORATORIO, 'Estudio de laboratorio'),
        (DOCUMENT_TYPE_ESTUDIO_PSICOMETRICO, 'Estudio psicométrico'),
        (DOCUMENT_TYPE_ENTREVISTAS_EXAMENES, 'Entrevistas y exámenes'),
        (DOCUMENT_TYPE_INE_PASAPORTE, 'Identificación oficial INE o pasaporte (no IFE)'),
        (DOCUMENT_TYPE_ACTA_NACIMIENTO, 'Acta de nacimiento'),
        (DOCUMENT_TYPE_COMPROBANTE_DOMICILIO, 'Comprobante de domicilio'),
        (DOCUMENT_TYPE_SITUACION_FISCAL, 'Constancia de situación fiscal'),
        (DOCUMENT_TYPE_CURP, 'CURP'),
        (DOCUMENT_TYPE_NSS, 'Numero de Seguridad Social NSS'),
        (DOCUMENT_TYPE_ESTADO_CUENTA, 'Estado de cuenta bancario'),
        (DOCUMENT_TYPE_CARTAS_RECOMENDACION, 'Dos cartas de recomendación con números telefónicos'),
        (DOCUMENT_TYPE_TITULO_PROFESIONAL, 'Título profesional'),
        (DOCUMENT_TYPE_CEDULA_PROFESIONAL, 'Cédula profesional'),
        (DOCUMENT_TYPE_CV, 'CV'),
        (DOCUMENT_TYPE_CARTAS_TRABAJOS, 'Cartas de anteriores trabajos'),
        (DOCUMENT_TYPE_COVER_LETTER, 'Carta de Presentación'),
        (DOCUMENT_TYPE_CERTIFICATE, 'Certificado'),
        (DOCUMENT_TYPE_PORTFOLIO, 'Portafolio'),
        (DOCUMENT_TYPE_OTHER, 'Otro'),
    ]
    
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='documents',
        verbose_name='Candidato'
    )
    document_type = models.CharField(
        max_length=50,  # Aumentado para los nuevos tipos más largos
        choices=DOCUMENT_TYPE_CHOICES_FLAT,
        default=DOCUMENT_TYPE_ESTUDIO_SOCIOECONOMICO,
        verbose_name='Tipo de Documento'
    )
    file = models.FileField(
        upload_to='candidates/%Y/%m/',
        verbose_name='Archivo'
    )
    original_filename = models.CharField(
        max_length=255,
        verbose_name='Nombre Original del Archivo'
    )
    description = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Descripción'
    )
    
    # Análisis de IA (para CVs)
    ai_extracted_text = models.TextField(
        blank=True,
        verbose_name='Texto Extraído por IA'
    )
    ai_parsed_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Datos Parseados por IA',
        help_text='Información estructurada extraída del CV'
    )
    
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Subido por'
    )
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Subida'
    )
    
    class Meta:
        verbose_name = 'Documento del Candidato'
        verbose_name_plural = 'Documentos de Candidatos'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.candidate.full_name}"


class CandidateStatusHistory(models.Model):
    """
    Modelo para registrar el historial de cambios de estado de un candidato
    """
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='status_history',
        verbose_name='Candidato'
    )
    from_status = models.CharField(
        max_length=20,
        choices=Candidate.STATUS_CHOICES,
        verbose_name='Estado Anterior'
    )
    to_status = models.CharField(
        max_length=20,
        choices=Candidate.STATUS_CHOICES,
        verbose_name='Estado Nuevo'
    )
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Cambiado por'
    )
    notes = models.TextField(
        blank=True,
        verbose_name='Notas'
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha del Cambio'
    )
    
    class Meta:
        verbose_name = 'Historial de Estado del Candidato'
        verbose_name_plural = 'Historial de Estados de Candidatos'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.candidate.full_name} - {self.from_status} → {self.to_status}"


class CandidateNote(models.Model):
    """
    Modelo para notas y comentarios sobre candidatos
    """
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name='Candidato'
    )
    note = models.TextField(
        verbose_name='Nota'
    )
    is_important = models.BooleanField(
        default=False,
        verbose_name='Nota Importante'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Creado por'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación'
    )
    
    class Meta:
        verbose_name = 'Nota del Candidato'
        verbose_name_plural = 'Notas de Candidatos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Nota de {self.candidate.full_name} - {self.created_at.strftime('%Y-%m-%d')}"
    
class BulkCVUpload(models.Model):
    """Modelo proxy para carga masiva de CVs - solo para el admin"""
    class Meta:
        managed = False  # No crear tabla en BD
        verbose_name = 'Carga Masiva de CVs'
        verbose_name_plural = 'Carga Masiva de CVs'


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO: VERIFICACIÓN DE CÉDULA PROFESIONAL (OCR + SEP/RNP)
# Portado del sistema PostgreSQL y adaptado a MongoDB.
# ══════════════════════════════════════════════════════════════════════════════

class CandidateProfessionalLicenseVerification(models.Model):
    """
    Estado persistente de verificación para documentos de cédula profesional.

    Esta entidad desacopla la vida del documento de la verificación oficial,
    permitiendo OCR específico, comparación interna y consulta asíncrona a SEP
    sin contaminar el modelo genérico de documentos.
    """

    SOURCE_SEP_RNP = 'sep_rnp'
    SOURCE_CHOICES = [
        (SOURCE_SEP_RNP, 'SEP - Registro Nacional de Profesionistas'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_EXTRACTED = 'extracted'
    STATUS_QUEUED = 'queued'
    STATUS_VERIFIED = 'verified'
    STATUS_NOT_FOUND = 'not_found'
    STATUS_MISMATCH = 'mismatch'
    STATUS_MANUAL_REVIEW = 'manual_review'
    STATUS_ERROR = 'error'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_EXTRACTED, 'Datos extraídos'),
        (STATUS_QUEUED, 'En cola para verificación'),
        (STATUS_VERIFIED, 'Verificada'),
        (STATUS_NOT_FOUND, 'No encontrada'),
        (STATUS_MISMATCH, 'Mismatch'),
        (STATUS_MANUAL_REVIEW, 'Revisión manual'),
        (STATUS_ERROR, 'Error'),
    ]

    document = models.OneToOneField(
        CandidateDocument,
        on_delete=models.CASCADE,
        related_name='professional_license_verification',
        verbose_name='Documento de Cédula',
    )
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='professional_license_verifications',
        verbose_name='Candidato',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
        verbose_name='Estado',
    )
    source_system = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default=SOURCE_SEP_RNP,
        verbose_name='Fuente Oficial',
    )
    extracted_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Datos Extraídos',
        help_text='Campos detectados por OCR/parsing interno.',
    )
    official_data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Datos Oficiales',
        help_text='Respuesta normalizada obtenida desde la fuente oficial.',
    )
    comparison_summary = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='Resumen de Coincidencia',
        help_text='Resultado comparativo entre OCR interno y fuente oficial.',
    )
    evidence_summary = models.TextField(
        blank=True,
        verbose_name='Evidencia Resumida',
        help_text='Resumen operativo mínimo para auditoría y revisión manual.',
    )
    attempt_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Intentos de Verificación',
    )
    last_attempt_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Último Intento',
    )
    verified_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Fecha de Verificación',
    )
    last_error = models.TextField(
        blank=True,
        verbose_name='Último Error',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de Creación',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Última Actualización',
    )

    class Meta:
        verbose_name = 'Verificación de Cédula Profesional'
        verbose_name_plural = 'Verificaciones de Cédula Profesional'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'updated_at']),
            models.Index(fields=['candidate', 'status']),
        ]

    def save(self, *args, **kwargs):
        if self.document_id and self.candidate_id != self.document.candidate_id:
            self.candidate = self.document.candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.document.original_filename} - {self.get_status_display()}"


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO: TALENTO EXTERNO (People Data Labs)
# Portado del sistema PostgreSQL y adaptado a MongoDB.
# ══════════════════════════════════════════════════════════════════════════════

class ExternalCandidate(models.Model):
    """
    Candidato encontrado desde fuentes externas (People Data Labs, etc.)
    Almacena resultados de búsquedas de talento externo asociadas a un perfil.
    """
    SOURCE_PDL = 'pdl'
    SOURCE_CHOICES = [
        (SOURCE_PDL, 'People Data Labs'),
    ]

    STATUS_NEW = 'new'
    STATUS_REVIEWING = 'reviewing'
    STATUS_IMPORTED = 'imported'
    STATUS_DISCARDED = 'discarded'
    STATUS_CHOICES = [
        (STATUS_NEW, 'Nuevo'),
        (STATUS_REVIEWING, 'En revisión'),
        (STATUS_IMPORTED, 'Importado al proceso'),
        (STATUS_DISCARDED, 'Descartado'),
    ]

    # Relación con el perfil de búsqueda
    profile = models.ForeignKey(
        'profiles.Profile',
        on_delete=models.CASCADE,
        related_name='external_candidates',
        verbose_name='Perfil de Búsqueda'
    )

    # Datos de la fuente
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default=SOURCE_PDL,
        verbose_name='Fuente'
    )
    external_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='ID Externo'
    )

    # Datos personales (tal como los devuelve PDL)
    full_name = models.CharField(max_length=200, verbose_name='Nombre Completo')
    first_name = models.CharField(max_length=100, blank=True, verbose_name='Nombre(s)')
    last_name = models.CharField(max_length=100, blank=True, verbose_name='Apellido(s)')

    # Posición actual
    job_title = models.CharField(max_length=200, blank=True, verbose_name='Título del Puesto')
    company = models.CharField(max_length=200, blank=True, verbose_name='Empresa Actual')
    industry = models.CharField(max_length=200, blank=True, verbose_name='Industria')

    # Ubicación
    city = models.CharField(max_length=100, blank=True, verbose_name='Ciudad')
    state = models.CharField(max_length=100, blank=True, verbose_name='Estado')
    country = models.CharField(max_length=100, blank=True, verbose_name='País')

    # Experiencia y habilidades (JSONField)
    skills = models.JSONField(default=list, blank=True, verbose_name='Habilidades')
    work_history = models.JSONField(default=list, blank=True, verbose_name='Historial Laboral')
    education = models.JSONField(default=list, blank=True, verbose_name='Educación')

    # Contacto (PDL free tier devuelve estos vacíos)
    linkedin_url = models.URLField(blank=True, verbose_name='LinkedIn')
    email = models.EmailField(blank=True, verbose_name='Email')

    # Puntuación de relevancia calculada al momento de la búsqueda
    match_score = models.IntegerField(
        default=0,
        verbose_name='Puntuación de Coincidencia',
        help_text='0-100'
    )

    # Estado de gestión
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        verbose_name='Estado'
    )

    # Si fue importado, referencia al candidato interno
    imported_candidate = models.OneToOneField(
        Candidate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='external_source',
        verbose_name='Candidato Importado'
    )

    # Metadatos
    found_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Búsqueda')
    notes = models.TextField(blank=True, verbose_name='Notas')

    class Meta:
        verbose_name = 'Candidato Externo'
        verbose_name_plural = 'Candidatos Externos'
        ordering = ['-match_score', '-found_at']
        unique_together = [('profile', 'external_id', 'source')]

    def __str__(self):
        return f"{self.full_name} → {self.profile.position_title}"


class ExternalCandidateSearch(models.Model):
    """
    Registro de cada búsqueda de talento externo realizada.
    Permite rastrear cuántas búsquedas se han hecho (para controlar el límite de la API).
    """
    STATUS_PENDING = 'pending'
    STATUS_RUNNING = 'running'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_RUNNING, 'En proceso'),
        (STATUS_COMPLETED, 'Completada'),
        (STATUS_FAILED, 'Fallida'),
    ]

    profile = models.ForeignKey(
        'profiles.Profile',
        on_delete=models.CASCADE,
        related_name='external_searches',
        verbose_name='Perfil'
    )
    requested_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Solicitado por'
    )
    task_id = models.CharField(max_length=200, blank=True, verbose_name='ID de Tarea Celery')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name='Estado'
    )
    results_count = models.IntegerField(default=0, verbose_name='Resultados Obtenidos')
    credits_used = models.IntegerField(default=0, verbose_name='Créditos Consumidos')
    error_message = models.TextField(blank=True, verbose_name='Mensaje de Error')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Fecha')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de Finalización')

    class Meta:
        verbose_name = 'Búsqueda Externa'
        verbose_name_plural = 'Búsquedas Externas'
        ordering = ['-created_at']

    def __str__(self):
        return f"Búsqueda {self.profile.position_title} - {self.get_status_display()}"