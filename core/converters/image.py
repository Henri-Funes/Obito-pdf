"""
Conversor para imágenes (JPG, PNG, etc.)
Maneja conversiones de imágenes a PDF y viceversa
"""
import img2pdf
from pathlib import Path
from typing import Tuple, Optional
from PIL import Image
import logging

logger = logging.getLogger(__name__)


class ImageConverter:
    """Maneja conversiones relacionadas con imágenes"""
    
    def __init__(self, output_dir: Path):
        """
        Args:
            output_dir: Directorio donde guardar las conversiones
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def image_to_pdf(self, input_path: Path) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Convierte una imagen (JPG, PNG, etc.) a PDF
        
        Returns:
            (success, error_message, output_path)
        """
        try:
            output_path = self.output_dir / f"{input_path.stem}.pdf"
            
            # Convertir usando img2pdf
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(str(input_path)))
            
            logger.info(f"Imagen convertida a PDF: {output_path.name}")
            return True, None, output_path
        
        except Exception as e:
            logger.error(f"Error convirtiendo imagen a PDF: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    def convert_image_format(self, input_path: Path, output_format: str) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Convierte una imagen a otro formato (JPG, PNG, BMP, etc.)
        
        Args:
            input_path: Imagen de entrada
            output_format: Formato de salida ('jpg', 'png', 'bmp', etc.)
        
        Returns:
            (success, error_message, output_path)
        """
        try:
            # Normalizar formato
            output_format = output_format.lower().replace('.', '')
            
            # Mapeo de formatos especiales
            if output_format == 'jpg':
                output_format = 'jpeg'
            
            output_path = self.output_dir / f"{input_path.stem}.{output_format}"
            
            # Abrir y convertir imagen
            with Image.open(input_path) as img:
                # Si convertimos a JPG y la imagen tiene transparencia (RGBA)
                # necesitamos convertir a RGB
                if output_format == 'jpeg' and img.mode in ('RGBA', 'LA', 'P'):
                    # Crear fondo blanco
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = rgb_img
                
                # Guardar en nuevo formato
                img.save(output_path, format=output_format.upper())
            
            logger.info(f"Imagen convertida: {input_path.name} → {output_path.name}")
            return True, None, output_path
        
        except Exception as e:
            logger.error(f"Error convirtiendo formato de imagen: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    def images_to_pdf(self, input_paths: list) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Combina múltiples imágenes en un solo PDF
        
        Args:
            input_paths: Lista de rutas de imágenes
        
        Returns:
            (success, error_message, output_path)
        """
        try:
            if not input_paths:
                return False, "No se proporcionaron imágenes", None
            
            # Nombre del PDF combinado
            output_path = self.output_dir / "imagenes_combinadas.pdf"
            
            # Convertir lista a strings
            image_paths = [str(p) for p in input_paths]
            
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(image_paths))
            
            logger.info(f"PDF creado con {len(input_paths)} imágenes: {output_path.name}")
            return True, None, output_path
        
        except Exception as e:
            logger.error(f"Error combinando imágenes: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    def resize_image(self, input_path: Path, width: int = None, height: int = None, 
                    keep_aspect: bool = True) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Redimensiona una imagen
        
        Args:
            input_path: Imagen a redimensionar
            width: Ancho deseado (None para calcular automáticamente)
            height: Alto deseado (None para calcular automáticamente)
            keep_aspect: Mantener proporciones
        
        Returns:
            (success, error_message, output_path)
        """
        try:
            output_path = self.output_dir / f"{input_path.stem}_resized{input_path.suffix}"
            
            with Image.open(input_path) as img:
                if keep_aspect:
                    # Mantener proporciones
                    img.thumbnail((width or img.width, height or img.height), Image.Resampling.LANCZOS)
                else:
                    # Forzar dimensiones exactas
                    img = img.resize((width, height), Image.Resampling.LANCZOS)
                
                img.save(output_path)
            
            logger.info(f"Imagen redimensionada: {output_path.name}")
            return True, None, output_path
        
        except Exception as e:
            logger.error(f"Error redimensionando imagen: {str(e)}")
            return False, f"Error: {str(e)}", None