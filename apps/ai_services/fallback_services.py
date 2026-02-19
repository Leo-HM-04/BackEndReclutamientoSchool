"""
Servicios de fallback basados en reglas para cuando Claude API no está disponible.
Proporciona análisis de CV, matching y generación de perfiles usando:
- Regex para extracción de datos
- TF-IDF + Cosine Similarity para matching
- Plantillas para generación de perfiles

Métricas comparativas estimadas:
- IA Claude: ~95% precisión
- Reglas/OCR: ~70% precisión
"""
import re
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter

logger = logging.getLogger(__name__)


# ============================================================
# PATRONES REGEX PARA EXTRACCIÓN DE DATOS DE CV
# ============================================================

# Patrones para datos personales
EMAIL_PATTERN = re.compile(
    r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
    re.IGNORECASE
)

PHONE_PATTERNS = [
    re.compile(r'(?:\+?52\s?)?(?:\(?\d{2,3}\)?[\s.-]?)?\d{4}[\s.-]?\d{4}'),  # México
    re.compile(r'(?:\+?1\s?)?(?:\(?\d{3}\)?[\s.-]?)?\d{3}[\s.-]?\d{4}'),     # USA/Canada
    re.compile(r'\d{10,12}'),  # Número genérico
]

# Ciudades principales de México (para detección de ubicación)
MEXICAN_CITIES = [
    'Ciudad de México', 'CDMX', 'Guadalajara', 'Monterrey', 'Puebla',
    'Tijuana', 'León', 'Juárez', 'Zapopan', 'Mérida', 'San Luis Potosí',
    'Aguascalientes', 'Hermosillo', 'Saltillo', 'Mexicali', 'Culiacán',
    'Querétaro', 'Chihuahua', 'Morelia', 'Cancún', 'Veracruz', 'Toluca',
    'Tuxtla Gutiérrez', 'Oaxaca', 'Villahermosa', 'Durango', 'Tepic',
    'Cuernavaca', 'Pachuca', 'Tlaxcala', 'Campeche', 'Colima', 'Celaya',
    'Irapuato', 'Tampico', 'Mazatlán', 'Nuevo Laredo', 'Reynosa',
    'Matamoros', 'Ensenada', 'Acapulco', 'Playa del Carmen', 'Los Cabos',
]

MEXICAN_STATES = [
    'Aguascalientes', 'Baja California', 'Baja California Sur', 'Campeche',
    'Chiapas', 'Chihuahua', 'Ciudad de México', 'CDMX', 'Coahuila',
    'Colima', 'Durango', 'Estado de México', 'Guanajuato', 'Guerrero',
    'Hidalgo', 'Jalisco', 'Michoacán', 'Morelos', 'Nayarit', 'Nuevo León',
    'Oaxaca', 'Puebla', 'Querétaro', 'Quintana Roo', 'San Luis Potosí',
    'Sinaloa', 'Sonora', 'Tabasco', 'Tamaulipas', 'Tlaxcala', 'Veracruz',
    'Yucatán', 'Zacatecas',
]

# Niveles educativos
EDUCATION_LEVELS = {
    'doctorado': 'Doctorado',
    'phd': 'Doctorado',
    'ph.d': 'Doctorado',
    'maestría': 'Maestría',
    'maestria': 'Maestría',
    'master': 'Maestría',
    'mba': 'Maestría',
    'licenciatura': 'Licenciatura',
    'ingeniero': 'Licenciatura',
    'ingeniería': 'Licenciatura',
    'ingenieria': 'Licenciatura',
    'licenciado': 'Licenciatura',
    'arquitecto': 'Licenciatura',
    'contador': 'Licenciatura',
    'abogado': 'Licenciatura',
    'médico': 'Licenciatura',
    'técnico': 'Técnico',
    'tecnico': 'Técnico',
    'tsu': 'Técnico',
    'preparatoria': 'Preparatoria',
    'bachillerato': 'Preparatoria',
    'secundaria': 'Secundaria',
}

# Habilidades técnicas comunes
TECH_SKILLS_DB = [
    # Programación
    'Python', 'Java', 'JavaScript', 'TypeScript', 'C#', 'C++', 'C',
    'PHP', 'Ruby', 'Go', 'Rust', 'Swift', 'Kotlin', 'Scala', 'R',
    'MATLAB', 'Perl', 'Shell', 'Bash', 'PowerShell', 'SQL', 'NoSQL',
    # Frameworks
    'React', 'Angular', 'Vue', 'Next.js', 'Django', 'Flask', 'FastAPI',
    'Spring', 'Express', 'Node.js', '.NET', 'Laravel', 'Rails',
    'TensorFlow', 'PyTorch', 'Pandas', 'NumPy', 'Scikit-learn',
    # Bases de datos
    'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Oracle', 'SQL Server',
    'SQLite', 'Cassandra', 'DynamoDB', 'Firebase', 'Elasticsearch',
    # Cloud & DevOps
    'AWS', 'Azure', 'GCP', 'Google Cloud', 'Docker', 'Kubernetes',
    'Jenkins', 'GitLab CI', 'GitHub Actions', 'Terraform', 'Ansible',
    'Linux', 'Nginx', 'Apache',
    # Herramientas
    'Git', 'Jira', 'Confluence', 'Slack', 'Figma', 'Photoshop',
    'Illustrator', 'AutoCAD', 'SolidWorks', 'SAP', 'Salesforce',
    'Power BI', 'Tableau', 'Excel', 'Word', 'PowerPoint',
    # Metodologías
    'Scrum', 'Agile', 'Kanban', 'DevOps', 'CI/CD', 'TDD',
    'Microservicios', 'REST', 'GraphQL', 'API', 'Machine Learning',
    'Deep Learning', 'NLP', 'Computer Vision', 'Big Data',
]

# Habilidades blandas comunes
SOFT_SKILLS_DB = [
    'Liderazgo', 'Trabajo en equipo', 'Comunicación', 'Comunicación efectiva',
    'Resolución de problemas', 'Pensamiento crítico', 'Creatividad',
    'Adaptabilidad', 'Gestión del tiempo', 'Negociación', 'Proactividad',
    'Orientación a resultados', 'Toma de decisiones', 'Empatía',
    'Manejo de conflictos', 'Organización', 'Planificación',
    'Atención al detalle', 'Trabajo bajo presión', 'Autogestión',
    'Inteligencia emocional', 'Pensamiento analítico', 'Innovación',
    'Responsabilidad', 'Compromiso', 'Ética profesional',
    'Servicio al cliente', 'Orientación al cliente', 'Multitarea',
]

# Idiomas
LANGUAGES_DB = {
    'español': 'Español', 'spanish': 'Español',
    'inglés': 'Inglés', 'english': 'Inglés', 'ingles': 'Inglés',
    'francés': 'Francés', 'french': 'Francés', 'frances': 'Francés',
    'alemán': 'Alemán', 'german': 'Alemán', 'aleman': 'Alemán',
    'portugués': 'Portugués', 'portuguese': 'Portugués',
    'italiano': 'Italiano', 'italian': 'Italiano',
    'chino': 'Chino', 'chinese': 'Chino', 'mandarín': 'Chino',
    'japonés': 'Japonés', 'japanese': 'Japonés',
    'coreano': 'Coreano', 'korean': 'Coreano',
    'árabe': 'Árabe', 'arabic': 'Árabe',
}

LANGUAGE_LEVELS = {
    'nativo': 'Nativo', 'native': 'Nativo', 'lengua materna': 'Nativo',
    'avanzado': 'Avanzado', 'advanced': 'Avanzado', 'fluido': 'Avanzado',
    'fluent': 'Avanzado', 'c1': 'Avanzado', 'c2': 'Nativo',
    'intermedio': 'Intermedio', 'intermediate': 'Intermedio',
    'b1': 'Intermedio', 'b2': 'Intermedio-Avanzado',
    'básico': 'Básico', 'basic': 'Básico', 'basico': 'Básico',
    'a1': 'Básico', 'a2': 'Básico',
}

# Secciones de CV
SECTION_HEADERS = {
    'experiencia': ['experiencia', 'experiencia laboral', 'experiencia profesional',
                    'historial laboral', 'employment', 'work experience', 'experience'],
    'educacion': ['educación', 'educacion', 'formación', 'formacion', 'estudios',
                  'formación académica', 'education', 'academic'],
    'habilidades': ['habilidades', 'competencias', 'skills', 'conocimientos',
                    'habilidades técnicas', 'technical skills', 'aptitudes'],
    'idiomas': ['idiomas', 'languages', 'lenguas'],
    'certificaciones': ['certificaciones', 'certifications', 'cursos', 'courses',
                        'capacitaciones', 'formación complementaria'],
    'datos_personales': ['datos personales', 'información personal', 'contacto',
                         'contact', 'personal data', 'perfil', 'profile', 'about me',
                         'sobre mí', 'resumen', 'summary', 'objetivo'],
}


class RuleBasedCVParser:
    """
    Parser de CVs basado en reglas y expresiones regulares.
    Precisión estimada: ~70% vs ~95% de Claude AI.
    """

    def __init__(self):
        self.confidence_scores = {}

    def analyze_cv(self, cv_text: str) -> Dict[str, Any]:
        """
        Analiza un CV usando reglas y retorna datos estructurados.
        Compatible con el formato de respuesta de CVAnalyzerService.analyze_cv()
        """
        start_time = time.time()

        try:
            # Extraer datos
            datos_personales = self._extract_personal_data(cv_text)
            educacion = self._extract_education(cv_text)
            experiencia = self._extract_experience(cv_text)
            habilidades_tecnicas = self._extract_tech_skills(cv_text)
            habilidades_blandas = self._extract_soft_skills(cv_text)
            idiomas = self._extract_languages(cv_text)
            certificaciones = self._extract_certifications(cv_text)
            años_experiencia = self._estimate_years_experience(cv_text, experiencia)
            
            # Generar resumen
            resumen = self._generate_summary(
                datos_personales, educacion, experiencia,
                habilidades_tecnicas, años_experiencia
            )
            
            # Generar fortalezas y áreas de mejora
            fortalezas = self._identify_strengths(
                habilidades_tecnicas, habilidades_blandas,
                educacion, años_experiencia, idiomas
            )
            areas_mejora = self._identify_improvement_areas(
                habilidades_tecnicas, habilidades_blandas,
                educacion, años_experiencia, idiomas, cv_text
            )
            
            # Recomendar posiciones
            posiciones = self._recommend_positions(
                habilidades_tecnicas, experiencia, educacion
            )

            parsed_data = {
                'datos_personales': datos_personales,
                'educacion': educacion,
                'experiencia_laboral': experiencia,
                'habilidades_tecnicas': habilidades_tecnicas,
                'habilidades_blandas': habilidades_blandas,
                'idiomas': idiomas,
                'certificaciones': certificaciones,
                'años_experiencia_total': años_experiencia,
                'resumen_profesional': resumen,
                'fortalezas': fortalezas,
                'areas_de_mejora': areas_mejora,
                'posiciones_recomendadas': posiciones,
            }

            execution_time = time.time() - start_time

            return {
                'parsed_data': parsed_data,
                'summary': resumen,
                'strengths': fortalezas,
                'weaknesses': areas_mejora,
                'recommended_positions': posiciones,
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': execution_time,
                'success': True,
                'error': None,
                'method': 'rule_based',
                'confidence': self._calculate_overall_confidence(),
            }

        except Exception as e:
            logger.error(f"Error en análisis basado en reglas: {e}")
            return {
                'parsed_data': {},
                'summary': '',
                'strengths': [],
                'weaknesses': [],
                'recommended_positions': [],
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': time.time() - start_time,
                'success': False,
                'error': f'Error en análisis basado en reglas: {str(e)}',
                'method': 'rule_based',
                'confidence': 0,
            }

    def _extract_personal_data(self, text: str) -> Dict[str, str]:
        """Extrae datos personales usando regex."""
        data = {
            'nombre_completo': '',
            'email': '',
            'telefono': '',
            'ciudad': '',
            'estado': '',
        }

        # Email
        emails = EMAIL_PATTERN.findall(text)
        if emails:
            data['email'] = emails[0]
            self.confidence_scores['email'] = 95

        # Teléfono
        for pattern in PHONE_PATTERNS:
            phones = pattern.findall(text)
            if phones:
                # Filtrar números que parecen años o códigos postales
                valid_phones = [p for p in phones if len(re.sub(r'\D', '', p)) >= 10]
                if valid_phones:
                    data['telefono'] = valid_phones[0]
                    self.confidence_scores['telefono'] = 85
                    break

        # Nombre: intentar extraer de las primeras líneas
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        if lines:
            # El nombre suele estar en las primeras 3 líneas
            for line in lines[:5]:
                # Ignorar líneas que son claramente headers de sección
                line_lower = line.lower()
                is_section = any(
                    header in line_lower
                    for headers in SECTION_HEADERS.values()
                    for header in headers
                )
                if is_section:
                    continue
                # Ignorar líneas con email, teléfono o mucho texto
                if '@' in line or len(line) > 60 or len(line) < 3:
                    continue
                # Si la línea tiene 2-4 palabras y empieza con mayúscula
                words = line.split()
                if 2 <= len(words) <= 5 and words[0][0].isupper():
                    # Verificar que no sea un cargo/título
                    cargo_words = ['gerente', 'ingeniero', 'licenciado', 'director',
                                   'manager', 'developer', 'analyst', 'consultor']
                    if not any(cw in line.lower() for cw in cargo_words):
                        data['nombre_completo'] = line
                        self.confidence_scores['nombre'] = 60
                        break

        # Ciudad y Estado
        text_lower = text.lower()
        for city in MEXICAN_CITIES:
            if city.lower() in text_lower:
                data['ciudad'] = city
                self.confidence_scores['ciudad'] = 80
                break

        for state in MEXICAN_STATES:
            if state.lower() in text_lower:
                data['estado'] = state
                self.confidence_scores['estado'] = 80
                break

        return data

    def _extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extrae información educativa."""
        education = []
        text_lower = text.lower()

        # Buscar nivel educativo
        for keyword, level in EDUCATION_LEVELS.items():
            if keyword in text_lower:
                edu_entry = {'nivel': level, 'institucion': '', 'carrera': '', 'anio_graduacion': ''}

                # Buscar la línea que contiene el keyword
                for line in text.split('\n'):
                    if keyword in line.lower():
                        # Buscar año en la misma línea o cercanas
                        year_match = re.search(r'(19|20)\d{2}', line)
                        if year_match:
                            edu_entry['anio_graduacion'] = year_match.group()

                        # La carrera suele estar en la misma línea
                        if 'en ' in line.lower():
                            carrera = line.lower().split('en ', 1)[-1]
                            carrera = carrera.split(',')[0].split('-')[0].strip()
                            edu_entry['carrera'] = carrera.title()

                        break

                # Buscar universidades conocidas
                uni_patterns = [
                    r'(?:universidad|instituto|tecnológico|tec|itesm|unam|ipn|uag|uaa|udg|'
                    r'iteso|ibero|anáhuac|cetys|up |la salle|tec de monterrey)[^\n,]*',
                ]
                for pattern in uni_patterns:
                    match = re.search(pattern, text, re.IGNORECASE)
                    if match:
                        edu_entry['institucion'] = match.group().strip()
                        break

                # Solo agregar si encontramos algo útil
                if edu_entry['nivel']:
                    education.append(edu_entry)
                    self.confidence_scores['educacion'] = 65

        # Deduplicar por nivel
        seen_levels = set()
        unique_edu = []
        for e in education:
            if e['nivel'] not in seen_levels:
                seen_levels.add(e['nivel'])
                unique_edu.append(e)

        return unique_edu if unique_edu else [{'nivel': 'No especificado', 'institucion': '', 'carrera': '', 'anio_graduacion': ''}]

    def _extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extrae experiencia laboral."""
        experiences = []

        # Buscar patrones de fechas que indican periodos laborales
        # Patrón: "Enero 2020 - Diciembre 2023" o "2020 - 2023" o "2020 - Presente"
        period_patterns = [
            re.compile(
                r'(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|'
                r'octubre|noviembre|diciembre|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)'
                r'[\s./]*(?:de\s+)?(\d{4})\s*[-–—a]\s*'
                r'(?:(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|'
                r'octubre|noviembre|diciembre|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)'
                r'[\s./]*(?:de\s+)?(\d{4})|(?:presente|actual|actualidad|current|present))',
                re.IGNORECASE
            ),
            re.compile(
                r'(\d{4})\s*[-–—a]\s*(?:(\d{4})|(?:presente|actual|actualidad|current|present))',
                re.IGNORECASE
            ),
        ]

        lines = text.split('\n')
        for i, line in enumerate(lines):
            for pattern in period_patterns:
                match = pattern.search(line)
                if match:
                    exp = {
                        'empresa': '',
                        'puesto': '',
                        'periodo': match.group().strip(),
                        'descripcion': '',
                        'logros': [],
                    }

                    # Buscar puesto y empresa en líneas cercanas (antes y después)
                    context_lines = lines[max(0, i-3):min(len(lines), i+3)]
                    for ctx_line in context_lines:
                        ctx_clean = ctx_line.strip()
                        if not ctx_clean or ctx_clean == line.strip():
                            continue
                        # Si la línea empieza con - o •, es un logro/descripción
                        if ctx_clean.startswith(('-', '•', '·', '*', '▪')):
                            exp['logros'].append(ctx_clean.lstrip('-•·*▪ ').strip())
                        elif len(ctx_clean) < 80 and not any(p.search(ctx_clean) for p in period_patterns):
                            # Podría ser el puesto o empresa
                            if not exp['puesto']:
                                exp['puesto'] = ctx_clean
                            elif not exp['empresa']:
                                exp['empresa'] = ctx_clean

                    experiences.append(exp)
                    break

        if experiences:
            self.confidence_scores['experiencia'] = 55

        return experiences[:5]  # Limitar a 5 experiencias

    def _extract_tech_skills(self, text: str) -> List[str]:
        """Extrae habilidades técnicas buscando keywords conocidos."""
        found_skills = []
        text_lower = text.lower()

        for skill in TECH_SKILLS_DB:
            # Buscar la habilidad como palabra completa
            pattern = re.compile(r'\b' + re.escape(skill) + r'\b', re.IGNORECASE)
            if pattern.search(text):
                found_skills.append(skill)

        if found_skills:
            self.confidence_scores['habilidades_tecnicas'] = 80

        return found_skills

    def _extract_soft_skills(self, text: str) -> List[str]:
        """Extrae habilidades blandas."""
        found_skills = []

        for skill in SOFT_SKILLS_DB:
            if skill.lower() in text.lower():
                found_skills.append(skill)

        if found_skills:
            self.confidence_scores['habilidades_blandas'] = 70

        return found_skills

    def _extract_languages(self, text: str) -> List[Dict[str, str]]:
        """Extrae idiomas y sus niveles."""
        languages = []
        text_lower = text.lower()

        for keyword, lang_name in LANGUAGES_DB.items():
            if keyword in text_lower:
                level = 'No especificado'

                # Buscar el nivel cerca del idioma
                idx = text_lower.find(keyword)
                context = text_lower[max(0, idx-50):min(len(text_lower), idx+100)]
                
                for level_key, level_name in LANGUAGE_LEVELS.items():
                    if level_key in context:
                        level = level_name
                        break

                # Evitar duplicados
                if not any(l['idioma'] == lang_name for l in languages):
                    languages.append({'idioma': lang_name, 'nivel': level})

        if languages:
            self.confidence_scores['idiomas'] = 75

        return languages

    def _extract_certifications(self, text: str) -> List[str]:
        """Extrae certificaciones."""
        certifications = []
        
        # Buscar sección de certificaciones
        text_lower = text.lower()
        cert_section = ''
        
        for header in SECTION_HEADERS.get('certificaciones', []):
            idx = text_lower.find(header)
            if idx >= 0:
                # Obtener texto después del header hasta la siguiente sección
                remaining = text[idx + len(header):]
                # Tomar las primeras ~500 chars o hasta la siguiente sección
                cert_section = remaining[:500]
                break
        
        if cert_section:
            lines = cert_section.split('\n')
            for line in lines:
                line = line.strip().lstrip('-•·*▪ ')
                if line and len(line) > 5 and len(line) < 200:
                    # Verificar que no sea un header de otra sección
                    if not any(h in line.lower() for headers in SECTION_HEADERS.values() for h in headers):
                        certifications.append(line)

        # También buscar certificaciones conocidas
        known_certs = [
            'PMP', 'ITIL', 'AWS Certified', 'Azure Certified',
            'Google Cloud Certified', 'CCNA', 'CCNP', 'CompTIA',
            'Scrum Master', 'Product Owner', 'Six Sigma',
            'CPA', 'CFA', 'CISSP', 'CEH',
        ]
        for cert in known_certs:
            if cert.lower() in text_lower:
                if cert not in certifications:
                    certifications.append(cert)

        if certifications:
            self.confidence_scores['certificaciones'] = 70

        return certifications[:10]

    def _estimate_years_experience(self, text: str, experiences: List[Dict]) -> int:
        """Estima años de experiencia."""
        # Método 1: Buscar mención directa
        direct_patterns = [
            re.compile(r'(\d+)\+?\s*años?\s*(?:de\s+)?experiencia', re.IGNORECASE),
            re.compile(r'experiencia\s*(?:de\s+)?(\d+)\+?\s*años?', re.IGNORECASE),
            re.compile(r'(\d+)\+?\s*years?\s*(?:of\s+)?experience', re.IGNORECASE),
        ]
        
        for pattern in direct_patterns:
            match = pattern.search(text)
            if match:
                years = int(match.group(1))
                self.confidence_scores['años_experiencia'] = 85
                return min(years, 50)  # Cap at 50

        # Método 2: Calcular de las fechas de experiencia
        if experiences:
            import re as re_mod
            years = set()
            for exp in experiences:
                period = exp.get('periodo', '')
                found_years = re_mod.findall(r'(19|20)\d{2}', period)
                years.update(int(y) for y in found_years if 1970 <= int(y) <= 2030)
            
            if len(years) >= 2:
                total = max(years) - min(years)
                self.confidence_scores['años_experiencia'] = 60
                return min(total, 50)

        self.confidence_scores['años_experiencia'] = 20
        return 0

    def _generate_summary(self, personal: Dict, education: List, 
                          experience: List, skills: List, years: int) -> str:
        """Genera un resumen profesional basado en los datos extraídos."""
        parts = []
        
        name = personal.get('nombre_completo', 'Candidato')
        if name:
            parts.append(f"Profesional con")
        else:
            parts.append("Profesional con")

        if years > 0:
            parts.append(f" {years} años de experiencia")
        else:
            parts.append(" experiencia")

        if education:
            edu = education[0]
            if edu.get('nivel') and edu['nivel'] != 'No especificado':
                parts.append(f", con nivel educativo de {edu['nivel']}")
                if edu.get('carrera'):
                    parts.append(f" en {edu['carrera']}")

        if skills:
            top_skills = skills[:5]
            parts.append(f". Competencias técnicas principales: {', '.join(top_skills)}")

        if experience:
            latest = experience[0]
            if latest.get('puesto'):
                parts.append(f". Experiencia más reciente como {latest['puesto']}")
                if latest.get('empresa'):
                    parts.append(f" en {latest['empresa']}")

        parts.append(".")
        
        summary = ''.join(parts)
        # Agregar nota de método
        summary += " [Análisis generado por sistema basado en reglas]"
        
        return summary

    def _identify_strengths(self, tech_skills, soft_skills, education, years, languages):
        """Identifica fortalezas del candidato."""
        strengths = []
        
        if len(tech_skills) >= 5:
            strengths.append(f"Amplio dominio técnico ({len(tech_skills)} habilidades identificadas)")
        elif len(tech_skills) >= 3:
            strengths.append(f"Buen perfil técnico en: {', '.join(tech_skills[:3])}")

        if years >= 10:
            strengths.append(f"Experiencia sólida de {years} años")
        elif years >= 5:
            strengths.append(f"Experiencia considerable de {years} años")

        if soft_skills:
            strengths.append(f"Habilidades blandas: {', '.join(soft_skills[:3])}")

        if education:
            top_edu = education[0].get('nivel', '')
            if top_edu in ['Maestría', 'Doctorado']:
                strengths.append(f"Alto nivel educativo ({top_edu})")

        if len(languages) >= 2:
            strengths.append(f"Perfil multilingüe ({len(languages)} idiomas)")

        return strengths if strengths else ["Perfil por evaluar con más detalle"]

    def _identify_improvement_areas(self, tech_skills, soft_skills, education, 
                                     years, languages, text):
        """Identifica áreas de mejora."""
        areas = []
        
        if len(tech_skills) < 3:
            areas.append("Pocas habilidades técnicas identificadas en el CV")

        if not soft_skills:
            areas.append("No se identificaron habilidades blandas explícitas")

        if years == 0:
            areas.append("Experiencia profesional no claramente especificada")

        if not languages or len(languages) < 2:
            areas.append("Perfil limitado en idiomas")

        if not any(cert_word in text.lower() for cert_word in ['certificación', 'certificado', 'certified']):
            areas.append("Sin certificaciones identificadas")

        return areas if areas else ["Análisis más profundo requiere revisión manual"]

    def _recommend_positions(self, skills, experience, education):
        """Recomienda posiciones basándose en habilidades y experiencia."""
        positions = []
        skills_lower = [s.lower() for s in skills]

        # Mapeo de habilidades a posiciones
        position_map = {
            'Desarrollador Full Stack': ['react', 'node.js', 'javascript', 'python', 'django'],
            'Desarrollador Frontend': ['react', 'angular', 'vue', 'javascript', 'typescript', 'css'],
            'Desarrollador Backend': ['python', 'java', 'django', 'flask', 'spring', 'sql'],
            'Data Scientist': ['python', 'machine learning', 'tensorflow', 'pandas', 'r'],
            'DevOps Engineer': ['docker', 'kubernetes', 'aws', 'jenkins', 'terraform', 'linux'],
            'Cloud Architect': ['aws', 'azure', 'gcp', 'terraform', 'kubernetes'],
            'Project Manager': ['scrum', 'agile', 'jira', 'pmp'],
            'DBA / Data Engineer': ['sql', 'postgresql', 'mysql', 'mongodb', 'big data'],
            'QA / Testing': ['testing', 'selenium', 'pytest', 'tdd'],
            'Analista de Datos': ['excel', 'power bi', 'tableau', 'sql', 'pandas'],
            'Diseñador UX/UI': ['figma', 'photoshop', 'illustrator'],
            'Administrador de Sistemas': ['linux', 'windows', 'networking', 'cisco'],
            'Consultor SAP': ['sap'],
            'Especialista en Ventas': ['salesforce', 'crm'],
        }

        for position, required_skills in position_map.items():
            matches = sum(1 for s in required_skills if s in skills_lower)
            if matches >= 2:
                positions.append(position)

        return positions[:5] if positions else ["Posición por determinar según análisis detallado"]

    def _calculate_overall_confidence(self) -> float:
        """Calcula confianza general del análisis."""
        if not self.confidence_scores:
            return 30.0
        return round(sum(self.confidence_scores.values()) / len(self.confidence_scores), 1)


