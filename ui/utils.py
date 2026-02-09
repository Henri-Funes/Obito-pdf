"""
Utilidades para el frontend
"""
import flet as ft
from pathlib import Path
from datetime import datetime


def format_file_size(size_bytes: int) -> str:
    """Convierte bytes a formato legible"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def get_file_icon(file_extension: str) -> str:
    """Retorna el ícono correspondiente al tipo de archivo"""
    icons = {
        '.pdf': '📕',
        '.docx': '📘', '.doc': '📘', '.odt': '📘',
        '.xlsx': '📗', '.xls': '📗', '.ods': '📗',
        '.pptx': '📙', '.ppt': '📙', '.odp': '📙',
        '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.bmp': '🖼️',
    }
    return icons.get(file_extension.lower(), '📄')


def show_snackbar(page: ft.Page, message: str, color: str = None):
    """Muestra una notificación temporal"""
    snack = ft.SnackBar(
        content=ft.Text(message, color=ft.colors.WHITE),
        bgcolor=color if color else ft.colors.BLUE_700,
        duration=3000
    )
    page.overlay.append(snack)
    snack.open = True
    page.update()


def create_card(content, theme: dict, padding: int = 20) -> ft.Container:
    """Crea una tarjeta con estilo consistente"""
    from .theme import Theme
    return ft.Container(
        content=content,
        bgcolor=theme['bg_secondary'],
        border=ft.border.all(1, theme['border']),
        border_radius=Theme.BORDER_RADIUS,
        padding=padding
    )


class ConversionHistory:
    """Maneja el historial de conversiones"""
    
    def __init__(self, max_items: int = 10):
        self.max_items = max_items
        self.history = []
    
    def add(self, input_file: str, output_file: str, status: str):
        """Agrega un item al historial"""
        item = {
            'input': input_file,
            'output': output_file,
            'status': status,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        }
        self.history.insert(0, item)
        
        # Mantener solo los últimos N items
        if len(self.history) > self.max_items:
            self.history = self.history[:self.max_items]
    
    def get_all(self) -> list:
        """Retorna todo el historial"""
        return self.history
    
    def clear(self):
        """Limpia el historial"""
        self.history = []