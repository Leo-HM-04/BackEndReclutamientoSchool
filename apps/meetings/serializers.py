"""
Serializers para el módulo de Reuniones
"""
import re

from rest_framework import serializers
from django.contrib.auth import get_user_model

from apps.interviews.gemini_questions import QUESTION_COUNT, normalize_custom_questions

from .models import Meeting, InterviewFeedback

User = get_user_model()


class InterviewerSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'avatar']

    def get_full_name(self, obj):
        return f'{obj.first_name} {obj.last_name}'.strip() or obj.email


class InterviewFeedbackSerializer(serializers.ModelSerializer):
    interviewer_name = serializers.SerializerMethodField()
    recommendation_display = serializers.CharField(
        source='get_recommendation_display', read_only=True
    )

    class Meta:
        model = InterviewFeedback
        fields = [
            'id', 'meeting', 'interviewer', 'interviewer_name',
            'overall_rating', 'technical_score', 'soft_skills_score',
            'communication_score', 'recommendation', 'recommendation_display',
            'strengths', 'weaknesses', 'notes',
            'is_ai_generated',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_interviewer_name(self, obj):
        return f'{obj.interviewer.first_name} {obj.interviewer.last_name}'.strip() or obj.interviewer.email

    def validate_overall_rating(self, value):
        if not 1 <= value <= 10:
            raise serializers.ValidationError('La calificación debe estar entre 1 y 10.')
        return value

    def validate(self, data):
        for field in ['technical_score', 'soft_skills_score', 'communication_score']:
            val = data.get(field)
            if val is not None and not (1 <= val <= 10):
                raise serializers.ValidationError({field: 'Debe estar entre 1 y 10.'})
        return data


class MeetingListSerializer(serializers.ModelSerializer):
    """Serializer ligero para listados."""
    candidate_name = serializers.SerializerMethodField()
    candidate_email = serializers.SerializerMethodField()
    profile_title = serializers.SerializerMethodField()
    interviewers_data = InterviewerSerializer(source='interviewers', many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    interview_type_display = serializers.CharField(source='get_interview_type_display', read_only=True)
    format_display = serializers.CharField(source='get_format_display', read_only=True)
    join_url = serializers.ReadOnlyField()
    feedbacks_count = serializers.SerializerMethodField()

    class Meta:
        model = Meeting
        fields = [
            'id', 'title', 'status', 'status_display',
            'interview_type', 'interview_type_display',
            'format', 'format_display',
            'scheduled_at', 'duration_minutes',
            'candidate_name', 'candidate_email',
            'profile_title', 'interviewers_data',
            'join_url', 'teams_join_meeting_id', 'location',
            'feedbacks_count',
            'created_at',
        ]

    def get_candidate_name(self, obj):
        return obj.get_candidate_display()

    def get_candidate_email(self, obj):
        return obj.get_candidate_email()

    def get_profile_title(self, obj):
        if obj.profile_id:
            return obj.profile.position_title
        if obj.candidate_profile_id and obj.candidate_profile.profile_id:
            return obj.candidate_profile.profile.position_title
        return None

    def get_feedbacks_count(self, obj):
        return obj.feedbacks.count()


class MeetingDetailSerializer(serializers.ModelSerializer):
    """Serializer completo para detalle/creación/edición."""
    candidate_name = serializers.SerializerMethodField()
    candidate_email = serializers.SerializerMethodField()
    profile_title = serializers.SerializerMethodField()
    interviewers_data = InterviewerSerializer(source='interviewers', many=True, read_only=True)
    interviewers = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_active=True),
        many=True,
        write_only=True,
        required=False,
    )
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    interview_type_display = serializers.CharField(source='get_interview_type_display', read_only=True)
    format_display = serializers.CharField(source='get_format_display', read_only=True)
    join_url = serializers.ReadOnlyField()
    feedbacks = InterviewFeedbackSerializer(many=True, read_only=True)
    created_by_name = serializers.SerializerMethodField()
    teams_configured = serializers.SerializerMethodField()
    bot_custom_questions = serializers.ListField(
        child=serializers.CharField(max_length=300, trim_whitespace=True),
        required=False,
        allow_empty=True,
    )

    class Meta:
        model = Meeting
        fields = [
            'id', 'title',
            'candidate_profile', 'external_candidate_name', 'external_candidate_email',
            'profile',
            'interviewers', 'interviewers_data',
            'interview_type', 'interview_type_display',
            'format', 'format_display',
            'status', 'status_display',
            'scheduled_at', 'duration_minutes',
            'location', 'teams_join_url', 'teams_join_meeting_id', 'manual_video_url', 'join_url',
            'preparation_notes', 'bot_custom_questions', 'transcription',
            'ai_analysis_status', 'ai_analysis_result',
            'feedbacks',
            'candidate_name', 'candidate_email', 'profile_title',
            'created_by', 'created_by_name',
            'teams_configured',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'teams_meeting_id', 'teams_join_url', 'teams_join_meeting_id',
            'ai_analysis_status', 'ai_analysis_result',
            'reminder_sent_24h', 'reminder_sent_1h',
            'created_by', 'created_at', 'updated_at',
        ]

    def get_candidate_name(self, obj):
        return obj.get_candidate_display()

    def get_candidate_email(self, obj):
        return obj.get_candidate_email()

    def get_profile_title(self, obj):
        if obj.profile_id:
            return obj.profile.position_title
        if obj.candidate_profile_id and obj.candidate_profile.profile_id:
            return obj.candidate_profile.profile.position_title
        return None

    def get_created_by_name(self, obj):
        if obj.created_by:
            return f'{obj.created_by.first_name} {obj.created_by.last_name}'.strip() or obj.created_by.email
        return None

    def get_teams_configured(self, obj):
        from .teams_service import teams_is_configured
        return teams_is_configured()

    def validate(self, data):
        cp = data.get('candidate_profile', self.instance.candidate_profile if self.instance else None)
        ext_name = data.get('external_candidate_name', getattr(self.instance, 'external_candidate_name', ''))
        ext_email = data.get('external_candidate_email', getattr(self.instance, 'external_candidate_email', ''))

        if not cp and not (ext_name and ext_email):
            raise serializers.ValidationError(
                'Debes asociar una aplicación candidato-perfil existente, '
                'o proporcionar nombre y email del candidato externo.'
            )
        return data

    def validate_bot_custom_questions(self, value):
        interview_type = (
            self.initial_data.get('interview_type')
            or getattr(self.instance, 'interview_type', Meeting.TYPE_HR)
        )
        cleaned = normalize_custom_questions(value)
        max_custom_questions = max(1, QUESTION_COUNT.get(interview_type, 7) - 2)

        if len(cleaned) > max_custom_questions:
            raise serializers.ValidationError(
                f'Puedes agregar hasta {max_custom_questions} preguntas personalizadas '
                f'para una entrevista de tipo "{interview_type}".'
            )

        for question in cleaned:
            if re.search(r'\?{2,}', question):
                raise serializers.ValidationError('Las preguntas contienen signos repetidos o formato inválido.')

        return cleaned
