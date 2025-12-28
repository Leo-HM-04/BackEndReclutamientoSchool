"""
URLs para la app de Clients
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClientViewSet, ContactPersonViewSet

# Router para clientes
client_router = DefaultRouter()
client_router.register(r'', ClientViewSet, basename='client')

# Router para contactos
contact_router = DefaultRouter()
contact_router.register(r'', ContactPersonViewSet, basename='contact')

app_name = 'clients'

urlpatterns = [
    path('', include(client_router.urls)),
    path('contacts/', include(contact_router.urls)),
]