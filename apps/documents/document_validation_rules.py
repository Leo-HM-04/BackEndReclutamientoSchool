"""
Reglas de Validación de Documentos - Configuración Centralizada
Este archivo contiene todas las heurísticas y regex para validar documentos mexicanos.
Modificar aquí para ajustar umbrales y patrones sin tocar la lógica principal.
"""
import re
from typing import Dict, List, Any

# ==============================================================================
# CONFIGURACIÓN DE UMBRALES (AJUSTABLES)
# ==============================================================================
VALIDATION_CONFIG = {
    # Umbral mínimo de confianza OCR (0-100)
    "min_legibility_score": 25,
    # Umbral para considerar documento "dudoso" vs "aprobado"
    "min_match_score_approved": 70,
    "min_match_score_warning": 40,
    # Mínimo de texto detectado para considerar válido (caracteres)
    "min_text_length": 50,
    # Peso de cada factor en el score de legibilidad
    "legibility_weights": {
        "text_density": 0.4,
        "confidence": 0.4,
        "completeness": 0.2
    },
    # Habilitar/deshabilitar OCR por ambiente
    "ocr_enabled": True,
    # Timeout para procesamiento OCR (segundos)
    "ocr_timeout": 30,
    # Permitir "subir de todos modos" en documentos dudosos
    "allow_force_upload": True,
}

# ==============================================================================
# REGEX PATTERNS REUTILIZABLES
# ==============================================================================
REGEX_PATTERNS = {
    # CURP: 18 caracteres alfanuméricos
    "curp": r"[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d",
    # RFC: 12-13 caracteres
    "rfc": r"[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{2,3}",
    # Teléfono mexicano (10 dígitos, con o sin separadores)
    "telefono_mx": r"(?:\+?52)?[\s\-]?(?:\d[\s\-]?){10}",
    # CLABE: 18 dígitos
    "clabe": r"\d{18}",
    # NSS (IMSS): 11 dígitos
    "nss": r"\d{11}",
    # Número de cédula profesional: 7-10+ dígitos
    "cedula_num": r"\d{7,10}",
    # Fecha en varios formatos (dd/mm/aaaa, dd-mm-aaaa, etc.)
    "fecha": r"(?:\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})|(?:\d{1,2}\s+(?:de\s+)?(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\s+(?:de\s+)?\d{4})",
    # Email
    "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    # Código postal
    "codigo_postal": r"\b\d{5}\b",
    # Nombre probable (2+ palabras capitalizadas)
    "nombre": r"(?:[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+\s+){1,}[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+",
}

