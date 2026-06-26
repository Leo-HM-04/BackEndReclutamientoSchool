"""
Endpoints REST del módulo Data Quality.

Rutas (montadas en /api/data-quality/ — ver config/urls.py):

  • GET    /dashboard/                — métricas resumen para el dashboard
  • POST   /scans/candidates/         — dispara scan de candidatos
  • POST   /scans/clients/            — dispara scan de clientes
  • GET    /scans/                    — lista de scans
  • GET    /scans/<id>/               — detalle de un scan
  • GET    /scans/<id>/issues/        — issues detectados por un scan
  • POST   /imports/preview/          — preview de un archivo (sin importar)
  • POST   /imports/run/              — ejecuta una importación real
  • GET    /imports/                  — lista de import jobs
  • GET    /imports/<id>/             — detalle de un import job
  • POST   /kdd/run/                  — corre un pipeline KDD
  • GET    /kdd/                      — lista de KDD runs
  • GET    /kdd/<id>/                 — detalle de un KDD run

Permisos:
  • lectura: IsAuthenticated
  • escritura (scans, imports, kdd): IsAuthenticated + rol director/admin
"""
from __future__ import annotations

import logging

from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    CleaningScan,
    DataQualityIssue,
    ENTITY_CANDIDATE,
    ENTITY_CLIENT,
    ImportJob,
    KDDRun,
    NULL_STRATEGY_CHOICES,
)
from .serializers import (
    CleaningScanSerializer,
    DataQualityIssueSerializer,
    ImportJobSerializer,
    KDDRunSerializer,
)
from .services import (
    NullStrategy,
    preview_import_file,
    run_import_job,
    run_kdd_pipeline,
    scan_candidates_quality,
    scan_clients_quality,
)

logger = logging.getLogger(__name__)


def _is_director_or_admin(user) -> bool:
    role = getattr(user, 'role', None)
    if role in ('director', 'admin'):
        return True
    return bool(getattr(user, 'is_superuser', False))


