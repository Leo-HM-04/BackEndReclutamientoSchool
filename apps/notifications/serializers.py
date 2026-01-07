"""
Serializers para el sistema de notificaciones
Maneja la serialización/deserialización de datos para la API REST
"""

from rest_framework import serializers
from django.utils import timezone
from .models import (
    NotificationTemplate,
    Notification,
    NotificationPreference,
    EmailLog
)
from .models import NotificationTemplate


class NotificationTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer completo para plantillas de notificación
    """
    created_by_name = serializers.CharField(
        source='created_by.get_full_name',
        read_only=True
    )
    category_display = serializers.CharField(
        source='get_category_display',
        read_only=True
    )
    notification_type_display = serializers.CharField(
        source='get_notification_type_display',
        read_only=True
    )
    priority_display = serializers.CharField(
        source='get_priority_display',
        read_only=True
    )
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id',
            'name',
            'title',
            'description',
            'category',
            'category_display',
            'notification_type',
            'notification_type_display',
            'email_subject',
            'email_body_html',
            'email_body_text',
            'in_app_title',
            'in_app_message',
            'is_active',
            'priority',
            'priority_display',
            'available_variables',
            'created_at',
            'updated_at',
            'created_by',
            'created_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Asignar el usuario actual como creador"""
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class NotificationTemplateListSerializer(serializers.ModelSerializer):
    """
    Serializer simplificado para listar plantillas
    """
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id',
            'name',
            'title',
            'category',
            'category_display',
            'notification_type',
            'is_active',
            'priority',
            'created_at'
        ]


