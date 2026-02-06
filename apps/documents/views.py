"""
Views para la gestión de Documentos
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.http import FileResponse, HttpResponse
from django.utils import timezone
from django.db.models import Count, Avg, Q
from django_filters.rest_framework import DjangoFilterBackend
import logging

from .models import (
    DocumentTemplate,
    GeneratedDocument,
    DocumentSection,
    DocumentLog
)
from .serializers import (
    DocumentTemplateSerializer,
    DocumentTemplateSummarySerializer,
    GeneratedDocumentSerializer,
    GeneratedDocumentSummarySerializer,
    GenerateDocumentRequestSerializer,
    DocumentSectionSerializer,
    DocumentLogSerializer,
    BulkGenerateDocumentsSerializer,
    DocumentStatsSerializer,
)
from .tasks import generate_document_task, generate_bulk_documents_task
from apps.profiles.models import Profile
from apps.candidates.models import Candidate
from apps.accounts.permissions import IsAdminOrDirector, IsAdminUser

logger = logging.getLogger(__name__)


class DocumentTemplateViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de plantillas de documentos
    
    Endpoints:
    - GET /api/documents/templates/ - Listar plantillas
    - POST /api/documents/templates/ - Crear plantilla
    - GET /api/documents/templates/{id}/ - Detalle de plantilla
    - PUT /api/documents/templates/{id}/ - Actualizar plantilla
    - DELETE /api/documents/templates/{id}/ - Eliminar plantilla
    - POST /api/documents/templates/{id}/set_default/ - Marcar como predeterminada
    - POST /api/documents/templates/{id}/duplicate/ - Duplicar plantilla
    - GET /api/documents/templates/by_type/ - Filtrar por tipo
    """
    queryset = DocumentTemplate.objects.all()
    permission_classes = [IsAuthenticated, IsAdminOrDirector]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['document_type', 'is_active', 'is_default']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at', 'document_type']
    ordering = ['document_type', 'name']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return DocumentTemplateSummarySerializer
        return DocumentTemplateSerializer
    
    def perform_create(self, serializer):
        """Guarda el usuario que creó la plantilla"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def set_default(self, request, pk=None):
        """Marca la plantilla como predeterminada para su tipo"""
        template = self.get_object()
        template.is_default = True
        template.save()
        
        serializer = self.get_serializer(template)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """Duplica una plantilla existente"""
        original = self.get_object()
        
        # Crear copia
        duplicate = DocumentTemplate.objects.create(
            name=f"{original.name} (Copia)",
            description=original.description,
            document_type=original.document_type,
            header_text=original.header_text,
            footer_text=original.footer_text,
            style_config=original.style_config,
            sections=original.sections,
            is_active=True,
            is_default=False,
            created_by=request.user
        )
        
        # Copiar logo si existe
        if original.logo:
            duplicate.logo = original.logo
            duplicate.save()
        
        serializer = self.get_serializer(duplicate)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Filtra plantillas por tipo de documento"""
        doc_type = request.query_params.get('type')
        if not doc_type:
            return Response(
                {"error": "Debe proporcionar el parámetro 'type'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        templates = self.queryset.filter(document_type=doc_type, is_active=True)
        serializer = self.get_serializer(templates, many=True)
        return Response(serializer.data)


class GeneratedDocumentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de documentos generados
    
    Endpoints:
    - GET /api/documents/ - Listar documentos
    - POST /api/documents/ - Generar nuevo documento
    - GET /api/documents/{id}/ - Detalle de documento
    - PUT /api/documents/{id}/ - Actualizar documento
    - DELETE /api/documents/{id}/ - Eliminar documento
    - GET /api/documents/{id}/download/ - Descargar documento
    - POST /api/documents/{id}/regenerate/ - Regenerar documento
    - POST /api/documents/generate/ - Generar documento con datos personalizados
    - POST /api/documents/bulk_generate/ - Generar múltiples documentos
    - GET /api/documents/stats/ - Estadísticas de documentos
    - GET /api/documents/my_documents/ - Documentos del usuario actual
    """
    queryset = GeneratedDocument.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'template', 'profile', 'candidate', 'generated_by']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'title', 'status', 'download_count']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'list' or self.action == 'my_documents':
            return GeneratedDocumentSummarySerializer
        return GeneratedDocumentSerializer
    
    def get_queryset(self):
        """Filtra documentos según el rol del usuario"""
        user = self.request.user
        queryset = GeneratedDocument.objects.all()
        
        # Los supervisores solo ven sus documentos
        if user.role == 'supervisor':
            queryset = queryset.filter(generated_by=user)
        
        return queryset.select_related(
            'template', 'profile', 'candidate', 'generated_by'
        )
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """
        Genera un nuevo documento PDF
        
        Body:
        {
            "title": "Perfil de Reclutamiento",
            "description": "Descripción opcional",
            "template_id": 1,
            "profile_id": 5,
            "async_generation": true
        }
        """
        serializer = GenerateDocumentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Obtener objetos relacionados
        template = None
        if data.get('template_id'):
            template = get_object_or_404(DocumentTemplate, id=data['template_id'])
        
        profile = None
        if data.get('profile_id'):
            profile = get_object_or_404(Profile, id=data['profile_id'])
        
        candidate = None
        if data.get('candidate_id'):
            candidate = get_object_or_404(Candidate, id=data['candidate_id'])
        
        # Crear el documento
        document = GeneratedDocument.objects.create(
            title=data['title'],
            description=data.get('description', ''),
            template=template,
            profile=profile,
            candidate=candidate,
            custom_data=data.get('custom_data', {}),
            status=GeneratedDocument.STATUS_PENDING,
            generated_by=request.user
        )
        
        # Generar el PDF
        if data.get('async_generation', True):
            # Generar de forma asíncrona con Celery
            generate_document_task.delay(document.id)
            message = "El documento se está generando en segundo plano"
        else:
            # Generar de forma síncrona
            from .tasks import generate_document_sync
            generate_document_sync(document.id)
            message = "Documento generado exitosamente"
        
        # Log de la acción
        DocumentLog.objects.create(
            document=document,
            action=DocumentLog.ACTION_GENERATED,
            user=request.user,
            details={'async': data.get('async_generation', True)},
            ip_address=self.get_client_ip(request)
        )
        
        doc_serializer = GeneratedDocumentSerializer(document, context={'request': request})
        return Response({
            'message': message,
            'document': doc_serializer.data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Descarga el documento PDF"""
        document = self.get_object()
        
        if not document.file:
            return Response(
                {"error": "El documento aún no ha sido generado"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if document.status != GeneratedDocument.STATUS_COMPLETED:
            return Response(
                {"error": f"El documento está en estado: {document.get_status_display()}"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Incrementar contador de descargas
        document.increment_download_count()
        
        # Log de descarga
        DocumentLog.objects.create(
            document=document,
            action=DocumentLog.ACTION_DOWNLOADED,
            user=request.user,
            ip_address=self.get_client_ip(request)
        )
        
        # Retornar el archivo
        response = FileResponse(
            document.file.open('rb'),
            content_type='application/pdf'
        )
        response['Content-Disposition'] = f'attachment; filename="{document.title}.pdf"'
        return response
    
    @action(detail=True, methods=['post'])
    def regenerate(self, request, pk=None):
        """Regenera un documento existente creando una nueva versión"""
        document = self.get_object()
        
        # Crear nueva versión
        new_document = document.create_new_version(request.user)
        
        # Generar el PDF asíncronamente
        generate_document_task.delay(new_document.id)
        
        # Log de la acción
        DocumentLog.objects.create(
            document=new_document,
            action=DocumentLog.ACTION_REGENERATED,
            user=request.user,
            details={'original_document_id': document.id},
            ip_address=self.get_client_ip(request)
        )
        
        serializer = GeneratedDocumentSerializer(new_document, context={'request': request})
        return Response({
            'message': 'El documento se está regenerando',
            'document': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def bulk_generate(self, request):
        """
        Genera múltiples documentos de forma masiva
        
        Body:
        {
            "template_id": 1,
            "profile_ids": [1, 2, 3, 4],
            "candidate_ids": [10, 11, 12]
        }
        """
        serializer = BulkGenerateDocumentsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        template = get_object_or_404(DocumentTemplate, id=data['template_id'])
        
        documents_created = []
        
        # Generar documentos para perfiles
        if data.get('profile_ids'):
            for profile_id in data['profile_ids']:
                profile = get_object_or_404(Profile, id=profile_id)
                document = GeneratedDocument.objects.create(
                    title=f"{template.name} - {profile.position_title}",
                    template=template,
                    profile=profile,
                    status=GeneratedDocument.STATUS_PENDING,
                    generated_by=request.user
                )
                documents_created.append(document.id)
        
        # Generar documentos para candidatos
        if data.get('candidate_ids'):
            for candidate_id in data['candidate_ids']:
                candidate = get_object_or_404(Candidate, id=candidate_id)
                document = GeneratedDocument.objects.create(
                    title=f"{template.name} - {candidate.get_full_name()}",
                    template=template,
                    candidate=candidate,
                    status=GeneratedDocument.STATUS_PENDING,
                    generated_by=request.user
                )
                documents_created.append(document.id)
        
        # Generar los PDFs de forma asíncrona
        generate_bulk_documents_task.delay(documents_created)
        
        return Response({
            'message': f'Se están generando {len(documents_created)} documentos',
            'document_ids': documents_created
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Retorna estadísticas de documentos"""
        queryset = self.get_queryset()
        
        # Estadísticas generales
        stats = {
            'total_documents': queryset.count(),
            'by_status': dict(queryset.values_list('status').annotate(count=Count('id'))),
            'by_type': dict(
                queryset.exclude(template=None)
                .values_list('template__document_type')
                .annotate(count=Count('id'))
            ),
            'total_downloads': queryset.aggregate(total=Avg('download_count'))['total'] or 0,
            'average_generation_time': queryset.filter(
                status=GeneratedDocument.STATUS_COMPLETED
            ).aggregate(avg=Avg('generation_time'))['avg'] or 0,
        }
        
        # Documentos recientes
        recent_docs = queryset.order_by('-created_at')[:5]
        stats['recent_documents'] = GeneratedDocumentSummarySerializer(
            recent_docs,
            many=True,
            context={'request': request}
        ).data
        
        serializer = DocumentStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_documents(self, request):
        """Retorna los documentos del usuario actual"""
        documents = self.get_queryset().filter(generated_by=request.user)
        
        page = self.paginate_queryset(documents)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(documents, many=True)
        return Response(serializer.data)
    
    def get_client_ip(self, request):
        """Obtiene la IP del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class DocumentSectionViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de secciones de documentos
    
    Endpoints:
    - GET /api/documents/sections/ - Listar secciones
    - POST /api/documents/sections/ - Crear sección
    - GET /api/documents/sections/{id}/ - Detalle de sección
    - PUT /api/documents/sections/{id}/ - Actualizar sección
    - DELETE /api/documents/sections/{id}/ - Eliminar sección
    """
    queryset = DocumentSection.objects.all()
    serializer_class = DocumentSectionSerializer
    permission_classes = [IsAuthenticated, IsAdminOrDirector]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code', 'description']
    ordering_fields = ['order', 'name']
    ordering = ['order', 'name']


class DocumentLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet de solo lectura para logs de documentos
    
    Endpoints:
    - GET /api/documents/logs/ - Listar logs
    - GET /api/documents/logs/{id}/ - Detalle de log
    """
    queryset = DocumentLog.objects.all()
    serializer_class = DocumentLogSerializer
    permission_classes = [IsAuthenticated, IsAdminOrDirector]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['document', 'action', 'user']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filtra logs según el rol del usuario"""
        user = self.request.user
        queryset = DocumentLog.objects.all()
        
        # Los supervisores solo ven logs de sus documentos
        if user.role == 'supervisor':
            queryset = queryset.filter(document__generated_by=user)
        
        return queryset.select_related('document', 'user')


# =============================================================================
# API de Validación de Documentos con OCR
# =============================================================================
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from .document_validation_service import DocumentValidationService, ValidationStatus
from .document_validation_rules import DOCUMENT_VALIDATION_RULES, VALIDATION_CONFIG


class DocumentValidationView(APIView):
    """
    Endpoint para validar documentos antes de subirlos.
    
    POST /api/documents/validate/
    
    Recibe un archivo y tipo de documento, ejecuta OCR y devuelve:
    - status: approved | warning | rejected_illegible | rejected_wrong_type | error
    - legibility_score: 0-100
    - match_score: 0-100
    - flags_detected: lista de campos/señales detectadas
    - masked_fields: campos sensibles enmascarados
    - user_message: mensaje para mostrar al usuario
    - next_actions: acciones disponibles
    - tips: consejos para mejorar
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request, *args, **kwargs):
        """Valida un documento subido."""
        
        # Validar que se envió archivo
        if 'file' not in request.FILES:
            return Response(
                {"error": "No se envió ningún archivo", "status": "error"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obtener archivo y tipo
        file = request.FILES['file']
        document_type = request.data.get('document_type', '')
        
        if not document_type:
            return Response(
                {"error": "Se requiere document_type", "status": "error"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar tamaño (máximo 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if file.size > max_size:
            return Response(
                {
                    "status": "error",
                    "error": "El archivo excede el tamaño máximo de 10MB",
                    "user_message": {
                        "title": "Archivo muy grande",
                        "subtitle": "El tamaño máximo permitido es 10MB"
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar extensión
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.heic']
        file_ext = '.' + file.name.split('.')[-1].lower() if '.' in file.name else ''
        if file_ext not in allowed_extensions:
            return Response(
                {
                    "status": "error",
                    "error": f"Formato no soportado: {file_ext}",
                    "user_message": {
                        "title": "Formato no válido",
                        "subtitle": "Formatos aceptados: PDF, JPG, PNG, BMP, TIFF"
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Inicializar servicio de validación
            service = DocumentValidationService()
            
            # Leer bytes del archivo
            file_bytes = file.read()
            
            # Ejecutar validación
            result = service.validate_document(
                file_bytes=file_bytes,
                filename=file.name,
                document_type=document_type
            )
            
            # Log (sin guardar texto completo por privacidad)
            logger.info(
                f"Validación de documento: type={document_type}, "
                f"status={result.status.value}, "
                f"legibility={result.legibility_score:.1f}, "
                f"match={result.match_score:.1f}, "
                f"user={request.user.email}"
            )
            
            api_response = result.to_api_response()
            logger.info(f"API Response: {api_response}")
            
            return Response(api_response)
            
        except Exception as e:
            logger.error(f"Error en validación de documento: {e}")
            return Response(
                {
                    "status": "error",
                    "error": str(e),
                    "user_message": {
                        "title": "Error de procesamiento",
                        "subtitle": "Ocurrió un error al procesar el documento. Intenta de nuevo."
                    },
                    "next_actions": ["retry"]
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DocumentValidationRulesView(APIView):
    """
    Endpoint para obtener los tipos de documentos y sus reglas de validación.
    
    GET /api/documents/validation-rules/
    
    Útil para el frontend para mostrar qué documentos requieren validación
    y qué campos se esperan detectar.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        """Retorna la lista de tipos de documentos con sus reglas."""
        
        rules_summary = []
        
        for doc_type, rules in DOCUMENT_VALIDATION_RULES.items():
            rules_summary.append({
                "type": doc_type,
                "label": rules.get("label", doc_type),
                "category": rules.get("category", ""),
                "requires_validation": not rules.get("skip_validation", False),
                "requires_both_sides": rules.get("requires_both_sides", False),
                "phone_required": rules.get("phone_required", False),
                "contact_required": rules.get("contact_required", False),
                "tips": rules.get("tips", []),
            })
        
        return Response({
            "document_types": rules_summary,
            "config": {
                "ocr_enabled": VALIDATION_CONFIG.get("ocr_enabled", True),
                "allow_force_upload": VALIDATION_CONFIG.get("allow_force_upload", True),
                "min_legibility_score": VALIDATION_CONFIG.get("min_legibility_score", 40),
            }
        })


class DocumentValidationConfigView(APIView):
    """
    Endpoint para administradores para actualizar configuración de validación.
    
    GET /api/documents/validation-config/
    PUT /api/documents/validation-config/
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    def get(self, request, *args, **kwargs):
        """Obtiene la configuración actual."""
        return Response(VALIDATION_CONFIG)
    
    def put(self, request, *args, **kwargs):
        """
        Actualiza la configuración (solo en memoria para esta sesión).
        Para cambios permanentes, modificar document_validation_rules.py
        """
        allowed_keys = [
            "min_legibility_score",
            "min_match_score_approved", 
            "min_match_score_warning",
            "ocr_enabled",
            "allow_force_upload"
        ]
        
        updated = {}
        for key in allowed_keys:
            if key in request.data:
                VALIDATION_CONFIG[key] = request.data[key]
                updated[key] = request.data[key]
        
        return Response({
            "message": "Configuración actualizada",
            "updated": updated,
            "current_config": VALIDATION_CONFIG
        })


# ============================================================
# VIEWS PARA DOCUMENT SHARE LINKS
# ============================================================

from .models import DocumentShareLink
from .serializers import (
    DocumentShareLinkSerializer,
    DocumentShareLinkCreateSerializer,
    DocumentShareLinkSummarySerializer,
    PublicDocumentShareLinkSerializer,
    PublicDocumentUploadSerializer,
)
from apps.candidates.models import CandidateDocument
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


class DocumentShareLinkViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de links de documentos compartidos.
    
    Endpoints:
    - GET /api/documents/share-links/ - Listar links
    - POST /api/documents/share-links/ - Crear link
    - GET /api/documents/share-links/{id}/ - Detalle de link
    - DELETE /api/documents/share-links/{id}/ - Eliminar link
    - POST /api/documents/share-links/{id}/revoke/ - Revocar link
    - GET /api/documents/share-links/by_candidate/{candidate_id}/ - Links por candidato
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'candidate']
    search_fields = ['candidate__first_name', 'candidate__last_name', 'candidate__email']
    ordering_fields = ['created_at', 'expires_at', 'status']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filtra por usuario o todos si es admin/director"""
        qs = DocumentShareLink.objects.select_related('candidate', 'created_by')
        
        # Actualizar estados de expiración
        for link in qs.filter(status=DocumentShareLink.STATUS_ACTIVE):
            link.check_and_update_expiration()
        
        user = self.request.user
        if hasattr(user, 'role') and user.role in ['admin', 'director']:
            return qs
        return qs.filter(created_by=user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return DocumentShareLinkCreateSerializer
        if self.action == 'list':
            return DocumentShareLinkSummarySerializer
        return DocumentShareLinkSerializer
    
    def perform_create(self, serializer):
        """Guarda el usuario que creó el link"""
        serializer.save(created_by=self.request.user)
    
    def create(self, request, *args, **kwargs):
        """Sobrescribe create para devolver la representación completa del link"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # Obtener el link completo con todos los campos
        link = serializer.instance
        output_serializer = DocumentShareLinkSerializer(link, context={'request': request})
        
        headers = self.get_success_headers(output_serializer.data)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Revoca un link activo"""
        link = self.get_object()
        if link.status != DocumentShareLink.STATUS_ACTIVE:
            return Response(
                {"error": "Solo se pueden revocar links activos"},
                status=status.HTTP_400_BAD_REQUEST
            )
        link.revoke()
        return Response({
            "message": "Link revocado exitosamente",
            "link": DocumentShareLinkSerializer(link, context={'request': request}).data
        })
    
    @action(detail=False, methods=['get'], url_path='by_candidate/(?P<candidate_id>[^/.]+)')
    def by_candidate(self, request, candidate_id=None):
        """Obtiene todos los links de un candidato específico"""
        links = self.get_queryset().filter(candidate_id=candidate_id)
        serializer = DocumentShareLinkSummarySerializer(links, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Estadísticas de los share links"""
        qs = self.get_queryset()
        return Response({
            "total": qs.count(),
            "active": qs.filter(status=DocumentShareLink.STATUS_ACTIVE).count(),
            "completed": qs.filter(status=DocumentShareLink.STATUS_COMPLETED).count(),
            "expired": qs.filter(status=DocumentShareLink.STATUS_EXPIRED).count(),
            "revoked": qs.filter(status=DocumentShareLink.STATUS_REVOKED).count(),
        })


class PublicDocumentShareLinkView(APIView):
    """
    Vista pública para acceder a un link de documentos (sin autenticación).
    
    GET /api/public/documents/{token}/ - Obtener información del link
    POST /api/public/documents/{token}/ - Subir documento
    """
    permission_classes = [AllowAny]
    
    def get(self, request, token):
        """Obtiene información del link para mostrar al candidato"""
        try:
            link = DocumentShareLink.objects.select_related('candidate').get(token=token)
        except DocumentShareLink.DoesNotExist:
            return Response(
                {"error": "Link no encontrado o inválido"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verificar expiración
        link.check_and_update_expiration()
        
        # Incrementar contador de accesos
        link.increment_access_count()
        
        # Verificar si es usable
        if not link.is_usable:
            status_msg = {
                DocumentShareLink.STATUS_EXPIRED: "Este link ha expirado",
                DocumentShareLink.STATUS_REVOKED: "Este link ha sido revocado",
                DocumentShareLink.STATUS_COMPLETED: "Ya se completó la carga de documentos",
            }
            return Response(
                {
                    "error": status_msg.get(link.status, "Link no disponible"),
                    "status": link.status
                },
                status=status.HTTP_410_GONE
            )
        
        serializer = PublicDocumentShareLinkSerializer(link)
        return Response(serializer.data)
    
    def post(self, request, token):
        """Sube un documento a través del link público"""
        try:
            link = DocumentShareLink.objects.select_related('candidate').get(token=token)
        except DocumentShareLink.DoesNotExist:
            return Response(
                {"error": "Link no encontrado o inválido"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verificar si es usable
        link.check_and_update_expiration()
        if not link.is_usable:
            return Response(
                {"error": "Este link ya no está disponible"},
                status=status.HTTP_410_GONE
            )
        
        # Validar datos
        serializer = PublicDocumentUploadSerializer(
            data=request.data,
            context={'link': link}
        )
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        document_type = serializer.validated_data['document_type']
        file = serializer.validated_data['file']
        
        # Verificar que este tipo de documento no haya sido subido ya
        existing = CandidateDocument.objects.filter(
            candidate=link.candidate,
            document_type=document_type,
            id__in=link.uploaded_documents or []
        ).exists()
        
        if existing:
            return Response(
                {"error": "Este tipo de documento ya fue subido"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear el documento del candidato
        candidate_doc = CandidateDocument.objects.create(
            candidate=link.candidate,
            document_type=document_type,
            file=file,
            original_filename=file.name,
            description=f"Subido vía link público",
            uploaded_by=None,  # Sin usuario ya que es público
        )
        
        # Actualizar el link con el documento subido
        uploaded = link.uploaded_documents or []
        uploaded.append(candidate_doc.id)
        link.uploaded_documents = uploaded
        link.save(update_fields=['uploaded_documents', 'updated_at'])
        
        # Verificar si se completaron todos los documentos
        if len(link.pending_document_types) == 0:
            link.mark_as_completed()
        
        # Obtener label del tipo de documento
        doc_types_dict = dict(CandidateDocument.DOCUMENT_TYPE_CHOICES_FLAT)
        
        return Response({
            "message": "Documento subido exitosamente",
            "document": {
                "id": candidate_doc.id,
                "type": document_type,
                "type_label": doc_types_dict.get(document_type, document_type),
                "filename": file.name,
            },
            "progress": link.progress_percentage,
            "is_complete": link.status == DocumentShareLink.STATUS_COMPLETED,
            "pending_documents": [
                {
                    'type': dt,
                    'label': doc_types_dict.get(dt, dt)
                }
                for dt in link.pending_document_types
            ]
        }, status=status.HTTP_201_CREATED)


class PublicDocumentValidationView(APIView):
    """
    Vista pública para validar documentos sin autenticación.
    
    POST /api/public/documents/validate/
    
    Permite validar documentos antes de subirlos a través de links públicos.
    No requiere autenticación JWT, solo el archivo y tipo de documento.
    """
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request, *args, **kwargs):
        """Valida un documento sin requerir autenticación."""
        
        # Validar que se envió archivo
        if 'file' not in request.FILES:
            return Response(
                {"error": "No se envió ningún archivo", "status": "error"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obtener archivo y tipo
        file = request.FILES['file']
        document_type = request.data.get('document_type', '')
        
        if not document_type:
            return Response(
                {"error": "Se requiere document_type", "status": "error"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar tamaño (máximo 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if file.size > max_size:
            return Response(
                {
                    "status": "error",
                    "error": "El archivo excede el tamaño máximo de 10MB",
                    "user_message": {
                        "title": "Archivo muy grande",
                        "subtitle": "El tamaño máximo permitido es 10MB"
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar extensión
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.heic']
        file_ext = '.' + file.name.split('.')[-1].lower() if '.' in file.name else ''
        if file_ext not in allowed_extensions:
            return Response(
                {
                    "status": "error",
                    "error": f"Formato no soportado: {file_ext}",
                    "user_message": {
                        "title": "Formato no válido",
                        "subtitle": "Formatos aceptados: PDF, JPG, PNG, BMP, TIFF"
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Inicializar servicio de validación
            service = DocumentValidationService()
            
            # Leer bytes del archivo
            file_bytes = file.read()
            
            # Ejecutar validación
            result = service.validate_document(
                file_bytes=file_bytes,
                filename=file.name,
                document_type=document_type
            )
            
            # Log (sin guardar texto completo por privacidad)
            logger.info(
                f"Validación pública de documento: type={document_type}, "
                f"status={result.status.value}, "
                f"legibility={result.legibility_score:.1f}, "
                f"match={result.match_score:.1f}"
            )
            
            api_response = result.to_api_response()
            return Response(api_response)
            
        except Exception as e:
            logger.exception("Error en validación pública de documento")
            return Response(
                {
                    "status": "error",
                    "error": str(e),
                    "user_message": {
                        "title": "Error de procesamiento",
                        "subtitle": "No se pudo analizar el documento"
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )