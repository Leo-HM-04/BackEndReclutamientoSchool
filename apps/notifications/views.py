"""
Views para el sistema de notificaciones
Maneja la lógica de negocio y endpoints de la API
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q, Count, Avg
from django_filters.rest_framework import DjangoFilterBackend

from django.template import Template, Context
from django.conf import settings

from .models import (
    NotificationTemplate,
    Notification,
    NotificationPreference,
    EmailLog
)
from .serializers import (
    NotificationTemplateSerializer,
    NotificationTemplateListSerializer,
    NotificationSerializer,
    NotificationListSerializer,
    NotificationCreateSerializer,
    NotificationPreferenceSerializer,
    EmailLogSerializer,
    EmailLogListSerializer,
    BulkNotificationSerializer,
    MarkAsReadSerializer,
    NotificationStatsSerializer,
    EmailTemplateManagementSerializer
)
from apps.accounts.permissions import IsAdminUser, IsDirectorOrAbove, IsSupervisorOrAbove


class NotificationTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de plantillas de notificación
    
    Endpoints:
    - GET /api/notifications/templates/ - Listar plantillas
    - POST /api/notifications/templates/ - Crear plantilla
    - GET /api/notifications/templates/{id}/ - Detalle de plantilla
    - PUT /api/notifications/templates/{id}/ - Actualizar plantilla
    - DELETE /api/notifications/templates/{id}/ - Eliminar plantilla
    - POST /api/notifications/templates/{id}/duplicate/ - Duplicar plantilla
    - POST /api/notifications/templates/{id}/test/ - Probar plantilla
    """
    
    queryset = NotificationTemplate.objects.all()
    permission_classes = [IsAuthenticated, IsDirectorOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'notification_type', 'is_active', 'priority']
    search_fields = ['name', 'title', 'description']
    ordering_fields = ['created_at', 'name', 'priority']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Usar serializer simplificado para listados"""
        if self.action == 'list':
            return NotificationTemplateListSerializer
        return NotificationTemplateSerializer
    
    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """
        Duplicar una plantilla de notificación
        """
        template = self.get_object()
        
        new_template = NotificationTemplate.objects.create(
            name=f"{template.name}_copy",
            title=f"{template.title} (Copia)",
            description=template.description,
            category=template.category,
            notification_type=template.notification_type,
            email_subject=template.email_subject,
            email_body_html=template.email_body_html,
            email_body_text=template.email_body_text,
            in_app_title=template.in_app_title,
            in_app_message=template.in_app_message,
            is_active=False,
            priority=template.priority,
            available_variables=template.available_variables,
            created_by=request.user
        )
        
        serializer = self.get_serializer(new_template)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """
        Probar una plantilla enviando una notificación de prueba
        Body: {"recipient_id": 1, "context": {...}}
        """
        template = self.get_object()
        
        recipient_id = request.data.get('recipient_id')
        context = request.data.get('context', {})
        
        if not recipient_id:
            return Response(
                {'error': 'recipient_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from apps.accounts.models import User
            recipient = User.objects.get(id=recipient_id)
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Crear notificación de prueba
        from .services import NotificationService
        notification = NotificationService.create_notification(
            template=template,
            recipient=recipient,
            context=context
        )
        
        # Enviar inmediatamente
        NotificationService.send_notification(notification)
        
        serializer = NotificationSerializer(notification)
        return Response(serializer.data)


class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de notificaciones
    
    Endpoints principales:
    - GET /api/notifications/ - Listar notificaciones
    - POST /api/notifications/ - Crear notificación
    - GET /api/notifications/{id}/ - Detalle de notificación
    - DELETE /api/notifications/{id}/ - Eliminar notificación
    
    Acciones especiales:
    - GET /api/notifications/unread/ - Notificaciones no leídas
    - POST /api/notifications/{id}/mark_as_read/ - Marcar como leída
    - POST /api/notifications/mark_all_as_read/ - Marcar todas como leídas
    - POST /api/notifications/send_bulk/ - Envío masivo
    - GET /api/notifications/statistics/ - Estadísticas
    - DELETE /api/notifications/clear_read/ - Limpiar leídas
    """
    
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'notification_type', 'priority']
    search_fields = ['title', 'message']
    ordering_fields = ['created_at', 'priority', 'read_at']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Usar serializer simplificado para listados"""
        if self.action == 'list':
            return NotificationListSerializer
        return NotificationSerializer
    
    def get_queryset(self):
        """
        Usuarios ven solo sus propias notificaciones
        Admin y Director pueden ver todas
        """
        user = self.request.user
        
        if user.is_admin or user.is_director:
            return Notification.objects.all()
        
        return Notification.objects.filter(recipient=user)
    
    def create(self, request, *args, **kwargs):
        """
        Crear notificación desde plantilla
        Body: {
            "template_name": "evaluation_assigned",
            "recipient_id": 5,
            "context": {...}
        }
        """
        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        template_name = serializer.validated_data['template_name']
        recipient_id = serializer.validated_data.get('recipient_id')
        recipient_ids = serializer.validated_data.get('recipient_ids', [])
        context = serializer.validated_data['context']
        send_immediately = serializer.validated_data['send_immediately']
        
        # Obtener plantilla
        try:
            template = NotificationTemplate.objects.get(name=template_name)
        except NotificationTemplate.DoesNotExist:
            return Response(
                {'error': 'Plantilla no encontrada'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Crear notificaciones
        from .services import NotificationService
        notifications = []
        
        if recipient_id:
            recipient_ids = [recipient_id]
        
        from apps.accounts.models import User
        for uid in recipient_ids:
            try:
                recipient = User.objects.get(id=uid)
                notification = NotificationService.create_notification(
                    template=template,
                    recipient=recipient,
                    context=context
                )
                
                if send_immediately:
                    NotificationService.send_notification(notification)
                
                notifications.append(notification)
            except User.DoesNotExist:
                continue
        
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def unread(self, request):
        """
        Obtener solo notificaciones no leídas del usuario actual
        """
        notifications = self.get_queryset().filter(
            recipient=request.user,
            read_at__isnull=True
        )
        
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """
        Marcar una notificación como leída
        """
        notification = self.get_object()
        notification.mark_as_read()
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_as_unread(self, request, pk=None):
        """
        Marcar una notificación como no leída (quita read_at)
        """
        notification = self.get_object()
        # Clear read_at and set status back to 'sent' if it was 'read'
        if notification.read_at is not None:
            notification.read_at = None
            notification.status = 'sent'
            notification.save(update_fields=['read_at', 'status'])
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """
        Marcar todas las notificaciones del usuario como leídas
        """
        updated = self.get_queryset().filter(
            recipient=request.user,
            read_at__isnull=True
        ).update(
            read_at=timezone.now(),
            status='read'
        )
        
        return Response({'marked_as_read': updated})
    
    @action(detail=False, methods=['post'], permission_classes=[IsDirectorOrAbove])
    def send_bulk(self, request):
        """
        Enviar notificaciones masivas
        Body: {
            "template_name": "...",
            "recipient_ids": [1, 2, 3],
            "context": {...}
        }
        """
        serializer = BulkNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        template_name = serializer.validated_data['template_name']
        recipient_ids = serializer.validated_data['recipient_ids']
        context = serializer.validated_data['context']
        send_immediately = serializer.validated_data['send_immediately']
        
        # Obtener plantilla
        try:
            template = NotificationTemplate.objects.get(name=template_name)
        except NotificationTemplate.DoesNotExist:
            return Response(
                {'error': 'Plantilla no encontrada'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Crear notificaciones
        from .services import NotificationService
        from apps.accounts.models import User
        
        created_count = 0
        sent_count = 0
        
        for recipient_id in recipient_ids:
            try:
                recipient = User.objects.get(id=recipient_id)
                notification = NotificationService.create_notification(
                    template=template,
                    recipient=recipient,
                    context=context
                )
                created_count += 1
                
                if send_immediately:
                    success = NotificationService.send_notification(notification)
                    if success:
                        sent_count += 1
            except User.DoesNotExist:
                continue
        
        return Response({
            'created': created_count,
            'sent': sent_count,
            'total_recipients': len(recipient_ids)
        })
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Obtener estadísticas de notificaciones del usuario
        """
        user_notifications = self.get_queryset().filter(recipient=request.user)
        
        total = user_notifications.count()
        unread = user_notifications.filter(read_at__isnull=True).count()
        read = user_notifications.filter(read_at__isnull=False).count()
        pending = user_notifications.filter(status='pending').count()
        failed = user_notifications.filter(status='failed').count()
        
        # Estadísticas de emails
        email_logs = EmailLog.objects.filter(
            notification__recipient=request.user
        )
        total_emails = email_logs.count()
        emails_sent = email_logs.filter(status='sent').count()
        emails_opened = email_logs.filter(opened_at__isnull=False).count()
        emails_clicked = email_logs.filter(clicked_at__isnull=False).count()
        
        email_delivery_rate = (emails_sent / total_emails * 100) if total_emails > 0 else 0
        email_open_rate = (emails_opened / emails_sent * 100) if emails_sent > 0 else 0
        
        stats = {
            'total_notifications': total,
            'unread_notifications': unread,
            'read_notifications': read,
            'pending_notifications': pending,
            'failed_notifications': failed,
            'total_emails_sent': total_emails,
            'emails_opened': emails_opened,
            'emails_clicked': emails_clicked,
            'email_delivery_rate': round(email_delivery_rate, 2),
            'email_open_rate': round(email_open_rate, 2)
        }
        
        serializer = NotificationStatsSerializer(data=stats)
        serializer.is_valid()
        return Response(serializer.data)
    
    @action(detail=False, methods=['delete'])
    def clear_read(self, request):
        """
        Eliminar todas las notificaciones leídas del usuario
        """
        deleted = self.get_queryset().filter(
            recipient=request.user,
            read_at__isnull=False
        ).delete()
        
        return Response({'deleted': deleted[0]})


