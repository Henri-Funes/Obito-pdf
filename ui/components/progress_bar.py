"""
Componente: Barra de progreso personalizada
"""
import flet as ft


class CustomProgressBar(ft.Container):
    """Barra de progreso con información detallada"""
    
    def __init__(self, theme: dict):
        self.theme = theme
        self.progress_bar = ft.ProgressBar(
            value=0,
            bar_height=8,
            color=theme['accent'],
            bgcolor=theme['bg_tertiary'],
            border_radius=4
        )
        
        self.progress_text = ft.Text(
            "0% - Esperando...",
            size=12,
            color=theme['text_secondary']
        )
        
        self.file_counter = ft.Text(
            "",
            size=12,
            color=theme['text_muted']
        )
        
        super().__init__(
            content=ft.Column(
                [
                    self.progress_bar,
                    ft.Row(
                        [
                            self.progress_text,
                            self.file_counter
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                    )
                ],
                spacing=5
            ),
            visible=False,
            padding=ft.padding.symmetric(vertical=10)
        )
    
    def update_progress(self, value: float, message: str = "", current: int = 0, total: int = 0):
        """Actualiza el progreso"""
        self.progress_bar.value = value
        self.progress_text.value = f"{int(value * 100)}% - {message}"
        
        if total > 0:
            self.file_counter.value = f"{current} de {total} archivos"
        else:
            self.file_counter.value = ""
        
        self.visible = True
        self.update()
    
    def hide(self):
        """Oculta la barra"""
        self.visible = False
        self.update()