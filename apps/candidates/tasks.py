"""
Tareas asíncronas de Celery para Candidatos
Sistema Híbrido: Claude AI + Fallback basado en Reglas/OCR
"""
from celery import shared_task, group
from django.utils import timezone
from django.core.files.base import ContentFile
from django.db import transaction
import time
import os
import logging

from .models import Candidate, CandidateDocument, CandidateProfile
from apps.profiles.models import Profile
from apps.ai_services.models import CVAnalysis, CandidateProfileMatching, AILog
from apps.ai_services.services import CVAnalyzerService, MatchingService
from apps.ai_services.tasks import analyze_cv_task, calculate_matching_task
from apps.ai_services.fallback_services import RuleBasedCVParser, RuleBasedMatchingEngine
from apps.ai_services.ocr_service import EnhancedTextExtractor

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def process_single_cv_for_bulk_upload(
    self,
    cv_file_path: str,
    cv_filename: str,
    profile_id: int = None,
    created_by_id: int = None
):
    """
    Procesa un solo CV en el contexto de carga masiva (SISTEMA HÍBRIDO)
    Delega a _process_single_cv_sync que tiene la lógica completa.
    """
    return _process_single_cv_sync(cv_file_path, cv_filename, profile_id, created_by_id)


@shared_task
def bulk_upload_cvs_task(
    cv_files_data: list,
    profile_id: int = None,
    created_by_id: int = None
):
    """
    Tarea principal para procesar múltiples CVs secuencialmente
    
    Args:
        cv_files_data: Lista de dicts con {'path': ..., 'filename': ...}
        profile_id: ID del perfil opcional
        created_by_id: ID del usuario
        
    Returns:
        Dict con resumen de resultados
    """
    start_time = time.time()
    results = []
    
    # Procesar cada CV secuencialmente (sin crear subtareas)
    for cv_data in cv_files_data:
        try:
            # Llamar la función directamente SIN el decorador de tarea
            result = _process_single_cv_sync(
                cv_data['path'],
                cv_data['filename'],
                profile_id,
                created_by_id
            )
            results.append(result)
        except Exception as e:
            results.append({
                'success': False,
                'filename': cv_data['filename'],
                'error': str(e),
                'candidate_id': None
            })
    
    # Procesar resultados
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    created_candidates = [r for r in successful if r.get('created', False)]
    updated_candidates = [r for r in successful if not r.get('created', False)]
    
    return {
        'total_processed': len(results),
        'successful': len(successful),
        'failed': len(failed),
        'created': len(created_candidates),
        'updated': len(updated_candidates),
        'successful_details': successful,
        'failed_details': failed,
        'total_time': time.time() - start_time
    }