class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de preferencias de notificación
    
    Endpoints:
    - GET /api/notifications/preferences/ - Obtener preferencias
    - PUT /api/notifications/preferences/{id}/ - Actualizar preferencias
    - GET /api/notifications/preferences/my_preferences/ - Mis preferencias
    """
    
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Usuarios solo ven sus propias preferencias"""
        user = self.request.user
        
        if user.is_admin:
            return NotificationPreference.objects.all()
        
        return NotificationPreference.objects.filter(user=user)
    
    @action(detail=False, methods=['get', 'put', 'patch'])
    def my_preferences(self, request):
        """
        Obtener o actualizar las preferencias del usuario actual
        """
        # Crear preferencias si no existen
        preferences, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )
        
        if request.method == 'GET':
            serializer = self.get_serializer(preferences)
            return Response(serializer.data)
        
        # PUT o PATCH
        serializer = self.get_serializer(
            preferences,
            data=request.data,
            partial=(request.method == 'PATCH')
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data)


class EmailLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para visualización de logs de email
    Solo lectura
    
    Endpoints:
    - GET /api/notifications/email-logs/ - Listar logs
    - GET /api/notifications/email-logs/{id}/ - Detalle de log
    """
    
    permission_classes = [IsAuthenticated, IsDirectorOrAbove]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'recipient']
    search_fields = ['recipient', 'subject']
    ordering_fields = ['created_at', 'sent_at']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Usar serializer simplificado para listados"""
        if self.action == 'list':
            return EmailLogListSerializer
        return EmailLogSerializer
    
    def get_queryset(self):
        """Admins ven todos los logs, otros solo logs relacionados con ellos"""
        user = self.request.user
        
        if user.is_admin:
            return EmailLog.objects.all()
        
        # Directors ven logs de sus notificaciones
        return EmailLog.objects.filter(
            notification__recipient=user
        )

class EmailTemplateManagementViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para gestión y visualización de plantillas de correo.
    Solo lectura - las plantillas se editan desde Django Admin.
    """
    queryset = NotificationTemplate.objects.filter(
        notification_type__in=['email', 'both']
    ).order_by('category', 'name')
    serializer_class = EmailTemplateManagementSerializer
    permission_classes = [IsAuthenticated]
    
    def list(self, request, *args, **kwargs):
        """
        Listar todas las plantillas de correo con información completa
        """
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        
        # Organizar por categoría
        templates_by_category = {}
        for template_data in serializer.data:
            category = template_data['category']
            if category not in templates_by_category:
                templates_by_category[category] = []
            templates_by_category[category].append(template_data)
        
        return Response({
            'count': len(serializer.data),
            'templates': serializer.data,
            'templates_by_category': templates_by_category,
            'categories': {
                'evaluation': 'Evaluaciones',
                'candidate': 'Candidatos',
                'profile': 'Perfiles',
                'system': 'Sistema',
                'reminder': 'Recordatorios',
                'alert': 'Alertas'
            }
        })
    
    @action(detail=True, methods=['post'])
    def preview(self, request, pk=None):
        """
        Generar preview de una plantilla con datos de ejemplo
        
        POST /api/notifications/email-templates/{id}/preview/
        Body (opcional): { "custom_context": {...} }
        """
        template = self.get_object()
        
        # Datos de ejemplo según el tipo de plantilla
        from .logo_data import BAUSEN_LOGO_BASE64
        sample_contexts = {
            'candidate_status_change': {
                'candidate_name': 'Juan Pérez García',
                'old_status': 'new',
                'new_status': 'qualified',
                'status_display': 'Calificado',
                'changed_by': 'María González',
                'notes': 'El candidato cumple con todos los requisitos técnicos y mostró excelente actitud durante la entrevista inicial.',
                'candidate_url': f"{settings.SITE_URL}/candidates/123/",
                'site_name': getattr(settings, 'SITE_NAME', 'PReclutamiento'),
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year,
                'bausen_logo_cid': 'bausen_logo',
                'bausen_logo_white_cid': 'bausen_logo_white'
            },
            'profile_match_notification': {
                'candidate_name': 'Ana María López',
                'profile_title': 'Desarrollador Full Stack Senior',
                'client_name': 'TechCorp Solutions',
                'match_percentage': 87,
                'key_skills': ['Python', 'Django', 'React', 'PostgreSQL', 'Docker'],
                'profile_url': f"{settings.SITE_URL}/profiles/45/",
                'candidate_url': f"{settings.SITE_URL}/candidates/67/",
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            },
            'evaluation_assigned': {
                'candidate_name': 'Carlos Rodríguez',
                'evaluation_title': 'Evaluación Técnica Python/Django',
                'duration_minutes': 60,
                'expires_at': (timezone.now() + timezone.timedelta(days=7)).strftime('%d de %B, %Y'),
                'evaluation_url': f"{settings.SITE_URL}/evaluations/token/abc123/",
                'assigned_by': 'Director de RH',
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            },
            'evaluation_reviewed': {
                'candidate_name': 'Laura Martínez',
                'evaluation_title': 'Evaluación de Competencias',
                'final_score': 85.5,
                'passed': 'Aprobada',
                'evaluator_comments': 'Excelente comprensión de los conceptos. Respuestas completas y bien fundamentadas.',
                'reviewer_name': 'Dr. Roberto Sánchez',
                'evaluation_url': f"{settings.SITE_URL}/evaluations/89/",
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            },
            'client_weekly_candidates_digest': {
                'client_name': 'Innovatech SA de CV',
                'contact_name': 'Lic. Patricia Hernández',
                'position_title': 'Gerente de Proyectos',
                'candidates_count': 5,
                'candidates': [
                    {
                        'name': 'Jorge Luis Morales',
                        'position': 'Gerente de Proyectos',
                        'company': 'TechStart México',
                        'years_experience': 8,
                        'education_level': 'Maestría en Administración',
                        'match_percentage': 92,
                        'status_display': 'En Revisión'
                    },
                    {
                        'name': 'Diana Fernández',
                        'position': 'Project Manager Senior',
                        'company': 'Global Solutions',
                        'years_experience': 6,
                        'education_level': 'Licenciatura en Ingeniería',
                        'match_percentage': 85,
                        'status_display': 'Preseleccionado'
                    },
                    {
                        'name': 'Ricardo Vega',
                        'position': 'Coordinador de Proyectos',
                        'company': 'Consultoría Delta',
                        'years_experience': 5,
                        'education_level': 'Licenciatura en Administración',
                        'match_percentage': 78,
                        'status_display': 'En Revisión'
                    }
                ],
                'week_start': '01 de enero',
                'week_end': '05 de enero, 2026',
                'profile_url': f"{settings.SITE_URL}/profiles/12/",
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            },
            'client_deadline_reminder': {
                'client_name': 'Corporativo ABC',
                'contact_name': 'Ing. Fernando Torres',
                'position_title': 'Director de Tecnología',
                'deadline': '08 de enero, 2026',
                'days_remaining': 3,
                'total_candidates': 12,
                'interviewed': 8,
                'progress_percentage': 67,
                'supervisor_name': 'Lic. Sandra Ruiz',
                'profile_url': f"{settings.SITE_URL}/profiles/34/",
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            },
            'weekly_general_report': {
                'report_date': timezone.now().strftime('%d de %B, %Y'),
                'week_start': '30 de diciembre, 2025',
                'week_end': '05 de enero, 2026',
                'total_candidates': 23,
                'total_evaluations': 15,
                'total_interviews': 8,
                'active_processes': 6,
                'metrics': {
                    'avg_match_score': 78.5,
                    'avg_evaluation_score': 82.3,
                    'hiring_rate': 35
                },
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            }
        }
        
        # Usar contexto personalizado si se proporciona, sino usar el de ejemplo
        custom_context = request.data.get('custom_context', {})
        context = sample_contexts.get(
            template.name,
            {
                'site_name': 'PReclutamiento',
                'site_url': settings.SITE_URL,
                'support_email': settings.DEFAULT_FROM_EMAIL,
                'year': timezone.now().year
            }
        )
        context.update(custom_context)
        # Asegurar que context incluya valores por defecto y logo
        context.setdefault('site_name', getattr(settings, 'SITE_NAME', 'PReclutamiento'))
        context.setdefault('site_url', settings.SITE_URL)
        context.setdefault('support_email', settings.DEFAULT_FROM_EMAIL)
        context.setdefault('year', timezone.now().year)
        context['bausen_logo_cid'] = 'bausen_logo'
        context['bausen_logo_white_cid'] = 'bausen_logo_white'
        
        try:
            # Renderizar plantilla
            django_template = Template(template.email_body_html)
            rendered_html = django_template.render(Context(context))
            
            return Response({
                'template_id': template.id,
                'template_name': template.name,
                'subject': template.email_subject,
                'rendered_html': rendered_html,
                'context_used': context
            })
        except Exception as e:
            return Response({
                'error': f'Error renderizando plantilla: {str(e)}',
                'template_id': template.id
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Obtener estadísticas generales de plantillas de correo
        
        GET /api/notifications/email-templates/statistics/
        """
        total = self.get_queryset().count()
        active = self.get_queryset().filter(is_active=True).count()
        inactive = total - active
        
        by_category = {}
        for template in self.get_queryset():
            category = template.get_category_display()
            by_category[category] = by_category.get(category, 0) + 1
        
        return Response({
            'total_templates': total,
            'active_templates': active,
            'inactive_templates': inactive,
            'by_category': by_category,
            'last_updated': self.get_queryset().order_by('-updated_at').first().updated_at if total > 0 else None
        })