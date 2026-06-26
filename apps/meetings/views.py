"""
Vistas para el módulo de Reuniones
"""
import logging
from datetime import timedelta

import django.db.models as models
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import Meeting, InterviewFeedback
from .serializers import (
    MeetingListSerializer,
    MeetingDetailSerializer,
    InterviewFeedbackSerializer,
)

logger = logging.getLogger(__name__)


class MeetingViewSet(viewsets.ModelViewSet):
    """
    CRUD completo de reuniones/entrevistas.
    """
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'interview_type', 'format']
    search_fields = [
        'title',
        'external_candidate_name',
        'external_candidate_email',
        'candidate_profile__candidate__first_name',
        'candidate_profile__candidate__last_name',
        'candidate_profile__candidate__email',
    ]
    ordering_fields = ['scheduled_at', 'created_at', 'status']
    ordering = ['-scheduled_at']

    def get_queryset(self):
        user = self.request.user
        # Nota: MongoDB (django_mongodb_backend) no soporta prefetch_related().
        # Las relaciones M2M/reverse (interviewers, feedbacks) se cargan de forma
        # perezosa por el serializer.
        qs = Meeting.objects.select_related(
            'candidate_profile__candidate',
            'candidate_profile__profile',
            'profile',
            'created_by',
        )

        # Supervisores solo ven reuniones donde participan
        if getattr(user, 'role', None) == 'supervisor':
            qs = qs.filter(interviewers=user)

        # Filtros por fecha
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            qs = qs.filter(scheduled_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(scheduled_at__date__lte=date_to)

        # Filtro upcoming (próximas)
        upcoming = self.request.query_params.get('upcoming')
        if upcoming == 'true':
            qs = qs.filter(scheduled_at__gte=timezone.now(), status=Meeting.STATUS_SCHEDULED)

        # Filtro por perfil
        profile_id = self.request.query_params.get('profile_id')
        if profile_id:
            qs = qs.filter(
                models.Q(profile_id=profile_id) |
                models.Q(candidate_profile__profile_id=profile_id)
            )

        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return MeetingListSerializer
        return MeetingDetailSerializer

    def perform_create(self, serializer):
        """Crea la reunión y genera link de Teams si aplica."""
        meeting = serializer.save(created_by=self.request.user)
        self._create_teams_meeting(meeting)
        self._sync_candidate_profile_status(meeting)

    def perform_update(self, serializer):
        """Al reagendar, actualiza la reunión en Teams via PATCH (sin recrear)."""
        meeting = serializer.save()
        date_changed = 'scheduled_at' in serializer.validated_data

        if meeting.teams_meeting_id and (date_changed or 'title' in serializer.validated_data):
            self._update_teams_meeting(meeting)

    def perform_destroy(self, instance):
        """Elimina la reunión de Teams antes de borrar el registro."""
        if instance.teams_meeting_id:
            from .teams_service import delete_teams_meeting
            delete_teams_meeting(instance.teams_meeting_id)
        instance.delete()

    def _create_teams_meeting(self, meeting):
        """Crea reunión en Teams con grabación, transcripción y entrevistadores."""
        if meeting.format == Meeting.FORMAT_IN_PERSON:
            return
        try:
            from .teams_service import create_teams_meeting, teams_is_configured
            if not teams_is_configured():
                return
            end_dt = meeting.scheduled_at + timedelta(minutes=meeting.duration_minutes)
            # Recopilar emails de los entrevistadores del sistema
            interviewer_emails = list(
                meeting.interviewers.filter(is_active=True).values_list('email', flat=True)
            )
            result = create_teams_meeting(
                subject=meeting.title,
                start_dt=meeting.scheduled_at,
                end_dt=end_dt,
                interviewer_emails=interviewer_emails if interviewer_emails else None,
                allow_recording=True,
                allow_transcription=True,
                external_id=str(meeting.id),
            )
            meeting.teams_meeting_id = result['meeting_id']
            meeting.teams_join_url = result['join_url']
            meeting.teams_join_meeting_id = result.get('join_meeting_id', '')
            meeting.save(update_fields=['teams_meeting_id', 'teams_join_url', 'teams_join_meeting_id'])
        except Exception as exc:
            logger.warning('No se pudo crear reunión en Teams para meeting %s: %s', meeting.id, exc)

    def _update_teams_meeting(self, meeting):
        """Actualiza reunión en Teams via PATCH — preserva el join_url."""
        try:
            from .teams_service import update_teams_meeting
            end_dt = meeting.scheduled_at + timedelta(minutes=meeting.duration_minutes)
            result = update_teams_meeting(
                meeting_id=meeting.teams_meeting_id,
                subject=meeting.title,
                start_dt=meeting.scheduled_at,
                end_dt=end_dt,
            )
            # Actualizar URL por si cambió (Teams puede regenerarla al reagendar)
            if result.get('join_url'):
                meeting.teams_join_url = result['join_url']
            if result.get('join_meeting_id'):
                meeting.teams_join_meeting_id = result['join_meeting_id']
            meeting.save(update_fields=['teams_join_url', 'teams_join_meeting_id'])
        except Exception as exc:
            logger.warning('No se pudo actualizar reunión en Teams %s: %s', meeting.id, exc)

    def _sync_candidate_profile_status(self, meeting):
        """Actualiza el estado del CandidateProfile a 'interview_scheduled'."""
        cp = meeting.candidate_profile
        if cp and cp.status not in ('interview_scheduled', 'interviewed', 'offered', 'accepted'):
            cp.status = 'interview_scheduled'
            cp.interview_date = meeting.scheduled_at
            cp.save(update_fields=['status', 'interview_date'])

    # ── Acciones adicionales ───────────────────────────────────

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Marca la reunión como completada y dispara análisis IA de la transcripción."""
        meeting = self.get_object()
        if meeting.status == Meeting.STATUS_CANCELLED:
            return Response(
                {'error': 'No se puede completar una reunión cancelada.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        meeting.status = Meeting.STATUS_COMPLETED
        transcription = request.data.get('transcription', '').strip()
        update_fields = ['status']
        if transcription:
            meeting.transcription = transcription
            update_fields.append('transcription')
        meeting.save(update_fields=update_fields)

        # Actualizar estado de candidato a 'interviewed'
        cp = meeting.candidate_profile
        if cp and cp.status == 'interview_scheduled':
            cp.status = 'interviewed'
            cp.save(update_fields=['status'])

        # Siempre disparar análisis IA: la tarea descargará el transcript desde
        # Teams si no está guardado localmente.
        self._trigger_transcription_analysis(meeting)

        return Response(MeetingDetailSerializer(meeting, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancela la reunión."""
        meeting = self.get_object()
        reason = request.data.get('reason', '')
        meeting.status = Meeting.STATUS_CANCELLED
        if reason:
            meeting.preparation_notes = (meeting.preparation_notes or '') + f'\n[Cancelada: {reason}]'
        meeting.save(update_fields=['status', 'preparation_notes'])

        if meeting.teams_meeting_id:
            from .teams_service import delete_teams_meeting
            delete_teams_meeting(meeting.teams_meeting_id)

        return Response(MeetingDetailSerializer(meeting, context={'request': request}).data)

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Retorna las próximas reuniones (próximos 7 días)."""
        now = timezone.now()
        meetings = self.get_queryset().filter(
            scheduled_at__gte=now,
            scheduled_at__lte=now + timedelta(days=7),
            status=Meeting.STATUS_SCHEDULED,
        ).order_by('scheduled_at')[:10]
        return Response(MeetingListSerializer(meetings, many=True, context={'request': request}).data)

    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """Retorna reuniones en formato para calendario (month view)."""
        year = request.query_params.get('year', timezone.now().year)
        month = request.query_params.get('month', timezone.now().month)
        meetings = self.get_queryset().filter(
            scheduled_at__year=year,
            scheduled_at__month=month,
        )
        data = []
        for m in meetings:
            data.append({
                'id': m.id,
                'title': m.title,
                'start': m.scheduled_at.isoformat(),
                'end': (m.scheduled_at + timedelta(minutes=m.duration_minutes)).isoformat(),
                'status': m.status,
                'type': m.interview_type,
                'candidate': m.get_candidate_display(),
                'join_url': m.join_url,
            })
        return Response(data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Estadísticas del módulo de reuniones."""
        now = timezone.now()
        qs = self.get_queryset()
        return Response({
            'total': qs.count(),
            'scheduled': qs.filter(status=Meeting.STATUS_SCHEDULED).count(),
            'completed': qs.filter(status=Meeting.STATUS_COMPLETED).count(),
            'cancelled': qs.filter(status=Meeting.STATUS_CANCELLED).count(),
            'today': qs.filter(scheduled_at__date=now.date()).count(),
            'this_week': qs.filter(
                scheduled_at__gte=now,
                scheduled_at__lte=now + timedelta(days=7),
            ).count(),
            'pending_feedback': qs.filter(
                status=Meeting.STATUS_COMPLETED,
                feedbacks__isnull=True,
            ).distinct().count(),
        })

    def _trigger_transcription_analysis(self, meeting):
        """Dispara análisis IA de la transcripción en background (Gemini)."""
        try:
            from apps.ai_services.tasks import analyze_meeting_transcription_task
            meeting.ai_analysis_status = Meeting.AI_STATUS_PENDING
            meeting.save(update_fields=['ai_analysis_status'])
            analyze_meeting_transcription_task.delay(meeting.id)
            logger.info('Meeting %s: tarea IA encolada en Celery', meeting.id)
        except Exception as exc:
            logger.warning('No se pudo disparar análisis IA para meeting %s: %s', meeting.id, exc)

    @action(detail=True, methods=['post'])
    def analyze_transcript(self, request, pk=None):
        """
        Dispara manualmente el análisis IA de una reunión ya completada.
        Útil si el análisis falló, si Teams tardó en procesar el transcript,
        o si se quiere re-analizar después de editar la transcripción.
        """
        meeting = self.get_object()
        if meeting.status != Meeting.STATUS_COMPLETED:
            return Response(
                {'error': 'Solo se puede analizar reuniones completadas.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        self._trigger_transcription_analysis(meeting)
        return Response({
            'message': 'Análisis IA encolado. Los resultados estarán disponibles en unos minutos.',
            'ai_analysis_status': meeting.ai_analysis_status,
        })


class InterviewFeedbackViewSet(viewsets.ModelViewSet):
    """
    Gestión de feedback/evaluación post-entrevista.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = InterviewFeedbackSerializer

    def get_queryset(self):
        qs = InterviewFeedback.objects.select_related('meeting', 'interviewer')
        meeting_id = self.request.query_params.get('meeting')
        if meeting_id:
            qs = qs.filter(meeting_id=meeting_id)
        return qs

    def perform_create(self, serializer):
        # El entrevistador es el usuario actual si no se especifica
        if 'interviewer' not in serializer.validated_data:
            serializer.save(interviewer=self.request.user)
        else:
            serializer.save()
