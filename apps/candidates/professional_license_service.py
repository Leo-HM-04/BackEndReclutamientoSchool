import logging
import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any, Optional

from apps.documents.document_validation_service import DocumentValidationService

from .models import CandidateDocument, CandidateProfessionalLicenseVerification

logger = logging.getLogger(__name__)


def _normalize_identity_text(value: str) -> str:
    value = str(value or '').upper()
    normalized = unicodedata.normalize('NFKD', value)
    normalized = ''.join(char for char in normalized if not unicodedata.combining(char))
    normalized = re.sub(r'[^A-Z0-9\s]', ' ', normalized)
    return re.sub(r'\s+', ' ', normalized).strip()


def _clean_extracted_value(value: str, max_length: int = 160) -> str:
    cleaned = re.sub(r'\s+', ' ', str(value or '')).strip(' :-\n\t')
    cleaned = re.sub(
        r'\b(?:CURP|PROFESI[OÓ]N|INSTITUCI[OÓ]N|SECRETAR[IÍ]A|SEP|DIRECCI[OÓ]N|REGISTRO)\b.*$',
        '',
        cleaned,
        flags=re.IGNORECASE,
    ).strip(' :-\n\t')
    return cleaned[:max_length]


def _mask_license_number(value: str) -> str:
    value = re.sub(r'\D', '', str(value or ''))
    if len(value) < 4:
        return '****'
    return '****' + value[-4:]


def _mask_curp(value: str) -> str:
    value = re.sub(r'\s+', '', str(value or '').upper())
    if len(value) != 18:
        return '**************'
    return value[:4] + '**********' + value[-4:]


def _similarity(left: str, right: str) -> float:
    if not left or not right:
        return 0.0
    return SequenceMatcher(None, _normalize_identity_text(left), _normalize_identity_text(right)).ratio()


class ProfessionalLicenseExtractionService:
    LICENSE_NUMBER_PATTERNS = [
        re.compile(r'(?:N[UÚ]MERO|NUMERO)(?:\s+DE)?\s+C[ÉE]DULA\b(?:\s+PROFESIONAL)?\s*[:#-]?\s*(\d{7,10})', re.IGNORECASE),
        re.compile(r'C[ÉE]DULA\b(?:\s+PROFESIONAL)?\s*[:#-]?\s*(\d{7,10})', re.IGNORECASE),
    ]
    NAME_PATTERNS = [
        re.compile(r'\bNOMBRE(?:S)?\b(?:\s+DEL\s+PROFESIONISTA)?\s*[:#-]?\s*([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\s]{5,120})', re.IGNORECASE),
    ]
    PROFESSION_PATTERNS = [
        re.compile(r'\bPROFESI[ÓO]N\b\s*[:#-]?\s*([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\s]{4,120})', re.IGNORECASE),
    ]
    INSTITUTION_PATTERNS = [
        re.compile(r'\bINSTITUCI[ÓO]N\b(?:\s+EDUCATIVA)?\s*[:#-]?\s*([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\s]{4,160})', re.IGNORECASE),
    ]
    CURP_PATTERN = re.compile(r'[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d', re.IGNORECASE)

    def __init__(self):
        self.document_validation_service = DocumentValidationService()

    def process_verification(self, verification_id: int) -> dict[str, Any]:
        verification = CandidateProfessionalLicenseVerification.objects.select_related(
            'candidate',
            'document',
        ).get(pk=verification_id)
        return self.process_instance(verification)

    def process_instance(self, verification: CandidateProfessionalLicenseVerification) -> dict[str, Any]:
        document = verification.document
        if document.document_type != CandidateDocument.DOCUMENT_TYPE_CEDULA_PROFESIONAL:
            verification.status = CandidateProfessionalLicenseVerification.STATUS_MANUAL_REVIEW
            verification.last_error = 'El documento asociado no es una cédula profesional.'
            verification.evidence_summary = 'No se ejecutó extracción porque el documento no corresponde al tipo cédula profesional.'
            verification.save(update_fields=['status', 'last_error', 'evidence_summary', 'updated_at'])
            return {'verification_id': verification.pk, 'status': verification.status}

        if not document.file:
            verification.status = CandidateProfessionalLicenseVerification.STATUS_ERROR
            verification.last_error = 'El documento no tiene archivo asociado.'
            verification.evidence_summary = 'No fue posible extraer datos porque el archivo de la cédula no existe o no está accesible.'
            verification.save(update_fields=['status', 'last_error', 'evidence_summary', 'updated_at'])
            return {'verification_id': verification.pk, 'status': verification.status}

        text, ocr_confidence = self.document_validation_service.extract_text_from_file(document.file.path)
        text_length = len(text.strip())

        if not text_length:
            verification.status = CandidateProfessionalLicenseVerification.STATUS_ERROR
            verification.last_error = 'OCR no pudo extraer texto legible de la cédula profesional.'
            verification.evidence_summary = 'OCR no devolvió texto utilizable. Se requiere revisión manual del archivo subido.'
            comparison_summary = dict(verification.comparison_summary or {})
            comparison_summary['extraction'] = {
                'status': 'error',
                'ocr_confidence': round(ocr_confidence, 2),
                'text_length': text_length,
            }
            verification.comparison_summary = comparison_summary
            verification.save(update_fields=['status', 'last_error', 'evidence_summary', 'comparison_summary', 'updated_at'])
            return {'verification_id': verification.pk, 'status': verification.status}

        extracted_data = self._extract_fields(text, ocr_confidence)
        comparison_summary = dict(verification.comparison_summary or {})
        comparison_summary['extraction'] = self._build_comparison_summary(verification, extracted_data, ocr_confidence, text_length)
        verification.extracted_data = extracted_data
        verification.comparison_summary = comparison_summary
        verification.last_error = ''
        verification.evidence_summary = self._build_evidence_summary(extracted_data, comparison_summary['extraction'])
        verification.status = self._resolve_status(extracted_data, comparison_summary['extraction'])
        verification.save(
            update_fields=['extracted_data', 'comparison_summary', 'evidence_summary', 'status', 'last_error', 'updated_at'],
        )

        logger.info(
            'Extracción de cédula completada: verification_id=%s status=%s license=%s',
            verification.pk,
            verification.status,
            _mask_license_number(extracted_data.get('professional_license_number', '')),
        )

        return {
            'verification_id': verification.pk,
            'status': verification.status,
            'professional_license_number': extracted_data.get('professional_license_number'),
            'name_match_status': comparison_summary['extraction']['name_match']['status'],
        }

    def _extract_fields(self, text: str, ocr_confidence: float) -> dict[str, Any]:
        license_number = self._extract_first_match(text, self.LICENSE_NUMBER_PATTERNS)
        curp_match = self.CURP_PATTERN.search(text)
        full_name = self._extract_first_match(text, self.NAME_PATTERNS)
        profession = self._extract_first_match(text, self.PROFESSION_PATTERNS)
        institution = self._extract_first_match(text, self.INSTITUTION_PATTERNS)

        if not license_number:
            license_candidates = re.findall(r'\b\d{7,10}\b', text)
            license_number = max(license_candidates, key=len) if license_candidates else ''

        return {
            'professional_license_number': re.sub(r'\D', '', license_number),
            'full_name': _clean_extracted_value(full_name, max_length=140),
            'curp': (curp_match.group(0).upper() if curp_match else ''),
            'profession': _clean_extracted_value(profession, max_length=140),
            'institution': _clean_extracted_value(institution, max_length=180),
            'ocr_confidence': round(ocr_confidence, 2),
            'text_length': len(text.strip()),
        }

    def _extract_first_match(self, text: str, patterns: list[re.Pattern[str]]) -> str:
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                return _clean_extracted_value(match.group(1))
        return ''

    def _build_comparison_summary(
        self,
        verification: CandidateProfessionalLicenseVerification,
        extracted_data: dict[str, Any],
        ocr_confidence: float,
        text_length: int,
    ) -> dict[str, Any]:
        candidate = verification.candidate
        candidate_name = candidate.full_name
        extracted_name = extracted_data.get('full_name', '')
        name_score = round(_similarity(candidate_name, extracted_name) * 100, 2)

        if not extracted_name:
            name_status = 'missing'
        elif name_score >= 92:
            name_status = 'exact'
        elif name_score >= 72:
            name_status = 'partial'
        else:
            name_status = 'mismatch'

        candidate_degree = candidate.degree or ''
        extracted_profession = extracted_data.get('profession', '')
        degree_score = round(_similarity(candidate_degree, extracted_profession) * 100, 2)
        if not candidate_degree or not extracted_profession:
            degree_status = 'missing'
        elif degree_score >= 72:
            degree_status = 'partial_or_better'
        else:
            degree_status = 'low_match'

        return {
            'status': 'ready_for_sep' if extracted_data.get('professional_license_number') else 'manual_review',
            'ocr_confidence': round(ocr_confidence, 2),
            'text_length': text_length,
            'name_match': {
                'status': name_status,
                'score': name_score,
                'candidate_name': candidate_name,
                'document_name': extracted_name,
            },
            'degree_match': {
                'status': degree_status,
                'score': degree_score,
                'candidate_degree': candidate_degree,
                'document_profession': extracted_profession,
            },
            'has_curp': bool(extracted_data.get('curp')),
            'has_institution': bool(extracted_data.get('institution')),
        }

    def _build_evidence_summary(self, extracted_data: dict[str, Any], comparison_summary: dict[str, Any]) -> str:
        parts = []

        if extracted_data.get('professional_license_number'):
            parts.append(f"Número detectado: {_mask_license_number(extracted_data['professional_license_number'])}.")
        else:
            parts.append('No se detectó un número confiable de cédula.')

        if extracted_data.get('full_name'):
            parts.append(f"Nombre OCR: {extracted_data['full_name']}.")

        if extracted_data.get('curp'):
            parts.append(f"CURP detectada: {_mask_curp(extracted_data['curp'])}.")

        if extracted_data.get('profession'):
            parts.append(f"Profesión OCR: {extracted_data['profession']}.")

        if extracted_data.get('institution'):
            parts.append(f"Institución OCR: {extracted_data['institution']}.")

        name_match = comparison_summary.get('name_match', {})
        if name_match.get('status') == 'exact':
            parts.append('El nombre coincide claramente con el candidato.')
        elif name_match.get('status') == 'partial':
            parts.append('El nombre coincide parcialmente con el candidato; conviene revisión ligera.')
        elif name_match.get('status') == 'mismatch':
            parts.append('El nombre OCR no coincide con el candidato y requiere revisión manual.')
        else:
            parts.append('No se pudo extraer un nombre confiable del documento.')

        return ' '.join(parts).strip()

    def _resolve_status(self, extracted_data: dict[str, Any], comparison_summary: dict[str, Any]) -> str:
        if not extracted_data.get('professional_license_number'):
            return CandidateProfessionalLicenseVerification.STATUS_MANUAL_REVIEW

        name_match_status = comparison_summary.get('name_match', {}).get('status')
        if name_match_status == 'mismatch':
            return CandidateProfessionalLicenseVerification.STATUS_MANUAL_REVIEW

        return CandidateProfessionalLicenseVerification.STATUS_EXTRACTED


def extract_professional_license_data(verification_id: int) -> dict[str, Any]:
    return ProfessionalLicenseExtractionService().process_verification(verification_id)