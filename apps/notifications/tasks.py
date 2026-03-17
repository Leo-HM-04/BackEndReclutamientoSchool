"""
Tareas asíncronas de Celery para el sistema de notificaciones
Maneja el envío de notificaciones en segundo plano
"""

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging
import base64

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_notification_task(self, notification_id):
    """
    Tarea para enviar una notificación de forma asíncrona
    
    Args:
        notification_id: ID de la notificación a enviar
    """
    from .models import Notification
    from .services import NotificationService
    
    try:
        notification = Notification.objects.get(id=notification_id)
        
        # Enviar notificación
        success = NotificationService.send_notification(notification)
        
        if not success:
            # Reintentar si falla
            raise Exception("Error al enviar notificación")
        
        return f"Notificación {notification_id} enviada exitosamente"
        
    except Notification.DoesNotExist:
        return f"Notificación {notification_id} no encontrada"
        
    except Exception as exc:
        # Reintentar con backoff exponencial
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


@shared_task
def send_bulk_notifications_task(template_name, recipient_ids, context=None):
    """
    Tarea para enviar notificaciones masivas de forma asíncrona
    
    Args:
        template_name: nombre de la plantilla
        recipient_ids: lista de IDs de usuarios
        context: dict con variables para renderizar
    """
    from .services import NotificationService
    
    result = NotificationService.send_bulk_notification(
        template_name=template_name,
        recipient_ids=recipient_ids,
        context=context or {}
    )
    
    return result


# ═══════════════════════════════════════════════════════════════════
# TAREAS PARA NOTIFICACIONES A CLIENTES (NUEVAS)
# ═══════════════════════════════════════════════════════════════════

@shared_task(bind=True, max_retries=3)
def send_client_email_task(self, template_name, recipient_email, context, attachments=None):
    """
    Tarea asíncrona para enviar emails a clientes externos
    Incluye CCO automático al correo del sistema
    
    Args:
        template_name: nombre de la plantilla
        recipient_email: email del cliente
        context: diccionario con variables para renderizar
        attachments: lista de dicts con {filename, content (base64), mimetype}
    """
    from .models import NotificationTemplate, EmailLog
    from django.core.mail import EmailMultiAlternatives
    from django.conf import settings
    from email.mime.image import MIMEImage
    from .logo_data import BAUSEN_LOGO_BASE64, BAUSEN_LOGO_WHITE_BASE64
    
    try:
        # Obtener plantilla
        template = NotificationTemplate.objects.get(
            name=template_name,
            is_active=True
        )
        
        # Renderizar contenido
        email_subject = template.render_email_subject(context)
        
        # Asunto predeterminado para weekly_general_report si está vacío
        if not email_subject or email_subject.strip() == '':
            if template_name == 'weekly_general_report':
                from django.utils import timezone
                today = timezone.now()
                email_subject = f"Reporte Semanal - Bausen Sistema de Reclutamiento - {today.strftime('%d/%m/%Y')}"
            else:
                email_subject = f"Notificación - {template.title or template.name}"
        
        email_body_html = template.render_email_body_html(context)
        email_body_text = template.email_body_text or "Por favor, visualiza este correo en formato HTML."
        
        # Email que envía (debe estar en settings)
        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@preclutamiento.com')
        
        # Email para CCO (Copia Oculta) - El sistema recibe una copia
        bcc_email = getattr(settings, 'SYSTEM_BCC_EMAIL', from_email)
        
        # Preparar email
        email = EmailMultiAlternatives(
            subject=email_subject,
            body=email_body_text,
            from_email=from_email,
            to=[recipient_email],
            bcc=[bcc_email]  # ✅ Copia oculta al sistema
        )
        email.attach_alternative(email_body_html, "text/html")

        # Adjuntar logos inline por CID para plantillas HTML que usan cid:bausen_logo
        try:
            if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                _, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                img_data = base64.b64decode(b64data)
                img = MIMEImage(img_data)
                img.add_header('Content-ID', '<bausen_logo>')
                img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                email.attach(img)
        except Exception:
            pass

        try:
            if BAUSEN_LOGO_WHITE_BASE64 and BAUSEN_LOGO_WHITE_BASE64.startswith('data:image'):
                _, b64data_w = BAUSEN_LOGO_WHITE_BASE64.split(',', 1)
                img_data_w = base64.b64decode(b64data_w)
                img_w = MIMEImage(img_data_w)
                img_w.add_header('Content-ID', '<bausen_logo_white>')
                img_w.add_header('Content-Disposition', 'inline; filename="bausen_white.png"')
                email.attach(img_w)
        except Exception:
            pass
        
        # Adjuntar archivos (ej: reportes PDF)
        if attachments:
            for att in attachments:
                try:
                    att_content = base64.b64decode(att['content'])
                    email.attach(att['filename'], att_content, att['mimetype'])
                    logger.info(
                        f"Adjunto agregado al email {recipient_email}: {att.get('filename')} ({len(att_content)} bytes)"
                    )
                except Exception:
                    pass
        
        # Enviar
        email.send()
        
        # Registrar en log
        EmailLog.objects.create(
            recipient=recipient_email,
            subject=email_subject,
            body_text=email_body_text,
            body_html=email_body_html,
            status='sent',
            sent_at=timezone.now()
        )
        
        logger.info(f"✅ Email enviado exitosamente a {recipient_email} con CCO a {bcc_email}")
        return f"Email enviado exitosamente a {recipient_email}"
        
    except NotificationTemplate.DoesNotExist:
        error_msg = f"Plantilla '{template_name}' no encontrada"
        logger.error(error_msg)
        EmailLog.objects.create(
            recipient=recipient_email,
            subject=f"Error: {template_name}",
            body_text='',
            body_html='',
            status='failed',
            error_message=error_msg
        )
        return error_msg
        
    except Exception as exc:
        error_msg = str(exc)
        logger.error(f"❌ Error enviando email a {recipient_email}: {error_msg}")
        
        # Registrar error
        EmailLog.objects.create(
            recipient=recipient_email,
            subject=email_subject if 'email_subject' in locals() else 'Error',
            body_text='',
            body_html='',
            status='failed',
            error_message=error_msg
        )
        
        # Reintentar con backoff exponencial
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))


