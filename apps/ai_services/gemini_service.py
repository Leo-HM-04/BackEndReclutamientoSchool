"""
Servicio Gemini AI para análisis de transcripciones de entrevistas.
Usa Google Gemini 2.0 Flash (gratuito: 15 req/min, 1M tokens/min).

Flujo:
  transcript text + contexto de reunión
      → Gemini 2.0 Flash
      → JSON estructurado con evaluación del candidato
"""
import io
import json
import logging
import re
import time
import wave
from typing import Any

from django.conf import settings

logger = logging.getLogger(__name__)


def _is_effectively_silent_wav(audio_bytes: bytes, rms_threshold: float = 0.003) -> bool:
    try:
        import audioop  # noqa: PLC0415

        with wave.open(io.BytesIO(audio_bytes), 'rb') as wav_file:
            sample_width = wav_file.getsampwidth()
            frame_rate = wav_file.getframerate() or 0
            frame_count = wav_file.getnframes()
            if frame_count == 0:
                return True
            frames = wav_file.readframes(frame_count)

        if not frames or sample_width <= 0:
            return True

        max_pcm_value = float((1 << ((sample_width * 8) - 1)) - 1)
        normalized_rms = (audioop.rms(frames, sample_width) / max_pcm_value) if max_pcm_value else 0.0
        duration = (frame_count / frame_rate) if frame_rate else 0.0
        logger.info('WAV recibido: duracion=%.2fs rms=%.5f bytes=%d', duration, normalized_rms, len(audio_bytes))
        return normalized_rms < rms_threshold
    except Exception as exc:
        logger.warning('No se pudo analizar silencio en WAV: %s', exc)
        return False


def _get_client():
    """Inicializa y devuelve el cliente de Gemini."""
    from google import genai  # type: ignore[import]
    api_key = getattr(settings, 'GEMINI_API_KEY', '')
    if not api_key:
        raise ValueError(
            'GEMINI_API_KEY no está configurada. '
            'Obtén una gratis en https://aistudio.google.com/apikey'
        )
    return genai.Client(api_key=api_key)


def _extract_json(text: str) -> dict[str, Any]:
    """Extrae el JSON de la respuesta de Gemini, ignorando markdown fences.
    Si el JSON está truncado intenta repararlo cerrando strings y llaves abiertas.
    """
    text = text.strip()
    # Quitar bloques de código markdown si existen
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()

    # Intento 1: parsear directamente
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Intento 2: el JSON está truncado — recortar hasta la última coma válida
    # y cerrar el objeto para poder parsearlo parcialmente
    try:
        # Encontrar la última clave completa antes del corte
        # Eliminar trailing coma/espacios y cerrar el JSON
        trimmed = text.rstrip().rstrip(',')
        # Si hay un string sin cerrar, recortar hasta el último campo completo
        # buscando la última ',' o '{' fuera de strings
        depth = 0
        in_str = False
        escape = False
        last_safe = 0
        for i, ch in enumerate(trimmed):
            if escape:
                escape = False
                continue
            if ch == '\\' and in_str:
                escape = True
                continue
            if ch == '"':
                in_str = not in_str
            elif not in_str:
                if ch in ('{', '['):
                    depth += 1
                elif ch in ('}', ']'):
                    depth -= 1
                elif ch == ',' and depth == 1:
                    last_safe = i
        if last_safe:
            repaired = trimmed[:last_safe] + '}'
            return json.loads(repaired)
    except (json.JSONDecodeError, Exception):
        pass

    # Intento 3: extraer solo los campos seguros con regex
    raise json.JSONDecodeError('No se pudo parsear la respuesta de Gemini', text, 0)


