"""
Servicio Gemini para el bot de entrevistas por voz.

Dos funciones principales:
  1. generate_interview_questions() — genera el banco de preguntas inicial
    2. generate_followup_question()   — genera una repregunta breve según la respuesta previa
"""
import html
import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

INTRO_QUESTION = '¿Podrías presentarte brevemente y contarme sobre tu trayectoria profesional?'
CLOSING_QUESTION = '¿Tienes alguna pregunta para nosotros?'

# ── Tipos de entrevista ────────────────────────────────────────────────────────
TYPE_LABELS = {
    'initial': 'Primer Contacto',
    'hr': 'Recursos Humanos',
    'technical': 'Técnica',
    'final': 'Final',
    'group': 'Grupal',
    'follow_up': 'Seguimiento',
}

# Número de preguntas por tipo
QUESTION_COUNT = {
    'initial': 6,
    'hr': 8,
    'technical': 8,
    'final': 7,
    'group': 6,
    'follow_up': 5,
}

INTERVIEW_TEXT_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ('├í', 'á'),
    ('├®', 'é'),
    ('├¡', 'í'),
    ('├│', 'ó'),
    ('├║', 'ú'),
    ('├▒', 'ñ'),
    ('├╝', 'ü'),
    ('├ü', 'Á'),
    ('├ë', 'É'),
    ('├ì', 'Í'),
    ('├ô', 'Ó'),
    ('├Ü', 'Ú'),
    ('├æ', 'Ñ'),
    ('├£', 'Ü'),
    ('Ã¡', 'á'),
    ('Ã©', 'é'),
    ('Ã­', 'í'),
    ('Ã³', 'ó'),
    ('Ãº', 'ú'),
    ('Ã±', 'ñ'),
    ('Ã¼', 'ü'),
    ('┬┐', '¿'),
    ('┬í', '¡'),
    ('Â ', ' '),
    ('Â', ''),
    ('Cu?ntame', 'Cuéntame'),
    ('despu?s', 'después'),
    ('t?cnica', 'técnica'),
    ('t?cnico', 'técnico'),
    ('t?cnicas', 'técnicas'),
    ('t?cnicos', 'técnicos'),
    ('presentaci?n', 'presentación'),
    ('introducci?n', 'introducción'),
    ('evaluaci?n', 'evaluación'),
    ('soluci?n', 'solución'),
    ('gesti?n', 'gestión'),
    ('relaci?n', 'relación'),
    ('implementaci?n', 'implementación'),
    ('colaboraci?n', 'colaboración'),
    ('adaptaci?n', 'adaptación'),
    ('organizaci?n', 'organización'),
    ('explicaci?n', 'explicación'),
    ('grabaci?n', 'grabación'),
    ('transcripci?n', 'transcripción'),
    ('reuni?n', 'reunión'),
    ('tecnolog?as', 'tecnologías'),
    ('posici?n', 'posición'),
    ('motivaci?n', 'motivación'),
    ('comunicaci?n', 'comunicación'),
    ('informaci?n', 'información'),
    ('situaci?n', 'situación'),
    ('optimizaci?n', 'optimización'),
    ('integraci?n', 'integración'),
    ('automatizaci?n', 'automatización'),
    ('m?tricas', 'métricas'),
    ('latencia', 'latencia'),
    ('c?mo', 'cómo'),
    ('qu?', 'qué'),
    ('cu?les', 'cuáles'),
    ('alg?n', 'algún'),
    ('ning?n', 'ningún'),
    ('pr?ximos', 'próximos'),
    ('tambi?n', 'también'),
    ('est?s', 'estás'),
    ('m?s', 'más'),
    ('aqu?', 'aquí'),
)


def _repair_interview_text(value: str) -> str:
    text = html.unescape(str(value or ''))
    if not text:
        return ''

    text = re.sub(r'[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F]', '', text)

    if re.search(r'[ÃÂ][\x80-\xBF]', text):
        try:
            decoded = bytes((ord(char) & 0xff) for char in text).decode('utf-8')
            if decoded and len(decoded) >= len(text) * 0.6:
                text = decoded
        except UnicodeDecodeError:
            pass

    for corrupted, correct in INTERVIEW_TEXT_REPLACEMENTS:
        text = text.replace(corrupted, correct)

    return text


def _normalize_question_text(question: str) -> str:
    return re.sub(r'\s+', ' ', _repair_interview_text(question).strip())


def normalize_custom_questions(custom_questions: list[str] | None, limit: int | None = None) -> list[str]:
    """Limpia, deduplica y limita preguntas personalizadas."""
    cleaned: list[str] = []
    seen: set[str] = set()

    for raw_question in custom_questions or []:
        question = _normalize_question_text(raw_question)
        if not question:
            continue
        key = question.casefold()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(question)
        if limit is not None and len(cleaned) >= limit:
            break

    return cleaned


