from django.contrib import admin
from .models import InterviewSession


@admin.register(InterviewSession)
class InterviewSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'meeting', 'candidate_name', 'status', 'created_at', 'expires_at']
    list_filter = ['status']
    search_fields = ['candidate_name', 'meeting__title']
    readonly_fields = ['token', 'created_at', 'started_at', 'completed_at', 'transcript']
