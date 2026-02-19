"""
Servicio de notificaciones por email para respaldos
Utiliza la configuracion SMTP de Django (settings.py)
"""
import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone

from .models import BackupLog

logger = logging.getLogger(__name__)

# Destinatario principal de notificaciones de respaldos
BACKUP_NOTIFY_EMAIL = getattr(settings, 'BACKUP_NOTIFY_EMAIL', 'leo.bechapra@gmail.com')


def _build_backup_context(backup: BackupLog, extra: dict = None) -> dict:
    """Construye el contexto comun para templates de email"""
    ctx = {
        'backup_id': backup.id,
        'backup_type': backup.get_backup_type_display(),
        'operation': backup.get_operation_display(),
        'status': backup.get_status_display(),
        'file_name': backup.file_name,
        'size': backup.size_display,
        'hash': backup.hash_sha256 or 'N/A',
        'tables': backup.tables_count or 0,
        'records': backup.records_count or 0,
        'duration': backup.duration_display,
        'started_at': backup.started_at.strftime('%Y-%m-%d %H:%M:%S') if backup.started_at else 'N/A',
        'finished_at': backup.finished_at.strftime('%Y-%m-%d %H:%M:%S') if backup.finished_at else 'N/A',
        'user': backup.executed_by.get_full_name() if backup.executed_by else 'Sistema',
        'error': backup.error_message or '',
        'notes': backup.notes or '',
        'site_name': getattr(settings, 'SITE_NAME', 'PReclutamiento'),
        'site_url': getattr(settings, 'SITE_URL', 'http://localhost:3000'),
        'now': timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
    }
    if extra:
        ctx.update(extra)
    return ctx


def _send_backup_email(subject: str, html_body: str, recipients: list):
    """Envia un email HTML"""
    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body='',  # fallback texto plano
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipients,
        )
        msg.attach_alternative(html_body, 'text/html')
        msg.send(fail_silently=False)
        logger.info(f"Email enviado: {subject} -> {recipients}")
        return True
    except Exception as exc:
        logger.error(f"Error enviando email: {exc}")
        return False


def _render_html(context: dict, template_name: str) -> str:
    """
    Intenta usar template de Django, si no existe genera HTML inline.
    """
    try:
        return render_to_string(f'backups/email/{template_name}.html', context)
    except Exception:
        pass

    # Fallback: HTML inline
    return _inline_html(context, template_name)


def _inline_html(context: dict, template_type: str) -> str:
    """Genera HTML inline para emails de respaldo"""

    status_colors = {
        'Exitoso': '#10B981',
        'Verificado': '#3B82F6',
        'Fallido': '#EF4444',
        'En Proceso': '#F59E0B',
        'Iniciado': '#6B7280',
    }
    status_color = status_colors.get(context.get('status', ''), '#6B7280')

    if template_type == 'backup_success':
        title = 'Respaldo Completado Exitosamente'
        banner_color = '#10B981'
    elif template_type == 'backup_failed':
        title = 'Error en Respaldo - Atencion Requerida'
        banner_color = '#EF4444'
    elif template_type == 'restore_success':
        title = 'Base de Datos Restaurada'
        banner_color = '#F59E0B'
    elif template_type == 'disk_warning':
        title = 'Advertencia: Espacio de Disco Bajo'
        banner_color = '#F59E0B'
    else:
        title = 'Notificacion de Respaldo'
        banner_color = '#3B82F6'

    error_section = ''
    if context.get('error'):
        error_section = f"""
        <tr>
            <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Error</td>
            <td style="padding:8px 12px;border-bottom:1px solid #eee;color:#EF4444;">{context['error']}</td>
        </tr>
        """

    disk_section = ''
    if template_type == 'disk_warning':
        disk_section = f"""
        <tr>
            <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Espacio Libre</td>
            <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('disk_free', 'N/A')}</td>
        </tr>
        <tr>
            <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Uso de Disco</td>
            <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('disk_percent', 'N/A')}%</td>
        </tr>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body style="margin:0;padding:0;font-family:Arial,Helvetica,sans-serif;background:#f4f4f7;">
      <table width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;margin:20px auto;background:#ffffff;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.08);">
        <!-- Banner -->
        <tr>
          <td style="background:{banner_color};padding:24px 30px;text-align:center;">
            <h1 style="margin:0;color:#ffffff;font-size:20px;">{title}</h1>
          </td>
        </tr>
        <!-- Contenido -->
        <tr>
          <td style="padding:24px 30px;">
            <p style="color:#555;font-size:14px;">
              Se ha registrado la siguiente operacion en el sistema de respaldos.
            </p>
            <table width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #e5e7eb;border-radius:6px;overflow:hidden;margin:16px 0;">
              <tr style="background:#f9fafb;">
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Tipo</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('backup_type', 'N/A')}</td>
              </tr>
              <tr>
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Estado</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">
                  <span style="display:inline-block;padding:2px 10px;border-radius:12px;background:{status_color};color:#fff;font-size:12px;">
                    {context.get('status', 'N/A')}
                  </span>
                </td>
              </tr>
              <tr style="background:#f9fafb;">
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Fecha</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('started_at', 'N/A')}</td>
              </tr>
              <tr>
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Duracion</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('duration', 'N/A')}</td>
              </tr>
              <tr style="background:#f9fafb;">
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Tamano</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('size', 'N/A')}</td>
              </tr>
              <tr>
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Registros</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('records', 0)}</td>
              </tr>
              <tr style="background:#f9fafb;">
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Hash</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;font-family:monospace;font-size:11px;word-break:break-all;">{context.get('hash', 'N/A') if context.get('hash') == 'N/A' else context.get('hash', 'N/A')[:48] + '...'}</td>
              </tr>
              <tr>
                <td style="padding:8px 12px;font-weight:bold;border-bottom:1px solid #eee;">Usuario</td>
                <td style="padding:8px 12px;border-bottom:1px solid #eee;">{context.get('user', 'N/A')}</td>
              </tr>
              {error_section}
              {disk_section}
            </table>
            <center>
              <a href="{context.get('site_url', '#')}/admin"
                 style="display:inline-block;padding:10px 28px;background:#3B82F6;color:#fff;text-decoration:none;border-radius:6px;font-size:14px;margin-top:8px;">
                Ver en Dashboard
              </a>
            </center>
          </td>
        </tr>
        <!-- Footer -->
        <tr>
          <td style="background:#f9fafb;padding:16px 30px;text-align:center;border-top:1px solid #eee;">
            <p style="margin:0;color:#9ca3af;font-size:12px;">
              {context.get('site_name', 'PReclutamiento')} &mdash; Sistema de Respaldos<br>
              Generado: {context.get('now', '')}
            </p>
          </td>
        </tr>
      </table>
    </body>
    </html>
    """
    return html


