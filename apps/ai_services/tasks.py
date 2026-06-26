"""
Tareas asíncronas de Celery para Servicios de IA
Sistema Híbrido: Claude AI + Fallback basado en Reglas/OCR

Flujo:
1. Intenta usar Claude AI (precisión ~95%)
2. Si falla (tokens agotados, error API, etc.), usa sistema de reglas (precisión ~70%)
3. Registra el método utilizado para métricas comparativas
"""
from celery import shared_task
from django.utils import timezone
import time
import logging

from .models import CVAnalysis, CandidateProfileMatching, ProfileGeneration, AILog
from .services import CVAnalyzerService, MatchingService, ProfileGenerationService
from .fallback_services import RuleBasedCVParser, RuleBasedMatchingEngine, RuleBasedProfileGenerator, RuleBasedSummarizer
from .ocr_service import EnhancedTextExtractor
from apps.candidates.models import Candidate
from apps.profiles.models import Profile

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def analyze_cv_task(self, analysis_id):
    """
    Tarea asíncrona para analizar un CV (SISTEMA HÍBRIDO)
    
    Flujo:
    1. Extrae texto con OCR mejorado (pdfplumber + pytesseract fallback)
    2. Intenta análisis con Claude AI
    3. Si Claude falla, usa parser basado en reglas
    4. Registra método utilizado y confianza
    """
    try:
        analysis = CVAnalysis.objects.get(pk=analysis_id)
    except CVAnalysis.DoesNotExist:
        return {'error': 'Análisis no encontrado'}
    
    # Marcar como procesando
    analysis.status = CVAnalysis.STATUS_PROCESSING
    analysis.save()
    
    start_time = time.time()
    analysis_method = CVAnalysis.METHOD_CLAUDE_AI
    confidence_score = 95.0  # Default para IA
    
    try:
        # ===== PASO 1: Extracción de texto mejorada (OCR) =====
        file_path = analysis.document_file.path
        
        try:
            # Usar extractor mejorado con OCR
            extracted_text = EnhancedTextExtractor.extract_text(file_path)
        except Exception as ocr_error:
            logger.warning(f"OCR mejorado falló, usando extractor básico: {ocr_error}")
            # Fallback al extractor original
            try:
                service = CVAnalyzerService()
                extracted_text = service.extract_text_from_file(file_path)
            except Exception:
                extracted_text = ""
        
        if not extracted_text or len(extracted_text.strip()) < 20:
            analysis.status = CVAnalysis.STATUS_FAILED
            analysis.error_message = "No se pudo extraer texto del documento. Verifica que el archivo no esté vacío o dañado."
            analysis.processing_time = time.time() - start_time
            analysis.save()
            return {'status': 'failed', 'analysis_id': analysis.id, 'error': 'Sin texto extraído'}
        
        # Guardar texto extraído
        analysis.extracted_text = extracted_text
        analysis.save()
        
        # ===== PASO 2: Intentar análisis con Claude AI =====
        result = None
        ai_succeeded = False
        
        try:
            logger.info(f"🤖 Intentando análisis con Claude AI para CV #{analysis.id}")
            service = CVAnalyzerService()
            result = service.analyze_cv(extracted_text)
            
            if result and result.get('success'):
                ai_succeeded = True
                analysis_method = CVAnalysis.METHOD_CLAUDE_AI
                confidence_score = 95.0
                logger.info(f"✅ Claude AI exitoso para CV #{analysis.id}")
            else:
                error_msg = result.get('error', 'Respuesta no exitosa') if result else 'Sin respuesta'
                logger.warning(f"⚠️ Claude AI respondió pero sin éxito: {error_msg}")
                ai_succeeded = False
                
        except Exception as ai_error:
            logger.warning(f"⚠️ Claude AI falló para CV #{analysis.id}: {ai_error}")
            ai_succeeded = False
        
        # ===== PASO 3: Fallback a sistema de reglas si IA falló =====
        if not ai_succeeded:
            logger.info(f"🔧 Usando sistema de reglas como fallback para CV #{analysis.id}")
            try:
                parser = RuleBasedCVParser()
                result = parser.analyze_cv(extracted_text)
                analysis_method = CVAnalysis.METHOD_RULE_BASED
                confidence_score = result.get('confidence', 70.0)
                logger.info(f"✅ Sistema de reglas exitoso para CV #{analysis.id} (confianza: {confidence_score}%)")
            except Exception as rule_error:
                logger.error(f"❌ Sistema de reglas también falló: {rule_error}")
                analysis.status = CVAnalysis.STATUS_FAILED
                analysis.error_message = f"Tanto IA como reglas fallaron. IA: {str(ai_error) if 'ai_error' in dir() else 'N/A'}. Reglas: {str(rule_error)}"
                analysis.processing_time = time.time() - start_time
                analysis.analysis_method = CVAnalysis.METHOD_RULE_BASED
                analysis.save()
                return {'status': 'failed', 'analysis_id': analysis.id, 'error': str(rule_error)}
        
        # ===== PASO 4: Guardar resultados =====
        if result and result.get('success', False):
            analysis.parsed_data = result['parsed_data']
            analysis.ai_summary = result['summary']
            analysis.strengths = result['strengths']
            analysis.weaknesses = result['weaknesses']
            analysis.recommended_positions = result['recommended_positions']
            analysis.status = CVAnalysis.STATUS_COMPLETED
            analysis.analysis_method = analysis_method
            analysis.confidence_score = confidence_score
            analysis.completed_at = timezone.now()
            analysis.processing_time = time.time() - start_time
            analysis.save()
            
            # Actualizar candidato con información parseada
            candidate = analysis.candidate
            parsed_data = result['parsed_data']
            
            if parsed_data:
                datos_personales = parsed_data.get('datos_personales', {})
                if not candidate.phone and datos_personales.get('telefono'):
                    candidate.phone = datos_personales.get('telefono')
                if not candidate.city and datos_personales.get('ciudad'):
                    candidate.city = datos_personales.get('ciudad')
                if not candidate.state and datos_personales.get('estado'):
                    candidate.state = datos_personales.get('estado')
                
                if parsed_data.get('años_experiencia_total'):
                    candidate.years_of_experience = parsed_data.get('años_experiencia_total')
                
                educacion = parsed_data.get('educacion', [])
                if educacion:
                    candidate.education_level = educacion[0].get('nivel', '')
                    candidate.university = educacion[0].get('institucion', '')
                    candidate.degree = educacion[0].get('carrera', '')
                
                if parsed_data.get('habilidades_tecnicas'):
                    candidate.skills = parsed_data.get('habilidades_tecnicas')
                if parsed_data.get('idiomas'):
                    candidate.languages = parsed_data.get('idiomas')
                if parsed_data.get('certificaciones'):
                    candidate.certifications = parsed_data.get('certificaciones')
                
                candidate.ai_summary = result['summary']
                candidate.save()
            
            # Registrar en log con método
            AILog.objects.create(
                action=AILog.ACTION_CV_ANALYSIS,
                prompt=f"Analizar CV de {analysis.candidate.full_name}",
                response=result['summary'],
                tokens_input=result.get('tokens_input', 0),
                tokens_output=result.get('tokens_output', 0),
                execution_time=result.get('execution_time', 0),
                success=True,
                analysis_method=analysis_method,
                candidate=analysis.candidate,
                created_by=analysis.created_by
            )
            
            method_label = "🤖 Claude AI" if analysis_method == CVAnalysis.METHOD_CLAUDE_AI else "🔧 Reglas+OCR"
            return {
                'status': 'completed',
                'analysis_id': analysis.id,
                'summary': result['summary'],
                'method': analysis_method,
                'confidence': confidence_score,
                'method_label': method_label,
            }
        else:
            # Error en el análisis
            error_msg = result.get('error', 'Error desconocido') if result else 'Sin resultado'
            analysis.status = CVAnalysis.STATUS_FAILED
            analysis.error_message = error_msg
            analysis.analysis_method = analysis_method
            analysis.processing_time = time.time() - start_time
            analysis.save()
            
            AILog.objects.create(
                action=AILog.ACTION_CV_ANALYSIS,
                prompt=f"Analizar CV de {analysis.candidate.full_name}",
                response='',
                success=False,
                error_message=error_msg,
                analysis_method=analysis_method,
                candidate=analysis.candidate,
                created_by=analysis.created_by
            )
            
            return {'status': 'failed', 'analysis_id': analysis.id, 'error': error_msg}
            
    except Exception as e:
        analysis.status = CVAnalysis.STATUS_FAILED
        analysis.error_message = str(e)
        analysis.processing_time = time.time() - start_time
        analysis.save()
        
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)
        
        return {'status': 'failed', 'analysis_id': analysis.id, 'error': str(e)}