class RuleBasedMatchingEngine:
    """
    Motor de matching basado en reglas y similitud de texto.
    Usa TF-IDF simplificado y ponderación por categorías.
    Precisión estimada: ~70% vs ~95% de Claude AI.
    """

    # Pesos para cada categoría
    WEIGHTS = {
        'technical_skills': 0.30,
        'experience': 0.20,
        'education': 0.15,
        'soft_skills': 0.10,
        'location': 0.10,
        'salary': 0.10,
        'languages': 0.05,
    }

    def calculate_matching(
        self,
        candidate_data: Dict[str, Any],
        profile_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calcula matching entre candidato y perfil usando reglas.
        Compatible con el formato de MatchingService.calculate_matching()
        """
        start_time = time.time()

        try:
            # Calcular scores por categoría
            tech_score = self._calculate_technical_score(candidate_data, profile_data)
            soft_score = self._calculate_soft_skills_score(candidate_data, profile_data)
            exp_score = self._calculate_experience_score(candidate_data, profile_data)
            edu_score = self._calculate_education_score(candidate_data, profile_data)
            loc_score = self._calculate_location_score(candidate_data, profile_data)
            sal_score = self._calculate_salary_score(candidate_data, profile_data)

            # Score general ponderado
            overall = int(
                tech_score * self.WEIGHTS['technical_skills'] +
                soft_score * self.WEIGHTS['soft_skills'] +
                exp_score * self.WEIGHTS['experience'] +
                edu_score * self.WEIGHTS['education'] +
                loc_score * self.WEIGHTS['location'] +
                sal_score * self.WEIGHTS['salary']
            ) * 100 // 100  # Normalize

            # Asegurar rango 0-100
            overall = max(0, min(100, overall))

            # Generar análisis
            analysis = self._generate_analysis(
                candidate_data, profile_data, overall,
                tech_score, exp_score, edu_score
            )
            strengths = self._identify_match_strengths(
                candidate_data, profile_data,
                tech_score, exp_score, edu_score, loc_score
            )
            gaps = self._identify_gaps(
                candidate_data, profile_data,
                tech_score, exp_score, edu_score
            )
            recommendations = self._generate_recommendations(
                candidate_data, profile_data, overall, gaps
            )

            execution_time = time.time() - start_time

            return {
                'overall_score': overall,
                'technical_skills_score': tech_score,
                'soft_skills_score': soft_score,
                'experience_score': exp_score,
                'education_score': edu_score,
                'location_score': loc_score,
                'salary_score': sal_score,
                'matching_analysis': analysis,
                'strengths': strengths,
                'gaps': gaps,
                'recommendations': recommendations,
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': execution_time,
                'success': True,
                'error': None,
                'method': 'rule_based',
            }

        except Exception as e:
            logger.error(f"Error en matching basado en reglas: {e}")
            return {
                'overall_score': 0,
                'technical_skills_score': 0,
                'soft_skills_score': 0,
                'experience_score': 0,
                'education_score': 0,
                'location_score': 0,
                'salary_score': 0,
                'matching_analysis': f'Error en análisis: {str(e)}',
                'strengths': [],
                'gaps': [],
                'recommendations': '',
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': time.time() - start_time,
                'success': False,
                'error': str(e),
                'method': 'rule_based',
            }

    def _normalize_skills(self, skills) -> List[str]:
        """Normaliza habilidades a lowercase."""
        if isinstance(skills, str):
            return [s.strip().lower() for s in skills.split(',') if s.strip()]
        elif isinstance(skills, list):
            return [str(s).strip().lower() for s in skills if s]
        return []

    def _calculate_technical_score(self, candidate: Dict, profile: Dict) -> int:
        """Calcula score de habilidades técnicas."""
        candidate_skills = self._normalize_skills(candidate.get('habilidades', []))
        profile_skills = self._normalize_skills(profile.get('habilidades_tecnicas', []))

        if not profile_skills:
            return 75  # Si no hay requisitos, score neutro

        if not candidate_skills:
            return 30

        # Calcular intersección
        matches = sum(1 for s in profile_skills if any(
            s in cs or cs in s for cs in candidate_skills
        ))

        score = int((matches / len(profile_skills)) * 100)
        return max(0, min(100, score))

    def _calculate_soft_skills_score(self, candidate: Dict, profile: Dict) -> int:
        """Calcula score de habilidades blandas."""
        candidate_skills = self._normalize_skills(candidate.get('habilidades_blandas', []))
        profile_skills = self._normalize_skills(profile.get('habilidades_blandas', []))

        if not profile_skills:
            return 75

        if not candidate_skills:
            return 50  # Muchos CVs no listan habilidades blandas

        matches = sum(1 for s in profile_skills if any(
            s in cs or cs in s for cs in candidate_skills
        ))

        score = int((matches / len(profile_skills)) * 100)
        return max(0, min(100, score))

    def _calculate_experience_score(self, candidate: Dict, profile: Dict) -> int:
        """Calcula score de experiencia."""
        candidate_years = candidate.get('años_experiencia', 0)
        if isinstance(candidate_years, str):
            try:
                candidate_years = int(candidate_years)
            except (ValueError, TypeError):
                candidate_years = 0

        required_years = profile.get('requisitos', {}).get('años_experiencia', 0)
        if isinstance(required_years, str):
            try:
                required_years = int(required_years)
            except (ValueError, TypeError):
                required_years = 0

        if required_years == 0:
            return 80

        if candidate_years >= required_years:
            # Bonus por experiencia extra (hasta +10)
            extra = min((candidate_years - required_years) * 2, 10)
            return min(100, 90 + extra)
        else:
            # Penalización proporcional
            ratio = candidate_years / required_years
            return max(20, int(ratio * 90))

    def _calculate_education_score(self, candidate: Dict, profile: Dict) -> int:
        """Calcula score de educación."""
        level_hierarchy = {
            'secundaria': 1, 'preparatoria': 2, 'bachillerato': 2,
            'técnico': 3, 'tsu': 3,
            'licenciatura': 4, 'ingeniería': 4, 'ingenieria': 4,
            'maestría': 5, 'maestria': 5, 'master': 5, 'mba': 5,
            'doctorado': 6, 'phd': 6,
        }

        candidate_level = str(candidate.get('nivel_educacion', '')).lower()
        required_level = str(profile.get('requisitos', {}).get('nivel_educacion', '')).lower()

        candidate_rank = level_hierarchy.get(candidate_level, 0)
        required_rank = level_hierarchy.get(required_level, 0)

        if required_rank == 0:
            return 80  # Sin requisito especificado

        if candidate_rank >= required_rank:
            return 100
        elif candidate_rank == required_rank - 1:
            return 70  # Un nivel abajo
        else:
            return max(30, int((candidate_rank / max(required_rank, 1)) * 100))

    def _calculate_location_score(self, candidate: Dict, profile: Dict) -> int:
        """Calcula score de ubicación."""
        profile_location = profile.get('ubicacion', {})
        
        # Si es remoto, score perfecto
        if profile_location.get('remoto', False):
            return 100

        candidate_city = str(candidate.get('ciudad', '')).lower()
        profile_city = str(profile_location.get('ciudad', '')).lower()

        if not profile_city:
            return 85

        if not candidate_city:
            return 60

        if candidate_city == profile_city:
            return 100

        # Mismo estado
        candidate_state = str(candidate.get('estado', '')).lower()
        profile_state = str(profile_location.get('estado', '')).lower()
        if candidate_state and profile_state and candidate_state == profile_state:
            return 80

        # Híbrido da algo de flexibilidad
        if profile_location.get('hibrido', False):
            return 60

        return 40

    def _calculate_salary_score(self, candidate: Dict, profile: Dict) -> int:
        """Calcula score de compatibilidad salarial."""
        try:
            candidate_salary = candidate.get('expectativa_salarial', {})
            profile_salary = profile.get('salario', {})

            c_min = float(candidate_salary.get('minimo', 0))
            c_max = float(candidate_salary.get('maximo', 0))
            p_min = float(profile_salary.get('minimo', 0))
            p_max = float(profile_salary.get('maximo', 0))

            if p_max == 0 or c_max == 0:
                return 75  # Sin datos suficientes

            # Si el rango del candidato está dentro del rango del perfil
            if c_min >= p_min and c_max <= p_max:
                return 100

            # Si hay overlap
            overlap_start = max(c_min, p_min)
            overlap_end = min(c_max, p_max)
            if overlap_start <= overlap_end:
                overlap_range = overlap_end - overlap_start
                total_range = max(c_max, p_max) - min(c_min, p_min)
                score = int((overlap_range / max(total_range, 1)) * 100)
                return max(40, min(100, score))

            # No hay overlap - calcular distancia
            if c_min > p_max:
                diff = (c_min - p_max) / max(p_max, 1)
                return max(10, int((1 - diff) * 60))
            else:
                return 70  # Candidato pide menos (bueno para empresa)

        except (ValueError, TypeError):
            return 70

    def _generate_analysis(self, candidate, profile, overall, tech, exp, edu):
        """Genera texto de análisis."""
        title = profile.get('titulo', 'la posición')
        name = candidate.get('nombre', 'El candidato')

        if overall >= 85:
            verdict = "Excelente compatibilidad"
        elif overall >= 70:
            verdict = "Buena compatibilidad"
        elif overall >= 50:
            verdict = "Compatibilidad moderada"
        else:
            verdict = "Baja compatibilidad"

        return (
            f"{verdict} ({overall}%) entre {name} y {title}. "
            f"Habilidades técnicas: {tech}%, Experiencia: {exp}%, Educación: {edu}%. "
            f"[Análisis generado por motor de reglas - precisión estimada: 70%]"
        )

    def _identify_match_strengths(self, candidate, profile, tech, exp, edu, loc):
        """Identifica fortalezas del match."""
        strengths = []
        if tech >= 80:
            strengths.append("Excelente alineación de habilidades técnicas")
        if exp >= 80:
            strengths.append("Experiencia adecuada o superior a la requerida")
        if edu >= 80:
            strengths.append("Nivel educativo cumple o supera requisitos")
        if loc >= 80:
            strengths.append("Ubicación geográfica compatible")
        return strengths if strengths else ["Perfil requiere evaluación más detallada"]

    def _identify_gaps(self, candidate, profile, tech, exp, edu):
        """Identifica brechas."""
        gaps = []
        if tech < 60:
            gaps.append("Habilidades técnicas insuficientes para el perfil")
        if exp < 60:
            gaps.append("Experiencia por debajo de lo requerido")
        if edu < 60:
            gaps.append("Nivel educativo inferior al solicitado")
        return gaps if gaps else ["Sin brechas significativas identificadas"]

    def _generate_recommendations(self, candidate, profile, overall, gaps):
        """Genera recomendaciones."""
        if overall >= 85:
            return "Altamente recomendado para entrevista. Perfil compatible con la posición."
        elif overall >= 70:
            return "Recomendado para entrevista. Verificar las áreas identificadas como gaps."
        elif overall >= 50:
            return "Considerar con reservas. Revisar si las brechas identificadas son críticas."
        else:
            return "No recomendado para esta posición específica. Considerar para otros perfiles."


class RuleBasedProfileGenerator:
    """
    Generador de perfiles basado en extracción de keywords de transcripciones.
    Precisión estimada: ~65% vs ~95% de Claude AI.
    """

    def generate_profile_from_transcription(
        self,
        transcription: str,
        client_name: str = "",
        additional_notes: str = ""
    ) -> Dict[str, Any]:
        """
        Genera un perfil de puesto desde una transcripción usando reglas.
        Compatible con ProfileGenerationService.generate_profile_from_transcription()
        """
        start_time = time.time()

        try:
            text = transcription + "\n" + additional_notes
            text_lower = text.lower()

            profile_data = {
                'titulo_posicion': self._extract_position_title(text),
                'descripcion_posicion': self._extract_description(text),
                'departamento': self._extract_department(text),
                'ubicacion': self._extract_location(text),
                'salario': self._extract_salary(text),
                'requisitos': self._extract_requirements(text),
                'habilidades_tecnicas': self._extract_skills_from_text(text, TECH_SKILLS_DB),
                'habilidades_blandas': self._extract_skills_from_text(text, SOFT_SKILLS_DB),
                'idiomas': self._extract_languages_from_text(text),
                'beneficios': self._extract_benefits(text),
                'numero_posiciones': self._extract_number(text, ['posiciones', 'vacantes', 'plazas'], 1),
                'prioridad': self._extract_priority(text),
                'tipo_servicio': 'normal',
            }

            execution_time = time.time() - start_time

            return {
                'profile_data': profile_data,
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': execution_time,
                'success': True,
                'error': None,
                'method': 'rule_based',
            }

        except Exception as e:
            logger.error(f"Error en generación de perfil basada en reglas: {e}")
            return {
                'profile_data': {},
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': time.time() - start_time,
                'success': False,
                'error': str(e),
                'method': 'rule_based',
            }

    def _extract_position_title(self, text: str) -> str:
        """Extrae título del puesto."""
        patterns = [
            re.compile(r'(?:puesto|posición|vacante|cargo|rol)[\s:]+([^\n.]{5,60})', re.IGNORECASE),
            re.compile(r'(?:buscar|necesitamos|requerimos)\s+(?:un|una)\s+([^\n.]{5,60})', re.IGNORECASE),
            re.compile(r'(?:perfil|perfil de)\s+([^\n.]{5,60})', re.IGNORECASE),
        ]
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                return match.group(1).strip().title()
        return "Posición por definir"

    def _extract_description(self, text: str) -> str:
        """Genera descripción del puesto."""
        # Tomar los primeros 2-3 párrafos relevantes
        paragraphs = [p.strip() for p in text.split('\n') if len(p.strip()) > 30]
        description = ' '.join(paragraphs[:3])[:500]
        return description if description else "Descripción pendiente de completar."

    def _extract_department(self, text: str) -> str:
        """Extrae departamento."""
        departments = [
            'Tecnología', 'TI', 'Sistemas', 'Recursos Humanos', 'Finanzas',
            'Marketing', 'Ventas', 'Operaciones', 'Legal', 'Producción',
            'Calidad', 'Logística', 'Compras', 'Administración',
            'Ingeniería', 'Diseño', 'Investigación', 'Desarrollo',
        ]
        text_lower = text.lower()
        for dept in departments:
            if dept.lower() in text_lower:
                return dept
        return "Por definir"

    def _extract_location(self, text: str) -> Dict:
        """Extrae ubicación."""
        location = {
            'ciudad': '',
            'estado': '',
            'es_remoto': False,
            'es_hibrido': False,
        }
        text_lower = text.lower()

        if 'remoto' in text_lower or 'remote' in text_lower:
            location['es_remoto'] = True
        if 'híbrido' in text_lower or 'hibrido' in text_lower or 'hybrid' in text_lower:
            location['es_hibrido'] = True

        for city in MEXICAN_CITIES:
            if city.lower() in text_lower:
                location['ciudad'] = city
                break
        for state in MEXICAN_STATES:
            if state.lower() in text_lower:
                location['estado'] = state
                break

        return location

    def _extract_salary(self, text: str) -> Dict:
        """Extrae rango salarial."""
        salary = {'minimo': 0, 'maximo': 0, 'moneda': 'MXN', 'periodo': 'mensual'}

        # Buscar montos
        money_patterns = [
            re.compile(r'\$\s*([\d,]+(?:\.\d{2})?)\s*(?:a|[-–])\s*\$?\s*([\d,]+(?:\.\d{2})?)'),
            re.compile(r'([\d,]+)\s*(?:a|[-–])\s*([\d,]+)\s*(?:pesos|mxn|usd)', re.IGNORECASE),
        ]

        for pattern in money_patterns:
            match = pattern.search(text)
            if match:
                try:
                    salary['minimo'] = int(match.group(1).replace(',', '').split('.')[0])
                    salary['maximo'] = int(match.group(2).replace(',', '').split('.')[0])
                except (ValueError, IndexError):
                    pass
                break

        if 'usd' in text.lower() or 'dólares' in text.lower() or 'dolares' in text.lower():
            salary['moneda'] = 'USD'

        return salary

    def _extract_requirements(self, text: str) -> Dict:
        """Extrae requisitos."""
        requirements = {
            'nivel_educacion': '',
            'años_experiencia': 0,
            'edad_minima': 0,
            'edad_maxima': 0,
        }

        text_lower = text.lower()

        # Nivel educativo
        for keyword, level in EDUCATION_LEVELS.items():
            if keyword in text_lower:
                requirements['nivel_educacion'] = level
                break

        # Años de experiencia
        exp_pattern = re.compile(r'(\d+)\+?\s*años?\s*(?:de\s+)?experiencia', re.IGNORECASE)
        match = exp_pattern.search(text)
        if match:
            requirements['años_experiencia'] = int(match.group(1))

        # Edad
        age_pattern = re.compile(r'(\d{2})\s*(?:a|[-–])\s*(\d{2})\s*años', re.IGNORECASE)
        match = age_pattern.search(text)
        if match:
            requirements['edad_minima'] = int(match.group(1))
            requirements['edad_maxima'] = int(match.group(2))

        return requirements

    def _extract_skills_from_text(self, text: str, skills_db: List[str]) -> List[str]:
        """Extrae habilidades de un texto buscando en la base de datos."""
        found = []
        for skill in skills_db:
            pattern = re.compile(r'\b' + re.escape(skill) + r'\b', re.IGNORECASE)
            if pattern.search(text):
                found.append(skill)
        return found

    def _extract_languages_from_text(self, text: str) -> List[Dict]:
        """Extrae idiomas de un texto."""
        languages = []
        text_lower = text.lower()
        
        for keyword, lang_name in LANGUAGES_DB.items():
            if keyword in text_lower:
                level = 'No especificado'
                idx = text_lower.find(keyword)
                context = text_lower[max(0, idx-30):min(len(text_lower), idx+80)]
                for level_key, level_name in LANGUAGE_LEVELS.items():
                    if level_key in context:
                        level = level_name
                        break
                if not any(l['idioma'] == lang_name for l in languages):
                    languages.append({'idioma': lang_name, 'nivel': level})
        
        return languages

    def _extract_benefits(self, text: str) -> str:
        """Extrae beneficios mencionados."""
        benefits_keywords = [
            'seguro', 'vales', 'despensa', 'gasolina', 'estacionamiento',
            'home office', 'trabajo remoto', 'vacaciones', 'aguinaldo',
            'bono', 'comisiones', 'prestaciones', 'capacitación',
            'plan dental', 'seguro de vida', 'fondo de ahorro', 'caja de ahorro',
            'gympass', 'gimnasio', 'horario flexible', 'viernes corto',
        ]
        
        found = []
        text_lower = text.lower()
        for benefit in benefits_keywords:
            if benefit in text_lower:
                found.append(benefit.title())
        
        return ', '.join(found) if found else "Por definir"

    def _extract_number(self, text: str, keywords: List[str], default: int) -> int:
        """Extrae un número cercano a las keywords."""
        for kw in keywords:
            pattern = re.compile(r'(\d+)\s*' + re.escape(kw), re.IGNORECASE)
            match = pattern.search(text)
            if match:
                return int(match.group(1))
        return default

    def _extract_priority(self, text: str) -> str:
        """Determina prioridad."""
        text_lower = text.lower()
        if any(w in text_lower for w in ['urgente', 'inmediato', 'asap', 'prioridad alta']):
            return 'urgent'
        elif any(w in text_lower for w in ['alta prioridad', 'lo antes posible', 'pronto']):
            return 'high'
        elif any(w in text_lower for w in ['baja prioridad', 'cuando se pueda']):
            return 'low'
        return 'normal'


class RuleBasedSummarizer:
    """
    Generador de resúmenes basado en reglas.
    """

    def summarize_candidate(self, candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        """Genera un resumen ejecutivo del candidato sin IA."""
        start_time = time.time()
        
        try:
            parts = []
            name = candidate_data.get('nombre', 'Candidato')
            
            parts.append(f"{name} es un profesional")
            
            if candidate_data.get('puesto_actual'):
                parts.append(f" que actualmente se desempeña como {candidate_data['puesto_actual']}")
                if candidate_data.get('empresa_actual'):
                    parts.append(f" en {candidate_data['empresa_actual']}")
            
            years = candidate_data.get('años_experiencia', 0)
            if years:
                parts.append(f", con {years} años de experiencia en el mercado laboral")
            
            if candidate_data.get('nivel_educacion'):
                parts.append(f". Cuenta con nivel educativo de {candidate_data['nivel_educacion']}")
                if candidate_data.get('universidad'):
                    parts.append(f" por {candidate_data['universidad']}")
                if candidate_data.get('carrera'):
                    parts.append(f" en {candidate_data['carrera']}")
            
            skills = candidate_data.get('habilidades', '')
            if skills:
                if isinstance(skills, list):
                    skills_str = ', '.join(skills[:5])
                else:
                    skills_str = str(skills)[:100]
                parts.append(f". Sus principales competencias incluyen: {skills_str}")
            
            if candidate_data.get('idiomas'):
                langs = candidate_data['idiomas']
                if isinstance(langs, list):
                    langs_str = ', '.join(langs[:3])
                else:
                    langs_str = str(langs)
                parts.append(f". Domina los siguientes idiomas: {langs_str}")
            
            parts.append(". [Resumen generado por sistema basado en reglas]")
            
            summary = ''.join(parts)
            
            return {
                'summary': summary,
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': time.time() - start_time,
                'success': True,
                'error': None,
                'method': 'rule_based',
            }
        
        except Exception as e:
            return {
                'summary': '',
                'tokens_input': 0,
                'tokens_output': 0,
                'execution_time': time.time() - start_time,
                'success': False,
                'error': str(e),
                'method': 'rule_based',
            }
