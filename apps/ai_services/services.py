"""
Servicios de IA - Integración con Claude API (Anthropic)
Usa formato TOML para enviar datos estructurados a Claude
"""
import time
import json
import toml
from typing import Dict, List, Any, Optional
from django.conf import settings
from anthropic import Anthropic, APIError
import PyPDF2
import docx
import io


def dict_to_toml(data: Dict[str, Any]) -> str:
    """
    Convierte un diccionario a formato TOML de forma segura.
    Maneja tipos de datos complejos que TOML no soporta directamente.
    """
    def sanitize_for_toml(obj: Any) -> Any:
        """Sanitiza datos para ser compatibles con TOML"""
        if obj is None:
            return ""
        elif isinstance(obj, dict):
            return {k: sanitize_for_toml(v) for k, v in obj.items() if k and v is not None}
        elif isinstance(obj, list):
            # TOML requiere listas homogéneas
            if not obj:
                return []
            # Si es lista de dicts, convertirla a lista de tablas
            if all(isinstance(item, dict) for item in obj):
                return [sanitize_for_toml(item) for item in obj]
            # Para listas mixtas, convertir todo a strings
            return [str(item) if not isinstance(item, (str, int, float, bool)) else item for item in obj]
        elif isinstance(obj, (int, float, bool, str)):
            return obj
        else:
            return str(obj)
    
    sanitized_data = sanitize_for_toml(data)
    return toml.dumps(sanitized_data)


def parse_toml_response(response_text: str) -> Dict[str, Any]:
    """
    Parsea una respuesta TOML de Claude.
    También soporta JSON como fallback por compatibilidad.
    """
    response_text = response_text.strip()
    
    # Remover bloques de código markdown si existen
    if response_text.startswith("```toml"):
        response_text = response_text[7:]
    elif response_text.startswith("```json"):
        response_text = response_text[7:]
    elif response_text.startswith("```"):
        response_text = response_text[3:]
    
    if response_text.endswith("```"):
        response_text = response_text[:-3]
    
    response_text = response_text.strip()
    
    # Intentar parsear como TOML primero
    try:
        return toml.loads(response_text)
    except toml.TomlDecodeError:
        # Fallback a JSON si TOML falla
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            raise ValueError(f"No se pudo parsear la respuesta como TOML ni JSON: {response_text[:200]}...")


