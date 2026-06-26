"""
Validaciones de campos para data quality.

Reutiliza patrones del repo (BulkCandidateUploadSerializer ya validaba
formato CSV; aquí cubrimos el contenido fila por fila).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from ..models import (
    ISSUE_SEVERITY_CRITICAL,
    ISSUE_SEVERITY_ERROR,
    ISSUE_SEVERITY_WARNING,
    ISSUE_TYPE_INVALID_EMAIL,
    ISSUE_TYPE_INVALID_PHONE,
    ISSUE_TYPE_MISSING_REQUIRED,
    ISSUE_TYPE_OUT_OF_RANGE,
)


EMAIL_RE = re.compile(
    r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
)
# Acepta + opcional, dígitos, espacios, guiones y paréntesis. Mínimo 7
# dígitos útiles (descarta basura corta).
PHONE_DIGITS_RE = re.compile(r'\d')


@dataclass
class ValidationIssue:
    field: str
    issue_type: str
    severity: str
    message: str
    suggested_fix: str = ''
    raw_value: str = ''


def is_valid_email(value: Any) -> bool:
    if not value:
        return False
    return bool(EMAIL_RE.match(str(value).strip()))


def is_valid_phone(value: Any) -> bool:
    if not value:
        return False
    digits = PHONE_DIGITS_RE.findall(str(value))
    return len(digits) >= 7


def validate_candidate_row(
    row: dict,
    *,
    required_fields: list[str] | None = None,
) -> list[ValidationIssue]:
    """
    Valida un dict que representa un candidato (sin tocar Mongo).
    No falla; devuelve la lista de issues encontrados.

    Rangos validados:
      • years_of_experience: 0–60
      • Email: regex estricta
      • Phone: ≥7 dígitos
      • Campos requeridos: presentes y no vacíos
    """
    required_fields = required_fields or ['first_name', 'last_name', 'email']
    issues: list[ValidationIssue] = []

    # Campos requeridos
    for field in required_fields:
        value = row.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            issues.append(ValidationIssue(
                field=field,
                issue_type=ISSUE_TYPE_MISSING_REQUIRED,
                severity=ISSUE_SEVERITY_CRITICAL,
                message=f'Campo requerido «{field}» vacío o ausente.',
                suggested_fix=f'Provee un valor válido para «{field}».',
                raw_value=str(value) if value is not None else '',
            ))

    # Email
    if 'email' in row and row.get('email'):
        if not is_valid_email(row['email']):
            issues.append(ValidationIssue(
                field='email',
                issue_type=ISSUE_TYPE_INVALID_EMAIL,
                severity=ISSUE_SEVERITY_ERROR,
                message='Email con formato inválido.',
                suggested_fix='Revisa el formato (debe contener @ y dominio).',
                raw_value=str(row['email']),
            ))

    # Phone (opcional pero si viene, debe ser plausible)
    if 'phone' in row and row.get('phone'):
        if not is_valid_phone(row['phone']):
            issues.append(ValidationIssue(
                field='phone',
                issue_type=ISSUE_TYPE_INVALID_PHONE,
                severity=ISSUE_SEVERITY_WARNING,
                message='Teléfono con muy pocos dígitos.',
                suggested_fix='Verifica que tenga al menos 7 dígitos.',
                raw_value=str(row['phone']),
            ))

    # Años de experiencia
    years = row.get('years_of_experience')
    if years is not None and years != '':
        try:
            years_int = int(float(years))
            if not (0 <= years_int <= 60):
                issues.append(ValidationIssue(
                    field='years_of_experience',
                    issue_type=ISSUE_TYPE_OUT_OF_RANGE,
                    severity=ISSUE_SEVERITY_WARNING,
                    message=f'Años de experiencia fuera de rango (0–60): {years_int}.',
                    suggested_fix='Ajusta el valor a un rango realista.',
                    raw_value=str(years),
                ))
        except (TypeError, ValueError):
            issues.append(ValidationIssue(
                field='years_of_experience',
                issue_type=ISSUE_TYPE_OUT_OF_RANGE,
                severity=ISSUE_SEVERITY_WARNING,
                message=f'Años de experiencia no numérico: {years!r}.',
                suggested_fix='Convierte a un entero válido.',
                raw_value=str(years),
            ))

    return issues
