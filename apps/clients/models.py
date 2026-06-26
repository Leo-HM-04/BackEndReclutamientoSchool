
from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings
import uuid
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class Client(models.Model):
    company_name = models.CharField(max_length=200, verbose_name='Nombre de la Empresa')
    rfc = models.CharField(max_length=13, unique=True, verbose_name='RFC')
    industry = models.CharField(max_length=100, verbose_name='Industria/Sector')
    website = models.URLField(blank=True, null=True, verbose_name='Sitio Web')
    
    contact_name = models.CharField(max_length=200, verbose_name='Nombre del Contacto')
    contact_email = models.EmailField(verbose_name='Email del Contacto')
    contact_phone = models.CharField(max_length=20, blank=True, default='', verbose_name='Teléfono')
    contact_position = models.CharField(max_length=100, verbose_name='Puesto')
    
    address_street = models.CharField(max_length=200, verbose_name='Calle')
    address_city = models.CharField(max_length=100, verbose_name='Ciudad')
    address_state = models.CharField(max_length=100, verbose_name='Estado')
    address_zip = models.CharField(max_length=10, verbose_name='Código Postal')
    address_country = models.CharField(max_length=100, default='México')
    
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_clients')
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    # Campos para compartir formularios de perfil
    share_token = models.UUIDField(null=True, blank=True, unique=True, verbose_name='Token de compartir')
    share_token_created_at = models.DateTimeField(null=True, blank=True, verbose_name='Creado el token')
    share_token_expires_at = models.DateTimeField(null=True, blank=True, verbose_name='Expira token')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_clients')
    
    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.company_name}"

    def generate_share_token(self, duration_hours=24):
        """Genera un token único para compartir formularios de perfil (compatibilidad antigua).

        Nota: Este método sigue existiendo para compatibilidad, pero la nueva
        implementación recomienda usar `create_shared_link` para mantener un
        historial de links generados.
        """
        token = uuid.uuid4()
        now = timezone.now()
        expires = now + timedelta(hours=duration_hours)
        self.share_token = token
        self.share_token_created_at = now
        self.share_token_expires_at = expires
        self.save(update_fields=['share_token', 'share_token_created_at', 'share_token_expires_at'])
        return self.share_token

    def create_shared_link(self, duration_hours=24, created_by=None):
        """Crea un registro histórico SharedLink y actualiza token activo del cliente."""
        from .models import SharedLink

        token = uuid.uuid4()
        now = timezone.now()
        expires = now + timedelta(hours=duration_hours)

        sl = SharedLink.objects.create(
            token=token,
            client=self,
            expires_at=expires,
            duration_hours=duration_hours,
            created_by=created_by
        )

        self.share_token = token
        self.share_token_created_at = now
        self.share_token_expires_at = expires
        self.save(update_fields=['share_token', 'share_token_created_at', 'share_token_expires_at'])
        return sl

    def revoke_share_token(self):
        """Revoca el token activo del cliente y marca el SharedLink como usado si existe"""
        from .models import SharedLink
        try:
            if self.share_token:
                SharedLink.objects.filter(client=self, token=self.share_token, status='pending').update(status='used', used_at=timezone.now())
        except Exception:
            pass

        self.share_token = None
        self.share_token_created_at = None
        self.share_token_expires_at = None
        self.save(update_fields=['share_token', 'share_token_created_at', 'share_token_expires_at'])

    @property
    def is_share_token_valid(self):
        """Verifica si el token de compartir es válido"""
        if not self.share_token or not self.share_token_expires_at:
            return False
        return timezone.now() <= self.share_token_expires_at


