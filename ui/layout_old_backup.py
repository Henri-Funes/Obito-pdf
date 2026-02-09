"""
Layout principal de la aplicación
Orquesta todos los componentes y maneja la lógica de la UI
"""

import flet as ft
from pathlib import Path
import os
import subprocess
import sys

from .theme import Theme, ButtonStyles, SUPPORTED_FORMATS
from .utils import show_snackbar, create_card, ConversionHistory
from .components import (
    DragDropZone,
    ResultsPanel,
    FileListItem,
    CustomProgressBar,
    SettingsDialog,
)


class MainLayout:
    """Layout principal de Navaja Sutra Converter"""

    def __init__(self, page: ft.Page, engine):
        self.page = page
        self.engine = engine
        self.is_dark_mode = True
        self.theme = Theme.get_theme(self.is_dark_mode)
        self.history = ConversionHistory()

        # Configuración por defecto
        self.settings = {
            "dpi": 200,
            "pdf_all_pages": True,
            "auto_open_folder": False,
            "show_notifications": True,
        }

        # Estado
        self.files_queue = []
        self.current_output_format = "pdf"

        # FilePicker se inicializará después de construir el layout
        self.file_picker = None

        # Configurar página PRIMERO
        self.setup_page()

        # NO crear componentes personalizados todavía
        # self.create_components()

        # Construir layout directamente
        self.build_layout()

        # FilePicker DESHABILITADO - Solo usar drag & drop
        # self._init_file_picker()

    def setup_page(self):
        """Configura las propiedades de la página"""
        self.page.title = "Navaja Sutra Converter"
        self.page.theme_mode = (
            ft.ThemeMode.DARK if self.is_dark_mode else ft.ThemeMode.LIGHT
        )
        self.page.padding = 0
        self.page.bgcolor = self.theme["bg_primary"]

        # Configuración de ventana (Flet 0.80+)
        self.page.window.width = 1200
        self.page.window.height = 800
        self.page.window.min_width = 900
        self.page.window.min_height = 600

    def create_components(self):
        """Crea todos los componentes de la UI"""

        # --- HEADER ---
        self.title_text = ft.Text(
            "🔧 Navaja Sutra Converter",
            size=24,
            weight=ft.FontWeight.BOLD,
            color=self.theme["text_primary"],
        )

        # Switch de tema (control nativo, 100% compatible)
        self.theme_switch = ft.Row(
            [
                ft.Text("☀️", size=16),
                ft.Switch(
                    value=self.is_dark_mode,
                    on_change=self.toggle_theme,
                    active_color=self.theme["accent"],
                ),
                ft.Text("🌙", size=16),
            ],
            spacing=5,
            tight=True,
        )

        # Botón de configuración
        self.settings_btn = ft.IconButton(
            icon="settings",
            icon_color=self.theme["text_secondary"],
            tooltip="Configuración",
            on_click=self.show_settings_dialog,
        )

        # Estado de motores
        engines_status = self.engine.check_engines()
        self.engine_status_row = ft.Row(
            [
                self._create_status_chip("LibreOffice", engines_status["libreoffice"]),
                self._create_status_chip("pdf2image", engines_status["pdf2image"]),
            ],
            spacing=8,
        )

        # --- BARRA DE CONTROL ---
        self.format_dropdown = ft.Dropdown(
            label="Convertir a",
            width=150,
            value=self.current_output_format,
            options=[
                ft.dropdown.Option(fmt.upper()) for fmt in SUPPORTED_FORMATS["output"]
            ],
            bgcolor=self.theme["bg_secondary"],
            border_color=self.theme["border"],
            focused_border_color=self.theme["accent"],
        )
        self.format_dropdown.on_change = self.on_format_changed

        self.browse_btn = ft.ElevatedButton(
            "📁 Examinar",
            on_click=self.browse_files,
            **ButtonStyles.secondary(self.theme),
        )

        self.clear_btn = ft.OutlinedButton(
            "🗑️ Limpiar",
            on_click=self.clear_all,
            style=ft.ButtonStyle(
                color=self.theme["error"], side=ft.BorderSide(1, self.theme["error"])
            ),
        )

        # Botones de conversión rápida
        self.quick_btns = ft.Row(
            [
                ft.ElevatedButton(
                    "⚡ A PDF",
                    on_click=lambda _: self.quick_convert("pdf"),
                    bgcolor=self.theme["info"],
                    color=self.theme["text_primary"],
                ),
                ft.ElevatedButton(
                    "⚡ A JPG",
                    on_click=lambda _: self.quick_convert("jpg"),
                    bgcolor=self.theme["warning"],
                    color=self.theme["text_primary"],
                ),
                ft.ElevatedButton(
                    "⚡ A DOCX",
                    on_click=lambda _: self.quick_convert("docx"),
                    bgcolor=self.theme["success"],
                    color=self.theme["text_primary"],
                ),
            ],
            spacing=8,
        )

        # --- ZONA CENTRAL ---
        # Drag & Drop Zone
        self.drag_drop_zone = DragDropZone(
            theme=self.theme,
            on_files_dropped=self.handle_files,
            on_browse_click=self.browse_files,
        )

        # Lista de archivos en cola
        self.file_list_column = ft.Column(spacing=0, scroll=ft.ScrollMode.AUTO)

        self.file_list_container = ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "Archivos en cola:",
                        size=14,
                        weight=ft.FontWeight.W_500,
                        color=self.theme["text_secondary"],
                    ),
                    self.file_list_column,
                ],
                spacing=8,
            ),
            visible=False,
            padding=ft.padding.only(top=15),
        )

        # Botón de conversión
        self.convert_btn = ft.ElevatedButton(
            "🚀 INICIAR CONVERSIÓN",
            on_click=self.start_conversion,
            **ButtonStyles.success(self.theme),
            height=50,
            expand=True,
            visible=False,
        )

        # Panel de resultados
        self.results_panel = ResultsPanel(
            theme=self.theme,
            on_open_folder=self.open_output_folder,
            on_convert_another=self.reset_ui,
        )

        # Barra de progreso
        self.progress_bar = CustomProgressBar(self.theme)

    def build_layout(self):
        """Construye el layout completo"""

        # Header con controles
        header = ft.Container(
            content=ft.Row(
                [
                    ft.Row(
                        [
                            ft.Icon(
                                "settings_applications",
                                size=28,
                                color=self.theme["accent"],
                            ),
                            ft.Text(
                                "Navaja Sutra Converter",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color=self.theme["text_primary"],
                            ),
                        ],
                        spacing=10,
                    ),
                    ft.Container(expand=True),
                    ft.Row(
                        [
                            ft.Text("☀️", size=18),
                            ft.Switch(
                                value=self.is_dark_mode,
                                on_change=self.toggle_theme,
                                active_color=self.theme["accent"],
                            ),
                            ft.Text("🌙", size=18),
                        ],
                        spacing=5,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            bgcolor=self.theme["bg_secondary"],
            padding=20,
            border=ft.border.only(bottom=ft.BorderSide(2, self.theme["border"])),
        )

        # Barra de formato
        self.format_dropdown = ft.Dropdown(
            width=150,
            value="PDF",
            options=[
                ft.dropdown.Option("PDF"),
                ft.dropdown.Option("JPG"),
                ft.dropdown.Option("PNG"),
                ft.dropdown.Option("DOCX"),
            ],
            bgcolor=self.theme["bg_tertiary"],
            border_color=self.theme["border"],
            on_change=self.on_format_changed,
        )

        format_bar = ft.Container(
            content=ft.Row(
                [
                    ft.Text(
                        "Convertir a:",
                        size=14,
                        color=self.theme["text_secondary"],
                        weight=ft.FontWeight.BOLD,
                    ),
                    self.format_dropdown,
                    ft.Container(width=20),
                    ft.ElevatedButton(
                        "⚡ A PDF",
                        bgcolor=self.theme["info"],
                        color="#FFFFFF",
                        on_click=lambda _: self.quick_convert("pdf"),
                    ),
                    ft.ElevatedButton(
                        "⚡ A JPG",
                        bgcolor=self.theme["warning"],
                        color="#FFFFFF",
                        on_click=lambda _: self.quick_convert("jpg"),
                    ),
                    ft.ElevatedButton(
                        "⚡ A DOCX",
                        bgcolor=self.theme["success"],
                        color="#FFFFFF",
                        on_click=lambda _: self.quick_convert("docx"),
                    ),
                ],
                spacing=10,
            ),
            bgcolor=self.theme["bg_secondary"],
            padding=15,
            border_radius=12,
        )

        # Lista de archivos
        self.file_list = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, height=180)

        # Botón de conversión
        self.convert_button = ft.ElevatedButton(
            "🚀 INICIAR CONVERSIÓN",
            bgcolor=self.theme["success"],
            color="#FFFFFF",
            height=50,
            expand=True,
            visible=False,
            on_click=self.start_conversion,
        )

        # Columna izquierda - Zona de carga
        left_column = ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "📁 Zona de Carga",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=self.theme["text_primary"],
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Icon(
                                    "cloud_upload", size=80, color=self.theme["accent"]
                                ),
                                ft.Text(
                                    "Arrastra tus archivos aquí",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color=self.theme["text_primary"],
                                ),
                                ft.Text("o", size=14, color=self.theme["text_muted"]),
                                ft.ElevatedButton(
                                    "📂 Examinar Archivos",
                                    bgcolor=self.theme["accent"],
                                    color="#FFFFFF",
                                    height=45,
                                    on_click=self.browse_files,
                                ),
                                ft.Container(height=10),
                                ft.Container(
                                    content=ft.Text(
                                        "✓ Soporta: DOCX, XLSX, PPTX, JPG, PNG, PDF",
                                        size=12,
                                        color=self.theme["text_muted"],
                                        text_align=ft.TextAlign.CENTER,
                                    ),
                                    padding=10,
                                    bgcolor=self.theme["bg_tertiary"],
                                    border_radius=8,
                                ),
                            ],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                        bgcolor=self.theme["drag_zone_bg"],
                        border=ft.border.all(
                            3, self.theme["drag_zone_border"], ft.BorderStyle.DASHED
                        ),
                        border_radius=16,
                        padding=30,
                        height=350,
                    ),
                    ft.Container(height=10),
                    ft.Text(
                        "Archivos en cola:",
                        size=14,
                        weight=ft.FontWeight.BOLD,
                        color=self.theme["text_secondary"],
                        visible=False,
                    ),
                    self.file_list,
                    self.convert_button,
                ],
                spacing=15,
            ),
            expand=True,
            padding=20,
        )

        # Panel de resultados
        self.results_content = ft.Column(
            [
                ft.Icon("hourglass_empty", size=80, color=self.theme["text_muted"]),
                ft.Text(
                    "Esperando archivos...", size=18, color=self.theme["text_secondary"]
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        # Columna derecha - Resultados
        right_column = ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "✨ Resultados",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=self.theme["text_primary"],
                    ),
                    ft.Container(
                        content=self.results_content,
                        bgcolor=self.theme["bg_secondary"],
                        border=ft.border.all(2, self.theme["border"]),
                        border_radius=16,
                        padding=40,
                        height=350,
                    ),
                    ft.Container(height=10),
                    ft.ElevatedButton(
                        "📂 Abrir Carpeta de Salida",
                        bgcolor=self.theme["accent"],
                        color="#FFFFFF",
                        height=45,
                        expand=True,
                        on_click=lambda _: self.open_output_folder(),
                    ),
                ],
                spacing=15,
            ),
            expand=True,
            padding=20,
        )

        # Layout completo
        self.page.add(
            ft.Column(
                [
                    header,
                    ft.Container(
                        content=ft.Column(
                            [
                                format_bar,
                                ft.Row(
                                    [left_column, right_column], expand=True, spacing=0
                                ),
                            ],
                            spacing=20,
                        ),
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            )
        )

        # Actualizar página
        self.page.update()

    def _init_file_picker(self):
        """Inicializa el FilePicker después de que el layout esté construido"""
        # DESHABILITADO TEMPORALMENTE
        print("FilePicker deshabilitado - Usa drag & drop")
        return
        # try:
        #     self.file_picker = ft.FilePicker()
        #     self.file_picker.on_result = self.on_file_picker_result
        #     self.page.overlay.append(self.file_picker)
        #     self.page.update()
        #     print("FilePicker inicializado correctamente")
        # except Exception as e:
        #     print(f"Error al inicializar FilePicker: {e}")
        #     self.file_picker = None

    def _create_status_chip(self, name: str, is_available: bool) -> ft.Container:
        """Crea un chip de estado para los motores"""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(
                        "check_circle" if is_available else "cancel",
                        size=16,
                        color=(
                            self.theme["success"]
                            if is_available
                            else self.theme["error"]
                        ),
                    ),
                    ft.Text(name, size=12, color=self.theme["text_secondary"]),
                ],
                spacing=5,
                tight=True,
            ),
            bgcolor=self.theme["bg_tertiary"],
            border_radius=Theme.BORDER_RADIUS_SMALL,
            padding=ft.padding.symmetric(horizontal=10, vertical=5),
        )

    # --- EVENT HANDLERS ---

    def toggle_theme(self, e):
        """Cambia entre tema oscuro y claro"""
        self.is_dark_mode = not self.is_dark_mode
        self.theme = Theme.get_theme(self.is_dark_mode)
        self.page.theme_mode = (
            ft.ThemeMode.DARK if self.is_dark_mode else ft.ThemeMode.LIGHT
        )
        self.page.bgcolor = self.theme["bg_primary"]

        # Reconstruir la UI con el nuevo tema
        self.page.controls.clear()
        self.build_layout()

        print(f"Tema {'oscuro' if self.is_dark_mode else 'claro'} activado")

    def show_settings_dialog(self, e):
        """Muestra el diálogo de configuración"""
        dialog = SettingsDialog(
            theme=self.theme,
            current_settings=self.settings,
            on_save=self.save_settings,
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()

    def save_settings(self, new_settings: dict):
        """Guarda la nueva configuración"""
        self.settings = new_settings
        show_snackbar(self.page, "Configuración guardada", self.theme["success"])

    def on_format_changed(self, e):
        """Maneja el cambio de formato de salida"""
        self.current_output_format = e.control.value.lower()

    def browse_files(self, e=None):
        """Abre el explorador de archivos"""
        if self.file_picker is None:
            show_snackbar(
                self.page,
                "Selección de archivos no disponible. Usa arrastrar y soltar.",
                "warning",
            )
            return

        try:
            self.file_picker.pick_files(
                allow_multiple=True,
                allowed_extensions=[
                    ext.replace(".", "") for ext in SUPPORTED_FORMATS["input"]
                ],
            )
        except Exception as e:
            show_snackbar(
                self.page, f"Error al abrir selección de archivos: {e}", "error"
            )

    def on_file_picker_result(self, e):
        """Maneja los archivos seleccionados"""
        if e.files:
            file_paths = [f.path for f in e.files]
            self.handle_files(file_paths)

    def handle_files(self, file_paths: list):
        """Procesa los archivos agregados"""
        for file_path in file_paths:
            if file_path not in self.files_queue:
                self.files_queue.append(file_path)

                # Agregar a la lista visual
                file_item = FileListItem(
                    file_path=file_path,
                    theme=self.theme,
                    on_remove=self.remove_file_from_queue,
                )
                self.file_list_column.controls.append(file_item)

        # Mostrar lista y botón de conversión
        if self.files_queue:
            self.file_list_container.visible = True
            self.convert_btn.visible = True
            self.page.update()

            show_snackbar(
                self.page,
                f"{len(self.files_queue)} archivo(s) listo(s) para convertir",
                self.theme["success"],
            )

    def remove_file_from_queue(self, file_path: Path):
        """Elimina un archivo de la cola"""
        file_str = str(file_path)
        if file_str in self.files_queue:
            self.files_queue.remove(file_str)

            # Eliminar del visual
            for i, control in enumerate(self.file_list_column.controls):
                if (
                    isinstance(control, FileListItem)
                    and str(control.file_path) == file_str
                ):
                    self.file_list_column.controls.pop(i)
                    break

            # Ocultar si no hay archivos
            if not self.files_queue:
                self.file_list_container.visible = False
                self.convert_btn.visible = False

            self.page.update()

    def clear_all(self, e):
        """Limpia todos los archivos de la cola"""
        self.files_queue = []
        self.file_list_column.controls = []
        self.file_list_container.visible = False
        self.convert_btn.visible = False
        self.results_panel.reset()
        self.progress_bar.hide()
        self.page.update()

        show_snackbar(self.page, "Todo limpiado", self.theme["info"])

    def quick_convert(self, output_format: str):
        """Conversión rápida con formato predefinido"""
        self.current_output_format = output_format
        self.format_dropdown.value = output_format.upper()
        self.page.update()

        if self.files_queue:
            self.start_conversion(None)
        else:
            show_snackbar(
                self.page,
                "Primero selecciona archivos para convertir",
                self.theme["warning"],
            )

    def start_conversion(self, e):
        """Inicia el proceso de conversión"""
        if not self.files_queue:
            show_snackbar(
                self.page, "No hay archivos para convertir", self.theme["warning"]
            )
            return

        # Mostrar estado de procesamiento
        self.results_panel.show_processing()

        # Si hay múltiples archivos, mostrar progreso
        if len(self.files_queue) > 1:
            self.progress_bar.update_progress(
                0, "Iniciando conversión por lotes...", 0, len(self.files_queue)
            )

        # Convertir archivos
        results = []
        for i, file_path in enumerate(self.files_queue):
            # Actualizar progreso
            if len(self.files_queue) > 1:
                progress = (i) / len(self.files_queue)
                self.progress_bar.update_progress(
                    progress,
                    f"Convirtiendo {Path(file_path).name}...",
                    i,
                    len(self.files_queue),
                )

            # Convertir
            success, message, output = self.engine.convert_file(
                file_path, self.current_output_format
            )

            if success:
                results.append(output)
                # Agregar al historial
                if output:
                    output_str = (
                        str(output) if not isinstance(output, list) else str(output[0])
                    )
                    self.history.add(file_path, output_str, "success")
            else:
                # Si falla, mostrar error y detener
                self.results_panel.show_error(message)
                self.progress_bar.hide()

                if self.settings["show_notifications"]:
                    show_snackbar(self.page, message, self.theme["error"])

                return

        # Actualizar progreso final
        if len(self.files_queue) > 1:
            self.progress_bar.update_progress(
                1.0,
                "¡Conversión completada!",
                len(self.files_queue),
                len(self.files_queue),
            )

        # Mostrar resultados
        # Aplanar lista si hay múltiples resultados
        all_outputs = []
        for result in results:
            if isinstance(result, list):
                all_outputs.extend(result)
            else:
                all_outputs.append(result)

        self.results_panel.show_success(all_outputs)

        # Ocultar progreso después de un momento
        import threading

        def hide_progress():
            import time

            time.sleep(2)
            self.progress_bar.hide()

        threading.Thread(target=hide_progress, daemon=True).start()

        # Notificación
        if self.settings["show_notifications"]:
            show_snackbar(
                self.page,
                f"✅ {len(results)} archivo(s) convertido(s) exitosamente",
                self.theme["success"],
            )

        # Abrir carpeta automáticamente si está configurado
        if self.settings["auto_open_folder"]:
            self.open_output_folder()

    def open_output_folder(self):
        """Abre la carpeta de salida en el explorador"""
        output_path = self.engine.output_dir

        try:
            if sys.platform == "win32":
                os.startfile(output_path)
            elif sys.platform == "darwin":  # macOS
                subprocess.run(["open", output_path])
            else:  # Linux
                subprocess.run(["xdg-open", output_path])
        except Exception as e:
            show_snackbar(
                self.page, f"Error al abrir carpeta: {str(e)}", self.theme["error"]
            )

    def reset_ui(self):
        """Resetea la interfaz para una nueva conversión"""
        self.clear_all(None)
