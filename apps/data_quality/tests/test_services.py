"""
Tests unitarios para los servicios del módulo Data Quality.

No dependen de MongoDB ni del runner de Django — son pruebas puras
sobre lógica de servicios, ejecutables con pytest sin DB.
"""
import io

import pytest

from apps.data_quality.services.cleaning import (
    clean_text, detect_mojibake, normalize_email, normalize_phone,
    normalize_skills, safe_float, safe_int,
)
from apps.data_quality.services.null_strategies import (
    NullStrategy, apply_null_strategy,
)
from apps.data_quality.services.validation import (
    is_valid_email, is_valid_phone, validate_candidate_row,
)
from apps.data_quality.services.import_service import (
    _auto_map, _read_csv, preview_import_file,
)


# ── cleaning ──

class TestCleaning:
    def test_trim_and_whitespace(self):
        assert clean_text('  hola   mundo  ') == 'hola mundo'

    def test_preserves_accents(self):
        assert clean_text(' Médico ') == 'Médico'

    def test_strips_invisible(self):
        # zero-width space
        text = 'a​b'
        assert clean_text(text) == 'ab'

    def test_handles_none(self):
        assert clean_text(None) == ''
        assert clean_text('') == ''

    def test_detect_mojibake_positive(self):
        assert detect_mojibake('TÃ©cnico') is True
        assert detect_mojibake('IngenierÃ­a') is True

    def test_detect_mojibake_negative(self):
        assert detect_mojibake('Técnico') is False
        assert detect_mojibake('') is False
        assert detect_mojibake(None) is False

    def test_normalize_email(self):
        assert normalize_email(' Foo@Bar.COM ') == 'foo@bar.com'

    def test_normalize_phone(self):
        assert normalize_phone(' +52 (55) 1234-5678 ') == '+525512345678'
        assert normalize_phone('5555555555') == '5555555555'
        assert normalize_phone('') == ''

    def test_safe_int(self):
        assert safe_int('5') == 5
        assert safe_int('5.7') == 5
        assert safe_int(None) == 0
        assert safe_int('abc', default=-1) == -1

    def test_safe_float(self):
        assert safe_float('3.14') == 3.14
        assert safe_float(None) == 0.0
        assert safe_float('nope', default=1.0) == 1.0

    def test_normalize_skills(self):
        assert normalize_skills('Python, SQL, Python') == ['python', 'sql']
        assert normalize_skills(['Java', ' java ', 'Go']) == ['java', 'go']
        assert normalize_skills('') == []


# ── validation ──

class TestValidation:
    def test_email_valid_cases(self):
        assert is_valid_email('foo@bar.com')
        assert is_valid_email('a.b+tag@sub.example.co')

    def test_email_invalid_cases(self):
        assert not is_valid_email('foo')
        assert not is_valid_email('foo@')
        assert not is_valid_email('@bar.com')
        assert not is_valid_email('')
        assert not is_valid_email(None)

    def test_phone_valid_cases(self):
        assert is_valid_phone('5551234567')
        assert is_valid_phone('+52 55 1234 5678')

    def test_phone_invalid_cases(self):
        assert not is_valid_phone('123')
        assert not is_valid_phone('')
        assert not is_valid_phone(None)

    def test_validate_candidate_critical_missing(self):
        issues = validate_candidate_row({'first_name': '', 'last_name': 'X', 'email': 'a@b.com'})
        kinds = {i.issue_type for i in issues}
        assert 'missing_required' in kinds

    def test_validate_candidate_invalid_email(self):
        issues = validate_candidate_row(
            {'first_name': 'A', 'last_name': 'B', 'email': 'no-arroba'}
        )
        assert any(i.issue_type == 'invalid_email' for i in issues)

    def test_validate_candidate_years_out_of_range(self):
        issues = validate_candidate_row(
            {'first_name': 'A', 'last_name': 'B', 'email': 'a@b.com',
             'years_of_experience': 999}
        )
        assert any(i.issue_type == 'out_of_range' for i in issues)

    def test_validate_candidate_clean_row(self):
        issues = validate_candidate_row({
            'first_name': 'Ana', 'last_name': 'García', 'email': 'ana@x.com',
            'phone': '5551234567', 'years_of_experience': 5,
        })
        assert issues == []


# ── null strategies ──

class TestNullStrategies:
    def setup_method(self):
        self.rows = [
            {'first_name': 'Ana', 'last_name': 'A', 'email': 'a@a.com'},
            {'first_name': '', 'last_name': 'B', 'email': 'b@a.com'},
            {'first_name': 'Carlos', 'last_name': None, 'email': 'c@a.com'},
        ]
        self.critical = ['first_name', 'last_name', 'email']

    def test_drop_strategy_removes_nulls(self):
        result = apply_null_strategy(
            self.rows, critical_fields=self.critical, strategy=NullStrategy.DROP,
        )
        assert len(result.rows) == 1
        assert result.dropped_count == 2

    def test_keep_strategy_flags_rows(self):
        result = apply_null_strategy(
            self.rows, critical_fields=self.critical, strategy=NullStrategy.KEEP,
        )
        assert len(result.rows) == 3
        assert result.flagged_rows == 2
        assert '_null_fields' in result.rows[1]

    def test_impute_strategy_fills_defaults(self):
        result = apply_null_strategy(
            self.rows, critical_fields=self.critical,
            strategy=NullStrategy.IMPUTE,
            defaults={'first_name': 'N/D', 'last_name': 'N/D'},
        )
        assert result.rows[1]['first_name'] == 'N/D'
        assert result.rows[2]['last_name'] == 'N/D'
        assert result.imputed_fields == {'first_name': 1, 'last_name': 1}

    def test_strategy_accepts_string(self):
        result = apply_null_strategy(
            self.rows, critical_fields=self.critical, strategy='drop_nulls',
        )
        assert result.dropped_count == 2


# ── import service ──

class TestImportPreview:
    def test_auto_map_finds_canonical(self):
        headers = ['Nombre', 'Apellido', 'Email', 'Teléfono', 'Otro']
        m = _auto_map(headers)
        assert m['Nombre'] == 'first_name'
        assert m['Apellido'] == 'last_name'
        assert m['Email'] == 'email'
        assert m['Teléfono'] == 'phone'
        assert 'Otro' not in m

    def test_csv_preview_returns_headers_and_rows(self):
        csv_content = (
            'first_name,last_name,email\n'
            'Ana,García,ana@x.com\n'
            'Luis,López,luis@x.com\n'
        )
        f = io.BytesIO(csv_content.encode('utf-8'))
        preview = preview_import_file(f, source_format='csv', sample_size=5)
        assert preview['total_rows'] == 2
        assert preview['headers'] == ['first_name', 'last_name', 'email']
        assert preview['suggested_mapping']['email'] == 'email'
        assert len(preview['sample_rows']) == 2

    def test_csv_with_bom_is_handled(self):
        # Excel guarda CSVs con BOM. Debe leerse igual.
        raw = '﻿first_name,email\nAna,a@x.com\n'.encode('utf-8')
        f = io.BytesIO(raw)
        preview = preview_import_file(f, source_format='csv')
        assert 'first_name' in preview['headers']

    def test_unknown_format_raises(self):
        with pytest.raises(ValueError):
            preview_import_file(io.BytesIO(b''), source_format='xml')
