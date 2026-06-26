"""
Vistas REST para el bot de entrevistas.

Endpoints:
  POST /api/interviews/sessions/                  — Crear sesión (requiere auth)
  GET  /api/interviews/sessions/{id}/             — Ver sesión (requiere auth)
  GET  /api/interviews/public/{token}/            — Info pública para el candidato (sin auth)
  GET  /api/interviews/sessions/?meeting={id}     — Listar sesiones de un meeting (requiere auth)

Nota MongoDB: los identificadores (meeting_id, pk de sesión) son ObjectId
(cadenas de 24 hex), por eso meeting_id se valida como CharField y las rutas
de detalle usan <str:pk> en lugar de <int:pk>.
"""
import logging
import mimetypes
from datetime import timedelta

from django.http import FileResponse, HttpResponse
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import InterviewSession
from .gemini_questions import (
    QUESTION_COUNT,
    build_final_question_set,
    generate_interview_questions,
    get_fallback_questions,
    normalize_custom_questions,
)

logger = logging.getLogger(__name__)

SESSION_EXPIRY_DAYS = 7  # El link dura 7 días


# ── Serializers ────────────────────────────────────────────────────────────────

class InterviewSessionSerializer(serializers.ModelSerializer):
    token = serializers.UUIDField(read_only=True)
    public_url = serializers.SerializerMethodField()
    meeting_title = serializers.CharField(source='meeting.title', read_only=True)
    candidate_name_display = serializers.SerializerMethodField()
    recording_url = serializers.SerializerMethodField()
    question_source_display = serializers.CharField(source='get_question_source_display', read_only=True)
    custom_questions_used_count = serializers.SerializerMethodField()

    class Meta:
        model = InterviewSession
        fields = [
            'id', 'meeting', 'meeting_title', 'token', 'status',
            'questions', 'question_source', 'question_source_display', 'custom_questions_used', 'custom_questions_used_count', 'answers', 'transcript',
            'candidate_name', 'candidate_name_display',
            'expires_at', 'started_at', 'completed_at', 'created_at',
            'public_url', 'recording_url',
        ]
        read_only_fields = [
            'id', 'token', 'questions', 'answers', 'transcript',
            'status', 'expires_at', 'started_at', 'completed_at', 'created_at',
        ]

    def get_public_url(self, obj):
        from django.conf import settings
        frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000').rstrip('/')
        return f'{frontend_url}/entrevista/{obj.token}'

    def get_candidate_name_display(self, obj):
        return obj.candidate_name or obj.meeting.get_candidate_display()

    def get_recording_url(self, obj):
        if not obj.recording:
            return None
        url = reverse('interview-public-recording', kwargs={'token': obj.token})
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(url)
        return url

    def get_custom_questions_used_count(self, obj):
        return len(obj.custom_questions_used or [])


class CreateSessionSerializer(serializers.Serializer):
    # MongoDB: el ID de la reunión es un ObjectId (cadena), no un entero.
    meeting_id = serializers.CharField()
    use_custom_questions = serializers.BooleanField(required=False, default=True)


# ── Vistas autenticadas ────────────────────────────────────────────────────────