@shared_task
def send_weekly_candidates_digest_all_profiles():
    """
    Tarea programada que envía resúmenes semanales a TODOS los perfiles activos
    Se ejecuta cada lunes a las 9:00 AM
    """
    from apps.profiles.models import Profile
    from .client_notifications import ClientNotificationService
    
    logger.info("🔄 Iniciando envío de resúmenes semanales de candidatos")
    
    # Obtener perfiles activos
    active_profiles = Profile.objects.filter(
        status__in=[Profile.STATUS_APPROVED, Profile.STATUS_IN_PROGRESS]
    ).select_related('client')
    
    sent_count = 0
    total = active_profiles.count()
    
    for profile in active_profiles:
        try:
            ClientNotificationService.send_weekly_candidates_digest(profile)
            sent_count += 1
        except Exception as e:
            logger.error(f"❌ Error enviando resumen para perfil {profile.id}: {e}")
            continue
    
    logger.info(f"✅ Resúmenes semanales completados: {sent_count}/{total} enviados")
    return f"Resúmenes semanales enviados: {sent_count}/{total}"


@shared_task
def check_profile_deadlines():
    """
    Tarea programada que verifica deadlines próximos y envía recordatorios
    Se ejecuta diariamente a las 8:00 AM
    """
    from apps.profiles.models import Profile
    from .client_notifications import ClientNotificationService
    from datetime import timedelta
    
    logger.info("🔄 Verificando deadlines de perfiles")
    
    # Obtener perfiles con deadline en 3 días
    deadline_date = timezone.now().date() + timedelta(days=3)
    profiles_near_deadline = Profile.objects.filter(
        deadline=deadline_date,
        status__in=[Profile.STATUS_APPROVED, Profile.STATUS_IN_PROGRESS]
    ).select_related('client')
    
    sent_count = 0
    total = profiles_near_deadline.count()
    
    for profile in profiles_near_deadline:
        try:
            ClientNotificationService.notify_deadline_approaching(profile)
            sent_count += 1
        except Exception as e:
            logger.error(f"❌ Error enviando recordatorio para perfil {profile.id}: {e}")
            continue
    
    logger.info(f"✅ Recordatorios de deadline completados: {sent_count}/{total} enviados")
    return f"Recordatorios de deadline enviados: {sent_count}/{total}"