# ════════════════════════════════════════════════════════════════════
# Dashboard summary
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def data_quality_dashboard(request):
    """
    Métricas resumen para el frontend.

    Devuelve:
      • último scan por entidad
      • totales históricos (scans, imports, issues abiertos)
      • distribución de issues por severidad
      • últimas N importaciones
      • últimas N corridas KDD
    """
    last_candidate_scan = CleaningScan.objects.filter(
        entity=ENTITY_CANDIDATE
    ).order_by('-started_at').first()
    last_client_scan = CleaningScan.objects.filter(
        entity=ENTITY_CLIENT
    ).order_by('-started_at').first()

    open_issues = DataQualityIssue.objects.filter(resolved=False)
    severity_breakdown = (
        open_issues
        .values('severity')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    type_breakdown = (
        open_issues
        .values('issue_type')
        .annotate(count=Count('id'))
        .order_by('-count')[:10]
    )

    recent_imports = ImportJob.objects.all().order_by('-created_at')[:10]
    recent_kdd = KDDRun.objects.all().order_by('-started_at')[:10]

    return Response({
        'totals': {
            'scans': CleaningScan.objects.count(),
            'imports': ImportJob.objects.count(),
            'kdd_runs': KDDRun.objects.count(),
            'open_issues': open_issues.count(),
        },
        'last_scans': {
            'candidates': CleaningScanSerializer(last_candidate_scan).data if last_candidate_scan else None,
            'clients': CleaningScanSerializer(last_client_scan).data if last_client_scan else None,
        },
        'severity_breakdown': list(severity_breakdown),
        'top_issue_types': list(type_breakdown),
        'recent_imports': ImportJobSerializer(recent_imports, many=True).data,
        'recent_kdd_runs': KDDRunSerializer(recent_kdd, many=True).data,
        'null_strategy_options': [
            {'value': v, 'label': l} for v, l in NULL_STRATEGY_CHOICES
        ],
    })


# ════════════════════════════════════════════════════════════════════
# Scans
# ════════════════════════════════════════════════════════════════════

class CleaningScanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CleaningScan.objects.all()
    serializer_class = CleaningScanSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['get'])
    def issues(self, request, pk=None):
        scan = self.get_object()
        qs = DataQualityIssue.objects.filter(scan=scan)
        severity = request.query_params.get('severity')
        issue_type = request.query_params.get('issue_type')
        if severity:
            qs = qs.filter(severity=severity)
        if issue_type:
            qs = qs.filter(issue_type=issue_type)
        qs = qs.order_by('severity', 'issue_type')[:500]
        return Response(DataQualityIssueSerializer(qs, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def trigger_candidate_scan(request):
    if not _is_director_or_admin(request.user):
        return Response(
            {'detail': 'Sólo director/admin pueden disparar scans.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    summary = scan_candidates_quality(triggered_by=request.user)
    return Response(summary)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def trigger_client_scan(request):
    if not _is_director_or_admin(request.user):
        return Response(
            {'detail': 'Sólo director/admin pueden disparar scans.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    summary = scan_clients_quality(triggered_by=request.user)
    return Response(summary)


# ════════════════════════════════════════════════════════════════════
# Imports
# ════════════════════════════════════════════════════════════════════

class ImportJobViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ImportJob.objects.all().order_by('-created_at')
    serializer_class = ImportJobSerializer
    permission_classes = [IsAuthenticated]


def _detect_format(filename: str, explicit: str | None) -> str:
    if explicit:
        return explicit.lower()
    name = (filename or '').lower()
    if name.endswith('.xlsx'):
        return 'xlsx'
    return 'csv'


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def import_preview(request):
    """
    Sube un archivo (CSV/XLSX) y devuelve preview + auto-mapping sin importar.
    """
    if not _is_director_or_admin(request.user):
        return Response(
            {'detail': 'Sólo director/admin pueden previsualizar imports.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    f = request.FILES.get('file')
    if not f:
        return Response(
            {'detail': 'Falta el archivo (campo "file").'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    fmt = _detect_format(f.name, request.data.get('format'))
    try:
        preview = preview_import_file(f, source_format=fmt)
    except Exception as exc:
        logger.exception('preview_import_file falló')
        return Response(
            {'detail': f'Error leyendo archivo: {exc}'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    preview['filename'] = f.name
    preview['format'] = fmt
    return Response(preview)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def import_run(request):
    """
    Ejecuta la importación real con la configuración recibida.

    Form-data:
      • file: archivo CSV/XLSX
      • format: 'csv' | 'xlsx' (opcional, se detecta por extensión)
      • column_mapping: JSON {columna_origen: campo_destino} (opcional)
      • null_strategy: drop_nulls | keep_and_flag | impute_defaults
      • dedupe_policy: skip | update
    """
    if not _is_director_or_admin(request.user):
        return Response(
            {'detail': 'Sólo director/admin pueden ejecutar imports.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    f = request.FILES.get('file')
    if not f:
        return Response(
            {'detail': 'Falta el archivo (campo "file").'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    import json
    raw_mapping = request.data.get('column_mapping')
    column_mapping: dict = {}
    if raw_mapping:
        if isinstance(raw_mapping, dict):
            column_mapping = raw_mapping
        else:
            try:
                column_mapping = json.loads(raw_mapping)
            except (TypeError, ValueError):
                return Response(
                    {'detail': 'column_mapping debe ser JSON válido.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

    null_strategy = request.data.get('null_strategy') or NullStrategy.KEEP.value
    dedupe_policy = request.data.get('dedupe_policy') or 'skip'
    fmt = _detect_format(f.name, request.data.get('format'))

    try:
        job = run_import_job(
            f,
            source_filename=f.name,
            source_format=fmt,
            column_mapping=column_mapping,
            null_strategy=null_strategy,
            dedupe_policy=dedupe_policy,
            created_by=request.user,
        )
    except Exception as exc:
        logger.exception('run_import_job falló')
        return Response(
            {'detail': f'Error ejecutando import: {exc}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(ImportJobSerializer(job).data)


# ════════════════════════════════════════════════════════════════════
# KDD
# ════════════════════════════════════════════════════════════════════

class KDDRunViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = KDDRun.objects.all().order_by('-started_at')
    serializer_class = KDDRunSerializer
    permission_classes = [IsAuthenticated]


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def kdd_run(request):
    if not _is_director_or_admin(request.user):
        return Response(
            {'detail': 'Sólo director/admin pueden ejecutar pipelines KDD.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    algorithm = request.data.get('algorithm') or 'quality_only'
    null_strategy = request.data.get('null_strategy') or NullStrategy.KEEP.value
    params = request.data.get('params') or {}
    if not isinstance(params, dict):
        params = {}

    run = run_kdd_pipeline(
        algorithm=algorithm,
        null_strategy=null_strategy,
        params=params,
        triggered_by=request.user,
    )
    return Response(KDDRunSerializer(run).data)


# ════════════════════════════════════════════════════════════════════
# ETL MercaRed (ejercicio Sección 3, pasos f-l)
# ════════════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mercared_etl_result(request):
    """Devuelve el último resultado del ETL MercaRed (o available=False si no se ha corrido)."""
    from .services.mercared_etl import load_last_result

    result = load_last_result()
    if result is None:
        return Response({'available': False})
    return Response({'available': True, **result})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mercared_etl_run(request):
    """Dispara el ETL MercaRed (pasos f-l) y devuelve el resultado completo.

    Body opcional: {"engine": "auto" | "spark" | "pandas"}.
    Sólo director/admin. El dataset es pequeño (demo), así que corre síncrono.
    """
    if not _is_director_or_admin(request.user):
        return Response(
            {'detail': 'Sólo director/admin pueden ejecutar el ETL.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    from .services.mercared_etl import run_mercared_etl

    engine = request.data.get('engine') or 'auto'
    if engine not in ('auto', 'spark', 'pandas'):
        engine = 'auto'

    try:
        result = run_mercared_etl(engine=engine)
    except FileNotFoundError as exc:
        return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)
    except RuntimeError as exc:
        return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as exc:  # pragma: no cover
        logger.exception('mercared_etl_run falló')
        return Response(
            {'detail': f'Error ejecutando el ETL: {exc}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response({'available': True, **result})
