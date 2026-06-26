from django.urls import path
from .views import (
    CreateInterviewSessionView,
    InterviewSessionDetailView,
    public_session_info,
    public_tts_voice_options,
    public_recording_stream,
    synthesize_question_audio,
    upload_recording,
    transcribe_audio_chunk,
)

urlpatterns = [
    # Autenticadas
    path('sessions/', CreateInterviewSessionView.as_view(), name='interview-sessions'),
    # MongoDB: el pk de la sesión es un ObjectId (cadena), no un entero.
    path('sessions/<str:pk>/', InterviewSessionDetailView.as_view(), name='interview-session-detail'),
    # Pública (candidato)
    path('public/<uuid:token>/', public_session_info, name='interview-public'),
    path('public/<uuid:token>/recording/', public_recording_stream, name='interview-public-recording'),
    path('tts/voices/', public_tts_voice_options, name='interview-tts-voices'),
    path('sessions/<uuid:token>/upload-recording/', upload_recording, name='interview-upload-recording'),
    path('sessions/<uuid:token>/transcribe/', transcribe_audio_chunk, name='interview-transcribe'),
    path('sessions/<uuid:token>/tts/', synthesize_question_audio, name='interview-tts'),
]