def build_final_question_set(
    generated_questions: list[str],
    interview_type: str,
    custom_questions: list[str] | None = None,
) -> list[str]:
    """Construye el set final garantizando introducción, cierre e inclusión de personalizadas."""
    target_count = QUESTION_COUNT.get(interview_type, 7)
    body_limit = max(0, target_count - 2)
    custom_clean = normalize_custom_questions(custom_questions, limit=body_limit)
    generated_clean = normalize_custom_questions(generated_questions)

    body_questions: list[str] = []
    seen = {INTRO_QUESTION.casefold(), CLOSING_QUESTION.casefold()}

    for question in [*custom_clean, *generated_clean]:
        normalized = _normalize_question_text(question)
        key = normalized.casefold()
        if not normalized or key in seen:
            continue
        seen.add(key)
        body_questions.append(normalized)
        if len(body_questions) >= body_limit:
            break

    return [INTRO_QUESTION, *body_questions, CLOSING_QUESTION]


def _get_client():
    from django.conf import settings
    from google import genai  # type: ignore[import]
    api_key = getattr(settings, 'GEMINI_API_KEY', '')
    if not api_key:
        raise ValueError('GEMINI_API_KEY no configurada.')
    return genai.Client(api_key=api_key)


def _extract_json_list(text: str) -> list:
    """Extrae una lista JSON de la respuesta de Gemini."""
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()
    return json.loads(text)


def _extract_json_object(text: str) -> dict[str, Any]:
    """Extrae un objeto JSON simple de la respuesta de Gemini."""
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()
    return json.loads(text)


def _normalize_question_key(question: str) -> str:
    return _normalize_question_text(question).casefold()


FOLLOWUP_FORBIDDEN_TERMS = (
    'edad',
    'años tienes',
    'estado civil',
    'casado',
    'casada',
    'soltero',
    'soltera',
    'hijos',
    'embarazo',
    'embarazada',
    'maternidad',
    'paternidad',
    'religión',
    'religion',
    'creencias',
    'origen étnico',
    'origen etnico',
    'nacionalidad',
    'salud',
    'enfermedad',
    'discapacidad',
    'situación económica',
    'situacion economica',
    'deuda',
    'apariencia',
)


def validate_followup_question(question: str, asked_questions: list[str] | None = None) -> str:
    """Valida una repregunta antes de enviarla al candidato."""
    normalized = _normalize_question_text(question)
    if not normalized:
        return ''

    if len(normalized) > 220:
        return ''

    if '?' not in normalized:
        normalized = normalized.rstrip('.') + '?'

    lowered = normalized.casefold()
    if any(term in lowered for term in FOLLOWUP_FORBIDDEN_TERMS):
        return ''

    asked_keys = {_normalize_question_key(item) for item in asked_questions or []}
    if _normalize_question_key(normalized) in asked_keys:
        return ''

    return normalized


def generate_interview_questions(
    job_title: str,
    interview_type: str,
    candidate_name: str = '',
    extra_context: str = '',
    custom_questions: list[str] | None = None,
) -> dict[str, Any]:
    """
    Genera una lista de preguntas para el bot de entrevista.

    Returns:
        {'success': True, 'questions': [...]} o {'success': False, 'error': '...'}
    """
    type_label = TYPE_LABELS.get(interview_type, 'General')
    n = QUESTION_COUNT.get(interview_type, 7)
    custom_questions = normalize_custom_questions(custom_questions)

    system_prompt = (
        'Eres un experto entrevistador de recursos humanos con 15 años de experiencia. '
        'Generas preguntas de entrevista claras, concisas y relevantes para el puesto. '
        'Responde ÚNICAMENTE con un array JSON, sin texto adicional ni markdown.'
    )

    candidate_line = f'- Candidato: {candidate_name}' if candidate_name else ''
    context_line = f'- Contexto adicional: {extra_context}' if extra_context else ''
    custom_questions_block = ''
    if custom_questions:
        custom_list = '\n'.join(f'- {question}' for question in custom_questions)
        custom_questions_block = (
            '\nPreguntas personalizadas del entrevistador (deben estar cubiertas en la entrevista final, '
            'pero evita repetirlas textualmente en las preguntas adicionales que generes):\n'
            f'{custom_list}\n'
        )

    user_prompt = f"""Genera exactamente {n} preguntas de entrevista para:
- Puesto: {job_title or 'No especificado'}
- Tipo de entrevista: {type_label}
{candidate_line}
{context_line}
{custom_questions_block}

Reglas:
1. Las preguntas deben ser abiertas (no se responden con sí/no), excepto la primera que es de presentación
2. Empieza SIEMPRE con: "{INTRO_QUESTION}"
3. Adapta las preguntas al tipo de entrevista (si es técnica, incluye preguntas técnicas del área)
4. Termina SIEMPRE con: "{CLOSING_QUESTION}"
5. Lenguaje formal pero amigable, en español México
6. Entre 1 y 2 preguntas por tema: experiencia, motivación, habilidades, situaciones concretas
7. Si recibes preguntas personalizadas del entrevistador, genera preguntas complementarias que no las dupliquen

Responde con un JSON array de strings, exactamente así:
["pregunta 1", "pregunta 2", ..., "pregunta {n}"]"""

    try:
        client = _get_client()
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config={
                'system_instruction': system_prompt,
                'temperature': 0.7,
                'max_output_tokens': 2048,
            },
        )
        questions = _extract_json_list(response.text)
        if not isinstance(questions, list) or len(questions) < 3:
            raise ValueError(f'Gemini devolvió {len(questions)} preguntas, se esperaban al menos 3')

        # Garantizar que strings sean limpios
        questions = [_normalize_question_text(str(q)) for q in questions if _normalize_question_text(str(q))]
        logger.info('Gemini generó %d preguntas para puesto "%s"', len(questions), job_title)
        return {'success': True, 'questions': questions}

    except json.JSONDecodeError as exc:
        logger.error('generate_interview_questions: JSON inválido de Gemini: %s', exc)
        return {'success': False, 'error': 'Gemini devolvió JSON inválido.'}
    except Exception as exc:
        logger.error('generate_interview_questions: error: %s', exc, exc_info=True)
        return {'success': False, 'error': str(exc)}


