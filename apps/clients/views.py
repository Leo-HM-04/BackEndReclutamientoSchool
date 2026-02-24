"""
Views para la app de Clients
"""
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Client, ContactPerson, ClientContract
from .serializers import (
    ClientSerializer,
    ClientCreateSerializer,
    ContactPersonSerializer,
    ClientContractSerializer
)

# Para calcular progreso de links
from apps.profiles.models import Profile
from apps.accounts.permissions import IsAdminOrDirector


class ClientViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de clientes"""
    
    queryset = Client.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'industry', 'assigned_to']
    search_fields = ['company_name', 'rfc', 'contact_name', 'contact_email']
    ordering_fields = ['company_name', 'created_at']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ClientCreateSerializer
        return ClientSerializer
    
    def get_queryset(self):
        """Filtrar clientes según permisos"""
        user = self.request.user
        queryset = Client.objects.select_related('assigned_to', 'created_by')
        
        # Todos los roles ven todos los clientes (Supervisor solo lectura)
        
        return queryset
    
    def perform_create(self, serializer):
        """Asignar created_by al crear"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def generate_share_link(self, request, pk=None):
        """
        Genera un link para compartir formulario de creación de perfil
        
        POST /api/clients/{id}/generate_share_link/
        Body: { "duration_hours": 24 } (opcional, default 24)
        """
        client = self.get_object()
        duration_hours = request.data.get('duration_hours', 24)
        
        try:
            duration_hours = int(duration_hours)
            if duration_hours < 1 or duration_hours > 720:  # máximo 30 días
                return Response(
                    {'error': 'La duración debe estar entre 1 y 720 horas'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except (ValueError, TypeError):
            return Response(
                {'error': 'Duración inválida'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear un registro histórico de SharedLink y actualizar token activo
        sl = client.create_shared_link(duration_hours=duration_hours, created_by=request.user)
        
        return Response(sl.to_response(request))

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def shared_links(self, request):
        """Retorna lista de links compartidos (clientes con token) y su estado (pending/completed)"""
        # Listar todos los SharedLink asociados a los clientes que el usuario puede ver
        from .models import SharedLink

        client_qs = self.get_queryset()
        links_qs = SharedLink.objects.filter(client__in=client_qs).select_related('client').order_by('-created_at')

        links = [sl.to_response(request) for sl in links_qs]

        return Response(links)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def revoke_shared_link(self, request, pk=None):
        """Revoca / marca como usado un SharedLink específico dado el token.

        POST /api/clients/{id}/revoke_shared_link/ { token: '<uuid>' }
        """
        client = self.get_object()
        token = request.data.get('token') or request.query_params.get('token')
        if not token:
            return Response({'error': 'Se requiere token'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            from .models import SharedLink
            sl = SharedLink.objects.filter(client=client, token=token).first()
            if not sl:
                return Response({'error': 'Link no encontrado'}, status=status.HTTP_404_NOT_FOUND)

            sl.mark_used()
            # Si coincide con token activo del cliente, limpiar también
            if client.share_token and str(client.share_token) == str(token):
                client.revoke_share_token()

            return Response(sl.to_response(request), status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': 'No se pudo revocar el link', 'message': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ContactPersonViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de contactos"""
    
    queryset = ContactPerson.objects.all()
    serializer_class = ContactPersonSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'email', 'position']
    
    def get_queryset(self):
        """Filtrar contactos por cliente si se especifica"""
        queryset = ContactPerson.objects.select_related('client')
        client_id = self.request.query_params.get('client', None)
        
        if client_id:
            queryset = queryset.filter(client_id=client_id)
        
        return queryset


class ClientContractViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de contratos de clientes"""

    queryset = ClientContract.objects.all()
    serializer_class = ClientContractSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['client', 'status']
    search_fields = ['title', 'description', 'client__company_name']
    ordering_fields = ['created_at', 'start_date', 'end_date']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = ClientContract.objects.select_related('client', 'uploaded_by')
        client_id = self.request.query_params.get('client', None)
        if client_id:
            queryset = queryset.filter(client_id=client_id)
        return queryset

    def perform_create(self, serializer):
        file = self.request.FILES.get('file')
        original_filename = file.name if file else ''
        serializer.save(
            uploaded_by=self.request.user,
            original_filename=original_filename
        )