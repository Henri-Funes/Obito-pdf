import os
import sys
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import List

import tkinter as tk
import customtkinter as ctk

try:
    import windnd  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    windnd = None

FORMAT_COMPATIBILITY = {
    ".jpg": ["pdf", "png", "webp"],
    ".jpeg": ["pdf", "png", "webp"],
    ".png": ["pdf", "jpg", "webp"],
    ".webp": ["pdf", "jpg", "png"],
    ".gif": ["pdf", "jpg", "png"],
    ".bmp": ["pdf", "jpg", "png"],
    ".docx": ["pdf", "txt"],
    ".doc": ["pdf", "txt", "docx"],
    ".xlsx": ["pdf", "csv"],
    ".xls": ["pdf", "xlsx", "csv"],
    ".pptx": ["pdf"],
    ".ppt": ["pdf", "pptx"],
    ".pdf": ["jpg", "png", "docx"],
}

FILE_DIALOG_FILTERS = [
    (
        "Archivos soportados",
        "*.doc;*.docx;*.xls;*.xlsx;*.ppt;*.pptx;*.jpg;*.jpeg;*.png;*.webp;*.gif;*.bmp;*.pdf",
    ),
    ("Documentos", "*.doc;*.docx;*.pdf"),
    ("Hojas de cálculo", "*.xls;*.xlsx"),
    ("Presentaciones", "*.ppt;*.pptx"),
    ("Imágenes", "*.jpg;*.jpeg;*.png;*.webp;*.gif;*.bmp"),
    ("Todos los archivos", "*.*"),
]


