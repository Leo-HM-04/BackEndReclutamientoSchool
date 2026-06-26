"""
URLs para endpoints del Supervisor de Reclutamiento
El supervisor tiene acceso de SOLO LECTURA a las mismas vistas del director
"""
from django.urls import path
from . import supervisor_views
from apps.ai_services.ml_analytics import regression_analysis, decision_tree_analysis
from apps.ai_services.ml_analytics_spark import (
    spark_prediction_analysis,
    spark_classification_analysis,
    spark_segmentation_analysis,
)

app_name = 'supervisor'

urlpatterns = [
    # Dashboard principal
    path(
        'dashboard/',
        supervisor_views.supervisor_dashboard,
        name='dashboard'
    ),
    
    # Vistas generales
    path(
        'profiles/overview/',
        supervisor_views.profiles_overview,
        name='profiles-overview'
    ),
    path(
        'candidates/overview/',
        supervisor_views.candidates_overview,
        name='candidates-overview'
    ),
    
    # Rendimiento del equipo
    path(
        'team/performance/',
        supervisor_views.team_performance,
        name='team-performance'
    ),
    
    # Analytics de clientes
    path(
        'clients/analytics/',
        supervisor_views.client_analytics,
        name='client-analytics'
    ),
    
    # Reportes
    path(
        'reports/monthly/',
        supervisor_views.monthly_report,
        name='monthly-report'
    ),
    # Reporte de perfil individual
    path(
        'reports/profile/<str:profile_id>/',
        supervisor_views.profile_report,
        name='profile-report'
    ),
    
    # Candidatos de un perfil
    path(
        'reports/profile/<str:profile_id>/candidates/',
        supervisor_views.profile_candidates_report,
        name='profile-candidates-report'
    ),
    
    # Timeline del perfil
    path(
        'reports/profile/<str:profile_id>/timeline/',
        supervisor_views.profile_timeline_report,
        name='profile-timeline-report'
    ),
    
    # Reporte completo de candidato
    path(
        'reports/candidate/<str:candidate_id>/',
        supervisor_views.candidate_full_report,
        name='candidate-full-report'
    ),
    
    # Reporte completo de cliente
    path(
        'reports/client/<str:client_id>/',
        supervisor_views.client_full_report,
        name='client-full-report'
    ),
    
    # Acciones pendientes
    path(
        'pending-actions/',
        supervisor_views.pending_actions,
        name='pending-actions'
    ),
    
    # Embudo de reclutamiento
    path(
        'funnel/',
        supervisor_views.recruitment_funnel,
        name='recruitment-funnel'
    ),
    
    # Monitoreo de tareas Celery
    path(
        'celery-tasks/',
        supervisor_views.celery_tasks_status,
        name='celery-tasks'
    ),
    path(
        'celery-groups/',
        supervisor_views.celery_task_groups,
        name='celery-groups'
    ),

    # Métricas combinadas para reportes
    path(
        'reports/combined-metrics/',
        supervisor_views.reports_combined_metrics,
        name='combined-metrics'
    ),

    # Aprobaciones pendientes (candidatos que necesitan revisión)
    path(
        'pending-approvals/',
        supervisor_views.dashboard_pending_approvals,
        name='pending-approvals'
    ),

    # Analytics y tendencias (para regresión lineal y predicciones)
    path(
        'analytics/trends/',
        supervisor_views.dashboard_analytics_trends,
        name='analytics-trends'
    ),

    # Machine Learning Analytics (integración de prácticas de clase)
    path(
        'analytics/ml/regression/',
        regression_analysis,
        name='ml-regression'
    ),
    path(
        'analytics/ml/decision-tree/',
        decision_tree_analysis,
        name='ml-decision-tree'
    ),

    # ════════════════════════════════════════════════════════════════
    # ANÁLISIS UNIFICADO CON PYSPARK MLlib (3 algoritmos integrados)
    # Adaptado de los códigos de la carpeta Codigos/ml_algorithms
    # ════════════════════════════════════════════════════════════════
    path(
        'analytics/spark/prediction/',
        spark_prediction_analysis,
        name='spark-prediction'
    ),
    path(
        'analytics/spark/classification/',
        spark_classification_analysis,
        name='spark-classification'
    ),
    path(
        'analytics/spark/segmentation/',
        spark_segmentation_analysis,
        name='spark-segmentation'
    ),
]

"""
═══════════════════════════════════════════════════════════════════
ENDPOINTS DISPONIBLES PARA EL SUPERVISOR (SOLO LECTURA)
═══════════════════════════════════════════════════════════════════

📊 DASHBOARD Y MÉTRICAS
═══════════════════════════════════════════════════════════════════
GET /api/supervisor/dashboard/
    Retorna: Métricas completas del sistema (mismo que director)
    Acceso: Solo lectura

GET /api/supervisor/profiles/overview/
    Query params: status, priority, client_id, assigned_to, date_from, date_to
    Retorna: Vista general de perfiles con estadísticas
    Acceso: Solo lectura

GET /api/supervisor/candidates/overview/
    Query params: status, date_from, date_to
    Retorna: Vista general de candidatos
    Acceso: Solo lectura

═══════════════════════════════════════════════════════════════════
👥 EQUIPO Y RENDIMIENTO
═══════════════════════════════════════════════════════════════════
GET /api/supervisor/team/performance/
    Retorna: Rendimiento de cada supervisor
    Acceso: Solo lectura

═══════════════════════════════════════════════════════════════════
🏢 ANALYTICS DE CLIENTES
═══════════════════════════════════════════════════════════════════
GET /api/supervisor/clients/analytics/
    Query params: client_id (opcional)
    Retorna: Analytics de clientes
    Acceso: Solo lectura

═══════════════════════════════════════════════════════════════════
📈 REPORTES
═══════════════════════════════════════════════════════════════════
GET /api/supervisor/reports/monthly/
    Query params: month (1-12), year
    Retorna: Reporte consolidado del mes
    Acceso: Solo lectura

GET /api/supervisor/reports/profile/<int:profile_id>/
    Retorna: Reporte detallado de un perfil
    Acceso: Solo lectura

GET /api/supervisor/reports/profile/<int:profile_id>/candidates/
    Retorna: Candidatos de un perfil específico
    Acceso: Solo lectura

GET /api/supervisor/reports/profile/<int:profile_id>/timeline/
    Retorna: Timeline de cambios de un perfil
    Acceso: Solo lectura

GET /api/supervisor/reports/candidate/<int:candidate_id>/
    Retorna: Reporte completo de un candidato
    Acceso: Solo lectura

GET /api/supervisor/reports/client/<int:client_id>/
    Retorna: Reporte completo de un cliente
    Acceso: Solo lectura

═══════════════════════════════════════════════════════════════════
📋 ACCIONES Y MÉTRICAS
═══════════════════════════════════════════════════════════════════
GET /api/supervisor/pending-actions/
    Retorna: Lista de acciones pendientes
    Acceso: Solo lectura

GET /api/supervisor/funnel/
    Retorna: Embudo de reclutamiento
    Acceso: Solo lectura

GET /api/supervisor/pending-approvals/
    Retorna: Aprobaciones pendientes
    Acceso: Solo lectura

GET /api/supervisor/analytics/trends/
    Retorna: Analytics y tendencias
    Acceso: Solo lectura

GET /api/supervisor/reports/combined-metrics/
    Retorna: Métricas combinadas
    Acceso: Solo lectura

NOTA: Todos los endpoints son de SOLO LECTURA (GET). 
Los supervisores NO pueden crear, editar o eliminar datos a través de estos endpoints.
"""