def analyze_interview_transcript(
    transcript: str,
    job_title: str = '',
    candidate_name: str = '',
    interview_type: str = '',
) -> dict[str, Any]:
    """
    Analiza la transcripción de una entrevista y genera una evaluación estructurada.

    Args:
        transcript:      Texto completo de la transcripción (formato VTT o plano).
        job_title:       Título del puesto vacante (para contexto).
        candidate_name:  Nombre del candidato.
        interview_type:  Tipo de entrevista ('hr', 'technical', 'final', etc.).

    Returns:
        Diccionario con la evaluación estructurada. Siempre incluye 'success' (bool).
        En caso de éxito incluye los campos del InterviewFeedback + campos extra de análisis.
        En caso de error incluye 'error' con el mensaje.

    Raises nunca — atrapa todas las excepciones internamente.
    """
    if not transcript or len(transcript.strip()) < 100:
        return {
            'success': False,
            'error': 'La transcripción es demasiado corta o está vacía para analizarla.',
        }

    # Truncar si es muy larga (Gemini Flash tiene 1M tokens pero ser conservadores)
    max_chars = 80_000
    if len(transcript) > max_chars:
        transcript = transcript[:max_chars] + '\n[...transcripción truncada...]'

    type_labels = {
        'initial': 'Primer Contacto',
        'hr': 'Entrevista de Recursos Humanos',
        'technical': 'Entrevista Técnica',
        'final': 'Entrevista Final',
        'group': 'Entrevista Grupal',
        'follow_up': 'Seguimiento',
    }
    interview_type_label = type_labels.get(interview_type, interview_type or 'Entrevista')

    system_prompt = """Eres un experto evaluador de talento humano con 15 años de experiencia en reclutamiento. 
Analiza transcripciones de entrevistas y genera evaluaciones objetivas, detalladas y constructivas.
Responde ÚNICAMENTE con JSON válido, sin texto adicional ni markdown."""

    user_prompt = f"""Analiza la siguiente transcripción de entrevista y genera una evaluación completa.

CONTEXTO:
- Candidato: {candidate_name or 'No especificado'}
- Puesto: {job_title or 'No especificado'}
- Tipo de entrevista: {interview_type_label}

TRANSCRIPCIÓN:
---
{transcript}
---

Genera un JSON con EXACTAMENTE esta estructura (sin campos extra, sin comentarios):
{{
  "overall_rating": <número entero 1-10>,
  "technical_score": <número entero 1-10 o null si no aplica>,
  "soft_skills_score": <número entero 1-10>,
  "communication_score": <número entero 1-10>,
  "recommendation": <"advance" | "hold" | "reject">,
  "strengths": "<texto en español con las 3-5 fortalezas principales observadas, separadas por punto y coma>",
  "weaknesses": "<texto en español con las 2-4 áreas de mejora, separadas por punto y coma>",
  "notes": "<resumen ejecutivo en español de 3-5 párrafos: comportamiento general, respuestas destacadas, fit cultural, y justificación de la recomendación>",
  "key_topics": ["<tema 1>", "<tema 2>", "..."],
  "red_flags": ["<señal de alerta 1>", "..."],
  "candidate_questions": ["<pregunta del candidato 1>", "..."],
  "confidence": <número 0-100 indicando tu confianza en el análisis>
}}

Criterios de puntuación:
- 1-3: Por debajo de lo esperado
- 4-6: Cumple los requisitos básicos
- 7-8: Por encima del promedio
- 9-10: Excepcional

Criterios de recomendación:
- "advance": El candidato cumple o supera los requisitos, continuar el proceso
- "hold": Dudas sobre el fit, requiere revisión adicional o segunda entrevista
- "reject": No cumple los requisitos mínimos o hay señales de alerta significativas

Si la transcripción no tiene suficiente información para evaluar algún campo numérico, usa null."""

    try:
        client = _get_client()
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config={
                'system_instruction': system_prompt,
                'temperature': 0.2,  # Baja temperatura para respuestas más consistentes
                'max_output_tokens': 8192,
            },
        )

        raw_text = response.text
        logger.info('Gemini respondió %d caracteres para análisis de transcripción', len(raw_text))

        parsed = _extract_json(raw_text)

        # Validar y limpiar campos numéricos
        def clamp(val, lo=1, hi=10):
            if val is None:
                return None
            try:
                return max(lo, min(hi, int(val)))
            except (TypeError, ValueError):
                return None

        return {
            'success': True,
            'overall_rating': clamp(parsed.get('overall_rating')) or 5,
            'technical_score': clamp(parsed.get('technical_score')),
            'soft_skills_score': clamp(parsed.get('soft_skills_score')) or 5,
            'communication_score': clamp(parsed.get('communication_score')) or 5,
            'recommendation': parsed.get('recommendation', 'hold')
                if parsed.get('recommendation') in ('advance', 'hold', 'reject') else 'hold',
            'strengths': str(parsed.get('strengths', '')),
            'weaknesses': str(parsed.get('weaknesses', '')),
            'notes': str(parsed.get('notes', '')),
            'key_topics': parsed.get('key_topics', []),
            'red_flags': parsed.get('red_flags', []),
            'candidate_questions': parsed.get('candidate_questions', []),
            'confidence': max(0, min(100, int(parsed.get('confidence', 75)))),
        }

    except json.JSONDecodeError as exc:
        logger.error('Gemini devolvió JSON inválido: %s', exc)
        return {'success': False, 'error': f'Respuesta JSON inválida de Gemini: {exc}'}
    except Exception as exc:
        logger.error('Error al llamar a Gemini API: %s', exc, exc_info=True)
        return {'success': False, 'error': str(exc)}