def _process_single_cv_sync(
    cv_file_path: str,
    cv_filename: str,
    profile_id: int = None,
    created_by_id: int = None
):
    """
    Procesa un solo CV de forma síncrona con SISTEMA HÍBRIDO
    
    Flujo:
    1. Extrae texto con OCR mejorado (pdfplumber + pytesseract)
    2. Intenta análisis con Claude AI
    3. Si Claude falla, usa parser basado en reglas
    4. Crea candidato con datos extraídos
    5. Si hay perfil, crea aplicación y calcula matching (también híbrido)
    """
    start_time = time.time()
    analysis_method = 'claude_ai'
    confidence_score = 95.0
    
    try:
        # ===== PASO 1: Extracción de texto mejorada (OCR) =====
        logger.info(f"📄 Extrayendo texto de {cv_filename}")
        extracted_text = ""
        
        try:
            extracted_text = EnhancedTextExtractor.extract_text(cv_file_path)
        except Exception as ocr_err:
            logger.warning(f"⚠️ OCR mejorado falló para {cv_filename}: {ocr_err}")
            try:
                service = CVAnalyzerService()
                extracted_text = service.extract_text_from_file(cv_file_path)
            except Exception:
                pass
        
        if not extracted_text or len(extracted_text.strip()) < 30:
            return {
                'success': False,
                'filename': cv_filename,
                'error': 'No se pudo extraer texto suficiente del CV. Verifica que no esté vacío o sea una imagen sin OCR.',
                'candidate_id': None
            }
        
        # ===== PASO 2: Análisis Híbrido (Claude AI → Reglas) =====
        analysis_result = None
        ai_succeeded = False
        
        # Intentar con Claude AI
        try:
            logger.info(f"🤖 Intentando análisis con Claude AI para {cv_filename}")
            service = CVAnalyzerService()
            analysis_result = service.analyze_cv(extracted_text)
            
            if analysis_result and analysis_result.get('success'):
                ai_succeeded = True
                analysis_method = 'claude_ai'
                confidence_score = 95.0
                logger.info(f"✅ Claude AI exitoso para {cv_filename}")
            else:
                logger.warning(f"⚠️ Claude AI no exitoso para {cv_filename}")
        except Exception as ai_err:
            logger.warning(f"⚠️ Claude AI falló para {cv_filename}: {ai_err}")
        
        # Fallback a sistema de reglas
        if not ai_succeeded:
            try:
                logger.info(f"🔧 Usando sistema de reglas para {cv_filename}")
                parser = RuleBasedCVParser()
                analysis_result = parser.analyze_cv(extracted_text)
                analysis_method = 'rule_based'
                confidence_score = analysis_result.get('confidence', 70.0)
                logger.info(f"✅ Sistema de reglas exitoso para {cv_filename} (confianza: {confidence_score}%)")
            except Exception as rule_err:
                logger.error(f"❌ Sistema de reglas también falló para {cv_filename}: {rule_err}")
                return {
                    'success': False,
                    'filename': cv_filename,
                    'error': f'Tanto IA como reglas fallaron: {str(rule_err)}',
                    'candidate_id': None
                }
        
        if not analysis_result or not analysis_result.get('success'):
            return {
                'success': False,
                'filename': cv_filename,
                'error': analysis_result.get('error', 'Error en análisis') if analysis_result else 'Sin resultado',
                'candidate_id': None
            }
        
        parsed_data = analysis_result['parsed_data']
        
        # ===== PASO 3: Extraer datos del candidato =====
        datos = parsed_data.get('datos_personales', {})
        email = datos.get('email', '').strip()
        nombre_completo = datos.get('nombre_completo', datos.get('nombre', '')).strip()
        
        # Si no hay nombre, intentar con el nombre del archivo
        if not nombre_completo:
            nombre_completo = cv_filename.replace('.pdf', '').replace('.docx', '').replace('_', ' ').replace('-', ' ').title()
        
        # Separar first/last name
        nombres = nombre_completo.split() if nombre_completo else ['Sin', 'Nombre']
        first_name = nombres[0] if nombres else 'Sin'
        last_name = ' '.join(nombres[1:]) if len(nombres) > 1 else 'Nombre'
        
        # ===== PASO 4: Buscar o crear candidato =====
        candidate = None
        created = False
        
        if email:
            candidate = Candidate.objects.filter(email__iexact=email).first()
        
        if not candidate and nombre_completo and nombre_completo != 'Sin Nombre':
            if len(nombres) >= 2:
                candidate = Candidate.objects.filter(
                    first_name__iexact=nombres[0],
                    last_name__icontains=nombres[-1]
                ).first()
        
        with transaction.atomic():
            if not candidate:
                candidate = Candidate.objects.create(
                    first_name=first_name,
                    last_name=last_name,
                    email=email or f"sin_email_{timezone.now().timestamp()}@temporal.com",
                    phone=datos.get('telefono', ''),
                    city=datos.get('ciudad', ''),
                    state=datos.get('estado', ''),
                    country=datos.get('pais', 'México'),
                    created_by_id=created_by_id
                )
                created = True
            
            # ===== PASO 5: Actualizar datos del candidato =====
            if datos.get('telefono') and not candidate.phone:
                candidate.phone = datos.get('telefono')
            if datos.get('ciudad') and not candidate.city:
                candidate.city = datos.get('ciudad')
            if datos.get('linkedin'):
                candidate.linkedin_url = datos.get('linkedin')
            
            # Experiencia
            experiencia = parsed_data.get('experiencia_laboral', [])
            if experiencia:
                ultima = experiencia[0]
                candidate.current_position = ultima.get('puesto', '')
                candidate.current_company = ultima.get('empresa', '')
                
                total_exp = parsed_data.get('años_experiencia_total', 0)
                if not total_exp:
                    for exp in experiencia:
                        duracion = exp.get('duracion', '')
                        if 'año' in duracion.lower():
                            try:
                                anos = int(''.join(filter(str.isdigit, duracion.split('año')[0])))
                                total_exp += anos
                            except:
                                pass
                if total_exp > 0:
                    candidate.years_of_experience = total_exp
            
            # Educación
            educacion = parsed_data.get('educacion', [])
            if educacion:
                ed = educacion[0]
                nivel = ed.get('nivel', ed.get('titulo', '')).lower()
                niveles = {
                    'doctorado': 'doctorate', 'maestría': 'masters',
                    'licenciatura': 'bachelors', 'ingeniería': 'bachelors',
                    'técnico': 'technical', 'preparatoria': 'high_school',
                    'bachillerato': 'high_school',
                }
                for key, value in niveles.items():
                    if key in nivel:
                        candidate.education_level = value
                        break
                candidate.university = ed.get('institucion', '')
                candidate.degree = ed.get('carrera', ed.get('titulo', ''))
            
            # Habilidades
            habilidades_tecnicas = parsed_data.get('habilidades_tecnicas', parsed_data.get('habilidades', {}).get('tecnicas', []))
            habilidades_blandas = parsed_data.get('habilidades_blandas', parsed_data.get('habilidades', {}).get('blandas', []))
            idiomas = parsed_data.get('idiomas', parsed_data.get('habilidades', {}).get('idiomas', []))
            
            if habilidades_tecnicas:
                candidate.skills = habilidades_tecnicas
            if idiomas:
                candidate.languages = idiomas
            
            candidate.ai_summary = analysis_result.get('summary', '')
            candidate.save()
            
            # ===== PASO 6: Guardar CV como documento =====
            with open(cv_file_path, 'rb') as f:
                content = f.read()
                doc = CandidateDocument.objects.create(
                    candidate=candidate,
                    document_type='cv',
                    uploaded_by_id=created_by_id
                )
                doc.file.save(cv_filename, ContentFile(content))
            
            # ===== PASO 7: Crear CVAnalysis =====
            cv_analysis = CVAnalysis.objects.create(
                candidate=candidate,
                document_file=doc.file,
                extracted_text=extracted_text,
                parsed_data=parsed_data,
                ai_summary=analysis_result.get('summary', ''),
                strengths=analysis_result.get('strengths', []),
                weaknesses=analysis_result.get('weaknesses', []),
                recommended_positions=analysis_result.get('recommended_positions', []),
                status=CVAnalysis.STATUS_COMPLETED,
                analysis_method=analysis_method,
                confidence_score=confidence_score,
                completed_at=timezone.now(),
                processing_time=time.time() - start_time,
                created_by_id=created_by_id
            )
            
            # ===== PASO 8: Matching + Aplicación al perfil =====
            matching_score = None
            matching_details = None
            if profile_id:
                try:
                    profile = Profile.objects.get(pk=profile_id)
                    
                    # Crear relación candidato-perfil (APLICACIÓN)
                    cp, _ = CandidateProfile.objects.get_or_create(
                        candidate=candidate,
                        profile=profile,
                        defaults={
                            'status': 'applied',
                            'notes': f'Candidato agregado por carga masiva de CVs ({analysis_method})'
                        }
                    )
                    
                    # Calcular matching con sistema híbrido
                    matching_method = 'claude_ai'
                    try:
                        logger.info(f"🤖 Calculando matching IA para {cv_filename}")
                        matching_service = MatchingService()
                        
                        # Preparar datos
                        candidate_data = {
                            'nombre': candidate.full_name,
                            'email': candidate.email,
                            'ciudad': candidate.city or '',
                            'estado': candidate.state or '',
                            'puesto_actual': candidate.current_position or '',
                            'empresa_actual': candidate.current_company or '',
                            'años_experiencia': candidate.years_of_experience or 0,
                            'nivel_educacion': candidate.education_level or '',
                            'habilidades': habilidades_tecnicas or [],
                            'habilidades_blandas': habilidades_blandas or [],
                            'idiomas': idiomas or [],
                        }
                        
                        profile_data = {
                            'titulo': profile.position_title,
                            'descripcion': profile.position_description or '',
                            'ubicacion': {
                                'ciudad': profile.location_city or '',
                                'estado': profile.location_state or '',
                                'remoto': getattr(profile, 'is_remote', False),
                                'hibrido': getattr(profile, 'is_hybrid', False)
                            },
                            'salario': {
                                'minimo': float(profile.salary_min) if profile.salary_min else 0,
                                'maximo': float(profile.salary_max) if profile.salary_max else 0,
                            },
                            'requisitos': {
                                'nivel_educacion': profile.education_level or '',
                                'años_experiencia': profile.years_experience or 0,
                            },
                            'habilidades_tecnicas': profile.technical_skills or [],
                            'habilidades_blandas': profile.soft_skills or [],
                            'idiomas': profile.languages or []
                        }
                        
                        matching_result = matching_service.calculate_matching(candidate_data, profile_data)
                        
                        if matching_result.get('success'):
                            matching_method = 'claude_ai'
                        else:
                            raise Exception("Claude matching no exitoso")
                            
                    except Exception as match_ai_err:
                        logger.warning(f"⚠️ Matching IA falló: {match_ai_err}, usando reglas")
                        try:
                            engine = RuleBasedMatchingEngine()
                            matching_result = engine.calculate_matching(candidate_data, profile_data)
                            matching_method = 'rule_based'
                        except Exception as match_rule_err:
                            logger.error(f"❌ Matching reglas falló: {match_rule_err}")
                            matching_result = None
                    
                    if matching_result and matching_result.get('success'):
                        matching, _ = CandidateProfileMatching.objects.update_or_create(
                            candidate=candidate,
                            profile=profile,
                            defaults={
                                'overall_score': matching_result.get('overall_score', 0),
                                'technical_skills_score': matching_result.get('technical_skills_score', 0),
                                'soft_skills_score': matching_result.get('soft_skills_score', 0),
                                'experience_score': matching_result.get('experience_score', 0),
                                'education_score': matching_result.get('education_score', 0),
                                'location_score': matching_result.get('location_score', 0),
                                'salary_score': matching_result.get('salary_score', 0),
                                'matching_analysis': matching_result.get('matching_analysis', ''),
                                'strengths': matching_result.get('strengths', []),
                                'gaps': matching_result.get('gaps', []),
                                'recommendations': matching_result.get('recommendations', ''),
                                'analysis_method': matching_method,
                                'confidence_score': 95.0 if matching_method == 'claude_ai' else 70.0,
                                'created_by_id': created_by_id
                            }
                        )
                        matching_score = matching.overall_score
                        matching_details = {
                            'overall': matching_result.get('overall_score', 0),
                            'technical': matching_result.get('technical_skills_score', 0),
                            'experience': matching_result.get('experience_score', 0),
                            'education': matching_result.get('education_score', 0),
                            'method': matching_method,
                        }
                        
                        # Actualizar en CandidateProfile
                        cp.match_percentage = matching_score
                        cp.save()
                        
                        logger.info(f"✅ Matching calculado: {matching_score}% ({matching_method})")
                    
                except Profile.DoesNotExist:
                    logger.warning(f"Perfil {profile_id} no encontrado")
            
            # ===== PASO 9: Log de IA =====
            AILog.objects.create(
                action=AILog.ACTION_CV_ANALYSIS,
                prompt=f"Análisis masivo de CV: {cv_filename}",
                response=analysis_result.get('summary', '')[:500],
                model_used='claude-3-sonnet-20240229' if analysis_method == 'claude_ai' else 'rule_based',
                tokens_input=analysis_result.get('tokens_input', 0),
                tokens_output=analysis_result.get('tokens_output', 0),
                execution_time=time.time() - start_time,
                success=True,
                analysis_method=analysis_method,
                candidate=candidate,
                profile_id=profile_id,
                created_by_id=created_by_id
            )
        
        # Limpiar archivo temporal
        try:
            if os.path.exists(cv_file_path):
                os.remove(cv_file_path)
        except:
            pass
        
        method_label = "🤖 Claude AI" if analysis_method == 'claude_ai' else "🔧 Reglas+OCR"
        return {
            'success': True,
            'filename': cv_filename,
            'candidate_id': candidate.id,
            'candidate_name': candidate.full_name,
            'candidate_email': candidate.email,
            'created': created,
            'matching_score': matching_score,
            'matching_details': matching_details,
            'analysis_method': analysis_method,
            'method_label': method_label,
            'confidence_score': confidence_score,
            'summary': analysis_result.get('summary', '')[:200],
            'strengths': analysis_result.get('strengths', [])[:3],
            'recommended_positions': analysis_result.get('recommended_positions', [])[:3],
            'processing_time': time.time() - start_time
        }
        
    except Exception as e:
        logger.error(f"❌ Error procesando {cv_filename}: {e}")
        try:
            if os.path.exists(cv_file_path):
                os.remove(cv_file_path)
        except:
            pass
        
        return {
            'success': False,
            'filename': cv_filename,
            'error': str(e),
            'candidate_id': None
        }


# ══════════════════════════════════════════════════════════════════════════════
# TAREAS: VERIFICACIÓN DE CÉDULA PROFESIONAL (OCR específico + consulta SEP/RNP)
# ══════════════════════════════════════════════════════════════════════════════

@shared_task(bind=True, max_retries=2, name='candidates.extract_professional_license_data')
def extract_professional_license_data_task(self, verification_id):
    """
    Ejecuta extracción OCR específica para cédulas profesionales.

    Esta fase aún no consulta SEP; solo prepara datos estructurados y una
    comparación interna mínima para dejar lista la siguiente etapa.
    """
    from .professional_license_service import extract_professional_license_data
    from .models import CandidateProfessionalLicenseVerification
    from .professional_license_sep_service import verify_professional_license_with_sep

    try:
        result = extract_professional_license_data(verification_id)

        if result.get('status') == CandidateProfessionalLicenseVerification.STATUS_EXTRACTED:
            try:
                task = verify_professional_license_with_sep_task.delay(verification_id)
                verification = CandidateProfessionalLicenseVerification.objects.get(pk=verification_id)
                comparison_summary = dict(verification.comparison_summary or {})
                comparison_summary['sep_verification_task_id'] = task.id
                comparison_summary['sep_verification_task_name'] = verify_professional_license_with_sep_task.name
                comparison_summary['official_lookup'] = {
                    'status': 'queued',
                    'search_method': 'license_number',
                    'license_number': comparison_summary.get('official_lookup', {}).get('license_number', ''),
                }
                verification.status = CandidateProfessionalLicenseVerification.STATUS_QUEUED
                verification.comparison_summary = comparison_summary
                verification.evidence_summary = (
                    f"{verification.evidence_summary} Consulta oficial SEP en cola.".strip()
                    if 'Consulta oficial SEP en cola.' not in verification.evidence_summary
                    else verification.evidence_summary
                )
                verification.save(update_fields=['status', 'comparison_summary', 'evidence_summary', 'updated_at'])
                result['status'] = verification.status
                result['sep_verification_task_id'] = task.id
            except Exception:
                logger.exception(
                    'No se pudo encolar consulta SEP para verification_id=%s; se ejecutará de forma síncrona.',
                    verification_id,
                )
                return verify_professional_license_with_sep(verification_id)

        return result
    except CandidateProfessionalLicenseVerification.DoesNotExist:
        logger.warning('Verification %s ya no existe; se omite extracción.', verification_id)
        return {'verification_id': verification_id, 'status': 'missing'}
    except Exception as exc:
        logger.exception('Error extrayendo datos de cédula: verification_id=%s', verification_id)

        if self.request.retries < self.max_retries:
            raise self.retry(exc=exc, countdown=20 * (self.request.retries + 1))

        CandidateProfessionalLicenseVerification.objects.filter(pk=verification_id).update(
            status=CandidateProfessionalLicenseVerification.STATUS_ERROR,
            last_error=str(exc),
            evidence_summary=(
                'Falló la extracción OCR específica de la cédula profesional. '
                'Se requiere revisión manual antes de continuar a la consulta SEP.'
            ),
        )
        return {'verification_id': verification_id, 'status': 'error', 'error': str(exc)}


