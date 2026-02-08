"""
Utilidades generales para validación y manejo de archivos
"""
from pathlib import Path
from typing import Tuple, Optional
import logging

# Configuración de logging (opcional, pero útil)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FileValidator:
    """Validador de archivos y extensiones"""
    
    # Definición de formatos soportados
    OFFICE_FORMATS = {
        'word': ['.docx', '.doc', '.odt'],
        'excel': ['.xlsx', '.xls', '.ods'],
        'powerpoint': ['.pptx', '.ppt', '.odp']
    }
    
    IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif']
    PDF_FORMAT = ['.pdf']
    
    @classmethod
    def get_all_office_extensions(cls) -> list:
        """Retorna todas las extensiones de Office soportadas"""
        all_extensions = []
        for extensions in cls.OFFICE_FORMATS.values():
            all_extensions.extend(extensions)
        return all_extensions
    
    @classmethod
    def validate_file(cls, file_path: str) -> Tuple[bool, Optional[str]]:
        """
        Valida si un archivo existe y es accesible
        
        Returns:
            (True, None) si es válido
            (False, mensaje_error) si hay problema
        """
        path = Path(file_path)
        
        if not path.exists():
            return False, f"Archivo no encontrado: {path.name}"
        
        if not path.is_file():
            return False, f"La ruta no es un archivo válido: {path.name}"
        
        if path.stat().st_size == 0:
            return False, f"El archivo está vacío: {path.name}"
        
        return True, None
    
    @classmethod
    def get_file_type(cls, file_path: str) -> Optional[str]:
        """
        Identifica el tipo de archivo
        
        Returns:
            'word', 'excel', 'powerpoint', 'image', 'pdf' o None
        """
        ext = Path(file_path).suffix.lower()
        
        for doc_type, extensions in cls.OFFICE_FORMATS.items():
            if ext in extensions:
                return doc_type
        
        if ext in cls.IMAGE_FORMATS:
            return 'image'
        
        if ext in cls.PDF_FORMAT:
            return 'pdf'
        
        return None
    
    @classmethod
    def is_supported_format(cls, file_path: str) -> bool:
        """Verifica si el formato del archivo es soportado"""
        return cls.get_file_type(file_path) is not None


class PathHelper:
    """Helper para manejo de rutas"""
    
    @staticmethod
    def ensure_dir(directory: Path) -> None:
        """Crea un directorio si no existe"""
        directory.mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def generate_output_path(input_path: Path, output_dir: Path, new_extension: str) -> Path:
        """
        Genera la ruta de salida para un archivo convertido
        
        Args:
            input_path: Ruta del archivo original
            output_dir: Directorio de salida
            new_extension: Nueva extensión (ej: '.pdf', '.jpg')
        
        Returns:
            Path del archivo de salida
        """
        # Aseguramos que la extensión tenga el punto
        if not new_extension.startswith('.'):
            new_extension = f'.{new_extension}'
        
        output_filename = input_path.stem + new_extension
        return output_dir / output_filename
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Limpia un nombre de archivo de caracteres no permitidos"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename


def format_file_size(size_bytes: int) -> str:
    """Convierte bytes a formato legible (KB, MB, GB)"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def get_safe_path(path_str: str) -> Path:
    """Convierte string a Path de forma segura"""
    try:
        return Path(path_str).resolve()
    except Exception as e:
        logger.error(f"Error al procesar ruta: {e}")
        raise ValueError(f"Ruta inválida: {path_str}")