class SharedLink(models.Model):
    """Registro histórico de links compartidos para formularios públicos.

    Mantiene el token, las fechas y el estado (pendiente/usado/expirado) para poder
    mostrar un historial de links generados sin perderlos cuando se revoca el token
    del cliente.
    """
    STATUS_PENDING = 'pending'
    STATUS_USED = 'used'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_USED, 'Usado'),
    ]

    token = models.UUIDField(unique=True, editable=False, default=uuid.uuid4, verbose_name='Token')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='shared_links')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    duration_hours = models.IntegerField(default=24)
    used_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = 'Shared Link'
        verbose_name_plural = 'Shared Links'
        ordering = ['-created_at']

    def __str__(self):
        return f"Link {self.token} - {self.client.company_name}"

    def mark_used(self):
        self.status = self.STATUS_USED
        self.used_at = timezone.now()
        self.save(update_fields=['status', 'used_at'])

    def is_expired(self):
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at

    def human_status(self):
        if self.status == self.STATUS_USED:
            return 'used'
        if self.is_expired():
            return 'expired'
        return 'pending'

    def generate_share_url(self, request=None):
        frontend_url = getattr(settings, 'FRONTEND_URL', '') or ''
        if frontend_url:
            base_url = frontend_url.rstrip('/')
        elif request:
            base_url = request.build_absolute_uri('/')[:-1]
        else:
            base_url = ''
        return f"{base_url}/public/profile-create/{self.token}"

    def generate_share_token_value(self):
        return str(self.token)

    def to_response(self, request=None):
        return {
            'token': self.generate_share_token_value(),
            'share_url': self.generate_share_url(request),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'used_at': self.used_at.isoformat() if self.used_at else None,
            'client': {
                'id': self.client.id,
                'company_name': self.client.company_name
            },
            'status': self.human_status()
        }

    def generate_absolute_url(self):
        return f"/public/profile-create/{self.token}"

    def create_shared_link(self, duration_hours=24, created_by=None):
        """Crea un registro de SharedLink y actualiza el token activo del cliente.

        Esto permite mantener un historial de links y sus estados (pendiente/usado).
        """
        from .models import SharedLink  # Import local to avoid circular imports

        token = uuid.uuid4()
        now = timezone.now()
        expires = now + timedelta(hours=duration_hours)

        sl = SharedLink.objects.create(
            token=token,
            client=self,
            created_at=now,
            expires_at=expires,
            duration_hours=duration_hours,
            created_by=created_by
        )

        # Mantener también un campo activo en el cliente para compatibilidad
        self.share_token = token
        self.share_token_created_at = now
        self.share_token_expires_at = expires
        self.save(update_fields=['share_token', 'share_token_created_at', 'share_token_expires_at'])

        return sl
    
    def revoke_share_token(self):
        """Revoca el token activo del cliente y marca el SharedLink como usado si existe"""
        from .models import SharedLink  # import local to avoid circular imports
        try:
            if self.share_token:
                SharedLink.objects.filter(client=self, token=self.share_token, status='pending').update(status='used', used_at=timezone.now())
        except Exception:
            pass

        self.share_token = None
        self.share_token_created_at = None
        self.share_token_expires_at = None
        self.save(update_fields=['share_token', 'share_token_created_at', 'share_token_expires_at'])
    
    @property
    def is_share_token_valid(self):
        """Verifica si el token de compartir es válido"""
        if not self.share_token or not self.share_token_expires_at:
            return False
        return timezone.now() <= self.share_token_expires_at


class ContactPerson(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=200)
    position = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    is_primary = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Contacto'
        verbose_name_plural = 'Contactos'
        ordering = ['-is_primary', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.client.company_name}"


class ClientContract(models.Model):
    """Modelo para almacenar contratos de clientes"""
    STATUS_CHOICES = [
        ('active', 'Activo'),
        ('expired', 'Expirado'),
        ('cancelled', 'Cancelado'),
        ('draft', 'Borrador'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='contracts')
    title = models.CharField(max_length=255, verbose_name='Título del Contrato')
    description = models.TextField(blank=True, verbose_name='Descripción')
    file = models.FileField(upload_to='contracts/%Y/%m/', verbose_name='Archivo')
    original_filename = models.CharField(max_length=255, verbose_name='Nombre original del archivo')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='Estado')
    start_date = models.DateField(null=True, blank=True, verbose_name='Fecha de inicio')
    end_date = models.DateField(null=True, blank=True, verbose_name='Fecha de fin')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_contracts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Contrato'
        verbose_name_plural = 'Contratos'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.client.company_name}"