"""
Views específicas para el Director de Reclutamiento
Incluye dashboard, reportes, analytics y métricas
Supervisores tienen acceso de solo lectura a estas vistas
"""
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action, parser_classes as parser_classes_decorator
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models import Count, Q, Avg, F, Sum, Max, Min
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta, datetime
from apps.accounts.permissions import IsSupervisorOrAbove
from apps.profiles.models import Profile, ProfileStatusHistory
from apps.candidates.models import Candidate, CandidateProfile, CandidateDocument, CandidateNote
from apps.clients.models import Client
from apps.evaluations.models import CandidateEvaluation
from apps.accounts.models import User
from apps.ai_services.models import CVAnalysis, CandidateProfileMatching
from apps.documents.models import GeneratedDocument
from django.db.models import Avg


# ════════════════════════════════════════════════════════════════════
# COLORES POR ESTADO PARA DIAGRAMAS GANTT
# ════════════════════════════════════════════════════════════════════
STATUS_COLORS = {
    'draft': '#9CA3AF',
    'pending': '#F59E0B',
    'approved': '#10B981',
    'in_progress': '#3B82F6',
    'candidates_found': '#10B981',
    'in_evaluation': '#8B5CF6',
    'in_interview': '#6366F1',
    'finalists': '#EC4899',
    'completed': '#059669',
    'cancelled': '#EF4444',
}

