"""
Management command para escanear la calidad de datos del sistema.

Uso:
    python manage.py scan_quality                # candidatos + clientes
    python manage.py scan_quality --entity candidate
    python manage.py scan_quality --entity client --limit 100
    python manage.py scan_quality --no-persist   # sólo reporta, no guarda
"""
from django.core.management.base import BaseCommand

from apps.data_quality.services import (
    scan_candidates_quality, scan_clients_quality,
)


class Command(BaseCommand):
    help = 'Escanea la calidad de los datos (candidatos / clientes).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--entity', choices=['candidate', 'client', 'all'],
            default='all',
            help='Entidad a escanear.',
        )
        parser.add_argument(
            '--limit', type=int, default=None,
            help='Limita el número de registros analizados (debug).',
        )
        parser.add_argument(
            '--no-persist', action='store_true',
            help='No guarda el scan ni los issues en la BD.',
        )

    def handle(self, *args, **opts):
        entity = opts['entity']
        limit = opts['limit']
        persist = not opts['no_persist']

        summaries = []
        if entity in ('candidate', 'all'):
            self.stdout.write(self.style.NOTICE('Escaneando candidatos...'))
            s = scan_candidates_quality(limit=limit, persist=persist)
            summaries.append(s)
        if entity in ('client', 'all'):
            self.stdout.write(self.style.NOTICE('Escaneando clientes...'))
            s = scan_clients_quality(limit=limit, persist=persist)
            summaries.append(s)

        for s in summaries:
            ent = s.get('entity', '?')
            self.stdout.write('')
            self.stdout.write(self.style.SUCCESS(
                f'[{ent}] status={s.get("status")} '
                f'records={s.get("total_records")} '
                f'issues={s.get("issues_total")} '
                f'completeness={s.get("completeness_pct")}% '
                f'time={s.get("elapsed_seconds")}s'
            ))
            by_type = s.get('by_type', {})
            for t, count in by_type.items():
                self.stdout.write(f'  • {t}: {count}')