@shared_task
def send_weekly_general_report_task():
    """
    Tarea programada que envía el reporte general semanal
    Se ejecuta cada lunes a las 9:00 AM
    """
    from .client_notifications import ClientNotificationService
    
    logger.info("🔄 Generando y enviando reporte general semanal")
    
    try:
        sent_count = ClientNotificationService.send_weekly_general_report()
        logger.info(f"✅ Reporte general semanal enviado a {sent_count} destinatarios")
        return f"Reporte general enviado a {sent_count} destinatarios"
    except Exception as e:
        logger.error(f"❌ Error en reporte general semanal: {e}")
        return f"Error: {e}"


@shared_task
def clean_old_email_logs():
    """
    Tarea programada para limpiar logs de emails antiguos
    Elimina logs de más de 90 días
    Se ejecuta cada domingo a las 2:00 AM
    """
    from .models import EmailLog
    
    logger.info("🔄 Limpiando logs antiguos de emails")
    
    # Eliminar logs de más de 90 días
    cutoff_date = timezone.now() - timedelta(days=90)
    deleted = EmailLog.objects.filter(
        created_at__lt=cutoff_date
    ).delete()
    
    logger.info(f"✅ Logs de emails eliminados: {deleted[0]}")
    return f"Logs de emails eliminados: {deleted[0]}"


# ═══════════════════════════════════════════════════════════════════
# TAREAS PARA NOTIFICACIONES INTERNAS (EXISTENTES)
# ═══════════════════════════════════════════════════════════════════

@shared_task
def send_daily_digest_task():
    """
    Tarea programada para enviar resúmenes diarios de notificaciones
    Se ejecuta una vez al día
    """
    from .models import NotificationPreference, Notification
    from apps.accounts.models import User
    from django.core.mail import EmailMultiAlternatives
    from django.conf import settings
    
    # Obtener usuarios con resumen diario habilitado
    preferences = NotificationPreference.objects.filter(
        digest_enabled=True,
        email_notifications_enabled=True
    )
  
    sent_count = 0
    
    for pref in preferences:
        user = pref.user
        
        # Obtener notificaciones no leídas de las últimas 24 horas
        yesterday = timezone.now() - timedelta(days=1)
        unread_notifications = Notification.objects.filter(
            recipient=user,
            read_at__isnull=True,
            created_at__gte=yesterday
        ).order_by('-priority', '-created_at')
        
        if not unread_notifications.exists():
            continue
        
        # Preparar email
        context = {
            'user_name': user.get_full_name(),
            'notifications': unread_notifications,
            'notification_count': unread_notifications.count(),
            'site_name': getattr(settings, 'SITE_NAME', 'Sistema de Reclutamiento'),
            'site_url': getattr(settings, 'SITE_URL', 'http://localhost:8000')
        }
        
        # Renderizar plantilla
        from django.template.loader import render_to_string
        html_content = render_to_string('notifications/emails/daily_digest.html', context)
        text_content = f"Tienes {unread_notifications.count()} notificaciones sin leer."
        
        # Enviar email
        try:
            email = EmailMultiAlternatives(
                subject=f"Resumen diario - {unread_notifications.count()} notificaciones",
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email]
            )
            email.attach_alternative(html_content, "text/html")
            email.send()
            
            sent_count += 1
            
        except Exception as e:
            logger.error(f"Error enviando resumen a {user.email}: {e}")
            continue
    
    return f"Resúmenes enviados: {sent_count}"