@shared_task(bind=True, max_retries=3)
def calculate_matching_task(self, matching_id):
    """
    Tarea asíncrona para calcular matching candidato-perfil (SISTEMA HÍBRIDO)
    
    Flujo:
    1. Intenta matching con Claude AI
    2. Si falla, usa motor de reglas (TF-IDF + ponderación)
    """
    try:
        matching = CandidateProfileMatching.objects.get(pk=matching_id)
    except CandidateProfileMatching.DoesNotExist:
        return {'error': 'Matching no encontrado'}
    
    analysis_method = CandidateProfileMatching.METHOD_CLAUDE_AI
    
    try:
        # Preparar datos del candidato
        candidate = matching.candidate
        candidate_data = {
            'nombre': candidate.full_name,
            'email': candidate.email,
            'ciudad': candidate.city,
            'estado': candidate.state,
            'puesto_actual': candidate.current_position,
            'empresa_actual': candidate.current_company,
            'años_experiencia': candidate.years_of_experience,
            'nivel_educacion': candidate.education_level,
            'universidad': candidate.university,
            'carrera': candidate.degree,
            'habilidades': candidate.skills,
            'habilidades_blandas': [],
            'idiomas': candidate.languages,
            'expectativa_salarial': {
                'minimo': float(candidate.salary_expectation_min) if candidate.salary_expectation_min else 0,
                'maximo': float(candidate.salary_expectation_max) if candidate.salary_expectation_max else 0,
                'moneda': candidate.salary_currency
            }
        }
        
        # Preparar datos del perfil
        profile = matching.profile
        profile_data = {
            'titulo': profile.position_title,
            'descripcion': profile.position_description,
            'ubicacion': {
                'ciudad': profile.location_city,
                'estado': profile.location_state,
                'remoto': profile.is_remote,
                'hibrido': profile.is_hybrid
            },
            'salario': {
                'minimo': float(profile.salary_min),
                'maximo': float(profile.salary_max),
                'moneda': profile.salary_currency,
                'periodo': profile.salary_period
            },
            'requisitos': {
                'nivel_educacion': profile.education_level,
                'años_experiencia': profile.years_experience,
                'edad_minima': profile.age_min,
                'edad_maxima': profile.age_max
            },
            'habilidades_tecnicas': profile.technical_skills,
            'habilidades_blandas': profile.soft_skills,
            'idiomas': profile.languages
        }
        
        # ===== Intentar matching con Claude AI =====
        result = None
        ai_succeeded = False
        
        try:
            logger.info(f"🤖 Intentando matching con Claude AI #{matching.id}")
            service = MatchingService()
            result = service.calculate_matching(candidate_data, profile_data)
            
            if result and result.get('success'):
                ai_succeeded = True
                analysis_method = CandidateProfileMatching.METHOD_CLAUDE_AI
                logger.info(f"✅ Claude AI matching exitoso #{matching.id}")
            else:
                logger.warning(f"⚠️ Claude AI matching sin éxito: {result.get('error', 'N/A') if result else 'Sin respuesta'}")
                
        except Exception as ai_error:
            logger.warning(f"⚠️ Claude AI matching falló #{matching.id}: {ai_error}")
        
        # ===== Fallback a motor de reglas =====
        if not ai_succeeded:
            logger.info(f"🔧 Usando motor de reglas para matching #{matching.id}")
            try:
                engine = RuleBasedMatchingEngine()
                result = engine.calculate_matching(candidate_data, profile_data)
                analysis_method = CandidateProfileMatching.METHOD_RULE_BASED
                logger.info(f"✅ Motor de reglas matching exitoso #{matching.id}")
            except Exception as rule_error:
                logger.error(f"❌ Motor de reglas también falló: {rule_error}")
                return {'status': 'failed', 'matching_id': matching.id, 'error': str(rule_error)}
        
        if result and result.get('success', False):
            # Actualizar matching con los resultados
            matching.overall_score = result['overall_score']
            matching.technical_skills_score = result['technical_skills_score']
            matching.soft_skills_score = result['soft_skills_score']
            matching.experience_score = result['experience_score']
            matching.education_score = result['education_score']
            matching.location_score = result['location_score']
            matching.salary_score = result['salary_score']
            matching.matching_analysis = result['matching_analysis']
            matching.strengths = result['strengths']
            matching.gaps = result['gaps']
            matching.recommendations = result['recommendations']
            matching.analysis_method = analysis_method
            matching.confidence_score = 95.0 if analysis_method == CandidateProfileMatching.METHOD_CLAUDE_AI else 70.0
            matching.save()
            
            # Actualizar puntuación en el candidato
            candidate.ai_match_score = result['overall_score']
            candidate.save()
            
            # Registrar en log con método
            AILog.objects.create(
                action=AILog.ACTION_MATCHING,
                prompt=f"Matching: {candidate.full_name} → {profile.position_title}",
                response=result['matching_analysis'],
                tokens_input=result.get('tokens_input', 0),
                tokens_output=result.get('tokens_output', 0),
                execution_time=result.get('execution_time', 0),
                success=True,
                analysis_method=analysis_method,
                candidate=candidate,
                profile=profile,
                created_by=matching.created_by
            )
            
            method_label = "🤖 Claude AI" if analysis_method == CandidateProfileMatching.METHOD_CLAUDE_AI else "🔧 Reglas"
            return {
                'status': 'completed',
                'matching_id': matching.id,
                'overall_score': result['overall_score'],
                'method': analysis_method,
                'method_label': method_label,
            }
        else:
            error_msg = result.get('error', 'Error desconocido') if result else 'Sin resultado'
            AILog.objects.create(
                action=AILog.ACTION_MATCHING,
                prompt=f"Matching: {candidate.full_name} → {profile.position_title}",
                response='',
                success=False,
                error_message=error_msg,
                analysis_method=analysis_method,
                candidate=candidate,
                profile=profile,
                created_by=matching.created_by
            )
            
            return {'status': 'failed', 'matching_id': matching.id, 'error': error_msg}
            
    except Exception as e:
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)
        
        return {'status': 'failed', 'matching_id': matching.id, 'error': str(e)}


