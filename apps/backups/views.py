"""
API Views para el sistema de respaldos.
Todos los endpoints requieren autenticacion + rol admin.
"""
import os
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.http import FileResponse
from django.utils import timezone
from django.db.models import Count, Sum, Q

from apps.accounts.permissions import IsAdmin
from .models import BackupLog
from .services import verify_backup, get_disk_usage, BACKUP_DIR
from .tasks import run_backup_task, run_restore_task


# ═══════════════════════════════════════════════════════════════
# LISTAR RESPALDOS
# ═══════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_list(request):
    """
    GET /api/backups/
    Lista respaldos con filtros y paginacion.
    """
    qs = BackupLog.objects.select_related('executed_by').all()

    # Filtros
    backup_type = request.query_params.get('type')
    if backup_type:
        qs = qs.filter(backup_type=backup_type)

    status_filter = request.query_params.get('status')
    if status_filter:
        qs = qs.filter(status=status_filter)

    operation = request.query_params.get('operation')
    if operation:
        qs = qs.filter(operation=operation)

    date_from = request.query_params.get('date_from')
    if date_from:
        qs = qs.filter(started_at__date__gte=date_from)

    date_to = request.query_params.get('date_to')
    if date_to:
        qs = qs.filter(started_at__date__lte=date_to)

    search = request.query_params.get('search')
    if search:
        qs = qs.filter(
            Q(file_name__icontains=search) |
            Q(notes__icontains=search)
        )

    # Paginacion
    page = int(request.query_params.get('page', 1))
    page_size = int(request.query_params.get('page_size', 20))
    total = qs.count()
    offset = (page - 1) * page_size
    backups = qs[offset:offset + page_size]

    data = []
    for bk in backups:
        data.append({
            'id': bk.id,
            'backup_type': bk.backup_type,
            'backup_type_display': bk.get_backup_type_display(),
            'operation': bk.operation,
            'operation_display': bk.get_operation_display(),
            'file_name': bk.file_name,
            'size_bytes': bk.size_bytes,
            'size_display': bk.size_display,
            'hash_sha256': bk.hash_sha256,
            'status': bk.status,
            'status_display': bk.get_status_display(),
            'executed_by': bk.executed_by.get_full_name() if bk.executed_by else None,
            'executed_by_email': bk.executed_by.email if bk.executed_by else None,
            'started_at': bk.started_at.isoformat() if bk.started_at else None,
            'finished_at': bk.finished_at.isoformat() if bk.finished_at else None,
            'duration': bk.duration_display,
            'records_count': bk.records_count,
            'tables_count': bk.tables_count,
            'notes': bk.notes,
            'error_message': bk.error_message,
            'notify_email': bk.notify_email,
        })

    return Response({
        'results': data,
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': (total + page_size - 1) // page_size,
    })


