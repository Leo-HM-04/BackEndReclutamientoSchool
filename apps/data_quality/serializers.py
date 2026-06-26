"""Serializers para los endpoints del módulo Data Quality."""
from rest_framework import serializers

from .models import (
    CleaningScan,
    DataQualityIssue,
    ImportJob,
    KDDRun,
)


class ImportJobSerializer(serializers.ModelSerializer):
    triggered_by_email = serializers.CharField(
        source='created_by.email', read_only=True, default=None,
    )

    class Meta:
        model = ImportJob
        fields = [
            'id', 'entity', 'status',
            'source_filename', 'source_format',
            'column_mapping', 'null_strategy', 'dedupe_policy',
            'rows_total', 'rows_created', 'rows_updated',
            'rows_skipped', 'rows_errors',
            'errors_summary',
            'created_at', 'started_at', 'finished_at', 'elapsed_seconds',
            'triggered_by_email',
        ]
        read_only_fields = fields


class CleaningScanSerializer(serializers.ModelSerializer):
    triggered_by_email = serializers.CharField(
        source='triggered_by.email', read_only=True, default=None,
    )

    class Meta:
        model = CleaningScan
        fields = [
            'id', 'entity', 'status',
            'total_records', 'issues_total', 'completeness_pct',
            'issue_counts_by_type', 'issue_counts_by_severity',
            'config',
            'started_at', 'finished_at', 'elapsed_seconds',
            'triggered_by_email',
        ]
        read_only_fields = fields


class DataQualityIssueSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataQualityIssue
        fields = [
            'id', 'scan', 'import_job',
            'entity', 'entity_object_id', 'row_number',
            'issue_type', 'severity', 'field_name',
            'message', 'suggested_fix', 'raw_value',
            'resolved', 'resolved_at', 'created_at',
        ]
        read_only_fields = fields


class KDDRunSerializer(serializers.ModelSerializer):
    triggered_by_email = serializers.CharField(
        source='triggered_by.email', read_only=True, default=None,
    )

    class Meta:
        model = KDDRun
        fields = [
            'id', 'entity', 'algorithm', 'status',
            'null_strategy', 'params',
            'step_results', 'summary',
            'started_at', 'finished_at', 'elapsed_seconds',
            'triggered_by_email',
        ]
        read_only_fields = fields
