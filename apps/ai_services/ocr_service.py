"""
Servicio de OCR mejorado para extracción de texto de PDFs escaneados.
Usa pdfplumber como primera opción (mejor que PyPDF2) y pytesseract + pdf2image como fallback
para PDFs que son imágenes escaneadas.
"""
import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class EnhancedTextExtractor:
    """
    Extractor de texto mejorado con múltiples capas de fallback:
    1. pdfplumber (mejor extracción de texto que PyPDF2)
    2. PyPDF2 (fallback básico)
    3. pytesseract + pdf2image (OCR para PDFs escaneados)
    """

    @staticmethod
    def extract_from_pdf(file_path: str) -> str:
        """
        Extrae texto de un PDF usando múltiples métodos.
        Retorna el texto con mayor contenido.
        """
        results = {}

        # Método 1: pdfplumber (mejor para PDFs con texto)
        try:
            import pdfplumber
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            text = text.strip()
            if text and len(text) > 50:
                results['pdfplumber'] = text
                logger.info(f"pdfplumber extrajo {len(text)} caracteres")
        except Exception as e:
            logger.warning(f"pdfplumber falló: {e}")

        # Método 2: PyPDF2 (fallback)
        try:
            import PyPDF2
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            text = text.strip()
            if text and len(text) > 50:
                results['pypdf2'] = text
                logger.info(f"PyPDF2 extrajo {len(text)} caracteres")
        except Exception as e:
            logger.warning(f"PyPDF2 falló: {e}")

        # Si tenemos resultado de texto digital, usar el mejor
        if results:
            best = max(results.values(), key=len)
            logger.info(f"Mejor extracción: {len(best)} caracteres (método: {[k for k,v in results.items() if v == best][0]})")
            return best

        # Método 3: OCR con pytesseract (para PDFs escaneados)
        try:
            from pdf2image import convert_from_path
            import pytesseract

            logger.info("Intentando OCR con pytesseract...")
            
            # Configurar ruta de poppler en Windows si existe
            poppler_path = None
            if os.name == 'nt':
                possible_paths = [
                    r'C:\Program Files\poppler\bin',
                    r'C:\poppler\bin',
                    r'C:\Program Files (x86)\poppler\bin',
                ]
                for pp in possible_paths:
                    if os.path.exists(pp):
                        poppler_path = pp
                        break

            convert_kwargs = {'dpi': 300}
            if poppler_path:
                convert_kwargs['poppler_path'] = poppler_path

            images = convert_from_path(file_path, **convert_kwargs)
            
            text = ""
            for i, image in enumerate(images):
                page_text = pytesseract.image_to_string(image, lang='spa+eng')
                if page_text:
                    text += page_text + "\n"
                logger.info(f"OCR página {i+1}: {len(page_text)} caracteres")
            
            text = text.strip()
            if text:
                logger.info(f"OCR total: {len(text)} caracteres")
                return text

        except ImportError as e:
            logger.warning(f"Dependencias OCR no disponibles: {e}")
        except Exception as e:
            logger.warning(f"OCR falló: {e}")

        # Si nada funcionó, retornar vacío
        logger.error(f"No se pudo extraer texto de: {file_path}")
        return ""

    @staticmethod
    def extract_from_docx(file_path: str) -> str:
        """Extrae texto de un DOCX con soporte mejorado (tablas incluidas)."""
        try:
            import docx
            doc = docx.Document(file_path)
            
            parts = []
            
            # Extraer párrafos
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    parts.append(paragraph.text)
            
            # Extraer tablas (CVs frecuentemente usan tablas)
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        parts.append(row_text)
            
            return "\n".join(parts)
        except Exception as e:
            raise Exception(f"Error extrayendo texto del DOCX: {str(e)}")

    @classmethod
    def extract_text(cls, file_path: str) -> str:
        """Extrae texto de un archivo (PDF o DOCX)."""
        if file_path.lower().endswith('.pdf'):
            return cls.extract_from_pdf(file_path)
        elif file_path.lower().endswith('.docx'):
            return cls.extract_from_docx(file_path)
        else:
            raise Exception("Formato de archivo no soportado. Use PDF o DOCX")
