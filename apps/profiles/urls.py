"""
URLs para Perfiles de Reclutamiento
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ProfileViewSet,
    ProfileStatusHistoryViewSet,
    ProfileDocumentViewSet,
)
from . import views, public_views

app_name = 'profiles'

# Crear router
router = DefaultRouter()
router.register(r'profiles', views.ProfileViewSet, basename='profile')
router.register(r'history', views.ProfileStatusHistoryViewSet, basename='profile-history')
router.register(r'documents', views.ProfileDocumentViewSet, basename='profile-document')

app_name = 'profiles'

urlpatterns = [
    path('', include(router.urls)),
    # Vista pública sin autenticación
    path('public/<str:token>/', public_views.PublicProfileProgressView.as_view(), name='public-progress'),
]