class ClaudeService:
    """
    Servicio para interactuar con Claude API
    """
    
    def __init__(self):
        # Verificar que tengamos la API key
        api_key = settings.ANTHROPIC_API_KEY
        if not api_key or api_key == '':
            raise ValueError("ANTHROPIC_API_KEY no está configurada en settings")
        
        # Inicializar sin parámetros problemáticos
        import os
        os.environ['ANTHROPIC_API_KEY'] = api_key
        
        # Crear cliente básico sin opciones extra
        from anthropic import Anthropic
        self.client = Anthropic()
        
        self.model = "claude-sonnet-4-5-20250929"
        self.max_tokens = 4096
    
    def _make_api_call(self, prompt: str, system_prompt: str = None) -> Dict[str, Any]:
        """
        Realiza una llamada a la API de Claude
        
        Returns:
            Dict con: response, tokens_input, tokens_output, execution_time, success, error
        """
        start_time = time.time()
        
        try:
            messages = [{"role": "user", "content": prompt}]
            
            kwargs = {
                "model": self.model,
                "max_tokens": self.max_tokens,
                "messages": messages,
            }
            
            if system_prompt:
                kwargs["system"] = system_prompt
            
            response = self.client.messages.create(**kwargs)
            
            execution_time = time.time() - start_time
            
            return {
                "response": response.content[0].text,
                "tokens_input": response.usage.input_tokens,
                "tokens_output": response.usage.output_tokens,
                "execution_time": execution_time,
                "success": True,
                "error": None
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = str(e)
            
            # Log más detallado del error
            print(f"❌ Error en llamada a Claude API: {error_msg}")
            
            return {
                "response": "",
                "tokens_input": 0,
                "tokens_output": 0,
                "execution_time": execution_time,
                "success": False,
                "error": error_msg
            }


class CVAnalyzerService(ClaudeService):
    """
    Servicio para analizar CVs usando Claude
    """
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extrae texto de un PDF"""
        try:
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            raise Exception(f"Error extrayendo texto del PDF: {str(e)}")
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extrae texto de un DOCX"""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except Exception as e:
            raise Exception(f"Error extrayendo texto del DOCX: {str(e)}")
    
    def extract_text_from_file(self, file_path: str) -> str:
        """Extrae texto de un archivo (PDF o DOCX)"""
        if file_path.lower().endswith('.pdf'):
            return self.extract_text_from_pdf(file_path)
        elif file_path.lower().endswith('.docx'):
            return self.extract_text_from_docx(file_path)
        else:
            raise Exception("Formato de archivo no soportado. Use PDF o DOCX")
    
    def analyze_cv(self, cv_text: str) -> Dict[str, Any]:
        """
        Analiza un CV y extrae información estructurada
        
        Args:
            cv_text: Texto del CV
            
        Returns:
            Dict con el análisis completo
        """
        
        system_prompt = """Eres un experto reclutador y analista de CVs. Tu tarea es analizar CVs y extraer información estructurada de forma precisa y profesional. SIEMPRE responde en formato TOML."""
        
        prompt = f"""Analiza el siguiente CV y proporciona un análisis completo en formato TOML con la siguiente estructura:

[datos_personales]
nombre_completo = "string"
email = "string"
telefono = "string"
ciudad = "string"
estado = "string"

[[educacion]]
nivel = "string"
institucion = "string"
carrera = "string"
anio_graduacion = "string"

[[experiencia_laboral]]
empresa = "string"
puesto = "string"
periodo = "string"
descripcion = "string"
logros = ["string1", "string2"]

habilidades_tecnicas = ["string1", "string2"]
habilidades_blandas = ["string1", "string2"]

[[idiomas]]
idioma = "string"
nivel = "string"

certificaciones = ["string1", "string2"]
años_experiencia_total = 5
resumen_profesional = "string"
fortalezas = ["string1", "string2"]
areas_de_mejora = ["string1", "string2"]
posiciones_recomendadas = ["string1", "string2"]

CV:
{cv_text}

IMPORTANTE: Responde ÚNICAMENTE con el TOML válido, sin texto adicional antes o después."""

        result = self._make_api_call(prompt, system_prompt)
        
        if result["success"]:
            try:
                # Parsear respuesta TOML
                parsed_data = parse_toml_response(result["response"])
                
                return {
                    "parsed_data": parsed_data,
                    "summary": parsed_data.get("resumen_profesional", ""),
                    "strengths": parsed_data.get("fortalezas", []),
                    "weaknesses": parsed_data.get("areas_de_mejora", []),
                    "recommended_positions": parsed_data.get("posiciones_recomendadas", []),
                    "tokens_input": result["tokens_input"],
                    "tokens_output": result["tokens_output"],
                    "execution_time": result["execution_time"],
                    "success": True,
                    "error": None
                }
            except (toml.TomlDecodeError, ValueError) as e:
                return {
                    "parsed_data": {},
                    "summary": result["response"],
                    "strengths": [],
                    "weaknesses": [],
                    "recommended_positions": [],
                    "tokens_input": result["tokens_input"],
                    "tokens_output": result["tokens_output"],
                    "execution_time": result["execution_time"],
                    "success": False,
                    "error": f"Error parseando TOML: {str(e)}"
                }
        else:
            return {
                "parsed_data": {},
                "summary": "",
                "strengths": [],
                "weaknesses": [],
                "recommended_positions": [],
                "tokens_input": 0,
                "tokens_output": 0,
                "execution_time": result["execution_time"],
                "success": False,
                "error": result["error"]
            }


class MatchingService(ClaudeService):
    """
    Servicio para realizar matching entre candidatos y perfiles
    """
    
    def calculate_matching(
        self,
        candidate_data: Dict[str, Any],
        profile_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calcula el matching entre un candidato y un perfil
        
        Args:
            candidate_data: Datos del candidato
            profile_data: Datos del perfil
            
        Returns:
            Dict con el análisis de matching
        """
        
        system_prompt = """Eres un experto en reclutamiento y análisis de compatibilidad entre candidatos y posiciones laborales. Tu tarea es evaluar objetivamente qué tan bien encaja un candidato con un perfil de puesto. SIEMPRE responde en formato TOML."""
        
        # Convertir datos a TOML para enviar a Claude
        candidate_toml = dict_to_toml({"candidato": candidate_data})
        profile_toml = dict_to_toml({"perfil": profile_data})
        
        prompt = f"""Analiza el siguiente candidato y perfil de puesto, y proporciona un análisis de compatibilidad en formato TOML:

CANDIDATO (formato TOML):
{candidate_toml}

PERFIL DE PUESTO (formato TOML):
{profile_toml}

Proporciona tu análisis en el siguiente formato TOML:

puntuacion_general = 85

[puntuaciones_especificas]
habilidades_tecnicas = 80
habilidades_blandas = 90
experiencia = 85
educacion = 75
ubicacion = 100
salario = 80

analisis = "Análisis detallado de la compatibilidad..."
fortalezas_del_match = ["fortaleza1", "fortaleza2"]
gaps_o_brechas = ["brecha1", "brecha2"]
recomendaciones = "Recomendaciones..."
fit_cultural_estimado = 85
decision_recomendada = "Altamente recomendado"

IMPORTANTE: Responde ÚNICAMENTE con el TOML válido, sin texto adicional."""

        result = self._make_api_call(prompt, system_prompt)
        
        if result["success"]:
            try:
                # Parsear respuesta TOML
                matching_data = parse_toml_response(result["response"])
                        
                return {
                    "overall_score": matching_data.get("puntuacion_general", 0),
                    "technical_skills_score": matching_data.get("puntuaciones_especificas", {}).get("habilidades_tecnicas", 0),
                    "soft_skills_score": matching_data.get("puntuaciones_especificas", {}).get("habilidades_blandas", 0),
                    "experience_score": matching_data.get("puntuaciones_especificas", {}).get("experiencia", 0),
                    "education_score": matching_data.get("puntuaciones_especificas", {}).get("educacion", 0),
                    "location_score": matching_data.get("puntuaciones_especificas", {}).get("ubicacion", 0),
                    "salary_score": matching_data.get("puntuaciones_especificas", {}).get("salario", 0),
                    "matching_analysis": matching_data.get("analisis", ""),
                    "strengths": matching_data.get("fortalezas_del_match", []),
                    "gaps": matching_data.get("gaps_o_brechas", []),
                    "recommendations": matching_data.get("recomendaciones", ""),
                    "tokens_input": result["tokens_input"],
                    "tokens_output": result["tokens_output"],
                    "execution_time": result["execution_time"],
                    "success": True,
                    "error": None
                }
            except (toml.TomlDecodeError, ValueError) as e:
                return {
                    "overall_score": 0,
                    "technical_skills_score": 0,
                    "soft_skills_score": 0,
                    "experience_score": 0,
                    "education_score": 0,
                    "location_score": 0,
                    "salary_score": 0,
                    "matching_analysis": result["response"],
                    "strengths": [],
                    "gaps": [],
                    "recommendations": "",
                    "tokens_input": result["tokens_input"],
                    "tokens_output": result["tokens_output"],
                    "execution_time": result["execution_time"],
                    "success": False,
                    "error": f"Error parseando TOML: {str(e)}"
                }
        else:
            return {
                "overall_score": 0,
                "technical_skills_score": 0,
                "soft_skills_score": 0,
                "experience_score": 0,
                "education_score": 0,
                "location_score": 0,
                "salary_score": 0,
                "matching_analysis": "",
                "strengths": [],
                "gaps": [],
                "recommendations": "",
                "tokens_input": 0,
                "tokens_output": 0,
                "execution_time": result["execution_time"],
                "success": False,
                "error": result["error"]
            }


class ProfileGenerationService(ClaudeService):
    """
    Servicio para generar perfiles de reclutamiento desde transcripciones
    """
    
    def generate_profile_from_transcription(
        self,
        transcription: str,
        client_name: str = "",
        additional_notes: str = ""
    ) -> Dict[str, Any]:
        """
        Genera un perfil de reclutamiento desde una transcripción
        
        Args:
            transcription: Transcripción de la reunión
            client_name: Nombre del cliente (opcional)
            additional_notes: Notas adicionales (opcional)
            
        Returns:
            Dict con los datos del perfil generado
        """
        
        system_prompt = """Eres un experto consultor de reclutamiento. Tu tarea es analizar transcripciones de reuniones con clientes y generar perfiles de reclutamiento profesionales y detallados. SIEMPRE responde en formato TOML."""
        
        prompt = f"""Analiza la siguiente transcripción de una reunión de reclutamiento y genera un perfil completo de posición en formato TOML:

CLIENTE: {client_name if client_name else "No especificado"}

TRANSCRIPCIÓN:
{transcription}

{f"NOTAS ADICIONALES:\n{additional_notes}\n" if additional_notes else ""}

Genera el perfil en el siguiente formato TOML:

titulo_posicion = "Gerente de Proyectos"
descripcion_posicion = "Descripción detallada del puesto..."
departamento = "Tecnología"

[ubicacion]
ciudad = "Ciudad de México"
estado = "CDMX"
es_remoto = false
es_hibrido = true

[salario]
minimo = 50000
maximo = 80000
moneda = "MXN"
periodo = "mensual"

[requisitos]
nivel_educacion = "Licenciatura"
años_experiencia = 5
edad_minima = 25
edad_maxima = 45

habilidades_tecnicas = ["Python", "SQL", "AWS"]
habilidades_blandas = ["Liderazgo", "Comunicación"]

[[idiomas]]
idioma = "Inglés"
nivel = "Avanzado"

[[idiomas]]
idioma = "Español"
nivel = "Nativo"

beneficios = "Seguro de gastos médicos, vales de despensa..."
requisitos_adicionales = "Disponibilidad para viajar..."
numero_posiciones = 1
prioridad = "high"
tipo_servicio = "normal"
fecha_deseada_inicio = "2026-02-01"
deadline = "2026-01-30"

IMPORTANTE: Responde ÚNICAMENTE con el TOML válido, sin texto adicional."""

        result = self._make_api_call(prompt, system_prompt)
        
        if result["success"]:
            try:
                profile_data = parse_toml_response(result["response"])
                
                return {
                    "profile_data": profile_data,
                    "tokens_input": result["tokens_input"],
                    "tokens_output": result["tokens_output"],
                    "execution_time": result["execution_time"],
                    "success": True,
                    "error": None
                }
            except (toml.TomlDecodeError, ValueError) as e:
                return {
                    "profile_data": {},
                    "tokens_input": result["tokens_input"],
                    "tokens_output": result["tokens_output"],
                    "execution_time": result["execution_time"],
                    "success": False,
                    "error": f"Error parseando TOML: {str(e)}\n\nRespuesta: {result['response']}"
                }
        else:
            return {
                "profile_data": {},
                "tokens_input": 0,
                "tokens_output": 0,
                "execution_time": result["execution_time"],
                "success": False,
                "error": result["error"]
            }


class SummarizationService(ClaudeService):
    """
    Servicio para generar resúmenes y reportes
    """
    
    def summarize_candidate(self, candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Genera un resumen ejecutivo de un candidato
        
        Args:
            candidate_data: Datos completos del candidato
            
        Returns:
            Dict con el resumen
        """
        
        system_prompt = """Eres un experto reclutador. Tu tarea es crear resúmenes ejecutivos concisos y profesionales de candidatos."""
        
        # Convertir datos del candidato a TOML
        candidate_toml = dict_to_toml({"candidato": candidate_data})
        
        prompt = f"""Genera un resumen ejecutivo profesional del siguiente candidato en 2-3 párrafos:

CANDIDATO (formato TOML):
{candidate_toml}

El resumen debe:
1. Destacar lo más relevante de su experiencia
2. Mencionar sus habilidades clave
3. Indicar su propuesta de valor única
4. Ser conciso pero informativo (150-200 palabras)

Proporciona SOLO el resumen, sin encabezados ni formato adicional."""

        result = self._make_api_call(prompt, system_prompt)
        
        return {
            "summary": result["response"] if result["success"] else "",
            "tokens_input": result["tokens_input"],
            "tokens_output": result["tokens_output"],
            "execution_time": result["execution_time"],
            "success": result["success"],
            "error": result["error"]
        }
    
    def generate_candidate_report(
        self,
        candidates_data: List[Dict[str, Any]],
        profile_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Genera un reporte comparativo de múltiples candidatos
        
        Args:
            candidates_data: Lista de datos de candidatos
            profile_data: Datos del perfil
            
        Returns:
            Dict con el reporte
        """
        
        system_prompt = """Eres un consultor senior de reclutamiento. Tu tarea es crear reportes ejecutivos comparativos de candidatos para una posición."""
        
        # Convertir datos a TOML
        profile_toml = dict_to_toml({"perfil": profile_data})
        candidates_toml = dict_to_toml({"candidatos": candidates_data})
        
        prompt = f"""Genera un reporte ejecutivo comparativo de los siguientes candidatos para la posición especificada:

POSICIÓN (formato TOML):
{profile_toml}

CANDIDATOS (formato TOML):
{candidates_toml}

El reporte debe incluir:
1. Resumen de la posición
2. Análisis comparativo de los candidatos
3. Top 3 candidatos recomendados con justificación
4. Recomendaciones finales

Usa un formato profesional y estructurado."""

        result = self._make_api_call(prompt, system_prompt)
        
        return {
            "report": result["response"] if result["success"] else "",
            "tokens_input": result["tokens_input"],
            "tokens_output": result["tokens_output"],
            "execution_time": result["execution_time"],
            "success": result["success"],
            "error": result["error"]
        }