"""
Servicio principal de respaldos - pg_dump / pg_restore
"""
import hashlib
import logging
import os
import re
import subprocess
import shutil
from datetime import datetime

from django.conf import settings
from django.utils import timezone
from django.db import connection

from .models import BackupLog

logger = logging.getLogger(__name__)

# Directorio donde se guardan los respaldos
BACKUP_DIR = os.path.join(settings.BASE_DIR, 'backups')
os.makedirs(BACKUP_DIR, exist_ok=True)

# Tabla del sistema de respaldos — se excluye del dump/restore
# para que la restauracion nunca sobreescriba los registros de backups.
BACKUPS_TABLE = 'backups_log'


def _get_db_config():
    """Obtiene la configuracion de la base de datos"""
    db = settings.DATABASES['default']
    return {
        'host': db.get('HOST', 'db'),
        'port': str(db.get('PORT', '5434')),
        'name': db.get('NAME', 'recruitment_db_prod'),
        'user': db.get('USER', 'postgres'),
        'password': db.get('PASSWORD', 'postgres'),
    }


def _compute_sha256(file_path):
    """Calcula hash SHA-256 de un archivo"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            sha256.update(chunk)
    return sha256.hexdigest()


def _count_tables():
    """Cuenta las tablas de la base de datos"""
    with connection.cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) FROM information_schema.tables "
            "WHERE table_schema = 'public' AND table_type = 'BASE TABLE';"
        )
        return cur.fetchone()[0]


def _count_total_records():
    """Cuenta el total de registros en todas las tablas"""
    with connection.cursor() as cur:
        cur.execute("""
            SELECT COALESCE(SUM(n_live_tup), 0)
            FROM pg_stat_user_tables;
        """)
        return cur.fetchone()[0]


def _get_table_stats():
    """Retorna estadisticas por tabla"""
    with connection.cursor() as cur:
        cur.execute("""
            SELECT relname AS table_name,
                   n_live_tup AS row_count,
                   pg_total_relation_size(relid) AS total_size
            FROM pg_stat_user_tables
            ORDER BY n_live_tup DESC;
        """)
        columns = [col[0] for col in cur.description]
        return [dict(zip(columns, row)) for row in cur.fetchall()]


def create_backup(backup_log: BackupLog) -> BackupLog:
    """
    Ejecuta pg_dump y actualiza el registro de backup.
    Diseñado para correr dentro de una tarea Celery.
    """
    db = _get_db_config()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_name = f"backup_{backup_log.backup_type}_{timestamp}.sql"
    file_path = os.path.join(BACKUP_DIR, file_name)

    env = os.environ.copy()
    env['PGPASSWORD'] = db['password']

    cmd = [
        'pg_dump',
        '-h', db['host'],
        '-p', db['port'],
        '-U', db['user'],
        '-d', db['name'],
        '--clean',              # incluir DROP antes de CREATE para restauracion limpia
        '--if-exists',          # evitar errores si no existe el objeto al hacer DROP
        '--no-owner',
        '--no-acl',
        '--exclude-table', BACKUPS_TABLE,  # NO incluir la tabla de backups en el dump
        '-F', 'p',              # plain SQL
        '-f', file_path,
    ]

    backup_log.status = BackupLog.BackupStatus.IN_PROGRESS
    backup_log.save(update_fields=['status'])

    try:
        result = subprocess.run(
            cmd, env=env, capture_output=True, text=True, timeout=600
        )

        if result.returncode != 0:
            raise RuntimeError(result.stderr or 'pg_dump failed')

        # Calcular metadatos
        file_size = os.path.getsize(file_path)
        file_hash = _compute_sha256(file_path)
        tables = _count_tables()
        records = _count_total_records()

        backup_log.file_name = file_name
        backup_log.file_path = file_path
        backup_log.size_bytes = file_size
        backup_log.hash_sha256 = file_hash
        backup_log.tables_count = tables
        backup_log.records_count = records
        backup_log.status = BackupLog.BackupStatus.SUCCESS
        backup_log.finished_at = timezone.now()
        backup_log.save()

    except Exception as exc:
        backup_log.status = BackupLog.BackupStatus.FAILED
        backup_log.error_message = str(exc)[:2000]
        backup_log.finished_at = timezone.now()
        backup_log.save()

        # Limpiar archivo parcial
        if os.path.exists(file_path):
            os.remove(file_path)

    return backup_log


def _get_backups_table_fk_constraints():
    """
    Obtiene todas las FK constraints de la tabla backups_log.
    Retorna lista de (constraint_name, constraint_definition).
    """
    with connection.cursor() as cur:
        cur.execute("""
            SELECT conname, pg_get_constraintdef(oid)
            FROM pg_constraint
            WHERE conrelid = 'public.backups_log'::regclass
              AND contype = 'f';
        """)
        return cur.fetchall()


def _drop_backups_fk_constraints():
    """Elimina temporalmente las FK de backups_log para permitir el restore."""
    fks = _get_backups_table_fk_constraints()
    for name, definition in fks:
        with connection.cursor() as cur:
            cur.execute(f'ALTER TABLE public.backups_log DROP CONSTRAINT IF EXISTS "{name}";')
        logger.info(f"FK eliminada temporalmente: {name}")
    return fks


def _restore_backups_fk_constraints(fks):
    """Re-crea las FK de backups_log despues del restore."""
    for name, definition in fks:
        try:
            with connection.cursor() as cur:
                cur.execute(f'ALTER TABLE public.backups_log ADD CONSTRAINT "{name}" {definition};')
            logger.info(f"FK restaurada: {name}")
        except Exception as exc:
            logger.warning(f"No se pudo restaurar FK {name}: {exc}")


def restore_backup(backup_log_source: BackupLog, restore_log: BackupLog) -> BackupLog:
    """
    Restaura la base de datos desde un respaldo existente.
    La tabla backups_log se excluye del dump, por lo que nunca se sobreescribe.
    Antes del restore se eliminan temporalmente las FK de backups_log para
    evitar conflictos con DROP CONSTRAINT / DROP TABLE del dump.
    """
    db = _get_db_config()
    env = os.environ.copy()
    env['PGPASSWORD'] = db['password']

    restore_log.status = BackupLog.BackupStatus.IN_PROGRESS
    restore_log.save(update_fields=['status'])

    saved_fks = []

    try:
        if not os.path.exists(backup_log_source.file_path):
            raise FileNotFoundError(f"Archivo no encontrado: {backup_log_source.file_path}")

        # ── PASO 1: Leer y filtrar el dump ──
        logger.info(f"Leyendo dump: {backup_log_source.file_path}")
        with open(backup_log_source.file_path, 'r') as f:
            sql_content = f.read()

        incompatible_tokens = ['SET transaction_timeout']
        filtered_lines = []
        removed_count = 0

        for line in sql_content.splitlines(keepends=True):
            stripped = line.strip()

            # Saltar lineas incompatibles con PG16
            if any(token in line for token in incompatible_tokens):
                removed_count += 1
                continue

            # Saltar directiva \restrict (pg_dump 17)
            if stripped.startswith('\\restrict'):
                removed_count += 1
                continue

            filtered_lines.append(line)

        filtered_sql = ''.join(filtered_lines)

        if removed_count:
            logger.info(f"Se filtraron {removed_count} lineas incompatibles del dump")

        # ── PASO 2: Eliminar FK de backups_log temporalmente ──
        logger.info("Eliminando FK constraints de backups_log temporalmente...")
        saved_fks = _drop_backups_fk_constraints()
        connection.close()  # Forzar reconexion limpia para psql

        # ── PASO 3: Ejecutar psql con el SQL filtrado ──
        cmd = [
            'psql',
            '-h', db['host'],
            '-p', db['port'],
            '-U', db['user'],
            '-d', db['name'],
            '--single-transaction',
        ]

        logger.info("Ejecutando psql para restauracion...")
        result = subprocess.run(
            cmd, env=env, input=filtered_sql,
            capture_output=True, text=True, timeout=600
        )

        # Log output
        if result.stderr:
            real_errors = [
                l for l in result.stderr.splitlines()
                if 'ERROR' in l or 'FATAL' in l
            ]
            if real_errors:
                logger.warning(f"Restore errores: {'; '.join(real_errors[:5])}")
            else:
                logger.info("Restore completado sin errores (solo notices/warnings)")

        if result.returncode != 0:
            raise RuntimeError(
                f"psql returncode {result.returncode}: "
                f"{result.stderr[:1500] if result.stderr else 'sin detalle'}"
            )

        # ── PASO 4: Restaurar FK de backups_log ──
        logger.info("Restaurando FK constraints de backups_log...")
        connection.close()  # Reconexion limpia despues de psql
        _restore_backups_fk_constraints(saved_fks)

        # ── PASO 5: Actualizar log de restauracion ──
        restore_log.size_bytes = backup_log_source.size_bytes
        restore_log.tables_count = backup_log_source.tables_count
        restore_log.records_count = backup_log_source.records_count
        restore_log.status = BackupLog.BackupStatus.SUCCESS
        restore_log.finished_at = timezone.now()
        restore_log.notes = (
            f"Restaurado desde respaldo #{backup_log_source.id} ({backup_log_source.file_name})"
            f"{f' — {removed_count} lineas filtradas' if removed_count else ''}"
        )
        restore_log.save()

    except Exception as exc:
        logger.error(f"Error en restauracion: {exc}", exc_info=True)
        restore_log.status = BackupLog.BackupStatus.FAILED
        restore_log.error_message = str(exc)[:2000]
        restore_log.finished_at = timezone.now()
        restore_log.save()

        # Intentar restaurar FK si se eliminaron
        if saved_fks:
            try:
                connection.close()
                _restore_backups_fk_constraints(saved_fks)
            except Exception:
                logger.error("No se pudieron restaurar FK de backups_log", exc_info=True)

    return restore_log


def verify_backup(backup_log: BackupLog) -> dict:
    """
    Verifica la integridad de un respaldo comparando hashes.
    """
    if not os.path.exists(backup_log.file_path):
        return {'valid': False, 'error': 'Archivo no encontrado'}

    current_hash = _compute_sha256(backup_log.file_path)
    is_valid = current_hash == backup_log.hash_sha256

    if is_valid:
        backup_log.status = BackupLog.BackupStatus.VERIFIED
        backup_log.save(update_fields=['status'])

    return {
        'valid': is_valid,
        'stored_hash': backup_log.hash_sha256,
        'current_hash': current_hash,
    }


def get_disk_usage():
    """Retorna informacion de uso de disco"""
    total, used, free = shutil.disk_usage(BACKUP_DIR)
    backup_size = sum(
        os.path.getsize(os.path.join(BACKUP_DIR, f))
        for f in os.listdir(BACKUP_DIR)
        if os.path.isfile(os.path.join(BACKUP_DIR, f))
    )
    return {
        'disk_total': total,
        'disk_used': used,
        'disk_free': free,
        'disk_percent': round((used / total) * 100, 1),
        'backups_size': backup_size,
        'backup_dir': BACKUP_DIR,
    }


def cleanup_old_backups(retention_days=30):
    """Elimina respaldos mas antiguos que retention_days"""
    cutoff = timezone.now() - timezone.timedelta(days=retention_days)
    old_backups = BackupLog.objects.filter(
        started_at__lt=cutoff,
        operation=BackupLog.BackupOperation.BACKUP,
    )
    deleted = 0
    for bk in old_backups:
        if bk.file_path and os.path.exists(bk.file_path):
            os.remove(bk.file_path)
            deleted += 1
        bk.delete()
    return deleted