# ═══════════════════════════════════════════════════════════════
# FUNCIONES PUBLICAS
# ═══════════════════════════════════════════════════════════════

def notify_backup_success(backup: BackupLog):
    """Notifica que un respaldo fue exitoso"""
    ctx = _build_backup_context(backup)
    html = _render_html(ctx, 'backup_success')
    recipients = [BACKUP_NOTIFY_EMAIL]
    if backup.executed_by and backup.executed_by.email:
        recipients.append(backup.executed_by.email)
    recipients = list(set(recipients))  # deduplicar
    _send_backup_email(
        f"Respaldo Completado Exitosamente - {backup.started_at.strftime('%Y-%m-%d')}",
        html,
        recipients,
    )


def notify_backup_failed(backup: BackupLog):
    """Notifica que un respaldo fallo"""
    ctx = _build_backup_context(backup)
    html = _render_html(ctx, 'backup_failed')
    recipients = [BACKUP_NOTIFY_EMAIL]
    if backup.executed_by and backup.executed_by.email:
        recipients.append(backup.executed_by.email)
    recipients = list(set(recipients))
    _send_backup_email(
        f"Error en Respaldo - {backup.started_at.strftime('%Y-%m-%d')} - ATENCION REQUERIDA",
        html,
        recipients,
    )


def notify_restore_success(backup: BackupLog):
    """Notifica que se restauro la base de datos"""
    ctx = _build_backup_context(backup)
    html = _render_html(ctx, 'restore_success')
    recipients = [BACKUP_NOTIFY_EMAIL]
    if backup.executed_by and backup.executed_by.email:
        recipients.append(backup.executed_by.email)
    recipients = list(set(recipients))
    _send_backup_email(
        f"Base de Datos Restaurada - {timezone.now().strftime('%Y-%m-%d')}",
        html,
        recipients,
    )


def notify_disk_warning(backup: BackupLog, disk_info: dict):
    """Notifica espacio en disco bajo"""
    ctx = _build_backup_context(backup, extra={
        'disk_free': f"{disk_info.get('disk_free', 0) / (1024**3):.2f} GB",
        'disk_percent': disk_info.get('disk_percent', 0),
    })
    html = _render_html(ctx, 'disk_warning')
    _send_backup_email(
        f"Advertencia: Espacio de Disco Bajo para Respaldos",
        html,
        [BACKUP_NOTIFY_EMAIL],
    )