class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer completo para notificaciones
    """
    recipient_name = serializers.CharField(
        source='recipient.get_full_name',
        read_only=True
    )
    recipient_email = serializers.EmailField(
        source='recipient.email',
        read_only=True
    )
    template_name = serializers.CharField(
        source='template.name',
        read_only=True
    )
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    notification_type_display = serializers.CharField(
        source='get_notification_type_display',
        read_only=True
    )
    priority_display = serializers.CharField(
        source='get_priority_display',
        read_only=True
    )
    is_unread = serializers.BooleanField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id',
            'recipient',
            'recipient_name',
            'recipient_email',
            'template',
            'template_name',
            'title',
            'message',
            'email_subject',
            'email_body',
            'status',
            'status_display',
            'notification_type',
            'notification_type_display',
            'priority',
            'priority_display',
            'context_data',
            'created_at',
            'sent_at',
            'read_at',
            'expires_at',
            'email_sent',
            'email_error',
            'action_url',
            'is_unread',
            'is_expired'
        ]
        read_only_fields = [
            'id',
            'created_at',
            'sent_at',
            'read_at',
            'email_sent',
            'email_error'
        ]


class NotificationListSerializer(serializers.ModelSerializer):
    """
    Serializer simplificado para listar notificaciones
    """
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_unread = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id',
            'title',
            'message',
            'status',
            'status_display',
            'priority',
            'created_at',
            'read_at',
            'is_unread',
            'action_url'
        ]


class NotificationCreateSerializer(serializers.Serializer):
    """
    Serializer para crear notificaciones desde una plantilla
    """
    template_name = serializers.CharField()
    recipient_id = serializers.IntegerField(required=False)
    recipient_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False
    )
    context = serializers.DictField(default=dict)
    send_immediately = serializers.BooleanField(default=True)
    
    def validate(self, data):
        """Validar que se proporcione al menos un destinatario"""
        if not data.get('recipient_id') and not data.get('recipient_ids'):
            raise serializers.ValidationError(
                "Debe proporcionar recipient_id o recipient_ids"
            )
        return data


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """
    Serializer para preferencias de notificación
    """
    user_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )
    
    class Meta:
        model = NotificationPreference
        fields = [
            'id',
            'user',
            'user_name',
            'email_notifications_enabled',
            'in_app_notifications_enabled',
            'notify_evaluations',
            'notify_candidates',
            'notify_profiles',
            'notify_system',
            'notify_reminders',
            'notify_alerts',
            'digest_enabled',
            'digest_time',
            'sound_enabled',
            'desktop_notifications',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class EmailLogSerializer(serializers.ModelSerializer):
    """
    Serializer para logs de email
    """
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    notification_id = serializers.IntegerField(
        source='notification.id',
        read_only=True
    )
    
    class Meta:
        model = EmailLog
        fields = [
            'id',
            'recipient',
            'subject',
            'body_text',
            'body_html',
            'notification',
            'notification_id',
            'status',
            'status_display',
            'sent_at',
            'error_message',
            'opened_at',
            'clicked_at',
            'created_at',
            'headers',
            'attachments'
        ]
        read_only_fields = ['id', 'created_at']


class EmailLogListSerializer(serializers.ModelSerializer):
    """
    Serializer simplificado para listar logs de email
    """
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = EmailLog
        fields = [
            'id',
            'recipient',
            'subject',
            'status',
            'status_display',
            'sent_at',
            'created_at'
        ]


class BulkNotificationSerializer(serializers.Serializer):
    """
    Serializer para envío masivo de notificaciones
    """
    template_name = serializers.CharField()
    recipient_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False
    )
    context = serializers.DictField(default=dict)
    send_immediately = serializers.BooleanField(default=False)


class MarkAsReadSerializer(serializers.Serializer):
    """
    Serializer para marcar notificaciones como leídas
    """
    notification_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False
    )


class NotificationStatsSerializer(serializers.Serializer):
    """
    Serializer para estadísticas de notificaciones
    """
    total_notifications = serializers.IntegerField()
    unread_notifications = serializers.IntegerField()
    read_notifications = serializers.IntegerField()
    pending_notifications = serializers.IntegerField()
    failed_notifications = serializers.IntegerField()
    total_emails_sent = serializers.IntegerField()
    emails_opened = serializers.IntegerField()
    emails_clicked = serializers.IntegerField()
    email_delivery_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    email_open_rate = serializers.DecimalField(max_digits=5, decimal_places=2)


class EmailTemplateManagementSerializer(serializers.ModelSerializer):
    """
    Serializer para el panel de gestión de correos
    Incluye información completa sobre cuándo y cómo se envían las plantillas
    """
    
    # Información adicional sobre cuándo se envía
    trigger_info = serializers.SerializerMethodField()
    recipients_info = serializers.SerializerMethodField()
    variables_info = serializers.SerializerMethodField()
    preview_html = serializers.SerializerMethodField()
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id',
            'name',
            'title',
            'description',
            'category',
            'notification_type',
            'email_subject',
            'email_body_html',
            'is_active',
            'priority',
            'trigger_info',
            'recipients_info',
            'variables_info',
            'preview_html',
            'created_at',
            'updated_at'
        ]
    
    def get_trigger_info(self, obj):
        """
        Información sobre cuándo se envía este correo
        """
        triggers = {
            'candidate_status_change': {
                'when': 'Cuando cambia el estado de un candidato',
                'frequency': 'Inmediato',
                'trigger_events': [
                    'Candidato calificado → qualified',
                    'Candidato en entrevista → interview',
                    'Candidato contratado → hired',
                    'Candidato rechazado → rejected'
                ],
                'automatic': True
            },
            'profile_match_notification': {
                'when': 'Cuando se encuentra una coincidencia entre candidato y perfil',
                'frequency': 'Inmediato',
                'trigger_events': [
                    'Match score > 70%',
                    'Análisis de CV completado',
                    'Candidato asignado a perfil'
                ],
                'automatic': True
            },
            'evaluation_assigned': {
                'when': 'Cuando se asigna una evaluación a un candidato',
                'frequency': 'Inmediato',
                'trigger_events': [
                    'Director asigna evaluación',
                    'Evaluación automática por perfil'
                ],
                'automatic': True
            },
            'evaluation_reviewed': {
                'when': 'Cuando se revisa y califica una evaluación',
                'frequency': 'Inmediato',
                'trigger_events': [
                    'Director revisa evaluación',
                    'Calificación completada',
                    'Feedback agregado'
                ],
                'automatic': True
            },
            'client_weekly_candidates_digest': {
                'when': 'Resumen semanal de candidatos para el cliente',
                'frequency': 'Semanal (Lunes 9:00 AM)',
                'trigger_events': [
                    'Nuevos candidatos agregados en la semana',
                    'Candidatos con match > 50%'
                ],
                'automatic': True,
                'scheduled': True
            },
            'client_deadline_reminder': {
                'when': 'Recordatorio de fecha límite próxima',
                'frequency': 'Una vez (3 días antes)',
                'trigger_events': [
                    'Fecha límite en 3 días',
                    'Proceso activo pendiente'
                ],
                'automatic': True,
                'scheduled': True
            },
            'client_profile_created': {
                'when': 'Cuando se crea un nuevo perfil de reclutamiento',
                'frequency': 'Inmediato',
                'trigger_events': [
                    'Director crea perfil nuevo',
                    'Perfil guardado en base de datos',
                    'Cliente tiene contacto principal'
                ],
                'automatic': True
            },
            'client_profile_status_changed': {
                'when': 'Cuando cambia el estado de un perfil de reclutamiento',
                'frequency': 'Inmediato',
                'trigger_events': [
                    'Estado cambia de draft → approved',
                    'Estado cambia a in_progress',
                    'Estado cambia a completed',
                    'Cualquier cambio de estado del perfil'
                ],
                'automatic': True
            },
            'weekly_general_report': {
                'when': 'Reporte general semanal del sistema',
                'frequency': 'Semanal (Lunes 8:00 AM)',
                'trigger_events': [
                    'Resumen de actividades',
                    'Métricas generales',
                    'Estadísticas de procesos'
                ],
                'automatic': True,
                'scheduled': True
            }
        }
        
        return triggers.get(obj.name, {
            'when': 'No especificado',
            'frequency': 'Variable',
            'trigger_events': [],
            'automatic': False
        })
    
    def get_recipients_info(self, obj):
        """
        Información sobre quién recibe este correo
        """
        recipients = {
            'candidate_status_change': {
                'primary': 'Candidato',
                'cc': [],
                'description': 'El candidato cuyo estado cambió recibe notificación del nuevo estado'
            },
            'profile_match_notification': {
                'primary': 'Director/Supervisor',
                'cc': [],
                'description': 'El director recibe notificación de nuevos candidatos que coinciden con perfiles activos'
            },
            'evaluation_assigned': {
                'primary': 'Candidato',
                'cc': [],
                'description': 'El candidato recibe enlace para realizar la evaluación asignada'
            },
            'evaluation_reviewed': {
                'primary': 'Candidato',
                'cc': [],
                'description': 'El candidato recibe los resultados de su evaluación'
            },
            'client_weekly_candidates_digest': {
                'primary': 'Cliente (contacto principal)',
                'cc': [],
                'description': 'El contacto principal del cliente recibe resumen de candidatos de la semana'
            },
            'client_deadline_reminder': {
                'primary': 'Cliente (contacto principal)',
                'cc': [],
                'description': 'El contacto del cliente recibe recordatorio de fecha límite próxima'
            },
            'client_profile_created': {
                'primary': 'Cliente (contacto principal)',
                'cc': [],
                'description': 'El contacto principal del cliente recibe notificación de que su perfil ha sido creado'
            },
            'client_profile_status_changed': {
                'primary': 'Cliente (contacto principal)',
                'cc': [],
                'description': 'El contacto del cliente recibe notificación de cambios en el estado del perfil'
            },
            'weekly_general_report': {
                'primary': 'Director',
                'cc': ['Supervisores'],
                'description': 'Directores y supervisores reciben reporte semanal de actividades'
            }
        }
        
        return recipients.get(obj.name, {
            'primary': 'No especificado',
            'cc': [],
            'description': 'No especificado'
        })
    
    def get_variables_info(self, obj):
        """
        Variables disponibles en la plantilla
        """
        variables = {
            'candidate_status_change': [
                {'name': 'candidate_name', 'description': 'Nombre completo del candidato'},
                {'name': 'old_status', 'description': 'Estado anterior'},
                {'name': 'new_status', 'description': 'Nuevo estado'},
                {'name': 'status_display', 'description': 'Estado en formato legible'},
                {'name': 'changed_by', 'description': 'Usuario que realizó el cambio'},
                {'name': 'notes', 'description': 'Notas del cambio'},
                {'name': 'candidate_url', 'description': 'URL al perfil del candidato'}
            ],
            'profile_match_notification': [
                {'name': 'candidate_name', 'description': 'Nombre del candidato'},
                {'name': 'profile_title', 'description': 'Título del perfil'},
                {'name': 'client_name', 'description': 'Nombre del cliente'},
                {'name': 'match_percentage', 'description': 'Porcentaje de coincidencia'},
                {'name': 'key_skills', 'description': 'Habilidades clave coincidentes'},
                {'name': 'profile_url', 'description': 'URL al perfil'},
                {'name': 'candidate_url', 'description': 'URL al candidato'}
            ],
            'evaluation_assigned': [
                {'name': 'candidate_name', 'description': 'Nombre del candidato'},
                {'name': 'evaluation_title', 'description': 'Título de la evaluación'},
                {'name': 'duration_minutes', 'description': 'Duración en minutos'},
                {'name': 'expires_at', 'description': 'Fecha de expiración'},
                {'name': 'evaluation_url', 'description': 'URL para realizar la evaluación'},
                {'name': 'assigned_by', 'description': 'Usuario que asignó'}
            ],
            'evaluation_reviewed': [
                {'name': 'candidate_name', 'description': 'Nombre del candidato'},
                {'name': 'evaluation_title', 'description': 'Título de la evaluación'},
                {'name': 'final_score', 'description': 'Calificación final'},
                {'name': 'passed', 'description': 'Aprobado/No aprobado'},
                {'name': 'evaluator_comments', 'description': 'Comentarios del evaluador'},
                {'name': 'reviewer_name', 'description': 'Nombre del revisor'},
                {'name': 'evaluation_url', 'description': 'URL a resultados'}
            ],
            'client_weekly_candidates_digest': [
                {'name': 'client_name', 'description': 'Nombre del cliente'},
                {'name': 'contact_name', 'description': 'Nombre del contacto'},
                {'name': 'position_title', 'description': 'Título de la posición'},
                {'name': 'candidates_count', 'description': 'Cantidad de candidatos'},
                {'name': 'candidates', 'description': 'Lista de candidatos con datos'},
                {'name': 'week_start', 'description': 'Inicio de semana'},
                {'name': 'week_end', 'description': 'Fin de semana'},
                {'name': 'profile_url', 'description': 'URL al perfil'}
            ],
            'client_deadline_reminder': [
                {'name': 'client_name', 'description': 'Nombre del cliente'},
                {'name': 'contact_name', 'description': 'Nombre del contacto'},
                {'name': 'position_title', 'description': 'Título de la posición'},
                {'name': 'deadline', 'description': 'Fecha límite'},
                {'name': 'days_remaining', 'description': 'Días restantes'},
                {'name': 'total_candidates', 'description': 'Total de candidatos'},
                {'name': 'interviewed', 'description': 'Candidatos entrevistados'},
                {'name': 'progress_percentage', 'description': 'Porcentaje de progreso'},
                {'name': 'supervisor_name', 'description': 'Nombre del supervisor'},
                {'name': 'profile_url', 'description': 'URL al perfil'}
            ],
            'weekly_general_report': [
                {'name': 'report_date', 'description': 'Fecha del reporte'},
                {'name': 'week_start', 'description': 'Inicio de semana'},
                {'name': 'week_end', 'description': 'Fin de semana'},
                {'name': 'total_candidates', 'description': 'Total candidatos nuevos'},
                {'name': 'total_evaluations', 'description': 'Evaluaciones realizadas'},
                {'name': 'total_interviews', 'description': 'Entrevistas realizadas'},
                {'name': 'active_processes', 'description': 'Procesos activos'},
                {'name': 'metrics', 'description': 'Métricas generales'}
            ]
        }
        
        return variables.get(obj.name, [])
    
    def get_preview_html(self, obj):
        """
        HTML de preview con datos de ejemplo
        """
        # Retorna el HTML tal cual está almacenado
        # El frontend lo renderizará con datos de ejemplo
        return obj.email_body_html if obj.email_body_html else ''