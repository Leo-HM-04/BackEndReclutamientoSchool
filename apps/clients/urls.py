"""
URLs para la app de Clients
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClientViewSet, ContactPersonViewSet, ClientContractViewSet

router = DefaultRouter()
router.register(r'clients', ClientViewSet, basename='client')
router.register(r'contacts', ContactPersonViewSet, basename='contact')
router.register(r'client-contracts', ClientContractViewSet, basename='client-contract')

app_name = 'clients'

urlpatterns = [
    path('', include(router.urls)),
]