"""
Conversor para archivos PDF
Maneja conversiones desde PDF a imágenes y otros formatos
"""
from pathlib import Path
from typing import Tuple, Optional, List
import logging

# Importación condicional de pdf2image
try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    logging.warning("pdf2image no disponible. Instala: pip install pdf2image")

logger = logging.getLogger(__name__)


class PDFConverter:
    """Maneja conversiones desde archivos PDF"""
    
    def __init__(self, output_dir: Path, poppler_path: Optional[Path] = None):
        """
        Args:
            output_dir: Directorio donde guardar las conversiones
            poppler_path: Ruta a poppler (necesario en Windows)
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.poppler_path = poppler_path
    
    def is_available(self) -> bool:
        """Verifica si pdf2image está disponible"""
        return PDF2IMAGE_AVAILABLE
    
    def pdf_to_images(self, input_path: Path, output_format: str = 'jpg', 
                     dpi: int = 200) -> Tuple[bool, Optional[str], Optional[List[Path]]]:
        """
        Convierte un PDF a imágenes (una por página)
        
        Args:
            input_path: PDF a convertir
            output_format: Formato de salida ('jpg', 'png')
            dpi: Resolución de las imágenes (default: 200)
        
        Returns:
            (success, error_message, list_of_output_paths)
        """
        if not self.is_available():
            return False, "pdf2image no está instalado", None
        
        try:
            # Normalizar formato
            fmt = output_format.lower().replace('.', '')
            if fmt == 'jpg':
                fmt = 'jpeg'
            
            # Configurar poppler si está disponible
            poppler_bin = str(self.poppler_path) if self.poppler_path else None
            
            # Convertir PDF a imágenes
            logger.info(f"Convirtiendo PDF a imágenes (DPI: {dpi})...")
            images = convert_from_path(
                str(input_path),
                dpi=dpi,
                fmt=fmt,
                poppler_path=poppler_bin
            )
            
            # Guardar cada página como imagen
            output_paths = []
            for i, image in enumerate(images, start=1):
                output_name = f"{input_path.stem}_pagina_{i}.{output_format}"
                output_path = self.output_dir / output_name
                
                # Guardar imagen
                image.save(output_path, fmt.upper())
                output_paths.append(output_path)
                logger.info(f"Guardada página {i}: {output_name}")
            
            logger.info(f"PDF convertido a {len(output_paths)} imágenes")
            return True, None, output_paths
        
        except Exception as e:
            logger.error(f"Error convirtiendo PDF a imágenes: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    def pdf_first_page_to_image(self, input_path: Path, output_format: str = 'jpg',
                                dpi: int = 200) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Convierte solo la primera página del PDF a imagen
        
        Args:
            input_path: PDF a convertir
            output_format: Formato de salida ('jpg', 'png')
            dpi: Resolución de la imagen
        
        Returns:
            (success, error_message, output_path)
        """
        if not self.is_available():
            return False, "pdf2image no está instalado", None
        
        try:
            fmt = output_format.lower().replace('.', '')
            if fmt == 'jpg':
                fmt = 'jpeg'
            
            poppler_bin = str(self.poppler_path) if self.poppler_path else None
            
            # Convertir solo primera página
            images = convert_from_path(
                str(input_path),
                dpi=dpi,
                fmt=fmt,
                first_page=1,
                last_page=1,
                poppler_path=poppler_bin
            )
            
            if images:
                output_path = self.output_dir / f"{input_path.stem}.{output_format}"
                images[0].save(output_path, fmt.upper())
                logger.info(f"Primera página convertida: {output_path.name}")
                return True, None, output_path
            else:
                return False, "No se pudo extraer la primera página", None
        
        except Exception as e:
            logger.error(f"Error convirtiendo primera página: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    def get_pdf_page_count(self, input_path: Path) -> Tuple[bool, Optional[str], Optional[int]]:
        """
        Obtiene el número de páginas de un PDF
        
        Returns:
            (success, error_message, page_count)
        """
        try:
            from PyPDF2 import PdfReader
            
            reader = PdfReader(str(input_path))
            page_count = len(reader.pages)
            
            logger.info(f"PDF tiene {page_count} páginas")
            return True, None, page_count
        
        except ImportError:
            return False, "PyPDF2 no está instalado", None
        except Exception as e:
            logger.error(f"Error contando páginas: {str(e)}")
            return False, f"Error: {str(e)}", None