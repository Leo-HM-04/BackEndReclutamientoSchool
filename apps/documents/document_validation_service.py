"""
Servicio de Validación de Documentos con OCR
Extrae texto de PDFs e imágenes, y valida que correspondan al tipo de documento seleccionado.
"""
import re
import io
import os
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum

# PDF Processing
import PyPDF2
try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

# Image Processing
from PIL import Image
try:
    import pytesseract
    HAS_TESSERACT = True
except ImportError:
    HAS_TESSERACT = False

from django.conf import settings

from .document_validation_rules import (
    DOCUMENT_VALIDATION_RULES,
    REGEX_PATTERNS,
    VALIDATION_CONFIG,
    USER_MESSAGES,
    get_document_rules,
)

logger = logging.getLogger(__name__)


class ValidationStatus(Enum):
    """Estados de validación de documento."""
    APPROVED = "approved"          # ✅ Legible y coincide
    WARNING = "warning"            # ⚠️ Legible pero coincidencia parcial
    REJECTED_ILLEGIBLE = "rejected_illegible"  # ❌ Ilegible
    REJECTED_WRONG_TYPE = "rejected_wrong_type"  # ❌ No coincide
    REJECTED_EXCLUSION = "rejected_exclusion"    # ❌ Documento inválido (ej: IFE)
    ANALYZING = "analyzing"        # ⏳ En proceso
    ERROR = "error"                # ⚠️ Error de procesamiento
    SKIPPED = "skipped"            # ↪️ Validación omitida (tipo sin reglas estrictas)


@dataclass
class DetectedField:
    """Campo detectado en el documento."""
    field_name: str
    detected: bool
    value: Optional[str] = None  # Valor enmascarado para privacidad
    confidence: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ValidationResult:
    """Resultado de la validación de un documento."""
    status: ValidationStatus
    legibility_score: float  # 0-100
    match_score: float  # 0-100
    document_type: str
    probable_document_type: Optional[str] = None
    flags_detected: List[DetectedField] = field(default_factory=list)
    masked_fields: Dict[str, str] = field(default_factory=dict)
    user_message: Dict[str, Any] = field(default_factory=dict)
    next_actions: List[str] = field(default_factory=list)
    tips: List[str] = field(default_factory=list)
    raw_text_preview: str = ""  # Solo para debug, no exponer
    text_length: int = 0
    processing_time: float = 0.0
    error_message: Optional[str] = None
    
    def to_api_response(self) -> Dict[str, Any]:
        """Convierte a formato JSON para API."""
        return {
            "status": self.status.value,
            "legibility_score": round(self.legibility_score, 1),
            "match_score": round(self.match_score, 1),
            "document_type": self.document_type,
            "probable_document_type": self.probable_document_type,
            "flags_detected": [f.to_dict() for f in self.flags_detected],
            "masked_fields": self.masked_fields,
            "user_message": self.user_message,
            "next_actions": self.next_actions,
            "tips": self.tips,
            "text_length": self.text_length,
            "processing_time": round(self.processing_time, 2),
            "error_message": self.error_message,
        }


