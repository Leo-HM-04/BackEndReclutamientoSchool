"""
Servicio de importación robusta CSV/XLSX para candidatos.

Mejora sustancial sobre apps.candidates.views.bulk_upload:
  • soporta CSV y XLSX (con openpyxl, ya en requirements)
  • genera un preview con N filas + detección de columnas
  • permite mapping explícito de columnas del archivo → campos del modelo
  • aplica estrategia de nulos configurable
  • aplica validaciones por fila (vía services.validation)
  • política de duplicados: skip o update (por email)
  • persiste un ImportJob con auditoría completa
  • reporta errores por fila estructurados

XLSX es opcional: si openpyxl no está disponible, sólo CSV.
"""
from __future__ import annotations

import csv
import io
import logging
import time
from typing import Any, BinaryIO, Iterable

from django.db import transaction
from django.utils import timezone

from apps.candidates.models import Candidate

from ..models import (
    DataQualityIssue,
    ENTITY_CANDIDATE,
    ImportJob,
    ISSUE_SEVERITY_CRITICAL,
    ISSUE_SEVERITY_ERROR,
    ISSUE_TYPE_DUPLICATE_EXACT,
    JOB_STATUS_COMPLETED,
    JOB_STATUS_FAILED,
    JOB_STATUS_RUNNING,
    NULL_STRATEGY_KEEP,
)
from .cleaning import (
    clean_text, normalize_email, normalize_phone, safe_int,
)
from .null_strategies import NullStrategy, apply_null_strategy
from .validation import validate_candidate_row

logger = logging.getLogger(__name__)


try:
    import openpyxl  # type: ignore
    HAS_OPENPYXL = True
except ImportError:  # pragma: no cover
    HAS_OPENPYXL = False


# ════════════════════════════════════════════════════════════════════
# Campos canónicos del modelo Candidate aceptados por el importador
# ════════════════════════════════════════════════════════════════════

CANDIDATE_FIELDS = [
    'first_name', 'last_name', 'email', 'phone',
    'city', 'state', 'country',
    'current_position', 'current_company',
    'years_of_experience', 'education_level',
]

# Heurística simple para auto-mapping (columna → campo)
COLUMN_ALIASES: dict[str, str] = {
    'nombre': 'first_name', 'nombres': 'first_name', 'first name': 'first_name',
    'apellido': 'last_name', 'apellidos': 'last_name', 'last name': 'last_name',
    'correo': 'email', 'mail': 'email', 'e-mail': 'email', 'email': 'email',
    'telefono': 'phone', 'teléfono': 'phone', 'celular': 'phone', 'phone': 'phone',
    'ciudad': 'city',
    'estado': 'state',
    'pais': 'country', 'país': 'country', 'country': 'country',
    'posicion': 'current_position', 'posición': 'current_position',
    'puesto': 'current_position', 'current position': 'current_position',
    'empresa': 'current_company', 'compania': 'current_company',
    'compañia': 'current_company', 'current company': 'current_company',
    'experiencia': 'years_of_experience',
    'años de experiencia': 'years_of_experience',
    'years of experience': 'years_of_experience',
    'educacion': 'education_level', 'educación': 'education_level',
    'nivel de estudios': 'education_level', 'education': 'education_level',
}


# ════════════════════════════════════════════════════════════════════
# Lectura genérica de archivo → filas como lista de dicts
# ════════════════════════════════════════════════════════════════════

def _read_csv(fp: BinaryIO) -> tuple[list[str], list[dict]]:
    raw = fp.read()
    # Manejo de BOM
    text = raw.decode('utf-8-sig', errors='replace')
    reader = csv.DictReader(io.StringIO(text))
    headers = reader.fieldnames or []
    rows = [dict(r) for r in reader]
    return headers, rows


def _read_xlsx(fp: BinaryIO) -> tuple[list[str], list[dict]]:
    if not HAS_OPENPYXL:
        raise RuntimeError('openpyxl no está instalado; XLSX no soportado.')
    fp.seek(0)
    wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
    ws = wb.active
    if ws is None:
        return [], []
    iter_rows = ws.iter_rows(values_only=True)
    headers_raw = next(iter_rows, None) or ()
    headers = [str(h).strip() if h is not None else '' for h in headers_raw]
    rows: list[dict] = []
    for row in iter_rows:
        if row is None:
            continue
        rows.append({
            headers[i]: row[i] if i < len(row) else None
            for i in range(len(headers))
            if headers[i]
        })
    return headers, rows


