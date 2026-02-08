import flet as ft
from core.engine import ConverterEngine

def main_app(page: ft.Page):
    # 1. Configuración de la Ventana
    page.title = "Navaja Suiza Converter"
    page.window_width = 600
    page.window_height = 500
    page.theme_mode = ft.ThemeMode.DARK  # Modo oscuro, obvio
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Instanciamos el motor lógico
    engine = ConverterEngine()

    # --- VARIABLES DE ESTADO ---
    file_path_ref = ft.Ref[ft.Text]()
    status_text_ref = ft.Ref[ft.Text]()
    
    # --- FUNCIONES DE LA UI ---
    def on_file_picked(e: ft.FilePickerResultEvent):
        if e.files:
            file_path = e.files[0].path
            file_path_ref.current.value = file_path
            file_path_ref.current.update()
            # Habilitar botón de convertir (puedes agregar lógica extra aquí)
            btn_convert.disabled = False
            btn_convert.update()

    def on_convert_click(e):
        path = file_path_ref.current.value
        if not path:
            return

        # Feedback visual: "Trabajando..."
        status_text_ref.current.value = "⏳ Procesando... Espere por favor."
        status_text_ref.current.color = ft.colors.YELLOW
        status_text_ref.current.update()
        btn_convert.disabled = True
        btn_convert.update()

        # LLAMADA AL BACKEND
        success, message = engine.convert_to_pdf(path)

        # Mostrar resultado
        if success:
            status_text_ref.current.value = f"✅ {message}"
            status_text_ref.current.color = ft.colors.GREEN
        else:
            status_text_ref.current.value = f"❌ {message}"
            status_text_ref.current.color = ft.colors.RED
        
        btn_convert.disabled = False
        btn_convert.update()
        status_text_ref.current.update()

    # --- COMPONENTES ---
    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    title = ft.Text("Convertidor Supremo 3000", size=30, weight="bold")
    
    # La advertencia "Anti-Chingaderas"
    warning = ft.Text(
        "NOTA: Usa LibreOffice Portable. Documentos muy viejos (.doc 97-2003) pueden salir movidos.", 
        size=12, italic=True, color=ft.colors.GREY
    )

    selected_file_display = ft.Text(
        ref=file_path_ref, 
        value="Ningún archivo seleccionado", 
        color=ft.colors.CYAN
    )

    btn_select = ft.ElevatedButton(
        "Seleccionar Archivo (Word/Excel)", 
        icon=ft.icons.UPLOAD_FILE,
        on_click=lambda _: file_picker.pick_files(
            allow_multiple=False,
            allowed_extensions=["docx", "xlsx", "doc", "xls"]
        )
    )

    btn_convert = ft.ElevatedButton(
        "Convertir a PDF", 
        icon=ft.icons.SETTINGS_SUGGEST, # Icono de engranaje/proceso
        disabled=True,
        on_click=on_convert_click,
        bgcolor=ft.colors.BLUE_GREY_800,
        color=ft.colors.WHITE
    )

    status_text = ft.Text(ref=status_text_ref, value="")

    # --- ARMADO DEL LAYOUT ---
    page.add(
        ft.Column(
            [
                title,
                ft.Divider(),
                btn_select,
                selected_file_display,
                ft.Container(height=20), # Espaciador
                btn_convert,
                ft.Container(height=20),
                status_text,
                ft.Divider(),
                warning
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )