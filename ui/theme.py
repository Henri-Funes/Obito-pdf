"""
Sistema de temas (Dark/Light) y constantes de diseño
"""
import flet as ft


class Theme:
    """Paleta de colores y estilos"""
    
    # TEMA OSCURO (por defecto)
    DARK = {
        'bg_primary': '#1e2139',
        'bg_secondary': '#2a2d4a',
        'bg_tertiary': '#363a5d',
        'accent': '#5865f2',
        'accent_hover': '#4752c4',
        'success': '#43b581',
        'error': '#f04747',
        'warning': '#faa61a',
        'info': '#00b0f4',
        'text_primary': '#ffffff',
        'text_secondary': '#b9bbbe',
        'text_muted': '#72767d',
        'border': '#40445a',
        'border_active': '#5865f2',
        'drag_zone_bg': '#363a5d',
        'drag_zone_border': '#5865f2',
    }
    
    # TEMA CLARO
    LIGHT = {
        'bg_primary': '#ffffff',
        'bg_secondary': '#f2f3f5',
        'bg_tertiary': '#e3e5e8',
        'accent': '#5865f2',
        'accent_hover': '#4752c4',
        'success': '#3ba55d',
        'error': '#ed4245',
        'warning': '#faa61a',
        'info': '#00b0f4',
        'text_primary': '#060607',
        'text_secondary': '#4f5660',
        'text_muted': '#747f8d',
        'border': '#d4d7dc',
        'border_active': '#5865f2',
        'drag_zone_bg': '#f2f3f5',
        'drag_zone_border': '#5865f2',
    }
    
    # Dimensiones
    BORDER_RADIUS = 12
    BORDER_RADIUS_SMALL = 8
    SPACING = 16
    PADDING = 20
    
    # Fuentes
    FONT_FAMILY = "Segoe UI"
    
    @staticmethod
    def get_theme(is_dark: bool = True) -> dict:
        """Retorna el tema activo"""
        return Theme.DARK if is_dark else Theme.LIGHT


# Estilos de botones predefinidos
class ButtonStyles:
    @staticmethod
    def primary(theme: dict) -> dict:
        return {
            'bgcolor': theme['accent'],
            'color': theme['text_primary'],
            'style': ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=Theme.BORDER_RADIUS_SMALL)
            )
        }
    
    @staticmethod
    def secondary(theme: dict) -> dict:
        return {
            'bgcolor': theme['bg_tertiary'],
            'color': theme['text_primary'],
            'style': ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=Theme.BORDER_RADIUS_SMALL)
            )
        }
    
    @staticmethod
    def success(theme: dict) -> dict:
        return {
            'bgcolor': theme['success'],
            'color': theme['text_primary'],
            'style': ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=Theme.BORDER_RADIUS_SMALL)
            )
        }


# Formatos soportados
SUPPORTED_FORMATS = {
    'input': ['.docx', '.doc', '.xlsx', '.xls', '.pptx', '.ppt', '.odt', '.ods', 
              '.jpg', '.jpeg', '.png', '.bmp', '.pdf'],
    'output': ['pdf', 'docx', 'doc', 'xlsx', 'xls', 'jpg', 'png', 'odt', 'ods']
}