class CreateInterviewSessionView(APIView):
    """
    POST /api/interviews/sessions/
    Crea una sesión de entrevista para un meeting existente.
    Genera las preguntas con Gemini.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        ser = CreateSessionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        meeting_id = ser.validated_data['meeting_id']
        use_custom_questions = ser.validated_data['use_custom_questions']

        # Verificar que el meeting existe
        from apps.meetings.models import Meeting
        try:
            meeting = Meeting.objects.select_related(
                'profile',
                'candidate_profile__candidate',
                'candidate_profile__profile',
            ).get(pk=meeting_id)
        except Meeting.DoesNotExist:
            return Response({'error': 'Reunión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

        if meeting.status == Meeting.STATUS_CANCELLED:
            return Response(
                {'error': 'No se puede crear una sesión para una reunión cancelada.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Obtener contexto del puesto
        job_title = ''
        if meeting.profile_id:
            job_title = meeting.profile.position_title
        elif (meeting.candidate_profile_id
              and hasattr(meeting.candidate_profile, 'profile')
              and meeting.candidate_profile.profile_id):
            job_title = meeting.candidate_profile.profile.position_title

        candidate_name = meeting.get_candidate_display()
        custom_questions = normalize_custom_questions(getattr(meeting, 'bot_custom_questions', [])) if use_custom_questions else []
        body_limit = max(0, QUESTION_COUNT.get(meeting.interview_type, 7) - 2)

        # Generar preguntas con Gemini
        logger.info(
            'Generando preguntas para meeting %s (puesto: %s, personalizadas=%d, usar_personalizadas=%s)',
            meeting_id,
            job_title,
            len(custom_questions),
            use_custom_questions,
        )
        if len(custom_questions) >= body_limit:
            questions = build_final_question_set([], meeting.interview_type, custom_questions)
        else:
            result = generate_interview_questions(
                job_title=job_title,
                interview_type=meeting.interview_type,
                candidate_name=candidate_name,
                custom_questions=custom_questions,
            )

            if result['success']:
                questions = build_final_question_set(
                    result['questions'],
                    meeting.interview_type,
                    custom_questions,
                )
            else:
                logger.warning(
                    'Gemini falló al generar preguntas (%s), usando fallback', result.get('error')
                )
                questions = build_final_question_set(
                    get_fallback_questions(job_title, meeting.interview_type),
                    meeting.interview_type,
                    custom_questions,
                )

        final_question_keys = {str(question).strip().casefold() for question in questions}
        custom_questions_used = [
            question for question in normalize_custom_questions(custom_questions, limit=body_limit)
            if question.casefold() in final_question_keys
        ]

        # Crear sesión
        session = InterviewSession.objects.create(
            meeting=meeting,
            questions=questions,
            question_source=(
                InterviewSession.QUESTION_SOURCE_CUSTOM
                if custom_questions else
                InterviewSession.QUESTION_SOURCE_GEMINI
            ),
            custom_questions_used=custom_questions_used,
            candidate_name=candidate_name,
            expires_at=timezone.now() + timedelta(days=SESSION_EXPIRY_DAYS),
        )

        logger.info(
            'Sesión %s creada para meeting %s con %d preguntas',
            session.token, meeting_id, len(questions)
        )
        return Response(InterviewSessionSerializer(session).data, status=status.HTTP_201_CREATED)

    def get(self, request):
        """GET ?meeting=ID → lista sesiones de un meeting."""
        meeting_id = request.query_params.get('meeting')
        qs = InterviewSession.objects.select_related('meeting')
        if meeting_id:
            qs = qs.filter(meeting_id=meeting_id)
        return Response(InterviewSessionSerializer(qs, many=True).data)


class InterviewSessionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            session = InterviewSession.objects.select_related('meeting').get(pk=pk)
        except InterviewSession.DoesNotExist:
            return Response({'error': 'Sesión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(InterviewSessionSerializer(session).data)

    def delete(self, request, pk):
        try:
            session = InterviewSession.objects.get(pk=pk)
        except InterviewSession.DoesNotExist:
            return Response({'error': 'Sesión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        session.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ── Vista pública (sin autenticación) ─────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def public_session_info(request, token):
    """
    GET /api/interviews/public/{token}/
    Devuelve la información mínima necesaria para que el candidato inicie la sesión.
    No expone preguntas (el bot las envía una a una por WebSocket).
    """
    try:
        session = InterviewSession.objects.select_related(
            'meeting__profile',
            'meeting__candidate_profile__candidate',
        ).get(token=token)
    except InterviewSession.DoesNotExist:
        return Response({'error': 'Link de entrevista inválido.'}, status=status.HTTP_404_NOT_FOUND)

    if session.is_expired and session.status == 'pending':
        session.status = InterviewSession.STATUS_EXPIRED
        session.save(update_fields=['status'])
        return Response({'error': 'Este link ha expirado.'}, status=status.HTTP_410_GONE)

    if session.status == 'completed':
        return Response({'status': 'completed', 'message': 'Esta entrevista ya fue completada.'})

    # Obtener contexto
    meeting = session.meeting
    job_title = ''
    if meeting.profile_id:
        job_title = meeting.profile.position_title
    elif (meeting.candidate_profile_id
          and meeting.candidate_profile.profile_id):
        job_title = meeting.candidate_profile.profile.position_title

    return Response({
        'status': session.status,
        'candidate_name': session.candidate_name or meeting.get_candidate_display(),
        'job_title': job_title,
        'company': getattr(meeting, 'title', ''),
        'interview_type': meeting.get_interview_type_display(),
        'total_questions': len(session.questions),
        'current_index': session.current_question_index,
        'expires_at': session.expires_at.isoformat(),
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def public_recording_stream(request, token):
    """
    GET /api/interviews/public/{token}/recording/
    Devuelve la grabación de la entrevista asociada al token público.
    Evita depender de servir MEDIA_URL directamente en entornos locales.
    """
    try:
        session = InterviewSession.objects.get(token=token)
    except InterviewSession.DoesNotExist:
        return Response({'error': 'Sesión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    if not session.recording:
        return Response({'error': 'La sesión no tiene grabación.'}, status=status.HTTP_404_NOT_FOUND)

    recording = session.recording
    content_type, _ = mimetypes.guess_type(recording.name)
    response = FileResponse(recording.open('rb'), content_type=content_type or 'application/octet-stream')
    filename = recording.name.rsplit('/', 1)[-1]
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    return response


@api_view(['POST'])
@permission_classes([AllowAny])
def upload_recording(request, token):
    """
    POST /api/interviews/sessions/<token>/upload-recording/
    Recibe la grabación de video/audio de la entrevista.
    El token actúa como autenticación.
    """
    try:
        session = InterviewSession.objects.get(token=token)
    except InterviewSession.DoesNotExist:
        return Response({'error': 'Sesión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    if 'recording' not in request.FILES:
        return Response({'error': 'No se recibió archivo.'}, status=status.HTTP_400_BAD_REQUEST)

    # Eliminar grabación anterior si existía
    if session.recording:
        try:
            session.recording.delete(save=False)
        except Exception:
            pass

    recording_file = request.FILES['recording']

    # Validar tipo de contenido
    content_type = recording_file.content_type or ''
    allowed = content_type.startswith('video/') or content_type.startswith('audio/') \
              or content_type in ('application/octet-stream', '')
    if not allowed:
        return Response({'error': 'Tipo de archivo no permitido.'}, status=status.HTTP_400_BAD_REQUEST)

    # Limitar a 500 MB
    max_size = 500 * 1024 * 1024
    if recording_file.size > max_size:
        return Response({'error': 'Archivo demasiado grande (máx 500 MB).'}, status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)

    session.recording = recording_file
    session.save(update_fields=['recording'])
    logger.info('Grabación subida para sesión %s (%d bytes)', token, recording_file.size)

    return Response({'status': 'ok', 'recording_url': session.recording.url}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def transcribe_audio_chunk(request, token):
    """
    POST /api/interviews/sessions/<token>/transcribe/
    Recibe un chunk de audio y devuelve la transcripción con Groq Whisper.
    Usado por la entrevista pública como motor principal de transcripción.
    """
    try:
        session = InterviewSession.objects.get(token=token)
    except InterviewSession.DoesNotExist:
        return Response({'error': 'Sesión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    if 'audio' not in request.FILES:
        return Response({'error': 'No se recibió audio.'}, status=status.HTTP_400_BAD_REQUEST)

    audio_file = request.FILES['audio']
    # Límite: 25 MB por chunk (suficiente para ~10 min de webm/opus)
    if audio_file.size > 25 * 1024 * 1024:
        return Response({'error': 'Audio demasiado grande.'}, status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
    if audio_file.size < 100:
        return Response({'success': True, 'text': ''})

    audio_bytes = audio_file.read()
    mime_type = audio_file.content_type or 'audio/webm'

    from apps.ai_services.gemini_service import transcribe_audio
    result = transcribe_audio(audio_bytes, mime_type=mime_type)

    if not result.get('success'):
        logger.warning('Transcripción Groq falló (sesión %s): %s', token, result.get('error'))
        return Response(
            {'error': result.get('error', 'Error al transcribir.')},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    _ = session  # mantener referencia para auditoría futura
    return Response({'success': True, 'text': result.get('text', '')})


@api_view(['GET'])
@permission_classes([AllowAny])
def public_tts_voice_options(request):
    from apps.ai_services.kokoro_service import list_voice_options

    return Response({
        'enabled': getattr(settings, 'KOKORO_ENABLED', True),
        'default_voice_id': getattr(settings, 'KOKORO_VOICE_ID', ''),
        'provider': 'kokoro',
        'voices': list_voice_options(),
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def synthesize_question_audio(request, token):
    """
    POST /api/interviews/sessions/<token>/tts/
    Genera el audio de la pregunta usando Kokoro TTS local.
    El token actúa como autenticación pública para la entrevista.
    """
    try:
        InterviewSession.objects.get(token=token)
    except InterviewSession.DoesNotExist:
        return Response({'error': 'Sesión no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    text = str(request.data.get('text') or '').strip()
    if not text:
        return Response({'error': 'No se recibió texto.'}, status=status.HTTP_400_BAD_REQUEST)

    voice_id = str(request.data.get('voice_id') or '').strip() or None

    from apps.ai_services.kokoro_service import synthesize_speech

    result = synthesize_speech(text, requested_voice_id=voice_id)
    if not result.get('success'):
        return Response(
            {
                'error': result.get('error', 'No se pudo generar el audio.'),
                'fallback': 'browser_tts',
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    response = HttpResponse(result['audio_bytes'], content_type='audio/wav')
    response['Content-Disposition'] = 'inline; filename="question.wav"'
    response['X-TTS-Voice'] = str(result.get('voice_id', ''))
    response['X-TTS-Cached'] = '1' if result.get('cached') else '0'
    response['X-TTS-Provider'] = str(result.get('provider', 'kokoro'))
    return response
