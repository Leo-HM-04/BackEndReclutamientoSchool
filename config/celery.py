"""
Configuración de Celery para tareas asíncronas
"""
import os
from celery import Celery
from celery.schedules import crontab

# Configurar el módulo de settings de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('recruitment')

# Usar una string para el namespace de configuración
app.config_from_object('django.conf:settings', namespace='CELERY')

# Cargar tareas de todas las apps registradas
app.autodiscover_tasks()

# ═══════════════════════════════════════════════════════════════════
# TAREAS PROGRAMADAS (Celery Beat Schedule)
# ═══════════════════════════════════════════════════════════════════
app.conf.beat_schedule = {
    
    # ───────────────────────────────────────────────────────────────
    # NOTIFICACIONES A CLIENTES (NUEVAS)
    # ───────────────────────────────────────────────────────────────
    
    # Resumen semanal de candidatos - Lunes 9:00 AM
    'send-weekly-candidates-digest': {
        'task': 'apps.notifications.tasks.send_weekly_candidates_digest_all_profiles',
        'schedule': crontab(day_of_week=1, hour=9, minute=0),
        'options': {
            'description': 'Envía resúmenes semanales de candidatos a todos los clientes con perfiles activos'
        }
    },
    
    # Reporte general semanal - Lunes 9:00 AM
    'send-weekly-general-report': {
        'task': 'apps.notifications.tasks.send_weekly_general_report_task',
        'schedule': crontab(day_of_week=1, hour=9, minute=0),
        'options': {
            'description': 'Envía reporte general semanal a directores y administradores'
        }
    },
    
    # Verificar deadlines próximos - Diario 8:00 AM
    'check-profile-deadlines': {
        'task': 'apps.notifications.tasks.check_profile_deadlines',
        'schedule': crontab(hour=8, minute=0),
        'options': {
            'description': 'Verifica perfiles con deadline próximo (3 días) y envía recordatorios'
        }
    },
    
    # Limpiar logs antiguos de emails - Domingo 2:00 AM
    'clean-old-email-logs': {
        'task': 'apps.notifications.tasks.clean_old_email_logs',
        'schedule': crontab(day_of_week=0, hour=2, minute=0),
        'options': {
            'description': 'Elimina logs de emails de más de 90 días'
        }
    },
    
    # ───────────────────────────────────────────────────────────────
    # NOTIFICACIONES INTERNAS (EXISTENTES)
    # ───────────────────────────────────────────────────────────────
    
    # Resumen diario de notificaciones - Diario 8:00 AM
    'send-daily-digest': {
        'task': 'apps.notifications.tasks.send_daily_digest_task',
        'schedule': crontab(hour=8, minute=0),
        'options': {
            'description': 'Envía resumen diario de notificaciones a usuarios que lo tienen habilitado'
        }
    },
    
    # Limpiar notificaciones antiguas - Lunes 2:00 AM
    'clean-old-notifications': {
        'task': 'apps.notifications.tasks.clean_old_notifications_task',
        'schedule': crontab(day_of_week=1, hour=2, minute=0),
        'options': {
            'description': 'Elimina notificaciones leídas de más de 30 días'
        }
    },
    
    # Procesar notificaciones expiradas - Cada 30 minutos
    'process-expired-notifications': {
        'task': 'apps.notifications.tasks.process_expired_notifications_task',
        'schedule': crontab(minute='*/30'),
        'options': {
            'description': 'Marca como expiradas las notificaciones que pasaron su fecha límite'
        }
    },
    
    # Reintentar notificaciones fallidas - Cada hora
    'retry-failed-notifications': {
        'task': 'apps.notifications.tasks.retry_failed_notifications_task',
        'schedule': crontab(minute=0),
        'options': {
            'description': 'Reintenta enviar notificaciones que fallaron en las últimas 24 horas'
        }
    },
    
    # Recordatorios de evaluaciones - Diario 10:00 AM
    'send-evaluation-reminders': {
        'task': 'apps.notifications.tasks.send_evaluation_expiring_soon_task',
        'schedule': crontab(hour=10, minute=0),
        'options': {
            'description': 'Envía recordatorios de evaluaciones que expiran en 24 horas'
        }
    },
    
    # ───────────────────────────────────────────────────────────────
    # RESPALDOS AUTOMATICOS
    # ───────────────────────────────────────────────────────────────
    
    # Respaldo completo diario a las 2:00 AM
    'scheduled-daily-backup': {
        'task': 'apps.backups.tasks.scheduled_backup',
        'schedule': crontab(hour=2, minute=0),
        'options': {
            'description': 'Respaldo completo diario automatico de la base de datos'
        }
    },
    
    # Limpieza de respaldos antiguos - Domingo 3:00 AM
    'cleanup-old-backups': {
        'task': 'apps.backups.tasks.cleanup_old_backups_task',
        'schedule': crontab(day_of_week=0, hour=3, minute=0),
        'kwargs': {'retention_days': 30},
        'options': {
            'description': 'Elimina respaldos de mas de 30 dias'
        }
    },
    
    # ───────────────────────────────────────────────────────────────
    # TAREAS DE PERFILES (Ejemplo - puedes añadir más)
    # ───────────────────────────────────────────────────────────────
    
    # Ejemplo: Verificar perfiles pendientes - Cada hora
    # 'check-pending-profiles': {
    #     'task': 'apps.profiles.tasks.check_pending_profiles',
    #     'schedule': crontab(minute=0),
    #     'options': {
    #         'description': 'Verifica perfiles pendientes y envía recordatorios'
    #     }
    # },
}

# ═══════════════════════════════════════════════════════════════════
# CONFIGURACIÓN ADICIONAL DE CELERY
# ═══════════════════════════════════════════════════════════════════

# Zona horaria (importante para las tareas programadas)
app.conf.timezone = 'America/Mexico_City'  # Ajusta según tu zona

# Serialización
app.conf.task_serializer = 'json'
app.conf.result_serializer = 'json'
app.conf.accept_content = ['json']

# Configuración de resultados
app.conf.result_backend = 'django-db'
app.conf.result_extended = True

# Tiempo de expiración de resultados (7 días)
app.conf.result_expires = 60 * 60 * 24 * 7

# Configuración de workers
app.conf.worker_prefetch_multiplier = 1
app.conf.worker_max_tasks_per_child = 1000

# Logging
app.conf.worker_hijack_root_logger = False

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Tarea de prueba para verificar que Celery funciona"""
    print(f'Request: {self.request!r}')


# ═══════════════════════════════════════════════════════════════════
# NOTAS IMPORTANTES
# ═══════════════════════════════════════════════════════════════════
"""
PROGRAMACIÓN DE TAREAS (Crontab):

crontab(minute=0)                    → Cada hora en punto
crontab(minute='*/15')               → Cada 15 minutos
crontab(hour=8, minute=0)            → Diario a las 8:00 AM
crontab(day_of_week=1, hour=9)       → Lunes a las 9:00 AM
crontab(day_of_week=0, hour=2)       → Domingo a las 2:00 AM
crontab(day_of_month=1, hour=0)      → Primer día del mes a medianoche

DÍAS DE LA SEMANA:
0 = Domingo
1 = Lunes
2 = Martes
3 = Miércoles
4 = Jueves
5 = Viernes
6 = Sábado

COMANDOS ÚTILES:
- Iniciar worker: celery -A config worker -l info
- Iniciar beat: celery -A config beat -l info
- Ejecutar ambos: celery -A config worker -B -l info
- Ver tareas programadas: celery -A config inspect scheduled
- Purgar cola: celery -A config purge
"""