@shared_task(bind=True, max_retries=3)
def generate_profile_task(self, generation_id, client_name='', create_profile=False):
    """
    Tarea asíncrona para generar perfil desde transcripción (SISTEMA HÍBRIDO)
    
    Flujo:
    1. Intenta generación con Claude AI
    2. Si falla, usa generador basado en reglas (keywords + plantillas)
    """
    try:
        generation = ProfileGeneration.objects.get(pk=generation_id)
    except ProfileGeneration.DoesNotExist:
        return {'error': 'Generación no encontrada'}
    
    # Marcar como procesando
    generation.status = ProfileGeneration.STATUS_PROCESSING
    generation.save()
    
    start_time = time.time()
    analysis_method = ProfileGeneration.METHOD_CLAUDE_AI
    
    try:
        # ===== Intentar generación con Claude AI =====
        result = None
        ai_succeeded = False
        
        try:
            logger.info(f"🤖 Intentando generación de perfil con Claude AI #{generation.id}")
            service = ProfileGenerationService()
            result = service.generate_profile_from_transcription(
                transcription=generation.meeting_transcription,
                client_name=client_name,
                additional_notes=generation.additional_notes
            )
            
            if result and result.get('success'):
                ai_succeeded = True
                analysis_method = ProfileGeneration.METHOD_CLAUDE_AI
                logger.info(f"✅ Claude AI generación exitosa #{generation.id}")
            else:
                logger.warning(f"⚠️ Claude AI generación sin éxito: {result.get('error', 'N/A') if result else 'Sin respuesta'}")
                
        except Exception as ai_error:
            logger.warning(f"⚠️ Claude AI generación falló #{generation.id}: {ai_error}")
        
        # ===== Fallback a generador basado en reglas =====
        if not ai_succeeded:
            logger.info(f"🔧 Usando generador de reglas para perfil #{generation.id}")
            try:
                generator = RuleBasedProfileGenerator()
                result = generator.generate_profile_from_transcription(
                    transcription=generation.meeting_transcription,
                    client_name=client_name,
                    additional_notes=generation.additional_notes
                )
                analysis_method = ProfileGeneration.METHOD_RULE_BASED
                logger.info(f"✅ Generador de reglas exitoso #{generation.id}")
            except Exception as rule_error:
                logger.error(f"❌ Generador de reglas también falló: {rule_error}")
                generation.status = ProfileGeneration.STATUS_FAILED
                generation.error_message = str(rule_error)
                generation.processing_time = time.time() - start_time
                generation.analysis_method = ProfileGeneration.METHOD_RULE_BASED
                generation.save()
                return {'status': 'failed', 'generation_id': generation.id, 'error': str(rule_error)}
        
        if result and result.get('success', False):
            generation.generated_profile_data = result['profile_data']
            generation.status = ProfileGeneration.STATUS_COMPLETED
            generation.analysis_method = analysis_method
            generation.completed_at = timezone.now()
            generation.processing_time = time.time() - start_time
            generation.save()
            
            if create_profile and result['profile_data']:
                profile_data = result['profile_data']
                # TODO: Implementar creación automática de perfil
                pass
            
            # Registrar en log con método
            AILog.objects.create(
                action=AILog.ACTION_PROFILE_GENERATION,
                prompt=f"Generar perfil para {client_name}",
                response=str(result['profile_data']),
                tokens_input=result.get('tokens_input', 0),
                tokens_output=result.get('tokens_output', 0),
                execution_time=result.get('execution_time', 0),
                success=True,
                analysis_method=analysis_method,
                created_by=generation.created_by
            )
            
            method_label = "🤖 Claude AI" if analysis_method == ProfileGeneration.METHOD_CLAUDE_AI else "🔧 Reglas"
            return {
                'status': 'completed',
                'generation_id': generation.id,
                'profile_data': result['profile_data'],
                'method': analysis_method,
                'method_label': method_label,
            }
        else:
            error_msg = result.get('error', 'Error desconocido') if result else 'Sin resultado'
            generation.status = ProfileGeneration.STATUS_FAILED
            generation.error_message = error_msg
            generation.analysis_method = analysis_method
            generation.processing_time = time.time() - start_time
            generation.save()
            
            AILog.objects.create(
                action=AILog.ACTION_PROFILE_GENERATION,
                prompt=f"Generar perfil para {client_name}",
                response='',
                success=False,
                error_message=error_msg,
                analysis_method=analysis_method,
                created_by=generation.created_by
            )
            
            return {'status': 'failed', 'generation_id': generation.id, 'error': error_msg}
            
    except Exception as e:
        generation.status = ProfileGeneration.STATUS_FAILED
        generation.error_message = str(e)
        generation.processing_time = time.time() - start_time
        generation.save()

        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)

        return {'status': 'failed', 'generation_id': generation.id, 'error': str(e)}


