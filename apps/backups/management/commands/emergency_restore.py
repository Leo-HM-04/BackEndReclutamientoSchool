"""
Comando de restauración de emergencia.
Permite restaurar la base de datos desde un archivo ZIP de respaldo
sin necesidad de tener un registro BackupLog en la base de datos.

Uso:
    python manage.py emergency_restore backups/backup_full_20260319_164105.zip
    python manage.py emergency_restore backups/backup_full_20260319_164105.zip --yes
"""
import os
import zipfile

from bson import json_util
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from pymongo import MongoClient

from apps.backups.services import BACKUPS_COLLECTION, _get_db_config, _get_mongo_client


class Command(BaseCommand):
    help = 'Restaura la base de datos MongoDB desde un archivo ZIP de respaldo (sin requerir registros en la BD)'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Ruta al archivo ZIP de respaldo')
        parser.add_argument('--yes', '-y', action='store_true', help='Confirmar automáticamente sin preguntar')

    def handle(self, *args, **options):
        file_path = options['file_path']

        # Resolver ruta relativa respecto a BASE_DIR
        if not os.path.isabs(file_path):
            file_path = os.path.join(settings.BASE_DIR, file_path)

        if not os.path.exists(file_path):
            raise CommandError(f'Archivo no encontrado: {file_path}')

        if not zipfile.is_zipfile(file_path):
            raise CommandError(f'El archivo no es un ZIP válido: {file_path}')

        # Mostrar contenido del backup
        with zipfile.ZipFile(file_path, 'r') as zf:
            entries = [e for e in zf.namelist() if e.endswith('.json')]
            collections = [os.path.splitext(os.path.basename(e))[0] for e in entries]
            collections = [c for c in collections if c != BACKUPS_COLLECTION]

        self.stdout.write(f'\nArchivo de respaldo: {file_path}')
        self.stdout.write(f'Colecciones a restaurar: {len(collections)}')
        for c in sorted(collections):
            self.stdout.write(f'  - {c}')

        self.stdout.write(self.style.WARNING(
            '\n⚠️  ADVERTENCIA: Esto destruirá TODOS los datos actuales '
            'de las colecciones listadas arriba y los reemplazará con los datos del respaldo.'
        ))

        if not options['yes']:
            confirm = input('\n¿Continuar con la restauración? Escribe CONFIRMAR: ')
            if confirm != 'CONFIRMAR':
                self.stdout.write(self.style.ERROR('Restauración cancelada.'))
                return

        # Ejecutar restauración
        db_conf = _get_db_config()
        client = _get_mongo_client()
        db = client[db_conf['name']]
        total_records = 0

        self.stdout.write('\nIniciando restauración...')

        with zipfile.ZipFile(file_path, 'r') as zf:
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
                    self.stdout.write(f'  ✓ {coll_name}: {len(docs)} documentos')
                else:
                    self.stdout.write(f'  ○ {coll_name}: vacía (ignorada)')

        client.close()

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Restauración completada: {total_records} documentos '
            f'en {len(collections)} colecciones.'
        ))
        self.stdout.write('Ejecuta "python manage.py migrate" si es necesario recrear índices.')

        # Reconstruir registros BackupLog automáticamente
        self.stdout.write('\nReconstruyendo historial de respaldos...')
        from django.core.management import call_command
        call_command('rebuild_backup_logs', verbosity=0)
        from apps.backups.models import BackupLog
        self.stdout.write(self.style.SUCCESS(f'✅ Historial reconstruido: {BackupLog.objects.count()} respaldo(s) visibles en el sistema.'))

