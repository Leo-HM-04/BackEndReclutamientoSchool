from django.contrib import admin
from .models import Meeting, InterviewFeedback


class InterviewFeedbackInline(admin.TabularInline):
    model = InterviewFeedback
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'get_candidate_display', 'interview_type',
        'format', 'scheduled_at', 'status', 'created_by',
    ]
    list_filter = ['status', 'interview_type', 'format']
    search_fields = ['title', 'external_candidate_name', 'external_candidate_email']
    readonly_fields = ['teams_meeting_id', 'teams_join_url', 'created_at', 'updated_at']
    inlines = [InterviewFeedbackInline]
    ordering = ['-scheduled_at']


@admin.register(InterviewFeedback)
class InterviewFeedbackAdmin(admin.ModelAdmin):
    list_display = ['meeting', 'interviewer', 'overall_rating', 'recommendation', 'created_at']
    list_filter = ['recommendation']
    readonly_fields = ['created_at', 'updated_at']