@shared_task(bind=True, max_retries=2, name='candidates.verify_professional_license_with_sep')
def verify_professional_license_with_sep_task(self, verification_id):
    """
    Consulta el registro oficial SEP/RNP y normaliza el resultado dentro de la
    entidad de verificación de cédula profesional.
    """
    from .models import CandidateProfessionalLicenseVerification
    from .professional_license_sep_service import verify_professional_license_with_sep

    try:
        return verify_professional_license_with_sep(verification_id)
    except CandidateProfessionalLicenseVerification.DoesNotExist:
        logger.warning('Verification %s ya no existe; se omite consulta SEP.', verification_id)
        return {'verification_id': verification_id, 'status': 'missing'}
    except Exception as exc:
        logger.exception('Error consultando SEP/RNP para verification_id=%s', verification_id)

        if self.request.retries < self.max_retries:
            raise self.retry(exc=exc, countdown=30 * (self.request.retries + 1))

        CandidateProfessionalLicenseVerification.objects.filter(pk=verification_id).update(
            status=CandidateProfessionalLicenseVerification.STATUS_ERROR,
            last_error=str(exc),
            evidence_summary=(
                'Falló la consulta oficial SEP/RNP para la cédula profesional. '
                'Se requiere revisión manual antes de continuar.'
            ),
        )
        return {'verification_id': verification_id, 'status': 'error', 'error': str(exc)}


