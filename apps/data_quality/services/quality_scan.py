"""
Escaneos de calidad sobre las entidades del sistema.

No modifican datos. Reportan:
  • completitud por entidad
  • registros con campos críticos vacíos
  • emails inválidos
  • teléfonos sospechosos
  • duplicados exactos (por email)
  • duplicados probables (por nombre normalizado y dominio email)
  • mojibake detectado en campos de texto

Persisten CleaningScan + DataQualityIssue.
"""
from __future__ import annotations

import time
from collections import Counter, defaultdict
from typing import Iterable

from django.utils import timezone

from apps.candidates.models import Candidate
from apps.clients.models import Client

from ..models import (
    CleaningScan,
    DataQualityIssue,
    ENTITY_CANDIDATE,
    ENTITY_CLIENT,
    ISSUE_SEVERITY_CRITICAL,
    ISSUE_SEVERITY_ERROR,
    ISSUE_SEVERITY_INFO,
    ISSUE_SEVERITY_WARNING,
    ISSUE_TYPE_DUPLICATE_EXACT,
    ISSUE_TYPE_DUPLICATE_PROBABLE,
    ISSUE_TYPE_INVALID_EMAIL,
    ISSUE_TYPE_INVALID_PHONE,
    ISSUE_TYPE_MISSING_REQUIRED,
    ISSUE_TYPE_MOJIBAKE,
    JOB_STATUS_COMPLETED,
    JOB_STATUS_FAILED,
    JOB_STATUS_RUNNING,
)
from .cleaning import detect_mojibake
from .validation import is_valid_email, is_valid_phone


CANDIDATE_CRITICAL_FIELDS = ('first_name', 'last_name', 'email', 'city', 'state')
CLIENT_CRITICAL_FIELDS = ('company_name', 'contact_name')

# Campos de texto que conviene escanear para mojibake.
CANDIDATE_TEXT_FIELDS = (
    'first_name', 'last_name', 'city', 'state',
    'current_position', 'current_company', 'address',
)
CLIENT_TEXT_FIELDS = (
    'company_name', 'contact_name', 'address_city', 'address_state',
    'address_street', 'notes', 'industry', 'contact_position',
)


def _create_issue(
    scan: CleaningScan,
    *,
    entity_object_id: str,
    issue_type: str,
    severity: str,
    field_name: str,
    message: str,
    raw_value: str = '',
    suggested_fix: str = '',
) -> DataQualityIssue:
    return DataQualityIssue(
        scan=scan,
        entity=scan.entity,
        entity_object_id=str(entity_object_id or ''),
        issue_type=issue_type,
        severity=severity,
        field_name=field_name,
        message=message,
        raw_value=(raw_value or '')[:512],
        suggested_fix=suggested_fix,
    )


def _normalize_for_probable_dup(value: str | None) -> str:
    if not value:
        return ''
    return ''.join(c for c in value.strip().lower() if c.isalnum())


