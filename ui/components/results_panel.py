"""
Componente: Panel de resultados de conversión
"""

import flet as ft
from pathlib import Path
from ..utils import format_file_size


class ResultsPanel(ft.Container):
    """Panel que muestra los resultados de la conversión"""

    def __init__(self, theme: dict, on_open_folder, on_convert_another):
        self.theme = theme
        self.on_open_folder = on_open_folder
        self.on_convert_another = on_convert_another

        # Estado inicial: Vacío
        self.empty_state = ft.Column(
            [
                ft.Icon("hourglass_empty", size=80, color=theme["text_muted"]),
                ft.Text(
                    "Esperando conversión...", size=18, color=theme["text_secondary"]
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        # Contenedor de contenido (cambia según estado)
        self.content_container = ft.Container(content=self.empty_state, expand=True)

        super().__init__(
            content=self.content_container,
            bgcolor=theme["bg_secondary"],
            border=ft.border.all(1, theme["border"]),
            border_radius=12,
            padding=20,
            height=350,
        )

    def show_success(self, output_files: list):
        """Muestra estado de éxito con archivos generados"""
        # Manejar múltiples archivos (ej: PDF → múltiples imágenes)
        if isinstance(output_files, list):
            files_info = output_files
        else:
            files_info = [output_files]

        # Crear lista de archivos generados
        file_widgets = []
        total_size = 0

        for file_path in files_info:
            if file_path and Path(file_path).exists():
                size = Path(file_path).stat().st_size
                total_size += size

                file_widgets.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Icon(
                                    "check_circle",
                                    color=self.theme["success"],
                                    size=20,
                                ),
                                ft.Text(
                                    Path(file_path).name,
                                    size=14,
                                    color=self.theme["text_primary"],
                                    expand=True,
                                ),
                            ]
                        ),
                        padding=8,
                        bgcolor=self.theme["bg_tertiary"],
                        border_radius=8,
                        margin=ft.margin.only(bottom=4),
                    )
                )

        success_content = ft.Column(
            [
                ft.Icon("check_circle_outline", size=80, color=self.theme["success"]),
                ft.Text(
                    "¡Conversión Exitosa!",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=self.theme["success"],
                ),
                ft.Container(height=10),
                ft.Text(
                    f"{len(files_info)} archivo(s) generado(s)",
                    size=14,
                    color=self.theme["text_secondary"],
                ),
                ft.Text(
                    f"Tamaño total: {format_file_size(total_size)}",
                    size=12,
                    color=self.theme["text_muted"],
                ),
                ft.Container(height=15),
                # Lista de archivos generados (scrollable si son muchos)
                ft.Container(
                    content=ft.Column(
                        file_widgets, scroll=ft.ScrollMode.AUTO, spacing=0
                    ),
                    height=120 if len(files_info) > 3 else None,
                    border=ft.border.all(1, self.theme["border"]),
                    border_radius=8,
                    padding=8,
                ),
                ft.Container(height=15),
                ft.Row(
                    [
                        ft.ElevatedButton(
                            "📂 Abrir Carpeta",
                            icon="folder_open",
                            on_click=lambda _: self.on_open_folder(),
                            bgcolor=self.theme["accent"],
                            color=self.theme["text_primary"],
                        ),
                        ft.OutlinedButton(
                            "🔄 Convertir Otro",
                            on_click=lambda _: self.on_convert_another(),
                            style=ft.ButtonStyle(
                                color=self.theme["text_primary"],
                                side=ft.BorderSide(1, self.theme["border"]),
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        )

        self.content_container.content = success_content
        self.update()

    def show_error(self, error_message: str):
        """Muestra estado de error"""
        error_content = ft.Column(
            [
                ft.Icon("error_outline", size=80, color=self.theme["error"]),
                ft.Text(
                    "Error en la Conversión",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=self.theme["error"],
                ),
                ft.Container(height=10),
                ft.Container(
                    content=ft.Text(
                        error_message,
                        size=14,
                        color=self.theme["text_secondary"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                    padding=15,
                    bgcolor=self.theme["bg_tertiary"],
                    border_radius=8,
                    border=ft.border.all(1, self.theme["error"]),
                ),
                ft.Container(height=20),
                ft.ElevatedButton(
                    "🔄 Intentar de Nuevo",
                    on_click=lambda _: self.on_convert_another(),
                    bgcolor=self.theme["accent"],
                    color=self.theme["text_primary"],
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        self.content_container.content = error_content
        self.update()

    def show_processing(self):
        """Muestra estado de procesamiento"""
        processing_content = ft.Column(
            [
                ft.ProgressRing(
                    width=80, height=80, stroke_width=6, color=self.theme["accent"]
                ),
                ft.Container(height=20),
                ft.Text(
                    "Convirtiendo...",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=self.theme["text_primary"],
                ),
                ft.Text("Por favor espera", size=14, color=self.theme["text_muted"]),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        self.content_container.content = processing_content
        self.update()

    def reset(self):
        """Vuelve al estado inicial"""
        self.content_container.content = self.empty_state
        self.update()
