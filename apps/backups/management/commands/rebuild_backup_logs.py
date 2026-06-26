"""
Management command para reconstruir los registros BackupLog desde archivos ZIP en disco.
Útil cuando la BD fue restaurada y se perdieron los registros de historial.

Uso:
    python manage.py rebuild_backup_logs
"""
import hashlib
import os
import zipfile
from datetime import datetime, timezone as tz

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Reconstruye registros BackupLog a partir de los archivos ZIP existentes en disco.'

    def handle(self, *args, **options):
        from apps.backups.models import BackupLog
        from apps.accounts.models import User
        from bson import json_util

        admin = User.objects.filter(role='admin').first()
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        backup_dir = os.path.join(base_dir, 'backups')

        if not os.path.isdir(backup_dir):
            self.stderr.write(f'Directorio de respaldos no encontrado: {backup_dir}')
            return

        created = 0
        skipped = 0
        for fname in sorted(os.listdir(backup_dir)):
            fpath = os.path.join(backup_dir, fname)
            if not fname.endswith('.zip') or not os.path.isfile(fpath):
                continue
            if BackupLog.objects.filter(file_name=fname).exists():
                skipped += 1
                continue

            # Parse date from filename
            parts = fname.replace('.zip', '').split('_')
            try:
                dt_str = parts[-2] + parts[-1]
                dt = datetime.strptime(dt_str, '%Y%m%d%H%M%S').replace(tzinfo=tz.utc)
            except Exception:
                dt = datetime.fromtimestamp(os.path.getmtime(fpath), tz=tz.utc)

            # Count records/tables
            records = 0
            tables = 0
            try:
                with zipfile.ZipFile(fpath, 'r') as zf:
                    for entry in zf.namelist():
                        if entry.endswith('.json'):
                            data = json_util.loads(zf.read(entry).decode('utf-8'))
                            if data:
                                tables += 1
                                records += len(data)
            except Exception:
                pass

            # SHA-256
            sha = hashlib.sha256()
            with open(fpath, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    sha.update(chunk)

            BackupLog.objects.create(
                backup_type='full',
                operation='backup',
                file_path=fpath,
                file_name=fname,
                size_bytes=os.path.getsize(fpath),
                hash_sha256=sha.hexdigest(),
                status='success',
                executed_by=admin,
                started_at=dt,
                finished_at=dt,
                records_count=records,
                tables_count=tables,
                notes='Registro recreado desde archivo en disco',
            )
            created += 1
            self.stdout.write(f'  + {fname} ({records} docs, {tables} tablas)')

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ {created} registros creados, {skipped} ya existían. '
            f'Total en BD: {BackupLog.objects.count()}'
        ))