# ==============================================================================
# DEFINICIÓN DE SEÑALES POR TIPO DE DOCUMENTO
# Cada tipo incluye:
# - signals: lista de patrones/keywords a buscar
# - required_min: mínimo de señales requeridas para aprobar
# - important_signals: señales que valen doble
# - exclusion_signals: señales que indican documento equivocado
# - tips: consejos específicos para este tipo de documento
# ==============================================================================
DOCUMENT_VALIDATION_RULES: Dict[str, Dict[str, Any]] = {
    
    # =========================================================================
    # SECCIÓN 2: INFORMACIÓN PERSONAL
    # =========================================================================
    
    "ine_pasaporte": {
        "label": "Identificación oficial (INE o Pasaporte)",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            # Señales para INE
            "ine": [
                "INSTITUTO NACIONAL ELECTORAL",
                "CREDENCIAL PARA VOTAR",
                "CLAVE DE ELECTOR",
                "SECCIÓN ELECTORAL",
                "VIGENCIA",
                "INE",
                "CREDENCIAL",
            ],
            # Señales para Pasaporte
            "pasaporte": [
                "PASAPORTE",
                "PASSPORT",
                "ESTADOS UNIDOS MEXICANOS",
                "SECRETARÍA DE RELACIONES EXTERIORES",
                "SRE",
                "NACIONALIDAD",
                "LUGAR DE NACIMIENTO",
                "MRZ",  # Machine Readable Zone
            ]
        },
        "required_min": 2,
        "important_signals": ["INSTITUTO NACIONAL ELECTORAL", "PASAPORTE", "CLAVE DE ELECTOR"],
        "exclusion_signals": {
            "IFE": "El documento parece ser una IFE, que ya no es válida. Por favor sube tu INE vigente.",
            "INSTITUTO FEDERAL ELECTORAL": "Detectamos una credencial IFE (Instituto Federal Electoral). Necesitas subir tu INE del Instituto Nacional Electoral.",
        },
        "additional_checks": ["curp", "fecha", "nombre"],
        "tips": [
            "Asegúrate de que se vea completa, incluyendo ambas caras si es INE",
            "El documento debe estar vigente",
            "Evita reflejos sobre la foto o el holograma",
            "Si es pasaporte, incluye la página de datos completa"
        ],
        "requires_both_sides": True
    },
    
    "acta_nacimiento": {
        "label": "Acta de nacimiento",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "primary": [
                "ACTA DE NACIMIENTO",
                "REGISTRO CIVIL",
                "ENTIDAD FEDERATIVA",
                "OFICIALÍA",
                "REGISTRADA",
                "LIBRO",
                "FOJA",
                "ACTA",
                "ASENTADA",
                "NACIÓ",
            ]
        },
        "required_min": 2,
        "important_signals": ["ACTA DE NACIMIENTO", "REGISTRO CIVIL"],
        "exclusion_signals": {
            "ACTA DE MATRIMONIO": "Parece ser un acta de matrimonio, no de nacimiento.",
            "ACTA DE DEFUNCIÓN": "Parece ser un acta de defunción.",
        },
        "additional_checks": ["curp", "fecha", "nombre"],
        "tips": [
            "Debe ser la copia certificada, no una copia simple",
            "Si es formato antiguo, asegúrate de que sea legible",
            "Incluye el documento completo con sellos visibles",
            "Verifica que no esté recortada en los bordes"
        ],
        "requires_both_sides": False
    },
    
    "comprobante_domicilio": {
        "label": "Comprobante de domicilio",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "address": [
                "CALLE",
                "COLONIA",
                "COL.",
                "C.P.",
                "CP",
                "CÓDIGO POSTAL",
                "MUNICIPIO",
                "ALCALDÍA",
                "ESTADO",
                "DOMICILIO",
            ],
            "providers": [
                "CFE",
                "COMISIÓN FEDERAL DE ELECTRICIDAD",
                "TELMEX",
                "IZZI",
                "TOTALPLAY",
                "MEGACABLE",
                "AGUA",
                "SAPAS",
                "GAS NATURAL",
                "RECIBO",
                "FACTURA",
                "ESTADO DE CUENTA",
            ]
        },
        "required_min": 3,  # Al menos 3 señales de dirección + proveedor
        "important_signals": ["DOMICILIO", "CALLE", "COLONIA"],
        "exclusion_signals": {
            "CLABE": "Parece ser un estado de cuenta bancario. Para comprobante de domicilio usa un recibo de servicios.",
            "SALDO DISPONIBLE": "Esto parece un estado de cuenta bancario, no un comprobante de domicilio.",
        },
        "additional_checks": ["codigo_postal", "fecha"],
        "tips": [
            "Debe ser reciente (máximo 3 meses de antigüedad)",
            "Acepta: luz, agua, gas, teléfono, internet",
            "El domicilio debe coincidir con tu dirección actual",
            "Debe estar a tu nombre o de un familiar directo"
        ],
        "requires_both_sides": False
    },
    
    "situacion_fiscal": {
        "label": "Constancia de Situación Fiscal (CSF)",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "primary": [
                "CONSTANCIA DE SITUACIÓN FISCAL",
                "RFC",
                "RÉGIMEN FISCAL",
                "DOMICILIO FISCAL",
                "CÉDULA DE IDENTIFICACIÓN FISCAL",
                "SAT",
                "SERVICIO DE ADMINISTRACIÓN TRIBUTARIA",
                "REGISTRO FEDERAL DE CONTRIBUYENTES",
                "ACTIVIDADES ECONÓMICAS",
                "OBLIGACIONES FISCALES",
            ]
        },
        "required_min": 2,
        "important_signals": ["CONSTANCIA DE SITUACIÓN FISCAL", "SAT", "RFC"],
        "exclusion_signals": {},
        "additional_checks": ["rfc", "curp", "codigo_postal"],
        "tips": [
            "Descárgala directamente del portal del SAT",
            "Verifica que sea reciente",
            "Debe incluir tu RFC completo",
            "Debe mostrar tu régimen fiscal actual"
        ],
        "requires_both_sides": False
    },
    
    "curp": {
        "label": "CURP",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "primary": [
                "CURP",
                "CLAVE ÚNICA DE REGISTRO DE POBLACIÓN",
                "REGISTRO NACIONAL DE POBLACIÓN",
                "RENAPO",
                "SEGOB",
                "SECRETARÍA DE GOBERNACIÓN",
            ]
        },
        "required_min": 1,
        "important_signals": ["CURP", "CLAVE ÚNICA DE REGISTRO DE POBLACIÓN"],
        "exclusion_signals": {
            "RFC": "Parece incluir información de RFC. Si solo necesitas el CURP, sube el documento del CURP directamente.",
        },
        "additional_checks": ["curp", "nombre"],
        "tips": [
            "Puedes descargarlo de gob.mx/curp",
            "Verifica que la CURP esté completa (18 caracteres)",
            "El nombre debe coincidir con tus otros documentos"
        ],
        "requires_both_sides": False
    },
    
    "nss": {
        "label": "Número de Seguridad Social (NSS/IMSS)",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "primary": [
                "IMSS",
                "INSTITUTO MEXICANO DEL SEGURO SOCIAL",
                "NÚMERO DE SEGURIDAD SOCIAL",
                "NSS",
                "SEGURO SOCIAL",
                "AFILIACIÓN",
                "ASEGURADO",
            ]
        },
        "required_min": 1,
        "important_signals": ["IMSS", "NSS", "NÚMERO DE SEGURIDAD SOCIAL"],
        "exclusion_signals": {},
        "additional_checks": ["nss", "nombre"],
        "tips": [
            "Puedes obtenerlo en la app IMSS Digital o en idse.imss.gob.mx",
            "El NSS tiene 11 dígitos",
            "Verifica que tu nombre esté correcto"
        ],
        "requires_both_sides": False
    },
    
    "estado_cuenta": {
        "label": "Estado de cuenta bancario",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "primary": [
                "ESTADO DE CUENTA",
                "CUENTA",
                "CLABE",
                "SALDO",
                "MOVIMIENTOS",
                "DEPÓSITOS",
                "RETIROS",
                "TRANSFERENCIAS",
                "PERIODO",
                "FECHA DE CORTE",
            ],
            "banks": [
                "BANCO",
                "BBVA",
                "BANCOMER",
                "BANORTE",
                "SANTANDER",
                "HSBC",
                "SCOTIABANK",
                "BANAMEX",
                "CITIBANAMEX",
                "INBURSA",
                "AZTECA",
                "BANREGIO",
            ]
        },
        "required_min": 2,
        "important_signals": ["ESTADO DE CUENTA", "CLABE", "SALDO"],
        "exclusion_signals": {
            "CFE": "Esto parece ser un recibo de luz, no un estado de cuenta bancario.",
            "COMISIÓN FEDERAL DE ELECTRICIDAD": "Detectamos un recibo de CFE. Por favor sube tu estado de cuenta bancario.",
        },
        "additional_checks": ["clabe"],
        "tips": [
            "Puede ser de cualquier banco",
            "Asegúrate de que muestre la CLABE completa",
            "Debe estar a tu nombre",
            "Se recomienda que sea del último mes"
        ],
        "mask_fields": ["clabe"],  # Campos a enmascarar por privacidad
        "requires_both_sides": False
    },
    
    "cartas_recomendacion": {
        "label": "Cartas de recomendación con números telefónicos",
        "category": "INFORMACIÓN PERSONAL",
        "signals": {
            "primary": [
                "RECOMENDACIÓN",
                "CARTA DE RECOMENDACIÓN",
                "A QUIEN CORRESPONDA",
                "POR MEDIO DE LA PRESENTE",
                "RECOMIENDO",
                "LABORÓ",
                "DESEMPEÑÓ",
                "SE HACE CONSTAR",
                "HAGO CONSTAR",
                "REFERENCIA",
            ],
            "closing": [
                "ATENTAMENTE",
                "FIRMA",
                "PUESTO",
                "CARGO",
                "EMPRESA",
                "COMPAÑÍA",
            ]
        },
        "required_min": 2,
        "important_signals": ["RECOMENDACIÓN", "A QUIEN CORRESPONDA", "ATENTAMENTE"],
        "exclusion_signals": {},
        "additional_checks": ["telefono_mx", "nombre"],
        "phone_required": True,  # Este documento REQUIERE teléfono
        "tips": [
            "Debe incluir al menos un número telefónico de contacto",
            "Idealmente debe tener firma",
            "Incluye nombre y cargo de quien la emite",
            "Necesitas dos cartas de recomendación"
        ],
        "requires_both_sides": False
    },
    
    # =========================================================================
    # SECCIÓN 3: INFORMACIÓN DE GRADO ACADÉMICO
    # =========================================================================
    
    "titulo_profesional": {
        "label": "Título profesional",
        "category": "INFORMACIÓN DE GRADO ACADÉMICO",
        "signals": {
            "primary": [
                "TÍTULO",
                "TITULO PROFESIONAL",
                "UNIVERSIDAD",
                "INSTITUTO",
                "FACULTAD",
                "LICENCIATURA",
                "INGENIERÍA",
                "MAESTRÍA",
                "DOCTORADO",
                "TÉCNICO SUPERIOR",
                "OTORGA",
                "EXPIDE",
                "CONFIERE",
                "GRADO",
            ]
        },
        "required_min": 2,
        "important_signals": ["TÍTULO", "UNIVERSIDAD", "LICENCIATURA", "INGENIERÍA"],
        "exclusion_signals": {
            "CÉDULA PROFESIONAL": "Esto parece ser una cédula profesional, no el título. Sube el título universitario.",
        },
        "additional_checks": ["nombre", "fecha"],
        "tips": [
            "Debe ser el documento original o copia certificada",
            "Incluye el nombre de la institución completo",
            "Asegúrate de que sea legible el nombre de la carrera"
        ],
        "requires_both_sides": False
    },
    
    "cedula_profesional": {
        "label": "Cédula profesional",
        "category": "INFORMACIÓN DE GRADO ACADÉMICO",
        "signals": {
            "primary": [
                "CÉDULA PROFESIONAL",
                "CEDULA PROFESIONAL",
                "SEP",
                "SECRETARÍA DE EDUCACIÓN PÚBLICA",
                "DIRECCIÓN GENERAL DE PROFESIONES",
                "PROFESIÓN",
                "NÚMERO DE CÉDULA",
                "REGISTRO NACIONAL DE PROFESIONISTAS",
            ]
        },
        "required_min": 2,
        "important_signals": ["CÉDULA PROFESIONAL", "SEP", "NÚMERO DE CÉDULA"],
        "exclusion_signals": {},
        "additional_checks": ["cedula_num", "nombre"],
        # Si se detecta el número de cédula profesional, el documento se
        # considera correcto aunque el OCR no haya captado los textos del
        # encabezado (cédulas electrónicas suelen mostrar solo el número).
        "approve_if_detected": ["cedula_num"],
        "tips": [
            "Puede ser física o electrónica",
            "Debe mostrar claramente el número de cédula",
            "Verifica que tu nombre esté correcto"
        ],
        "requires_both_sides": True  # Generalmente tiene ambas caras
    },
    
    "cv": {
        "label": "CV / Currículum Vitae",
        "category": "INFORMACIÓN DE GRADO ACADÉMICO",
        "signals": {
            "sections": [
                "CURRÍCULUM",
                "CURRICULUM VITAE",
                "CV",
                "EXPERIENCIA",
                "EXPERIENCIA LABORAL",
                "EDUCACIÓN",
                "FORMACIÓN",
                "HABILIDADES",
                "PERFIL",
                "OBJETIVO",
                "RESUMEN PROFESIONAL",
                "DATOS PERSONALES",
            ]
        },
        "required_min": 2,
        "important_signals": ["EXPERIENCIA", "EDUCACIÓN", "PERFIL"],
        "exclusion_signals": {},
        "additional_checks": ["email", "telefono_mx", "nombre"],
        "contact_required": True,  # Requiere al menos un dato de contacto
        "tips": [
            "Incluye información de contacto actualizada",
            "Se recomienda formato PDF",
            "Idealmente 1-2 páginas",
            "Si es imagen, asegúrate de que sea legible"
        ],
        "requires_both_sides": False
    },
    
    "cartas_trabajos_anteriores": {
        "label": "Cartas de anteriores trabajos (constancia laboral)",
        "category": "INFORMACIÓN DE GRADO ACADÉMICO",
        "signals": {
            "primary": [
                "CONSTANCIA LABORAL",
                "CARTA LABORAL",
                "CONSTANCIA DE TRABAJO",
                "LABORÓ",
                "TRABAJÓ",
                "PUESTO",
                "PERIODO",
                "FECHA DE INGRESO",
                "FECHA DE BAJA",
                "FECHA DE EGRESO",
                "RECURSOS HUMANOS",
                "CAPITAL HUMANO",
                "SE HACE CONSTAR",
            ],
            "closing": [
                "ATENTAMENTE",
                "FIRMA",
                "SELLO",
                "MEMBRETE",
            ]
        },
        "required_min": 2,
        "important_signals": ["CONSTANCIA", "LABORAL", "PUESTO", "PERIODO"],
        "exclusion_signals": {},
        "additional_checks": ["fecha", "nombre"],
        "tips": [
            "Debe incluir fechas de inicio y término",
            "Idealmente en papel membretado de la empresa",
            "Incluye nombre del puesto desempeñado",
            "Si tiene sello de la empresa, mejor"
        ],
        "requires_both_sides": False
    },
    
    # =========================================================================
    # SECCIÓN 1: DOCUMENTACIÓN (sin validación OCR estricta)
    # =========================================================================
    
    "estudio_socioeconomico": {
        "label": "Estudio socioeconómico",
        "category": "DOCUMENTACIÓN",
        "signals": {
            "primary": [
                "ESTUDIO SOCIOECONÓMICO",
                "ESTUDIO SOCIOECONOMICO",
                "INVESTIGACIÓN",
                "ENTORNO FAMILIAR",
                "VIVIENDA",
                "INGRESOS",
            ]
        },
        "required_min": 1,
        "skip_validation": True,  # Estos documentos son muy variados, solo verificar legibilidad
        "tips": [
            "Asegúrate de que el documento sea legible",
            "Incluye todas las páginas si es multipágina"
        ],
        "requires_both_sides": False
    },
    
    "estudio_laboratorio": {
        "label": "Estudio de laboratorio",
        "category": "DOCUMENTACIÓN",
        "signals": {
            "primary": [
                "LABORATORIO",
                "RESULTADOS",
                "ANÁLISIS",
                "EXAMEN",
                "MUESTRA",
            ]
        },
        "required_min": 1,
        "skip_validation": True,
        "tips": [
            "Debe ser de un laboratorio certificado",
            "Incluye todas las páginas del resultado"
        ],
        "requires_both_sides": False
    },
    
    "estudio_psicometrico": {
        "label": "Estudio psicométrico",
        "category": "DOCUMENTACIÓN",
        "signals": {
            "primary": [
                "PSICOMÉTRICO",
                "PSICOMETRICO",
                "EVALUACIÓN PSICOLÓGICA",
                "TEST",
                "PRUEBA",
            ]
        },
        "required_min": 1,
        "skip_validation": True,
        "tips": [
            "Incluye los resultados completos",
            "Verifica que tenga fecha y firma del evaluador"
        ],
        "requires_both_sides": False
    },
    
    "entrevistas_examenes": {
        "label": "Entrevistas y exámenes",
        "category": "DOCUMENTACIÓN",
        "signals": {
            "primary": [
                "ENTREVISTA",
                "EXAMEN",
                "EVALUACIÓN",
                "RESULTADO",
            ]
        },
        "required_min": 1,
        "skip_validation": True,
        "tips": [
            "Incluye todas las páginas del documento"
        ],
        "requires_both_sides": False
    },
}

# ==============================================================================
# MENSAJES DE USUARIO (UX)
# ==============================================================================
USER_MESSAGES = {
    "analyzing": "Analizando documento…",
    "approved": {
        "title": "✅ Documento validado",
        "subtitle": "El documento parece correcto y legible."
    },
    "warning": {
        "title": "⚠️ Verificación parcial",
        "subtitle": "El documento es legible pero no pudimos confirmar todos los elementos esperados."
    },
    "rejected_illegible": {
        "title": "❌ Documento ilegible",
        "subtitle": "No pudimos leer el contenido del documento.",
        "tips_intro": "Para mejorar la calidad:"
    },
    "rejected_wrong_type": {
        "title": "❌ Documento incorrecto",
        "subtitle": "Este archivo no parece ser {expected_type}."
    },
    "rejected_ife": {
        "title": "❌ IFE no aceptada",
        "subtitle": "Detectamos una credencial IFE del Instituto Federal Electoral, que ya no es válida."
    },
    "general_tips": [
        "Usa buena iluminación, sin sombras",
        "Captura el documento completo sin recortar bordes",
        "Evita reflejos, usa fondo liso",
        "Enfoca bien y no muevas al tomar la foto",
        "Si tiene varias páginas, sube el PDF completo"
    ],
    "actions": {
        "retry": "Volver a subir",
        "force_upload": "Subir de todos modos (revisión manual)",
        "continue": "Continuar"
    }
}

# ==============================================================================
# FUNCIONES AUXILIARES PARA VALIDACIÓN
# ==============================================================================

def get_document_rules(document_type: str) -> Dict[str, Any]:
    """Obtiene las reglas de validación para un tipo de documento."""
    return DOCUMENT_VALIDATION_RULES.get(document_type, {})

def get_regex_pattern(pattern_name: str) -> str:
    """Obtiene un patrón regex por nombre."""
    return REGEX_PATTERNS.get(pattern_name, "")

def compile_all_patterns() -> Dict[str, re.Pattern]:
    """Compila todos los patrones regex para uso eficiente."""
    return {name: re.compile(pattern, re.IGNORECASE) for name, pattern in REGEX_PATTERNS.items()}

def get_user_message(message_key: str, **kwargs) -> str:
    """Obtiene un mensaje de usuario, con interpolación de variables."""
    message = USER_MESSAGES.get(message_key, {})
    if isinstance(message, dict):
        return {k: v.format(**kwargs) if isinstance(v, str) else v for k, v in message.items()}
    elif isinstance(message, str):
        return message.format(**kwargs)
    return str(message)
