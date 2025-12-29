"""
Comando de Django para sincronizar plantillas de email.

Uso:
    python manage.py sync_email_templates

Sincroniza plantillas en ambas direcciones:
- Del filesystem a la base de datos
- De la base de datos al filesystem
"""
from django.core.management.base import BaseCommand
from apps.notifications.signals import sync_templates_from_files, TEMPLATES_DIR
from apps.notifications.models import NotificationTemplate
import os


class Command(BaseCommand):
    help = 'Sincroniza plantillas de email entre filesystem y base de datos'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--direction',
            type=str,
            choices=['db-to-file', 'file-to-db', 'both'],
            default='both',
            help='Dirección de sincronización: db-to-file, file-to-db, o both (default)'
        )
    
    def handle(self, *args, **options):
        direction = options['direction']
        
        self.stdout.write(self.style.SUCCESS('=== Sincronización de Plantillas de Email ==='))
        
        # Sincronizar del filesystem a la DB
        if direction in ['file-to-db', 'both']:
            self.stdout.write('\n📂 Sincronizando del filesystem a la base de datos...')
            sync_templates_from_files()
        
        # Sincronizar de la DB al filesystem
        if direction in ['db-to-file', 'both']:
            self.stdout.write('\n💾 Sincronizando de la base de datos al filesystem...')
            self.sync_db_to_files()
        
        self.stdout.write(self.style.SUCCESS('\n✅ Sincronización completada!'))
    
    def sync_db_to_files(self):
        """Sincroniza plantillas de la DB al filesystem."""
        # Crear directorio si no existe
        os.makedirs(TEMPLATES_DIR, exist_ok=True)
        
        # Obtener todas las plantillas de email
        templates = NotificationTemplate.objects.filter(notification_type='email')
        
        if not templates.exists():
            self.stdout.write(self.style.WARNING('⚠️ No hay plantillas de email en la base de datos'))
            return
        
        synced = 0
        for template in templates:
            if not template.name:
                continue
            
            filename = template.name if template.name.endswith('.html') else f"{template.name}.html"
            filepath = os.path.join(TEMPLATES_DIR, filename)
            
            try:
                # Escribir el archivo
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(template.email_body_html or '')
                
                synced += 1
                self.stdout.write(f"✅ Plantilla '{filename}' sincronizada al filesystem")
            
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Error al sincronizar '{filename}': {e}"))
        
        self.stdout.write(self.style.SUCCESS(f'✅ {synced} plantilla(s) sincronizada(s)'))