class MainLayout(ctk.CTk):
    """Interfaz principal construida con CustomTkinter."""

    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.output_dir = self.engine.output_dir
        self.files_data: List[dict] = []

        self.title("Obito Converter")
        self.geometry("1200x720")
        self.minsize(1100, 680)
        self.configure(fg_color="#0f1424")

        self._build_fonts()
        self._build_layout()
        self._setup_drag_and_drop()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_fonts(self) -> None:
        self.title_font = ctk.CTkFont(size=20, weight="bold")
        self.heading_font = ctk.CTkFont(size=18, weight="bold")
        self.label_font = ctk.CTkFont(size=14)
        self.small_font = ctk.CTkFont(size=12)

    def _build_layout(self) -> None:
        self.grid_columnconfigure((0, 1), weight=1, uniform="columns")
        self.grid_rowconfigure(0, weight=1)

        # Panel izquierdo
        self.left_panel = ctk.CTkFrame(self, corner_radius=18, fg_color="#121a2b")
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=20)
        self.left_panel.grid_columnconfigure(0, weight=1)
        self.left_panel.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            self.left_panel,
            text="Zona de Carga",
            text_color="#f1f5ff",
            anchor="center",
            font=self.title_font,
        ).grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 12))

        self.drop_zone = ctk.CTkFrame(
            self.left_panel,
            corner_radius=16,
            fg_color="#1a2236",
            height=320,
        )
        self.drop_zone.grid(row=1, column=0, sticky="nsew", padx=24)
        self.drop_zone.grid_propagate(False)
        self.drop_zone.bind("<Button-1>", lambda _event: self.select_files())

        self.drop_canvas = tk.Canvas(
            self.drop_zone,
            bg="#1a2236",
            highlightthickness=0,
            bd=0,
        )
        self.drop_canvas.pack(fill="both", expand=True, padx=18, pady=18)
        self.drop_canvas.bind("<Configure>", self._on_drop_canvas_configure)
        self.drop_canvas.bind("<Button-1>", lambda _event: self.select_files())

        self.drop_content = ctk.CTkFrame(self.drop_zone, fg_color="transparent")
        self.drop_canvas_window = self.drop_canvas.create_window(
            0, 0, window=self.drop_content
        )

        self.drop_icon = ctk.CTkLabel(
            self.drop_content,
            text="↑",
            font=ctk.CTkFont(size=52, weight="bold"),
            text_color="#d7dbea",
        )
        self.drop_icon.pack(pady=(24, 8))

        self.drop_zone_label = ctk.CTkLabel(
            self.drop_content,
            text="Arrastra tu archivo aquí",
            text_color="#f0f3ff",
            font=self.heading_font,
        )
        self.drop_zone_label.pack()

        self.drop_zone_hint = ctk.CTkLabel(
            self.drop_content,
            text="Soporta DOCX, XLSX, JPG, PNG",
            text_color="#9aa0b7",
            font=self.small_font,
        )
        self.drop_zone_hint.pack(pady=(6, 18))

        self.drop_zone_button = ctk.CTkButton(
            self.drop_content,
            text="Seleccionar archivos",
            command=self.select_files,
            height=44,
            width=220,
            fg_color="#3e73e8",
            hover_color="#3059b8",
        )
        self.drop_zone_button.pack()

        ctk.CTkLabel(
            self.left_panel,
            text="Archivos seleccionados",
            text_color="#c5cbe0",
            font=self.small_font,
            anchor="w",
        ).grid(row=2, column=0, sticky="ew", padx=24, pady=(20, 8))

        self.file_list = ctk.CTkScrollableFrame(
            self.left_panel,
            fg_color="transparent",
            height=200,
        )
        self.file_list.grid(row=3, column=0, sticky="nsew", padx=24)

        self.file_placeholder = ctk.CTkLabel(
            self.file_list,
            text="No hay archivos seleccionados.",
            text_color="#9aa0b7",
            font=self.small_font,
        )
        self.file_placeholder.pack(pady=20)

        self.convert_button = ctk.CTkButton(
            self.left_panel,
            text="Iniciar conversión",
            command=self.start_conversion,
            height=46,
            state="disabled",
            fg_color="#243148",
            hover_color="#243148",
            text_color="#ffffff",
            text_color_disabled="#6f7a8f",
        )
        self.convert_button.grid(row=4, column=0, sticky="ew", padx=24, pady=(18, 8))

        self.status_label = ctk.CTkLabel(
            self.left_panel,
            text="Listo",
            text_color="#9aa0b7",
            font=self.small_font,
            anchor="w",
            wraplength=520,
        )
        self.status_label.grid(row=5, column=0, sticky="ew", padx=24, pady=(0, 24))

        # Panel derecho
        self.right_panel = ctk.CTkFrame(self, corner_radius=18, fg_color="#121a2b")
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)
        self.right_panel.grid_columnconfigure(0, weight=1)
        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self.right_panel,
            text="Resultados",
            text_color="#f1f5ff",
            anchor="center",
            font=self.title_font,
        ).grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 12))

        self.result_card = ctk.CTkFrame(
            self.right_panel,
            corner_radius=18,
            fg_color="#1a2236",
        )
        self.result_card.grid(row=1, column=0, sticky="nsew", padx=24)
        self.result_card.grid_propagate(False)

        self.result_status_frame = ctk.CTkFrame(
            self.result_card,
            corner_radius=18,
            fg_color="#1f2a3d",
        )
        self.result_status_frame.pack(fill="both", expand=True, padx=24, pady=24)

        self.result_icon = ctk.CTkLabel(
            self.result_status_frame,
            text="✔",
            font=ctk.CTkFont(size=60, weight="bold"),
            text_color="#2ecc71",
        )
        self.result_icon.pack(pady=(16, 12))

        self.result_title = ctk.CTkLabel(
            self.result_status_frame,
            text="Convierte un archivo para comenzar",
            text_color="#f1f5ff",
            font=self.heading_font,
        )
        self.result_title.pack()

        self.result_subtitle = ctk.CTkLabel(
            self.result_status_frame,
            text="El progreso aparecerá aquí",
            text_color="#c5cbe0",
            font=self.small_font,
        )
        self.result_subtitle.pack(pady=(6, 0))

        self.result_details = ctk.CTkScrollableFrame(
            self.right_panel,
            fg_color="transparent",
            height=140,
        )
        self.result_details.grid(row=2, column=0, sticky="nsew", padx=24, pady=(16, 0))

        self.result_details_placeholder = ctk.CTkLabel(
            self.result_details,
            text="Aquí verás el detalle de cada archivo convertido.",
            text_color="#9aa0b7",
            font=self.small_font,
            wraplength=520,
        )
        self.result_details_placeholder.pack(pady=12)

        self.open_folder_button = ctk.CTkButton(
            self.right_panel,
            text="Abrir carpeta de salida",
            command=self.open_output_folder,
            height=46,
            fg_color="#e67e22",
            hover_color="#b55b11",
        )
        self.open_folder_button.grid(
            row=3, column=0, sticky="ew", padx=24, pady=(18, 24)
        )

    def _setup_drag_and_drop(self) -> None:
        if not windnd:
            self.drop_zone_label.configure(text="Haz clic para seleccionar archivos")
            self.drop_zone_hint.configure(
                text="Instala windnd para habilitar arrastrar y soltar"
            )
            return

        try:
            windnd.hook_dropfiles(self.drop_zone, func=self._on_drop_files)
            self.drop_zone_label.configure(text="Arrastra tu archivo aquí")
            self.drop_zone_hint.configure(
                text="También puedes hacer clic para seleccionarlos"
            )
        except Exception:
            self.drop_zone_label.configure(text="Haz clic para seleccionar archivos")
            self.drop_zone_hint.configure(
                text="Instala windnd para habilitar arrastrar y soltar"
            )

    def _on_drop_canvas_configure(self, event) -> None:
        width, height = event.width, event.height
        self.drop_canvas.coords(self.drop_canvas_window, width / 2, height / 2)
        self._draw_drop_zone_border(width, height)

    def _draw_drop_zone_border(self, width: int, height: int) -> None:
        self.drop_canvas.delete("border")
        inset = 6
        width = max(width, inset * 2 + 1)
        height = max(height, inset * 2 + 1)
        self.drop_canvas.create_rectangle(
            inset,
            inset,
            width - inset,
            height - inset,
            outline="#4f5f85",
            width=2,
            dash=(8, 6),
            tags="border",
        )

    def select_files(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Seleccionar archivos", filetypes=FILE_DIALOG_FILTERS
        )
        if paths:
            self.add_files(list(paths))

    def _on_drop_files(self, file_paths) -> None:
        decoded = [path.decode("utf-8") for path in file_paths]
        self.add_files(decoded)

    def add_files(self, file_paths: List[str]) -> None:
        if not file_paths:
            return

        self._hide_file_placeholder()

        for path_str in file_paths:
            path = Path(path_str)
            if not path.exists() or not path.is_file():
                continue

            if any(entry["path"] == path for entry in self.files_data):
                continue

            formats = FORMAT_COMPATIBILITY.get(path.suffix.lower(), ["pdf"])
            format_var = ctk.StringVar(value=formats[0].upper())

            row = ctk.CTkFrame(self.file_list, fg_color="#1f253b", corner_radius=10)
            row.pack(fill="x", pady=6, padx=4)

            name_label = ctk.CTkLabel(
                row,
                text=path.name,
                anchor="w",
                font=self.small_font,
                text_color="#ffffff",
            )
            name_label.pack(side="left", padx=12, pady=10, fill="x", expand=True)

            option_menu = ctk.CTkOptionMenu(
                row,
                values=[fmt.upper() for fmt in formats],
                variable=format_var,
                width=120,
            )
            option_menu.pack(side="left", padx=8, pady=10)

            remove_button = ctk.CTkButton(
                row,
                text="Quitar",
                width=80,
                height=32,
                fg_color="#c0392b",
                hover_color="#992d22",
                command=lambda p=path: self.remove_file(p),
            )
            remove_button.pack(side="left", padx=8, pady=10)

            self.files_data.append(
                {"path": path, "format_var": format_var, "frame": row}
            )

        self._update_convert_button_state()

    def remove_file(self, path: Path) -> None:
        for entry in list(self.files_data):
            if entry["path"] == path:
                entry["frame"].destroy()
                self.files_data.remove(entry)
                break

        if not self.files_data:
            self._show_file_placeholder()
        self._update_convert_button_state()

    def start_conversion(self) -> None:
        if not self.files_data:
            messagebox.showinfo("Sin archivos", "Selecciona archivos para convertir.")
            return

        total = len(self.files_data)
        self.status_label.configure(text="Procesando archivos...")
        self.convert_button.configure(state="disabled", text="Procesando...")
        self.update_idletasks()

        self._clear_results()
        self._set_status(
            icon="⏳",
            icon_color="#3e73e8",
            title="Procesando archivos...",
            subtitle="Estamos convirtiendo tus documentos.",
            bg_color="#1f2a3d",
        )
        success_count = 0
        last_successful_file = ""

        for entry in list(self.files_data):
            target_format = entry["format_var"].get().lower()
            file_path = entry["path"]

            success, message, output = self.engine.convert_file(
                file_path, target_format
            )
            if success:
                success_count += 1
                last_successful_file = file_path.name

            self._add_result(file_path.name, target_format, success, message, output)
            self.update_idletasks()

        summary_text = f"{success_count} de {total} archivos convertidos con éxito"
        summary_label = ctk.CTkLabel(
            self.result_details,
            text=summary_text,
            text_color="#d7dbea",
            font=self.label_font,
            anchor="w",
        )
        summary_label.pack(fill="x", padx=6, pady=(12, 4))

        self._clear_file_entries()
        self._show_file_placeholder()

        self.status_label.configure(text="Conversión finalizada.")
        self._update_result_status(success_count, total, last_successful_file)
        self.convert_button.configure(state="disabled", text="Iniciar conversión")
        self._update_convert_button_state()

    def _add_result(
        self, filename: str, target_format: str, success: bool, message: str, output
    ) -> None:
        frame = ctk.CTkFrame(
            self.result_details,
            fg_color="#1f2a3d" if success else "#402828",
            corner_radius=12,
        )
        self._hide_results_placeholder()
        frame.pack(fill="x", padx=6, pady=6)

        status = "✔" if success else "✖"
        title = f"{filename} → {target_format.upper()}"
        detail = self._format_result_detail(success, message, output)

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(10, 0))

        ctk.CTkLabel(
            header,
            text=status,
            width=24,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#2ecc71" if success else "#e74c3c",
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text=title,
            anchor="w",
            font=self.label_font,
            text_color="#ffffff",
        ).pack(side="left", padx=(8, 0))

        open_target = None
        if success:
            if isinstance(output, list) and output:
                open_target = output[0]
            elif isinstance(output, Path):
                open_target = output

        if open_target:
            ctk.CTkButton(
                header,
                text="Abrir",
                width=90,
                height=32,
                fg_color="#3e73e8",
                hover_color="#2f58c7",
                command=lambda p=open_target: self._open_path(p),
            ).pack(side="right")

        ctk.CTkLabel(
            frame,
            text=detail,
            anchor="w",
            font=self.small_font,
            text_color="#d7dbea" if success else "#f0b4b4",
            wraplength=520,
        ).pack(fill="x", padx=12, pady=(6, 12))

    def _format_result_detail(self, success: bool, message: str, output) -> str:
        clean_message = self._clean_message(message)

        if success:
            if isinstance(output, list) and output:
                return f"Se generaron {len(output)} archivos en la carpeta de salida."
            if isinstance(output, Path):
                return f"Archivo resultante: {output.name}"
            return clean_message or "Conversión completada."

        if isinstance(output, Path):
            return f"Error con archivo de salida: {output}"  # debería ser raro
        return clean_message or "Ocurrió un error durante la conversión."

    @staticmethod
    def _clean_message(message: str) -> str:
        return message.encode("ascii", errors="ignore").decode().strip()

    def _set_status(
        self,
        icon: str,
        icon_color: str,
        title: str,
        subtitle: str,
        bg_color: str,
    ) -> None:
        self.result_status_frame.configure(fg_color=bg_color)
        self.result_icon.configure(text=icon, text_color=icon_color)
        self.result_title.configure(text=title)
        self.result_subtitle.configure(text=subtitle)

    def _update_result_status(
        self, success_count: int, total: int, last_successful_file: str
    ) -> None:
        if total == 0:
            self._set_status(
                icon="✔",
                icon_color="#2ecc71",
                title="Convierte un archivo para comenzar",
                subtitle="El progreso aparecerá aquí",
                bg_color="#1f2a3d",
            )
            return

        if success_count == total:
            subtitle = (
                last_successful_file
                if last_successful_file
                else "Todos los archivos se convirtieron correctamente."
            )
            self._set_status(
                icon="✔",
                icon_color="#2ecc71",
                title="¡Conversión exitosa!",
                subtitle=subtitle,
                bg_color="#1f3c2c",
            )
        elif success_count == 0:
            self._set_status(
                icon="✖",
                icon_color="#e74c3c",
                title="No se pudieron convertir los archivos",
                subtitle="Revisa el detalle para más información.",
                bg_color="#412327",
            )
        else:
            self._set_status(
                icon="⚠",
                icon_color="#f1c40f",
                title="Conversión parcial",
                subtitle=f"{success_count} de {total} archivos convertidos.",
                bg_color="#3f341f",
            )

    def _clear_results(self) -> None:
        for widget in self.result_details.winfo_children():
            if widget is self.result_details_placeholder:
                widget.pack_forget()
                continue
            widget.destroy()
        self._hide_results_placeholder()

    def _open_path(self, target) -> None:
        """Abre un archivo o carpeta con la app predeterminada del sistema."""
        try:
            if isinstance(target, list):
                if not target:
                    raise FileNotFoundError("No hay archivos para abrir")
                target = target[0]

            path = Path(target)
            if not path.exists():
                messagebox.showerror("Error", "El archivo ya no existe en disco.")
                return

            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system(f"open '{path}'")
            else:
                os.system(f"xdg-open '{path}'")
        except Exception as exc:  # pragma: no cover - GUI feedback
            messagebox.showerror("Error", f"No fue posible abrir el archivo: {exc}")

    def _hide_results_placeholder(self) -> None:
        if (
            self.result_details_placeholder
            and self.result_details_placeholder.winfo_exists()
        ):
            self.result_details_placeholder.pack_forget()

    def _show_results_placeholder(self) -> None:
        if (
            self.result_details_placeholder
            and self.result_details_placeholder.winfo_exists()
        ):
            self.result_details_placeholder.pack_forget()
            self.result_details_placeholder.pack(pady=12)

    def _clear_file_entries(self) -> None:
        for entry in list(self.files_data):
            entry["frame"].destroy()
        self.files_data.clear()
        for widget in self.file_list.winfo_children():
            if widget is self.file_placeholder:
                widget.pack_forget()
                continue
            widget.destroy()
        self.file_placeholder = None

    def _hide_file_placeholder(self) -> None:
        if self.file_placeholder and self.file_placeholder.winfo_exists():
            self.file_placeholder.pack_forget()

    def _show_file_placeholder(self) -> None:
        if self.file_placeholder and self.file_placeholder.winfo_exists():
            self.file_placeholder.pack_forget()
            self.file_placeholder.pack(pady=20)
        else:
            self.file_placeholder = ctk.CTkLabel(
                self.file_list,
                text="No hay archivos seleccionados.",
                text_color="#9aa0b7",
                font=self.small_font,
            )
            self.file_placeholder.pack(pady=20)

    def _update_convert_button_state(self) -> None:
        if self.files_data:
            self.convert_button.configure(
                state="normal",
                fg_color="#3e73e8",
                hover_color="#2f58c7",
                text="Iniciar conversión",
            )
        else:
            self.convert_button.configure(
                state="disabled",
                fg_color="#243148",
                hover_color="#243148",
                text="Iniciar conversión",
            )

    def open_output_folder(self) -> None:
        output_folder = Path(self.output_dir)
        output_folder.mkdir(parents=True, exist_ok=True)

        try:
            if sys.platform.startswith("win"):
                os.startfile(output_folder)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system(f"open '{output_folder}'")
            else:
                os.system(f"xdg-open '{output_folder}'")
        except Exception as exc:  # pragma: no cover - GUI feedback
            messagebox.showerror("Error", f"No fue posible abrir la carpeta: {exc}")

    def on_close(self) -> None:
        self.destroy()


__all__ = ["MainLayout"]
