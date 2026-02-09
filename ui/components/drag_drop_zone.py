"""
Componente: Zona de arrastre de archivos
"""

import flet as ft
from pathlib import Path


class DragDropZone(ft.Container):
    """Zona de drag & drop con estilo"""

    def __init__(self, theme: dict, on_files_dropped, on_browse_click):
        self.theme = theme
        self.on_files_dropped = on_files_dropped
        self.on_browse_click = on_browse_click
        self.is_dragging = False

        # Contenido visual
        self.content_column = ft.Column(
            [
                ft.Icon("cloud_upload", size=80, color=theme["text_secondary"]),
                ft.Text(
                    "Arrastra tu archivo aquí",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=theme["text_primary"],
                ),
                ft.Text(
                    "Soporta DOCX, XLSX, JPG, PNG, PDF",
                    size=14,
                    color=theme["text_muted"],
                ),
                ft.Container(height=10),
                ft.ElevatedButton(
                    "📁 Examinar Archivos",
                    on_click=lambda _: self.on_browse_click(),
                    bgcolor=theme["accent"],
                    color=theme["text_primary"],
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )

        super().__init__(
            content=self.content_column,
            bgcolor=theme["drag_zone_bg"],
            border=ft.border.all(2, theme["drag_zone_border"]),
            border_radius=12,
            padding=40,
            height=350,
        )

    def set_dragging(self, is_dragging: bool):
        """Cambia el estilo cuando se está arrastrando"""
        self.is_dragging = is_dragging
        if is_dragging:
            self.bgcolor = self.theme["accent"]
            self.opacity = 0.8
        else:
            self.bgcolor = self.theme["drag_zone_bg"]
            self.opacity = 1.0
        self.update()
