"""
Views para Perfiles de Reclutamiento
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count, Q
from datetime import datetime, timedelta
from rest_framework.decorators import action
from apps.accounts.permissions import IsDirectorOrAbove

from .models import Profile, ProfileStatusHistory, ProfileDocument
from .serializers import (
    ProfileListSerializer,
    ProfileDetailSerializer,
    ProfileCreateUpdateSerializer,
    ProfileStatusHistorySerializer,
    ProfileDocumentSerializer,
    ProfileApprovalSerializer,
    ProfileStatusChangeSerializer,
    ProfileStatsSerializer,
)
from apps.accounts.permissions import IsAdmin, IsDirector, IsAdminOrDirector


class ProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de Perfiles de Reclutamiento
    
    Endpoints:
    - GET /api/profiles/ - Listar perfiles
    - POST /api/profiles/ - Crear perfil
    - GET /api/profiles/{id}/ - Detalle de perfil
    - PUT /api/profiles/{id}/ - Actualizar perfil completo
    - PATCH /api/profiles/{id}/ - Actualizar parcial
    - DELETE /api/profiles/{id}/ - Eliminar perfil
    
    Acciones personalizadas:
    - POST /api/profiles/{id}/approve/ - Aprobar/rechazar perfil
    - POST /api/profiles/{id}/change_status/ - Cambiar estado
    - GET /api/profiles/{id}/history/ - Historial de estados
    - GET /api/profiles/{id}/documents/ - Documentos del perfil
    - POST /api/profiles/{id}/upload_document/ - Subir documento
    - GET /api/profiles/stats/ - Estadísticas generales
    - GET /api/profiles/my_profiles/ - Perfiles asignados al usuario
    """
    
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    # Filtros
    filterset_fields = {
        'status': ['exact', 'in'],
        'priority': ['exact', 'in'],
        'service_type': ['exact'],
        'client': ['exact'],
        'assigned_to': ['exact'],
        'client_approved': ['exact'],
        'is_remote': ['exact'],
        'is_hybrid': ['exact'],
        'created_at': ['gte', 'lte'],
        'location_city': ['exact', 'icontains'],
        'location_state': ['exact', 'icontains'],
    }
    
    # Búsqueda
    search_fields = [
        'position_title',
        'position_description',
        'department',
        'location_city',
        'location_state',
        'client__company_name',
    ]
    
    # Ordenamiento
    ordering_fields = [
        'created_at',
        'updated_at',
        'priority',
        'position_title',
        'deadline',
    ]
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Retorna el queryset según el rol del usuario:
        - Admin: Ve todos los perfiles
        - Director: Ve todos los perfiles
        - Supervisor: Solo ve los perfiles asignados a él
        """
        user = self.request.user
        queryset = Profile.objects.select_related(
            'client',
            'assigned_to',
            'created_by'
        ).prefetch_related(
            'status_history',
            'documents'
        )
        
        # Supervisores solo ven sus perfiles asignados
        if user.role == 'supervisor':
            queryset = queryset.filter(assigned_to=user)
        
        return queryset
    
    def get_serializer_class(self):
        """Retorna el serializer según la acción"""
        if self.action == 'list':
            return ProfileListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return ProfileCreateUpdateSerializer
        return ProfileDetailSerializer
    
    def get_permissions(self):
        """Define permisos según la acción"""
        if self.action in ['create', 'destroy']:
            # Solo Admin y Director pueden crear/eliminar
            permission_classes = [IsAuthenticated, IsAdminOrDirector]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Al crear, asigna el usuario creador"""
        serializer.save(created_by=self.request.user)
    
    def perform_update(self, serializer):
        """Al actualizar, verifica cambios de estado"""
        instance = self.get_object()
        old_status = instance.status
        
        # Guarda el perfil
        profile = serializer.save()
        
        # Si cambió el estado, ya se registró en el serializer
        # Aquí podemos agregar notificaciones u otras lógicas
        new_status = profile.status
        if old_status != new_status:
            # TODO: Enviar notificación de cambio de estado
            pass
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def approve(self, request, pk=None):
        """
        Aprobar o rechazar un perfil por el cliente
        
        Body:
        {
            "approved": true/false,
            "feedback": "Comentarios del cliente (opcional si approved=true, requerido si false)"
        }
        """
        profile = self.get_object()
        serializer = ProfileApprovalSerializer(data=request.data)
        
        if serializer.is_valid():
            approved = serializer.validated_data['approved']
            feedback = serializer.validated_data.get('feedback', '')
            
            # Actualizar el perfil
            profile.client_approved = approved
            profile.client_feedback = feedback
            
            if approved:
                profile.status = Profile.STATUS_APPROVED
                profile.client_approval_date = timezone.now()
                message = "Perfil aprobado exitosamente"
            else:
                profile.status = Profile.STATUS_PENDING
                message = "Perfil rechazado. Se requieren cambios"
            
            profile.save()
            
            # Registrar en historial
            ProfileStatusHistory.objects.create(
                profile=profile,
                from_status=Profile.STATUS_PENDING,
                to_status=profile.status,
                changed_by=request.user,
                notes=f"Cliente {'aprobó' if approved else 'rechazó'} el perfil. {feedback}"
            )
            
            # TODO: Enviar notificación al equipo
            
            return Response({
                'message': message,
                'profile': ProfileDetailSerializer(profile, context={'request': request}).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def change_status(self, request, pk=None):
        """
        Cambiar el estado de un perfil
        
        Body:
        {
            "status": "in_progress",
            "notes": "Notas del cambio (opcional)"
        }
        """
        profile = self.get_object()
        serializer = ProfileStatusChangeSerializer(data=request.data)
        
        if serializer.is_valid():
            old_status = profile.status
            new_status = serializer.validated_data['status']
            notes = serializer.validated_data.get('notes', '')
            
            # Actualizar estado
            profile.status = new_status
            
            # Si se completa, registrar fecha
            if new_status == Profile.STATUS_COMPLETED and not profile.completed_at:
                profile.completed_at = timezone.now()
            
            profile.save()
            
            # Registrar en historial
            ProfileStatusHistory.objects.create(
                profile=profile,
                from_status=old_status,
                to_status=new_status,
                changed_by=request.user,
                notes=notes
            )
            
            return Response({
                'message': f'Estado cambiado a {profile.get_status_display()}',
                'profile': ProfileDetailSerializer(profile, context={'request': request}).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Obtener el historial de cambios de estado del perfil"""
        profile = self.get_object()
        history = profile.status_history.all()
        serializer = ProfileStatusHistorySerializer(history, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def documents(self, request, pk=None):
        """Obtener todos los documentos del perfil"""
        profile = self.get_object()
        documents = profile.documents.all()
        serializer = ProfileDocumentSerializer(
            documents,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def upload_document(self, request, pk=None):
        """
        Subir un documento al perfil
        
        Form-data:
        - document_type: Tipo de documento
        - file: Archivo
        - description: Descripción (opcional)
        """
        profile = self.get_object()
        
        serializer = ProfileDocumentSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save(
                profile=profile,
                uploaded_by=request.user
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def auto_recommend(self, request, pk=None):
        """
        Recomendar candidatos automáticamente para un perfil
        
        Proceso optimizado:
        1. Pre-filtra candidatos por criterios básicos (DB)
        2. Calcula score local para ranking inicial
        3. Usa IA solo para los top candidatos pre-filtrados
        4. Retorna los mejores 5 candidatos con análisis
        
        Query params:
        - limit: Número de candidatos a retornar (default: 5, max: 10)
        - use_ai: Si usar IA para análisis detallado (default: true)
        """
        from apps.candidates.models import Candidate, CandidateProfile
        from apps.ai_services.models import CandidateProfileMatching
        from apps.ai_services.services import MatchingService
        from django.db.models import Q, F, Value, IntegerField, Case, When
        from django.db.models.functions import Coalesce
        import time
        
        profile = self.get_object()
        limit = min(int(request.query_params.get('limit', 5)), 10)
        use_ai = request.query_params.get('use_ai', 'true').lower() == 'true'
        
        start_time = time.time()
        
        # Preparar datos del perfil para matching
        profile_data = {
            'position_title': profile.position_title,
            'position_description': profile.position_description or '',
            'required_skills': profile.technical_skills or [],
            'nice_to_have_skills': profile.soft_skills or [],
            'required_experience_years': profile.years_experience or 0,
            'education_level': profile.education_level or '',
            'location_city': profile.location_city or '',
            'location_state': profile.location_state or '',
            'is_remote': profile.is_remote,
            'salary_min': float(profile.salary_min or 0),
            'salary_max': float(profile.salary_max or 0),
            'languages_required': profile.languages or [],
        }
        
        # ============================================
        # PASO 1: Pre-filtrado de candidatos (sin IA)
        # ============================================
        
        # Obtener candidatos que no estén rechazados o retirados
        candidates = Candidate.objects.filter(
            ~Q(status__in=['rejected', 'withdrawn', 'hired'])
        )
        
        # Excluir candidatos que ya están aplicando a este perfil
        existing_applications = CandidateProfile.objects.filter(
            profile=profile
        ).values_list('candidate_id', flat=True)
        
        candidates = candidates.exclude(id__in=existing_applications)
        
        # ============================================
        # PASO 2: Calcular score local (sin IA)
        # ============================================
        
        scored_candidates = []
        required_skills_set = set(s.lower() for s in (profile.technical_skills or []))
        nice_skills_set = set(s.lower() for s in (profile.soft_skills or []))
        
        for candidate in candidates[:100]:  # Limitar a 100 candidatos para pre-filtrado
            score = 0
            
            # Puntos por experiencia
            if candidate.years_of_experience:
                required_exp = profile.years_experience or 0
                if candidate.years_of_experience >= required_exp:
                    score += 25
                elif candidate.years_of_experience >= required_exp * 0.7:
                    score += 15
                elif candidate.years_of_experience >= required_exp * 0.5:
                    score += 10
            
            # Puntos por ubicación
            if profile.is_remote:
                score += 15  # Si es remoto, todos califican
            else:
                if candidate.city and profile.location_city:
                    if candidate.city.lower() == profile.location_city.lower():
                        score += 20
                    elif candidate.state and profile.location_state:
                        if candidate.state.lower() == profile.location_state.lower():
                            score += 10
            
            # Puntos por habilidades
            candidate_skills_set = set(s.lower() for s in (candidate.skills or []))
            
            if required_skills_set:
                matching_required = len(candidate_skills_set & required_skills_set)
                score += (matching_required / len(required_skills_set)) * 30
            
            if nice_skills_set:
                matching_nice = len(candidate_skills_set & nice_skills_set)
                score += (matching_nice / max(len(nice_skills_set), 1)) * 10
            
            # Puntos por educación
            education_levels = {
                'doctorado': 6, 'maestría': 5, 'licenciatura': 4,
                'ingeniería': 4, 'técnico': 3, 'preparatoria': 2, 'secundaria': 1
            }
            candidate_edu = education_levels.get(
                (candidate.education_level or '').lower(), 0
            )
            profile_edu = education_levels.get(
                (profile.education_level or '').lower(), 0
            )
            if candidate_edu >= profile_edu:
                score += 15
            elif candidate_edu >= profile_edu - 1:
                score += 10
            
            scored_candidates.append({
                'candidate': candidate,
                'local_score': round(score, 2)
            })
        
        # Ordenar por score local y tomar los mejores
        scored_candidates.sort(key=lambda x: x['local_score'], reverse=True)
        top_candidates = scored_candidates[:limit * 2]  # Tomar el doble para filtrar con IA
        
        # ============================================
        # PASO 3: Análisis con IA (opcional)
        # ============================================
        
        results = []
        total_tokens_used = 0
        
        if use_ai and top_candidates:
            matching_service = MatchingService()
            
            for item in top_candidates[:limit + 3]:  # Analizar unos pocos más
                candidate = item['candidate']
                
                # Verificar si ya existe un matching calculado recientemente
                existing_matching = CandidateProfileMatching.objects.filter(
                    candidate=candidate,
                    profile=profile,
                    created_at__gte=timezone.now() - timedelta(hours=24)
                ).first()
                
                if existing_matching:
                    # Usar matching existente
                    ai_result = {
                        'overall_score': existing_matching.overall_score,
                        'matching_analysis': existing_matching.matching_analysis,
                        'strengths': existing_matching.strengths or [],
                        'gaps': existing_matching.gaps or [],
                        'recommendations': existing_matching.recommendations or '',
                        'success': True,
                        'cached': True
                    }
                else:
                    # Preparar datos del candidato (versión resumida para ahorrar tokens)
                    candidate_data = {
                        'nombre': f"{candidate.first_name} {candidate.last_name}",
                        'posicion_actual': candidate.current_position or '',
                        'empresa_actual': candidate.current_company or '',
                        'años_experiencia': candidate.years_of_experience or 0,
                        'educacion': candidate.education_level or '',
                        'universidad': candidate.university or '',
                        'habilidades': candidate.skills[:10] if candidate.skills else [],  # Limitar
                        'ubicacion': f"{candidate.city}, {candidate.state}",
                    }
                    
                    # Llamar a IA
                    ai_result = matching_service.calculate_matching(candidate_data, {
                        'titulo': profile.position_title,
                        'descripcion': (profile.position_description or '')[:500],  # Limitar
                        'habilidades_requeridas': (profile.technical_skills or [])[:8],
                        'experiencia_requerida': profile.years_experience or 0,
                        'educacion_requerida': profile.education_level or '',
                        'ubicacion': f"{profile.location_city}, {profile.location_state}" if not profile.is_remote else 'Remoto',
                    })
                    ai_result['cached'] = False
                    
                    # Guardar resultado
                    if ai_result.get('success'):
                        CandidateProfileMatching.objects.update_or_create(
                            candidate=candidate,
                            profile=profile,
                            defaults={
                                'overall_score': ai_result.get('overall_score', 0),
                                'technical_skills_score': ai_result.get('technical_skills_score', 0),
                                'soft_skills_score': ai_result.get('soft_skills_score', 0),
                                'experience_score': ai_result.get('experience_score', 0),
                                'education_score': ai_result.get('education_score', 0),
                                'location_score': ai_result.get('location_score', 0),
                                'salary_score': ai_result.get('salary_score', 0),
                                'matching_analysis': ai_result.get('matching_analysis', ''),
                                'strengths': ai_result.get('strengths', []),
                                'gaps': ai_result.get('gaps', []),
                                'recommendations': ai_result.get('recommendations', ''),
                                'tokens_input': ai_result.get('tokens_input', 0),
                                'tokens_output': ai_result.get('tokens_output', 0),
                                'execution_time': ai_result.get('execution_time', 0),
                            }
                        )
                        total_tokens_used += ai_result.get('tokens_input', 0) + ai_result.get('tokens_output', 0)
                
                results.append({
                    'candidate_id': candidate.id,
                    'candidate_name': f"{candidate.first_name} {candidate.last_name}",
                    'candidate_email': candidate.email,
                    'current_position': candidate.current_position or '',
                    'current_company': candidate.current_company or '',
                    'years_of_experience': candidate.years_of_experience or 0,
                    'education_level': candidate.education_level or '',
                    'city': candidate.city,
                    'state': candidate.state,
                    'skills': candidate.skills[:10] if candidate.skills else [],
                    'local_score': item['local_score'],
                    'ai_score': ai_result.get('overall_score', 0),
                    'analysis': ai_result.get('matching_analysis', ''),
                    'strengths': ai_result.get('strengths', []),
                    'gaps': ai_result.get('gaps', []),
                    'recommendations': ai_result.get('recommendations', ''),
                    'cached': ai_result.get('cached', False),
                })
        else:
            # Sin IA, usar solo score local
            for item in top_candidates[:limit]:
                candidate = item['candidate']
                results.append({
                    'candidate_id': candidate.id,
                    'candidate_name': f"{candidate.first_name} {candidate.last_name}",
                    'candidate_email': candidate.email,
                    'current_position': candidate.current_position or '',
                    'current_company': candidate.current_company or '',
                    'years_of_experience': candidate.years_of_experience or 0,
                    'education_level': candidate.education_level or '',
                    'city': candidate.city,
                    'state': candidate.state,
                    'skills': candidate.skills[:10] if candidate.skills else [],
                    'local_score': item['local_score'],
                    'ai_score': None,
                    'analysis': '',
                    'strengths': [],
                    'gaps': [],
                    'recommendations': '',
                    'cached': False,
                })
        
        # Ordenar por AI score (si existe) o local score
        results.sort(
            key=lambda x: x['ai_score'] if x['ai_score'] is not None else x['local_score'],
            reverse=True
        )
        
        # Limitar al número solicitado
        results = results[:limit]
        
        execution_time = round(time.time() - start_time, 2)
        
        return Response({
            'profile_id': profile.id,
            'profile_title': profile.position_title,
            'candidates_analyzed': len(top_candidates),
            'recommendations': results,
            'total_candidates_in_db': Candidate.objects.count(),
            'tokens_used': total_tokens_used,
            'execution_time_seconds': execution_time,
            'used_ai': use_ai,
        }, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Obtener estadísticas generales de perfiles
        
        Retorna:
        - Total de perfiles
        - Perfiles por estado, prioridad, servicio, modalidad
        - Promedios y métricas
        - Top clientes
        """
        from django.db.models import Avg, Count
        
        queryset = self.get_queryset()
        
        # Total de perfiles
        total_profiles = queryset.count()
        
        # Por estado
        by_status = {}
        for status_code, status_name in Profile.STATUS_CHOICES:
            count = queryset.filter(status=status_code).count()
            by_status[status_code] = {
                'count': count,
                'display': status_name
            }
        
        # Por prioridad
        by_priority = {}
        for priority_code, priority_name in [
            ('low', 'Baja'),
            ('medium', 'Media'),
            ('high', 'Alta'),
            ('urgent', 'Urgente'),
        ]:
            count = queryset.filter(priority=priority_code).count()
            by_priority[priority_code] = {
                'count': count,
                'display': priority_name
            }
        
        # Por tipo de servicio
        by_service_type = {}
        for service_code, service_name in Profile.SERVICE_CHOICES:
            count = queryset.filter(service_type=service_code).count()
            by_service_type[service_code] = {
                'count': count,
                'display': service_name
            }
        
        # ✅ NUEVO: Por modalidad
        by_modality = {
            'Presencial': queryset.filter(is_remote=False, is_hybrid=False).count(),
            'Remoto': queryset.filter(is_remote=True).count(),
            'Híbrido': queryset.filter(is_hybrid=True).count(),
        }
        
        # ✅ NUEVO: Promedio de posiciones por perfil
        avg_positions = queryset.aggregate(
            avg=Avg('number_of_positions')
        )['avg'] or 0
        
        # ✅ NUEVO: Rango salarial promedio
        avg_salary = queryset.aggregate(
            avg_min=Avg('salary_min'),
            avg_max=Avg('salary_max')
        )
        avg_salary_range = {
            'min': avg_salary['avg_min'] or 0,
            'max': avg_salary['avg_max'] or 0,
            'currency': 'MXN'
        }
        
        # Perfiles urgentes
        urgent_profiles = queryset.filter(priority='urgent').count()
        
        # Perfiles aprobados
        approved_profiles = queryset.filter(client_approved=True).count()
        
        # ✅ NUEVO: Más métricas
        pending_approval = queryset.filter(status=Profile.STATUS_PENDING).count()
        active_profiles = queryset.filter(status=Profile.STATUS_IN_PROGRESS).count()
        completed_profiles = queryset.filter(status=Profile.STATUS_COMPLETED).count()
        
        # ✅ NUEVO: Perfiles cerca de deadline (próximos 7 días)
        from datetime import timedelta
        today = timezone.now().date()
        near_deadline_date = today + timedelta(days=7)
        near_deadline = queryset.filter(
            deadline__lte=near_deadline_date,
            deadline__gte=today
        ).exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).count()
        
        # Completados este mes
        now = timezone.now()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        completed_this_month = queryset.filter(
            status=Profile.STATUS_COMPLETED,
            completed_at__gte=start_of_month
        ).count()
        
        # ✅ NUEVO: Top 5 clientes con más perfiles
        top_clients_data = queryset.values(
            'client__id', 'client__company_name'
        ).annotate(
            profile_count=Count('id')
        ).order_by('-profile_count')[:5]
        
        top_clients = [
            {
                'client_id': item['client__id'],
                'client_name': item['client__company_name'],
                'profile_count': item['profile_count']
            }
            for item in top_clients_data
        ]
        
        stats_data = {
            'total_profiles': total_profiles,
            'by_status': by_status,
            'by_priority': by_priority,
            'by_service_type': by_service_type,
            'by_modality': by_modality,
            'avg_positions_per_profile': round(avg_positions, 1),
            'avg_salary_range': avg_salary_range,
            'urgent_profiles': urgent_profiles,
            'approved_profiles': approved_profiles,
            'pending_approval': pending_approval,
            'near_deadline': near_deadline,
            'active_profiles': active_profiles,
            'completed_profiles': completed_profiles,
            'completed_this_month': completed_this_month,
            'top_clients': top_clients,
        }
        
        serializer = ProfileStatsSerializer(stats_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_profiles(self, request):
        """Obtener perfiles asignados al usuario actual"""
        profiles = self.get_queryset().filter(assigned_to=request.user)
        
        page = self.paginate_queryset(profiles)
        if page is not None:
            serializer = ProfileListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = ProfileListSerializer(profiles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsDirectorOrAbove])
    def generate_share_link(self, request, pk=None):
        """Genera o recupera el token de compartir con duración configurable"""
        profile = self.get_object()
        
        # Obtener duración en horas del request (default 24 horas)
        duration_hours = request.data.get('duration_hours', 24)
        try:
            duration_hours = int(duration_hours)
            if duration_hours <= 0:
                duration_hours = 24
        except (ValueError, TypeError):
            duration_hours = 24
        
        # Generar token con expiración
        token = profile.generate_share_token(duration_hours=duration_hours)
        share_url = profile.get_share_url()
        
        return Response({
            'token': token,
            'share_url': share_url,
            'profile_id': profile.id,
            'position_title': profile.position_title,
            'client_name': profile.client.company_name,
            'expires_at': profile.share_token_expires_at.isoformat() if profile.share_token_expires_at else None,
            'duration_hours': duration_hours,
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsDirectorOrAbove])
    def revoke_share_link(self, request, pk=None):
        """Revoca el token actual y genera uno nuevo"""
        profile = self.get_object()
        new_token = profile.revoke_share_token()
        share_url = profile.get_share_url()
        
        return Response({
            'message': 'Token revocado exitosamente',
            'token': new_token,
            'share_url': share_url,
            'profile_id': profile.id,
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def progress_summary(self, request, pk=None):
        """Obtiene un resumen del progreso del perfil"""
        profile = self.get_object()
        
        from apps.candidates.models import CandidateProfile
        applications = CandidateProfile.objects.filter(profile=profile)
        
        status_progress_map = {
            'draft': 5, 'pending': 10, 'approved': 20, 'in_progress': 40,
            'candidates_found': 50, 'in_evaluation': 60, 'in_interview': 75,
            'finalists': 85, 'completed': 100, 'cancelled': 0,
        }
        
        progress_percentage = status_progress_map.get(profile.status, 0)
        
        return Response({
            'profile_id': profile.id,
            'position_title': profile.position_title,
            'client_name': profile.client.company_name,
            'status': profile.status,
            'status_display': profile.get_status_display(),
            'progress_percentage': progress_percentage,
            'total_candidates': applications.count(),
            'shortlisted': applications.filter(status='shortlisted').count(),
            'interviewed': applications.filter(
                status__in=['interviewed', 'interview_scheduled']
            ).count(),
            'offered': applications.filter(status='offered').count(),
            'accepted': applications.filter(status='accepted').count(),
            'has_share_link': bool(profile.share_token),
            'share_url': profile.get_share_url() if profile.share_token else None,
        }, status=status.HTTP_200_OK)


class ProfileStatusHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet de solo lectura para historial de estados
    
    Endpoints:
    - GET /api/profiles/history/ - Listar historial
    - GET /api/profiles/history/{id}/ - Detalle de historial
    """
    queryset = ProfileStatusHistory.objects.select_related(
        'profile',
        'changed_by'
    ).all()
    serializer_class = ProfileStatusHistorySerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    
    filterset_fields = {
        'profile': ['exact'],
        'from_status': ['exact'],
        'to_status': ['exact'],
        'timestamp': ['gte', 'lte'],
    }
    
    ordering_fields = ['timestamp']
    ordering = ['-timestamp']


class ProfileDocumentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de documentos de perfiles
    
    Endpoints:
    - GET /api/profiles/documents/ - Listar documentos
    - POST /api/profiles/documents/ - Subir documento
    - GET /api/profiles/documents/{id}/ - Detalle de documento
    - DELETE /api/profiles/documents/{id}/ - Eliminar documento
    """
    queryset = ProfileDocument.objects.select_related(
        'profile',
        'uploaded_by'
    ).all()
    serializer_class = ProfileDocumentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    
    filterset_fields = {
        'profile': ['exact'],
        'document_type': ['exact'],
        'uploaded_at': ['gte', 'lte'],
    }
    
    ordering_fields = ['uploaded_at']
    ordering = ['-uploaded_at']
    
    def perform_create(self, serializer):
        """Al crear, asigna el usuario que subió el documento"""
        serializer.save(uploaded_by=self.request.user)