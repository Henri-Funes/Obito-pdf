"""
Motor Principal (Orquestador)
Decide qué conversor usar según el archivo y formato deseado
"""

from pathlib import Path
from typing import Tuple, Optional, Union, List
import logging

from .utils import FileValidator, PathHelper
from .converters import OfficeConverter, ImageConverter, PDFConverter

logger = logging.getLogger(__name__)


class ConverterEngine:
    """
    Motor híbrido que orquesta todas las conversiones
    """

    def __init__(self, project_root: Optional[Path] = None):
        """
        Args:
            project_root: Ruta raíz del proyecto (si no se proporciona, se calcula automáticamente)
        """
        # Rutas base
        if project_root is None:
            self.project_root = Path(__file__).parent.parent.absolute()
        else:
            self.project_root = Path(project_root)

        self.soffice_bin = (
            self.project_root
            / "bin"
            / "LibreOffice"
            / "App"
            / "libreoffice"
            / "program"
            / "soffice.exe"
        )
        self.poppler_bin = (
            self.project_root / "bin" / "poppler" / "Library" / "bin"
        )  # Para pdf2image
        self.output_dir = self._resolve_output_dir()

        # Asegurar que existe el directorio de salida
        PathHelper.ensure_dir(self.output_dir)

        # Inicializar conversores
        self.office = OfficeConverter(self.soffice_bin, self.output_dir)
        self.image = ImageConverter(self.output_dir)
        self.pdf = PDFConverter(
            self.output_dir, self.poppler_bin if self.poppler_bin.exists() else None
        )

        logger.info("Motor de conversión inicializado")

    def _resolve_output_dir(self) -> Path:
        """Determina la carpeta de salida principal."""
        downloads = Path.home() / "Downloads"
        try:
            PathHelper.ensure_dir(downloads)
            return downloads
        except Exception:
            fallback = self.project_root / "salida"
            PathHelper.ensure_dir(fallback)
            return fallback

    def check_engines(self) -> dict:
        """
        Verifica qué motores están disponibles

        Returns:
            dict con el estado de cada motor
        """
        return {
            "libreoffice": self.office.is_available(),
            "pdf2image": self.pdf.is_available(),
            "img2pdf": True,  # Siempre disponible si está instalado
            "pillow": True,  # Siempre disponible si está instalado
        }

    def convert_file(
        self, input_path: Union[str, Path], output_format: str
    ) -> Tuple[bool, str, Optional[Union[Path, List[Path]]]]:
        """
        MÉTODO PRINCIPAL: Convierte cualquier archivo al formato deseado

        Args:
            input_path: Archivo a convertir
            output_format: Formato de salida ('pdf', 'docx', 'xlsx', 'jpg', 'png', etc.)

        Returns:
            (success, message, output_path_or_paths)
        """
        # Validar archivo
        input_path = Path(input_path)
        is_valid, error = FileValidator.validate_file(input_path)
        if not is_valid:
            return False, error, None

        # Detectar tipo de archivo
        file_type = FileValidator.get_file_type(input_path)
        if file_type is None:
            return False, f"Formato no soportado: {input_path.suffix}", None

        # Normalizar formato de salida
        output_format = output_format.lower().replace(".", "")

        logger.info(f"Convirtiendo {file_type} → {output_format}: {input_path.name}")

        # --- RUTAS DE CONVERSIÓN ---

        # 1. OFFICE → PDF
        if file_type in ["word", "excel", "powerpoint"] and output_format == "pdf":
            return self._handle_result(self.office.convert_to_pdf(input_path))

        # 2. OFFICE → OFFICE (Word ↔ Excel, etc.)
        if file_type in ["word", "excel", "powerpoint"]:
            if output_format in ["docx", "doc", "odt"]:
                return self._handle_result(
                    self._office_convert(input_path, output_format)
                )
            elif output_format in ["xlsx", "xls", "ods"]:
                return self._handle_result(
                    self._office_convert(input_path, output_format)
                )
            elif output_format in ["pptx", "ppt", "odp"]:
                return self._handle_result(
                    self._office_convert(input_path, output_format)
                )

        # 3. OFFICE → IMAGEN (vía PDF intermedio)
        if file_type in ["word", "excel", "powerpoint"] and output_format in [
            "jpg",
            "jpeg",
            "png",
        ]:
            return self._office_to_image(input_path, output_format)

        # 4. IMAGEN → PDF
        if file_type == "image" and output_format == "pdf":
            return self._handle_result(self.image.image_to_pdf(input_path))

        # 5. IMAGEN → IMAGEN (cambio de formato)
        if file_type == "image" and output_format in [
            "jpg",
            "jpeg",
            "png",
            "bmp",
            "gif",
            "tiff",
        ]:
            return self._handle_result(
                self.image.convert_image_format(input_path, output_format)
            )

        # 6. PDF → IMAGEN
        if file_type == "pdf" and output_format in ["jpg", "jpeg", "png"]:
            success, error, paths = self.pdf.pdf_to_images(input_path, output_format)
            if success:
                return True, f"✅ PDF convertido a {len(paths)} imágenes", paths
            else:
                return False, f"❌ {error}", None

        # 7. PDF → OFFICE (vía LibreOffice)
        if file_type == "pdf" and output_format in ["docx", "doc", "xlsx", "xls"]:
            return self._handle_result(self._office_convert(input_path, output_format))

        # Si llegamos aquí, la conversión no está soportada
        return False, f"❌ Conversión no soportada: {file_type} → {output_format}", None

    def _office_convert(
        self, input_path: Path, output_format: str
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Helper para conversiones Office usando el método correspondiente"""
        converter_map = {
            "pdf": self.office.convert_to_pdf,
            "docx": self.office.convert_to_docx,
            "doc": self.office.convert_to_doc,
            "xlsx": self.office.convert_to_xlsx,
            "xls": self.office.convert_to_xls,
            "pptx": self.office.convert_to_pptx,
            "odt": self.office.convert_to_odt,
            "ods": self.office.convert_to_ods,
        }

        converter = converter_map.get(output_format)
        if converter:
            return converter(input_path)
        else:
            return False, f"Formato Office no soportado: {output_format}", None

    def _office_to_image(
        self, input_path: Path, output_format: str
    ) -> Tuple[bool, str, Optional[List[Path]]]:
        """
        Convierte Office → Imagen usando conversión en dos pasos:
        1. Office → PDF (LibreOffice)
        2. PDF → Imagen (pdf2image)
        """
        # Paso 1: Convertir a PDF
        logger.info("Paso 1: Convirtiendo a PDF temporal...")
        success, error, pdf_path = self.office.convert_to_pdf(input_path)

        if not success:
            return False, f"❌ Error en conversión a PDF: {error}", None

        # Paso 2: Convertir PDF a imagen
        logger.info("Paso 2: Convirtiendo PDF a imágenes...")
        success, error, image_paths = self.pdf.pdf_to_images(pdf_path, output_format)

        if success:
            return True, f"✅ Convertido a {len(image_paths)} imagen(es)", image_paths
        else:
            return False, f"❌ Error en conversión a imagen: {error}", None

    def _handle_result(
        self, result: Tuple[bool, Optional[str], Optional[Path]]
    ) -> Tuple[bool, str, Optional[Path]]:
        """
        Formatea el resultado de los conversores para una salida consistente
        """
        success, error, output_path = result

        if success:
            return True, f"✅ Conversión exitosa: {output_path.name}", output_path
        else:
            return False, f"❌ Error: {error}", None

    def batch_convert(
        self, input_files: List[Union[str, Path]], output_format: str
    ) -> dict:
        """
        Convierte múltiples archivos al mismo formato

        Returns:
            dict con resultados detallados
        """
        results = {"exitosos": [], "fallidos": [], "total": len(input_files)}

        for file_path in input_files:
            success, message, output = self.convert_file(file_path, output_format)

            if success:
                results["exitosos"].append(
                    {
                        "input": str(file_path),
                        "output": str(output) if output else None,
                        "message": message,
                    }
                )
            else:
                results["fallidos"].append({"input": str(file_path), "error": message})

        return results


# --- ZONA DE PRUEBAS ---
if __name__ == "__main__":
    import sys

    motor = ConverterEngine()

    print("=" * 60)
    print("🔧 MOTOR DE CONVERSIÓN - MODO DE PRUEBA")
    print("=" * 60)

    # Verificar motores disponibles
    engines = motor.check_engines()
    print("\n📊 Estado de los motores:")
    for engine, available in engines.items():
        status = "✅ Disponible" if available else "❌ No disponible"
        print(f"  {engine}: {status}")

    print("\n" + "=" * 60)
    print("💡 EJEMPLOS DE USO:")
    print("=" * 60)
    print("\nPrueba estas conversiones colocando archivos en la raíz:")
    print("  • archivo.docx → motor.convert_file('archivo.docx', 'pdf')")
    print("  • tabla.xlsx → motor.convert_file('tabla.xlsx', 'pdf')")
    print("  • foto.jpg → motor.convert_file('foto.jpg', 'pdf')")
    print("  • documento.pdf → motor.convert_file('documento.pdf', 'jpg')")
    print("  • archivo.docx → motor.convert_file('archivo.docx', 'jpg')")

    # Si hay un archivo de prueba, convertirlo
    test_files = [
        motor.project_root / "test.docx",
        motor.project_root / "test.xlsx",
        motor.project_root / "test.jpg",
        motor.project_root / "test.pdf",
    ]

    for test_file in test_files:
        if test_file.exists():
            print(f"\n🧪 Archivo de prueba encontrado: {test_file.name}")
            print("Convirtiendo a PDF...")
            success, msg, output = motor.convert_file(test_file, "pdf")
            print(msg)
            break
    else:
        print(
            "\n📝 Tip: Coloca un archivo 'test.docx', 'test.jpg', etc. en la raíz para probar"
        )