def scan_candidates_quality(
    triggered_by=None,
    *,
    limit: int | None = None,
    persist: bool = True,
) -> dict:
    """
    Escanea la colección de candidatos. Crea un CleaningScan y los
    DataQualityIssue asociados. Devuelve el resumen como dict.

    Si persist=False, devuelve el resumen sin tocar la BD (útil para
    consultas read-only desde el dashboard).
    """
    start = time.perf_counter()
    scan = CleaningScan(
        entity=ENTITY_CANDIDATE,
        status=JOB_STATUS_RUNNING,
        triggered_by=triggered_by,
        config={'limit': limit, 'persist': persist},
    )
    if persist:
        scan.save()

    issues: list[DataQualityIssue] = []
    type_counts: Counter[str] = Counter()
    severity_counts: Counter[str] = Counter()
    completeness_acc = 0.0
    total = 0

    email_groups: defaultdict[str, list[str]] = defaultdict(list)
    name_groups: defaultdict[str, list[str]] = defaultdict(list)

    try:
        qs = Candidate.objects.all()
        if limit:
            qs = qs[:limit]

        for cand in qs.iterator():
            total += 1
            cand_id = str(cand.pk)

            # Completitud sobre campos críticos
            present = sum(
                1 for f in CANDIDATE_CRITICAL_FIELDS
                if (getattr(cand, f, '') or '').strip()
            )
            completeness_acc += present / len(CANDIDATE_CRITICAL_FIELDS)

            # Campos críticos vacíos
            for field in CANDIDATE_CRITICAL_FIELDS:
                value = getattr(cand, field, '') or ''
                if not str(value).strip():
                    issues.append(_create_issue(
                        scan,
                        entity_object_id=cand_id,
                        issue_type=ISSUE_TYPE_MISSING_REQUIRED,
                        severity=ISSUE_SEVERITY_CRITICAL,
                        field_name=field,
                        message=f'Campo crítico «{field}» vacío.',
                        suggested_fix=f'Completa «{field}» en el candidato.',
                    ))
                    type_counts[ISSUE_TYPE_MISSING_REQUIRED] += 1
                    severity_counts[ISSUE_SEVERITY_CRITICAL] += 1

            # Email inválido
            email = (getattr(cand, 'email', '') or '').strip()
            if email and not is_valid_email(email):
                issues.append(_create_issue(
                    scan,
                    entity_object_id=cand_id,
                    issue_type=ISSUE_TYPE_INVALID_EMAIL,
                    severity=ISSUE_SEVERITY_ERROR,
                    field_name='email',
                    message='Email con formato inválido.',
                    raw_value=email,
                    suggested_fix='Corrige el email o márcalo como inactivo.',
                ))
                type_counts[ISSUE_TYPE_INVALID_EMAIL] += 1
                severity_counts[ISSUE_SEVERITY_ERROR] += 1

            # Phone sospechoso
            phone = (getattr(cand, 'phone', '') or '').strip()
            if phone and not is_valid_phone(phone):
                issues.append(_create_issue(
                    scan,
                    entity_object_id=cand_id,
                    issue_type=ISSUE_TYPE_INVALID_PHONE,
                    severity=ISSUE_SEVERITY_WARNING,
                    field_name='phone',
                    message='Teléfono con muy pocos dígitos.',
                    raw_value=phone,
                ))
                type_counts[ISSUE_TYPE_INVALID_PHONE] += 1
                severity_counts[ISSUE_SEVERITY_WARNING] += 1

            # Mojibake en campos de texto
            for field in CANDIDATE_TEXT_FIELDS:
                value = getattr(cand, field, '') or ''
                if value and detect_mojibake(value):
                    issues.append(_create_issue(
                        scan,
                        entity_object_id=cand_id,
                        issue_type=ISSUE_TYPE_MOJIBAKE,
                        severity=ISSUE_SEVERITY_WARNING,
                        field_name=field,
                        message='Caracteres mojibake detectados (probable UTF-8 mal decodificado).',
                        raw_value=str(value),
                        suggested_fix='Aplicar limpieza de encoding o re-importar el dato.',
                    ))
                    type_counts[ISSUE_TYPE_MOJIBAKE] += 1
                    severity_counts[ISSUE_SEVERITY_WARNING] += 1

            # Agrupar para dedupe
            if email:
                email_groups[email.lower()].append(cand_id)
            name_key = (
                _normalize_for_probable_dup(cand.first_name)
                + '|'
                + _normalize_for_probable_dup(cand.last_name)
            )
            if name_key.strip('|'):
                name_groups[name_key].append(cand_id)

        # Duplicados exactos por email
        for email_key, ids in email_groups.items():
            if len(ids) > 1:
                for cid in ids:
                    issues.append(_create_issue(
                        scan,
                        entity_object_id=cid,
                        issue_type=ISSUE_TYPE_DUPLICATE_EXACT,
                        severity=ISSUE_SEVERITY_ERROR,
                        field_name='email',
                        message=f'Email duplicado entre {len(ids)} candidatos: {email_key}.',
                        raw_value=email_key,
                        suggested_fix='Mergea o elimina los duplicados.',
                    ))
                    type_counts[ISSUE_TYPE_DUPLICATE_EXACT] += 1
                    severity_counts[ISSUE_SEVERITY_ERROR] += 1

        # Duplicados probables por nombre normalizado
        for name_key, ids in name_groups.items():
            if len(ids) > 1:
                # Evitar duplicar con exact si todos ya están marcados — no
                # importa, son señales complementarias.
                for cid in ids:
                    issues.append(_create_issue(
                        scan,
                        entity_object_id=cid,
                        issue_type=ISSUE_TYPE_DUPLICATE_PROBABLE,
                        severity=ISSUE_SEVERITY_INFO,
                        field_name='full_name',
                        message=f'Posible duplicado por nombre normalizado ({len(ids)} matches).',
                        raw_value=name_key,
                    ))
                    type_counts[ISSUE_TYPE_DUPLICATE_PROBABLE] += 1
                    severity_counts[ISSUE_SEVERITY_INFO] += 1

        if persist and issues:
            DataQualityIssue.objects.bulk_create(issues)

        completeness_pct = (completeness_acc / total * 100) if total else 100.0
        scan.total_records = total
        scan.issues_total = len(issues)
        scan.completeness_pct = round(completeness_pct, 2)
        scan.issue_counts_by_type = dict(type_counts)
        scan.issue_counts_by_severity = dict(severity_counts)
        scan.status = JOB_STATUS_COMPLETED
        scan.finished_at = timezone.now()
        scan.elapsed_seconds = round(time.perf_counter() - start, 3)
        if persist:
            scan.save()
    except Exception as exc:  # pragma: no cover
        scan.status = JOB_STATUS_FAILED
        scan.finished_at = timezone.now()
        scan.elapsed_seconds = round(time.perf_counter() - start, 3)
        if persist:
            scan.save()
        return {
            'scan_id': str(scan.pk) if persist else None,
            'error': str(exc),
            'status': scan.status,
        }

    return {
        'scan_id': str(scan.pk) if persist else None,
        'entity': scan.entity,
        'status': scan.status,
        'total_records': scan.total_records,
        'issues_total': scan.issues_total,
        'completeness_pct': scan.completeness_pct,
        'by_type': scan.issue_counts_by_type,
        'by_severity': scan.issue_counts_by_severity,
        'elapsed_seconds': scan.elapsed_seconds,
    }