@shared_task
def clean_old_notifications_task():
    """
    Tarea programada para limpiar notificaciones antiguas leídas
    Se ejecuta semanalmente
    """
    from .models import Notification
    
    # Eliminar notificaciones leídas de más de 30 días
    cutoff_date = timezone.now() - timedelta(days=30)
    deleted = Notification.objects.filter(
        read_at__isnull=False,
        read_at__lt=cutoff_date
    ).delete()
    
    return f"Notificaciones eliminadas: {deleted[0]}"


@shared_task
def process_expired_notifications_task():
    """
    Tarea programada para procesar notificaciones expiradas
    Marca como expiradas las notificaciones que pasaron su fecha límite
    """
    from .models import Notification
    
    updated = Notification.objects.filter(
        expires_at__lt=timezone.now(),
        status__in=['pending', 'sent']
    ).update(status='read')
    
    return f"Notificaciones expiradas procesadas: {updated}"


@shared_task
def retry_failed_notifications_task():
    """
    Tarea programada para reintentar envío de notificaciones fallidas
    Se ejecuta cada hora
    """
    from .models import Notification
    from .services import NotificationService
    
    # Obtener notificaciones fallidas de las últimas 24 horas
    yesterday = timezone.now() - timedelta(days=1)
    failed_notifications = Notification.objects.filter(
        status='failed',
        created_at__gte=yesterday
    )[:50]  # Limitar a 50 para no sobrecargar
    
    retried = 0
    success = 0
    
    for notification in failed_notifications:
        try:
            if NotificationService.send_notification(notification):
                success += 1
            retried += 1
        except Exception:
            continue
    
    return f"Reintentos: {retried}, Exitosos: {success}"


@shared_task
def send_evaluation_reminder_task(evaluation_id):
    """
    Tarea para enviar recordatorio de evaluación pendiente
    
    Args:
        evaluation_id: ID de la evaluación
    """
    from apps.evaluations.models import CandidateEvaluation
    from .services import NotificationService
    from django.conf import settings
    
    try:
        evaluation = CandidateEvaluation.objects.get(id=evaluation_id)
        
        # Solo enviar si está pendiente o en progreso
        if evaluation.status not in ['pending', 'in_progress']:
            return "Evaluación ya completada"
        
        # Verificar si no ha expirado
        if evaluation.expires_at and evaluation.expires_at < timezone.now():
            return "Evaluación expirada"
        
        context = {
            'evaluation_title': evaluation.template.title,
            'candidate_name': evaluation.candidate.full_name,
            'expires_at': evaluation.expires_at.strftime('%d/%m/%Y %H:%M') if evaluation.expires_at else 'Sin fecha límite',
            'evaluation_url': f"{settings.SITE_URL}/evaluations/{evaluation.id}/"
        }
        
        # Crear y enviar notificación
        if hasattr(evaluation.candidate, 'user'):
            notification = NotificationService.create_notification(
                template='evaluation_reminder',
                recipient=evaluation.candidate.user,
                context=context,
                related_object=evaluation
            )
            
            if notification:
                NotificationService.send_notification(notification)
                return "Recordatorio enviado"
        
        return "Candidato sin usuario asociado"
        
    except CandidateEvaluation.DoesNotExist:
        return "Evaluación no encontrada"


@shared_task
def send_evaluation_expiring_soon_task():
    """
    Tarea programada para enviar recordatorios de evaluaciones que expiran pronto
    Se ejecuta diariamente
    """
    from apps.evaluations.models import CandidateEvaluation
    
    # Obtener evaluaciones que expiran en las próximas 24 horas
    tomorrow = timezone.now() + timedelta(days=1)
    expiring_evaluations = CandidateEvaluation.objects.filter(
        status__in=['pending', 'in_progress'],
        expires_at__lte=tomorrow,
        expires_at__gte=timezone.now()
    )
    
    sent_count = 0
    
    for evaluation in expiring_evaluations:
        send_evaluation_reminder_task.delay(evaluation.id)
        sent_count += 1
    
    return f"Recordatorios programados: {sent_count}"