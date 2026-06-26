import base64
import json
import logging
import re
import time
from typing import Any

import requests
from django.conf import settings
from django.utils import timezone

from .models import CandidateProfessionalLicenseVerification
from .professional_license_service import (
    _mask_curp,
    _mask_license_number,
    _normalize_identity_text,
    _similarity,
)

logger = logging.getLogger(__name__)

_TOKEN_CACHE: dict[str, Any] = {
    'access_token': None,
    'expires_at': 0.0,
}


def _clean_string(value: Any) -> str:
    if value is None:
        return ''

    cleaned = re.sub(r'\s+', ' ', str(value)).strip()
    if not cleaned:
        return ''

    upper_cleaned = cleaned.upper()
    if upper_cleaned in {'NULL', 'NONE'} or upper_cleaned.startswith('DATO NO ENCONTRADO'):
        return ''

    return cleaned


def _repair_possible_mojibake(value: str) -> str:
    value = str(value or '')
    if 'Ã' not in value and 'Â' not in value:
        return value

    try:
        repaired = value.encode('latin1').decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError):
        return value

    return repaired


def _match_status(score: float) -> str:
    if score >= 92:
        return 'exact'
    if score >= 72:
        return 'partial'
    return 'mismatch'


def _decode_token_expiration(token: str) -> float:
    parts = token.split('.')
    if len(parts) < 2:
        return 0.0

    payload = parts[1]
    payload += '=' * (-len(payload) % 4)

    try:
        decoded = base64.urlsafe_b64decode(payload.encode('ascii'))
        data = json.loads(decoded.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        return 0.0

    exp = data.get('exp')
    if isinstance(exp, (int, float)):
        return float(exp)
    return 0.0


class SepProfessionalLicenseVerificationService:
    SEARCH_BY_DETAIL_PATH = '/solr/profesionista/consultar/byDetalle'
    AUTH_TOKEN_PATH = '/auth/token'

    def __init__(self):
        self.api_url = settings.SEP_RNP_API_URL.rstrip('/')
        self.token_api_url = settings.SEP_RNP_TOKEN_API_URL.rstrip('/')
        self.client_id = settings.SEP_RNP_CLIENT_ID
        self.api_key = settings.SEP_RNP_API_KEY
        self.timeout = settings.SEP_RNP_REQUEST_TIMEOUT
        self.fallback_token_ttl = settings.SEP_RNP_TOKEN_CACHE_SECONDS
        self.session = requests.Session()

    def verify_verification(self, verification_id: int) -> dict[str, Any]:
        verification = CandidateProfessionalLicenseVerification.objects.select_related(
            'candidate',
            'document',
        ).get(pk=verification_id)
        return self.verify_instance(verification)

    def verify_instance(self, verification: CandidateProfessionalLicenseVerification) -> dict[str, Any]:
        extracted_data = verification.extracted_data or {}
        professional_license_number = re.sub(r'\D', '', str(extracted_data.get('professional_license_number', '')))

        self._mark_attempt_started(verification)

        if not professional_license_number:
            comparison_summary = dict(verification.comparison_summary or {})
            comparison_summary['official_lookup'] = {
                'status': 'skipped_missing_license_number',
                'search_method': 'license_number',
                'result_count': 0,
            }
            verification.status = CandidateProfessionalLicenseVerification.STATUS_MANUAL_REVIEW
            verification.comparison_summary = comparison_summary
            verification.last_error = 'No hay número de cédula extraído para consulta oficial SEP.'
            verification.official_data = {}
            verification.verified_at = None
            verification.evidence_summary = self._append_evidence(
                verification.evidence_summary,
                'No se ejecutó la consulta oficial SEP porque no se detectó un número confiable de cédula.',
            )
            verification.save(
                update_fields=[
                    'status',
                    'comparison_summary',
                    'last_error',
                    'official_data',
                    'verified_at',
                    'evidence_summary',
                    'updated_at',
                ],
            )
            return {'verification_id': verification.pk, 'status': verification.status}

        official_results = self.search_by_license_number(professional_license_number)
        if not official_results:
            comparison_summary = dict(verification.comparison_summary or {})
            comparison_summary['official_lookup'] = {
                'status': 'not_found',
                'search_method': 'license_number',
                'result_count': 0,
                'license_number': _mask_license_number(professional_license_number),
            }
            verification.status = CandidateProfessionalLicenseVerification.STATUS_NOT_FOUND
            verification.official_data = {}
            verification.comparison_summary = comparison_summary
            verification.last_error = ''
            verification.verified_at = None
            verification.evidence_summary = self._append_evidence(
                verification.evidence_summary,
                f'SEP/RNP no devolvió resultados para la cédula {_mask_license_number(professional_license_number)}.',
            )
            verification.save(
                update_fields=[
                    'status',
                    'official_data',
                    'comparison_summary',
                    'last_error',
                    'verified_at',
                    'evidence_summary',
                    'updated_at',
                ],
            )
            return {'verification_id': verification.pk, 'status': verification.status}

        official_data = self._normalize_official_record(official_results[0])
        official_lookup_summary = self._build_official_lookup_summary(
            verification,
            official_data,
            professional_license_number,
            len(official_results),
        )

        comparison_summary = dict(verification.comparison_summary or {})
        comparison_summary['official_lookup'] = official_lookup_summary
        verification.official_data = official_data
        verification.comparison_summary = comparison_summary
        verification.status = self._resolve_status(official_lookup_summary)
        verification.last_error = ''
        verification.verified_at = (
            timezone.now()
            if verification.status == CandidateProfessionalLicenseVerification.STATUS_VERIFIED
            else None
        )
        verification.evidence_summary = self._append_evidence(
            verification.evidence_summary,
            self._build_evidence_summary(verification, official_data, official_lookup_summary),
        )
        verification.save(
            update_fields=[
                'official_data',
                'comparison_summary',
                'status',
                'last_error',
                'verified_at',
                'evidence_summary',
                'updated_at',
            ],
        )

        logger.info(
            'Consulta SEP completada: verification_id=%s status=%s license=%s',
            verification.pk,
            verification.status,
            _mask_license_number(professional_license_number),
        )

        return {
            'verification_id': verification.pk,
            'status': verification.status,
            'official_result_count': len(official_results),
        }

    def search_by_license_number(self, professional_license_number: str) -> list[dict[str, Any]]:
        token = self._get_access_token()
        response = self.session.post(
            f'{self.api_url}{self.SEARCH_BY_DETAIL_PATH}',
            headers={
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json',
            },
            json={'numCedula': professional_license_number},
            timeout=self.timeout,
        )
        response.raise_for_status()

        data = response.json()
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if isinstance(data, dict) and data:
            return [data]
        return []

    def _get_access_token(self) -> str:
        now = time.time()
        cached_token = _TOKEN_CACHE.get('access_token')
        cached_expiration = float(_TOKEN_CACHE.get('expires_at') or 0.0)

        if cached_token and cached_expiration - 30 > now:
            return str(cached_token)

        response = self.session.get(
            f'{self.token_api_url}{self.AUTH_TOKEN_PATH}',
            headers={
                'X-Client-Id': self.client_id,
                'X-API-Key': self.api_key,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        access_token = data.get('access_token')
        if not access_token:
            raise ValueError('La API SEP/RNP no devolvió un access_token utilizable.')

        expires_at = _decode_token_expiration(access_token)
        if not expires_at:
            expires_at = now + self.fallback_token_ttl

        _TOKEN_CACHE['access_token'] = access_token
        _TOKEN_CACHE['expires_at'] = expires_at
        return access_token

    def _normalize_official_record(self, record: dict[str, Any]) -> dict[str, Any]:
        normalized: dict[str, Any] = {}
        for key, value in record.items():
            if isinstance(value, str):
                normalized[key] = _clean_string(_repair_possible_mojibake(value))
            else:
                normalized[key] = value

        normalized['cedula'] = re.sub(r'\D', '', str(normalized.get('cedula') or ''))
        normalized['curp'] = _clean_string(normalized.get('curp')).upper()
        normalized['nombreCompleto'] = ' '.join(
            part
            for part in [
                normalized.get('nombre'),
                normalized.get('primerApellido'),
                normalized.get('segundoApellido'),
            ]
            if part
        ).strip()
        return normalized

    def _build_official_lookup_summary(
        self,
        verification: CandidateProfessionalLicenseVerification,
        official_data: dict[str, Any],
        professional_license_number: str,
        result_count: int,
    ) -> dict[str, Any]:
        extracted_data = verification.extracted_data or {}
        candidate = verification.candidate

        official_name = official_data.get('nombreCompleto', '')
        candidate_name = candidate.full_name
        extracted_name = str(extracted_data.get('full_name') or '')

        candidate_name_score = round(_similarity(candidate_name, official_name) * 100, 2)
        extracted_name_score = round(_similarity(extracted_name, official_name) * 100, 2)
        profession_score = round(
            _similarity(
                str(extracted_data.get('profession') or candidate.degree or ''),
                str(official_data.get('profesion') or ''),
            ) * 100,
            2,
        )
        institution_score = round(
            _similarity(
                str(extracted_data.get('institution') or candidate.university or ''),
                str(official_data.get('institucion') or ''),
            ) * 100,
            2,
        )

        official_curp = str(official_data.get('curp') or '')
        extracted_curp = str(extracted_data.get('curp') or '')
        if extracted_curp and official_curp:
            curp_status = 'exact' if _normalize_identity_text(extracted_curp) == _normalize_identity_text(official_curp) else 'mismatch'
        elif extracted_curp:
            curp_status = 'not_available_officially'
        else:
            curp_status = 'missing_extracted'

        official_license_match = 'exact' if official_data.get('cedula') == professional_license_number else 'mismatch'

        return {
            'status': 'found',
            'search_method': 'license_number',
            'result_count': result_count,
            'license_number': _mask_license_number(professional_license_number),
            'official_license_match': official_license_match,
            'candidate_name_match': {
                'status': _match_status(candidate_name_score),
                'score': candidate_name_score,
                'candidate_name': candidate_name,
                'official_name': official_name,
            },
            'extracted_name_match': {
                'status': _match_status(extracted_name_score) if extracted_name else 'missing',
                'score': extracted_name_score,
                'document_name': extracted_name,
                'official_name': official_name,
            },
            'curp_match': {
                'status': curp_status,
                'document_curp': _mask_curp(extracted_curp) if extracted_curp else '',
                'official_curp': _mask_curp(official_curp) if official_curp else '',
            },
            'profession_match': {
                'score': profession_score,
                'status': _match_status(profession_score) if official_data.get('profesion') else 'missing_official',
                'official_profession': official_data.get('profesion', ''),
            },
            'institution_match': {
                'score': institution_score,
                'status': _match_status(institution_score) if official_data.get('institucion') else 'missing_official',
                'official_institution': official_data.get('institucion', ''),
            },
        }

    def _resolve_status(self, official_lookup_summary: dict[str, Any]) -> str:
        if official_lookup_summary.get('status') == 'not_found':
            return CandidateProfessionalLicenseVerification.STATUS_NOT_FOUND

        if official_lookup_summary.get('official_license_match') != 'exact':
            return CandidateProfessionalLicenseVerification.STATUS_MISMATCH

        if official_lookup_summary.get('candidate_name_match', {}).get('status') == 'mismatch':
            return CandidateProfessionalLicenseVerification.STATUS_MISMATCH

        if official_lookup_summary.get('curp_match', {}).get('status') == 'mismatch':
            return CandidateProfessionalLicenseVerification.STATUS_MISMATCH

        return CandidateProfessionalLicenseVerification.STATUS_VERIFIED

    def _mark_attempt_started(self, verification: CandidateProfessionalLicenseVerification) -> None:
        verification.attempt_count += 1
        verification.last_attempt_at = timezone.now()
        verification.save(update_fields=['attempt_count', 'last_attempt_at', 'updated_at'])

    def _build_evidence_summary(
        self,
        verification: CandidateProfessionalLicenseVerification,
        official_data: dict[str, Any],
        official_lookup_summary: dict[str, Any],
    ) -> str:
        status = self._resolve_status(official_lookup_summary)
        official_name = official_data.get('nombreCompleto', 'SIN NOMBRE')
        license_mask = official_lookup_summary.get('license_number') or _mask_license_number(official_data.get('cedula', ''))

        if status == CandidateProfessionalLicenseVerification.STATUS_VERIFIED:
            return (
                f'SEP/RNP confirmó la cédula {license_mask} a nombre de {official_name}. '
                f'Profesión oficial: {official_data.get("profesion") or "No disponible"}. '
                f'Institución oficial: {official_data.get("institucion") or "No disponible"}.'
            )

        if status == CandidateProfessionalLicenseVerification.STATUS_NOT_FOUND:
            return f'SEP/RNP no encontró registros oficiales para la cédula {license_mask}.'

        if status == CandidateProfessionalLicenseVerification.STATUS_MISMATCH:
            return (
                f'SEP/RNP sí encontró la cédula {license_mask}, pero el nombre oficial '
                f'{official_name} no coincide suficientemente con el candidato {verification.candidate.full_name}.'
            )

        return 'La consulta oficial SEP/RNP terminó en un estado no concluyente.'

    def _append_evidence(self, current_summary: str, new_summary: str) -> str:
        current_summary = (current_summary or '').strip()
        new_summary = (new_summary or '').strip()

        if not current_summary:
            return new_summary
        if not new_summary or new_summary in current_summary:
            return current_summary
        return f'{current_summary} {new_summary}'.strip()


def verify_professional_license_with_sep(verification_id: int) -> dict[str, Any]:
    return SepProfessionalLicenseVerificationService().verify_verification(verification_id)