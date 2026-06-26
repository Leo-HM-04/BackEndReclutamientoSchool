"""
Estrategias formales de manejo de nulos.

3 modos, configurables por proceso (import, scan, KDD):

  • DROP   — descarta filas con campos críticos nulos
  • KEEP   — mantiene los nulos y los marca para reporte
  • IMPUTE — sustituye por defaults seguros por tipo de dato

Uso típico::

    from apps.data_quality.services.null_strategies import NullStrategy, apply_null_strategy

    cleaned, dropped_count, imputed_fields = apply_null_strategy(
        rows=raw_rows,
        critical_fields=['first_name', 'last_name', 'email'],
        strategy=NullStrategy.IMPUTE,
        defaults={'phone': '', 'years_of_experience': 0},
    )
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable


class NullStrategy(str, Enum):
    DROP = 'drop_nulls'
    KEEP = 'keep_and_flag'
    IMPUTE = 'impute_defaults'


# Defaults seguros recomendados por tipo común (usados por IMPUTE
# cuando el caller no provee uno explícito).
SAFE_DEFAULTS: dict[str, Any] = {
    'str': '',
    'int': 0,
    'float': 0.0,
    'bool': False,
    'list': [],
    'dict': {},
}


@dataclass
class NullStrategyResult:
    rows: list[dict]
    dropped_count: int
    imputed_fields: dict[str, int]
    flagged_rows: int


def _is_null(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def apply_null_strategy(
    rows: Iterable[dict],
    *,
    critical_fields: list[str],
    strategy: NullStrategy | str,
    defaults: dict[str, Any] | None = None,
) -> NullStrategyResult:
    """
    Aplica la estrategia elegida a una lista de dicts.

    Args:
      rows: iterable de dicts (cada dict es una fila).
      critical_fields: campos obligatorios.
      strategy: NullStrategy.DROP / KEEP / IMPUTE.
      defaults: dict opcional {campo: valor_por_defecto} para IMPUTE.
                Si falta, se usa SAFE_DEFAULTS por tipo cuando es posible.

    Returns:
      NullStrategyResult con filas resultantes y contadores.
    """
    if isinstance(strategy, str):
        strategy = NullStrategy(strategy)

    defaults = defaults or {}
    rows = list(rows)

    if strategy is NullStrategy.DROP:
        kept = []
        dropped = 0
        for row in rows:
            if any(_is_null(row.get(f)) for f in critical_fields):
                dropped += 1
                continue
            kept.append(row)
        return NullStrategyResult(
            rows=kept, dropped_count=dropped,
            imputed_fields={}, flagged_rows=0,
        )

    if strategy is NullStrategy.KEEP:
        flagged = 0
        for row in rows:
            null_fields = [f for f in critical_fields if _is_null(row.get(f))]
            if null_fields:
                row.setdefault('_null_fields', []).extend(null_fields)
                flagged += 1
        return NullStrategyResult(
            rows=rows, dropped_count=0,
            imputed_fields={}, flagged_rows=flagged,
        )

    # IMPUTE
    imputed_counts: dict[str, int] = {}
    for row in rows:
        for field in critical_fields:
            if _is_null(row.get(field)):
                if field in defaults:
                    row[field] = defaults[field]
                else:
                    # Fallback a string vacío — el más seguro
                    row[field] = SAFE_DEFAULTS['str']
                imputed_counts[field] = imputed_counts.get(field, 0) + 1
    return NullStrategyResult(
        rows=rows, dropped_count=0,
        imputed_fields=imputed_counts, flagged_rows=0,
    )
