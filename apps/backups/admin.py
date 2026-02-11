from django.contrib import admin
from .models import BackupLog


@admin.register(BackupLog)
class BackupLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'backup_type', 'operation', 'status', 'size_display', 'started_at', 'executed_by')
    list_filter = ('backup_type', 'operation', 'status')
    search_fields = ('file_name', 'notes')
    readonly_fields = ('hash_sha256', 'started_at', 'finished_at')
    ordering = ('-started_at',)
