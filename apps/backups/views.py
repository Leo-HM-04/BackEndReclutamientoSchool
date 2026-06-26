"""
API Views para el sistema de respaldos.
Todos los endpoints requieren autenticacion + rol admin.
"""
import os
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.http import FileResponse
from django.utils import timezone
from django.db.models import Count, Sum, Q

from apps.accounts.permissions import IsAdmin
from .models import BackupLog
import zipfile
from .services import create_backup, restore_backup, verify_backup, get_disk_usage, BACKUP_DIR, BACKUPS_COLLECTION, _get_db_config, _get_mongo_client, _compute_sha256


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
    POST /api/backups/create/
    Crea un nuevo respaldo. Se ejecuta de forma sincrona.
    """
    backup_type = request.data.get('backup_type', 'full')
    notes = request.data.get('notes', '')
    notify = request.data.get('notify_email', False)

    # Auto-cancelar tareas atascadas (> 10 minutos sin terminar)
    BackupLog.objects.filter(
        operation=BackupLog.BackupOperation.BACKUP,
        status__in=[BackupLog.BackupStatus.STARTED, BackupLog.BackupStatus.IN_PROGRESS],
        started_at__lt=timezone.now() - timezone.timedelta(minutes=10),
    ).update(
        status=BackupLog.BackupStatus.FAILED,
        error_message='Cancelado automáticamente por timeout.',
        finished_at=timezone.now(),
    )

    # Rate limiting: máximo 1 backup cada 2 minutos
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

    # Ejecutar de forma sincrona (no requiere Celery)
    backup = create_backup(backup)

    return Response({
        'id': backup.id,
        'status': backup.status,
        'file_name': backup.file_name,
        'size_display': backup.size_display,
        'records_count': backup.records_count,
        'tables_count': backup.tables_count,
        'message': 'Respaldo completado.' if backup.status == BackupLog.BackupStatus.SUCCESS else backup.error_message,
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
        filename=bk.file_name or f'backup_{bk.id}.zip',
        content_type='application/zip',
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

    # Eliminar archivo o directorio
    if bk.file_path and os.path.exists(bk.file_path):
        if os.path.isdir(bk.file_path):
            import shutil
            shutil.rmtree(bk.file_path)
        else:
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

    # Ejecutar de forma sincrona (no requiere Celery)
    restore_log = restore_backup(source, restore_log)

    return Response({
        'id': restore_log.id,
        'status': restore_log.status,
        'message': 'Restauracion completada.' if restore_log.status == BackupLog.BackupStatus.SUCCESS else restore_log.error_message,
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


# ═══════════════════════════════════════════════════════════════
# RESTAURACIÓN DE EMERGENCIA (sin BackupLog)
# ═══════════════════════════════════════════════════════════════

def _check_emergency_access(request):
    """Devuelve True si el usuario tiene acceso de emergencia (JWT admin o contraseña correcta)."""
    # Si ya está autenticado como admin, permitir
    if request.user and request.user.is_authenticated and getattr(request.user, 'role', '') == 'admin':
        return True
    # Si no, exigir contraseña de emergencia
    from django.conf import settings as django_settings
    password = request.data.get('password', '')
    expected = getattr(django_settings, 'EMERGENCY_RESTORE_PASSWORD', 'Restore2026!')
    return password == expected


@api_view(['POST'])
@permission_classes([AllowAny])
def backup_available_files(request):
    """
    POST /api/backups/emergency/files/
    Lista archivos ZIP de respaldo disponibles en disco.
    Requiere contraseña de emergencia o autenticación admin.
    """
    if not _check_emergency_access(request):
        return Response({'error': 'Contraseña de emergencia incorrecta.'}, status=status.HTTP_403_FORBIDDEN)

    files = []
    for fname in sorted(os.listdir(BACKUP_DIR)):
        fpath = os.path.join(BACKUP_DIR, fname)
        if os.path.isfile(fpath) and fname.endswith('.zip'):
            files.append({
                'file_name': fname,
                'size_bytes': os.path.getsize(fpath),
                'size_display': _format_size(os.path.getsize(fpath)),
                'modified': os.path.getmtime(fpath),
                'is_valid_zip': zipfile.is_zipfile(fpath),
            })
    return Response({'files': files})


@api_view(['POST'])
@permission_classes([AllowAny])
def backup_emergency_restore(request):
    """
    POST /api/backups/emergency/restore/
    Restaura desde un archivo ZIP en disco sin requerir un registro BackupLog.
    Requiere confirmacion explicita y el nombre del archivo.
    Body: {"file_name": "backup_full_20260319_164105.zip", "confirmation": "CONFIRMAR"}
    """
    if not _check_emergency_access(request):
        return Response({'error': 'Contraseña de emergencia incorrecta.'}, status=status.HTTP_403_FORBIDDEN)

    file_name = request.data.get('file_name', '')
    confirmation = request.data.get('confirmation', '')

    if confirmation != 'CONFIRMAR':
        return Response(
            {'error': 'Debes escribir "CONFIRMAR" para proceder.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if not file_name or '..' in file_name or os.sep in file_name:
        return Response(
            {'error': 'Nombre de archivo no válido.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    file_path = os.path.join(BACKUP_DIR, file_name)
    if not os.path.exists(file_path) or not zipfile.is_zipfile(file_path):
        return Response(
            {'error': f'Archivo no encontrado o no es un ZIP válido: {file_name}'},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        db_conf = _get_db_config()
        client = _get_mongo_client()
        db = client[db_conf['name']]
        total_records = 0
        tables_restored = 0

        with zipfile.ZipFile(file_path, 'r') as zf:
            from bson import json_util
            for entry in zf.namelist():
                coll_name = os.path.splitext(os.path.basename(entry))[0]
                if coll_name == BACKUPS_COLLECTION or not entry.endswith('.json'):
                    continue
                json_data = zf.read(entry).decode('utf-8')
                docs = json_util.loads(json_data)
                if docs:
                    db[coll_name].drop()
                    db[coll_name].insert_many(docs)
                    total_records += len(docs)
                    tables_restored += 1

        client.close()

        # Reconstruir historial BackupLog desde disco (para registrar todos los ZIPs existentes)
        from django.core.management import call_command
        call_command('rebuild_backup_logs', verbosity=0)

        # Crear registro de restauración
        restore_log = BackupLog.objects.create(
            backup_type=BackupLog.BackupType.FULL,
            operation=BackupLog.BackupOperation.RESTORE,
            executed_by=request.user if request.user and request.user.is_authenticated else None,
            file_name=file_name,
            file_path=file_path,
            size_bytes=os.path.getsize(file_path),
            hash_sha256=_compute_sha256(file_path),
            status=BackupLog.BackupStatus.SUCCESS,
            finished_at=timezone.now(),
            records_count=total_records,
            tables_count=tables_restored,
            notes=f'Restauración de emergencia desde {file_name}',
        )

        return Response({
            'id': restore_log.id,
            'status': 'success',
            'message': f'Restauración completada: {total_records} registros en {tables_restored} colecciones.',
            'records_count': total_records,
            'tables_count': tables_restored,
        })

    except Exception as exc:
        return Response(
            {'error': f'Error en la restauración: {str(exc)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