def _auto_map(headers: list[str]) -> dict[str, str]:
    """Heurística simple: empareja headers (lower/trim) con el alias canónico."""
    mapping: dict[str, str] = {}
    for h in headers:
        if not h:
            continue
        key = clean_text(h).lower()
        if key in COLUMN_ALIASES:
            mapping[h] = COLUMN_ALIASES[key]
        elif key in CANDIDATE_FIELDS:
            mapping[h] = key
    return mapping


# ════════════════════════════════════════════════════════════════════
# API pública: preview
# ════════════════════════════════════════════════════════════════════

def preview_import_file(
    file_obj: BinaryIO,
    *,
    source_format: str,
    sample_size: int = 10,
) -> dict:
    """
    Lee el archivo y devuelve un preview:
      • headers detectados
      • mapping sugerido (auto)
      • filas de muestra
      • totales (filas, columnas con nombre)
    No persiste nada.
    """
    if source_format == 'csv':
        headers, rows = _read_csv(file_obj)
    elif source_format == 'xlsx':
        headers, rows = _read_xlsx(file_obj)
    else:
        raise ValueError(f'Formato no soportado: {source_format}')

    auto_mapping = _auto_map(headers)
    sample = rows[:sample_size]

    return {
        'headers': headers,
        'suggested_mapping': auto_mapping,
        'available_target_fields': CANDIDATE_FIELDS,
        'sample_rows': sample,
        'total_rows': len(rows),
        'xlsx_supported': HAS_OPENPYXL,
    }


# ════════════════════════════════════════════════════════════════════
# API pública: corrida real
# ════════════════════════════════════════════════════════════════════

def _row_to_candidate_payload(
    row: dict, mapping: dict[str, str]
) -> dict[str, Any]:
    """Aplica el mapping y la limpieza por campo."""
    payload: dict[str, Any] = {}
    for src, target in mapping.items():
        if target not in CANDIDATE_FIELDS:
            continue
        value = row.get(src)
        if target == 'email':
            payload[target] = normalize_email(value)
        elif target == 'phone':
            payload[target] = normalize_phone(value)
        elif target == 'years_of_experience':
            payload[target] = safe_int(value)
        else:
            payload[target] = clean_text(value)
    # country por defecto
    payload.setdefault('country', 'México')
    return payload


