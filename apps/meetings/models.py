"""
Modelos para el módulo de Reuniones y Entrevistas (Seguimiento).

Portado desde el sistema PostgreSQL y adaptado a MongoDB
(django-mongodb-backend): la PK es un ObjectId y los ForeignKey/M2M
se resuelven con colecciones; el modelo de dominio es idéntico.
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Meeting(models.Model):
    """
    Reunión/Entrevista programada entre candidato(s) y entrevistador(es).
    Soporta candidatos del sistema o externos (solo con email).
    """

    # ── Estados ────────────────────────────────────────────────
    STATUS_SCHEDULED = 'scheduled'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_RESCHEDULED = 'rescheduled'

    STATUS_CHOICES = [
        (STATUS_SCHEDULED, 'Programada'),
        (STATUS_IN_PROGRESS, 'En Curso'),
        (STATUS_COMPLETED, 'Completada'),
        (STATUS_CANCELLED, 'Cancelada'),
        (STATUS_RESCHEDULED, 'Reprogramada'),
    ]

    # ── Tipo de entrevista ──────────────────────────────────────
    TYPE_INITIAL = 'initial'
    TYPE_HR = 'hr'
    TYPE_TECHNICAL = 'technical'
    TYPE_FINAL = 'final'
    TYPE_GROUP = 'group'
    TYPE_FOLLOW_UP = 'follow_up'

    TYPE_CHOICES = [
        (TYPE_INITIAL, 'Primer Contacto'),
        (TYPE_HR, 'Entrevista RH'),
        (TYPE_TECHNICAL, 'Entrevista Técnica'),
        (TYPE_FINAL, 'Entrevista Final'),
        (TYPE_GROUP, 'Entrevista Grupal'),
        (TYPE_FOLLOW_UP, 'Seguimiento'),
    ]

    # ── Formato ────────────────────────────────────────────────
    FORMAT_VIRTUAL = 'virtual'
    FORMAT_IN_PERSON = 'in_person'
    FORMAT_HYBRID = 'hybrid'

    FORMAT_CHOICES = [
        (FORMAT_VIRTUAL, 'Virtual (Teams)'),
        (FORMAT_IN_PERSON, 'Presencial'),
        (FORMAT_HYBRID, 'Híbrido'),
    ]

    # ── Relaciones principales ──────────────────────────────────
    # Aplicación candidato-perfil (candidato del sistema)
    candidate_profile = models.ForeignKey(
        'candidates.CandidateProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='meetings',
        verbose_name='Aplicación Candidato-Perfil',
    )

    # Candidato externo (si no está en el sistema)
    external_candidate_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Nombre Candidato Externo',
    )
    external_candidate_email = models.EmailField(
        blank=True,
        verbose_name='Email Candidato Externo',
    )

    # Perfil/Vacante relacionado (puede venir de candidate_profile o directo)
    profile = models.ForeignKey(
        'profiles.Profile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='meetings',
        verbose_name='Perfil/Vacante',
    )

    # Entrevistadores (usuarios del sistema)
    interviewers = models.ManyToManyField(
        User,
        related_name='interviews_as_interviewer',
        blank=True,
        verbose_name='Entrevistadores',
    )

    # ── Información de la reunión ───────────────────────────────
    title = models.CharField(
        max_length=200,
        verbose_name='Título',
    )
    interview_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default=TYPE_HR,
        verbose_name='Tipo de Entrevista',
    )
    format = models.CharField(
        max_length=20,
        choices=FORMAT_CHOICES,
        default=FORMAT_VIRTUAL,
        verbose_name='Formato',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_SCHEDULED,
        verbose_name='Estado',
    )

    # ── Fechas y duración ──────────────────────────────────────
    scheduled_at = models.DateTimeField(
        verbose_name='Fecha y Hora Programada',
    )
    duration_minutes = models.PositiveIntegerField(
        default=60,
        verbose_name='Duración (minutos)',
    )

    # ── Ubicación / enlace ─────────────────────────────────────
    location = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Ubicación (presencial)',
    )
    # Microsoft Teams — generado automáticamente via Graph API
    teams_meeting_id = models.CharField(
        max_length=500,
        blank=True,
        verbose_name='Teams Meeting ID',
    )
    teams_join_url = models.URLField(
        max_length=1000,
        blank=True,
        verbose_name='Enlace de Teams',
    )
    # Código numérico para unirse (ej. "123 456 789") — más fácil de compartir
    teams_join_meeting_id = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Teams Join Meeting ID (código numérico)',
    )
    # URL manual (si no se usa Teams o en caso de error)
    manual_video_url = models.URLField(
        blank=True,
        verbose_name='Enlace de Video (manual)',
    )

    # ── Notas ─────────────────────────────────────────────────
    preparation_notes = models.TextField(
        blank=True,
        verbose_name='Notas de Preparación',
    )
    bot_custom_questions = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Preguntas personalizadas para bot',
    )
    transcription = models.TextField(
        blank=True,
        verbose_name='Transcripción de la Reunión',
    )
    # ── Análisis IA (Gemini post-entrevista) ─────────────────────────────────
    AI_STATUS_PENDING = 'pending'
    AI_STATUS_PROCESSING = 'processing'
    AI_STATUS_COMPLETED = 'completed'
    AI_STATUS_FAILED = 'failed'
    AI_STATUS_SKIPPED = 'skipped'

    AI_STATUS_CHOICES = [
        (AI_STATUS_PENDING, 'Pendiente'),
        (AI_STATUS_PROCESSING, 'Procesando'),
        (AI_STATUS_COMPLETED, 'Completado'),
        (AI_STATUS_FAILED, 'Error'),
        (AI_STATUS_SKIPPED, 'Omitido (sin transcript)'),
    ]

    ai_analysis_status = models.CharField(
        max_length=20,
        choices=AI_STATUS_CHOICES,
        blank=True,
        default='',
        verbose_name='Estado análisis IA',
    )
    ai_analysis_result = models.JSONField(
        null=True,
        blank=True,
        verbose_name='Resultado análisis IA (Gemini)',
    )
    # ── Reminders ─────────────────────────────────────────────
    reminder_sent_24h = models.BooleanField(
        default=False,
        verbose_name='Recordatorio 24h enviado',
    )
    reminder_sent_1h = models.BooleanField(
        default=False,
        verbose_name='Recordatorio 1h enviado',
    )

    # ── Metadata ───────────────────────────────────────────────
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='meetings_created',
        verbose_name='Creado por',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Reunión'
        verbose_name_plural = 'Reuniones'
        ordering = ['-scheduled_at']

    def __str__(self):
        candidate = self.get_candidate_display()
        return f"{self.title} – {candidate} – {self.scheduled_at.strftime('%d/%m/%Y %H:%M')}"

    def get_candidate_display(self):
        """Retorna nombre del candidato (sistema o externo)."""
        if self.candidate_profile_id:
            try:
                return self.candidate_profile.candidate.full_name
            except Exception:
                pass
        return self.external_candidate_name or 'Candidato externo'

    def get_candidate_email(self):
        """Retorna email del candidato (sistema o externo)."""
        if self.candidate_profile_id:
            try:
                return self.candidate_profile.candidate.email
            except Exception:
                pass
        return self.external_candidate_email

    @property
    def join_url(self):
        """Devuelve el mejor enlace disponible."""
        return self.teams_join_url or self.manual_video_url or ''

    @property
    def is_upcoming(self):
        from django.utils import timezone
        return self.status == self.STATUS_SCHEDULED and self.scheduled_at > timezone.now()


class InterviewFeedback(models.Model):
    """
    Evaluación/Feedback de un entrevistador tras una reunión.
    Cada entrevistador puede dar un único feedback por reunión.
    """

    RECOMMENDATION_ADVANCE = 'advance'
    RECOMMENDATION_HOLD = 'hold'
    RECOMMENDATION_REJECT = 'reject'

    RECOMMENDATION_CHOICES = [
        (RECOMMENDATION_ADVANCE, 'Avanzar al siguiente paso'),
        (RECOMMENDATION_HOLD, 'En revisión / Pendiente'),
        (RECOMMENDATION_REJECT, 'No continuar'),
    ]

    meeting = models.ForeignKey(
        Meeting,
        on_delete=models.CASCADE,
        related_name='feedbacks',
        verbose_name='Reunión',
    )
    interviewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='interview_feedbacks',
        verbose_name='Entrevistador',
    )

    # Puntuaciones (1-10)
    overall_rating = models.PositiveSmallIntegerField(
        verbose_name='Calificación General (1-10)',
    )
    technical_score = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name='Habilidades Técnicas (1-10)',
    )
    soft_skills_score = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name='Habilidades Blandas (1-10)',
    )
    communication_score = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name='Comunicación (1-10)',
    )

    recommendation = models.CharField(
        max_length=20,
        choices=RECOMMENDATION_CHOICES,
        verbose_name='Recomendación',
    )

    strengths = models.TextField(
        blank=True,
        verbose_name='Fortalezas observadas',
    )
    weaknesses = models.TextField(
        blank=True,
        verbose_name='Áreas de mejora',
    )
    notes = models.TextField(
        verbose_name='Notas detalladas',
    )

    is_ai_generated = models.BooleanField(
        default=False,
        verbose_name='Generado por IA',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Feedback de Entrevista'
        verbose_name_plural = 'Feedbacks de Entrevista'
        unique_together = ['meeting', 'interviewer']
        ordering = ['-created_at']

    def __str__(self):
        return f"Feedback de {self.interviewer} – {self.meeting}"
