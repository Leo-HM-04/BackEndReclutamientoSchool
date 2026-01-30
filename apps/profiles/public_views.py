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
from .serializers import ProfileCreateUpdateSerializer, ProfileDetailSerializer

import traceback

# Permitir crear perfiles vía enlace público (POST)
from rest_framework import status
from rest_framework.response import Response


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
        try:
            # Obtener perfil por token
            profile = get_object_or_404(
                Profile.objects.select_related('client', 'assigned_to'),
                share_token=token
            )
            
            # Verificar si el token ha expirado
            if profile.share_token_expires_at and profile.share_token_expires_at < timezone.now():
                return Response({
                    'error': 'Link expirado',
                    'message': 'Este enlace ha expirado. Por favor solicita un nuevo enlace.'
                }, status=status.HTTP_410_GONE)
            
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
                    'applied_at': app.applied_at.isoformat() if app.applied_at else None,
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
                    ts = first_application.applied_at.isoformat() if first_application.applied_at else profile.created_at.isoformat()
                    timeline_data.append({
                        'type': 'first_application',
                        'title': 'Primer Candidato Aplicó',
                        'description': f'Recibida la primera aplicación para {profile.position_title}',
                        'timestamp': ts,
                        'status': 'completed',
                        'icon': 'user-plus',
                        'color': 'green',
                    })
            
            if candidates_stats['shortlisted'] > 0:
                first_shortlist = applications.filter(status='shortlisted').order_by('applied_at').first()
                if first_shortlist:
                    ts = first_shortlist.applied_at.isoformat() if first_shortlist.applied_at else None
                    timeline_data.append({
                        'type': 'first_shortlist',
                        'title': 'Candidatos Pre-seleccionados',
                        'description': f'{candidates_stats["shortlisted"]} candidato(s) pasaron a pre-selección',
                        'timestamp': ts,
                        'status': 'completed',
                        'icon': 'star',
                        'color': 'yellow',
                    })
            
            if candidates_stats['interviewed'] > 0:
                first_interview = applications.filter(
                    status__in=['interview_scheduled', 'interviewed']
                ).order_by('interview_date').first()
                if first_interview and first_interview.interview_date:
                    ts = first_interview.interview_date.isoformat() if first_interview.interview_date else None
                    if ts:
                        timeline_data.append({
                            'type': 'interviews_started',
                            'title': 'Entrevistas Iniciadas',
                            'description': f'Proceso de entrevistas en marcha con {candidates_stats["interviewed"]} candidato(s)',
                            'timestamp': ts,
                            'status': 'completed',
                            'icon': 'comments',
                            'color': 'purple',
                        })
            
            if candidates_stats['offered'] > 0 or candidates_stats['accepted'] > 0:
                first_offer = applications.filter(
                    status__in=['offered', 'accepted']
                ).order_by('offer_date').first()
                if first_offer and first_offer.offer_date:
                    ts = first_offer.offer_date.isoformat() if first_offer.offer_date else None
                    if ts:
                        timeline_data.append({
                            'type': 'offers_made',
                            'title': 'Ofertas Extendidas',
                            'description': f'Se extendieron ofertas a {candidates_stats["offered"] + candidates_stats["accepted"]} candidato(s)',
                            'timestamp': ts,
                            'status': 'completed',
                            'icon': 'trophy',
                            'color': 'green',
                        })
            
            # Ordenar timeline por fecha (manejar timestamps nulos)
            timeline_data.sort(key=lambda x: x.get('timestamp') or '')
            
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
        except Exception as e:
            tb = traceback.format_exc()
            print('ERROR in PublicProfileProgressView.get:', str(e))
            print(tb)
            return Response({'message': 'Internal server error', 'error': str(e), 'trace': tb}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PublicProfileCreateView(APIView):
    """
    Vista pública para crear perfiles mediante token de cliente
    
    Esta vista NO requiere autenticación y permite a los clientes
    crear nuevos perfiles de reclutamiento usando un token compartible.
    
    GET /api/public/profile-create/{token}/ - Obtener info del cliente
    POST /api/public/profile-create/{token}/ - Crear nuevo perfil
    """
    permission_classes = [AllowAny]
    
    def get(self, request, token):
        """
        Obtiene información del cliente para mostrar en el formulario
        
        Args:
            token (str): Token único del cliente
            
        Returns:
            Response con información del cliente
        """
        try:
            # Obtener cliente por token
            client = get_object_or_404(
                Client.objects.select_related('assigned_to'),
                share_token=token
            )
            
            # Verificar si el token ha expirado
            if not client.is_share_token_valid:
                return Response({
                    'error': 'Link expirado',
                    'message': 'Este enlace ha expirado. Por favor solicita un nuevo enlace.'
                }, status=status.HTTP_410_GONE)
            
            # Información del cliente para el formulario
            client_data = {
                'id': client.id,
                'company_name': client.company_name,
                'industry': client.industry,
                'contact_name': client.contact_name,
                'contact_email': client.contact_email,
                'rfc': client.rfc,
                'address_city': client.address_city,
                'address_state': client.address_state,
            }
            
            return Response({
                'client': client_data,
                'token_valid': True,
                'expires_at': client.share_token_expires_at.isoformat() if client.share_token_expires_at else None,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': 'Token inválido',
                'message': 'El enlace proporcionado no es válido.'
            }, status=status.HTTP_404_NOT_FOUND)
    
    def post(self, request, token):
        """
        Crea un nuevo perfil asociado al cliente
        
        Args:
            token (str): Token único del cliente
            request.data: Datos del perfil a crear
            
        Returns:
            Response con el perfil creado
        """
        try:
            # Obtener cliente por token
            client = get_object_or_404(
                Client.objects.select_related('assigned_to'),
                share_token=token
            )
            
            # Verificar si el token ha expirado
            if not client.is_share_token_valid:
                return Response({
                    'error': 'Link expirado',
                    'message': 'Este enlace ha expirado. Por favor solicita un nuevo enlace.'
                }, status=status.HTTP_410_GONE)
            
            # Validar datos del perfil
            # Añadir el cliente explícitamente a los datos de entrada antes de validar
            try:
                data = request.data.copy()
            except Exception:
                data = dict(request.data)

            data['client'] = client.id
            serializer = ProfileCreateUpdateSerializer(data=data, context={'request': request})
            if not serializer.is_valid():
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            # Crear perfil asociado al cliente
            profile = serializer.save(
                client=client,
                created_by=client.assigned_to,  # Asignar al usuario asignado al cliente
                status='draft'  # Perfiles creados públicamente empiezan como borrador
            )
            
            # Crear entrada en el historial de estados
            try:
                ProfileStatusHistory.objects.create(
                    profile=profile,
                    from_status=None,
                    to_status='draft',
                    changed_by=client.assigned_to,
                    notes='Perfil creado vía formulario público por cliente'
                )
            except Exception:
                # No bloquear creación si falla el historial
                pass
            
            # Marcar el SharedLink como usado (mantener historial) y revocar el token activo
            try:
                from apps.clients.models import SharedLink
                sl = SharedLink.objects.filter(client=client, token=token).first()
                if sl:
                    sl.mark_used()
            except Exception:
                pass

            # Asegurarse de limpiar el token activo en el cliente
            client.revoke_share_token()

            detail = ProfileDetailSerializer(profile).data
            return Response(detail, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': 'Error al crear perfil',
                'message': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)