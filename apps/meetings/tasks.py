"""
Tareas Celery para el módulo de Reuniones.
- Recordatorios 24h y 1h antes
- Marcado automático como completada (si pasó y sigue en 'scheduled')
"""
import logging
from celery import shared_task
from django.utils import timezone
from datetime import timedelta

logger = logging.getLogger(__name__)


@shared_task
def send_meeting_reminders():
    """
    Tarea diaria: envía recordatorios para reuniones próximas.
    - 24h antes: email a entrevistadores + candidato
    - 1h antes: email a entrevistadores + candidato
    Corre cada 30 minutos (ver celery.py).
    """
    from .models import Meeting
    from django.core.mail import EmailMultiAlternatives
    from django.conf import settings

    now = timezone.now()

    # ── Recordatorios 24h ────────────────────────────────────
    window_24h_start = now + timedelta(hours=23, minutes=45)
    window_24h_end = now + timedelta(hours=24, minutes=15)

    meetings_24h = Meeting.objects.filter(
        status=Meeting.STATUS_SCHEDULED,
        scheduled_at__gte=window_24h_start,
        scheduled_at__lte=window_24h_end,
        reminder_sent_24h=False,
    )

    for meeting in meetings_24h:
        _send_reminder_email(meeting, hours_before=24)
        meeting.reminder_sent_24h = True
        meeting.save(update_fields=['reminder_sent_24h'])

    # ── Recordatorios 1h ─────────────────────────────────────
    window_1h_start = now + timedelta(minutes=45)
    window_1h_end = now + timedelta(hours=1, minutes=15)

    meetings_1h = Meeting.objects.filter(
        status=Meeting.STATUS_SCHEDULED,
        scheduled_at__gte=window_1h_start,
        scheduled_at__lte=window_1h_end,
        reminder_sent_1h=False,
    )

    for meeting in meetings_1h:
        _send_reminder_email(meeting, hours_before=1)
        meeting.reminder_sent_1h = True
        meeting.save(update_fields=['reminder_sent_1h'])

    logger.info(
        'Recordatorios enviados — 24h: %d, 1h: %d',
        meetings_24h.count(),
        meetings_1h.count(),
    )


@shared_task
def auto_complete_past_meetings():
    """
    Tarea diaria: marca como completadas las reuniones que ya pasaron
    y siguen en estado 'scheduled' (para mantener datos limpios).
    """
    from .models import Meeting

    cutoff = timezone.now() - timedelta(hours=2)
    updated = Meeting.objects.filter(
        status=Meeting.STATUS_SCHEDULED,
        scheduled_at__lte=cutoff,
    ).update(status=Meeting.STATUS_COMPLETED)

    if updated:
        logger.info('Auto-completadas %d reuniones pasadas.', updated)


def _send_reminder_email(meeting, hours_before: int):
    """Helper: envía email de recordatorio a entrevistadores y candidato."""
    from django.core.mail import EmailMultiAlternatives
    from django.conf import settings

    time_label = '24 horas' if hours_before == 24 else '1 hora'
    subject = f'Recordatorio: {meeting.title} — en {time_label}'

    join_info = ''
    if meeting.join_url:
        join_info = f'Enlace de Teams: {meeting.join_url}'
    elif meeting.location:
        join_info = f'Ubicación: {meeting.location}'

    body = (
        f'Tienes una reunión programada en {time_label}:\n\n'
        f'Título: {meeting.title}\n'
        f'Candidato: {meeting.get_candidate_display()}\n'
        f'Fecha/Hora: {meeting.scheduled_at.strftime("%d/%m/%Y %H:%M")}\n'
        f'Duración: {meeting.duration_minutes} minutos\n'
        f'{join_info}\n\n'
        f'Notas de preparación:\n{meeting.preparation_notes or "Sin notas."}\n'
    )

    from_email = settings.DEFAULT_FROM_EMAIL
    recipients = set()

    # Entrevistadores
    for user in meeting.interviewers.all():
        if user.email:
            recipients.add(user.email)

    # Candidato
    candidate_email = meeting.get_candidate_email()
    if candidate_email:
        recipients.add(candidate_email)

    if not recipients:
        return

    try:
        msg = EmailMultiAlternatives(subject, body, from_email, list(recipients))
        msg.send()
        logger.info('Recordatorio %sh enviado para meeting %s a %s', hours_before, meeting.id, recipients)
    except Exception as exc:
        logger.error('Error enviando recordatorio para meeting %s: %s', meeting.id, exc)
