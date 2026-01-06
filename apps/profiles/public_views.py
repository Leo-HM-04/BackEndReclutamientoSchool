"""
Vistas públicas para compartir avance de perfiles (sin autenticación)

Este módulo permite a los clientes ver el progreso de su proceso de reclutamiento
sin necesidad de iniciar sesión, usando un token único compartible.
"""
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Count, Q

from .models import Profile, ProfileStatusHistory
from apps.candidates.models import CandidateProfile, CandidateDocument
from apps.clients.models import Client


class PublicProfileProgressView(APIView):
    """
    Vista pública para ver el avance de un perfil mediante token
    
    Esta vista NO requiere autenticación y está diseñada para ser compartida
    con clientes externos que quieren monitorear el progreso de su proceso
    de reclutamiento.
    
    GET /api/public/profile-progress/{token}/
    """
    permission_classes = [AllowAny]
    
    def get(self, request, token):
        """
        Obtiene toda la información del avance de un perfil
        
        Args:
            token (str): Token único del perfil
            
        Returns:
            Response con toda la información del avance del perfil
        """
        # Obtener perfil por token
        profile = get_object_or_404(
            Profile.objects.select_related('client', 'assigned_to'),
            share_token=token
        )
        
        # ============================================
        # 1. INFORMACIÓN BÁSICA DEL PERFIL
        # ============================================
        profile_data = {
            'id': profile.id,
            'position_title': profile.position_title,
            'department': profile.department if profile.department else 'No especificado',
            'location_city': profile.location_city,
            'location_state': profile.location_state,
            'number_of_positions': profile.number_of_positions,
            'status': profile.status,
            'status_display': profile.get_status_display(),
            'priority': profile.priority,
            'priority_display': profile.get_priority_display(),
            'service_type': profile.service_type,
            'service_type_display': profile.get_service_type_display(),
            'created_at': profile.created_at.isoformat(),
            'updated_at': profile.updated_at.isoformat(),
            'deadline': profile.deadline.isoformat() if profile.deadline else None,
        }
        
        # ============================================
        # 2. INFORMACIÓN DEL CLIENTE (LIMITADA)
        # ============================================
        client_data = {
            'company_name': profile.client.company_name,
            'industry': profile.client.industry if profile.client.industry else 'No especificado',
        }
        
        # ============================================
        # 3. TIMELINE DE ESTADOS
        # ============================================
        status_history = ProfileStatusHistory.objects.filter(
            profile=profile
        ).select_related('changed_by').order_by('timestamp')
        
        timeline_data = []
        
        # Evento inicial: Creación del perfil
        timeline_data.append({
            'type': 'profile_created',
            'title': 'Perfil Creado',
            'description': f'Iniciado proceso de reclutamiento para {profile.position_title}',
            'timestamp': profile.created_at.isoformat(),
            'status': 'completed',
            'icon': 'plus-circle',
            'color': 'blue',
        })
        
        # Cambios de estado del perfil
        for change in status_history:
            timeline_data.append({
                'type': 'status_change',
                'title': change.get_to_status_display(),
                'description': change.notes if change.notes else f'Estado actualizado a {change.get_to_status_display()}',
                'timestamp': change.timestamp.isoformat(),
                'status': 'completed',
                'icon': 'exchange-alt',
                'color': 'purple',
            })
        
        # ============================================
        # 4. ESTADÍSTICAS DE CANDIDATOS
        # ============================================
        applications = CandidateProfile.objects.filter(profile=profile)
        
        candidates_stats = {
            'total_applied': applications.count(),
            'in_screening': applications.filter(status='screening').count(),
            'shortlisted': applications.filter(status='shortlisted').count(),
            'interviewed': applications.filter(
                status__in=['interview_scheduled', 'interviewed']
            ).count(),
            'offered': applications.filter(status='offered').count(),
            'accepted': applications.filter(status='accepted').count(),
            'rejected': applications.filter(status='rejected').count(),
        }
        
        # ============================================
        # 5. CANDIDATOS DESTACADOS
        # ============================================
        # Solo mostramos candidatos en proceso activo, no rechazados
        top_candidates = applications.filter(
            status__in=['shortlisted', 'interview_scheduled', 'interviewed', 'offered', 'accepted']
        ).select_related('candidate').order_by('-match_percentage')[:5]
        
        candidates_data = []
        for app in top_candidates:
            candidates_data.append({
                'id': app.id,
                # Por privacidad, no mostramos el nombre completo
                'candidate_name': f'Candidato #{app.id}',
                'status': app.status,
                'status_display': app.get_status_display(),
                'match_percentage': app.match_percentage if app.match_percentage else 0,
                'applied_at': app.applied_at.isoformat(),
            })
        
        # ============================================
        # 6. CANDIDATOS SELECCIONADOS CON DOCUMENTOS
        # ============================================
        selected_candidates = applications.filter(
            status__in=['offered', 'accepted']
        ).select_related('candidate')
        
        selected_data = []
        for app in selected_candidates:
            # Contar documentos asociados al candidato
            docs_count = CandidateDocument.objects.filter(
                candidate=app.candidate
            ).count()
            
            selected_data.append({
                'id': app.id,
                'candidate_name': f'Candidato #{app.id}',
                'status': app.status,
                'status_display': app.get_status_display(),
                'match_percentage': app.match_percentage if app.match_percentage else 0,
                'offer_date': app.offer_date.isoformat() if app.offer_date else None,
                'documents_count': docs_count,
            })
        
        # ============================================
        # 7. CALCULAR PROGRESO GENERAL
        # ============================================
        # Mapa de progreso basado en el estado del perfil
        status_progress_map = {
            'draft': 5,                 # Borrador
            'pending': 10,              # Pendiente de aprobación
            'approved': 20,             # Aprobado
            'in_progress': 40,          # En proceso
            'candidates_found': 50,     # Candidatos encontrados
            'in_evaluation': 60,        # En evaluación
            'in_interview': 75,         # En entrevistas
            'finalists': 85,            # Finalistas seleccionados
            'completed': 100,           # Completado
            'cancelled': 0,             # Cancelado
        }
        
        # Obtener progreso base según estado
        progress_percentage = status_progress_map.get(profile.status, 0)
        
        # Ajustar progreso si hay candidatos aplicando (boost dinámico)
        if profile.status in ['in_progress', 'candidates_found', 'in_evaluation', 'in_interview']:
            if candidates_stats['total_applied'] > 0:
                # Agregar hasta 10% adicional basado en cantidad de candidatos
                candidate_boost = min(10, candidates_stats['total_applied'] * 2)
                progress_percentage = min(progress_percentage + candidate_boost, 95)
        
        # Datos de progreso
        progress_data = {
            'percentage': min(progress_percentage, 100),
            'current_phase': profile.get_status_display(),
            'total_phases': len(status_progress_map),
            'completed_phases': list(status_progress_map.keys()).index(profile.status) if profile.status in status_progress_map else 0,
        }
        
        # ============================================
        # 8. AGREGAR EVENTOS DE CANDIDATOS AL TIMELINE
        # ============================================
        # Agregar hitos importantes de candidatos
        if candidates_stats['total_applied'] > 0:
            first_application = applications.order_by('applied_at').first()
            if first_application:
                timeline_data.append({
                    'type': 'first_application',
                    'title': 'Primer Candidato Aplicó',
                    'description': f'Recibida la primera aplicación para {profile.position_title}',
                    'timestamp': first_application.applied_at.isoformat(),
                    'status': 'completed',
                    'icon': 'user-plus',
                    'color': 'green',
                })
        
        if candidates_stats['shortlisted'] > 0:
            first_shortlist = applications.filter(status='shortlisted').order_by('applied_at').first()
            if first_shortlist:
                timeline_data.append({
                    'type': 'first_shortlist',
                    'title': 'Candidatos Pre-seleccionados',
                    'description': f'{candidates_stats["shortlisted"]} candidato(s) pasaron a pre-selección',
                    'timestamp': first_shortlist.applied_at.isoformat(),
                    'status': 'completed',
                    'icon': 'star',
                    'color': 'yellow',
                })
        
        if candidates_stats['interviewed'] > 0:
            first_interview = applications.filter(
                status__in=['interview_scheduled', 'interviewed']
            ).order_by('interview_date').first()
            if first_interview and first_interview.interview_date:
                timeline_data.append({
                    'type': 'interviews_started',
                    'title': 'Entrevistas Iniciadas',
                    'description': f'Proceso de entrevistas en marcha con {candidates_stats["interviewed"]} candidato(s)',
                    'timestamp': first_interview.interview_date.isoformat(),
                    'status': 'completed',
                    'icon': 'comments',
                    'color': 'purple',
                })
        
        if candidates_stats['offered'] > 0 or candidates_stats['accepted'] > 0:
            first_offer = applications.filter(
                status__in=['offered', 'accepted']
            ).order_by('offer_date').first()
            if first_offer and first_offer.offer_date:
                timeline_data.append({
                    'type': 'offers_made',
                    'title': 'Ofertas Extendidas',
                    'description': f'Se extendieron ofertas a {candidates_stats["offered"] + candidates_stats["accepted"]} candidato(s)',
                    'timestamp': first_offer.offer_date.isoformat(),
                    'status': 'completed',
                    'icon': 'trophy',
                    'color': 'green',
                })
        
        # Ordenar timeline por fecha
        timeline_data.sort(key=lambda x: x['timestamp'])
        
        # ============================================
        # 9. RESPUESTA FINAL
        # ============================================
        return Response({
            'profile': profile_data,
            'client': client_data,
            'timeline': timeline_data,
            'candidates_stats': candidates_stats,
            'top_candidates': candidates_data,
            'selected_candidates': selected_data,
            'progress': progress_data,
            'generated_at': timezone.now().isoformat(),
        }, status=status.HTTP_200_OK)