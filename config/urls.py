"""
URLs principales del proyecto
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)
from apps.accounts.views import CustomTokenObtainPairView
from apps.profiles.public_views import PublicProfileProgressView, PublicProfileCreateView
from apps.documents.views import PublicDocumentShareLinkView, PublicDocumentValidationView

urlpatterns = [
    # Admin
    path('django-admin/', admin.site.urls),  # ← Cambio aquí
    
    # API Auth
    path('api/auth/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # API Endpoints
    path('api/accounts/', include('apps.accounts.urls')),
    path('api/', include('apps.clients.urls')),
    path('api/profiles/', include('apps.profiles.urls')),
    path('api/candidates/', include('apps.candidates.urls')),
    path('api/evaluations/', include('apps.evaluations.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/documents/', include('apps.documents.urls')),
    path('api/ai-services/', include('apps.ai_services.urls')),
    
    # Public endpoints (no authentication required)
    path('api/public/profile-progress/<str:token>/', PublicProfileProgressView.as_view(), name='public-profile-progress'),
    path('api/public/profile-create/<str:token>/', PublicProfileCreateView.as_view(), name='public-profile-create'),
    path('api/public/documents/validate/', PublicDocumentValidationView.as_view(), name='public-document-validate'),
    path('api/public/documents/<str:token>/', PublicDocumentShareLinkView.as_view(), name='public-document-share'),
    
    # Director endpoints (también accesibles para supervisores).
    # Las dos rutas comparten el mismo módulo de URLs (director_urls.py)
    # pero registramos namespaces distintos para evitar urls.W005.
    path(
        'api/director/',
        include(('apps.accounts.director_urls', 'director'), namespace='director'),
    ),
    path(
        'api/supervisor/',
        include(('apps.accounts.director_urls', 'director'), namespace='supervisor'),
    ),
    
    # Backups endpoints
    path('api/backups/', include('apps.backups.urls')),

    # Data Quality & KDD endpoints
    path('api/data-quality/', include('apps.data_quality.urls')),

    # Reuniones / Seguimiento (Teams) e Entrevistas Bot
    path('api/meetings/', include('apps.meetings.urls')),
    path('api/interviews/', include('apps.interviews.urls')),
]


# Servir archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Personalizar el admin
admin.site.site_header = "Administración - Sistema de Reclutamiento"
admin.site.site_title = "Sistema de Reclutamiento"
admin.site.index_title = "Panel de Control"