class DocumentValidationService:
    """
    Servicio principal para validar documentos usando OCR.
    """
    
    def __init__(self):
        self.config = VALIDATION_CONFIG
        self.compiled_patterns = self._compile_patterns()
        self._check_dependencies()
    
    def _check_dependencies(self):
        """Verifica dependencias disponibles (paquetes Python y binarios del sistema)."""
        import shutil

        # Paquetes Python
        self.has_tesseract_pkg = HAS_TESSERACT
        self.has_pdfplumber = HAS_PDFPLUMBER

        # Binarios del sistema
        self.has_tesseract_bin = shutil.which("tesseract") is not None
        self.has_pdftoppm = shutil.which("pdftoppm") is not None

        # Resumen de disponibilidad
        if not self.has_tesseract_pkg:
            logger.warning("pytesseract (paquete Python) no está instalado. OCR de imágenes limitado.")
        elif not self.has_tesseract_bin:
            logger.warning("El binario 'tesseract' no está disponible en PATH. Instálalo para habilitar OCR de imágenes.")
        else:
            logger.info(f"tesseract encontrado en: {shutil.which('tesseract')}")

        if not self.has_pdfplumber:
            logger.warning("pdfplumber no está instalado. Extracción PDF puede ser limitada.")

        if not self.has_pdftoppm:
            logger.warning("El binario 'pdftoppm' (poppler) no está disponible en PATH. 'pdf2image' puede fallar con PDFs escaneados.")

        # Estado general para permitir OCR de PDFs escaneados
        self.ocr_ready = self.has_tesseract_pkg and self.has_tesseract_bin and self.has_pdftoppm
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compila patrones regex."""
        return {
            name: re.compile(pattern, re.IGNORECASE)
            for name, pattern in REGEX_PATTERNS.items()
        }
    
    # =========================================================================
    # EXTRACCIÓN DE TEXTO
    # =========================================================================
    
    def extract_text_from_file(self, file_path: str) -> Tuple[str, float]:
        """
        Extrae texto de un archivo (PDF o imagen).
        
        Returns:
            Tuple[str, float]: (texto extraído, score de confianza 0-100)
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self._extract_text_from_pdf(file_path)
        elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.heic']:
            return self._extract_text_from_image(file_path)
        else:
            raise ValueError(f"Formato no soportado: {file_ext}")
    
    def extract_text_from_bytes(self, file_bytes: bytes, filename: str) -> Tuple[str, float]:
        """
        Extrae texto de bytes de archivo.
        
        Returns:
            Tuple[str, float]: (texto extraído, score de confianza 0-100)
        """
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext == '.pdf':
            return self._extract_text_from_pdf_bytes(file_bytes)
        elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.heic']:
            return self._extract_text_from_image_bytes(file_bytes)
        else:
            raise ValueError(f"Formato no soportado: {file_ext}")
    
    def _extract_text_from_pdf(self, file_path: str) -> Tuple[str, float]:
        """Extrae texto de un PDF."""
        text = ""
        confidence = 70.0  # Confianza base para PDFs con texto nativo
        
        try:
            # Intentar primero con pdfplumber (mejor extracción)
            if self.has_pdfplumber:
                import pdfplumber
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
            else:
                # Fallback a PyPDF2
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
            
            # Si hay poco texto, puede ser un PDF escaneado
            if len(text.strip()) < 50:
                confidence = 30.0
                # Intentar OCR si están disponibles tesseract y pdftoppm (poppler)
                if getattr(self, 'ocr_ready', False):
                    ocr_text, ocr_conf = self._ocr_pdf_pages(file_path)
                    if len(ocr_text) > len(text):
                        text = ocr_text
                        confidence = ocr_conf
            
            return text.strip(), confidence
            
        except Exception as e:
            logger.error(f"Error extrayendo texto de PDF: {e}")
            return "", 0.0
    
    def _extract_text_from_pdf_bytes(self, file_bytes: bytes) -> Tuple[str, float]:
        """Extrae texto de bytes de PDF."""
        text = ""
        confidence = 70.0
        
        try:
            if self.has_pdfplumber:
                import pdfplumber
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text() or ""
                        text += page_text + "\n"
            else:
                reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
                for page in reader.pages:
                    page_text = page.extract_text() or ""
                    text += page_text + "\n"
            
            # Si hay poco texto, puede ser un PDF escaneado
            if len(text.strip()) < 50:
                confidence = 30.0
                # Intentar OCR si están disponibles tesseract y pdftoppm (poppler)
                if getattr(self, 'ocr_ready', False):
                    try:
                        from pdf2image import convert_from_bytes
                        images = convert_from_bytes(file_bytes)
                        
                        all_text = []
                        all_confidences = []
                        
                        for image in images:
                            ocr_text, conf = self._ocr_image(image)
                            all_text.append(ocr_text)
                            if conf > 0:
                                all_confidences.append(conf)
                        
                        ocr_text = "\n\n".join(all_text)
                        avg_conf = sum(all_confidences) / len(all_confidences) if all_confidences else 0
                        
                        if len(ocr_text) > len(text):
                            text = ocr_text
                            confidence = avg_conf
                    except Exception as e:
                        logger.warning(f"Error en OCR de PDF escaneado: {e}")
            
            return text.strip(), confidence
            
        except Exception as e:
            logger.error(f"Error extrayendo texto de PDF bytes: {e}")
            return "", 0.0
    
    def _extract_text_from_image(self, file_path: str) -> Tuple[str, float]:
        """Extrae texto de una imagen usando OCR."""
        if not (self.has_tesseract_pkg and self.has_tesseract_bin):
            return "", 0.0
        
        try:
            image = Image.open(file_path)
            return self._ocr_image(image)
        except Exception as e:
            logger.error(f"Error en OCR de imagen: {e}")
            return "", 0.0
    
    def _extract_text_from_image_bytes(self, file_bytes: bytes) -> Tuple[str, float]:
        """Extrae texto de bytes de imagen usando OCR."""
        if not (self.has_tesseract_pkg and self.has_tesseract_bin):
            return "", 0.0
        
        try:
            image = Image.open(io.BytesIO(file_bytes))
            return self._ocr_image(image)
        except Exception as e:
            logger.error(f"Error en OCR de imagen bytes: {e}")
            return "", 0.0
    
    def _ocr_image(self, image: Image.Image) -> Tuple[str, float]:
        """
        Ejecuta OCR sobre una imagen.
        
        Returns:
            Tuple[str, float]: (texto, confianza promedio 0-100)
        """
        if not (self.has_tesseract_pkg and self.has_tesseract_bin):
            return "", 0.0
        
        try:
            # Pre-procesamiento básico
            image = self._preprocess_image(image)
            
            # Obtener datos detallados del OCR
            data = pytesseract.image_to_data(
                image, 
                lang='spa+eng',  # Español + Inglés
                output_type=pytesseract.Output.DICT
            )
            
            # Calcular confianza promedio (solo de palabras con confianza > 0)
            confidences = [
                int(conf) for conf in data['conf'] 
                if str(conf).isdigit() and int(conf) > 0
            ]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            # Extraer texto
            text = pytesseract.image_to_string(image, lang='spa+eng')
            
            return text.strip(), avg_confidence
            
        except Exception as e:
            logger.error(f"Error en OCR: {e}")
            return "", 0.0
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Pre-procesa una imagen para mejorar OCR.
        - Convierte a escala de grises
        - Ajusta contraste
        - Redimensiona si es muy pequeña
        """
        # Convertir a RGB si tiene canal alpha
        if image.mode == 'RGBA':
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1])
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convertir a escala de grises
        image = image.convert('L')
        
        # Redimensionar si es muy pequeña
        min_dimension = 1000
        if image.width < min_dimension or image.height < min_dimension:
            scale = max(min_dimension / image.width, min_dimension / image.height)
            new_size = (int(image.width * scale), int(image.height * scale))
            image = image.resize(new_size, Image.Resampling.LANCZOS)
        
        return image
    
    def _ocr_pdf_pages(self, file_path: str) -> Tuple[str, float]:
        """Extrae texto de un PDF escaneado usando OCR en cada página."""
        if not getattr(self, 'ocr_ready', False):
            return "", 0.0
        
        try:
            from pdf2image import convert_from_path
            images = convert_from_path(file_path)
            
            all_text = []
            all_confidences = []
            
            for image in images:
                text, conf = self._ocr_image(image)
                all_text.append(text)
                if conf > 0:
                    all_confidences.append(conf)
            
            avg_conf = sum(all_confidences) / len(all_confidences) if all_confidences else 0
            return "\n\n".join(all_text), avg_conf
            
        except ImportError:
            logger.warning("pdf2image no está instalado para OCR de PDFs escaneados")
            return "", 0.0
        except Exception as e:
            logger.error(f"Error en OCR de páginas PDF: {e}")
            return "", 0.0
    
    # =========================================================================
    # VALIDACIÓN DE DOCUMENTOS
    # =========================================================================
    
    def validate_document(
        self,
        file_path: str = None,
        file_bytes: bytes = None,
        filename: str = None,
        document_type: str = None
    ) -> ValidationResult:
        """
        Valida un documento contra las reglas del tipo especificado.
        
        Args:
            file_path: Ruta al archivo (si está en disco)
            file_bytes: Bytes del archivo (si viene de upload)
            filename: Nombre del archivo (requerido si se usa file_bytes)
            document_type: Tipo de documento esperado
        
        Returns:
            ValidationResult con el resultado de la validación
        """
        import time
        start_time = time.time()
        
        # Verificar si OCR está habilitado
        if not self.config.get("ocr_enabled", True):
            return ValidationResult(
                status=ValidationStatus.SKIPPED,
                legibility_score=100,
                match_score=100,
                document_type=document_type or "unknown",
                user_message={"title": "Validación omitida", "subtitle": "OCR deshabilitado"},
                next_actions=["continue"],
            )
        
        # Extraer texto
        try:
            if file_path:
                text, confidence = self.extract_text_from_file(file_path)
            elif file_bytes and filename:
                text, confidence = self.extract_text_from_bytes(file_bytes, filename)
            else:
                raise ValueError("Se requiere file_path o (file_bytes + filename)")
        except Exception as e:
            return ValidationResult(
                status=ValidationStatus.ERROR,
                legibility_score=0,
                match_score=0,
                document_type=document_type or "unknown",
                error_message=str(e),
                user_message={
                    "title": "Error de procesamiento",
                    "subtitle": "No pudimos procesar el archivo"
                },
                next_actions=["retry"],
                processing_time=time.time() - start_time
            )
        
        # Calcular score de legibilidad
        legibility_score = self._calculate_legibility_score(text, confidence)
        
        # Verificar mínimo de legibilidad
        if legibility_score < self.config.get("min_legibility_score", 40):
            return ValidationResult(
                status=ValidationStatus.REJECTED_ILLEGIBLE,
                legibility_score=legibility_score,
                match_score=0,
                document_type=document_type or "unknown",
                text_length=len(text),
                user_message=USER_MESSAGES.get("rejected_illegible", {}),
                tips=USER_MESSAGES.get("general_tips", []),
                next_actions=["retry", "force_upload"] if self.config.get("allow_force_upload") else ["retry"],
                processing_time=time.time() - start_time
            )
        
        # Obtener reglas del tipo de documento
        rules = get_document_rules(document_type)
        
        # Si no hay reglas o se debe omitir validación
        if not rules or rules.get("skip_validation"):
            return ValidationResult(
                status=ValidationStatus.APPROVED,
                legibility_score=legibility_score,
                match_score=100,
                document_type=document_type or "unknown",
                text_length=len(text),
                user_message=USER_MESSAGES.get("approved", {}),
                next_actions=["continue"],
                processing_time=time.time() - start_time
            )
        
        # Validar contra las reglas
        validation_result = self._validate_against_rules(text, rules, document_type)
        validation_result.legibility_score = legibility_score
        validation_result.text_length = len(text)
        validation_result.processing_time = time.time() - start_time
        
        return validation_result
    
    def _calculate_legibility_score(self, text: str, ocr_confidence: float) -> float:
        """
        Calcula un score de legibilidad basado en varios factores.
        
        Returns:
            float: Score de 0-100
        """
        weights = self.config.get("legibility_weights", {})
        
        # Factor 1: Densidad de texto (0-100)
        min_text = self.config.get("min_text_length", 50)
        ideal_text = 400  # Reducido de 500 para ser más tolerante
        text_len = len(text)
        
        if text_len < min_text:
            text_density = (text_len / min_text) * 50  # Aumentado de 40 a 50
        else:
            # Más generoso con la densidad
            text_density = min(100, 50 + (text_len / ideal_text) * 50)
        
        # Factor 2: Confianza OCR (0-100)
        # Si el texto es largo, dar más peso a la densidad que a la confianza
        if text_len >= 200:
            ocr_score = max(ocr_confidence, 60)  # Confianza mínima de 60 si hay buen texto
        else:
            ocr_score = ocr_confidence
        
        # Factor 3: Completitud (detectar si el texto parece truncado/incompleto)
        completeness = 100
        if text_len < min_text:
            completeness = 40  # Aumentado de 30
        elif text.count('\n') < 2:  # Muy pocas líneas
            completeness = 70  # Aumentado de 60
        
        # Calcular score ponderado
        score = (
            text_density * weights.get("text_density", 0.4) +
            ocr_score * weights.get("confidence", 0.4) +
            completeness * weights.get("completeness", 0.2)
        )
        
        return min(100, max(0, score))
    
    def _validate_against_rules(
        self, 
        text: str, 
        rules: Dict[str, Any],
        document_type: str
    ) -> ValidationResult:
        """Valida el texto extraído contra las reglas del tipo de documento."""
        
        text_upper = text.upper()
        flags_detected: List[DetectedField] = []
        masked_fields: Dict[str, str] = {}
        
        # 1. Verificar señales de exclusión (documentos inválidos)
        exclusion_signals = rules.get("exclusion_signals", {})
        for signal, message in exclusion_signals.items():
            if signal.upper() in text_upper:
                return ValidationResult(
                    status=ValidationStatus.REJECTED_EXCLUSION,
                    legibility_score=0,
                    match_score=0,
                    document_type=document_type,
                    user_message={
                        "title": "❌ Documento no válido",
                        "subtitle": message
                    },
                    tips=rules.get("tips", []),
                    next_actions=["retry"]
                )
        
        # 2. Buscar señales principales
        signals = rules.get("signals", {})
        important_signals = rules.get("important_signals", [])
        required_min = rules.get("required_min", 2)
        
        total_signals_found = 0
        important_found = 0
        
        for signal_group, signal_list in signals.items():
            if isinstance(signal_list, list):
                for signal in signal_list:
                    if signal.upper() in text_upper:
                        is_important = signal.upper() in [s.upper() for s in important_signals]
                        flags_detected.append(DetectedField(
                            field_name=signal,
                            detected=True,
                            confidence=80 if is_important else 60
                        ))
                        total_signals_found += 1
                        if is_important:
                            important_found += 1
        
        # 3. Verificar campos adicionales con regex
        additional_checks = rules.get("additional_checks", [])
        detected_checks: set = set()
        for check in additional_checks:
            pattern = self.compiled_patterns.get(check)
            if pattern:
                match = pattern.search(text)
                if match:
                    # Enmascarar valor
                    value = match.group()
                    masked_value = self._mask_value(check, value)
                    masked_fields[check] = masked_value
                    detected_checks.add(check)
                    flags_detected.append(DetectedField(
                        field_name=check.upper(),
                        detected=True,
                        value=masked_value,
                        confidence=90
                    ))
                else:
                    flags_detected.append(DetectedField(
                        field_name=check.upper(),
                        detected=False,
                        confidence=0
                    ))
        
        # 4. Verificaciones especiales
        # Teléfono requerido para cartas de recomendación
        if rules.get("phone_required"):
            phone_pattern = self.compiled_patterns.get("telefono_mx")
            if phone_pattern and not phone_pattern.search(text):
                flags_detected.append(DetectedField(
                    field_name="TELÉFONO",
                    detected=False,
                    confidence=0
                ))
        
        # Contacto requerido para CV
        if rules.get("contact_required"):
            email_found = self.compiled_patterns.get("email").search(text)
            phone_found = self.compiled_patterns.get("telefono_mx").search(text)
            if not email_found and not phone_found:
                flags_detected.append(DetectedField(
                    field_name="CONTACTO",
                    detected=False,
                    confidence=0
                ))
        
        # 5. Calcular match score
        match_score = self._calculate_match_score(
            total_signals_found, 
            required_min, 
            important_found,
            flags_detected
        )
        
        # 6. Determinar estado
        min_approved = self.config.get("min_match_score_approved", 70)
        min_warning = self.config.get("min_match_score_warning", 40)
        
        if match_score >= min_approved:
            status = ValidationStatus.APPROVED
            user_message = USER_MESSAGES.get("approved", {})
            next_actions = ["continue"]
        elif match_score >= min_warning:
            status = ValidationStatus.WARNING
            user_message = USER_MESSAGES.get("warning", {})
            next_actions = ["continue", "retry", "force_upload"] if self.config.get("allow_force_upload") else ["continue", "retry"]
        else:
            status = ValidationStatus.REJECTED_WRONG_TYPE
            user_message = {
                "title": "❌ Documento incorrecto",
                "subtitle": f"Este archivo no parece ser: {rules.get('label', document_type)}"
            }
            # Intentar detectar qué tipo de documento podría ser
            probable_type = self._detect_probable_type(text_upper)
            next_actions = ["retry", "force_upload"] if self.config.get("allow_force_upload") else ["retry"]

        # Aprobación directa por señal definitiva:
        # Si la regla define "approve_if_detected" y se detectó alguno de esos
        # campos (p.ej. el número de cédula profesional), el documento se
        # considera correcto aunque no haya alcanzado el umbral por señales de
        # texto. Útil para cédulas electrónicas que muestran solo el número.
        approve_if_detected = rules.get("approve_if_detected", [])
        if status != ValidationStatus.APPROVED and any(c in detected_checks for c in approve_if_detected):
            status = ValidationStatus.APPROVED
            match_score = max(match_score, min_approved)
            user_message = USER_MESSAGES.get("approved", {})
            next_actions = ["continue"]

        return ValidationResult(
            status=status,
            legibility_score=0,  # Se llena después
            match_score=match_score,
            document_type=document_type,
            probable_document_type=self._detect_probable_type(text_upper) if status == ValidationStatus.REJECTED_WRONG_TYPE else None,
            flags_detected=flags_detected,
            masked_fields=masked_fields,
            user_message=user_message,
            tips=rules.get("tips", []),
            next_actions=next_actions
        )
    
    def _calculate_match_score(
        self,
        signals_found: int,
        required_min: int,
        important_found: int,
        flags: List[DetectedField]
    ) -> float:
        """Calcula el score de coincidencia con el tipo de documento."""
        
        if signals_found == 0:
            return 0
        
        # Base: porcentaje de señales encontradas vs requeridas
        base_score = min(100, (signals_found / required_min) * 70)
        
        # Bonus por señales importantes
        important_bonus = important_found * 10
        
        # Bonus por campos adicionales detectados
        additional_detected = sum(1 for f in flags if f.detected and f.field_name.lower() in REGEX_PATTERNS)
        additional_bonus = additional_detected * 5
        
        # Penalización por campos requeridos no encontrados
        missing_penalty = sum(10 for f in flags if not f.detected and f.field_name in ["TELÉFONO", "CONTACTO"])
        
        total = base_score + important_bonus + additional_bonus - missing_penalty
        return min(100, max(0, total))
    
    def _detect_probable_type(self, text_upper: str) -> Optional[str]:
        """Intenta detectar qué tipo de documento podría ser."""
        
        best_match = None
        best_score = 0
        
        for doc_type, rules in DOCUMENT_VALIDATION_RULES.items():
            signals = rules.get("signals", {})
            score = 0
            
            for signal_group, signal_list in signals.items():
                if isinstance(signal_list, list):
                    for signal in signal_list:
                        if signal.upper() in text_upper:
                            score += 1
            
            if score > best_score:
                best_score = score
                best_match = doc_type
        
        return best_match if best_score >= 2 else None
    
    def _mask_value(self, field_type: str, value: str) -> str:
        """Enmascara un valor por privacidad."""
        
        if field_type == "curp" and len(value) == 18:
            return value[:4] + "**********" + value[-4:]
        
        elif field_type == "rfc" and len(value) >= 12:
            return value[:4] + "******" + value[-2:]
        
        elif field_type == "clabe" and len(value) == 18:
            return "**************" + value[-4:]
        
        elif field_type == "telefono_mx":
            clean = re.sub(r'\D', '', value)
            if len(clean) >= 10:
                return "********" + clean[-2:]
            return "******"
        
        elif field_type == "nss" and len(value) >= 11:
            return "*******" + value[-4:]
        
        elif field_type == "cedula_num":
            return "****" + value[-4:] if len(value) >= 7 else "****"
        
        elif field_type == "email":
            parts = value.split("@")
            if len(parts) == 2:
                name = parts[0]
                masked_name = name[0] + "***" + name[-1] if len(name) > 2 else "***"
                return masked_name + "@" + parts[1]
        
        return "***" + value[-3:] if len(value) > 3 else "***"
