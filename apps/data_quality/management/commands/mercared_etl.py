"""
ETL con PySpark sobre `mercared_clientes.csv` (ejercicio Sección 3).

Implementa los pasos f) a l):
  f) Carga el CSV en un DataFrame de Spark.
  g) Muestra el esquema inferido y un conteo de registros.
  h) Trata los nulos: imputa la MEDIANA en columnas numéricas con NaN.
  i) Crea la columna  valor_cliente = num_compras * promedio_ticket.
  j) Filtra y muestra los clientes con  abandono = 1  y  quejas > 5.
  k) Agrupa por estado: total de clientes, promedio de ticket y tasa de abandono.
  l) Guarda el resultado limpio como  mercared_limpio.json.

La lógica vive en  apps/data_quality/services/mercared_etl.py  para que la
compartan este comando y el endpoint REST del dashboard del director. Motor
principal: PySpark; si Spark/Java no está, cae a un fallback equivalente con
pandas (mismo patrón que el resto de la analítica del proyecto).

Uso:
  python manage.py mercared_etl
  python manage.py mercared_etl --input ruta/al.csv --output ruta/salida.json
  python manage.py mercared_etl --engine pandas   # fuerza el fallback
"""
import os

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.data_quality.services.mercared_etl import run_mercared_etl


class Command(BaseCommand):
    help = "ETL PySpark sobre mercared_clientes.csv (pasos f-l del ejercicio)."

    def add_arguments(self, parser):
        default_input = os.path.join(settings.BASE_DIR, "data", "mercared_clientes.csv")
        default_output = os.path.join(settings.BASE_DIR, "data", "mercared_limpio.json")
        parser.add_argument("--input", default=default_input, help="CSV de entrada.")
        parser.add_argument("--output", default=default_output, help="JSON de salida.")
        parser.add_argument(
            "--engine",
            choices=["auto", "spark", "pandas"],
            default="auto",
            help="Motor: auto (Spark con fallback), spark (obliga Spark) o pandas.",
        )

    # ── Helpers de presentación ────────────────────────────────────────────────
    def _title(self, text):
        self.stdout.write(self.style.MIGRATE_HEADING(f"\n{'='*70}\n{text}\n{'='*70}"))

    def _ok(self, text):
        self.stdout.write(self.style.SUCCESS(text))

    # ── Entrada principal ──────────────────────────────────────────────────────
    def handle(self, *args, **opts):
        try:
            result = run_mercared_etl(
                input_path=opts["input"],
                output_path=opts["output"],
                engine=opts["engine"],
            )
        except FileNotFoundError as exc:
            self.stderr.write(self.style.ERROR(str(exc)))
            return
        except RuntimeError as exc:
            self.stderr.write(self.style.ERROR(str(exc)))
            return

        self._render(result, opts["output"])

    def _render(self, result, output_path):
        engine = result["engine"]
        motor = "PySpark" if engine == "spark" else "pandas (fallback)"
        if engine == "pandas":
            self.stdout.write(self.style.WARNING(
                "PySpark no disponible → se usó el fallback con pandas (resultado equivalente)."
            ))

        self._title(f"ETL — mercared_clientes.csv (motor: {motor})")

        # g) Esquema inferido + conteo.
        self._title("g) Esquema inferido")
        for col in result["schema"]:
            self.stdout.write(f"  {col['name']}: {col['type']}")
        self._ok(f"Total de registros: {result['total_registros']}")

        # h) Medianas imputadas.
        self._title("h) Nulos imputados con la mediana (columnas numéricas)")
        self._ok(f"Medianas aplicadas: {result['medians']}")

        # j) Clientes en riesgo.
        self._title("j) Clientes con abandono = 1 y quejas > 5")
        for r in result["en_riesgo"]:
            self.stdout.write(
                f"  #{r.get('id_cliente')} {r.get('nombre')} ({r.get('estado')}) "
                f"— quejas={r.get('quejas')} valor_cliente={r.get('valor_cliente')}"
            )
        self._ok(f"Clientes en riesgo: {result['en_riesgo_count']}")

        # k) Métricas por estado.
        self._title("k) Métricas por estado (orden: mayor tasa de abandono)")
        for e in result["por_estado"]:
            self.stdout.write(
                f"  {e['estado']:<12} total={e['total_clientes']:<3} "
                f"prom_ticket={e['promedio_ticket']:<9} tasa_abandono={e['tasa_abandono']}"
            )

        # Resumen.
        self._title("Resumen")
        self._ok(
            f"Motor: {motor} | Registros limpios: {len(result['records'])} | "
            f"Salida: {output_path}"
        )