# ═══════════════════════════════════════════════════════════════
# CREAR RESPALDO
# ═══════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_create(request):
    """
    POST /api/backups/
    Crea un nuevo respaldo. Se ejecuta de forma asincrona con Celery.
    """
    backup_type = request.data.get('backup_type', 'full')
    notes = request.data.get('notes', '')
    notify = request.data.get('notify_email', False)

    # Rate limiting: maximo 1 backup cada 2 minutos
    recent = BackupLog.objects.filter(
        operation=BackupLog.BackupOperation.BACKUP,
        status__in=[BackupLog.BackupStatus.STARTED, BackupLog.BackupStatus.IN_PROGRESS],
        started_at__gte=timezone.now() - timezone.timedelta(minutes=2),
    ).exists()

    if recent:
        return Response(
            {'error': 'Ya hay un respaldo en proceso. Espera al menos 2 minutos entre respaldos.'},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    backup = BackupLog.objects.create(
        backup_type=backup_type,
        operation=BackupLog.BackupOperation.BACKUP,
        executed_by=request.user,
        notify_email=notify,
        notes=notes,
    )

    # Lanzar tarea asincrona
    run_backup_task.delay(backup.id)

    return Response({
        'id': backup.id,
        'status': backup.status,
        'message': 'Respaldo iniciado. Se ejecuta en segundo plano.',
    }, status=status.HTTP_201_CREATED)


# ═══════════════════════════════════════════════════════════════
# DETALLE DE RESPALDO
# ═══════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_detail(request, pk):
    """
    GET /api/backups/<pk>/
    Detalle de un respaldo.
    """
    try:
        bk = BackupLog.objects.select_related('executed_by').get(pk=pk)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    return Response({
        'id': bk.id,
        'backup_type': bk.backup_type,
        'backup_type_display': bk.get_backup_type_display(),
        'operation': bk.operation,
        'operation_display': bk.get_operation_display(),
        'file_name': bk.file_name,
        'file_path': bk.file_path,
        'size_bytes': bk.size_bytes,
        'size_display': bk.size_display,
        'hash_sha256': bk.hash_sha256,
        'status': bk.status,
        'status_display': bk.get_status_display(),
        'executed_by': bk.executed_by.get_full_name() if bk.executed_by else None,
        'executed_by_email': bk.executed_by.email if bk.executed_by else None,
        'started_at': bk.started_at.isoformat() if bk.started_at else None,
        'finished_at': bk.finished_at.isoformat() if bk.finished_at else None,
        'duration': bk.duration_display,
        'duration_seconds': bk.duration_seconds,
        'records_count': bk.records_count,
        'tables_count': bk.tables_count,
        'notes': bk.notes,
        'error_message': bk.error_message,
        'notify_email': bk.notify_email,
    })


# ═══════════════════════════════════════════════════════════════
# DESCARGAR ARCHIVO SQL
# ═══════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_download(request, pk):
    """
    GET /api/backups/<pk>/download/
    Descarga el archivo SQL del respaldo.
    """
    try:
        bk = BackupLog.objects.get(pk=pk)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    if not bk.file_path or not os.path.exists(bk.file_path):
        return Response({'error': 'Archivo no disponible'}, status=status.HTTP_404_NOT_FOUND)

    return FileResponse(
        open(bk.file_path, 'rb'),
        as_attachment=True,
        filename=bk.file_name or f'backup_{bk.id}.sql',
        content_type='application/sql',
    )


# ═══════════════════════════════════════════════════════════════
# VERIFICAR INTEGRIDAD
# ═══════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_verify(request, pk):
    """
    POST /api/backups/<pk>/verify/
    Verifica la integridad de un respaldo comparando hashes SHA-256.
    """
    try:
        bk = BackupLog.objects.get(pk=pk)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    result = verify_backup(bk)
    return Response(result)


# ═══════════════════════════════════════════════════════════════
# ELIMINAR RESPALDO
# ═══════════════════════════════════════════════════════════════

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_delete(request, pk):
    """
    DELETE /api/backups/<pk>/
    Elimina un respaldo (archivo + registro).
    """
    try:
        bk = BackupLog.objects.get(pk=pk)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    # Eliminar archivo
    if bk.file_path and os.path.exists(bk.file_path):
        os.remove(bk.file_path)

    bk.delete()
    return Response({'message': 'Respaldo eliminado correctamente'}, status=status.HTTP_200_OK)


# ═══════════════════════════════════════════════════════════════
# RESTAURAR
# ═══════════════════════════════════════════════════════════════

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_restore(request):
    """
    POST /api/backups/restore/
    Restaura la base de datos desde un respaldo.
    Requiere confirmacion explicita.
    """
    backup_id = request.data.get('backup_id')
    confirmation = request.data.get('confirmation', '')

    if confirmation != 'CONFIRMAR':
        return Response(
            {'error': 'Debes escribir "CONFIRMAR" para proceder con la restauracion.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        source = BackupLog.objects.get(pk=backup_id)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo fuente no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    if not source.file_path or not os.path.exists(source.file_path):
        return Response({'error': 'Archivo de respaldo no disponible'}, status=status.HTTP_404_NOT_FOUND)

    # Crear registro de restauracion
    restore_log = BackupLog.objects.create(
        backup_type=source.backup_type,
        operation=BackupLog.BackupOperation.RESTORE,
        executed_by=request.user,
        notify_email=True,
        notes=f'Restauracion desde respaldo #{source.id} ({source.file_name})',
    )

    # Lanzar tarea asincrona
    run_restore_task.delay(source.id, restore_log.id)

    return Response({
        'id': restore_log.id,
        'status': restore_log.status,
        'message': 'Restauracion iniciada en segundo plano.',
    }, status=status.HTTP_202_ACCEPTED)


# ═══════════════════════════════════════════════════════════════
# EXPORTAR A EXCEL
# ═══════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_export_excel(request, pk):
    """
    GET /api/backups/<pk>/export/excel/
    Exporta informacion del respaldo a Excel.
    """
    try:
        bk = BackupLog.objects.select_related('executed_by').get(pk=pk)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    from .export_service import export_backup_to_excel
    file_path = export_backup_to_excel(bk)

    filename = f"respaldo_{bk.id}_export_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    response = FileResponse(
        open(file_path, 'rb'),
        as_attachment=True,
        filename=filename,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    return response


# ═══════════════════════════════════════════════════════════════
# EXPORTAR A PDF
# ═══════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_export_pdf(request, pk):
    """
    GET /api/backups/<pk>/export/pdf/
    Exporta reporte del respaldo a PDF.
    """
    try:
        bk = BackupLog.objects.select_related('executed_by').get(pk=pk)
    except BackupLog.DoesNotExist:
        return Response({'error': 'Respaldo no encontrado'}, status=status.HTTP_404_NOT_FOUND)

    from .export_service import export_backup_to_pdf
    file_path = export_backup_to_pdf(bk)

    filename = f"respaldo_{bk.id}_reporte_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    response = FileResponse(
        open(file_path, 'rb'),
        as_attachment=True,
        filename=filename,
        content_type='application/pdf',
    )
    return response


# ═══════════════════════════════════════════════════════════════
# ESTADISTICAS / RESUMEN
# ═══════════════════════════════════════════════════════════════

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def backup_stats(request):
    """
    GET /api/backups/stats/
    Retorna estadisticas generales del sistema de respaldos.
    """
    backups = BackupLog.objects.filter(operation=BackupLog.BackupOperation.BACKUP)

    by_status = dict(
        backups.values_list('status').annotate(c=Count('id')).values_list('status', 'c')
    )
    by_type = dict(
        backups.values_list('backup_type').annotate(c=Count('id')).values_list('backup_type', 'c')
    )
    total_size = backups.filter(status__in=['success', 'verified']).aggregate(
        total=Sum('size_bytes')
    )['total'] or 0

    last_success = backups.filter(
        status__in=[BackupLog.BackupStatus.SUCCESS, BackupLog.BackupStatus.VERIFIED]
    ).order_by('-started_at').first()

    disk = get_disk_usage()

    return Response({
        'total_backups': backups.count(),
        'by_status': {
            'success': by_status.get('success', 0) + by_status.get('verified', 0),
            'failed': by_status.get('failed', 0),
            'in_progress': by_status.get('in_progress', 0) + by_status.get('started', 0),
        },
        'by_type': {
            'full': by_type.get('full', 0),
            'incremental': by_type.get('incremental', 0),
            'differential': by_type.get('differential', 0),
        },
        'total_size_bytes': total_size,
        'total_size_display': _format_size(total_size),
        'last_success': {
            'id': last_success.id,
            'date': last_success.started_at.isoformat(),
            'size': last_success.size_display,
            'type': last_success.get_backup_type_display(),
            'duration': last_success.duration_display,
        } if last_success else None,
        'disk': {
            'total': _format_size(disk['disk_total']),
            'used': _format_size(disk['disk_used']),
            'free': _format_size(disk['disk_free']),
            'percent': disk['disk_percent'],
            'backups_size': _format_size(disk['backups_size']),
            'backup_dir': disk['backup_dir'],
        },
    })


def _format_size(size_bytes):
    """Formatea tamano en bytes a string legible"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
