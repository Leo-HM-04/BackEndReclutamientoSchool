"""
Conftest local — configura Django para que las pruebas del módulo
data_quality puedan importar models/services sin requerir setup
explícito en cada archivo.
"""
import os

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
