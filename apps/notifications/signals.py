"""
Signals para sincronizar plantillas de email entre base de datos y filesystem.

Cuando se guarda una plantilla en Django Admin, se crea/actualiza el archivo físico.
Cuando se carga Django, se sincronizan las plantillas del filesystem a la DB.
"""
import os
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.conf import settings
from .models import NotificationTemplate


# Directorio donde se guardan las plantillas
TEMPLATES_DIR = os.path.join(
    settings.BASE_DIR, 
    'apps', 
    'notifications', 
    'templates', 
    'notifications', 
    'emails'
)


@receiver(post_save, sender=NotificationTemplate)
def sync_template_to_file(sender, instance, created, **kwargs):
    """
    Cuando se guarda una plantilla en Django Admin,
    guardarla también como archivo físico.
    """
    # Solo sincronizar plantillas de tipo email
    if instance.notification_type != 'email':
        return
    
    # Si no tiene nombre, no hacer nada
    if not instance.name:
        return
    
    # Crear directorio si no existe
    os.makedirs(TEMPLATES_DIR, exist_ok=True)
    
    # Nombre del archivo (agregar .html si no lo tiene)
    filename = instance.name if instance.name.endswith('.html') else f"{instance.name}.html"
    filepath = os.path.join(TEMPLATES_DIR, filename)
    
    # Escribir el contenido HTML al archivo
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(instance.email_body_html or '')
        
        print(f"[OK] Plantilla '{filename}' sincronizada al filesystem")
    
    except Exception as e:
        print(f"[ERROR] Error al sincronizar plantilla '{filename}': {e}")


@receiver(post_delete, sender=NotificationTemplate)
def delete_template_file(sender, instance, **kwargs):
    """
    Cuando se elimina una plantilla en Django Admin,
    eliminar también el archivo físico.
    """
    # Solo para plantillas de tipo email
    if instance.notification_type != 'email':
        return
    
    if not instance.name:
        return
    
    # Nombre del archivo
    filename = instance.name if instance.name.endswith('.html') else f"{instance.name}.html"
    filepath = os.path.join(TEMPLATES_DIR, filename)
    
    # Eliminar el archivo si existe
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
            print(f"[OK] Archivo de plantilla '{filename}' eliminado del filesystem")
    
    except Exception as e:
        print(f"[ERROR] Error al eliminar archivo de plantilla '{filename}': {e}")


def sync_templates_from_files():
    """
    Sincroniza plantillas del filesystem a la base de datos.
    Se ejecuta al iniciar Django (en apps.py).
    """
    if not os.path.exists(TEMPLATES_DIR):
        print(f"[AVISO] Directorio de plantillas no existe: {TEMPLATES_DIR}")
        return
    
    # Obtener todos los archivos .html del directorio
    html_files = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith('.html')]
    
    if not html_files:
        print("[AVISO] No hay archivos HTML en el directorio de plantillas")
        return
    
    synced = 0
    for filename in html_files:
        filepath = os.path.join(TEMPLATES_DIR, filename)
        template_name = filename.replace('.html', '')
        
        try:
            # Leer el contenido del archivo
            with open(filepath, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Buscar o crear la plantilla en la DB
            template, created = NotificationTemplate.objects.get_or_create(
                name=template_name,
                defaults={
                    'title': template_name.replace('_', ' ').title(),
                    'description': f'Plantilla sincronizada desde archivo {filename}',
                    'notification_type': 'email',
                    'category': 'system',
                    'email_body_html': html_content,
                }
            )
            
            # Si ya existía, actualizar solo si el archivo es diferente
            if not created:
                if template.email_body_html != html_content:
                    template.email_body_html = html_content
                    template.save()
                    synced += 1
                    print(f"[UPDATE] Plantilla '{template_name}' actualizada desde archivo")
            else:
                synced += 1
                print(f"[OK] Plantilla '{template_name}' creada desde archivo")
        
        except Exception as e:
            print(f"[ERROR] Error al sincronizar '{filename}': {e}")
    
    if synced > 0:
        print(f"[OK] {synced} plantilla(s) sincronizada(s) del filesystem a la DB")
    else:
        print("[INFO] Todas las plantillas ya estan sincronizadas")