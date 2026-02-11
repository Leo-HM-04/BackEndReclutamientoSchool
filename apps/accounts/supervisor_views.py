"""
Views específicas para el Supervisor de Reclutamiento
Estas vistas reutilizan las funciones del director_views pero con permisos de supervisor

El supervisor tiene acceso de SOLO LECTURA a todas las vistas del director
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.accounts.permissions import IsSupervisorOrAbove
from . import director_views


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def supervisor_dashboard(request):
    """
    Dashboard principal del Supervisor (Solo Lectura)
    GET /api/supervisor/dashboard/
    
    Retorna las mismas métricas que el director pero con acceso de solo lectura
    """
    # Reutiliza la vista del director
    return director_views.director_dashboard(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profiles_overview(request):
    """
    Vista general de perfiles para Supervisor (Solo Lectura)
    GET /api/supervisor/profiles/overview/
    """
    return director_views.profiles_overview(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def candidates_overview(request):
    """
    Vista general de candidatos para Supervisor (Solo Lectura)
    GET /api/supervisor/candidates/overview/
    """
    return director_views.candidates_overview(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def team_performance(request):
    """
    Rendimiento del equipo para Supervisor (Solo Lectura)
    GET /api/supervisor/team/performance/
    """
    return director_views.team_performance(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def client_analytics(request):
    """
    Analytics de clientes para Supervisor (Solo Lectura)
    GET /api/supervisor/clients/analytics/
    """
    return director_views.client_analytics(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def monthly_report(request):
    """
    Reporte mensual para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/monthly/
    """
    return director_views.monthly_report(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profile_report(request, profile_id):
    """
    Reporte de perfil individual para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/profile/<int:profile_id>/
    """
    return director_views.profile_report(request, profile_id)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profile_candidates_report(request, profile_id):
    """
    Candidatos de un perfil para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/profile/<int:profile_id>/candidates/
    """
    return director_views.profile_candidates_report(request, profile_id)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profile_timeline_report(request, profile_id):
    """
    Timeline del perfil para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/profile/<int:profile_id>/timeline/
    """
    return director_views.profile_timeline_report(request, profile_id)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def candidate_full_report(request, candidate_id):
    """
    Reporte completo de candidato para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/candidate/<int:candidate_id>/
    """
    return director_views.candidate_full_report(request, candidate_id)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def client_full_report(request, client_id):
    """
    Reporte completo de cliente para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/client/<int:client_id>/
    """
    return director_views.client_full_report(request, client_id)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def pending_actions(request):
    """
    Acciones pendientes para Supervisor (Solo Lectura)
    GET /api/supervisor/pending-actions/
    """
    return director_views.pending_actions(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def recruitment_funnel(request):
    """
    Embudo de reclutamiento para Supervisor (Solo Lectura)
    GET /api/supervisor/funnel/
    """
    return director_views.recruitment_funnel(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def celery_tasks_status(request):
    """
    Monitoreo de tareas Celery para Supervisor (Solo Lectura)
    GET /api/supervisor/celery-tasks/
    """
    return director_views.celery_tasks_status(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def celery_task_groups(request):
    """
    Grupos de tareas Celery para Supervisor (Solo Lectura)
    GET /api/supervisor/celery-groups/
    """
    return director_views.celery_task_groups(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def reports_combined_metrics(request):
    """
    Métricas combinadas para reportes para Supervisor (Solo Lectura)
    GET /api/supervisor/reports/combined-metrics/
    """
    return director_views.reports_combined_metrics(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def dashboard_pending_approvals(request):
    """
    Aprobaciones pendientes para Supervisor (Solo Lectura)
    GET /api/supervisor/pending-approvals/
    """
    return director_views.dashboard_pending_approvals(request)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def dashboard_analytics_trends(request):
    """
    Analytics y tendencias para Supervisor (Solo Lectura)
    GET /api/supervisor/analytics/trends/
    """
    return director_views.dashboard_analytics_trends(request)
