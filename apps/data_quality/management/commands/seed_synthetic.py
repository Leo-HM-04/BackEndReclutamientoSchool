"""
Management command formal para generar datos sintéticos.

Convierte el patrón ad-hoc de seed_data.py en un comando idempotente
útil para poblar entornos locales / demo.

Uso:
    python manage.py seed_synthetic --candidates 50
    python manage.py seed_synthetic --candidates 10 --dry-run
    python manage.py seed_synthetic --clear-existing --candidates 100

No reemplaza al script seed_data.py original — ese sigue siendo válido
para escenarios end-to-end con perfiles, evaluaciones, etc. Este
comando es la vía rápida para poblar candidatos puros en demo.
"""
import random
from datetime import date

from django.core.management.base import BaseCommand

from apps.candidates.models import Candidate


FIRST_NAMES = [
    'Ana', 'Luis', 'María', 'José', 'Sofía', 'Carlos', 'Laura',
    'Diego', 'Camila', 'Andrés', 'Daniela', 'Roberto', 'Patricia',
]
LAST_NAMES = [
    'García', 'Ramírez', 'Hernández', 'Martínez', 'López', 'Sánchez',
    'Pérez', 'Torres', 'Vázquez', 'Domínguez', 'Mendoza', 'Castro',
]
CITIES = [
    ('Ciudad de México', 'CDMX'),
    ('Monterrey', 'Nuevo León'),
    ('Guadalajara', 'Jalisco'),
    ('Puebla', 'Puebla'),
    ('Mérida', 'Yucatán'),
    ('León', 'Guanajuato'),
]
POSITIONS = [
    'Desarrollador Full Stack', 'Analista de Datos', 'Diseñador UX',
    'Gerente de Proyecto', 'QA Engineer', 'DevOps', 'Data Engineer',
]
EDUCATION_LEVELS = [
    'preparatoria', 'tecnico', 'licenciatura', 'maestria', 'doctorado',
]


class Command(BaseCommand):
    help = 'Genera candidatos sintéticos para entornos de demo/local.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--candidates', type=int, default=20,
            help='Cantidad de candidatos a generar (default: 20).',
        )
        parser.add_argument(
            '--clear-existing', action='store_true',
            help='Borra todos los candidatos antes de generar (¡cuidado!).',
        )
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Sólo imprime lo que se generaría, sin escribir en BD.',
        )

    def handle(self, *args, **opts):
        n = max(0, int(opts['candidates']))
        clear = opts['clear_existing']
        dry = opts['dry_run']

        if clear and not dry:
            count = Candidate.objects.count()
            self.stdout.write(self.style.WARNING(
                f'Borrando {count} candidatos existentes...'
            ))
            Candidate.objects.all().delete()

        created = 0
        skipped = 0
        random.seed(42)
        for i in range(n):
            first = random.choice(FIRST_NAMES)
            last = random.choice(LAST_NAMES)
            email = f'{first.lower()}.{last.lower()}{i}@demo.local'
            city, state = random.choice(CITIES)
            payload = {
                'first_name': first,
                'last_name': last,
                'email': email,
                'phone': f'+52 55 {random.randint(1000, 9999)} {random.randint(1000, 9999)}',
                'city': city,
                'state': state,
                'country': 'México',
                'current_position': random.choice(POSITIONS),
                'current_company': f'Empresa Demo {random.randint(1, 99)}',
                'years_of_experience': random.randint(0, 25),
                'education_level': random.choice(EDUCATION_LEVELS),
            }
            if dry:
                self.stdout.write(f'  [dry-run] {payload["email"]}')
                continue
            if Candidate.objects.filter(email=email).exists():
                skipped += 1
                continue
            Candidate.objects.create(**payload)
            created += 1

        self.stdout.write('')
        if dry:
            self.stdout.write(self.style.NOTICE(
                f'[dry-run] Se generarían {n} candidatos.'
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                f'Creados: {created}, Omitidos (email duplicado): {skipped}.'
            ))
