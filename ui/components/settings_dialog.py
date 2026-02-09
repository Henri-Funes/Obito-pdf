"""
Componente: Diálogo de configuración avanzada
"""
import flet as ft


class SettingsDialog(ft.AlertDialog):
    """Diálogo de configuración avanzada"""
    
    def __init__(self, theme: dict, current_settings: dict, on_save):
        self.theme = theme
        self.current_settings = current_settings
        self.on_save = on_save
        
        # Controles de configuración
        self.dpi_slider = ft.Slider(
            min=72,
            max=300,
            divisions=5,
            value=current_settings.get('dpi', 200),
            label="{value} DPI"
        )
        
        self.pdf_all_pages = ft.Switch(
            value=current_settings.get('pdf_all_pages', True),
            label="Convertir todas las páginas del PDF"
        )
        
        self.auto_open_folder = ft.Switch(
            value=current_settings.get('auto_open_folder', False),
            label="Abrir carpeta automáticamente al finalizar"
        )
        
        self.show_notifications = ft.Switch(
            value=current_settings.get('show_notifications', True),
            label="Mostrar notificaciones"
        )
        
        super().__init__(
            modal=True,
            title=ft.Text("⚙️ Configuración", size=20, weight=ft.FontWeight.BOLD),
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Calidad de Imágenes", weight=ft.FontWeight.W_500),
                        self.dpi_slider,
                        ft.Divider(),
                        
                        ft.Text("Opciones PDF", weight=ft.FontWeight.W_500),
                        self.pdf_all_pages,
                        ft.Divider(),
                        
                        ft.Text("Interfaz", weight=ft.FontWeight.W_500),
                        self.auto_open_folder,
                        self.show_notifications,
                    ],
                    spacing=10,
                    tight=True
                ),
                width=400,
                padding=20
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self.close_dialog()),
                ft.ElevatedButton(
                    "Guardar",
                    on_click=lambda _: self.save_settings(),
                    bgcolor=theme['accent'],
                    color=theme['text_primary']
                )
            ],
            actions_alignment=ft.MainAxisAlignment.END
        )
    
    def save_settings(self):
        """Guarda la configuración y cierra el diálogo"""
        new_settings = {
            'dpi': int(self.dpi_slider.value),
            'pdf_all_pages': self.pdf_all_pages.value,
            'auto_open_folder': self.auto_open_folder.value,
            'show_notifications': self.show_notifications.value
        }
        self.on_save(new_settings)
        self.close_dialog()
    
    def close_dialog(self):
        """Cierra el diálogo"""
        self.open = False
        self.update()