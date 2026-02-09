"""
Conversor para documentos de Office (Word, Excel, PowerPoint)
Usa LibreOffice en modo headless
"""

import subprocess
import sys
from pathlib import Path
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class OfficeConverter:
    """Maneja todas las conversiones relacionadas con documentos de Office"""

    def __init__(self, soffice_path: Path, output_dir: Path):
        """
        Args:
            soffice_path: Ruta al ejecutable soffice.exe
            output_dir: Directorio donde guardar las conversiones
        """
        self.soffice_path = soffice_path
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def is_available(self) -> bool:
        """Verifica si LibreOffice está disponible"""
        return self.soffice_path.exists()

    def convert_to_pdf(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Convierte un documento Office a PDF

        Returns:
            (success, error_message, output_path)
        """
        return self._convert(input_path, "pdf")

    def convert_to_docx(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato Word (.docx)"""
        return self._convert(input_path, "docx")

    def convert_to_doc(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato Word antiguo (.doc)"""
        return self._convert(input_path, "doc")

    def convert_to_xlsx(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato Excel (.xlsx)"""
        return self._convert(input_path, "xlsx")

    def convert_to_xls(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato Excel antiguo (.xls)"""
        return self._convert(input_path, "xls")

    def convert_to_pptx(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato PowerPoint (.pptx)"""
        return self._convert(input_path, "pptx")

    def convert_to_odt(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato OpenDocument Text (.odt)"""
        return self._convert(input_path, "odt")

    def convert_to_ods(
        self, input_path: Path
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """Convierte a formato OpenDocument Spreadsheet (.ods)"""
        return self._convert(input_path, "ods")

    def _convert(
        self, input_path: Path, output_format: str
    ) -> Tuple[bool, Optional[str], Optional[Path]]:
        """
        Método privado que ejecuta la conversión con LibreOffice

        Args:
            input_path: Archivo a convertir
            output_format: Formato de salida (pdf, docx, xlsx, etc.)

        Returns:
            (success, error_message, output_path)
        """
        if not self.is_available():
            return False, "LibreOffice no está disponible", None

        try:
            # Comando para LibreOffice
            cmd = [
                str(self.soffice_path),
                "--headless",
                "--convert-to",
                output_format,
                "--outdir",
                str(self.output_dir),
                str(input_path),
            ]

            # En Windows, ocultar la ventana de consola
            creation_flags = 0
            if sys.platform == "win32":
                creation_flags = subprocess.CREATE_NO_WINDOW

            logger.info(f"Ejecutando: {' '.join(cmd)}")

            # Ejecutar conversión
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                creationflags=creation_flags,
                timeout=60,  # Timeout de 60 segundos
            )

            stdout_msg = (result.stdout or "").strip()
            stderr_msg = (result.stderr or "").strip()

            if result.returncode == 0:
                # Calcular ruta del archivo generado (nombre estándar)
                expected = self.output_dir / f"{input_path.stem}.{output_format}"

                if expected.exists():
                    logger.info(f"Conversión exitosa: {expected.name}")
                    return True, None, expected

                # Algunos filtros pueden generar nombres alternos; buscamos el más reciente
                candidates = sorted(
                    self.output_dir.glob(f"{input_path.stem}*.{output_format}"),
                    key=lambda p: p.stat().st_mtime,
                    reverse=True,
                )
                if candidates:
                    logger.info(
                        "Conversión exitosa (nombre alterno): %s", candidates[0].name
                    )
                    return True, None, candidates[0]

                detail_parts = ["LibreOffice no generó el archivo de salida."]
                if stdout_msg:
                    detail_parts.append(f"stdout: {stdout_msg}")
                if stderr_msg:
                    detail_parts.append(f"stderr: {stderr_msg}")
                detail = " | ".join(detail_parts)
                logger.error(detail)
                return False, detail, None

            error_msg = stderr_msg or stdout_msg or "Error desconocido"
            logger.error(f"Error en conversión: {error_msg}")
            return False, error_msg, None

        except subprocess.TimeoutExpired:
            return False, "La conversión excedió el tiempo límite (60s)", None
        except Exception as e:
            logger.error(f"Excepción en conversión: {str(e)}")
            return False, f"Error inesperado: {str(e)}", None

    def batch_convert(self, input_paths: list, output_format: str) -> dict:
        """
        Convierte múltiples archivos al mismo formato

        Returns:
            dict con resultados: {'exitosos': [...], 'fallidos': [...]}
        """
        results = {"exitosos": [], "fallidos": []}

        for path in input_paths:
            success, error, output = self._convert(Path(path), output_format)

            if success:
                results["exitosos"].append({"input": str(path), "output": str(output)})
            else:
                results["fallidos"].append({"input": str(path), "error": error})

        return results
