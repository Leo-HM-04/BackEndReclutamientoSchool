"""
Servicio principal de respaldos - PyMongo + ZIP (sin dependencia de mongodump)
"""
import hashlib
import json
import logging
import os
import shutil
import zipfile
from datetime import datetime

from bson import json_util
from django.conf import settings
from django.utils import timezone
from pymongo import MongoClient

from .models import BackupLog

logger = logging.getLogger(__name__)

# Directorio donde se guardan los respaldos
BACKUP_DIR = os.path.join(settings.BASE_DIR, 'backups')
os.makedirs(BACKUP_DIR, exist_ok=True)

# Colección del sistema de respaldos — se excluye del dump/restore
# Debe coincidir con BackupLog.Meta.db_table
BACKUPS_COLLECTION = 'backups_log'


def _get_db_config():
    """Obtiene la configuración de MongoDB"""
    db = settings.DATABASES['default']
    return {
        'host': db.get('HOST', 'localhost'),
        'port': str(db.get('PORT', '27017')),
        'name': db.get('NAME', 'recruitment_db'),
    }


def _get_mongo_client():
    """Retorna un cliente PyMongo conectado"""
    db_conf = _get_db_config()
    return MongoClient(db_conf['host'], int(db_conf['port']))


def _compute_sha256(file_path):
    """Calcula hash SHA-256 de un archivo"""
    sha256 = hashlib.sha256()
    if os.path.isdir(file_path):
        for root, _, files in os.walk(file_path):
            for fname in sorted(files):
                fpath = os.path.join(root, fname)
                with open(fpath, 'rb') as f:
                    for chunk in iter(lambda: f.read(8192), b''):
                        sha256.update(chunk)
    else:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
    return sha256.hexdigest()



def _get_dir_size(path):
    """Calcula el tamaño total de un directorio"""
    total = 0
    for root, _, files in os.walk(path):
        for fname in files:
            total += os.path.getsize(os.path.join(root, fname))
    return total



def create_backup(backup_log: BackupLog) -> BackupLog:
    """
    Exporta todas las colecciones de MongoDB a archivos JSON dentro de un ZIP.
    No requiere mongodump instalado — usa PyMongo directamente.
    """
    db_conf = _get_db_config()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    zip_name = f"backup_{backup_log.backup_type}_{timestamp}.zip"
    zip_path = os.path.join(BACKUP_DIR, zip_name)

    backup_log.status = BackupLog.BackupStatus.IN_PROGRESS
    backup_log.save(update_fields=['status'])

    try:
        client = _get_mongo_client()
        db = client[db_conf['name']]

        collections = [c for c in db.list_collection_names() if c != BACKUPS_COLLECTION]
        total_records = 0

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for coll_name in sorted(collections):
                docs = list(db[coll_name].find())
                json_data = json_util.dumps(docs, ensure_ascii=False)
                zf.writestr(f"{coll_name}.json", json_data)
                total_records += len(docs)

        client.close()

        file_size = os.path.getsize(zip_path)
        file_hash = _compute_sha256(zip_path)

        backup_log.file_name = zip_name
        backup_log.file_path = zip_path
        backup_log.size_bytes = file_size
        backup_log.hash_sha256 = file_hash
        backup_log.tables_count = len(collections)
        backup_log.records_count = total_records
        backup_log.status = BackupLog.BackupStatus.SUCCESS
        backup_log.finished_at = timezone.now()
        backup_log.save()

    except Exception as exc:
        logger.error(f"Error creando backup: {exc}", exc_info=True)
        backup_log.status = BackupLog.BackupStatus.FAILED
        backup_log.error_message = str(exc)[:2000]
        backup_log.finished_at = timezone.now()
        backup_log.save()
        if os.path.exists(zip_path):
            os.remove(zip_path)

    return backup_log


