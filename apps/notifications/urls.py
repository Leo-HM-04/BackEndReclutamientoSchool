"""
URLs para el sistema de notificaciones
Define los endpoints de la API REST
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    NotificationTemplateViewSet,
    NotificationViewSet,
    NotificationPreferenceViewSet,
    EmailLogViewSet,
    EmailTemplateManagementViewSet  # ← AGREGAR ESTE IMPORT
)

# Crear router para registrar los viewsets
router = DefaultRouter()

# Registrar viewsets con sus prefijos
router.register(r'templates', NotificationTemplateViewSet, basename='template')
router.register(r'preferences', NotificationPreferenceViewSet, basename='preference')
router.register(r'email-logs', EmailLogViewSet, basename='email-log')
router.register(r'email-templates', EmailTemplateManagementViewSet, basename='email-template')  # ← AGREGAR ESTA LÍNEA
router.register(r'', NotificationViewSet, basename='notification')
app_name = 'notifications'

urlpatterns = [
    path('', include(router.urls)),
]

"""
ENDPOINTS DISPONIBLES:

═══════════════════════════════════════════════════════════════════
PLANTILLAS DE NOTIFICACIÓN (Templates)
═══════════════════════════════════════════════════════════════════
GET     /api/notifications/templates/                    - Listar plantillas
POST    /api/notifications/templates/                    - Crear plantilla
GET     /api/notifications/templates/{id}/               - Detalle de plantilla
PUT     /api/notifications/templates/{id}/               - Actualizar plantilla
PATCH   /api/notifications/templates/{id}/               - Actualización parcial
DELETE  /api/notifications/templates/{id}/               - Eliminar plantilla

Acciones especiales:
POST    /api/notifications/templates/{id}/duplicate/    - Duplicar plantilla
POST    /api/notifications/templates/{id}/test/         - Probar plantilla

═══════════════════════════════════════════════════════════════════
GESTIÓN DE CORREOS (Email Templates Management) - NUEVO
═══════════════════════════════════════════════════════════════════
GET     /api/notifications/email-templates/             - Listar plantillas de correo
GET     /api/notifications/email-templates/{id}/        - Detalle de plantilla
POST    /api/notifications/email-templates/{id}/preview/ - Generar preview
GET     /api/notifications/email-templates/statistics/  - Estadísticas de plantillas

═══════════════════════════════════════════════════════════════════
NOTIFICACIONES (Notifications)
═══════════════════════════════════════════════════════════════════
GET     /api/notifications/                             - Listar notificaciones
POST    /api/notifications/                             - Crear notificación
GET     /api/notifications/{id}/                        - Detalle de notificación
DELETE  /api/notifications/{id}/                        - Eliminar notificación

Acciones especiales:
GET     /api/notifications/unread/                      - Notificaciones no leídas
POST    /api/notifications/{id}/mark_as_read/           - Marcar como leída
POST    /api/notifications/mark_all_as_read/            - Marcar todas como leídas
POST    /api/notifications/send_bulk/                   - Envío masivo
GET     /api/notifications/statistics/                  - Estadísticas
DELETE  /api/notifications/clear_read/                  - Limpiar leídas

═══════════════════════════════════════════════════════════════════
PREFERENCIAS (Preferences)
═══════════════════════════════════════════════════════════════════
GET     /api/notifications/preferences/                 - Listar preferencias
GET     /api/notifications/preferences/{id}/            - Detalle de preferencia
PUT     /api/notifications/preferences/{id}/            - Actualizar preferencia

Acciones especiales:
GET     /api/notifications/preferences/my_preferences/  - Mis preferencias
PUT     /api/notifications/preferences/my_preferences/  - Actualizar mis preferencias

═══════════════════════════════════════════════════════════════════
LOGS DE EMAIL (Email Logs)
═══════════════════════════════════════════════════════════════════
GET     /api/notifications/email-logs/                  - Listar logs
GET     /api/notifications/email-logs/{id}/             - Detalle de log

═══════════════════════════════════════════════════════════════════
EJEMPLOS DE USO
═══════════════════════════════════════════════════════════════════

1. Ver todas las plantillas de correo:
GET /api/notifications/email-templates/

2. Ver detalle de una plantilla:
GET /api/notifications/email-templates/1/

3. Generar preview de una plantilla:
POST /api/notifications/email-templates/1/preview/
Body: { "custom_context": {...} }

4. Ver estadísticas de plantillas:
GET /api/notifications/email-templates/statistics/

5. Listar notificaciones del usuario:
GET /api/notifications/

6. Ver notificaciones no leídas:
GET /api/notifications/unread/

7. Marcar notificación como leída:
POST /api/notifications/1/mark_as_read/

8. Ver mis preferencias:
GET /api/notifications/preferences/my_preferences/

9. Actualizar preferencias:
PUT /api/notifications/preferences/my_preferences/
{
    "email_notifications_enabled": true,
    "in_app_notifications_enabled": true,
    "notify_evaluations": true,
    "notify_reminders": false,
    "digest_enabled": true,
    "digest_time": "08:00:00"
}

10. Ver logs de emails enviados:
GET /api/notifications/email-logs/

11. Crear notificación desde plantilla:
POST /api/notifications/
{
    "template_name": "evaluation_assigned",
    "recipient_id": 5,
    "context": {
        "candidate_name": "Juan Pérez",
        "evaluation_title": "Python Assessment"
    },
    "send_immediately": true
}
"""