def scan_clients_quality(
    triggered_by=None,
    *,
    limit: int | None = None,
    persist: bool = True,
) -> dict:
    """
    Versión más liviana del scan aplicada a Clients. Detecta los mismos
    tipos de problemas relevantes para esa entidad (sin email obligatorio).
    """
    start = time.perf_counter()
    scan = CleaningScan(
        entity=ENTITY_CLIENT,
        status=JOB_STATUS_RUNNING,
        triggered_by=triggered_by,
        config={'limit': limit, 'persist': persist},
    )
    if persist:
        scan.save()

    issues: list[DataQualityIssue] = []
    type_counts: Counter[str] = Counter()
    severity_counts: Counter[str] = Counter()
    completeness_acc = 0.0
    total = 0

    try:
        qs = Client.objects.all()
        if limit:
            qs = qs[:limit]

        for cl in qs.iterator():
            total += 1
            present = sum(
                1 for f in CLIENT_CRITICAL_FIELDS
                if (getattr(cl, f, '') or '').strip()
            )
            completeness_acc += present / len(CLIENT_CRITICAL_FIELDS)

            for field in CLIENT_CRITICAL_FIELDS:
                value = getattr(cl, field, '') or ''
                if not str(value).strip():
                    issues.append(_create_issue(
                        scan,
                        entity_object_id=str(cl.pk),
                        issue_type=ISSUE_TYPE_MISSING_REQUIRED,
                        severity=ISSUE_SEVERITY_CRITICAL,
                        field_name=field,
                        message=f'Campo crítico «{field}» vacío.',
                    ))
                    type_counts[ISSUE_TYPE_MISSING_REQUIRED] += 1
                    severity_counts[ISSUE_SEVERITY_CRITICAL] += 1

            for field in CLIENT_TEXT_FIELDS:
                value = getattr(cl, field, '') or ''
                if value and detect_mojibake(value):
                    issues.append(_create_issue(
                        scan,
                        entity_object_id=str(cl.pk),
                        issue_type=ISSUE_TYPE_MOJIBAKE,
                        severity=ISSUE_SEVERITY_WARNING,
                        field_name=field,
                        message='Caracteres mojibake detectados.',
                        raw_value=str(value),
                    ))
                    type_counts[ISSUE_TYPE_MOJIBAKE] += 1
                    severity_counts[ISSUE_SEVERITY_WARNING] += 1

        if persist and issues:
            DataQualityIssue.objects.bulk_create(issues)

        completeness_pct = (completeness_acc / total * 100) if total else 100.0
        scan.total_records = total
        scan.issues_total = len(issues)
        scan.completeness_pct = round(completeness_pct, 2)
        scan.issue_counts_by_type = dict(type_counts)
        scan.issue_counts_by_severity = dict(severity_counts)
        scan.status = JOB_STATUS_COMPLETED
        scan.finished_at = timezone.now()
        scan.elapsed_seconds = round(time.perf_counter() - start, 3)
        if persist:
            scan.save()
    except Exception as exc:  # pragma: no cover
        scan.status = JOB_STATUS_FAILED
        scan.finished_at = timezone.now()
        scan.elapsed_seconds = round(time.perf_counter() - start, 3)
        if persist:
            scan.save()
        return {
            'scan_id': str(scan.pk) if persist else None,
            'error': str(exc),
            'status': scan.status,
        }

    return {
        'scan_id': str(scan.pk) if persist else None,
        'entity': scan.entity,
        'status': scan.status,
        'total_records': scan.total_records,
        'issues_total': scan.issues_total,
        'completeness_pct': scan.completeness_pct,
        'by_type': scan.issue_counts_by_type,
        'by_severity': scan.issue_counts_by_severity,
        'elapsed_seconds': scan.elapsed_seconds,
    }