INDUSTRY_AVG_DAYS = 15  # Benchmark promedio de la industria

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def director_dashboard(request):
    """
    Dashboard principal del Director
    GET /api/director/dashboard/
    
    Retorna métricas clave y KPIs del sistema
    """
    today = timezone.now()
    thirty_days_ago = today - timedelta(days=30)
    
    
    # ============================================
    # MÉTRICAS DE PERFILES
    # ============================================
    
    # Total de perfiles
    total_profiles = Profile.objects.count()
    
    # Perfiles por estado
    profiles_by_status = Profile.objects.values('status').annotate(
        count=Count('id')
    )
    profiles_status_dict = {item['status']: item['count'] for item in profiles_by_status}
    
    # Perfiles activos (no completados ni cancelados)
    active_profiles = Profile.objects.exclude(
        status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
    ).count()
    
    # Perfiles nuevos este mes
    new_profiles_this_month = Profile.objects.filter(
        created_at__gte=thirty_days_ago
    ).count()
    
    # Perfiles completados este mes
    completed_this_month = Profile.objects.filter(
        status=Profile.STATUS_COMPLETED,
        updated_at__gte=thirty_days_ago
    ).count()
    
    # Tasa de éxito (completados vs total)
    success_rate = 0
    if total_profiles > 0:
        completed_total = Profile.objects.filter(
            status=Profile.STATUS_COMPLETED
        ).count()
        success_rate = (completed_total / total_profiles) * 100
    
    # Perfiles por prioridad
    profiles_by_priority = Profile.objects.values('priority').annotate(
        count=Count('id')
    )
    
    # ============================================
    # MÉTRICAS DE CANDIDATOS
    # ============================================
    
    total_candidates = Candidate.objects.count()
    
    # Candidatos activos
    active_candidates = Candidate.objects.exclude(
        status__in=[Candidate.STATUS_HIRED, Candidate.STATUS_REJECTED, Candidate.STATUS_WITHDRAWN]
    ).count()
    
    # Candidatos contratados este mes
    hired_this_month = Candidate.objects.filter(
        status=Candidate.STATUS_HIRED,
        updated_at__gte=thirty_days_ago
    ).count()
    
    # Candidatos en proceso de entrevista
    in_interview = Candidate.objects.filter(
        status=Candidate.STATUS_INTERVIEW
    ).count()
    
    # Candidatos con oferta extendida
    with_offer = Candidate.objects.filter(
        status=Candidate.STATUS_OFFER
    ).count()
    
    # ============================================
    # MÉTRICAS DE CLIENTES
    # ============================================
    
    total_clients = Client.objects.count()
    
    # Clientes activos (con perfiles activos)
    # Clientes activos (con perfiles activos)
    # Clientes activos (con perfiles activos)
    active_clients = Client.objects.filter(
        profiles__status__in=[
            Profile.STATUS_IN_PROGRESS,
            Profile.STATUS_APPROVED,
            Profile.STATUS_CANDIDATES_FOUND,
            Profile.STATUS_IN_EVALUATION,
            Profile.STATUS_IN_INTERVIEW,
            Profile.STATUS_FINALISTS,
        ]
    ).distinct().count()
        
    # Nuevos clientes este mes
    new_clients_this_month = Client.objects.filter(
        created_at__gte=thirty_days_ago
    ).count()
    
    # ============================================
    # MÉTRICAS DE EVALUACIONES
    # ============================================
    
    total_evaluations = CandidateEvaluation.objects.count()
    
    pending_evaluations = CandidateEvaluation.objects.filter(
        status='pending'
    ).count()
        
    in_progress_evaluations = CandidateEvaluation.objects.filter(
        status='in_progress'
    ).count()
    
    completed_evaluations = CandidateEvaluation.objects.filter(
        status='completed'
    ).count()
    
    # Promedio de puntuación de evaluaciones
    avg_evaluation_score = CandidateEvaluation.objects.filter(
        status='completed'
    ).aggregate(avg=Avg('final_score'))['avg'] or 0
    
    # ============================================
    # MÉTRICAS DE IA
    # ============================================
    
    total_cv_analyses = CVAnalysis.objects.count()
    
    cv_analyses_this_month = CVAnalysis.objects.filter(
        created_at__gte=thirty_days_ago
    ).count()
    
    # Promedio de score de matching
    avg_matching_score = CandidateProfileMatching.objects.aggregate(
        avg=Avg('overall_score')
    )['avg'] or 0
    
    # ============================================
    # MÉTRICAS DE DOCUMENTOS
    # ============================================
    
    total_documents = GeneratedDocument.objects.count()
    
    documents_generated_this_month = GeneratedDocument.objects.filter(
        created_at__gte=thirty_days_ago
    ).count()
    
    # ============================================
    # MÉTRICAS DEL EQUIPO
    # ============================================
    
    total_supervisors = User.objects.filter(
        role=User.SUPERVISOR,
        is_active=True
    ).count()
    
    # Perfiles asignados por supervisor
    profiles_per_supervisor = Profile.objects.filter(
        assigned_to__role=User.SUPERVISOR
    ).values('assigned_to__first_name', 'assigned_to__last_name').annotate(
        count=Count('id')
    )[:5]  # Top 5
    
    # ============================================
    # ALERTAS Y PENDIENTES
    # ============================================
    
    # Perfiles pendientes de aprobación
    pending_approval = Profile.objects.filter(
        status=Profile.STATUS_PENDING
    ).count()
    
    # Perfiles próximos a vencer
    # Perfiles próximos a vencer
    profiles_near_deadline = Profile.objects.filter(
        deadline__lte=today + timedelta(days=7),
        deadline__gte=today,
        status__in=[Profile.STATUS_IN_PROGRESS, Profile.STATUS_APPROVED]
    ).count()
    
    # Evaluaciones pendientes de revisión
    evaluations_pending_review = CandidateEvaluation.objects.filter(
        status='reviewed'  # O 'completed' según tu lógica
    ).count()
    
    # ============================================
    # TENDENCIAS (últimos 30 días)
    # ============================================
    
    # Perfiles creados por día
    profiles_trend = Profile.objects.filter(
        created_at__gte=thirty_days_ago
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('date')
    
    # Candidatos agregados por día
    candidates_trend = Candidate.objects.filter(
        created_at__gte=thirty_days_ago
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('date')
    
    # ============================================
    # PIPELINE DE RECLUTAMIENTO
    # ============================================
    
    pipeline = {
        'total_positions': total_profiles,
        'in_sourcing': Profile.objects.filter(
            status__in=[Profile.STATUS_IN_PROGRESS, Profile.STATUS_APPROVED]
        ).count(),
        'in_screening': Candidate.objects.filter(
            status=Candidate.STATUS_SCREENING
        ).count(),
        'in_evaluation': CandidateEvaluation.objects.filter(
            status__in=['in_progress', 'completed']
        ).count(),
        'in_interview': in_interview,
        'with_offer': with_offer,
        'hired': Candidate.objects.filter(
            status=Candidate.STATUS_HIRED
        ).count(),
    }
    
    # ============================================
    # RESPUESTA CONSOLIDADA
    # ============================================
    
    return Response({
        'overview': {
            'total_profiles': total_profiles,
            'active_profiles': active_profiles,
            'total_candidates': total_candidates,
            'active_candidates': active_candidates,
            'total_clients': total_clients,
            'active_clients': active_clients,
            'success_rate': round(success_rate, 2),
        },
        'this_month': {
            'new_profiles': new_profiles_this_month,
            'completed_profiles': completed_this_month,
            'hired_candidates': hired_this_month,
            'new_clients': new_clients_this_month,
            'cv_analyses': cv_analyses_this_month,
            'documents_generated': documents_generated_this_month,
        },
        'profiles': {
            'by_status': profiles_status_dict,
            'by_priority': list(profiles_by_priority),
            'pending_approval': pending_approval,
            'near_deadline': profiles_near_deadline,
        },
        'candidates': {
            'total': total_candidates,
            'active': active_candidates,
            'in_interview': in_interview,
            'with_offer': with_offer,
            'hired_this_month': hired_this_month,
        },
        'evaluations': {
            'total': total_evaluations,
            'pending': pending_evaluations,
            'in_progress': in_progress_evaluations,
            'completed': completed_evaluations,
            'avg_score': round(avg_evaluation_score, 2),
            'pending_review': evaluations_pending_review,
        },
        'ai_metrics': {
            'total_analyses': total_cv_analyses,
            'analyses_this_month': cv_analyses_this_month,
            'avg_matching_score': round(avg_matching_score, 2),
        },
        'team': {
            'total_supervisors': total_supervisors,
            'top_performers': list(profiles_per_supervisor),
        },
        'pipeline': pipeline,
        'alerts': {
            'pending_approval': pending_approval,
            'near_deadline': profiles_near_deadline,
            'pending_review': evaluations_pending_review,
        },
        'trends': {
            'profiles': list(profiles_trend),
            'candidates': list(candidates_trend),
        },
        'generated_at': timezone.now(),
    })

    # Crear notificaciones en servidor para alertas del dashboard
    try:
        from apps.notifications.models import Notification, NotificationPreference
    except Exception:
        Notification = None
        NotificationPreference = None

    def _maybe_create_notification(user, key, count, title, message, action_path):
        if count <= 0:
            return
        if not user or not getattr(user, 'is_authenticated', False):
            return
        # Verificar preferencias si existen
        try:
            prefs = getattr(user, 'notification_preferences', None)
            if prefs is not None and not prefs.in_app_notifications_enabled:
                return
        except Exception:
            pass

        if not Notification:
            return

        # Evitar duplicados: revisar últimas 24 horas
        cutoff = timezone.now() - timedelta(hours=24)
        exists = Notification.objects.filter(
            recipient=user,
            title=title,
            created_at__gte=cutoff
        ).exists()
        if exists:
            return

        # Construir URL absoluto si posible
        try:
            base = request.build_absolute_uri('/')[:-1]
            action_url = f"{base}{action_path}"
        except Exception:
            action_url = action_path

        Notification.objects.create(
            recipient=user,
            title=title,
            message=message,
            status='sent',
            notification_type='in_app',
            action_url=action_url
        )

    # Mapear alertas a notificaciones
    alerts_map = {
        'pending_approval': (
            'Perfiles pendientes de aprobación',
            f"{pending_approval} perfil(es) requieren aprobación",
            '/director/profiles/?status=pending'
        ),
        'near_deadline': (
            'Perfiles próximos a vencer',
            f"{profiles_near_deadline} perfil(es) próximos a vencer",
            '/director/profiles/?filter=near_deadline'
        ),
        'pending_review': (
            'Evaluaciones pendientes de revisión',
            f"{evaluations_pending_review} evaluación(es) pendientes de revisión",
            '/director/evaluations/?filter=pending_review'
        ),
    }

    for k, v in alerts_map.items():
        title, message, path = v
        count = locals().get(k, 0)
        _maybe_create_notification(request.user, k, count, title, message, path)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profiles_overview(request):
    """
    Vista general de perfiles con filtros avanzados
    GET /api/director/profiles/overview/
    
    Query params:
    - status: filtrar por estado
    - priority: filtrar por prioridad
    - client_id: filtrar por cliente
    - assigned_to: filtrar por supervisor
    - date_from: fecha desde
    - date_to: fecha hasta
    """
    queryset = Profile.objects.select_related('client', 'assigned_to')
    
    # Aplicar filtros
    status_filter = request.query_params.get('status')
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    
    priority_filter = request.query_params.get('priority')
    if priority_filter:
        queryset = queryset.filter(priority=priority_filter)
    
    client_id = request.query_params.get('client_id')
    if client_id:
        queryset = queryset.filter(client_id=client_id)
    
    assigned_to = request.query_params.get('assigned_to')
    if assigned_to:
        queryset = queryset.filter(assigned_to_id=assigned_to)
    
    date_from = request.query_params.get('date_from')
    if date_from:
        queryset = queryset.filter(created_at__gte=date_from)
    
    date_to = request.query_params.get('date_to')
    if date_to:
        queryset = queryset.filter(created_at__lte=date_to)
    
    # Estadísticas
    total = queryset.count()
    
    by_status = queryset.values('status').annotate(
        count=Count('id')
    )
    
    by_priority = queryset.values('priority').annotate(
        count=Count('id')
    )
    
    by_client = queryset.values(
        'client__company_name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    by_supervisor = queryset.filter(
        assigned_to__isnull=False
    ).values(
        'assigned_to__first_name',
        'assigned_to__last_name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Tiempo promedio por fase
    avg_time_to_approval = queryset.filter(
        status__in=[Profile.STATUS_APPROVED, Profile.STATUS_COMPLETED]
    ).aggregate(
        avg=Avg(F('updated_at') - F('created_at'))
    )['avg']
    
    return Response({
        'total': total,
        'by_status': list(by_status),
        'by_priority': list(by_priority),
        'top_clients': list(by_client),
        'by_supervisor': list(by_supervisor),
        'avg_time_to_approval_days': avg_time_to_approval.days if avg_time_to_approval else 0,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def candidates_overview(request):
    """
    Vista general de candidatos
    GET /api/director/candidates/overview/
    
    Query params similares a profiles_overview
    """
    queryset = Candidate.objects.all()
    
    # Aplicar filtros
    status_filter = request.query_params.get('status')
    if status_filter:
        queryset = queryset.filter(status=status_filter)
    
    date_from = request.query_params.get('date_from')
    if date_from:
        queryset = queryset.filter(created_at__gte=date_from)
    
    date_to = request.query_params.get('date_to')
    if date_to:
        queryset = queryset.filter(created_at__lte=date_to)
    
    # Estadísticas
    total = queryset.count()
    
    by_status = queryset.values('status').annotate(
        count=Count('id')
    )
    
    by_source = queryset.values('source').annotate(
        count=Count('id')
    )
    
    # Candidatos con mejor matching score
    top_matches = CandidateProfileMatching.objects.filter(
        candidate__in=queryset
    ).order_by('-overall_score')[:10].values(
        'candidate__first_name',
        'candidate__last_name',
        'profile__position_title',
        'overall_score'
    )
    
    return Response({
        'total': total,
        'by_status': list(by_status),
        'by_source': list(by_source),
        'top_matches': list(top_matches),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def team_performance(request):
    """
    Rendimiento del equipo de supervisores
    GET /api/director/team/performance/
    """
    supervisors = User.objects.filter(
        role=User.SUPERVISOR,
        is_active=True
    )
    
    performance_data = []
    
    for supervisor in supervisors:
        # Perfiles asignados
        total_profiles = Profile.objects.filter(
            assigned_to=supervisor
        ).count()
        
        # Perfiles completados
        completed_profiles = Profile.objects.filter(
            assigned_to=supervisor,
            status=Profile.STATUS_COMPLETED
        ).count()
        
        # Tasa de éxito
        success_rate = 0
        if total_profiles > 0:
            success_rate = (completed_profiles / total_profiles) * 100
        
        # Candidatos gestionados
        candidates_managed = Candidate.objects.filter(
            assigned_to=supervisor
        ).count()
        
        # Evaluaciones completadas
        # Evaluaciones completadas
        evaluations_reviewed = CandidateEvaluation.objects.filter(
            reviewed_by=supervisor,
            status='completed'
        ).count()
        
        # Tiempo promedio de cierre
        avg_closure_time = Profile.objects.filter(
            assigned_to=supervisor,
            status=Profile.STATUS_COMPLETED
        ).aggregate(
            avg=Avg(F('updated_at') - F('created_at'))
        )['avg']
        
        performance_data.append({
            'supervisor': {
                'id': supervisor.id,
                'name': supervisor.get_full_name(),
                'email': supervisor.email,
            },
            'metrics': {
                'total_profiles': total_profiles,
                'completed_profiles': completed_profiles,
                'success_rate': round(success_rate, 2),
                'candidates_managed': candidates_managed,
                'evaluations_reviewed': evaluations_reviewed,
                'avg_closure_days': avg_closure_time.days if avg_closure_time else 0,
            }
        })
    
    # Ordenar por tasa de éxito
    performance_data.sort(key=lambda x: x['metrics']['success_rate'], reverse=True)
    
    return Response({
        'team_size': len(performance_data),
        'performance': performance_data,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def client_analytics(request):
    """
    Analytics por cliente
    GET /api/director/clients/analytics/
    
    Query params:
    - client_id: ID del cliente específico (opcional)
    """
    client_id = request.query_params.get('client_id')
    
    if client_id:
        # Analytics de un cliente específico
        try:
            client = Client.objects.get(id=client_id)
        except Client.DoesNotExist:
            return Response(
                {'error': 'Cliente no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        total_profiles = Profile.objects.filter(client=client).count()
        completed_profiles = Profile.objects.filter(
            client=client,
            status=Profile.STATUS_COMPLETED
        ).count()
        
        active_profiles = Profile.objects.filter(
            client=client
        ).exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).count()
        
        success_rate = 0
        if total_profiles > 0:
            success_rate = (completed_profiles / total_profiles) * 100
        
        profiles_by_status = Profile.objects.filter(
            client=client
        ).values('status').annotate(count=Count('id'))
        
        avg_time_to_hire = Profile.objects.filter(
            client=client,
            status=Profile.STATUS_COMPLETED
        ).aggregate(
            avg=Avg(F('updated_at') - F('created_at'))
        )['avg']
        
        return Response({
            'client': {
                'id': client.id,
                'name': client.company_name,
                'industry': client.industry,
            },
            'metrics': {
                'total_profiles': total_profiles,
                'completed_profiles': completed_profiles,
                'active_profiles': active_profiles,
                'success_rate': round(success_rate, 2),
                'avg_time_to_hire_days': avg_time_to_hire.days if avg_time_to_hire else 0,
            },
            'profiles_by_status': list(profiles_by_status),
        })
    
    else:
        # Analytics de todos los clientes
        clients = Client.objects.all()
        
        client_stats = []
        
        for client in clients:
            total_profiles = Profile.objects.filter(client=client).count()
            completed_profiles = Profile.objects.filter(
                client=client,
                status=Profile.STATUS_COMPLETED
            ).count()
            
            success_rate = 0
            if total_profiles > 0:
                success_rate = (completed_profiles / total_profiles) * 100
            
            client_stats.append({
                'client': {
                    'id': client.id,
                    'name': client.company_name,
                    'industry': client.industry,
                },
                'total_profiles': total_profiles,
                'completed_profiles': completed_profiles,
                'success_rate': round(success_rate, 2),
            })
        
        # Ordenar por total de perfiles
        client_stats.sort(key=lambda x: x['total_profiles'], reverse=True)
        
        return Response({
            'total_clients': len(client_stats),
            'clients': client_stats[:20],  # Top 20
        })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def monthly_report(request):
    """
    Reporte mensual consolidado
    GET /api/director/reports/monthly/
    
    Query params:
    - month: número del mes (1-12), default: mes actual
    - year: año, default: año actual
    """
    try:
        # Obtener parámetros
        month = int(request.query_params.get('month', timezone.now().month))
        year = int(request.query_params.get('year', timezone.now().year))
        
        # Log de debugging
        print(f"📊 Generando reporte para: {month}/{year}")
        
        # Validar parámetros
        if month < 1 or month > 12:
            return Response(
                {'error': 'Mes inválido. Debe ser entre 1 y 12.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if year < 2000 or year > 2100:
            return Response(
                {'error': 'Año inválido.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Diccionario de nombres de meses en español
        MONTHS = {
            1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
            5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
            9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
        }
        
        # Rango de fechas
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        print(f"📅 Rango: {start_date} - {end_date}")
        
        # ============================================
        # PERFILES
        # ============================================
        try:
            profiles_created = Profile.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date
            ).count()
            print(f"✅ Perfiles creados: {profiles_created}")
        except Exception as e:
            print(f"❌ Error en perfiles creados: {e}")
            profiles_created = 0
        
        try:
            profiles_completed = Profile.objects.filter(
                status=Profile.STATUS_COMPLETED,
                updated_at__gte=start_date,
                updated_at__lt=end_date
            ).count()
            print(f"✅ Perfiles completados: {profiles_completed}")
        except Exception as e:
            print(f"❌ Error en perfiles completados: {e}")
            profiles_completed = 0
        
        # ============================================
        # CANDIDATOS
        # ============================================
        try:
            candidates_added = Candidate.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date
            ).count()
            print(f"✅ Candidatos agregados: {candidates_added}")
        except Exception as e:
            print(f"❌ Error en candidatos agregados: {e}")
            candidates_added = 0
        
        try:
            candidates_hired = Candidate.objects.filter(
                status=Candidate.STATUS_HIRED,
                updated_at__gte=start_date,
                updated_at__lt=end_date
            ).count()
            print(f"✅ Candidatos contratados: {candidates_hired}")
        except Exception as e:
            print(f"❌ Error en candidatos contratados: {e}")
            candidates_hired = 0
        
        # ============================================
        # EVALUACIONES
        # ============================================
        try:
            evaluations_completed = CandidateEvaluation.objects.filter(
                status='completed',
                completed_at__gte=start_date,
                completed_at__lt=end_date
            ).count()
            print(f"✅ Evaluaciones completadas: {evaluations_completed}")
        except Exception as e:
            print(f"❌ Error en evaluaciones: {e}")
            evaluations_completed = 0
        
        # ============================================
        # IA Y DOCUMENTOS
        # ============================================
        try:
            cv_analyses = CVAnalysis.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date
            ).count()
            print(f"✅ CVs analizados: {cv_analyses}")
        except Exception as e:
            print(f"❌ Error en CV analyses: {e}")
            cv_analyses = 0
        
        try:
            documents_generated = GeneratedDocument.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date
            ).count()
            print(f"✅ Documentos generados: {documents_generated}")
        except Exception as e:
            print(f"❌ Error en documentos: {e}")
            documents_generated = 0
        
        # ============================================
        # CLIENTES
        # ============================================
        try:
            new_clients = Client.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date
            ).count()
            print(f"✅ Nuevos clientes: {new_clients}")
        except Exception as e:
            print(f"❌ Error en nuevos clientes: {e}")
            new_clients = 0
        
        # ============================================
        # TOP CLIENTES
        # ============================================
        try:
            top_clients = Profile.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date
            ).values(
                'client__company_name'
            ).annotate(
                count=Count('id')
            ).order_by('-count')[:5]
            
            top_clients_list = list(top_clients)
            print(f"✅ Top clientes: {len(top_clients_list)}")
        except Exception as e:
            print(f"❌ Error en top clientes: {e}")
            top_clients_list = []
        
        # ============================================
        # TOP SUPERVISORES
        # ============================================
        try:
            top_supervisors = Profile.objects.filter(
                created_at__gte=start_date,
                created_at__lt=end_date,
                assigned_to__role=User.SUPERVISOR
            ).values(
                'assigned_to__first_name',
                'assigned_to__last_name'
            ).annotate(
                count=Count('id')
            ).order_by('-count')[:5]
            
            top_supervisors_list = list(top_supervisors)
            print(f"✅ Top supervisores: {len(top_supervisors_list)}")
        except Exception as e:
            print(f"❌ Error en top supervisores: {e}")
            top_supervisors_list = []
        
        # ============================================
        # CONSTRUIR RESPUESTA
        # ============================================
        response_data = {
            'period': {
                'month': month,
                'year': year,
                'month_name': MONTHS.get(month, 'Desconocido'),
            },
            'summary': {
                'profiles_created': profiles_created,
                'profiles_completed': profiles_completed,
                'candidates_added': candidates_added,
                'candidates_hired': candidates_hired,
                'evaluations_completed': evaluations_completed,
                'cv_analyses': cv_analyses,
                'documents_generated': documents_generated,
                'new_clients': new_clients,
            },
            'top_clients': top_clients_list,
            'top_supervisors': top_supervisors_list,
            'generated_at': timezone.now().isoformat(),
        }
        
        print(f"✅ Reporte generado exitosamente")
        return Response(response_data)
        
    except ValueError as e:
        print(f"❌ Error de validación: {e}")
        return Response(
            {'error': f'Parámetros inválidos: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        return Response(
            {'error': f'Error interno del servidor: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def pending_actions(request):
    """
    Acciones pendientes que requieren atención del director
    GET /api/director/pending-actions/
    """
    today = timezone.now()
    
    # Perfiles pendientes de aprobación
    pending_approval_profiles = Profile.objects.filter(
        status=Profile.STATUS_PENDING
    ).select_related('client', 'created_by').values(
        'id',
        'position_title',
        'client__company_name',
        'created_by__first_name',
        'created_by__last_name',
        'created_at',
        'priority'
    )[:10]
    
    # Perfiles próximos a vencer
    profiles_near_deadline = Profile.objects.filter(
        deadline__lte=today + timedelta(days=7),
        deadline__gte=today
    ).exclude(
        status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
    ).select_related('client', 'assigned_to').values(
        'id',
        'position_title',
        'client__company_name',
        'assigned_to__first_name',
        'assigned_to__last_name',
        'deadline',
        'status'
    )[:10]
    
    # Evaluaciones pendientes de revisión (completadas pero no revisadas aún)
    evaluations_pending_review = CandidateEvaluation.objects.filter(
        status='completed'
    ).select_related('candidate', 'template').values(
        'id',
        'candidate__first_name',
        'candidate__last_name',
        'template__title',
        'completed_at'
    )[:10]
    
    # Perfiles sin supervisor asignado
    unassigned_profiles = Profile.objects.filter(
        assigned_to__isnull=True,
        status__in=[Profile.STATUS_APPROVED, Profile.STATUS_IN_PROGRESS]
    ).select_related('client').values(
        'id',
        'position_title',
        'client__company_name',
        'created_at',
        'priority'
    )[:10]
    
    return Response({
        'pending_approval': {
            'count': len(pending_approval_profiles),
            'items': list(pending_approval_profiles),
        },
        'near_deadline': {
            'count': len(profiles_near_deadline),
            'items': list(profiles_near_deadline),
        },
        'pending_review': {
            'count': len(evaluations_pending_review),
            'items': list(evaluations_pending_review),
        },
        'unassigned_profiles': {
            'count': len(unassigned_profiles),
            'items': list(unassigned_profiles),
        },
        'total_pending': (
            len(pending_approval_profiles) +
            len(profiles_near_deadline) +
            len(evaluations_pending_review) +
            len(unassigned_profiles)
        ),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def recruitment_funnel(request):
    """
    Embudo/funnel del proceso de reclutamiento
    GET /api/director/funnel/
    
    Muestra el flujo completo: Perfiles → Candidatos → Evaluaciones → Contrataciones
    """
    # Etapa 1: Perfiles creados
    total_profiles = Profile.objects.count()
    
    # Etapa 2: Perfiles aprobados
    # Etapa 2: Perfiles aprobados
    approved_profiles = Profile.objects.filter(
        status__in=[
            Profile.STATUS_APPROVED,
            Profile.STATUS_IN_PROGRESS,
            Profile.STATUS_CANDIDATES_FOUND,
            Profile.STATUS_IN_EVALUATION,
            Profile.STATUS_IN_INTERVIEW,
            Profile.STATUS_FINALISTS,
            Profile.STATUS_COMPLETED
        ]
    ).count()
    
    # Etapa 3: Candidatos activos
    active_candidates = Candidate.objects.exclude(
        status__in=[Candidate.STATUS_REJECTED, Candidate.STATUS_WITHDRAWN]
    ).count()
    
    # Etapa 4: Candidatos calificados
    qualified_candidates = Candidate.objects.filter(
        status=Candidate.STATUS_QUALIFIED
    ).count()
    
    # Etapa 5: En evaluación
    # Etapa 5: En evaluación
    in_evaluation = CandidateEvaluation.objects.filter(
        status__in=['in_progress', 'completed']
    ).count()
    
    # Etapa 6: En entrevistas
    in_interview = Candidate.objects.filter(
        status=Candidate.STATUS_INTERVIEW
    ).count()
    
    # Etapa 7: Con oferta
    with_offer = Candidate.objects.filter(
        status=Candidate.STATUS_OFFER
    ).count()
    
    # Etapa 8: Contratados
    hired = Candidate.objects.filter(
        status=Candidate.STATUS_HIRED
    ).count()
    
    # Calcular tasas de conversión
    conversion_rates = {}
    
    if total_profiles > 0:
        conversion_rates['profile_to_approved'] = round((approved_profiles / total_profiles) * 100, 2)
    
    if approved_profiles > 0:
        conversion_rates['approved_to_candidates'] = round((active_candidates / approved_profiles) * 100, 2)
    
    if active_candidates > 0:
        conversion_rates['candidates_to_qualified'] = round((qualified_candidates / active_candidates) * 100, 2)
    
    if qualified_candidates > 0:
        conversion_rates['qualified_to_interview'] = round((in_interview / qualified_candidates) * 100, 2)
    
    if in_interview > 0:
        conversion_rates['interview_to_offer'] = round((with_offer / in_interview) * 100, 2)
    
    if with_offer > 0:
        conversion_rates['offer_to_hired'] = round((hired / with_offer) * 100, 2)
    
    return Response({
        'funnel': {
            'total_profiles': total_profiles,
            'approved_profiles': approved_profiles,
            'active_candidates': active_candidates,
            'qualified_candidates': qualified_candidates,
            'in_evaluation': in_evaluation,
            'in_interview': in_interview,
            'with_offer': with_offer,
            'hired': hired,
        },
        'conversion_rates': conversion_rates,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def celery_tasks_status(request):
    """
    Obtiene el estado de las tareas de Celery
    GET /api/director/celery-tasks/
    
    Retorna información sobre tareas en ejecución, completadas y fallidas
    """
    from celery import current_app
    from django_celery_results.models import TaskResult
    from django.db.models import Count, Q
    from datetime import datetime, timedelta
    import logging
    
    logger = logging.getLogger(__name__)
    
    # Inicializar valores por defecto
    active_count = 0
    active_details = []
    scheduled_count = 0
    scheduled_details = []
    workers_info = []
    
    try:
        # Obtener información del inspector de Celery
        inspect = current_app.control.inspect()
        
        # Tareas activas
        active_tasks = inspect.active()
        if active_tasks:
            for worker, tasks in active_tasks.items():
                active_count += len(tasks)
                for task in tasks:
                    active_details.append({
                        'id': task['id'],
                        'name': task['name'],
                        'worker': worker,
                        'args': task.get('args', []),
                        'kwargs': task.get('kwargs', {}),
                    })
        
        # Tareas programadas
        scheduled_tasks = inspect.scheduled()
        if scheduled_tasks:
            for worker, tasks in scheduled_tasks.items():
                scheduled_count += len(tasks)
                for task in tasks:
                    scheduled_details.append({
                        'id': task['request']['id'],
                        'name': task['request']['task'],
                        'worker': worker,
                        'eta': task['eta'],
                    })
        
        # Lista de workers
        workers_info = list(active_tasks.keys()) if active_tasks else []
        
    except Exception as e:
        logger.warning(f"No se pudo conectar con Celery inspector: {e}")
        # Continuar con valores por defecto
    
    # Estadísticas de resultados de tareas (últimos 7 días)
    seven_days_ago = timezone.now() - timedelta(days=7)
    
    task_stats = TaskResult.objects.filter(
        date_created__gte=seven_days_ago
    ).aggregate(
        total_tasks=Count('id'),
        successful_tasks=Count('id', filter=Q(status='SUCCESS')),
        failed_tasks=Count('id', filter=Q(status='FAILURE')),
        pending_tasks=Count('id', filter=Q(status='PENDING')),
        retry_tasks=Count('id', filter=Q(status='RETRY')),
    )
    
    # Tareas recientes (últimas 50)
    recent_tasks = TaskResult.objects.filter(
        date_created__gte=seven_days_ago
    ).order_by('-date_created')[:50].values(
        'task_id', 'task_name', 'status', 'result', 
        'date_created', 'date_done', 'traceback'
    )
    
    # Estadísticas por tipo de tarea
    task_types = TaskResult.objects.filter(
        date_created__gte=seven_days_ago
    ).values('task_name').annotate(
        total=Count('id'),
        successful=Count('id', filter=Q(status='SUCCESS')),
        failed=Count('id', filter=Q(status='FAILURE')),
    ).order_by('-total')
    
    return Response({
        'active_tasks': {
            'count': active_count,
            'tasks': active_details,
        },
        'scheduled_tasks': {
            'count': scheduled_count,
            'tasks': scheduled_details,
        },
        'statistics': task_stats,
        'recent_tasks': list(recent_tasks),
        'task_types': list(task_types),
        'workers_status': {
            'active_workers': len(workers_info),
            'workers': workers_info,
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def celery_task_groups(request):
    """
    Obtiene información agrupada de tareas por categoría
    GET /api/director/celery-groups/
    """
    from django_celery_results.models import TaskResult
    from datetime import datetime, timedelta
    
    # Últimos 30 días
    thirty_days_ago = timezone.now() - timedelta(days=30)
    
    # Agrupar tareas por categorías principales
    task_groups = {
        'ai_services': {
            'name': 'Servicios de IA',
            'description': 'Análisis de CVs, matching y generación de perfiles',
            'tasks': []
        },
        'documents': {
            'name': 'Generación de Documentos',
            'description': 'Creación de PDFs y reportes',
            'tasks': []
        },
        'notifications': {
            'name': 'Notificaciones',
            'description': 'Envío de emails y notificaciones del sistema',
            'tasks': []
        },
        'system': {
            'name': 'Sistema',
            'description': 'Tareas de mantenimiento y limpieza',
            'tasks': []
        }
    }
    
    # Obtener estadísticas por grupo
    for group_key, group_info in task_groups.items():
        if group_key == 'ai_services':
            task_filter = Q(task_name__startswith='apps.ai_services')
        elif group_key == 'documents':
            task_filter = Q(task_name__startswith='apps.documents')
        elif group_key == 'notifications':
            task_filter = Q(task_name__startswith='apps.notifications')
        else:
            # Tareas del sistema y otras
            task_filter = ~Q(task_name__startswith='apps.')
        
        stats = TaskResult.objects.filter(
            date_created__gte=thirty_days_ago
        ).filter(task_filter).aggregate(
            total=Count('id'),
            successful=Count('id', filter=Q(status='SUCCESS')),
            failed=Count('id', filter=Q(status='FAILURE')),
            pending=Count('id', filter=Q(status='PENDING')),
        )
        
        # Tareas recientes de este grupo
        recent_tasks = TaskResult.objects.filter(
            date_created__gte=thirty_days_ago
        ).filter(task_filter).order_by('-date_created')[:10].values(
            'task_id', 'task_name', 'status', 'date_created', 'date_done'
        )
        
        group_info.update({
            'statistics': stats,
            'recent_tasks': list(recent_tasks)
        })
    
    return Response({
        'groups': task_groups,
        'summary': {
            'total_groups': len(task_groups),
            'period': '30 días',
        }
    })

    """
════════════════════════════════════════════════════════════════════
ENDPOINTS DE REPORTES INDIVIDUALES PARA DIRECTOR
════════════════════════════════════════════════════════════════════

Agregar estos endpoints al archivo: apps/accounts/director_views.py

Estos endpoints permiten generar reportes detallados de:
1. Perfil individual (vacante específica)
2. Candidatos de un perfil
3. Timeline/proceso completo de un perfil
4. Candidato individual completo
5. Reporte completo de un cliente

════════════════════════════════════════════════════════════════════
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db.models import Count, Q, Avg, F, Max, Min
from django.utils import timezone
from datetime import timedelta

from apps.accounts.permissions import IsDirectorOrAbove
from apps.profiles.models import Profile, ProfileStatusHistory
from apps.candidates.models import Candidate, CandidateProfile, CandidateDocument, CandidateNote
from apps.clients.models import Client
from apps.evaluations.models import CandidateEvaluation
from apps.accounts.models import User


# ════════════════════════════════════════════════════════════════════
# 1. REPORTE DE PERFIL INDIVIDUAL
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profile_report(request, profile_id):
    """
    Reporte completo de un perfil individual (vacante)
    GET /api/director/reports/profile/{id}/
    
    Retorna toda la información del perfil incluyendo:
    - Datos básicos del perfil
    - Información del cliente
    - Supervisor asignado
    - Estadísticas de candidatos
    - Progreso del proceso
    - Historial de cambios de estado
    """
    try:
        profile = Profile.objects.select_related(
            'client', 
            'assigned_to', 
            'created_by'
        ).get(id=profile_id)
    except (Profile.DoesNotExist, Exception) as e:
        if not isinstance(e, Profile.DoesNotExist):
            logger.warning("profile_report: ID inválido '%s': %s", profile_id, e)
        return Response(
            {'error': 'Perfil no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # ============================================
    # DATOS BÁSICOS DEL PERFIL
    # ============================================
    # Determinar work_mode basado en is_remote e is_hybrid
    work_mode = 'presencial'
    if profile.is_remote:
        work_mode = 'remoto'
    elif profile.is_hybrid:
        work_mode = 'hibrido'
    
    profile_data = {
        'id': profile.id,
        'position_title': profile.position_title,
        'status': profile.status,
        'status_display': profile.get_status_display(),
        'priority': profile.priority,
        'service_type': profile.service_type,
        'location': {
            'city': profile.location_city,
            'state': profile.location_state,
            'work_mode': work_mode,  # ✅ CALCULADO
            'is_remote': profile.is_remote,
            'is_hybrid': profile.is_hybrid,
        },
        'salary': {
            'min': float(profile.salary_min) if profile.salary_min else 0,
            'max': float(profile.salary_max) if profile.salary_max else 0,
            'currency': profile.salary_currency,
            'period': profile.salary_period,
            'range': profile.salary_range,  # Usa la property del modelo
        },
        'experience_required': profile.years_experience,  # ✅ CAMPO CORRECTO
        'education_level': profile.education_level,
        'description': profile.position_description,  # ✅ CAMPO CORRECTO
        'requirements': profile.additional_requirements,  # ✅ CAMPO CORRECTO
        'benefits': profile.benefits,
        'department': profile.department,
        'number_of_positions': profile.number_of_positions,
        # ✅ HABILIDADES Y COMPETENCIAS
        'technical_skills': profile.technical_skills or [],
        'soft_skills': profile.soft_skills or [],
        'languages': profile.languages or [],
        'created_at': profile.created_at.isoformat(),
        'updated_at': profile.updated_at.isoformat(),
    }
    
    # ============================================
    # INFORMACIÓN DEL CLIENTE
    # ============================================
    client_data = {
        'id': profile.client.id,
        'company_name': profile.client.company_name,
        'industry': profile.client.industry,
        'contact_name': profile.client.contact_name,
        'contact_email': profile.client.contact_email,
        'contact_phone': profile.client.contact_phone,
    }
    
    # ============================================
    # SUPERVISOR ASIGNADO
    # ============================================
    supervisor_data = None
    if profile.assigned_to:
        supervisor_data = {
            'id': profile.assigned_to.id,
            'name': profile.assigned_to.get_full_name(),
            'email': profile.assigned_to.email,
        }
    
    # ============================================
    # ESTADÍSTICAS DE CANDIDATOS
    # ============================================
    applications = CandidateProfile.objects.filter(profile=profile)
    
    total_candidates = applications.count()
    
    candidates_by_status = applications.values('status').annotate(
        count=Count('id')
    )
    
    candidates_stats = {
        'total': total_candidates,
        'by_status': {item['status']: item['count'] for item in candidates_by_status},
        'applied': applications.filter(status=CandidateProfile.STATUS_APPLIED).count(),
        'screening': applications.filter(status=CandidateProfile.STATUS_SCREENING).count(),
        'shortlisted': applications.filter(status=CandidateProfile.STATUS_SHORTLISTED).count(),
        'interviewed': applications.filter(status=CandidateProfile.STATUS_INTERVIEWED).count(),
        'offered': applications.filter(status=CandidateProfile.STATUS_OFFERED).count(),
        'accepted': applications.filter(status=CandidateProfile.STATUS_ACCEPTED).count(),
        'rejected': applications.filter(status=CandidateProfile.STATUS_REJECTED).count(),
    }
    
    # ============================================
    # PROGRESO DEL PROCESO
    # ============================================
    days_open = (timezone.now() - profile.created_at).days
    days_to_complete = None
    if profile.completed_at:
        days_to_complete = (profile.completed_at - profile.created_at).days
    
    progress = {
        'days_open': days_open,
        'days_to_complete': days_to_complete,
        'is_completed': profile.status == Profile.STATUS_COMPLETED,
        'is_cancelled': profile.status == Profile.STATUS_CANCELLED,
    }
    
    # ============================================
    # HISTORIAL DE CAMBIOS DE ESTADO
    # ============================================
    status_history = ProfileStatusHistory.objects.filter(
        profile=profile
    ).select_related('changed_by').order_by('-timestamp')[:20]
    
    history_data = []
    for entry in status_history:
        history_data.append({
            'from_status': entry.from_status,
            'to_status': entry.to_status,
            'from_status_display': entry.get_from_status_display(),
            'to_status_display': entry.get_to_status_display(),
            'changed_by': entry.changed_by.get_full_name() if entry.changed_by else None,
            'notes': entry.notes,
            'timestamp': entry.timestamp.isoformat(),
        })
    
    # ============================================
    # RESPUESTA FINAL
    # ============================================
    return Response({
        'profile': profile_data,
        'client': client_data,
        'supervisor': supervisor_data,
        'candidates_stats': candidates_stats,
        'progress': progress,
        'status_history': history_data,
        'generated_at': timezone.now().isoformat(),
    })


# ════════════════════════════════════════════════════════════════════
# 2. REPORTE DE CANDIDATOS DE UN PERFIL
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profile_candidates_report(request, profile_id):
    """
    Reporte de todos los candidatos que aplicaron a un perfil
    GET /api/director/reports/profile/{id}/candidates/
    
    Query params:
    - status: filtrar por estado (opcional)
    """
    try:
        profile = Profile.objects.get(id=profile_id)
    except (Profile.DoesNotExist, Exception) as e:
        if not isinstance(e, Profile.DoesNotExist):
            logger.warning("profile_candidates_report: ID inv\u00e1lido '%s': %s", profile_id, e)
        return Response(
            {'error': 'Perfil no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    status_filter = request.query_params.get('status')
    
    applications = CandidateProfile.objects.filter(
        profile=profile
    ).select_related('candidate').order_by('-applied_at')
    
    if status_filter:
        applications = applications.filter(status=status_filter)
    
    # ============================================
    # CONSTRUIR LISTA DE CANDIDATOS
    # ============================================
    candidates_data = []
    
    for app in applications:
        candidate = app.candidate
        
        # Contar documentos del candidato
        documents_count = CandidateDocument.objects.filter(
            candidate=candidate
        ).count()
        
        # Contar evaluaciones del candidato para este perfil
        # Contar evaluaciones del candidato
        evaluations_count = CandidateEvaluation.objects.filter(
            candidate=candidate
        ).count()
        
        candidates_data.append({
            'application_id': app.id,
            'candidate_id': candidate.id,
            'full_name': f"{candidate.first_name} {candidate.last_name}",  # ✅ CORREGIDO
            'first_name': candidate.first_name,
            'last_name': candidate.last_name,
            'email': candidate.email,
            'phone': candidate.phone or '',
            'location': f"{candidate.city}, {candidate.state}",
            'current_position': candidate.current_position or '',
            'current_company': candidate.current_company or '',
            'years_of_experience': candidate.years_of_experience,
            'education_level': candidate.education_level,
            'status': app.status,
            'status_display': app.get_status_display(),
            'match_percentage': float(app.match_percentage) if app.match_percentage else None,
            'overall_rating': float(app.overall_rating) if app.overall_rating else None,
            'applied_at': app.applied_at.isoformat(),
            'interview_date': app.interview_date.isoformat() if app.interview_date else None,
            'offer_date': app.offer_date.isoformat() if app.offer_date else None,
            'rejection_reason': app.rejection_reason or '',
            'documents_count': documents_count,
            'evaluations_count': evaluations_count,
        })
    
    # ============================================
    # ESTADÍSTICAS RESUMEN
    # ============================================
    total = len(candidates_data)
    by_status = {}
    for app in applications:
        status_key = app.status
        by_status[status_key] = by_status.get(status_key, 0) + 1
    
    avg_match = applications.aggregate(
        avg=Avg('match_percentage')
    )['avg'] or 0
    
    # ============================================
    # RESPUESTA FINAL
    # ============================================
    return Response({
        'profile': {
            'id': profile.id,
            'title': profile.position_title,
            'client': profile.client.company_name,
        },
        'summary': {
            'total_candidates': total,
            'by_status': by_status,
            'avg_match_percentage': round(avg_match, 1),
        },
        'candidates': candidates_data,
        'generated_at': timezone.now().isoformat(),
    })


# ════════════════════════════════════════════════════════════════════
# 3. TIMELINE / PROCESO COMPLETO DE UN PERFIL
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def profile_timeline_report(request, profile_id):
    """
    Timeline completo del proceso de un perfil
    GET /api/director/reports/profile/{id}/timeline/
    
    Retorna una línea de tiempo con todos los eventos importantes:
    - Creación del perfil
    - Cambios de estado
    - Candidatos que aplicaron
    - Evaluaciones realizadas
    - Comentarios importantes
    """
    try:
        profile = Profile.objects.select_related('client', 'assigned_to').get(id=profile_id)
    except (Profile.DoesNotExist, Exception) as e:
        if not isinstance(e, Profile.DoesNotExist):
            logger.warning("profile_timeline_report: ID inv\u00e1lido '%s': %s", profile_id, e)
        return Response(
            {'error': 'Perfil no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    timeline = []
    
    # ============================================
    # 1. CREACIÓN DEL PERFIL
    # ============================================
    timeline.append({
        'type': 'profile_created',
        'title': 'Perfil Creado',
        'description': f'Se creó el perfil para {profile.position_title}',
        'user': profile.created_by.get_full_name() if profile.created_by else 'Sistema',
        'timestamp': profile.created_at.isoformat(),
        'icon': 'fas fa-plus-circle',
        'color': 'blue',
    })
    
    # ============================================
    # 2. CAMBIOS DE ESTADO
    # ============================================
    status_changes = ProfileStatusHistory.objects.filter(
        profile=profile
    ).select_related('changed_by').order_by('timestamp')
    
    for change in status_changes:
        timeline.append({
            'type': 'status_change',
            'title': 'Cambio de Estado',
            'description': f'De "{change.get_from_status_display()}" a "{change.get_to_status_display()}"',
            'user': change.changed_by.get_full_name() if change.changed_by else 'Sistema',
            'notes': change.notes,
            'timestamp': change.timestamp.isoformat(),
            'icon': 'fas fa-exchange-alt',
            'color': 'purple',
        })
    
    # ============================================
    # 3. CANDIDATOS QUE APLICARON
    # ============================================
    applications = CandidateProfile.objects.filter(
        profile=profile
    ).select_related('candidate').order_by('applied_at')
    
    for app in applications:
        timeline.append({
            'type': 'candidate_applied',
            'title': 'Candidato Aplicó',
            'description': f'{app.candidate.full_name} aplicó a la posición',
            'user': app.candidate.full_name,
            'timestamp': app.applied_at.isoformat(),
            'icon': 'fas fa-user-plus',
            'color': 'green',
            'candidate_id': app.candidate.id,
            'application_id': app.id,
        })
        
        # Agregar cambios de estado del candidato
        if app.interview_date:
            timeline.append({
                'type': 'interview_scheduled',
                'title': 'Entrevista Agendada',
                'description': f'Entrevista con {app.candidate.full_name}',
                'timestamp': app.interview_date.isoformat(),
                'icon': 'fas fa-calendar-check',
                'color': 'orange',
                'candidate_id': app.candidate.id,
            })
        
        if app.offer_date:
            timeline.append({
                'type': 'offer_extended',
                'title': 'Oferta Extendida',
                'description': f'Oferta enviada a {app.candidate.full_name}',
                'timestamp': app.offer_date.isoformat(),
                'icon': 'fas fa-handshake',
                'color': 'yellow',
                'candidate_id': app.candidate.id,
            })
        
        if app.status == CandidateProfile.STATUS_ACCEPTED:
            timeline.append({
                'type': 'offer_accepted',
                'title': 'Oferta Aceptada',
                'description': f'{app.candidate.full_name} aceptó la oferta',
                'timestamp': app.applied_at.isoformat(),  # Usar una fecha aproximada
                'icon': 'fas fa-check-circle',
                'color': 'green',
                'candidate_id': app.candidate.id,
            })
    
    # ============================================
    # 4. COMPLETADO/CANCELADO
    # ============================================
    if profile.completed_at:
        timeline.append({
            'type': 'profile_completed',
            'title': 'Perfil Completado',
            'description': 'El proceso de reclutamiento se completó exitosamente',
            'timestamp': profile.completed_at.isoformat(),
            'icon': 'fas fa-flag-checkered',
            'color': 'green',
        })
    
    # ============================================
    # ORDENAR POR FECHA
    # ============================================
    timeline.sort(key=lambda x: x['timestamp'])

    # ════════════════════════════════════════════════════════════════════
    # CALCULAR FASES PARA DIAGRAMA GANTT
    # ════════════════════════════════════════════════════════════════════
    phases = []
    start_time = profile.created_at
    end_time = profile.completed_at or timezone.now()
    total_duration = (end_time - start_time).total_seconds()
    
    if total_duration > 0 and status_changes.exists():
        prev_timestamp = profile.created_at
        prev_status = 'pending'
        
        for change in status_changes:
            duration_seconds = (change.timestamp - prev_timestamp).total_seconds()
            duration_minutes = int(duration_seconds / 60)
            start_percent = ((prev_timestamp - start_time).total_seconds() / total_duration) * 100
            width_percent = (duration_seconds / total_duration) * 100
            
            phases.append({
                'name': change.get_from_status_display() or prev_status,
                'status': prev_status,
                'start': prev_timestamp.isoformat(),
                'end': change.timestamp.isoformat(),
                'duration_minutes': duration_minutes,
                'color': STATUS_COLORS.get(prev_status, '#6B7280'),
                'start_percent': round(start_percent, 2),
                'width_percent': round(width_percent, 2),
            })
            
            prev_timestamp = change.timestamp
            prev_status = change.to_status
        
        # Última fase
        duration_seconds = (end_time - prev_timestamp).total_seconds()
        phases.append({
            'name': dict(Profile.STATUS_CHOICES).get(prev_status, prev_status),
            'status': prev_status,
            'start': prev_timestamp.isoformat(),
            'end': end_time.isoformat() if profile.completed_at else None,
            'duration_minutes': int(duration_seconds / 60),
            'color': STATUS_COLORS.get(prev_status, '#6B7280'),
            'start_percent': round(((prev_timestamp - start_time).total_seconds() / total_duration) * 100, 2),
            'width_percent': round((duration_seconds / total_duration) * 100, 2),
        })
    
    # ════════════════════════════════════════════════════════════════════
    # CANDIDATOS CON DETALLES
    # ════════════════════════════════════════════════════════════════════
    candidates_detail = []
    for app in applications:
        candidates_detail.append({
            'id': app.candidate.id,
            'name': app.candidate.full_name,
            'applied_at': app.applied_at.isoformat(),
            'applied_at_formatted': app.applied_at.strftime('%d %b %Y, %H:%M'),
            'match': app.match_percentage or 0,
            'status': app.status,
        })
    
    # ════════════════════════════════════════════════════════════════════
    # MÉTRICAS DE EFICIENCIA
    # ════════════════════════════════════════════════════════════════════
    total_hours = total_duration / 3600 if total_duration > 0 else 0
    total_days = total_duration / 86400 if total_duration > 0 else 0
    avg_match = applications.aggregate(avg=Avg('match_percentage'))['avg'] or 0
    
    efficiency_score = 100
    if total_days > INDUSTRY_AVG_DAYS:
        efficiency_score -= min(30, int((total_days - INDUSTRY_AVG_DAYS) * 2))
    if applications.count() > 3:
        efficiency_score += min(10, applications.count() * 2)
    if avg_match > 80:
        efficiency_score += 10
    efficiency_score = max(0, min(100, efficiency_score))
    
    savings_days = max(0, INDUSTRY_AVG_DAYS - total_days)
    savings_percent = round((savings_days / INDUSTRY_AVG_DAYS) * 100) if INDUSTRY_AVG_DAYS > 0 else 0
    
    metrics = {
        'total_duration_hours': round(total_hours, 1),
        'total_duration_days': round(total_days, 1),
        'candidates_count': applications.count(),
        'avg_match_score': round(avg_match, 1),
        'phases_completed': len(phases),
        'efficiency_score': efficiency_score,
        'industry_avg_days': INDUSTRY_AVG_DAYS,
        'savings_days': round(savings_days, 1),
        'savings_percent': savings_percent,
    }
    
    # ============================================
    # RESPUESTA FINAL
    # ============================================
    return Response({
        'profile': {
            'id': profile.id,
            'title': profile.position_title,
            'client': profile.client.company_name,
            'status': profile.status,
        },
        'timeline': timeline,
        'phases': phases,
        'candidates': candidates_detail, 
        'metrics': metrics, 
        'total_events': len(timeline),
        'generated_at': timezone.now().isoformat(),
    })


# ════════════════════════════════════════════════════════════════════
# 4. REPORTE COMPLETO DE UN CANDIDATO
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def candidate_full_report(request, candidate_id):
    """
    Reporte completo de un candidato individual
    GET /api/director/reports/candidate/{id}/
    
    Incluye:
    - Información personal completa
    - Todas sus aplicaciones a perfiles
    - Documentos adjuntos
    - Evaluaciones recibidas
    - Notas del proceso
    """
    try:
        candidate = Candidate.objects.select_related('assigned_to').get(id=candidate_id)
    except Candidate.DoesNotExist:
        return Response(
            {'error': 'Candidato no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # ============================================
    # INFORMACIÓN PERSONAL
    # ============================================
    personal_data = {
        'id': candidate.id,
        'full_name': candidate.full_name,
        'email': candidate.email,
        'phone': candidate.phone,
        'secondary_phone': candidate.alternative_phone, 
        'location': {
            'city': candidate.city,
            'state': candidate.state,
        },
        'current_position': candidate.current_position,
        'current_company': candidate.current_company,
        'years_of_experience': candidate.years_of_experience,
        'education_level': candidate.education_level,
        'university': candidate.university,
        'degree': candidate.degree,
        'skills': candidate.skills,
        'certifications': candidate.certifications,
        'languages': candidate.languages,
        'salary_expectation': {
            'min': candidate.salary_expectation_min,
            'max': candidate.salary_expectation_max,
            'currency': candidate.salary_currency,
        },
        'available_from': candidate.available_from.isoformat() if candidate.available_from else None,
        'notice_period_days': candidate.notice_period_days,
        'linkedin_url': candidate.linkedin_url,
        'portfolio_url': candidate.portfolio_url,
        'github_url': candidate.github_url,
        'status': candidate.status,
        'created_at': candidate.created_at.isoformat(),
    }
    
    # ============================================
    # APLICACIONES A PERFILES
    # ============================================
    applications = CandidateProfile.objects.filter(
        candidate=candidate
    ).select_related('profile', 'profile__client').order_by('-applied_at')
    
    applications_data = []
    for app in applications:
        applications_data.append({
            'id': app.id,
            'profile': {
                'id': app.profile.id,
                'title': app.profile.position_title,
                'client': app.profile.client.company_name,
            },
            'status': app.status,
            'status_display': app.get_status_display(),
            'match_percentage': app.match_percentage,
            'overall_rating': app.overall_rating,
            'applied_at': app.applied_at.isoformat(),
            'interview_date': app.interview_date.isoformat() if app.interview_date else None,
            'offer_date': app.offer_date.isoformat() if app.offer_date else None,
            'rejection_reason': app.rejection_reason,
        })
    
    # ============================================
    # DOCUMENTOS
    # ============================================
    documents = CandidateDocument.objects.filter(
        candidate=candidate
    ).order_by('-uploaded_at')
    
    documents_data = []
    for doc in documents:
        documents_data.append({
            'id': doc.id,
            'type': doc.document_type,
            'filename': doc.original_filename,
            'description': doc.description,
            'uploaded_at': doc.uploaded_at.isoformat(),
            'file_url': doc.file.url if doc.file else None,
        })
    
    # ============================================
    # EVALUACIONES
    # ============================================
    evaluations = CandidateEvaluation.objects.filter(
        candidate=candidate
    ).select_related('template', 'assigned_by', 'reviewed_by').order_by('-started_at')  # ✅ CORRECTO
    
    evaluations_data = []
    for evaluation in evaluations:
        evaluations_data.append({
            'id': evaluation.id,
            'template': evaluation.template.title if evaluation.template else None,
            'template_category': evaluation.template.get_category_display() if evaluation.template else None,
            'assigned_by': evaluation.assigned_by.get_full_name() if evaluation.assigned_by else None,
            'reviewed_by': evaluation.reviewed_by.get_full_name() if evaluation.reviewed_by else None,
            'status': evaluation.status,
            'status_display': evaluation.get_status_display(),
            'final_score': float(evaluation.final_score) if evaluation.final_score else None,
            'passed': evaluation.passed,
            'assigned_at': evaluation.assigned_at.isoformat() if evaluation.assigned_at else None,
            'started_at': evaluation.started_at.isoformat() if evaluation.started_at else None,
            'completed_at': evaluation.completed_at.isoformat() if evaluation.completed_at else None,
            'reviewed_at': evaluation.reviewed_at.isoformat() if evaluation.reviewed_at else None,
        })
    
    # ============================================
    # NOTAS
    # ============================================
    notes = CandidateNote.objects.filter(
        candidate=candidate
    ).select_related('created_by').order_by('-created_at')[:10]
    
    notes_data = []
    for note in notes:
        notes_data.append({
            'id': note.id,
            'type': note.note_type,
            'content': note.content,
            'created_by': note.created_by.get_full_name() if note.created_by else None,
            'created_at': note.created_at.isoformat(),
        })
    
    # ============================================
    # ESTADÍSTICAS
    # ============================================
    stats = {
        'total_applications': applications.count(),
        'active_applications': applications.exclude(
            status__in=[CandidateProfile.STATUS_REJECTED, CandidateProfile.STATUS_WITHDRAWN]
        ).count(),
        'total_documents': documents.count(),
        'total_evaluations': evaluations.count(),
        'total_notes': CandidateNote.objects.filter(candidate=candidate).count(),
        'avg_match_percentage': applications.aggregate(avg=Avg('match_percentage'))['avg'] or 0,
    }
    
    # ============================================
    # RESPUESTA FINAL
    # ============================================
    return Response({
        'personal_info': personal_data,
        'applications': applications_data,
        'documents': documents_data,
        'evaluations': evaluations_data,
        'notes': notes_data,
        'statistics': stats,
        'generated_at': timezone.now().isoformat(),
    })


# ════════════════════════════════════════════════════════════════════
# 5. REPORTE COMPLETO DE UN CLIENTE
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def client_full_report(request, client_id):
    """
    Reporte completo de un cliente
    GET /api/director/reports/client/{id}/
    
    Incluye:
    - Información del cliente
    - Todos sus perfiles (vacantes)
    - Estadísticas generales
    - Historial de colaboración
    """
    try:
        client = Client.objects.get(id=client_id)
    except Client.DoesNotExist:
        return Response(
            {'error': 'Cliente no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # ============================================
    # INFORMACIÓN DEL CLIENTE
    # ============================================
    client_data = {
        'id': client.id,
        'company_name': client.company_name,
        'industry': client.industry,
        'website': client.website,
        'contact_name': client.contact_name,
        'contact_email': client.contact_email,
        'contact_phone': client.contact_phone,
        'contact_position': client.contact_position,
        'address_street': client.address_street,  # ✅ CORRECTO
        'address_city': client.address_city,      # ✅ CORRECTO
        'address_state': client.address_state,    # ✅ CORRECTO
        'address_zip': client.address_zip,        # ✅ CORRECTO
        'address_country': client.address_country,  # ✅ CORRECTO
        'rfc': client.rfc,
        'notes': client.notes,
        'is_active': client.is_active,
    }
    
    # ============================================
    # PERFILES (VACANTES)
    # ============================================
    profiles = Profile.objects.filter(client=client).order_by('-created_at')
    
    profiles_data = []
    for profile in profiles:
        # Contar candidatos del perfil
        candidates_count = CandidateProfile.objects.filter(profile=profile).count()
        
        profiles_data.append({
            'id': profile.id,
            'title': profile.position_title,
            'status': profile.status,
            'status_display': profile.get_status_display(),
            'priority': profile.priority,
            'candidates_count': candidates_count,
            'created_at': profile.created_at.isoformat(),
            'completed_at': profile.completed_at.isoformat() if profile.completed_at else None,
        })
    
    # ============================================
    # ESTADÍSTICAS
    # ============================================
    total_profiles = profiles.count()
    completed_profiles = profiles.filter(status=Profile.STATUS_COMPLETED).count()
    active_profiles = profiles.exclude(
        status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
    ).count()
    
    success_rate = 0
    if total_profiles > 0:
        success_rate = (completed_profiles / total_profiles) * 100
    
    # Tiempo promedio de completado
    completed_with_time = profiles.filter(
        status=Profile.STATUS_COMPLETED,
        completed_at__isnull=False
    )
    
    avg_time = None
    if completed_with_time.exists():
        avg_time_delta = completed_with_time.aggregate(
            avg=Avg(F('completed_at') - F('created_at'))
        )['avg']
        if avg_time_delta:
            avg_time = avg_time_delta.days
    
    # Total de candidatos gestionados
    total_candidates = CandidateProfile.objects.filter(
        profile__client=client
    ).count()
    
    stats = {
        'total_profiles': total_profiles,
        'completed_profiles': completed_profiles,
        'active_profiles': active_profiles,
        'cancelled_profiles': profiles.filter(status=Profile.STATUS_CANCELLED).count(),
        'success_rate': round(success_rate, 1),
        'avg_days_to_complete': avg_time,
        'total_candidates_managed': total_candidates,
    }
    
    # ============================================
    # PERFILES POR ESTADO
    # ============================================
    profiles_by_status = profiles.values('status').annotate(count=Count('id'))
    status_breakdown = {item['status']: item['count'] for item in profiles_by_status}

    
    # ============================================
    # RESPUESTA FINAL
    # ============================================
    return Response({
        'client': client_data,
        'profiles': profiles_data,
        'statistics': stats,
        'profiles_by_status': status_breakdown,
        'generated_at': timezone.now().isoformat(),
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def internal_report_data(request):
    """
    Datos completos para el Reporte Interno de Directores/Supervisores.
    GET /api/director/reports/internal-report/

    Retorna:
    - Dashboard KPIs (clientes, candidatos, perfiles, tasa de cumplimiento)
    - Detalle de clientes con perfiles y estado
    - Candidatos con estado e historial de cambios
    - Perfiles con tasa de cumplimiento y días restantes
    - Clientes/perfiles estancados
    - Resumen de estados de perfiles
    """
    try:
        today = timezone.now()

        # ============================================
        # KPIs GLOBALES
        # ============================================
        total_clients = Client.objects.filter(is_active=True).count()
        total_candidates = Candidate.objects.count()
        total_profiles = Profile.objects.count()
        completed_profiles = Profile.objects.filter(status=Profile.STATUS_COMPLETED).count()
        active_profiles = Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).count()
        hired_candidates = Candidate.objects.filter(status=Candidate.STATUS_HIRED).count()
        compliance_rate = round((completed_profiles / total_profiles * 100), 1) if total_profiles > 0 else 0

        # Perfiles por estado
        profiles_by_status = {}
        for item in Profile.objects.values('status').annotate(count=Count('id')):
            profiles_by_status[item['status']] = item['count']

        # Candidatos por estado
        candidates_by_status = {}
        for item in Candidate.objects.values('status').annotate(count=Count('id')):
            candidates_by_status[item['status']] = item['count']

        # ============================================
        # DETALLE DE CLIENTES
        # ============================================
        clients_data = []
        for client in Client.objects.filter(is_active=True).order_by('company_name'):
            client_profiles = Profile.objects.filter(client=client)
            client_profiles_total = client_profiles.count()
            client_profiles_completed = client_profiles.filter(status=Profile.STATUS_COMPLETED).count()
            client_profiles_active = client_profiles.exclude(
                status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
            ).count()

            # Candidatos vinculados a perfiles de este cliente
            client_candidate_count = CandidateProfile.objects.filter(
                profile__client=client
            ).values('candidate').distinct().count()

            # Perfiles por estado de este cliente
            client_status = {}
            for item in client_profiles.values('status').annotate(count=Count('id')):
                client_status[item['status']] = item['count']

            clients_data.append({
                'id': client.id,
                'company_name': client.company_name,
                'industry': client.industry,
                'contact_name': client.contact_name,
                'contact_email': client.contact_email,
                'total_profiles': client_profiles_total,
                'active_profiles': client_profiles_active,
                'completed_profiles': client_profiles_completed,
                'total_candidates': client_candidate_count,
                'profiles_by_status': client_status,
                'success_rate': round((client_profiles_completed / client_profiles_total * 100), 1) if client_profiles_total > 0 else 0,
            })

        # ============================================
        # PERFILES CON DETALLE
        # ============================================
        profiles_data = []
        for profile in Profile.objects.select_related('client', 'assigned_to').order_by('-created_at'):
            # Días restantes hasta deadline
            days_remaining = None
            if profile.deadline:
                delta = (profile.deadline - today.date()).days
                days_remaining = delta

            # Días abierto
            days_open = (today - profile.created_at).days

            # Candidatos de este perfil
            profile_apps = CandidateProfile.objects.filter(profile=profile)
            candidates_count = profile_apps.count()
            shortlisted = profile_apps.filter(
                status__in=['shortlisted', 'interview_scheduled', 'interviewed', 'offered', 'accepted']
            ).count()

            # Tasa de cumplimiento del perfil
            positions = profile.number_of_positions or 1
            accepted = profile_apps.filter(status='accepted').count()
            fulfillment_rate = round((accepted / positions * 100), 1) if positions > 0 else 0

            # Historial de cambios de estado
            history = []
            for h in ProfileStatusHistory.objects.filter(profile=profile).order_by('-timestamp')[:5]:
                history.append({
                    'from_status': h.from_status,
                    'to_status': h.to_status,
                    'changed_by': h.changed_by.get_full_name() if h.changed_by else 'Sistema',
                    'timestamp': h.timestamp.strftime('%d/%m/%Y %H:%M'),
                    'notes': h.notes or '',
                })

            profiles_data.append({
                'id': profile.id,
                'position_title': profile.position_title,
                'client_name': profile.client.company_name,
                'client_id': profile.client.id,
                'status': profile.status,
                'status_display': profile.get_status_display(),
                'priority': profile.priority,
                'priority_display': profile.get_priority_display(),
                'service_type': profile.get_service_type_display(),
                'location': f"{profile.location_city}, {profile.location_state}",
                'salary_range': profile.salary_range if hasattr(profile, 'salary_range') else 'N/A',
                'positions': positions,
                'candidates_count': candidates_count,
                'shortlisted_count': shortlisted,
                'accepted_count': accepted,
                'fulfillment_rate': fulfillment_rate,
                'days_open': days_open,
                'days_remaining': days_remaining,
                'deadline': profile.deadline.strftime('%d/%m/%Y') if profile.deadline else None,
                'assigned_to': profile.assigned_to.get_full_name() if profile.assigned_to else 'Sin asignar',
                'created_at': profile.created_at.strftime('%d/%m/%Y'),
                'status_history': history,
            })

        # ============================================
        # CANDIDATOS CON DETALLE
        # ============================================
        candidates_data = []
        for cp in CandidateProfile.objects.select_related(
            'candidate', 'profile', 'profile__client'
        ).order_by('-applied_at')[:200]:
            candidates_data.append({
                'id': cp.candidate.id,
                'full_name': cp.candidate.full_name,
                'email': cp.candidate.email,
                'phone': cp.candidate.phone or '',
                'candidate_status': cp.candidate.status,
                'candidate_status_display': cp.candidate.get_status_display(),
                'application_status': cp.status,
                'application_status_display': cp.get_status_display(),
                'profile_id': cp.profile.id,
                'profile_title': cp.profile.position_title,
                'client_name': cp.profile.client.company_name,
                'match_percentage': cp.match_percentage or 0,
                'overall_rating': float(cp.overall_rating) if cp.overall_rating else 0,
                'applied_at': cp.applied_at.strftime('%d/%m/%Y') if cp.applied_at else '',
                'current_position': cp.candidate.current_position or '',
                'years_experience': cp.candidate.years_of_experience,
            })

        # ============================================
        # PERFILES ESTANCADOS (sin cambio en 15+ días, no completados/cancelados)
        # ============================================
        stale_threshold = today - timedelta(days=15)
        stalled_profiles = []
        for profile in Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).filter(updated_at__lte=stale_threshold).select_related('client', 'assigned_to'):
            days_stalled = (today - profile.updated_at).days
            days_overdue = 0
            if profile.deadline and profile.deadline < today:
                days_overdue = (today - profile.deadline).days
            stalled_profiles.append({
                'id': profile.id,
                'position_title': profile.position_title,
                'client_name': profile.client.company_name,
                'status': profile.status,
                'status_display': profile.get_status_display(),
                'days_stalled': days_stalled,
                'deadline': profile.deadline.strftime('%d/%m/%Y') if profile.deadline else None,
                'days_overdue': days_overdue,
                'assigned_to': profile.assigned_to.get_full_name() if profile.assigned_to else 'Sin asignar',
                'last_update': profile.updated_at.strftime('%d/%m/%Y'),
            })

        # Clientes sin actividad reciente (sin perfiles activos)
        stalled_clients = []
        for client in Client.objects.filter(is_active=True):
            has_active = Profile.objects.filter(
                client=client
            ).exclude(
                status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
            ).exists()
            if not has_active:
                last_profile = Profile.objects.filter(client=client).order_by('-created_at').first()
                stalled_clients.append({
                    'id': client.id,
                    'company_name': client.company_name,
                    'industry': client.industry,
                    'last_profile_date': last_profile.created_at.strftime('%d/%m/%Y') if last_profile else 'Sin perfiles',
                    'total_profiles': Profile.objects.filter(client=client).count(),
                })

        return Response({
            'kpis': {
                'total_clients': total_clients,
                'total_candidates': total_candidates,
                'total_profiles': total_profiles,
                'active_profiles': active_profiles,
                'completed_profiles': completed_profiles,
                'hired_candidates': hired_candidates,
                'compliance_rate': compliance_rate,
            },
            'profiles_by_status': profiles_by_status,
            'candidates_by_status': candidates_by_status,
            'clients': clients_data,
            'profiles': profiles_data,
            'candidates': candidates_data,
            'stalled_profiles': stalled_profiles,
            'stalled_clients': stalled_clients,
            'generated_at': today.isoformat(),
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def reports_combined_metrics(request):
    """
    Métricas combinadas para el Centro de Inteligencia
    GET /api/director/reports/combined-metrics/
    """
    try:
        today = timezone.now()
        thirty_days_ago = today - timedelta(days=30)
        
        # ============================================
        # MÉTRICAS BÁSICAS
        # ============================================
        total_profiles = Profile.objects.count()
        completed_profiles = Profile.objects.filter(status=Profile.STATUS_COMPLETED).count()
        active_profiles = Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).count()
        
        # Candidatos
        total_candidates = Candidate.objects.count()
        active_candidates = Candidate.objects.exclude(
            status__in=[Candidate.STATUS_REJECTED, Candidate.STATUS_WITHDRAWN]
        ).count()
        
        # Clientes
        total_clients = Client.objects.filter(is_active=True).count()
        
        # ============================================
        # CÁLCULOS DE EFICIENCIA
        # ============================================
        efficiency = (completed_profiles / total_profiles * 100) if total_profiles > 0 else 0
        
        # ROI de IA
        total_cv_analyses = CVAnalysis.objects.count()
        tiempo_ahorrado_horas = (total_cv_analyses * 15) / 60  # 15 min por CV
        costo_hora_supervisor = 25
        roi_ai = tiempo_ahorrado_horas * costo_hora_supervisor
        
        # ============================================
        # FUNNEL DATA
        # ============================================
        funnel_data = {
            'total_profiles': total_profiles,
            'approved_profiles': Profile.objects.filter(status=Profile.STATUS_APPROVED).count(),
            'active_candidates': active_candidates,
            'in_evaluation': CandidateEvaluation.objects.filter(status='in_progress').count(),
            'in_interview': Candidate.objects.filter(status=Candidate.STATUS_INTERVIEW).count(),
            'with_offer': Candidate.objects.filter(status=Candidate.STATUS_OFFER).count(),
            'hired': Candidate.objects.filter(status=Candidate.STATUS_HIRED).count(),
        }
        
        # ============================================
        # PENDING ACTIONS
        # ============================================
        pending_approval = Profile.objects.filter(status=Profile.STATUS_PENDING).count()
        near_deadline = Profile.objects.filter(
            deadline__lte=today + timedelta(days=7),
            deadline__gte=today,
            status__in=[Profile.STATUS_IN_PROGRESS, Profile.STATUS_APPROVED]
        ).count()
        
        # ============================================
        # RESPUESTA
        # ============================================
        return Response({
            'kpis': {
                'system_efficiency': round(efficiency, 2),
                'pipeline_conversion': 0,  # TODO: calcular
                'ai_roi': round(roi_ai, 2),
                'client_satisfaction': 4.7,
            },
            'dashboard': {
                'overview': {
                    'total_profiles': total_profiles,
                    'active_profiles': active_profiles,
                    'total_candidates': total_candidates,
                    'active_candidates': active_candidates,
                    'total_clients': total_clients,
                },
            },
            'funnel': funnel_data,
            'pending_actions': {
                'pending_approval': {'count': pending_approval, 'items': []},
                'near_deadline': {'count': near_deadline, 'items': []},
                'pending_review': {'count': 0, 'items': []},
                'unassigned_profiles': {'count': 0, 'items': []},
                'total_pending': pending_approval + near_deadline,
            },
            'team_performance': {
                'team_size': User.objects.filter(role=User.SUPERVISOR, is_active=True).count(),
                'performance': [],
            },
            'calculations': {
                'avg_completion_days': 0,
                'time_saved_hours': round(tiempo_ahorrado_horas, 2),
                'efficiency_breakdown': {
                    'completion_rate': round(efficiency, 2),
                    'time_factor': 1.0,
                }
            },
            'generated_at': timezone.now(),
        })
        
    except Exception as e:
        print(f"❌ Error en reports_combined_metrics: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# ════════════════════════════════════════════════════════════════════
# APROBACIONES PENDIENTES - Candidatos que necesitan revisión
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def dashboard_pending_approvals(request):
    """
    Candidatos que requieren aprobación del director.
    GET /api/director/pending-approvals/
    
    Muestra SOLO candidatos asociados a perfiles con estado 'pending' (pendiente de aprobación)
    """
    # Obtener candidatos de perfiles con estado "pending"
    pending_apps = CandidateProfile.objects.filter(
        profile__status='pending'  # Solo perfiles pendientes de aprobación
    ).select_related(
        'candidate', 'profile', 'profile__client', 'profile__assigned_to'
    ).order_by('-applied_at')[:50]
    
    approvals = []
    
    for cp in pending_apps:
        approvals.append({
            'id': cp.id,
            'candidate': cp.candidate.full_name,
            'email': cp.candidate.email,
            'position': cp.profile.position_title,
            'department': getattr(cp.profile, 'department', '') or '',
            'client': cp.profile.client.company_name if cp.profile.client else '',
            'score': cp.match_percentage or cp.candidate.ai_match_score or 0,
            'supervisor': cp.profile.assigned_to.get_full_name() if cp.profile.assigned_to else 'Sin asignar',
        })
    
    return Response(approvals)


# ════════════════════════════════════════════════════════════════════
# ANALYTICS Y TENDENCIAS - Datos para regresión lineal y predicciones
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_analytics_trends(request):
    """
    Datos de tendencias para análisis avanzado y regresión lineal.
    GET /api/director/analytics/trends/
    
    Retorna 12 meses de datos históricos para:
    - Perfiles creados/completados por mes
    - Candidatos agregados/contratados por mes
    - Funnel de conversión
    - Efectividad por fuente de reclutamiento
    - Actividad semanal
    - Tiempo promedio de contratación
    """
    today = timezone.now()
    twelve_months_ago = today - timedelta(days=365)
    
    # Tendencias mensuales de perfiles
    monthly_profiles = list(
        Profile.objects.filter(
            created_at__gte=twelve_months_ago
        ).annotate(
            month=TruncMonth('created_at')
        ).values('month').annotate(
            created=Count('id'),
            completed=Count('id', filter=Q(status='completed'))
        ).order_by('month')
    )
    
    # Tendencias mensuales de candidatos
    monthly_candidates = list(
        Candidate.objects.filter(
            created_at__gte=twelve_months_ago
        ).annotate(
            month=TruncMonth('created_at')
        ).values('month').annotate(
            total=Count('id'),
            hired=Count('id', filter=Q(status='hired')),
            rejected=Count('id', filter=Q(status='rejected'))
        ).order_by('month')
    )
    
    # Contrataciones por mes (basado en updated_at de candidatos hired)
    monthly_hires = list(
        Candidate.objects.filter(
            status='hired',
            updated_at__gte=twelve_months_ago
        ).annotate(
            month=TruncMonth('updated_at')
        ).values('month').annotate(
            count=Count('id')
        ).order_by('month')
    )
    
    # Funnel de reclutamiento completo
    total_cands = Candidate.objects.count() or 1
    funnel = {
        'total': Candidate.objects.count(),
        'screening': Candidate.objects.filter(status__in=['screening', 'qualified']).count(),
        'interview': Candidate.objects.filter(status__in=['interview', 'offer', 'hired']).count(),
        'offer': Candidate.objects.filter(status__in=['offer', 'hired']).count(),
        'hired': Candidate.objects.filter(status='hired').count(),
    }
    
    # Efectividad por fuente de reclutamiento
    source_effectiveness = list(
        Candidate.objects.exclude(
            source=''
        ).values('source').annotate(
            total=Count('id'),
            hired=Count('id', filter=Q(status='hired'))
        ).order_by('-total')[:10]
    )
    
    # Actividad semanal (últimas 8 semanas)
    from django.db.models.functions import TruncWeek
    eight_weeks_ago = today - timedelta(weeks=8)
    weekly_activity = list(
        Candidate.objects.filter(
            created_at__gte=eight_weeks_ago
        ).annotate(
            week=TruncWeek('created_at')
        ).values('week').annotate(
            count=Count('id')
        ).order_by('week')
    )
    
    # Tiempo promedio de contratación (días entre creación del perfil y completado)
    time_to_hire = []
    completed_profiles = Profile.objects.filter(
        status='completed',
        created_at__gte=twelve_months_ago,
        completed_at__isnull=False
    )
    for p in completed_profiles:
        if p.completed_at and p.created_at:
            days = (p.completed_at - p.created_at).days
            time_to_hire.append({
                'month': p.created_at.strftime('%Y-%m'),
                'days': days,
                'profile': p.position_title
            })
    
    # Candidatos por estado (para distribución)
    candidates_by_status = list(
        Candidate.objects.values('status').annotate(
            count=Count('id')
        ).order_by('-count')
    )
    
    # Perfiles por estado
    profiles_by_status = list(
        Profile.objects.values('status').annotate(
            count=Count('id')
        ).order_by('-count')
    )
    
    # Candidatos estancados (>14 días sin cambio de estado)
    stagnant_cutoff = today - timedelta(days=14)
    stagnant_candidates = list(
        Candidate.objects.filter(
            updated_at__lte=stagnant_cutoff,
            status__in=['new', 'screening', 'qualified', 'interview']
        ).select_related('assigned_to').values(
            'id', 'first_name', 'last_name', 'status',
            'updated_at', 'current_position',
            'assigned_to__first_name', 'assigned_to__last_name'
        )[:15]
    )
    
    # Serializar fechas
    for item in monthly_profiles:
        item['month'] = item['month'].isoformat() if item.get('month') else None
    for item in monthly_candidates:
        item['month'] = item['month'].isoformat() if item.get('month') else None
    for item in monthly_hires:
        item['month'] = item['month'].isoformat() if item.get('month') else None
    for item in weekly_activity:
        item['week'] = item['week'].isoformat() if item.get('week') else None
    for item in stagnant_candidates:
        if item.get('updated_at'):
            item['updated_at'] = item['updated_at'].isoformat()
    
    return Response({
        'monthly_profiles': monthly_profiles,
        'monthly_candidates': monthly_candidates,
        'monthly_hires': monthly_hires,
        'funnel': funnel,
        'source_effectiveness': source_effectiveness,
        'weekly_activity': weekly_activity,
        'time_to_hire': time_to_hire,
        'candidates_by_status': candidates_by_status,
        'profiles_by_status': profiles_by_status,
        'stagnant_candidates': stagnant_candidates,
        'generated_at': timezone.now().isoformat(),
    })


# ════════════════════════════════════════════════════════════════════
# ENVIAR REPORTE DE PERFIL POR CORREO AL CLIENTE
# ════════════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
@parser_classes_decorator([MultiPartParser, FormParser, JSONParser])
def send_profile_report_email(request, profile_id):
    """
    Envía el reporte de un perfil por correo electrónico al cliente.
    Se envía al contacto principal y a todos los contactos agregados.
    Adjunta el PDF del reporte.
    
    POST /api/director/reports/profile/{id}/send-email/
    
    Body (opcional):
    {
        "message": "Mensaje personalizado opcional"
    }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        profile = Profile.objects.select_related(
            'client', 'assigned_to', 'created_by'
        ).get(id=profile_id)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Perfil no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    client = profile.client
    custom_message = request.data.get('message', '')
    
    # ============================================
    # RECOPILAR DESTINATARIOS
    # ============================================
    recipients = set()
    
    # Contacto principal del cliente
    if client.contact_email:
        recipients.add(client.contact_email)
    
    # Contactos adicionales (ContactPerson)
    try:
        from apps.clients.models import ContactPerson
        additional_contacts = ContactPerson.objects.filter(client=client)
        for contact in additional_contacts:
            if contact.email:
                recipients.add(contact.email)
    except Exception as e:
        logger.warning(f"Error obteniendo contactos adicionales: {e}")
    
    if not recipients:
        return Response(
            {'error': 'No se encontraron destinatarios. El cliente no tiene correos de contacto.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # ============================================
    # OBTENER PDF DEL FRONTEND
    # ============================================
    pdf_file = request.FILES.get('pdf_file')
    if not pdf_file:
        return Response(
            {'error': 'No se recibió el archivo PDF.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    pdf_content = pdf_file.read()
    pdf_filename = pdf_file.name or f"Reporte_Perfil_{profile.position_title.replace(' ', '_')}_{timezone.now().strftime('%Y%m%d')}.pdf"
    
    # ============================================
    # ESTADÍSTICAS PARA EL EMAIL
    # ============================================
    applications = CandidateProfile.objects.filter(profile=profile)
    total_candidates = applications.count()
    shortlisted = applications.filter(
        status=CandidateProfile.STATUS_SHORTLISTED
    ).count()
    interviewed = applications.filter(
        status=CandidateProfile.STATUS_INTERVIEWED
    ).count()
    offered = applications.filter(
        status=CandidateProfile.STATUS_OFFERED
    ).count()
    accepted = applications.filter(
        status=CandidateProfile.STATUS_ACCEPTED
    ).count()
    days_open = (timezone.now() - profile.created_at).days
    
    # ============================================
    # PREPARAR Y ENVIAR EMAIL
    # ============================================
    from django.core.mail import EmailMultiAlternatives
    from django.template.loader import render_to_string
    from django.conf import settings as django_settings
    from email.mime.image import MIMEImage
    import base64
    
    try:
        from apps.notifications.logo_data import BAUSEN_LOGO_BASE64, BAUSEN_LOGO_WHITE_BASE64
    except ImportError:
        BAUSEN_LOGO_BASE64 = None
        BAUSEN_LOGO_WHITE_BASE64 = None
    
    from_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'noreply@bausen.mx')
    bcc_email = getattr(django_settings, 'SYSTEM_BCC_EMAIL', from_email)
    site_name = getattr(django_settings, 'SITE_NAME', 'Bausen')
    site_url = getattr(django_settings, 'SITE_URL', 'https://bausen.mx')
    support_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'soporte@bausen.mx')
    
    # Determinar modalidad
    work_mode = 'Presencial'
    if profile.is_remote:
        work_mode = 'Remoto'
    elif profile.is_hybrid:
        work_mode = 'Híbrido'
    
    # Contexto para la plantilla
    email_context = {
        'client_name': client.company_name,
        'contact_name': client.contact_name,
        'position_title': profile.position_title,
        'status_display': profile.get_status_display(),
        'priority_display': profile.get_priority_display(),
        'location': f"{profile.location_city}, {profile.location_state}",
        'work_mode': work_mode,
        'salary_range': profile.salary_range if hasattr(profile, 'salary_range') and profile.salary_range else 'No especificado',
        'days_open': days_open,
        'total_candidates': total_candidates,
        'shortlisted': shortlisted,
        'interviewed': interviewed,
        'offered': offered,
        'accepted': accepted,
        'supervisor_name': profile.assigned_to.get_full_name() if profile.assigned_to else 'No asignado',
        'custom_message': custom_message,
        'report_date': timezone.now().strftime('%d de %B, %Y'),
        'bausen_logo_cid': 'bausen_logo',
        'bausen_logo_white_cid': 'bausen_logo_white',
        'site_name': site_name,
        'site_url': site_url,
        'support_email': support_email,
        'year': timezone.now().year,
        'sent_by': request.user.get_full_name() or request.user.email,
    }
    
    # Renderizar plantilla HTML
    try:
        email_html = render_to_string(
            'notifications/emails/profile_report_email.html',
            email_context
        )
    except Exception as e:
        logger.error(f"Error renderizando plantilla de email: {e}")
        return Response(
            {'error': f'Error al preparar el correo: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    email_subject = f"Reporte de Perfil: {profile.position_title} - {client.company_name}"
    
    # Enviar a cada destinatario
    sent_to = []
    failed = []
    
    for recipient_email in recipients:
        try:
            email = EmailMultiAlternatives(
                subject=email_subject,
                body=f"Reporte de perfil: {profile.position_title}. Por favor, visualiza este correo en formato HTML.",
                from_email=from_email,
                to=[recipient_email],
                bcc=[bcc_email]
            )
            email.attach_alternative(email_html, "text/html")
            
            # Adjuntar PDF
            email.attach(pdf_filename, pdf_content, 'application/pdf')
            
            # Adjuntar logo inline (CID)
            try:
                if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                    header, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                    img_data = base64.b64decode(b64data)
                    img = MIMEImage(img_data)
                    img.add_header('Content-ID', '<bausen_logo>')
                    img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                    email.attach(img)
            except Exception:
                pass
            # Adjuntar logo blanco para footer
            try:
                if BAUSEN_LOGO_WHITE_BASE64 and BAUSEN_LOGO_WHITE_BASE64.startswith('data:image'):
                    header_w, b64data_w = BAUSEN_LOGO_WHITE_BASE64.split(',', 1)
                    img_data_w = base64.b64decode(b64data_w)
                    img_w = MIMEImage(img_data_w)
                    img_w.add_header('Content-ID', '<bausen_logo_white>')
                    img_w.add_header('Content-Disposition', 'inline; filename="bausen_white.png"')
                    email.attach(img_w)
            except Exception:
                pass
            
            email.send()
            sent_to.append(recipient_email)
            
            # Registrar en log
            try:
                from apps.notifications.models import EmailLog
                EmailLog.objects.create(
                    recipient=recipient_email,
                    subject=email_subject,
                    body_text=f"Reporte de perfil: {profile.position_title}",
                    body_html=email_html,
                    status='sent',
                    sent_at=timezone.now()
                )
            except Exception:
                pass
            
            logger.info(f"✅ Reporte de perfil #{profile_id} enviado a {recipient_email}")
            
        except Exception as e:
            failed.append({'email': recipient_email, 'error': str(e)})
            logger.error(f"❌ Error enviando reporte a {recipient_email}: {e}")
            
            # Registrar error
            try:
                from apps.notifications.models import EmailLog
                EmailLog.objects.create(
                    recipient=recipient_email,
                    subject=email_subject,
                    body_text='',
                    body_html='',
                    status='failed',
                    error_message=str(e)
                )
            except Exception:
                pass
    
    if sent_to:
        return Response({
            'success': True,
            'message': f'Reporte enviado exitosamente a {len(sent_to)} destinatario(s)',
            'sent_to': sent_to,
            'failed': failed,
        })
    else:
        return Response({
            'success': False,
            'message': 'No se pudo enviar el reporte a ningún destinatario',
            'failed': failed,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ════════════════════════════════════════════════════════════════════
# ENVIAR REPORTE DE CANDIDATO POR CORREO A LOS CLIENTES
# ════════════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
@parser_classes_decorator([MultiPartParser, FormParser, JSONParser])
def send_candidate_report_email(request, candidate_id):
    """
    Envía el reporte de un candidato por correo electrónico a los clientes.
    Se envía a los contactos de los clientes cuyos perfiles tiene aplicaciones el candidato.
    
    POST /api/director/reports/candidate/{id}/send-email/
    
    Body (opcional):
    {
        "message": "Mensaje personalizado opcional"
    }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        candidate = Candidate.objects.get(id=candidate_id)
    except Candidate.DoesNotExist:
        return Response(
            {'error': 'Candidato no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    custom_message = request.data.get('message', '')
    
    # ============================================
    # RECOPILAR DESTINATARIOS
    # ============================================
    recipients = set()
    
    # Obtener clientes de los perfiles donde el candidato aplicó
    applications = CandidateProfile.objects.filter(
        candidate=candidate
    ).select_related('profile__client')
    
    client_names = set()
    for app in applications:
        client = app.profile.client
        if client.contact_email:
            recipients.add(client.contact_email)
            client_names.add(client.company_name)
        # Contactos adicionales
        try:
            from apps.clients.models import ContactPerson
            for contact in ContactPerson.objects.filter(client=client):
                if contact.email:
                    recipients.add(contact.email)
        except Exception:
            pass
    
    if not recipients:
        return Response(
            {'error': 'No se encontraron destinatarios. Los clientes no tienen correos de contacto.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # ============================================
    # OBTENER PDF DEL FRONTEND
    # ============================================
    pdf_file = request.FILES.get('pdf_file')
    pdf_content = None
    pdf_filename = None
    if pdf_file:
        pdf_content = pdf_file.read()
        pdf_filename = pdf_file.name or f"Reporte_Candidato_{candidate.get_full_name().replace(' ', '_')}_{timezone.now().strftime('%Y%m%d')}.pdf"
    
    # ============================================
    # ESTADÍSTICAS PARA EL EMAIL
    # ============================================
    total_applications = applications.count()
    active_apps = applications.exclude(
        status__in=[CandidateProfile.STATUS_REJECTED]
    ).count()
    avg_match = 0
    match_values = [a.match_percentage for a in applications if a.match_percentage]
    if match_values:
        avg_match = sum(match_values) / len(match_values)
    
    # ============================================
    # PREPARAR Y ENVIAR EMAIL
    # ============================================
    from django.core.mail import EmailMultiAlternatives
    from django.template.loader import render_to_string
    from django.conf import settings as django_settings
    from email.mime.image import MIMEImage
    import base64
    
    try:
        from apps.notifications.logo_data import BAUSEN_LOGO_BASE64, BAUSEN_LOGO_WHITE_BASE64
    except ImportError:
        BAUSEN_LOGO_BASE64 = None
        BAUSEN_LOGO_WHITE_BASE64 = None
    
    from_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'noreply@bausen.mx')
    bcc_email = getattr(django_settings, 'SYSTEM_BCC_EMAIL', from_email)
    site_name = getattr(django_settings, 'SITE_NAME', 'Bausen')
    site_url = getattr(django_settings, 'SITE_URL', 'https://bausen.mx')
    support_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'soporte@bausen.mx')
    
    # Contexto para la plantilla
    email_context = {
        'candidate_name': candidate.get_full_name(),
        'candidate_email': candidate.email,
        'candidate_phone': candidate.phone or 'No disponible',
        'current_position': candidate.current_position or 'No especificado',
        'current_company': candidate.current_company or 'No especificada',
        'years_experience': candidate.years_of_experience or 0,
        'education_level': candidate.education_level or 'No especificado',
        'total_applications': total_applications,
        'active_applications': active_apps,
        'avg_match': round(avg_match, 1),
        'client_names': ', '.join(client_names),
        'applications_list': [
            {
                'profile_title': a.profile.position_title,
                'client_name': a.profile.client.company_name,
                'status_display': a.get_status_display(),
                'match_percentage': a.match_percentage or 0,
            }
            for a in applications
        ],
        'custom_message': custom_message,
        'report_date': timezone.now().strftime('%d de %B, %Y'),
        'bausen_logo_cid': 'bausen_logo',
        'bausen_logo_white_cid': 'bausen_logo_white',
        'site_name': site_name,
        'site_url': site_url,
        'support_email': support_email,
        'year': timezone.now().year,
        'sent_by': request.user.get_full_name() or request.user.email,
    }
    
    try:
        email_html = render_to_string(
            'notifications/emails/candidate_report_email.html',
            email_context
        )
    except Exception as e:
        logger.error(f"Error renderizando plantilla de email de candidato: {e}")
        return Response(
            {'error': f'Error al preparar el correo: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    email_subject = f"Reporte de Candidato: {candidate.get_full_name()}"
    
    sent_to = []
    failed = []
    
    for recipient_email in recipients:
        try:
            email = EmailMultiAlternatives(
                subject=email_subject,
                body=f"Reporte de candidato: {candidate.get_full_name()}. Por favor, visualiza este correo en formato HTML.",
                from_email=from_email,
                to=[recipient_email],
                bcc=[bcc_email]
            )
            email.attach_alternative(email_html, "text/html")
            
            # Adjuntar PDF si se recibió
            if pdf_content and pdf_filename:
                email.attach(pdf_filename, pdf_content, 'application/pdf')
            
            # Adjuntar logo inline (CID)
            try:
                if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                    header, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                    img_data = base64.b64decode(b64data)
                    img = MIMEImage(img_data)
                    img.add_header('Content-ID', '<bausen_logo>')
                    img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                    email.attach(img)
            except Exception:
                pass
            # Adjuntar logo blanco para footer
            try:
                if BAUSEN_LOGO_WHITE_BASE64 and BAUSEN_LOGO_WHITE_BASE64.startswith('data:image'):
                    header_w, b64data_w = BAUSEN_LOGO_WHITE_BASE64.split(',', 1)
                    img_data_w = base64.b64decode(b64data_w)
                    img_w = MIMEImage(img_data_w)
                    img_w.add_header('Content-ID', '<bausen_logo_white>')
                    img_w.add_header('Content-Disposition', 'inline; filename="bausen_white.png"')
                    email.attach(img_w)
            except Exception:
                pass
            
            email.send()
            sent_to.append(recipient_email)
            logger.info(f"✅ Reporte de candidato #{candidate_id} enviado a {recipient_email}")
            
        except Exception as e:
            failed.append({'email': recipient_email, 'error': str(e)})
            logger.error(f"❌ Error enviando reporte de candidato a {recipient_email}: {e}")
    
    if sent_to:
        return Response({
            'success': True,
            'message': f'Reporte enviado exitosamente a {len(sent_to)} destinatario(s)',
            'sent_to': sent_to,
            'failed': failed,
        })
    else:
        return Response({
            'success': False,
            'message': 'No se pudo enviar el reporte a ningún destinatario',
            'failed': failed,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ════════════════════════════════════════════════════════════════════
# ENVIAR REPORTE DE CLIENTE POR CORREO
# ════════════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
@parser_classes_decorator([MultiPartParser, FormParser, JSONParser])
def send_client_report_email(request, client_id):
    """
    Envía el reporte de un cliente por correo electrónico al mismo cliente.
    Se envía al contacto principal y a todos los contactos agregados.
    
    POST /api/director/reports/client/{id}/send-email/
    
    Body (opcional):
    {
        "message": "Mensaje personalizado opcional"
    }
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        client = Client.objects.get(id=client_id)
    except Client.DoesNotExist:
        return Response(
            {'error': 'Cliente no encontrado'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    custom_message = request.data.get('message', '')
    
    # ============================================
    # RECOPILAR DESTINATARIOS
    # ============================================
    recipients = set()
    
    if client.contact_email:
        recipients.add(client.contact_email)
    
    try:
        from apps.clients.models import ContactPerson
        for contact in ContactPerson.objects.filter(client=client):
            if contact.email:
                recipients.add(contact.email)
    except Exception:
        pass
    
    if not recipients:
        return Response(
            {'error': 'No se encontraron destinatarios. El cliente no tiene correos de contacto.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # ============================================
    # OBTENER PDF DEL FRONTEND
    # ============================================
    pdf_file = request.FILES.get('pdf_file')
    pdf_content = None
    pdf_filename = None
    if pdf_file:
        pdf_content = pdf_file.read()
        pdf_filename = pdf_file.name or f"Reporte_Cliente_{client.company_name.replace(' ', '_')}_{timezone.now().strftime('%Y%m%d')}.pdf"
    
    # ============================================
    # ESTADÍSTICAS PARA EL EMAIL
    # ============================================
    profiles = Profile.objects.filter(client=client)
    total_profiles = profiles.count()
    active_profiles = profiles.exclude(
        status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
    ).count()
    completed_profiles = profiles.filter(status=Profile.STATUS_COMPLETED).count()
    
    # Candidatos totales gestionados
    total_candidates = CandidateProfile.objects.filter(
        profile__client=client
    ).count()
    
    # Tasa de éxito
    success_rate = 0
    if total_profiles > 0:
        success_rate = round((completed_profiles / total_profiles) * 100, 1)
    
    # Perfiles activos con detalles
    active_profiles_list = profiles.exclude(
        status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
    ).order_by('-created_at')[:10]
    
    profiles_detail = [
        {
            'position_title': p.position_title,
            'status_display': p.get_status_display(),
            'priority': p.get_priority_display(),
            'candidates_count': CandidateProfile.objects.filter(profile=p).count(),
            'days_open': (timezone.now() - p.created_at).days,
        }
        for p in active_profiles_list
    ]
    
    # ============================================
    # PREPARAR Y ENVIAR EMAIL
    # ============================================
    from django.core.mail import EmailMultiAlternatives
    from django.template.loader import render_to_string
    from django.conf import settings as django_settings
    from email.mime.image import MIMEImage
    import base64
    
    try:
        from apps.notifications.logo_data import BAUSEN_LOGO_BASE64, BAUSEN_LOGO_WHITE_BASE64
    except ImportError:
        BAUSEN_LOGO_BASE64 = None
        BAUSEN_LOGO_WHITE_BASE64 = None
    
    from_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'noreply@bausen.mx')
    bcc_email = getattr(django_settings, 'SYSTEM_BCC_EMAIL', from_email)
    site_name = getattr(django_settings, 'SITE_NAME', 'Bausen')
    site_url = getattr(django_settings, 'SITE_URL', 'https://bausen.mx')
    support_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'soporte@bausen.mx')
    
    email_context = {
        'client_name': client.company_name,
        'contact_name': client.contact_name,
        'industry': client.industry or 'No especificada',
        'total_profiles': total_profiles,
        'active_profiles': active_profiles,
        'completed_profiles': completed_profiles,
        'total_candidates': total_candidates,
        'success_rate': success_rate,
        'profiles_detail': profiles_detail,
        'custom_message': custom_message,
        'report_date': timezone.now().strftime('%d de %B, %Y'),
        'bausen_logo_cid': 'bausen_logo',
        'bausen_logo_white_cid': 'bausen_logo_white',
        'site_name': site_name,
        'site_url': site_url,
        'support_email': support_email,
        'year': timezone.now().year,
        'sent_by': request.user.get_full_name() or request.user.email,
    }
    
    try:
        email_html = render_to_string(
            'notifications/emails/client_report_email.html',
            email_context
        )
    except Exception as e:
        logger.error(f"Error renderizando plantilla de email de cliente: {e}")
        return Response(
            {'error': f'Error al preparar el correo: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    email_subject = f"Reporte de Cliente: {client.company_name}"
    
    sent_to = []
    failed = []
    
    for recipient_email in recipients:
        try:
            email = EmailMultiAlternatives(
                subject=email_subject,
                body=f"Reporte de cliente: {client.company_name}. Por favor, visualiza este correo en formato HTML.",
                from_email=from_email,
                to=[recipient_email],
                bcc=[bcc_email]
            )
            email.attach_alternative(email_html, "text/html")
            
            # Adjuntar PDF si se recibió
            if pdf_content and pdf_filename:
                email.attach(pdf_filename, pdf_content, 'application/pdf')
            
            try:
                if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                    header, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                    img_data = base64.b64decode(b64data)
                    img = MIMEImage(img_data)
                    img.add_header('Content-ID', '<bausen_logo>')
                    img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                    email.attach(img)
            except Exception:
                pass
            # Adjuntar logo blanco para footer
            try:
                if BAUSEN_LOGO_WHITE_BASE64 and BAUSEN_LOGO_WHITE_BASE64.startswith('data:image'):
                    header_w, b64data_w = BAUSEN_LOGO_WHITE_BASE64.split(',', 1)
                    img_data_w = base64.b64decode(b64data_w)
                    img_w = MIMEImage(img_data_w)
                    img_w.add_header('Content-ID', '<bausen_logo_white>')
                    img_w.add_header('Content-Disposition', 'inline; filename="bausen_white.png"')
                    email.attach(img_w)
            except Exception:
                pass
            
            email.send()
            sent_to.append(recipient_email)
            logger.info(f"✅ Reporte de cliente #{client_id} enviado a {recipient_email}")
            
        except Exception as e:
            failed.append({'email': recipient_email, 'error': str(e)})
            logger.error(f"❌ Error enviando reporte de cliente a {recipient_email}: {e}")
    
    if sent_to:
        return Response({
            'success': True,
            'message': f'Reporte enviado exitosamente a {len(sent_to)} destinatario(s)',
            'sent_to': sent_to,
            'failed': failed,
        })
    else:
        return Response({
            'success': False,
            'message': 'No se pudo enviar el reporte a ningún destinatario',
            'failed': failed,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ════════════════════════════════════════════════════════════════════
# ENVIAR REPORTE CONSOLIDADO POR CORREO A LOS CLIENTES
# ════════════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
@parser_classes_decorator([MultiPartParser, FormParser, JSONParser])
def send_consolidated_report_email(request):
    """
    Envía el reporte consolidado por correo electrónico a los clientes relevantes.
    Determina destinatarios según el filtro aplicado:
    - filter_type='client' o 'client_profile' → envía al cliente específico
    - filter_type='profile' → envía al cliente del perfil
    - filter_type='all' → envía a todos los clientes con perfiles activos
    
    POST /api/director/reports/consolidated/send-email/
    
    Body (multipart):
    - pdf_file: archivo PDF adjunto (requerido)
    - filter_type: 'all' | 'client' | 'profile' | 'client_profile'
    - client_id: ID del cliente (opcional)
    - profile_id: ID del perfil (opcional)
    - message: Mensaje personalizado (opcional)
    """
    import logging
    logger = logging.getLogger(__name__)
    
    from apps.clients.models import Client
    
    filter_type = request.data.get('filter_type', 'all')
    client_id_param = request.data.get('client_id')
    profile_id_param = request.data.get('profile_id')
    custom_message = request.data.get('message', '')
    
    # ============================================
    # OBTENER PDF DEL FRONTEND
    # ============================================
    pdf_file = request.FILES.get('pdf_file')
    if not pdf_file:
        return Response(
            {'error': 'No se recibió el archivo PDF.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    pdf_content = pdf_file.read()
    pdf_filename = pdf_file.name or f"Reporte_Consolidado_{timezone.now().strftime('%Y%m%d')}.pdf"
    
    # ============================================
    # DETERMINAR DESTINATARIOS SEGÚN FILTRO
    # ============================================
    recipients = set()
    client_names = []
    
    if filter_type in ('client', 'client_profile') and client_id_param:
        try:
            client = Client.objects.get(id=client_id_param)
            if client.contact_email:
                recipients.add(client.contact_email)
            client_names.append(client.company_name)
            try:
                from apps.clients.models import ContactPerson
                for contact in ContactPerson.objects.filter(client=client):
                    if contact.email:
                        recipients.add(contact.email)
            except Exception:
                pass
        except Client.DoesNotExist:
            return Response({'error': 'Cliente no encontrado'}, status=status.HTTP_404_NOT_FOUND)
    
    elif filter_type == 'profile' and profile_id_param:
        try:
            profile = Profile.objects.select_related('client').get(id=profile_id_param)
            client = profile.client
            if client and client.contact_email:
                recipients.add(client.contact_email)
                client_names.append(client.company_name)
            try:
                from apps.clients.models import ContactPerson
                for contact in ContactPerson.objects.filter(client=client):
                    if contact.email:
                        recipients.add(contact.email)
            except Exception:
                pass
        except Profile.DoesNotExist:
            return Response({'error': 'Perfil no encontrado'}, status=status.HTTP_404_NOT_FOUND)
    
    else:
        # filter_type='all' → enviar a todos los clientes con perfiles activos
        active_client_ids = Profile.objects.filter(
            status__in=['active', 'approved', 'in_progress', 'candidates_found', 'in_evaluation', 'in_interview']
        ).values_list('client_id', flat=True).distinct()
        
        clients_qs = Client.objects.filter(id__in=active_client_ids)
        for c in clients_qs:
            if c.contact_email:
                recipients.add(c.contact_email)
                client_names.append(c.company_name)
            try:
                from apps.clients.models import ContactPerson
                for contact in ContactPerson.objects.filter(client=c):
                    if contact.email:
                        recipients.add(contact.email)
            except Exception:
                pass
    
    if not recipients:
        return Response(
            {'error': 'No se encontraron destinatarios. Los clientes no tienen correos de contacto.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # ============================================
    # ESTADÍSTICAS GLOBALES PARA EL EMAIL
    # ============================================
    total_profiles = Profile.objects.count()
    active_profiles = Profile.objects.filter(
        status__in=['active', 'approved', 'in_progress', 'candidates_found', 'in_evaluation', 'in_interview']
    ).count()
    completed_profiles = Profile.objects.filter(status='completed').count()
    total_candidates = CandidateProfile.objects.count()
    hired_candidates = CandidateProfile.objects.filter(status=CandidateProfile.STATUS_ACCEPTED).count()
    total_clients_count = Client.objects.count()
    success_rate = round((completed_profiles / total_profiles * 100)) if total_profiles > 0 else 0
    
    # ============================================
    # PREPARAR Y ENVIAR EMAIL
    # ============================================
    from django.core.mail import EmailMultiAlternatives
    from django.template.loader import render_to_string
    from django.conf import settings as django_settings
    from email.mime.image import MIMEImage
    import base64
    
    try:
        from apps.notifications.logo_data import BAUSEN_LOGO_BASE64, BAUSEN_LOGO_WHITE_BASE64
    except ImportError:
        BAUSEN_LOGO_BASE64 = None
        BAUSEN_LOGO_WHITE_BASE64 = None
    
    from_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'noreply@bausen.mx')
    bcc_email = getattr(django_settings, 'SYSTEM_BCC_EMAIL', from_email)
    site_name = getattr(django_settings, 'SITE_NAME', 'Bausen')
    site_url = getattr(django_settings, 'SITE_URL', 'https://bausen.mx')
    support_email = getattr(django_settings, 'DEFAULT_FROM_EMAIL', 'soporte@bausen.mx')
    
    # Determinar etiqueta de filtro
    filter_label = 'General'
    if filter_type == 'client' and client_names:
        filter_label = f'Cliente: {client_names[0]}'
    elif filter_type == 'profile' and profile_id_param:
        try:
            p = Profile.objects.get(id=profile_id_param)
            filter_label = f'Perfil: {p.position_title}'
        except Profile.DoesNotExist:
            filter_label = 'Perfil específico'
    elif filter_type == 'client_profile' and client_names and profile_id_param:
        try:
            p = Profile.objects.get(id=profile_id_param)
            filter_label = f'{client_names[0]} - {p.position_title}'
        except Profile.DoesNotExist:
            filter_label = client_names[0] if client_names else 'General'
    
    email_context = {
        'filter_label': filter_label,
        'filter_type': filter_type,
        'total_profiles': total_profiles,
        'active_profiles': active_profiles,
        'completed_profiles': completed_profiles,
        'total_candidates': total_candidates,
        'hired_candidates': hired_candidates,
        'total_clients': total_clients_count,
        'success_rate': success_rate,
        'custom_message': custom_message,
        'report_date': timezone.now().strftime('%d de %B, %Y'),
        'bausen_logo_cid': 'bausen_logo',
        'bausen_logo_white_cid': 'bausen_logo_white',
        'site_name': site_name,
        'site_url': site_url,
        'support_email': support_email,
        'year': timezone.now().year,
        'sent_by': request.user.get_full_name() or request.user.email,
    }
    
    try:
        email_html = render_to_string(
            'notifications/emails/consolidated_report_email.html',
            email_context
        )
    except Exception as e:
        logger.error(f"Error renderizando plantilla de email consolidado: {e}")
        return Response(
            {'error': f'Error al preparar el correo: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    email_subject = f"Reporte Consolidado de Reclutamiento - {filter_label}"
    
    sent_to = []
    failed = []
    
    for recipient_email in recipients:
        try:
            email = EmailMultiAlternatives(
                subject=email_subject,
                body=f"Reporte Consolidado de Reclutamiento. Por favor, visualiza este correo en formato HTML.",
                from_email=from_email,
                to=[recipient_email],
                bcc=[bcc_email]
            )
            email.attach_alternative(email_html, "text/html")
            email.attach(pdf_filename, pdf_content, 'application/pdf')
            
            try:
                if BAUSEN_LOGO_BASE64 and BAUSEN_LOGO_BASE64.startswith('data:image'):
                    header, b64data = BAUSEN_LOGO_BASE64.split(',', 1)
                    img_data = base64.b64decode(b64data)
                    img = MIMEImage(img_data)
                    img.add_header('Content-ID', '<bausen_logo>')
                    img.add_header('Content-Disposition', 'inline; filename="bausen.png"')
                    email.attach(img)
            except Exception:
                pass
            # Adjuntar logo blanco para footer
            try:
                if BAUSEN_LOGO_WHITE_BASE64 and BAUSEN_LOGO_WHITE_BASE64.startswith('data:image'):
                    header_w, b64data_w = BAUSEN_LOGO_WHITE_BASE64.split(',', 1)
                    img_data_w = base64.b64decode(b64data_w)
                    img_w = MIMEImage(img_data_w)
                    img_w.add_header('Content-ID', '<bausen_logo_white>')
                    img_w.add_header('Content-Disposition', 'inline; filename="bausen_white.png"')
                    email.attach(img_w)
            except Exception:
                pass
            
            email.send()
            sent_to.append(recipient_email)
            
            try:
                from apps.notifications.models import EmailLog
                EmailLog.objects.create(
                    recipient=recipient_email,
                    subject=email_subject,
                    body_text=f"Reporte Consolidado: {filter_label}",
                    body_html=email_html,
                    status='sent',
                    sent_at=timezone.now()
                )
            except Exception:
                pass
            
            logger.info(f"✅ Reporte consolidado enviado a {recipient_email}")
            
        except Exception as e:
            failed.append({'email': recipient_email, 'error': str(e)})
            logger.error(f"❌ Error enviando reporte consolidado a {recipient_email}: {e}")
            
            try:
                from apps.notifications.models import EmailLog
                EmailLog.objects.create(
                    recipient=recipient_email,
                    subject=email_subject,
                    body_text='',
                    body_html='',
                    status='failed',
                    error_message=str(e)
                )
            except Exception:
                pass
    
    if sent_to:
        return Response({
            'success': True,
            'message': f'Reporte consolidado enviado exitosamente a {len(sent_to)} destinatario(s)',
            'sent_to': sent_to,
            'failed': failed,
        })
    else:
        return Response({
            'success': False,
            'message': 'No se pudo enviar el reporte a ningún destinatario',
            'failed': failed,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsSupervisorOrAbove])
def send_test_weekly_report(request):
    """
    Envía el reporte semanal de prueba a un email específico.
    POST /api/director/reports/test-weekly-report/
    Body: { "email": "ejemplo@correo.com" }
    """
    try:
        email = request.data.get('email')
        if not email:
            return Response(
                {'error': 'Se requiere el campo "email"'},
                status=status.HTTP_400_BAD_REQUEST
            )

        from apps.notifications.client_notifications import ClientNotificationService
        sent_count = ClientNotificationService.send_weekly_general_report(
            override_recipients=[email]
        )

        return Response({
            'success': True,
            'message': f'Reporte semanal de prueba enviado a {email}',
            'sent_count': sent_count,
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )