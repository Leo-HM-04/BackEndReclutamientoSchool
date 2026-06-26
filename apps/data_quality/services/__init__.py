"""Servicios reutilizables del módulo Data Quality."""
from .null_strategies import NullStrategy, apply_null_strategy
from .validation import (
    ValidationIssue,
    validate_candidate_row,
    is_valid_email,
    is_valid_phone,
)
from .cleaning import (
    clean_text,
    detect_mojibake,
    normalize_email,
    normalize_phone,
)
from .quality_scan import scan_candidates_quality, scan_clients_quality
from .import_service import preview_import_file, run_import_job
from .kdd_pipeline import run_kdd_pipeline

__all__ = [
    'NullStrategy', 'apply_null_strategy',
    'ValidationIssue', 'validate_candidate_row',
    'is_valid_email', 'is_valid_phone',
    'clean_text', 'detect_mojibake', 'normalize_email', 'normalize_phone',
    'scan_candidates_quality', 'scan_clients_quality',
    'preview_import_file', 'run_import_job',
    'run_kdd_pipeline',
]
