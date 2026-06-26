"""
Limpieza de datos: básica + avanzada.

Básica:
  • trim de espacios
  • normalización de whitespace interno
  • normalización Unicode (NFC) sin destruir acentos
  • limpieza de caracteres invisibles (zero-width, etc.)
  • casting seguro de numéricos/fechas
  • normalización de email y teléfono

Avanzada:
  • detección de mojibake (texto roto por encoding)
    — generaliza la idea detrás de fix_encoding.py
  • normalización de skills (lista de strings → lista trimmed/lower)
"""
from __future__ import annotations

import re
import unicodedata
from datetime import datetime, date
from typing import Any, Iterable


_INVISIBLE_CHARS_RE = re.compile(
    r'[​‌‍⁠﻿ ]'
)
_MULTISPACE_RE = re.compile(r'\s+')

# Heurística de mojibake típica que aparece cuando UTF-8 fue
# decodificado como latin-1 (ej. "Ã¡" en lugar de "á").
_MOJIBAKE_MARKERS = (
    'Ã¡', 'Ã©', 'Ã­', 'Ã³', 'Ãº', 'Ã±', 'Ã‘',
    'Â¿', 'Â¡', 'Â°', 'â€™', 'â€“', 'â€œ', 'â€\x9d',
)


def clean_text(value: Any) -> str:
    """
    Limpieza estándar para campos de texto:
      • casting a str
      • trim y colapso de whitespace interno
      • normalización Unicode NFC
      • eliminación de caracteres invisibles
    Conserva acentos y mayúsculas.
    """
    if value is None:
        return ''
    text = str(value)
    text = unicodedata.normalize('NFC', text)
    text = _INVISIBLE_CHARS_RE.sub('', text)
    text = _MULTISPACE_RE.sub(' ', text).strip()
    return text


def detect_mojibake(text: Any) -> bool:
    """
    Reporta True si el texto presenta marcadores típicos de mojibake
    (UTF-8 decodificado como latin-1 o similar).

    No intenta auto-corregir aquí — solo detecta. La corrección
    histórica vive en fix_encoding.py (basada en listas de seed).
    """
    if not text:
        return False
    text = str(text)
    return any(marker in text for marker in _MOJIBAKE_MARKERS)


def normalize_email(value: Any) -> str:
    """Trim + lower. No valida formato (eso lo hace validation.is_valid_email)."""
    return clean_text(value).lower()


def normalize_phone(value: Any) -> str:
    """
    Conserva sólo dígitos y el «+» inicial si estaba presente.
    No fuerza formato regional.
    """
    text = clean_text(value)
    if not text:
        return ''
    has_plus = text.lstrip().startswith('+')
    digits = ''.join(c for c in text if c.isdigit())
    return ('+' + digits) if has_plus else digits


def safe_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or value == '':
            return default
        return int(float(value))
    except (TypeError, ValueError):
        return default


def safe_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == '':
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_date(value: Any) -> date | None:
    """
    Castea a date probando ISO y formatos comunes. None si falla.
    """
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%Y/%m/%d'):
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except (TypeError, ValueError):
            continue
    return None


def normalize_skills(skills: Any) -> list[str]:
    """
    Acepta lista o string separado por comas. Devuelve lista
    de skills limpias (trim, lower, sin duplicados, preservando orden).
    """
    if not skills:
        return []
    if isinstance(skills, str):
        parts: Iterable[str] = skills.split(',')
    elif isinstance(skills, (list, tuple)):
        parts = (str(s) for s in skills)
    else:
        return []
    seen: set[str] = set()
    result: list[str] = []
    for raw in parts:
        s = clean_text(raw).lower()
        if s and s not in seen:
            seen.add(s)
            result.append(s)
    return result
