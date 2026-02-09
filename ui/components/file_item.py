"""
Componente: Item individual de archivo en la lista
"""

import flet as ft
from pathlib import Path
from ..utils import get_file_icon, format_file_size


class FileListItem(ft.Container):
    """Representa un archivo en la lista de conversión"""

    def __init__(self, file_path: str, theme: dict, on_remove):
        self.file_path = Path(file_path)
        self.theme = theme
        self.on_remove = on_remove

        # Información del archivo
        file_size = format_file_size(self.file_path.stat().st_size)
        file_icon = get_file_icon(self.file_path.suffix)

        super().__init__(
            content=ft.Row(
                [
                    ft.Text(file_icon, size=24),
                    ft.Column(
                        [
                            ft.Text(
                                self.file_path.name,
                                size=14,
                                weight=ft.FontWeight.W_500,
                                color=theme["text_primary"],
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(file_size, size=12, color=theme["text_muted"]),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.IconButton(
                        icon="close",
                        icon_color=theme["error"],
                        on_click=lambda _: self.on_remove(self.file_path),
                        tooltip="Eliminar",
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            bgcolor=theme["bg_tertiary"],
            border_radius=8,
            padding=ft.padding.symmetric(horizontal=12, vertical=8),
            margin=ft.margin.only(bottom=8),
        )
