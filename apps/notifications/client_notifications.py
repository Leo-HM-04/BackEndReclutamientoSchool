"""
Servicio especializado para notificaciones a clientes
Maneja toda la lógica de envío de correos a clientes externos
"""

from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .services import NotificationService
from .models import Notification, NotificationTemplate, EmailLog
from apps.clients.models import Client, ContactPerson
from apps.profiles.models import Profile
from apps.candidates.models import CandidateProfile
import logging

logger = logging.getLogger(__name__)


class ClientNotificationService:
    """
    Servicio para gestionar notificaciones específicas a clientes
    """
    
    @staticmethod
    def get_primary_contact_email(client):
        """
        Obtiene el email del contacto principal del cliente
        Prioridad: ContactPerson con is_primary=True > contact_email del Client
        
        Args:
            client: Instancia del modelo Client
            
        Returns:
            str: Email del contacto principal
        """
        primary_contact = client.contacts.filter(is_primary=True).first()
        if primary_contact:
            return primary_contact.email
        return client.contact_email
    
    @staticmethod
    def notify_profile_created(profile):
        """
        Notifica al cliente cuando se crea su perfil
        
        Args:
            profile: Instancia del modelo Profile
        """
        try:
            client = profile.client
            contact_email = ClientNotificationService.get_primary_contact_email(client)
            
            context = {
                'client_name': client.company_name,
                'contact_name': client.contact_name,
                'position_title': profile.position_title,
                'profile_id': profile.id,
                'created_date': profile.created_at.strftime('%d de %B, %Y'),
                'profile_url': f"{settings.SITE_URL}/profiles/{profile.id}/",
                'supervisor_name': profile.assigned_to.get_full_name() if profile.assigned_to else 'Sin asignar',
                'department': profile.department or 'No especificado',
                'location': f"{profile.location_city}, {profile.location_state}" if profile.location_city else 'No especificado',
            }
            
            # Enviar email de forma asíncrona
            from .tasks import send_client_email_task
            send_client_email_task.delay(
                template_name='client_profile_created',
                recipient_email=contact_email,
                context=context
            )
            
            logger.info(f"Notificación de perfil creado enviada a {contact_email} para perfil #{profile.id}")
            
        except Exception as e:
            logger.error(f"Error enviando notificación de perfil creado para perfil #{profile.id}: {e}")
    
    @staticmethod
    def notify_profile_status_changed(profile, old_status, new_status, notes=''):
        """
        Notifica al cliente cuando cambia el estado del perfil
        
        Args:
            profile: Instancia del modelo Profile
            old_status: Estado anterior
            new_status: Estado nuevo
            notes: Notas adicionales del cambio
        """
        try:
            # Solo notificar en cambios significativos
            # Cambios que notifican al cliente
            significant_changes = [
                # Aprobación inicial
                ('pending', 'approved'),
                ('draft', 'pending'),
                
                # Inicio del proceso
                ('approved', 'in_progress'),
                
                # Progreso del reclutamiento
                ('in_progress', 'candidates_found'),
                ('candidates_found', 'in_evaluation'),
                ('in_evaluation', 'in_interview'),
                ('in_interview', 'finalists'),
                
                # Finalización
                ('finalists', 'completed'),
                ('in_progress', 'completed'),
                ('in_interview', 'completed'),
                
                # Cancelación
                ('in_progress', 'cancelled'),
                ('in_evaluation', 'cancelled'),
                ('in_interview', 'cancelled'),
            ]
            
            if (old_status, new_status) not in significant_changes:
                logger.debug(f"Cambio de estado {old_status} -> {new_status} no requiere notificación al cliente")
                return
            
            client = profile.client
            contact_email = ClientNotificationService.get_primary_contact_email(client)
            
            # Mensajes personalizados según el cambio de estado
            status_messages = {
                # Inicio
                ('draft', 'pending'): 'Tu perfil ha sido enviado para revisión.',
                ('pending', 'approved'): 'Tu perfil ha sido aprobado y está listo para iniciar.',
                ('approved', 'in_progress'): 'Hemos iniciado la búsqueda activa de candidatos.',
                
                # Progreso
                ('in_progress', 'candidates_found'): '¡Buenas noticias! Hemos encontrado candidatos para tu posición.',
                ('candidates_found', 'in_evaluation'): 'Estamos evaluando los candidatos encontrados.',
                ('in_evaluation', 'in_interview'): 'Hemos iniciado el proceso de entrevistas.',
                ('in_interview', 'finalists'): 'Hemos seleccionado a los finalistas para tu consideración.',
                
                # Finalización
                ('finalists', 'completed'): '¡Excelente! Hemos completado exitosamente el proceso.',
                ('in_progress', 'completed'): 'El proceso de reclutamiento ha sido completado.',
                ('in_interview', 'completed'): 'El proceso de entrevistas y selección ha finalizado.',
                
                # Cancelación
                ('in_progress', 'cancelled'): 'El proceso ha sido cancelado según lo solicitado.',
                ('in_evaluation', 'cancelled'): 'La evaluación de candidatos ha sido cancelada.',
                ('in_interview', 'cancelled'): 'El proceso de entrevistas ha sido cancelado.',
            }
            
            context = {
                'client_name': client.company_name,
                'contact_name': client.contact_name,
                'position_title': profile.position_title,
                'old_status': old_status,
                'new_status': new_status,
                'old_status_display': dict(Profile.STATUS_CHOICES).get(old_status, old_status),
                'new_status_display': dict(Profile.STATUS_CHOICES).get(new_status, new_status),
                'status_message': status_messages.get((old_status, new_status), 'El estado de tu perfil ha sido actualizado.'),
                'notes': notes,
                'profile_url': f"{settings.SITE_URL}/profiles/{profile.id}/",
                'updated_date': timezone.now().strftime('%d de %B, %Y a las %H:%M'),
            }
            
            # Enviar email de forma asíncrona
            from .tasks import send_client_email_task
            send_client_email_task.delay(
                template_name='client_profile_status_changed',
                recipient_email=contact_email,
                context=context
            )
            
            logger.info(f"Notificación de cambio de estado enviada a {contact_email} para perfil #{profile.id}")
            
        except Exception as e:
            logger.error(f"Error enviando notificación de cambio de estado para perfil #{profile.id}: {e}")
    
    @staticmethod
    def send_weekly_candidates_digest(profile):
        """
        Envía resumen semanal de candidatos agregados a un perfil
        Se ejecuta automáticamente cada lunes por Celery Beat
        
        Args:
            profile: Instancia del modelo Profile
        """
        try:
            # Obtener candidatos agregados en los últimos 7 días
            one_week_ago = timezone.now() - timedelta(days=7)
            new_candidates = CandidateProfile.objects.filter(
                profile=profile,
                applied_at__gte=one_week_ago
            ).select_related('candidate').order_by('-match_percentage')
            
            # No enviar si no hay candidatos nuevos
            if not new_candidates.exists():
                logger.debug(f"No hay candidatos nuevos para el perfil #{profile.id} en la última semana")
                return
            
            client = profile.client
            contact_email = ClientNotificationService.get_primary_contact_email(client)
            
            # Preparar datos de candidatos
            candidates_data = []
            for cp in new_candidates[:10]:  # Máximo 10 en el resumen
                candidates_data.append({
                    'name': cp.candidate.full_name,
                    'position': cp.candidate.current_position or 'No especificado',
                    'company': cp.candidate.current_company or 'No especificado',
                    'match_percentage': cp.match_percentage or 0,
                    'years_experience': cp.candidate.years_of_experience or 0,
                    'status_display': cp.get_status_display(),
                    'education_level': cp.candidate.education_level or 'No especificado',
                })
            
            context = {
                'client_name': client.company_name,
                'contact_name': client.contact_name,
                'position_title': profile.position_title,
                'candidates_count': new_candidates.count(),
                'candidates': candidates_data,
                'has_more': new_candidates.count() > 10,
                'profile_url': f"{settings.SITE_URL}/profiles/{profile.id}/",
                'week_start': one_week_ago.strftime('%d de %B'),
                'week_end': timezone.now().strftime('%d de %B, %Y'),
            }
            
            # Enviar email de forma asíncrona
            from .tasks import send_client_email_task
            send_client_email_task.delay(
                template_name='client_weekly_candidates_digest',
                recipient_email=contact_email,
                context=context
            )
            
            logger.info(f"Resumen semanal de candidatos enviado a {contact_email} para perfil #{profile.id}")
            
        except Exception as e:
            logger.error(f"Error enviando resumen semanal para perfil #{profile.id}: {e}")
    
    @staticmethod
    def notify_deadline_approaching(profile):
        """
        Notifica al cliente que la fecha límite está próxima (3 días antes)
        
        Args:
            profile: Instancia del modelo Profile
        """
        try:
            if not profile.deadline:
                return
            
            days_remaining = (profile.deadline - timezone.now().date()).days
            
            # Solo notificar 3 días antes
            if days_remaining != 3:
                return
            
            client = profile.client
            contact_email = ClientNotificationService.get_primary_contact_email(client)
            
            # Calcular progreso
            total_candidates = CandidateProfile.objects.filter(profile=profile).count()
            interviewed = CandidateProfile.objects.filter(
                profile=profile,
                status__in=['interview_scheduled', 'interviewed', 'offered', 'accepted']
            ).count()
            
            context = {
                'client_name': client.company_name,
                'contact_name': client.contact_name,
                'position_title': profile.position_title,
                'deadline': profile.deadline.strftime('%d de %B, %Y'),
                'days_remaining': days_remaining,
                'profile_url': f"{settings.SITE_URL}/profiles/{profile.id}/",
                'total_candidates': total_candidates,
                'interviewed_candidates': interviewed,
                'supervisor_name': profile.assigned_to.get_full_name() if profile.assigned_to else 'Sin asignar',
            }
            
            # Enviar email de forma asíncrona
            from .tasks import send_client_email_task
            send_client_email_task.delay(
                template_name='client_deadline_reminder',
                recipient_email=contact_email,
                context=context
            )
            
            logger.info(f"Recordatorio de deadline enviado a {contact_email} para perfil #{profile.id}")
            
        except Exception as e:
            logger.error(f"Error enviando recordatorio de deadline para perfil #{profile.id}: {e}")
    
    @staticmethod
    def send_weekly_general_report(override_recipients=None):
        """
        Envía un reporte general semanal con estadísticas de todo el sistema
        Se envía al equipo administrativo (Directors y Admins)
        Se ejecuta cada lunes a las 9:00 AM
        
        Args:
            override_recipients: lista opcional de emails para envío de prueba
        
        Returns:
            int: Número de reportes enviados
        """
        try:
            from apps.accounts.models import User
            from apps.clients.models import Client as ClientModel
            from django.db.models import Count, Q, Avg
            import base64
            
            # Obtener usuarios que deben recibir el reporte (Directores y Admins)
            if override_recipients:
                recipient_emails = override_recipients
            else:
                recipients = User.objects.filter(
                    Q(role='admin') | Q(role='director'),
                    is_active=True
                )
                
                if not recipients.exists():
                    logger.warning("No hay destinatarios para el reporte general semanal")
                    return 0
                
                recipient_emails = None
            
            # Calcular período (última semana)
            week_end = timezone.now()
            week_start = week_end - timedelta(days=7)
            
            # Estadísticas de Perfiles
            total_profiles = Profile.objects.count()
            active_profiles = Profile.objects.filter(
                status__in=[Profile.STATUS_APPROVED, Profile.STATUS_IN_PROGRESS]
            ).count()
            completed_this_week = Profile.objects.filter(
                status=Profile.STATUS_COMPLETED,
                completed_at__gte=week_start
            ).count()
            new_profiles_this_week = Profile.objects.filter(
                created_at__gte=week_start
            ).count()
            completed_profiles = Profile.objects.filter(status=Profile.STATUS_COMPLETED).count()
            
            # Estadísticas de Candidatos
            total_candidates = CandidateProfile.objects.count()
            new_candidates_this_week = CandidateProfile.objects.filter(
                applied_at__gte=week_start
            ).count()
            interviewed_this_week = CandidateProfile.objects.filter(
                status__in=['interview_scheduled', 'interviewed'],
                applied_at__gte=week_start
            ).count()
            hired_this_week = CandidateProfile.objects.filter(
                status='accepted',
                applied_at__gte=week_start
            ).count()
            
            # Matching promedio
            avg_matching = CandidateProfile.objects.filter(
                applied_at__gte=week_start
            ).aggregate(avg=Avg('match_percentage'))['avg'] or 0
            
            # ═══════════════════════════════════════
            # NUEVOS DATOS
            # ═══════════════════════════════════════
            
            # Total de clientes activos
            total_clients = ClientModel.objects.filter(is_active=True).count()
            
            # Tasa de cumplimiento
            compliance_rate = round((completed_profiles / total_profiles * 100), 1) if total_profiles > 0 else 0
            
            # Perfiles activos con fecha límite y días restantes
            today = timezone.now()
            profiles_with_deadlines = []
            active_deadline_profiles = Profile.objects.exclude(
                status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
            ).filter(deadline__isnull=False).select_related('client').order_by('deadline')
            
            for profile in active_deadline_profiles:
                days_remaining = (profile.deadline - today.date()).days
                positions = profile.number_of_positions or 1
                accepted = CandidateProfile.objects.filter(profile=profile, status='accepted').count()
                fulfillment_rate = round((accepted / positions * 100), 1) if positions > 0 else 0
                profiles_with_deadlines.append({
                    'position_title': profile.position_title,
                    'client_name': profile.client.company_name,
                    'status_display': profile.get_status_display(),
                    'deadline': profile.deadline.strftime('%d/%m/%Y'),
                    'days_remaining': days_remaining,
                    'fulfillment_rate': fulfillment_rate,
                    'is_overdue': days_remaining < 0,
                })
            
            # Clientes con peor tasa de cumplimiento
            worst_compliance_clients = []
            for client in ClientModel.objects.filter(is_active=True):
                client_profiles = Profile.objects.filter(client=client)
                client_total = client_profiles.count()
                if client_total == 0:
                    continue
                client_completed = client_profiles.filter(status=Profile.STATUS_COMPLETED).count()
                client_active = client_profiles.exclude(
                    status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
                ).count()
                success_rate = round((client_completed / client_total * 100), 1)
                worst_compliance_clients.append({
                    'company_name': client.company_name,
                    'total_profiles': client_total,
                    'active_profiles': client_active,
                    'completed_profiles': client_completed,
                    'success_rate': success_rate,
                })
            worst_compliance_clients.sort(key=lambda x: x['success_rate'])
            worst_compliance_clients = worst_compliance_clients[:5]
            
            # Perfiles por estado
            profiles_by_status = []
            for status_code, status_name in Profile.STATUS_CHOICES:
                count = Profile.objects.filter(status=status_code).count()
                if count > 0:
                    profiles_by_status.append({
                        'status': status_name,
                        'count': count
                    })
            
            # Top 5 perfiles más activos (más candidatos esta semana)
            top_profiles = Profile.objects.filter(
                profile_candidates__applied_at__gte=week_start
            ).annotate(
                weekly_candidates=Count('profile_candidates')
            ).order_by('-weekly_candidates')[:5]

            top_profiles_data = []
            for profile in top_profiles:
                top_profiles_data.append({
                    'position_title': profile.position_title,
                    'client_name': profile.client.company_name,
                    'candidates_count': profile.weekly_candidates,
                    'status_display': profile.get_status_display(),
                })
            
            # ═══════════════════════════════════════
            # GENERAR PDF DEL REPORTE INTERNO
            # ═══════════════════════════════════════
            attachments = None
            try:
                from .internal_report_pdf import generate_internal_report_pdf
                pdf_bytes = generate_internal_report_pdf()
                if pdf_bytes:
                    pdf_b64 = base64.b64encode(pdf_bytes).decode('utf-8')
                    attachments = [{
                        'filename': f'Reporte_Interno_Bausen_{today.strftime("%Y%m%d")}.pdf',
                        'content': pdf_b64,
                        'mimetype': 'application/pdf',
                    }]
                    logger.info("PDF del reporte interno generado y adjuntado exitosamente")
            except Exception as e:
                logger.error(f"Error generando PDF del reporte interno: {e}")
            
            # Contexto del reporte
            # Importar logos base64 para email HTML
            from .logo_data import BAUSEN_LOGO_BASE64, BAUSEN_LOGO_WHITE_BASE64
            
            context = {
                'week_start': week_start.strftime('%d de %B, %Y'),
                'week_end': week_end.strftime('%d de %B, %Y'),
                'total_profiles': total_profiles,
                'active_profiles': active_profiles,
                'completed_this_week': completed_this_week,
                'new_profiles_this_week': new_profiles_this_week,
                'total_candidates': total_candidates,
                'new_candidates_this_week': new_candidates_this_week,
                'interviewed_this_week': interviewed_this_week,
                'hired_this_week': hired_this_week,
                'avg_matching': round(avg_matching, 1),
                'profiles_by_status': profiles_by_status,
                'top_profiles': top_profiles_data,
                # Nuevos datos
                'total_clients': total_clients,
                'compliance_rate': compliance_rate,
                'profiles_with_deadlines': profiles_with_deadlines,
                'worst_compliance_clients': worst_compliance_clients,
                'site_name': getattr(settings, 'SITE_NAME', 'PReclutamiento'),
                'dashboard_url': f"{settings.SITE_URL}/director/",
                # Logos para email HTML (embebidos como data URI para evitar adjuntos)
                'bausen_logo': BAUSEN_LOGO_BASE64,
                'bausen_logo_white': BAUSEN_LOGO_WHITE_BASE64,
            }
            
            # Enviar reporte a cada destinatario
            sent_count = 0
            
            if override_recipients:
                # Modo de prueba: enviar a emails específicos
                for email_addr in override_recipients:
                    try:
                        context['user_name'] = email_addr.split('@')[0].replace('.', ' ').title()
                        
                        from .tasks import send_client_email_task
                        send_client_email_task.delay(
                            template_name='weekly_general_report',
                            recipient_email=email_addr,
                            context=context,
                            attachments=attachments
                        )
                        sent_count += 1
                        
                    except Exception as e:
                        logger.error(f"Error enviando reporte general a {email_addr}: {e}")
                        continue
            else:
                for user in recipients:
                    try:
                        context['user_name'] = user.get_full_name()
                        
                        from .tasks import send_client_email_task
                        send_client_email_task.delay(
                            template_name='weekly_general_report',
                            recipient_email=user.email,
                            context=context,
                            attachments=attachments
                        )
                        sent_count += 1
                        
                    except Exception as e:
                        logger.error(f"Error enviando reporte general a {user.email}: {e}")
                        continue
            
            logger.info(f"Reporte general semanal enviado a {sent_count} destinatarios")
            return sent_count
            
        except Exception as e:
            logger.error(f"Error generando reporte general semanal: {e}")
            return 0