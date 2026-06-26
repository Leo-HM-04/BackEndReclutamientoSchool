"""
WebSocket Consumer para el bot de entrevistas por voz.

Protocolo de mensajes (cliente → servidor):
  {"type": "start"}                          — Candidato listo para empezar
    {"type": "answer", "text": "mi respuesta"} — Candidato envía respuesta transcrita
    {"type": "answer", "text": "...", "question": "...", "topic_index": 2, "is_followup": true}
                                                                                         — Respuesta a una repregunta adaptativa
  {"type": "finish"}                          — Candidato termina la entrevista antes del final

Protocolo de mensajes (servidor → cliente):
  {"type": "session_info", "candidate_name": "...", "job_title": "...", "total_questions": N}
    {"type": "question", "index": N, "total": N, "text": "¿pregunta?", "is_followup": false}
  {"type": "answer_saved", "index": N}
    {"type": "followup_thinking", "topic_index": N}
  {"type": "completed", "transcript": "..."}
  {"type": "error", "message": "..."}
  {"type": "already_completed"}
"""
import asyncio
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.conf import settings
from django.utils import timezone

from .gemini_questions import (
        CLOSING_QUESTION,
        INTRO_QUESTION,
        generate_followup_question,
)

logger = logging.getLogger(__name__)

FOLLOWUP_TECHNICAL_SIGNALS = (
    'react', 'django', 'python', 'javascript', 'typescript', 'sql', 'api',
    'cache', 'cach', 'performance', 'rendimiento', 'lighthouse', 'latencia',
    'frontend', 'backend', 'docker', 'deploy', 'query', 'queries', 'render',
    'lazy loading', 'web vitals', 'métrica', 'metrica', 'traza', 'trazas',
)

FOLLOWUP_IMPACT_SIGNALS = (
    'lider', 'optimiz', 'implement', 'mejor', 'reduj', 'migr', 'escal',
    'valid', 'med', 'impacto', 'resultado', 'convers', 'ahorro', 'tiempo',
)