def generate_followup_question(
    *,
    job_title: str,
    interview_type: str,
    candidate_name: str,
    base_question: str,
    answer_text: str,
    asked_questions: list[str] | None = None,
) -> dict[str, Any]:
    """Genera una única repregunta breve y contextual.

    La salida siempre debe ser un JSON con la forma:
    {"question": "..."}
    Si no conviene profundizar, Gemini debe devolver una cadena vacía.
    """
    type_label = TYPE_LABELS.get(interview_type, 'General')
    asked_questions = [_normalize_question_text(question) for question in asked_questions or [] if str(question).strip()]

    system_prompt = (
        'Eres un entrevistador senior de reclutamiento. '
        'Generas una sola repregunta breve, profesional y contextual basada ÚNICAMENTE en lo que el candidato acaba de responder. '
        'Nunca inventes experiencia, herramientas ni logros que el candidato no haya mencionado. '
        'Nunca preguntes sobre edad, estado civil, hijos, embarazo, religión, salud, apariencia, nacionalidad, origen étnico o situación económica personal. '
        'Si la respuesta es vaga, demasiado corta o no da pie a profundizar, responde con {"question": ""}. '
        'Responde ÚNICAMENTE con un objeto JSON, sin markdown.'
    )

    asked_block = '\n'.join(f'- {question}' for question in asked_questions[-6:]) or '- Ninguna'

    user_prompt = f"""Contexto:
- Puesto: {job_title or 'No especificado'}
- Tipo de entrevista: {type_label}
- Candidato: {candidate_name or 'No especificado'}

Pregunta base actual:
{base_question}

Respuesta textual del candidato:
{answer_text}

Preguntas ya usadas en la entrevista:
{asked_block}

Objetivo:
- Genera UNA repregunta corta que profundice en un detalle concreto mencionado por el candidato.
- Debe sonar natural, como: "Mencionaste X, ¿podrías contarme...?".
- Si no hay un detalle concreto útil, devuelve una cadena vacía.

Restricciones:
1. Máximo 1 pregunta.
2. Máximo 180 caracteres.
3. Español México, tono profesional y humano.
4. No repitas una pregunta ya usada.
5. No reformules la pregunta base sin aportar profundidad.

Devuelve exactamente este JSON:
{{"question": "texto o cadena vacía"}}"""

    try:
        client = _get_client()
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config={
                'system_instruction': system_prompt,
                'temperature': 0.35,
                'max_output_tokens': 256,
            },
        )
        payload = _extract_json_object(response.text)
        question = validate_followup_question(str(payload.get('question') or ''), asked_questions)
        return {'success': True, 'question': question}
    except json.JSONDecodeError as exc:
        logger.error('generate_followup_question: JSON inválido de Gemini: %s', exc)
        return {'success': False, 'error': 'Gemini devolvió JSON inválido.'}
    except Exception as exc:
        logger.error('generate_followup_question: error: %s', exc, exc_info=True)
        return {'success': False, 'error': str(exc)}


def get_fallback_questions(job_title: str, interview_type: str) -> list[str]:
    """
    Preguntas de respaldo si Gemini falla.
    Garantizan que siempre haya algo que mostrar al candidato.
    """
    base = [
        INTRO_QUESTION,
        f'¿Qué te motivó a postularte para el puesto de {job_title or "esta posición"}?',
        '¿Cuáles consideras que son tus principales fortalezas?',
        '¿Puedes contarme sobre un logro profesional del que te sientas orgulloso?',
        '¿Cómo manejas situaciones de alta presión o plazos ajustados?',
        '¿Dónde te ves profesionalmente en los próximos 3 años?',
        CLOSING_QUESTION,
    ]
    if interview_type == 'technical':
        base.insert(3, f'¿Qué herramientas o tecnologías dominas relacionadas con el puesto de {job_title or "este rol"}?')
        base.insert(4, '¿Puedes describir un reto técnico complejo que hayas resuelto recientemente?')
    return base
