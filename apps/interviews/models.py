"""
Modelos para el bot de entrevistas por voz.

Flujo:
  Director crea InterviewSession vinculada a un Meeting
  → Se genera un token único
  → Candidato abre /entrevista/{token}
  → Bot hace preguntas generadas por Gemini
  → Respuestas se acumulan como transcripción
  → Al terminar, transcripción se guarda en Meeting y se dispara análisis IA
"""
import uuid
from django.db import models
from django.utils import timezone


class InterviewSession(models.Model):
    """
    Sesión de entrevista bot para un candidato.
    Se vincula a un Meeting existente.
    """

    STATUS_PENDING = 'pending'       # Link generado, candidato no ha entrado
    STATUS_ACTIVE = 'active'         # Candidato en la entrevista ahora mismo
    STATUS_COMPLETED = 'completed'   # Entrevista terminada, transcripción guardada
    STATUS_EXPIRED = 'expired'       # Token expirado sin usar

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_ACTIVE, 'En curso'),
        (STATUS_COMPLETED, 'Completada'),
        (STATUS_EXPIRED, 'Expirada'),
    ]

    QUESTION_SOURCE_UNKNOWN = 'unknown'
    QUESTION_SOURCE_GEMINI = 'gemini'
    QUESTION_SOURCE_CUSTOM = 'custom'

    QUESTION_SOURCE_CHOICES = [
        (QUESTION_SOURCE_UNKNOWN, 'Sin registro'),
        (QUESTION_SOURCE_GEMINI, 'Sólo Gemini'),
        (QUESTION_SOURCE_CUSTOM, 'Con guardadas'),
    ]

    # ── Relación con la reunión ────────────────────────────────
    meeting = models.ForeignKey(
        'meetings.Meeting',
        on_delete=models.CASCADE,
        related_name='interview_sessions',
        verbose_name='Reunión',
    )

    # ── Token público (para el link del candidato) ─────────────
    token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name='Token único',
    )

    # ── Estado ─────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name='Estado',
    )

    # ── Preguntas generadas por Gemini (JSON) ──────────────────
    # Lista de strings: ["¿Cuéntame sobre ti?", "¿Qué experiencia tienes en...?", ...]
    questions = models.JSONField(
        default=list,
        verbose_name='Preguntas del bot',
    )
    question_source = models.CharField(
        max_length=20,
        choices=QUESTION_SOURCE_CHOICES,
        default=QUESTION_SOURCE_UNKNOWN,
        verbose_name='Origen de preguntas',
    )
    custom_questions_used = models.JSONField(
        default=list,
        blank=True,
        verbose_name='Preguntas personalizadas usadas',
    )

    # ── Respuestas del candidato (JSON) ────────────────────────
    # Lista de dicts: [{"question": "...", "answer": "...", "index": 0}, ...]
    answers = models.JSONField(
        default=list,
        verbose_name='Respuestas del candidato',
    )

    # ── Transcripción final ensamblada ─────────────────────────
    transcript = models.TextField(
        blank=True,
        verbose_name='Transcripción completa',
    )
    # ── Grabación de video ─────────────────────────────────────────────────────
    recording = models.FileField(
        upload_to='interview_recordings/',
        blank=True,
        null=True,
        verbose_name='Grabación de video',
    )
    # ── Metadatos ──────────────────────────────────────────────
    candidate_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Nombre confirmado del candidato',
    )
    expires_at = models.DateTimeField(
        verbose_name='Expira el',
    )
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Iniciada el',
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Completada el',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Sesión de entrevista'
        verbose_name_plural = 'Sesiones de entrevista'
        ordering = ['-created_at']

    def __str__(self):
        return f'Sesión {self.token} — {self.meeting.title} [{self.get_status_display()}]'

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def current_question_index(self):
        """Índice de la próxima pregunta base a hacer.

        Las repreguntas adaptativas se guardan en ``answers`` con ``is_followup=True``
        pero no deben avanzar la agenda principal de la entrevista.
        """
        return sum(1 for item in self.answers if not item.get('is_followup'))

    @property
    def is_finished(self):
        """True cuando se respondieron todas las preguntas."""
        return self.current_question_index >= len(self.questions) and len(self.questions) > 0

    def build_transcript(self) -> str:
        """Ensambla la transcripción legible a partir de preguntas y respuestas."""
        lines = []
        for item in self.answers:
            q = item.get('question', '')
            a = item.get('answer', '').strip()
            if q:
                lines.append(f'[Entrevistador]: {q}')
            if a:
                lines.append(f'[Candidato]: {a}')
            lines.append('')
        return '\n'.join(lines).strip()
