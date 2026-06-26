"""URLs del módulo Data Quality. Montado en /api/data-quality/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CleaningScanViewSet,
    ImportJobViewSet,
    KDDRunViewSet,
    data_quality_dashboard,
    import_preview,
    import_run,
    kdd_run,
    mercared_etl_result,
    mercared_etl_run,
    trigger_candidate_scan,
    trigger_client_scan,
)

app_name = 'data_quality'

router = DefaultRouter()
router.register(r'scans', CleaningScanViewSet, basename='scan')
router.register(r'imports', ImportJobViewSet, basename='import')
router.register(r'kdd', KDDRunViewSet, basename='kdd')

urlpatterns = [
    path('dashboard/', data_quality_dashboard, name='dashboard'),
    path('scans/candidates/', trigger_candidate_scan, name='trigger-candidates-scan'),
    path('scans/clients/', trigger_client_scan, name='trigger-clients-scan'),
    path('imports/preview/', import_preview, name='import-preview'),
    path('imports/run/', import_run, name='import-run'),
    path('kdd/run/', kdd_run, name='kdd-run'),
    path('mercared-etl/', mercared_etl_result, name='mercared-etl-result'),
    path('mercared-etl/run/', mercared_etl_run, name='mercared-etl-run'),
    path('', include(router.urls)),
]
