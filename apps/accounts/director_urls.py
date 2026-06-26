"""
URLs para endpoints del Director de Reclutamiento
"""
from django.urls import path
from . import director_views
from apps.ai_services.ml_analytics import regression_analysis, decision_tree_analysis
from apps.ai_services.ml_analytics_advanced import (
    random_forest_analysis,
    kmeans_clustering,
    pca_analysis,
    neural_network_analysis,
)
from apps.ai_services.ml_analytics_spark import (
    spark_prediction_analysis,
    spark_classification_analysis,
    spark_segmentation_analysis,
)

app_name = 'director'

urlpatterns = [
    # Dashboard principal
    path(
        'dashboard/',
        director_views.director_dashboard,
        name='dashboard'
    ),
    
    # Vistas generales
    path(
        'profiles/overview/',
        director_views.profiles_overview,
        name='profiles-overview'
    ),
    path(
        'candidates/overview/',
        director_views.candidates_overview,
        name='candidates-overview'
    ),
    
    # Rendimiento del equipo
    path(
        'team/performance/',
        director_views.team_performance,
        name='team-performance'
    ),
    
    # Analytics de clientes
    path(
        'clients/analytics/',
        director_views.client_analytics,
        name='client-analytics'
    ),
    
    # Reportes
    path(
        'reports/monthly/',
        director_views.monthly_report,
        name='monthly-report'
    ),
    # Reporte de perfil individual
    path(
        'reports/profile/<str:profile_id>/',
        director_views.profile_report,
        name='profile-report'
    ),
    
    # Enviar reporte de perfil por correo al cliente
    path(
        'reports/profile/<str:profile_id>/send-email/',
        director_views.send_profile_report_email,
        name='profile-report-send-email'
    ),
    
    # Candidatos de un perfil
    path(
        'reports/profile/<str:profile_id>/candidates/',
        director_views.profile_candidates_report,
        name='profile-candidates-report'
    ),
    
    # Timeline del perfil
    path(
        'reports/profile/<str:profile_id>/timeline/',
        director_views.profile_timeline_report,
        name='profile-timeline-report'
    ),
    
    # Reporte completo de candidato
    path(
        'reports/candidate/<str:candidate_id>/',
        director_views.candidate_full_report,
        name='candidate-full-report'
    ),
    
    # Enviar reporte de candidato por correo
    path(
        'reports/candidate/<str:candidate_id>/send-email/',
        director_views.send_candidate_report_email,
        name='candidate-report-send-email'
    ),
    
    # Reporte completo de cliente
    path(
        'reports/client/<str:client_id>/',
        director_views.client_full_report,
        name='client-full-report'
    ),
    
    # Enviar reporte de cliente por correo
    path(
        'reports/client/<str:client_id>/send-email/',
        director_views.send_client_report_email,
        name='client-report-send-email'
    ),
    
    # Enviar reporte consolidado por correo
    path(
        'reports/consolidated/send-email/',
        director_views.send_consolidated_report_email,
        name='consolidated-report-send-email'
    ),
    
    # Acciones pendientes
    path(
        'pending-actions/',
        director_views.pending_actions,
        name='pending-actions'
    ),
    
    # Embudo de reclutamiento
    path(
        'funnel/',
        director_views.recruitment_funnel,
        name='recruitment-funnel'
    ),
    
    # Monitoreo de tareas Celery
    path(
        'celery-tasks/',
        director_views.celery_tasks_status,
        name='celery-tasks'
    ),
    path(
        'celery-groups/',
        director_views.celery_task_groups,
        name='celery-groups'
    ),

    # Métricas combinadas para reportes
    path(
        'reports/combined-metrics/',
        director_views.reports_combined_metrics,
        name='combined-metrics'
    ),

    # Reporte interno para directores y supervisores
    path(
        'reports/internal-report/',
        director_views.internal_report_data,
        name='internal-report'
    ),

    # Enviar reporte semanal de prueba
    path(
        'reports/test-weekly-report/',
        director_views.send_test_weekly_report,
        name='test-weekly-report'
    ),

    # Aprobaciones pendientes (candidatos que necesitan revisión)
    path(
        'pending-approvals/',
        director_views.dashboard_pending_approvals,
        name='pending-approvals'
    ),

    # Analytics y tendencias (para regresión lineal y predicciones)
    path(
        'analytics/trends/',
        director_views.dashboard_analytics_trends,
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

    # Algoritmos avanzados de ML
    path(
        'analytics/ml/random-forest/',
        random_forest_analysis,
        name='ml-random-forest'
    ),
    path(
        'analytics/ml/kmeans/',
        kmeans_clustering,
        name='ml-kmeans'
    ),
    path(
        'analytics/ml/pca/',
        pca_analysis,
        name='ml-pca'
    ),
    path(
        'analytics/ml/neural-network/',
        neural_network_analysis,
        name='ml-neural-network'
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
ENDPOINTS DISPONIBLES PARA EL DIRECTOR
═══════════════════════════════════════════════════════════════════

📊 DASHBOARD Y MÉTRICAS
═══════════════════════════════════════════════════════════════════
GET /api/director/dashboard/
    Retorna: Métricas completas del sistema
    - Overview general (perfiles, candidatos, clientes)
    - Métricas del mes actual
    - Perfiles por estado y prioridad
    - Estadísticas de candidatos
    - Métricas de evaluaciones
    - Métricas de IA
    - Rendimiento del equipo
    - Pipeline de reclutamiento
    - Alertas y pendientes
    - Tendencias (gráficas)

GET /api/director/profiles/overview/
    Query params: status, priority, client_id, assigned_to, date_from, date_to
    Retorna: Vista general de perfiles con estadísticas

GET /api/director/candidates/overview/
    Query params: status, date_from, date_to
    Retorna: Vista general de candidatos

═══════════════════════════════════════════════════════════════════
👥 EQUIPO Y RENDIMIENTO
═══════════════════════════════════════════════════════════════════
GET /api/director/team/performance/
    Retorna: Rendimiento de cada supervisor
    - Perfiles asignados
    - Perfiles completados
    - Tasa de éxito
    - Candidatos gestionados
    - Evaluaciones revisadas
    - Tiempo promedio de cierre

═══════════════════════════════════════════════════════════════════
🏢 ANALYTICS DE CLIENTES
═══════════════════════════════════════════════════════════════════
GET /api/director/clients/analytics/
    Query params: client_id (opcional)
    Retorna:
    - Sin client_id: Analytics de todos los clientes (top 20)
    - Con client_id: Analytics detallado de un cliente específico
      * Total de perfiles
      * Perfiles completados
      * Tasa de éxito
      * Tiempo promedio de contratación
      * Perfiles por estado

═══════════════════════════════════════════════════════════════════
📈 REPORTES
═══════════════════════════════════════════════════════════════════
GET /api/director/reports/monthly/
    Query params: month (1-12), year
    Retorna: Reporte consolidado del mes
    - Perfiles creados y completados
    - Candidatos agregados y contratados
    - Evaluaciones completadas
    - Análisis de CVs realizados
    - Documentos generados
    - Clientes nuevos
    - Top 5 clientes más activos
    - Top 5 supervisores más productivos

═══════════════════════════════════════════════════════════════════
⚠️ ACCIONES PENDIENTES
═══════════════════════════════════════════════════════════════════
GET /api/director/pending-actions/
    Retorna: Acciones que requieren atención
    - Perfiles pendientes de aprobación (top 10)
    - Perfiles próximos a vencer (top 10)
    - Evaluaciones pendientes de revisión (top 10)
    - Perfiles sin supervisor asignado (top 10)
    - Total de acciones pendientes

═══════════════════════════════════════════════════════════════════
🎯 EMBUDO DE RECLUTAMIENTO
═══════════════════════════════════════════════════════════════════
GET /api/director/funnel/
    Retorna: Funnel completo del proceso
    - Total de perfiles
    - Perfiles aprobados
    - Candidatos activos
    - Candidatos calificados
    - En evaluación
    - En entrevistas
    - Con oferta
    - Contratados
    - Tasas de conversión entre etapas

═══════════════════════════════════════════════════════════════════
EJEMPLOS DE USO
═══════════════════════════════════════════════════════════════════

# 1. Obtener dashboard completo
GET /api/director/dashboard/

# 2. Ver perfiles de un cliente específico
GET /api/director/profiles/overview/?client_id=5

# 3. Ver rendimiento del equipo
GET /api/director/team/performance/

# 4. Obtener reporte mensual de octubre 2024
GET /api/director/reports/monthly/?month=10&year=2024

# 5. Ver analytics de un cliente
GET /api/director/clients/analytics/?client_id=3

# 6. Ver acciones pendientes
GET /api/director/pending-actions/

# 7. Ver embudo de reclutamiento
GET /api/director/funnel/

═══════════════════════════════════════════════════════════════════
"""