def run_import_job(
    file_obj: BinaryIO,
    *,
    source_filename: str,
    source_format: str,
    column_mapping: dict[str, str] | None = None,
    null_strategy: str = NULL_STRATEGY_KEEP,
    dedupe_policy: str = 'skip',
    created_by=None,
    entity: str = ENTITY_CANDIDATE,
) -> ImportJob:
    """
    Ejecuta la importación y devuelve el ImportJob persistido con
    todos los contadores y errores.

    Soporta:
      • entity = candidate (en esta primera versión)
      • column_mapping vacío → se calcula con auto-mapping
      • dedupe_policy ∈ {'skip', 'update'} sobre email
    """
    if entity != ENTITY_CANDIDATE:
        raise NotImplementedError(
            'Por ahora, run_import_job sólo soporta entity=candidate.'
        )

    start = time.perf_counter()
    job = ImportJob.objects.create(
        entity=entity,
        status=JOB_STATUS_RUNNING,
        source_filename=source_filename,
        source_format=source_format,
        column_mapping=column_mapping or {},
        null_strategy=null_strategy,
        dedupe_policy=dedupe_policy,
        created_by=created_by,
        started_at=timezone.now(),
    )

    try:
        if source_format == 'csv':
            headers, rows = _read_csv(file_obj)
        elif source_format == 'xlsx':
            headers, rows = _read_xlsx(file_obj)
        else:
            raise ValueError(f'Formato no soportado: {source_format}')

        # Mapping final (explícito o auto)
        mapping = column_mapping or _auto_map(headers)
        job.column_mapping = mapping

        # Transformar filas a payloads candidatos. Anotamos el número de
        # fila de origen (la cabecera es la fila 1) ANTES de aplicar la
        # estrategia de nulos, porque drop_nulls elimina filas y el índice
        # posterior ya no correspondería a la línea real del archivo.
        payloads = []
        for src_row_number, r in enumerate(rows, start=2):
            payload = _row_to_candidate_payload(r, mapping)
            payload['__src_row__'] = src_row_number
            payloads.append(payload)

        # Aplicar estrategia de nulos sobre campos críticos
        strategy_result = apply_null_strategy(
            payloads,
            critical_fields=['first_name', 'last_name', 'email'],
            strategy=null_strategy,
        )
        payloads = strategy_result.rows

        rows_total = len(rows)
        dropped_by_strategy = strategy_result.dropped_count
        errors_summary: list[dict] = []
        created = updated = skipped = errors = 0
        issues_to_persist: list[DataQualityIssue] = []

        # Existencia por email para deduplicación rápida.
        # Se normaliza a minúsculas/trim para que la comparación sea
        # case-insensitive y consistente con normalize_email() (los payloads
        # ya llegan normalizados). 'existing_emails' = lo que ya estaba en BD
        # ANTES del import; 'seen_in_file' = correos procesados durante este
        # import, lo que permite distinguir el origen del duplicado.
        existing_emails = {
            (e or '').strip().lower()
            for e in Candidate.objects.values_list('email', flat=True)
        }
        seen_in_file: set[str] = set()

        with transaction.atomic():
            for payload in payloads:
                # Número de fila real del archivo + metadatos que no deben
                # llegar al modelo Candidate.
                idx = payload.pop('__src_row__', 0)
                payload.pop('_null_fields', None)

                # Validación
                issues = validate_candidate_row(payload)
                critical = [i for i in issues if i.severity == ISSUE_SEVERITY_CRITICAL]
                if critical:
                    errors += 1
                    for iss in issues:
                        errors_summary.append({
                            'row': idx,
                            'field': iss.field,
                            'severity': iss.severity,
                            'message': iss.message,
                        })
                        issues_to_persist.append(DataQualityIssue(
                            import_job=job,
                            entity=entity,
                            row_number=idx,
                            issue_type=iss.issue_type,
                            severity=iss.severity,
                            field_name=iss.field,
                            message=iss.message,
                            raw_value=iss.raw_value[:512],
                            suggested_fix=iss.suggested_fix,
                        ))
                    continue

                email = payload.get('email', '')
                in_db = bool(email) and email in existing_emails
                in_file = bool(email) and email in seen_in_file
                if in_db or in_file:
                    # Política 'update' sólo tiene sentido contra un registro
                    # que ya existe en BD; un duplicado intra-archivo siempre
                    # se omite (no hay registro previo que actualizar).
                    if dedupe_policy == 'update' and in_db:
                        Candidate.objects.filter(email__iexact=email).update(
                            **{k: v for k, v in payload.items() if v not in (None, '')}
                        )
                        updated += 1
                    else:
                        skipped += 1
                        if in_file:
                            dup_message = (
                                f'Correo «{email}» duplicado dentro del archivo '
                                f'(fila {idx}); ya apareció en una fila anterior. '
                                f'Registro omitido para evitar duplicados.'
                            )
                        else:
                            dup_message = (
                                f'Correo «{email}» ya existe en el sistema. '
                                f'Registro de la fila {idx} omitido '
                                f'(política de duplicados: «{dedupe_policy}»).'
                            )
                        errors_summary.append({
                            'row': idx,
                            'field': 'email',
                            'severity': ISSUE_SEVERITY_ERROR,
                            'message': dup_message,
                        })
                        issues_to_persist.append(DataQualityIssue(
                            import_job=job,
                            entity=entity,
                            row_number=idx,
                            issue_type=ISSUE_TYPE_DUPLICATE_EXACT,
                            severity=ISSUE_SEVERITY_ERROR,
                            field_name='email',
                            message=dup_message,
                            raw_value=email,
                            suggested_fix=(
                                'Elimina la fila repetida o usa la política '
                                '«update» para actualizar el registro existente.'
                            ),
                        ))
                    seen_in_file.add(email)
                    continue

                # Crear nuevo candidato
                try:
                    Candidate.objects.create(
                        created_by=created_by,
                        **payload,
                    )
                    seen_in_file.add(email)
                    created += 1
                except Exception as exc:
                    errors += 1
                    errors_summary.append({
                        'row': idx,
                        'field': '',
                        'severity': 'error',
                        'message': str(exc),
                    })

            if issues_to_persist:
                DataQualityIssue.objects.bulk_create(issues_to_persist)

        job.rows_total = rows_total
        job.rows_created = created
        job.rows_updated = updated
        job.rows_skipped = skipped + dropped_by_strategy
        job.rows_errors = errors
        job.errors_summary = errors_summary[:200]  # cap razonable
        job.status = JOB_STATUS_COMPLETED
        job.finished_at = timezone.now()
        job.elapsed_seconds = round(time.perf_counter() - start, 3)
        job.save()
    except Exception as exc:
        logger.exception('Import job failed')
        job.status = JOB_STATUS_FAILED
        job.errors_summary = [{'row': 0, 'field': '', 'severity': 'critical', 'message': str(exc)}]
        job.finished_at = timezone.now()
        job.elapsed_seconds = round(time.perf_counter() - start, 3)
        job.save()

    return job