# ══════════════════════════════════════════════════════════════════════════════
# TAREA: BÚSQUEDA DE TALENTO EXTERNO (People Data Labs)
# ══════════════════════════════════════════════════════════════════════════════

@shared_task(bind=True, max_retries=2, name='candidates.search_pdl_candidates')
def search_pdl_candidates(self, search_id):
    """
    Busca candidatos en People Data Labs usando los datos del perfil de búsqueda.
    Almacena resultados en ExternalCandidate.
    """
    from django.conf import settings
    from .models import ExternalCandidate, ExternalCandidateSearch

    search = ExternalCandidateSearch.objects.select_related('profile').get(pk=search_id)
    profile = search.profile

    search.status = ExternalCandidateSearch.STATUS_RUNNING
    search.task_id = self.request.id or ''
    search.save(update_fields=['status', 'task_id'])

    try:
        api_key = getattr(settings, 'PDL_API_KEY', '')
        if not api_key:
            raise ValueError("PDL_API_KEY no está configurada en settings/env")

        from peopledatalabs import PDLPY
        client = PDLPY(api_key=api_key)

        # ---- Construir query SQL de PDL ----
        # NOTA: PDL usa datos en inglés. Solo filtramos por país para maximizar resultados.
        # El score de matching por skills se calcula en Python después de obtener los datos.
        tech_skills = profile.technical_skills or []

        # Solo título y país — lo más amplio posible para obtener resultados
        conditions = ["location_country = 'mexico'"]

        if profile.position_title:
            title_clean = profile.position_title.replace("'", "''")
            conditions.append(f"job_title LIKE '%{title_clean}%'")

        where_clause = " AND ".join(conditions)

        params = {
            "sql": f"SELECT * FROM person WHERE {where_clause}",
            "size": 10,
            "pretty": False,
        }

        logger.info(f"[PDL] Search #{search_id} – query: {params['sql']}")

        response = client.person.search(**params).json()

        status_code = response.get("status")
        if status_code == 404:
            # PDL 404 = ningún registro coincide — es un resultado válido (lista vacía)
            logger.info(f"[PDL] Search #{search_id} – sin resultados (404 not_found)")
            people = []
        elif status_code != 200:
            raise RuntimeError(
                f"PDL respondió con status {status_code}: {response.get('error', response.get('message', ''))}"
            )
        else:
            people = response.get("data", [])
        credits_used = len(people)
        created_count = 0

        for person in people:
            pdl_id = person.get("id", "")
            # Evitar duplicados para este perfil
            if ExternalCandidate.objects.filter(profile=profile, external_id=pdl_id, source=ExternalCandidate.SOURCE_PDL).exists():
                continue

            # Extraer experiencia laboral
            work_exp = person.get("experience", [])
            work_history = [
                {
                    "title": exp.get("title", {}).get("name", ""),
                    "company": exp.get("company", {}).get("name", ""),
                    "start": exp.get("start_date", ""),
                    "end": exp.get("end_date", ""),
                }
                for exp in work_exp[:5]
            ]

            # Extraer educación
            edu_list = person.get("education", [])
            education = [
                {
                    "school": edu.get("school", {}).get("name", ""),
                    "degree": edu.get("degrees", [""])[0] if edu.get("degrees") else "",
                    "field": edu.get("majors", [""])[0] if edu.get("majors") else "",
                    "end": edu.get("end_date", ""),
                }
                for edu in edu_list[:3]
            ]

            # Puntuación simple: más skills que coincidan = mayor score
            profile_skills_lower = {s.lower() for s in (tech_skills or [])}
            person_skills_lower = {s.lower() for s in (person.get("skills") or [])}
            if profile_skills_lower:
                match_score = int(
                    len(profile_skills_lower & person_skills_lower) / len(profile_skills_lower) * 80
                ) + 20
            else:
                match_score = 50

            city = person.get("location_locality", "")
            state = person.get("location_region", "")
            country = person.get("location_country", "")

            # PDL free tier: linkedin_url puede estar disponible
            linkedin_url = person.get("linkedin_url", "") or ""
            if linkedin_url and not linkedin_url.startswith("http"):
                linkedin_url = f"https://{linkedin_url}"

            ExternalCandidate.objects.create(
                profile=profile,
                source=ExternalCandidate.SOURCE_PDL,
                external_id=pdl_id,
                full_name=person.get("full_name", "Sin nombre"),
                first_name=person.get("first_name", ""),
                last_name=person.get("last_name", ""),
                job_title=person.get("job_title", ""),
                company=person.get("job_company_name", ""),
                industry=person.get("industry", ""),
                city=city,
                state=state,
                country=country,
                skills=list(person.get("skills") or []),
                work_history=work_history,
                education=education,
                linkedin_url=linkedin_url,
                email=person.get("work_email", "") or "",
                match_score=match_score,
            )
            created_count += 1

        search.status = ExternalCandidateSearch.STATUS_COMPLETED
        search.results_count = created_count
        search.credits_used = credits_used
        search.completed_at = timezone.now()
        search.save(update_fields=['status', 'results_count', 'credits_used', 'completed_at'])

        logger.info(f"[PDL] Search #{search_id} completada – {created_count} nuevos candidatos")
        return {"search_id": search_id, "results": created_count}

    except Exception as exc:
        logger.exception(f"[PDL] Error en Search #{search_id}: {exc}")
        search.status = ExternalCandidateSearch.STATUS_FAILED
        search.error_message = str(exc)
        search.completed_at = timezone.now()
        search.save(update_fields=['status', 'error_message', 'completed_at'])
        raise self.retry(exc=exc, countdown=30)