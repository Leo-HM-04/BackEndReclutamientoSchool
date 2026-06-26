"""Crear usuarios locales con diferentes roles"""
import django
import os

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
django.setup()

from apps.accounts.models import User

users_to_create = [
    {'email': 'director@local.dev', 'first_name': 'Director', 'last_name': 'Test', 'role': 'director'},
    {'email': 'supervisor@local.dev', 'first_name': 'Supervisor', 'last_name': 'Test', 'role': 'supervisor'},
]

for data in users_to_create:
    u, created = User.objects.get_or_create(email=data['email'], defaults={
        'first_name': data['first_name'],
        'last_name': data['last_name'],
        'role': data['role'],
        'is_active': True,
        'is_staff': True,
    })
    if created:
        u.set_password('admin123')
        u.save()
        print(f"Creado: {data['email']} (rol: {data['role']})")
    else:
        print(f"Ya existe: {data['email']}")

print("\nUsuarios en el sistema:")
for u in User.objects.all():
    print(f"  {u.email} -> role={u.role}, superuser={u.is_superuser}")
