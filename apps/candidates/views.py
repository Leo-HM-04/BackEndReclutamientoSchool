"""
Views para Candidatos
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count, Q
from django.db import transaction
from datetime import datetime, timedelta
import csv
import io
import os
import tempfile
from django.core.files.storage import default_storage
import os
from django.conf import settings

from .models import (
    Candidate,
    CandidateProfile,
    CandidateDocument,
    CandidateStatusHistory,
    CandidateNote,
    ExternalCandidate,
    ExternalCandidateSearch,
)
from .serializers import (
    CandidateListSerializer,
    CandidateDetailSerializer,
    CandidateCreateUpdateSerializer,
    CandidateProfileSerializer,
    CandidateDocumentSerializer,
    CandidateStatusHistorySerializer,
    CandidateNoteSerializer,
    CandidateStatusChangeSerializer,
    CandidateAssignSerializer,
    BulkCandidateAssignSerializer,
    CandidateStatsSerializer,
    CandidateMatchSerializer,
    BulkCandidateUploadSerializer,
    BulkCVUploadSerializer,
)
from apps.accounts.permissions import IsAdminOrDirector


class CandidateViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de Candidatos
    
    Endpoints:
    - GET /api/candidates/ - Listar candidatos
    - POST /api/candidates/ - Crear candidato
    - GET /api/candidates/{id}/ - Detalle de candidato
    - PUT /api/candidates/{id}/ - Actualizar candidato
    - PATCH /api/candidates/{id}/ - Actualizar parcial
    - DELETE /api/candidates/{id}/ - Eliminar candidato
    
    Acciones personalizadas:
    - POST /api/candidates/{id}/change_status/ - Cambiar estado
    - POST /api/candidates/{id}/assign_to_profile/ - Asignar a perfil
    - GET /api/candidates/{id}/applications/ - Ver aplicaciones
    - GET /api/candidates/{id}/documents/ - Ver documentos
    - POST /api/candidates/{id}/upload_document/ - Subir documento
    - GET /api/candidates/{id}/notes/ - Ver notas
    - POST /api/candidates/{id}/add_note/ - Agregar nota
    - POST /api/candidates/{id}/match_with_profile/ - Matching con perfil
    - GET /api/candidates/stats/ - Estadísticas
    - GET /api/candidates/my_candidates/ - Candidatos asignados
    - POST /api/candidates/bulk_upload/ - Carga masiva CSV
    """
    
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    
    # Filtros
    filterset_fields = {
        'status': ['exact', 'in'],
        'education_level': ['exact', 'icontains'],
        'years_of_experience': ['exact', 'gte', 'lte'],
        'city': ['exact', 'icontains'],
        'state': ['exact', 'icontains'],
        'country': ['exact'],
        'assigned_to': ['exact'],
        'created_at': ['gte', 'lte'],
    }
    
    # Búsqueda
    search_fields = [
        'first_name',
        'last_name',
        'email',
        'phone',
        'current_position',
        'current_company',
        'city',
        'state',
    ]
    
    # Ordenamiento
    ordering_fields = [
        'created_at',
        'updated_at',
        'last_name',
        'first_name',
        'years_of_experience',
    ]
    ordering = ['-created_at']
    
    


    @action(detail=False, methods=['post'])
    def bulk_upload_cvs(self, request):
        """
        Carga masiva de candidatos desde múltiples archivos CV
        
        Este endpoint permite:
        1. Subir múltiples CVs (PDF/DOCX) a la vez
        2. Analizar cada CV con IA automáticamente
        3. Crear candidatos con toda la información extraída
        4. (Opcional) Vincular a un perfil y calcular matching
        
        Body (form-data):
        - files[]: Múltiples archivos CV (máximo 50)
        - profile_id: ID del perfil (opcional)
        
        Proceso:
        1. Valida los archivos
        2. Guarda temporalmente
        3. Procesa con IA en paralelo (Celery)
        4. Crea candidatos automáticamente
        5. Guarda CVs originales
        6. Calcula matching si hay perfil
        
        Returns:
            202 ACCEPTED con task_id para seguimiento
            O 200 OK con resultados si el procesamiento es rápido
        """
        from .tasks import bulk_upload_cvs_task
        from .serializers import BulkCVUploadSerializer
        
        # Validar request
        serializer = BulkCVUploadSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        files = serializer.validated_data['files']
        profile_id = serializer.validated_data.get('profile_id')
        
        # Información inicial
        total_files = len(files)
        
        # Crear directorio temporal para almacenar los CVs
        temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp', f'bulk_upload_{timezone.now().timestamp()}')
        os.makedirs(temp_dir, exist_ok=True)
        cv_files_data = []
        
        try:
            # Guardar archivos temporalmente
            for cv_file in files:
                # Generar nombre único para evitar conflictos
                temp_filename = f"{timezone.now().timestamp()}_{cv_file.name}"
                temp_path = os.path.join(temp_dir, temp_filename)
                
                # Guardar archivo
                with open(temp_path, 'wb+') as destination:
                    for chunk in cv_file.chunks():
                        destination.write(chunk)
                
                cv_files_data.append({
                    'path': temp_path,
                    'filename': cv_file.name
                })
            
            # Decidir si procesar síncrono o asíncrono
            # Si son pocos archivos (≤3), procesar síncronamente
            # Si son muchos, usar Celery para procesamiento asíncrono
            
            if total_files <= 3:
                # Procesamiento síncrono (más rápido para pocos archivos)
                from .tasks import process_single_cv_for_bulk_upload
                
                results = []
                for cv_data in cv_files_data:
                    result = process_single_cv_for_bulk_upload(
                        cv_data['path'],
                        cv_data['filename'],
                        profile_id,
                        request.user.id
                    )
                    results.append(result)
                
                # Procesar resultados
                successful = [r for r in results if r['success']]
                failed = [r for r in results if not r['success']]
                
                return Response({
                    'message': 'Procesamiento completado',
                    'total_processed': len(results),
                    'successful': len(successful),
                    'failed': len(failed),
                    'created': len([r for r in successful if r.get('created', False)]),
                    'updated': len([r for r in successful if not r.get('created', False)]),
                    'results': {
                        'successful': successful,
                        'failed': failed
                    }
                }, status=status.HTTP_200_OK)
            
            else:
                # Procesamiento asíncrono (para muchos archivos)
                task = bulk_upload_cvs_task.delay(
                    cv_files_data,
                    profile_id,
                    request.user.id
                )
                
                return Response({
                    'message': f'Procesamiento iniciado para {total_files} CVs',
                    'task_id': task.id,
                    'total_files': total_files,
                    'status': 'processing',
                    'note': 'Use el task_id para consultar el estado del procesamiento'
                }, status=status.HTTP_202_ACCEPTED)
        
        except Exception as e:
            # Limpiar archivos temporales en caso de error
            import shutil
            try:
                shutil.rmtree(temp_dir)
            except:
                pass
            
            return Response({
                'error': f'Error procesando archivos: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    @action(detail=False, methods=['get'])
    def bulk_upload_status(self, request):
        """
        Consultar el estado de una carga masiva en proceso
        
        Query params:
        - task_id: ID de la tarea Celery
        
        Returns:
            Estado actual del procesamiento
        """
        from celery.result import AsyncResult
        
        task_id = request.query_params.get('task_id')
        
        if not task_id:
            return Response(
                {'error': 'task_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        task_result = AsyncResult(task_id)
        
        if task_result.ready():
            # Tarea completada
            result = task_result.result
            
            if task_result.successful():
                return Response({
                    'status': 'completed',
                    'result': result
                })
            else:
                return Response({
                    'status': 'failed',
                    'error': str(result)
                })
        else:
            # Tarea aún en proceso
            return Response({
                'status': 'processing',
                'state': task_result.state,
                'info': task_result.info
            })

    
    def get_queryset(self):
        """
        Retorna el queryset según el rol del usuario:
        - Admin/Director/Supervisor: Ven todos los candidatos (Supervisor solo lectura)
        """
        user = self.request.user
        queryset = Candidate.objects.select_related(
            'assigned_to',
            'created_by'
        ).prefetch_related(
            'documents',
            'candidate_profiles__profile',
            'status_history',
            'notes'
        )
        
        # Todos los roles ven todos los candidatos
        # La restricción de edición se maneja en get_permissions()
        
        return queryset
    
    def get_serializer_class(self):
        """Retorna el serializer según la acción"""
        if self.action == 'list':
            return CandidateListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return CandidateCreateUpdateSerializer
        return CandidateDetailSerializer
    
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
    
    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        """
        Cambiar el estado de un candidato
        
        Body:
        {
            "status": "qualified",
            "notes": "Notas del cambio (opcional)"
        }
        """
        candidate = self.get_object()
        serializer = CandidateStatusChangeSerializer(data=request.data)
        
        if serializer.is_valid():
            old_status = candidate.status
            new_status = serializer.validated_data['status']
            notes = serializer.validated_data.get('notes', '')
            
            # Actualizar estado
            candidate.status = new_status
            candidate.save()
            
            # Registrar en historial
            CandidateStatusHistory.objects.create(
                candidate=candidate,
                from_status=old_status,
                to_status=new_status,
                changed_by=request.user,
                notes=notes
            )
            
            return Response({
                'message': f'Estado cambiado a {candidate.get_status_display()}',
                'candidate': CandidateDetailSerializer(candidate, context={'request': request}).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def assign_to_profile(self, request, pk=None):
        """
        Asignar candidato a un perfil
        
        Body:
        {
            "profile_id": 1,
            "notes": "Notas de la asignación (opcional)"
        }
        """
        candidate = self.get_object()
        serializer = CandidateAssignSerializer(data=request.data)
        
        if serializer.is_valid():
            profile_id = serializer.validated_data['profile_id']
            notes = serializer.validated_data.get('notes', '')
            
            # Verificar si ya existe la aplicación
            existing = CandidateProfile.objects.filter(
                candidate=candidate,
                profile_id=profile_id
            ).first()
            
            if existing:
                return Response(
                    {'error': 'El candidato ya está asignado a este perfil'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Crear la aplicación
            application = CandidateProfile.objects.create(
                candidate=candidate,
                profile_id=profile_id,
                notes=notes
            )
            
            return Response({
                'message': 'Candidato asignado exitosamente',
                'application': CandidateProfileSerializer(application).data
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def bulk_assign_to_profile(self, request):
        """
        Asignar múltiples candidatos a un perfil.

        Body:
        {
            "candidate_ids": [1,2,3],
            "profile_id": 10,
            "notes": "Aplicación masiva",
            "skip_existing": true
        }
        """
        serializer = BulkCandidateAssignSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        candidate_ids = serializer.validated_data['candidate_ids']
        profile_id = serializer.validated_data['profile_id']
        notes = serializer.validated_data.get('notes', '')
        skip_existing = serializer.validated_data.get('skip_existing', True)

        existing_candidate_ids = set(
            Candidate.objects.filter(id__in=candidate_ids).values_list('id', flat=True)
        )
        missing_candidate_ids = [cid for cid in candidate_ids if cid not in existing_candidate_ids]

        existing_application_ids = set(
            CandidateProfile.objects.filter(
                candidate_id__in=candidate_ids,
                profile_id=profile_id
            ).values_list('candidate_id', flat=True)
        )

        if not skip_existing and existing_application_ids:
            return Response({
                'error': 'Uno o más candidatos ya tienen aplicación para esta vacante',
                'existing_candidate_ids': sorted(existing_application_ids),
            }, status=status.HTTP_400_BAD_REQUEST)

        to_create_ids = [
            cid for cid in candidate_ids
            if cid in existing_candidate_ids and cid not in existing_application_ids
        ]

        created_count = 0
        created_candidate_ids = []

        with transaction.atomic():
            applications_to_create = [
                CandidateProfile(
                    candidate_id=cid,
                    profile_id=profile_id,
                    notes=notes,
                )
                for cid in to_create_ids
            ]
            if applications_to_create:
                created = CandidateProfile.objects.bulk_create(applications_to_create)
                created_count = len(created)
                created_candidate_ids = [app.candidate_id for app in created]

        return Response({
            'message': f'Asignación masiva completada. {created_count} aplicación(es) creada(s).',
            'profile_id': profile_id,
            'requested_candidate_ids': candidate_ids,
            'created_count': created_count,
            'created_candidate_ids': created_candidate_ids,
            'skipped_existing_candidate_ids': sorted(existing_application_ids),
            'missing_candidate_ids': missing_candidate_ids,
        }, status=status.HTTP_201_CREATED if created_count > 0 else status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def applications(self, request, pk=None):
        """Obtener todas las aplicaciones del candidato"""
        candidate = self.get_object()
        applications = candidate.candidate_profiles.all()
        serializer = CandidateProfileSerializer(applications, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def documents(self, request, pk=None):
        """Obtener todos los documentos del candidato"""
        candidate = self.get_object()
        documents = candidate.documents.all()
        serializer = CandidateDocumentSerializer(
            documents,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def upload_document(self, request, pk=None):
        """
        Subir un documento al candidato
        
        Form-data:
        - document_type: Tipo de documento
        - file: Archivo
        - description: Descripción (opcional)
        """
        candidate = self.get_object()
        
        serializer = CandidateDocumentSerializer(
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            # Guardar nombre original del archivo
            file_obj = request.FILES.get('file')
            original_filename = file_obj.name if file_obj else ''
            
            serializer.save(
                candidate=candidate,
                uploaded_by=request.user,
                original_filename=original_filename
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def notes(self, request, pk=None):
        """Obtener todas las notas del candidato"""
        candidate = self.get_object()
        notes = candidate.notes.all()
        serializer = CandidateNoteSerializer(notes, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """
        Agregar una nota al candidato
        
        Body:
        {
            "note": "Texto de la nota",
            "is_important": false
        }
        """
        candidate = self.get_object()
        serializer = CandidateNoteSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save(
                candidate=candidate,
                created_by=request.user
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def match_with_profile(self, request, pk=None):
        """
        Calcular matching de candidato con un perfil usando IA
        
        Body:
        {
            "profile_id": 1
        }
        
        TODO: Integrar con Claude API para análisis
        """
        candidate = self.get_object()
        serializer = CandidateMatchSerializer(data=request.data)
        
        if serializer.is_valid():
            profile_id = serializer.validated_data['profile_id']
            
            # TODO: Aquí iría la lógica de matching con IA
            # Por ahora retornamos un placeholder
            match_score = 75  # Placeholder
            
            return Response({
                'candidate_id': candidate.id,
                'profile_id': profile_id,
                'match_score': match_score,
                'message': 'Matching calculado (placeholder - integrar con IA)'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Obtener estadísticas generales de candidatos
        """
        queryset = self.get_queryset()
        
        # Total de candidatos
        total_candidates = queryset.count()
        
        # Por estado
        by_status = {}
        for status_code, status_name in Candidate.STATUS_CHOICES:
            count = queryset.filter(status=status_code).count()
            by_status[status_code] = {
                'count': count,
                'display': status_name
            }
        
        # Por experiencia
        by_experience = {
            '0-2': queryset.filter(years_of_experience__lt=3).count(),
            '3-5': queryset.filter(years_of_experience__gte=3, years_of_experience__lte=5).count(),
            '6-10': queryset.filter(years_of_experience__gte=6, years_of_experience__lte=10).count(),
            '10+': queryset.filter(years_of_experience__gt=10).count(),
        }
        
        # Aplicaciones activas
        active_applications = CandidateProfile.objects.filter(
            candidate__in=queryset
        ).exclude(
            status__in=['rejected', 'withdrawn']
        ).count()
        
        # Nuevos este mes
        now = timezone.now()
        start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        new_this_month = queryset.filter(created_at__gte=start_of_month).count()
        
        # Contratados este mes
        hired_this_month = queryset.filter(
            status=Candidate.STATUS_HIRED,
            updated_at__gte=start_of_month
        ).count()
        
        stats_data = {
            'total_candidates': total_candidates,
            'by_status': by_status,
            'by_experience': by_experience,
            'active_applications': active_applications,
            'new_this_month': new_this_month,
            'hired_this_month': hired_this_month,
        }
        
        serializer = CandidateStatsSerializer(stats_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_candidates(self, request):
        """Obtener candidatos asignados al usuario actual"""
        candidates = self.get_queryset().filter(assigned_to=request.user)
        
        page = self.paginate_queryset(candidates)
        if page is not None:
            serializer = CandidateListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = CandidateListSerializer(candidates, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def bulk_upload(self, request):
        """
        Carga masiva de candidatos desde archivo CSV
        
        Form-data:
        - file: Archivo CSV
        
        Formato CSV esperado:
        first_name,last_name,email,phone,city,state,current_position,years_of_experience,education_level
        """
        serializer = BulkCandidateUploadSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        from apps.data_quality.services.cleaning import (
            clean_text, normalize_email, normalize_phone, safe_int,
        )
        from apps.data_quality.services.validation import is_valid_email

        csv_file = request.FILES['file']
        # utf-8-sig + errors='replace' para tolerar BOM de Excel y bytes rotos.
        decoded_file = csv_file.read().decode('utf-8-sig', errors='replace')
        io_string = io.StringIO(decoded_file)
        reader = csv.DictReader(io_string)

        created_count = 0
        skipped_count = 0
        errors = []

        # Correos ya existentes en BD (normalizados) y correos vistos durante
        # este archivo, para distinguir el origen del duplicado.
        existing_emails = {
            (e or '').strip().lower()
            for e in Candidate.objects.values_list('email', flat=True)
        }
        seen_in_file = set()

        for row_num, row in enumerate(reader, start=2):
            try:
                # --- Limpieza y normalización de campos ---
                first_name = clean_text(row.get('first_name'))
                last_name = clean_text(row.get('last_name'))
                email = normalize_email(row.get('email'))

                # --- Validación de requeridos y formato ---
                if not first_name or not last_name or not email:
                    errors.append(
                        f"Fila {row_num}: faltan campos requeridos "
                        f"(first_name, last_name y email son obligatorios)."
                    )
                    continue
                if not is_valid_email(email):
                    errors.append(
                        f"Fila {row_num}: el correo «{email}» no tiene un formato válido."
                    )
                    continue

                # --- Detección de duplicados (case-insensitive) ---
                if email in existing_emails:
                    skipped_count += 1
                    errors.append(
                        f"Fila {row_num}: el correo «{email}» ya existe en el "
                        f"sistema; registro omitido para evitar duplicados."
                    )
                    continue
                if email in seen_in_file:
                    skipped_count += 1
                    errors.append(
                        f"Fila {row_num}: el correo «{email}» está duplicado "
                        f"dentro del archivo; sólo se registra la primera aparición."
                    )
                    continue

                # Crear candidato
                Candidate.objects.create(
                    first_name=first_name,
                    last_name=last_name,
                    email=email,
                    phone=normalize_phone(row.get('phone', '')),
                    city=clean_text(row.get('city', '')),
                    state=clean_text(row.get('state', '')),
                    current_position=clean_text(row.get('current_position', '')),
                    years_of_experience=safe_int(row.get('years_of_experience', 0)),
                    education_level=clean_text(row.get('education_level', '')),
                    created_by=request.user
                )
                seen_in_file.add(email)
                created_count += 1

            except Exception as e:
                errors.append(f"Fila {row_num}: {str(e)}")

        return Response({
            'message': (
                f'{created_count} candidatos creados, '
                f'{skipped_count} omitidos por duplicado, '
                f'{len(errors)} fila(s) con avisos.'
            ),
            'created': created_count,
            'skipped': skipped_count,
            'errors': errors
        })


class CandidateProfileViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de aplicaciones de candidatos a perfiles
    """
    queryset = CandidateProfile.objects.select_related(
        'candidate',
        'profile'
    ).all()
    serializer_class = CandidateProfileSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    
    filterset_fields = {
        'candidate': ['exact'],
        'profile': ['exact'],
        'status': ['exact', 'in'],
        'applied_at': ['gte', 'lte'],
    }
    
    ordering_fields = ['applied_at', 'match_percentage', 'overall_rating']
    ordering = ['-applied_at']


class CandidateDocumentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de documentos de candidatos
    """
    queryset = CandidateDocument.objects.select_related(
        'candidate',
        'uploaded_by'
    ).all()
    serializer_class = CandidateDocumentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    
    filterset_fields = {
        'candidate': ['exact'],
        'document_type': ['exact'],
        'uploaded_at': ['gte', 'lte'],
    }
    
    ordering_fields = ['uploaded_at']
    ordering = ['-uploaded_at']
    
    def perform_create(self, serializer):
        """Al crear, asigna el usuario que subió y el nombre original"""
        file_obj = self.request.FILES.get('file')
        original_filename = file_obj.name if file_obj else ''
        serializer.save(
            uploaded_by=self.request.user,
            original_filename=original_filename
        )


class CandidateNoteViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de notas de candidatos
    """
    queryset = CandidateNote.objects.select_related(
        'candidate',
        'created_by'
    ).all()
    serializer_class = CandidateNoteSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    
    filterset_fields = {
        'candidate': ['exact'],
        'is_important': ['exact'],
        'created_at': ['gte', 'lte'],
    }
    
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        """Al crear, asigna el usuario que creó la nota"""
        serializer.save(created_by=self.request.user)


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO: TALENTO EXTERNO (People Data Labs)
# ══════════════════════════════════════════════════════════════════════════════

class ExternalCandidateSearchViewSet(viewsets.ViewSet):
    """
    Endpoints para búsqueda de talento externo via PDL.

    POST /api/candidates/external-search/           → inicia búsqueda para un profile_id
    GET  /api/candidates/external-search/{id}/      → estado de una búsqueda
    GET  /api/candidates/external-search/list/      → historial de búsquedas
    """
    permission_classes = [IsAuthenticated]

    def create(self, request):
        """Inicia una nueva búsqueda PDL para el perfil indicado."""
        from .tasks import search_pdl_candidates
        from apps.profiles.models import Profile

        profile_id = request.data.get('profile_id')
        if not profile_id:
            return Response({'error': 'Se requiere profile_id'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            profile = Profile.objects.get(pk=profile_id)
        except Profile.DoesNotExist:
            return Response({'error': 'Perfil no encontrado'}, status=status.HTTP_404_NOT_FOUND)

        if not getattr(settings, 'PDL_API_KEY', ''):
            return Response(
                {'error': 'PDL_API_KEY no configurada. Agrega tu API key al archivo .env del backend.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        search = ExternalCandidateSearch.objects.create(
            profile=profile,
            requested_by=request.user,
        )

        try:
            task = search_pdl_candidates.delay(search.pk)
            search.task_id = task.id
            search.save(update_fields=['task_id'])
            task_id = task.id
        except Exception:
            # Celery no disponible — ejecutar síncronamente
            search_pdl_candidates(search.pk)
            search.refresh_from_db()
            task_id = ''

        return Response({
            'search_id': search.pk,
            'task_id': task_id,
            'status': search.status,
            'profile_id': profile.pk,
            'profile_title': profile.position_title,
        }, status=status.HTTP_202_ACCEPTED)

    def retrieve(self, request, pk=None):
        """Devuelve el estado y resultados de una búsqueda."""
        try:
            search = ExternalCandidateSearch.objects.select_related('profile', 'requested_by').get(pk=pk)
        except ExternalCandidateSearch.DoesNotExist:
            return Response({'error': 'Búsqueda no encontrada'}, status=status.HTTP_404_NOT_FOUND)

        candidates = ExternalCandidate.objects.filter(profile=search.profile).order_by('-match_score', '-found_at')
        candidates_data = [
            {
                'id': c.pk,
                'full_name': c.full_name,
                'job_title': c.job_title,
                'company': c.company,
                'industry': c.industry,
                'city': c.city,
                'state': c.state,
                'country': c.country,
                'skills': c.skills,
                'work_history': c.work_history,
                'education': c.education,
                'linkedin_url': c.linkedin_url,
                'match_score': c.match_score,
                'status': c.status,
                'found_at': c.found_at,
            }
            for c in candidates
        ]

        return Response({
            'search_id': search.pk,
            'status': search.status,
            'results_count': search.results_count,
            'credits_used': search.credits_used,
            'error_message': search.error_message,
            'created_at': search.created_at,
            'completed_at': search.completed_at,
            'profile_id': search.profile.pk,
            'profile_title': search.profile.position_title,
            'candidates': candidates_data,
        })

    @action(detail=False, methods=['get'], url_path='list')
    def list_searches(self, request):
        """Lista historial de búsquedas, filtrable por profile_id."""
        qs = ExternalCandidateSearch.objects.select_related('profile', 'requested_by').order_by('-created_at')
        profile_id = request.query_params.get('profile_id')
        if profile_id:
            qs = qs.filter(profile_id=profile_id)
        data = [
            {
                'id': s.pk,
                'profile_id': s.profile.pk,
                'profile_title': s.profile.position_title,
                'status': s.status,
                'results_count': s.results_count,
                'credits_used': s.credits_used,
                'created_at': s.created_at,
                'completed_at': s.completed_at,
            }
            for s in qs[:50]
        ]
        return Response(data)


class ExternalCandidateViewSet(viewsets.ViewSet):
    """
    Endpoints para gestionar candidatos externos encontrados.

    GET   /api/candidates/external/             → lista por profile_id
    PATCH /api/candidates/external/{id}/        → actualizar estado / notas
    POST  /api/candidates/external/{id}/import/ → importar como candidato interno
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        profile_id = request.query_params.get('profile_id')
        qs = ExternalCandidate.objects.order_by('-match_score', '-found_at')
        if profile_id:
            qs = qs.filter(profile_id=profile_id)
        data = [
            {
                'id': c.pk,
                'full_name': c.full_name,
                'first_name': c.first_name,
                'last_name': c.last_name,
                'job_title': c.job_title,
                'company': c.company,
                'industry': c.industry,
                'city': c.city,
                'state': c.state,
                'country': c.country,
                'skills': c.skills,
                'work_history': c.work_history,
                'education': c.education,
                'linkedin_url': c.linkedin_url,
                'match_score': c.match_score,
                'status': c.status,
                'notes': c.notes,
                'source': c.source,
                'found_at': c.found_at,
                'imported_candidate_id': c.imported_candidate_id,
                'profile_id': c.profile_id,
            }
            for c in qs
        ]
        return Response(data)

    def partial_update(self, request, pk=None):
        """Actualiza estado y/o notas de un candidato externo."""
        try:
            candidate = ExternalCandidate.objects.get(pk=pk)
        except ExternalCandidate.DoesNotExist:
            return Response({'error': 'No encontrado'}, status=status.HTTP_404_NOT_FOUND)

        allowed_fields = {'status', 'notes'}
        update_fields = []
        for field in allowed_fields:
            if field in request.data:
                setattr(candidate, field, request.data[field])
                update_fields.append(field)
        if update_fields:
            candidate.save(update_fields=update_fields)

        return Response({'id': candidate.pk, 'status': candidate.status, 'notes': candidate.notes})

    @action(detail=True, methods=['post'], url_path='import')
    def import_candidate(self, request, pk=None):
        """Crea un candidato interno a partir del candidato externo."""
        try:
            ext = ExternalCandidate.objects.select_related('profile').get(pk=pk)
        except ExternalCandidate.DoesNotExist:
            return Response({'error': 'No encontrado'}, status=status.HTTP_404_NOT_FOUND)

        if ext.imported_candidate:
            return Response(
                {'error': 'Este candidato ya fue importado', 'candidate_id': ext.imported_candidate.pk},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            # Email único: si no hay email real, generamos uno placeholder
            email = ext.email or f"ext_{ext.external_id or ext.pk}@externo.noemail"

            if Candidate.objects.filter(email=email).exists():
                internal = Candidate.objects.get(email=email)
            else:
                internal = Candidate.objects.create(
                    first_name=ext.first_name or ext.full_name.split()[0],
                    last_name=ext.last_name or (' '.join(ext.full_name.split()[1:]) or ''),
                    email=email,
                    city=ext.city or 'Sin especificar',
                    state=ext.state or 'Sin especificar',
                    country=ext.country or 'México',
                    linkedin_url=ext.linkedin_url,
                    current_position=ext.job_title,
                    current_company=ext.company,
                    status=Candidate.STATUS_NEW,
                    created_by=request.user,
                    internal_notes=f"Importado desde {ext.get_source_display()} el {timezone.now().strftime('%Y-%m-%d')}",
                )

            ext.status = ExternalCandidate.STATUS_IMPORTED
            ext.imported_candidate = internal
            ext.save(update_fields=['status', 'imported_candidate'])

        return Response({'candidate_id': internal.pk, 'message': 'Candidato importado exitosamente'}, status=status.HTTP_201_CREATED)