def restore_backup(backup_log_source: BackupLog, restore_log: BackupLog) -> BackupLog:
    """
    Restaura la base de datos desde un archivo ZIP de respaldo.
    Cada colección se almacenó como <nombre>.json dentro del ZIP.
    La colección de backups nunca se sobreescribe.
    """
    db_conf = _get_db_config()

    restore_log.status = BackupLog.BackupStatus.IN_PROGRESS
    restore_log.save(update_fields=['status'])

    try:
        source_path = backup_log_source.file_path
        if not source_path or not os.path.exists(source_path):
            raise FileNotFoundError(f"Archivo de backup no encontrado: {source_path}")

        client = _get_mongo_client()
        db = client[db_conf['name']]

        with zipfile.ZipFile(source_path, 'r') as zf:
            for entry in zf.namelist():
                coll_name = os.path.splitext(os.path.basename(entry))[0]
                if coll_name == BACKUPS_COLLECTION or not entry.endswith('.json'):
                    continue
                json_data = zf.read(entry).decode('utf-8')
                docs = json_util.loads(json_data)
                if docs:
                    db[coll_name].drop()
                    db[coll_name].insert_many(docs)
                    logger.info(f"Restaurada colección '{coll_name}': {len(docs)} documentos")

        client.close()

        restore_log.size_bytes = backup_log_source.size_bytes
        restore_log.tables_count = backup_log_source.tables_count
        restore_log.records_count = backup_log_source.records_count
        restore_log.status = BackupLog.BackupStatus.SUCCESS
        restore_log.finished_at = timezone.now()
        restore_log.notes = (
            f"Restaurado desde respaldo #{backup_log_source.id} ({backup_log_source.file_name})"
        )
        restore_log.save()

    except Exception as exc:
        logger.error(f"Error en restauración: {exc}", exc_info=True)
        restore_log.status = BackupLog.BackupStatus.FAILED
        restore_log.error_message = str(exc)[:2000]
        restore_log.finished_at = timezone.now()
        restore_log.save()

    return restore_log


def verify_backup(backup_log: BackupLog) -> dict:
    """
    Verifica la integridad de un respaldo comparando hashes.
    """
    if not os.path.exists(backup_log.file_path):
        return {'valid': False, 'error': 'Archivo/directorio no encontrado'}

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


def _get_table_stats():
    """Obtiene estadísticas de cada colección en MongoDB"""
    db_conf = _get_db_config()
    client = _get_mongo_client()
    db = client[db_conf['name']]

    stats = []
    for coll_name in sorted(db.list_collection_names()):
        if coll_name == BACKUPS_COLLECTION:
            continue
        coll_stats = db.command('collStats', coll_name)
        stats.append({
            'table_name': coll_name,
            'row_count': coll_stats.get('count', 0),
            'total_size': coll_stats.get('size', 0),
        })
    client.close()
    return stats


def get_disk_usage():
    """Retorna información de uso de disco"""
    total, used, free = shutil.disk_usage(BACKUP_DIR)
    backup_size = 0
    for item in os.listdir(BACKUP_DIR):
        item_path = os.path.join(BACKUP_DIR, item)
        if os.path.isfile(item_path):
            backup_size += os.path.getsize(item_path)
        elif os.path.isdir(item_path):
            backup_size += _get_dir_size(item_path)
    return {
        'disk_total': total,
        'disk_used': used,
        'disk_free': free,
        'disk_percent': round((used / total) * 100, 1),
        'backups_size': backup_size,
        'backup_dir': BACKUP_DIR,
    }


def cleanup_old_backups(retention_days=30):
    """Elimina respaldos más antiguos que retention_days"""
    cutoff = timezone.now() - timezone.timedelta(days=retention_days)
    old_backups = BackupLog.objects.filter(
        started_at__lt=cutoff,
        operation=BackupLog.BackupOperation.BACKUP,
    )
    deleted = 0
    for bk in old_backups:
        if bk.file_path and os.path.exists(bk.file_path):
            if os.path.isdir(bk.file_path):
                shutil.rmtree(bk.file_path)
            else:
                os.remove(bk.file_path)
            deleted += 1
        bk.delete()
    return deleted