class InterviewBotConsumer(AsyncWebsocketConsumer):
    debug_force_followup = False

    async def connect(self):
        self.token = self.scope['url_route']['kwargs']['token']
        self.session = None
        self.debug_force_followup = False

        session = await self._get_session(self.token)
        if session is None:
            logger.warning('WS connect: token inválido %s', self.token)
            await self.close(code=4004)
            return

        if session.is_expired and session.status == 'pending':
            await self._mark_expired(session)
            await self.close(code=4010)
            return

        self.session = session
        await self.accept()
        logger.info('WS connect: sesión %s conectada', self.token)

        if session.status == 'completed':
            await self.send_json({'type': 'already_completed'})
            return

        # Enviar info inicial de la sesión
        job_title, candidate_name = await self._get_meeting_context(session)
        await self.send_json({
            'type': 'session_info',
            'candidate_name': session.candidate_name or candidate_name,
            'job_title': job_title,
            'total_questions': len(session.questions),
            'current_index': session.current_question_index,
        })

    async def disconnect(self, close_code):
        logger.info('WS disconnect: sesión %s (código %s)', self.token, close_code)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send_json({'type': 'error', 'message': 'Mensaje inválido.'})
            return

        msg_type = data.get('type')

        if msg_type == 'start':
            await self._handle_start(data)
        elif msg_type == 'answer':
            await self._handle_answer(data)
        elif msg_type == 'finish':
            await self._handle_finish()
        else:
            await self.send_json({'type': 'error', 'message': f'Tipo desconocido: {msg_type}'})

    # ── Handlers ───────────────────────────────────────────────────────────────

    async def _handle_start(self, data: dict):
        """Marca la sesión como activa y envía la primera pregunta."""
        session = self.session
        self.debug_force_followup = self._is_debug_followup_enabled(data)

        if session.status == 'completed':
            await self.send_json({'type': 'already_completed'})
            return

        # Si hay preguntas pendientes (reconexión), reanudar desde donde quedó
        idx = session.current_question_index
        if idx < len(session.questions):
            await self._mark_active(session)
            await self._send_question(session, idx)
        else:
            # Todas las preguntas ya respondidas
            await self._finalize_session(session)

    async def _handle_answer(self, data: dict):
        """Guarda la respuesta y envía la siguiente pregunta."""
        session = self.session
        answer_text = str(data.get('text', '')).strip()
        is_followup = bool(data.get('is_followup'))
        self.debug_force_followup = self.debug_force_followup or self._is_debug_followup_enabled(data)

        if not answer_text:
            # Respuesta vacía — aceptar pero continuar
            answer_text = '[Sin respuesta]'

        if is_followup:
            question_text = str(data.get('question', '')).strip()
            idx = self._parse_topic_index(data.get('topic_index'), session.current_question_index - 1)
            question_origin = 'followup_gemini'
            if not question_text:
                await self.send_json({'type': 'error', 'message': 'No se pudo determinar la repregunta actual.'})
                return
        else:
            idx = session.current_question_index
            if idx >= len(session.questions):
                # No hay más preguntas, finalizar
                await self._finalize_session(session)
                return
            question_text = session.questions[idx]
            question_origin = self._get_question_origin(session, question_text)

        # Guardar respuesta
        session = await self._save_answer(session, {
            'index': idx,
            'question': question_text,
            'answer': answer_text,
            'is_followup': is_followup,
            'question_origin': question_origin,
        })
        self.session = session

        await self.send_json({'type': 'answer_saved', 'index': idx, 'is_followup': is_followup})

        if not is_followup and self._should_generate_followup(
            session,
            idx,
            answer_text,
            force_debug=self.debug_force_followup,
        ):
            await self.send_json({'type': 'followup_thinking', 'topic_index': idx})
            followup_question = await self._maybe_generate_followup_question(
                session,
                topic_index=idx,
                base_question=question_text,
                answer_text=answer_text,
                force_debug=self.debug_force_followup,
            )
            if followup_question:
                await self._send_followup_question(session, idx, followup_question)
                return

        # ¿Quedan más preguntas?
        next_idx = session.current_question_index
        if next_idx < len(session.questions):
            await self._send_question(session, next_idx)
        else:
            await self._finalize_session(session)

    async def _handle_finish(self):
        """El candidato termina la entrevista voluntariamente."""
        await self._finalize_session(self.session)

    # ── Helpers ────────────────────────────────────────────────────────────────

    async def _send_question(self, session, idx: int):
        """Envía la pregunta en el índice dado."""
        question_text = session.questions[idx]
        await self.send_json({
            'type': 'question',
            'index': idx,
            'total': len(session.questions),
            'text': question_text,
            'is_followup': False,
            'topic_index': idx,
            'question_origin': self._get_question_origin(session, question_text),
        })

    async def _send_followup_question(self, session, topic_index: int, question_text: str):
        await self.send_json({
            'type': 'question',
            'index': topic_index,
            'total': len(session.questions),
            'text': question_text,
            'is_followup': True,
            'topic_index': topic_index,
            'question_origin': 'followup_gemini',
        })

    async def _finalize_session(self, session):
        """Ensambla la transcripción, guarda en BD y dispara análisis IA."""
        transcript = session.build_transcript()
        session = await self._complete_session(session, transcript)
        self.session = session

        # Disparar análisis IA en background
        await self._trigger_analysis(session)

        await self.send_json({
            'type': 'completed',
            'transcript': transcript,
            'total_answered': len(session.answers),
        })
        logger.info('WS: sesión %s completada (%d respuestas)', self.token, len(session.answers))

    async def send_json(self, data: dict):
        await self.send(text_data=json.dumps(data, ensure_ascii=False))

    @staticmethod
    def _parse_topic_index(raw_value, default: int) -> int:
        try:
            return max(int(raw_value), 0)
        except (TypeError, ValueError):
            return max(default, 0)

    @staticmethod
    def _normalize_question_key(question: str) -> str:
        return ' '.join(str(question or '').strip().split()).casefold()

    @staticmethod
    def _count_words(text: str) -> int:
        return len([word for word in str(text or '').split() if word.strip()])

    @staticmethod
    def _contains_any_signal(text: str, signals: tuple[str, ...]) -> bool:
        normalized_text = str(text or '').casefold()
        return any(signal in normalized_text for signal in signals)

    @staticmethod
    def _build_debug_followup_question(base_question: str, answer_text: str) -> str:
        preview = ' '.join(str(answer_text or '').split())[:140].rstrip(' ,.;:')
        if preview:
            return (
                f'Para profundizar un poco más, mencionaste: "{preview}". '
                '¿Qué decisión concreta tomaste y cómo mediste el resultado?'
            )
        return (
            f'Para profundizar sobre "{base_question}", '
            '¿qué decisión concreta tomaste y cómo mediste el resultado?'
        )

    def _is_debug_followup_enabled(self, data: dict) -> bool:
        if not bool(data.get('debug_force_followup')):
            return False
        if settings.DEBUG:
            return True

        headers = dict(getattr(self, 'scope', {}).get('headers', []))
        origin = headers.get(b'origin', b'').decode('latin1', errors='ignore').casefold()
        host = headers.get(b'host', b'').decode('latin1', errors='ignore').casefold()
        return any(local_host in origin or local_host in host for local_host in ('localhost', '127.0.0.1'))

    def _get_question_origin(self, session, question_text: str) -> str:
        question_key = self._normalize_question_key(question_text)
        if question_key == self._normalize_question_key(INTRO_QUESTION):
            return 'intro'
        if question_key == self._normalize_question_key(CLOSING_QUESTION):
            return 'closing'
        custom_keys = {
            self._normalize_question_key(question)
            for question in (session.custom_questions_used or [])
        }
        return 'custom' if question_key in custom_keys else 'gemini'

    def _should_generate_followup(self, session, topic_index: int, answer_text: str, force_debug: bool = False) -> bool:
        if topic_index <= 0:
            return False
        if topic_index >= len(session.questions) - 1:
            return False
        if answer_text == '[Sin respuesta]':
            return False
        if force_debug:
            return True

        word_count = self._count_words(answer_text)
        if len(answer_text) < 35:
            return False
        if word_count < 8:
            return False

        signal_score = 0
        if len(answer_text) >= 60:
            signal_score += 1
        if word_count >= 12:
            signal_score += 1
        if any(char.isdigit() for char in answer_text) or '%' in answer_text:
            signal_score += 1
        if self._contains_any_signal(answer_text, FOLLOWUP_TECHNICAL_SIGNALS):
            signal_score += 1
        if self._contains_any_signal(answer_text, FOLLOWUP_IMPACT_SIGNALS):
            signal_score += 1
        return signal_score >= 2

    async def _maybe_generate_followup_question(
        self,
        session,
        topic_index: int,
        base_question: str,
        answer_text: str,
        force_debug: bool = False,
    ):
        if not self._should_generate_followup(session, topic_index, answer_text, force_debug=force_debug):
            return None

        job_title, candidate_name = await self._get_meeting_context(session)
        asked_questions = [item.get('question', '') for item in session.answers]

        try:
            result = await asyncio.wait_for(
                asyncio.to_thread(
                    generate_followup_question,
                    job_title=job_title,
                    interview_type=session.meeting.interview_type,
                    candidate_name=session.candidate_name or candidate_name,
                    base_question=base_question,
                    answer_text=answer_text,
                    asked_questions=asked_questions,
                ),
                timeout=3.5,
            )
        except asyncio.TimeoutError:
            logger.warning('WS: timeout generando repregunta para sesión %s', self.token)
            if force_debug:
                return self._build_debug_followup_question(base_question, answer_text)
            return None
        except Exception as exc:
            logger.warning('WS: error generando repregunta para sesión %s: %s', self.token, exc)
            if force_debug:
                return self._build_debug_followup_question(base_question, answer_text)
            return None

        if not result.get('success'):
            logger.warning(
                'WS: Gemini no devolvió repregunta válida para sesión %s: %s',
                self.token,
                result.get('error'),
            )
            if force_debug:
                return self._build_debug_followup_question(base_question, answer_text)
            return None

        question = str(result.get('question') or '').strip()
        if question:
            return question
        if force_debug:
            return self._build_debug_followup_question(base_question, answer_text)
        return None

    # ── DB async helpers ──────────────────────────────────────────────────────

    @database_sync_to_async
    def _get_session(self, token: str):
        from .models import InterviewSession
        try:
            return InterviewSession.objects.select_related(
                'meeting__profile',
                'meeting__candidate_profile__candidate',
            ).get(token=token)
        except InterviewSession.DoesNotExist:
            return None

    @database_sync_to_async
    def _mark_expired(self, session):
        from .models import InterviewSession
        session.status = InterviewSession.STATUS_EXPIRED
        session.save(update_fields=['status'])

    @database_sync_to_async
    def _mark_active(self, session):
        from .models import InterviewSession
        if session.status == InterviewSession.STATUS_PENDING:
            session.status = InterviewSession.STATUS_ACTIVE
            session.started_at = timezone.now()
            session.save(update_fields=['status', 'started_at'])

    @database_sync_to_async
    def _get_meeting_context(self, session):
        meeting = session.meeting
        job_title = ''
        if meeting.profile_id:
            job_title = meeting.profile.position_title
        elif (meeting.candidate_profile_id
              and meeting.candidate_profile.profile_id):
            job_title = meeting.candidate_profile.profile.position_title
        candidate_name = meeting.get_candidate_display()
        return job_title, candidate_name

    @database_sync_to_async
    def _save_answer(self, session, answer_item: dict):
        answers = list(session.answers)
        answers.append(answer_item)
        session.answers = answers
        session.save(update_fields=['answers'])
        return session

    @database_sync_to_async
    def _complete_session(self, session, transcript: str):
        from .models import InterviewSession
        session.status = InterviewSession.STATUS_COMPLETED
        session.transcript = transcript
        session.completed_at = timezone.now()
        session.save(update_fields=['status', 'transcript', 'completed_at'])

        # Guardar transcripción en el Meeting relacionado
        meeting = session.meeting
        meeting.transcription = transcript
        meeting.save(update_fields=['transcription'])
        return session

    @database_sync_to_async
    def _trigger_analysis(self, session):
        """Dispara la tarea Celery de análisis IA (igual que cuando se completa manualmente)."""
        try:
            from apps.meetings.models import Meeting
            from apps.ai_services.tasks import analyze_meeting_transcription_task
            meeting = session.meeting
            meeting.ai_analysis_status = Meeting.AI_STATUS_PENDING
            meeting.save(update_fields=['ai_analysis_status'])
            analyze_meeting_transcription_task.delay(meeting.id)
            logger.info('Análisis IA disparado para meeting %s', meeting.id)
        except Exception as exc:
            logger.error('Error disparando análisis IA: %s', exc)