@shared_task(bind=True, max_retries=2)
def analyze_meeting_transcription_task(self, meeting_id):
    """
    Tarea asíncrona para analizar la transcripción de una entrevista con Gemini AI.

    Flujo completo:
    1. Carga la reunión y verifica que tenga teams_meeting_id
    2. Si no hay transcripción en BD → la descarga desde Teams Graph API
    3. Envía transcripción a Gemini 2.5 Flash para análisis
    4. Guarda resultado en Meeting.ai_analysis_result + Meeting.ai_analysis_status
    5. Crea un InterviewFeedback marcado como generado por IA

    Esta tarea se ejecuta tras marcar una reunión como completada.
    Teams puede tardar 5-15 minutos en procesar el transcript; si no está listo,
    reintenta hasta 2 veces con 10 min de espera entre intentos.
    """
    from apps.meetings.models import Meeting, InterviewFeedback

    try:
        # MongoDB no soporta prefetch_related() sobre M2M (interviewers);
        # se accede de forma perezosa donde se necesite.
        meeting = Meeting.objects.select_related(
            'profile',
            'candidate_profile__candidate',
            'created_by',
        ).get(pk=meeting_id)
    except Meeting.DoesNotExist:
        logger.error('analyze_meeting_transcription_task: meeting %s no existe', meeting_id)
        return {'status': 'failed', 'error': 'Reunión no encontrada'}

    # Marcar como procesando
    meeting.ai_analysis_status = Meeting.AI_STATUS_PROCESSING
    meeting.save(update_fields=['ai_analysis_status'])

    # ── Paso 1: Obtener transcripción ────────────────────────────────────────
    transcript = meeting.transcription  # Puede ya estar guardada

    if not transcript and meeting.teams_meeting_id:
        logger.info(
            'Meeting %s: sin transcripción local, descargando desde Teams...', meeting_id
        )
        try:
            from apps.meetings.teams_service import fetch_meeting_transcript, teams_is_configured
            if teams_is_configured():
                transcript = fetch_meeting_transcript(meeting.teams_meeting_id)
                if transcript:
                    meeting.transcription = transcript
                    meeting.save(update_fields=['transcription'])
                    logger.info(
                        'Meeting %s: transcripción descargada (%d caracteres)',
                        meeting_id, len(transcript)
                    )
                else:
                    logger.info(
                        'Meeting %s: Teams aún no tiene la transcripción lista. '
                        'Reintentando en 10 minutos...', meeting_id
                    )
                    # Reintentar: Teams puede tardar hasta 15 min en procesar
                    meeting.ai_analysis_status = Meeting.AI_STATUS_PENDING
                    meeting.save(update_fields=['ai_analysis_status'])
                    raise self.retry(countdown=600)  # 10 minutos
            else:
                logger.info('Meeting %s: Teams no configurado, omitiendo fetch de transcript', meeting_id)
        except Exception as exc:
            if 'Retry' in type(exc).__name__:
                raise
            logger.warning('Meeting %s: error al descargar transcript: %s', meeting_id, exc)

    if not transcript or len(transcript.strip()) < 100:
        logger.info(
            'Meeting %s: sin transcripción disponible (longitud: %d). '
            'Marcando como omitido.',
            meeting_id, len(transcript or '')
        )
        meeting.ai_analysis_status = Meeting.AI_STATUS_SKIPPED
        meeting.save(update_fields=['ai_analysis_status'])
        return {'status': 'skipped', 'meeting_id': meeting_id, 'reason': 'Sin transcripción'}

    # ── Paso 2: Obtener contexto de la reunión ───────────────────────────────
    job_title = ''
    if meeting.profile_id:
        job_title = meeting.profile.position_title
    elif meeting.candidate_profile_id and meeting.candidate_profile.profile_id:
        job_title = meeting.candidate_profile.profile.position_title

    candidate_name = meeting.get_candidate_display()

    # ── Paso 3: Analizar con Gemini ──────────────────────────────────────────
    logger.info(
        'Meeting %s: analizando transcripción con Gemini (candidato: %s, puesto: %s)',
        meeting_id, candidate_name, job_title
    )

    from .gemini_service import analyze_interview_transcript
    result = analyze_interview_transcript(
        transcript=transcript,
        job_title=job_title,
        candidate_name=candidate_name,
        interview_type=meeting.interview_type,
    )

    if not result.get('success'):
        error_msg = result.get('error', 'Error desconocido en Gemini')
        logger.error('Meeting %s: Gemini falló: %s', meeting_id, error_msg)
        meeting.ai_analysis_status = Meeting.AI_STATUS_FAILED
        meeting.ai_analysis_result = {'error': error_msg}
        meeting.save(update_fields=['ai_analysis_status', 'ai_analysis_result'])
        return {'status': 'failed', 'meeting_id': meeting_id, 'error': error_msg}

    # ── Paso 4: Guardar resultado en la reunión ──────────────────────────────
    meeting.ai_analysis_status = Meeting.AI_STATUS_COMPLETED
    meeting.ai_analysis_result = result
    meeting.save(update_fields=['ai_analysis_status', 'ai_analysis_result'])

    logger.info(
        'Meeting %s: análisis completado — rating: %s/10, recomendación: %s, '
        'confianza: %s%%',
        meeting_id,
        result.get('overall_rating'),
        result.get('recommendation'),
        result.get('confidence'),
    )

    # ── Paso 5: Crear InterviewFeedback generado por IA ─────────────────────
    # Usar el primer entrevistador o el creador de la reunión como "autor" del feedback
    ai_author = meeting.interviewers.filter(is_active=True).first() or meeting.created_by

    if ai_author:
        # Solo crear si no existe ya un feedback de este "autor" para esta reunión
        feedback, created = InterviewFeedback.objects.get_or_create(
            meeting=meeting,
            interviewer=ai_author,
            defaults={
                'overall_rating': result.get('overall_rating', 5),
                'technical_score': result.get('technical_score'),
                'soft_skills_score': result.get('soft_skills_score'),
                'communication_score': result.get('communication_score'),
                'recommendation': result.get('recommendation', 'hold'),
                'strengths': result.get('strengths', ''),
                'weaknesses': result.get('weaknesses', ''),
                'notes': _build_ai_notes(result),
                'is_ai_generated': True,
            }
        )
        if created:
            logger.info(
                'Meeting %s: InterviewFeedback IA creado (id=%s)',
                meeting_id, feedback.id
            )
        else:
            logger.info(
                'Meeting %s: ya existía feedback de %s, no se sobreescribió',
                meeting_id, ai_author
            )
    else:
        logger.warning('Meeting %s: no hay autor disponible para crear InterviewFeedback IA', meeting_id)

    return {
        'status': 'completed',
        'meeting_id': meeting_id,
        'overall_rating': result.get('overall_rating'),
        'recommendation': result.get('recommendation'),
        'confidence': result.get('confidence'),
    }


def _build_ai_notes(result: dict) -> str:
    """
    Construye el texto de 'notes' del feedback combinando el análisis de Gemini
    con los campos adicionales (key_topics, red_flags, etc.).
    """
    parts = []

    if result.get('notes'):
        parts.append(result['notes'])

    key_topics = result.get('key_topics', [])
    if key_topics:
        parts.append('\n\n📌 TEMAS CLAVE DISCUTIDOS:\n• ' + '\n• '.join(key_topics))

    candidate_questions = result.get('candidate_questions', [])
    if candidate_questions:
        parts.append('\n\n❓ PREGUNTAS DEL CANDIDATO:\n• ' + '\n• '.join(candidate_questions))

    red_flags = result.get('red_flags', [])
    if red_flags:
        parts.append('\n\n⚠️ SEÑALES DE ALERTA:\n• ' + '\n• '.join(red_flags))

    confidence = result.get('confidence', 0)
    parts.append(f'\n\n[Análisis generado automáticamente por Gemini AI — confianza: {confidence}%]')

    return ''.join(parts)