def _transcribe_groq(audio_bytes: bytes, mime_type: str) -> dict[str, Any]:
    """Transcribe audio usando Groq Whisper (gratis, 7200 seg/día, sin compartir cuota con Gemini)."""
    import requests as _requests  # noqa: PLC0415
    api_key = getattr(settings, 'GROQ_API_KEY', '')
    if not api_key:
        logger.warning('GROQ_API_KEY no está configurada — omitiendo Groq Whisper')
        return {'success': False, 'error': 'GROQ_API_KEY no configurada'}

    # Mapear mime type a extensión que acepta Groq
    ext_map = {
        'audio/webm': 'audio.webm',
        'audio/ogg': 'audio.ogg',
        'audio/mp4': 'audio.mp4',
        'audio/mpeg': 'audio.mp3',
        'audio/mp3': 'audio.mp3',
        'audio/wav': 'audio.wav',
        'audio/flac': 'audio.flac',
    }
    mt = (mime_type or '').split(';')[0].strip().lower()
    filename = ext_map.get(mt, 'audio.webm')

    try:
        resp = _requests.post(
            'https://api.groq.com/openai/v1/audio/transcriptions',
            headers={'Authorization': f'Bearer {api_key}'},
            files={'file': (filename, audio_bytes, mt)},
            data={'model': 'whisper-large-v3-turbo', 'language': 'es', 'response_format': 'json'},
            timeout=30,
        )
        if not resp.ok:
            logger.warning('Groq Whisper HTTP %s: %s', resp.status_code, resp.text[:300])
        resp.raise_for_status()
        text = (resp.json().get('text') or '').strip()
        logger.info('Groq Whisper transcribió %d caracteres (%s, %d bytes)', len(text), mt, len(audio_bytes))
        return {'success': True, 'text': text}
    except Exception as exc:
        logger.warning('Groq Whisper falló: %s', exc)
        return {'success': False, 'error': str(exc)}


def transcribe_audio(audio_bytes: bytes, mime_type: str = 'audio/webm') -> dict[str, Any]:
    """Transcribe audio usando exclusivamente Groq Whisper.

    Args:
        audio_bytes: contenido binario del audio (webm, mp3, wav, ogg, etc.)
        mime_type: tipo MIME del audio

    Returns:
        {'success': True, 'text': '...'} o {'success': False, 'error': '...'}
    """
    if not audio_bytes:
        return {'success': False, 'error': 'Audio vacío.'}

    mt = (mime_type or '').split(';')[0].strip().lower()
    if mt == 'audio/wav' and _is_effectively_silent_wav(audio_bytes):
        logger.info('Se omitió Groq Whisper porque el WAV parece silencio o casi silencio')
        return {'success': True, 'text': ''}

    return _transcribe_groq(audio_bytes, mime_type)
