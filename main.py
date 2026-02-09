import customtkinter as ctk

from core.engine import ConverterEngine
from ui import MainLayout


def main() -> None:
    """Punto de entrada principal usando CustomTkinter."""

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")

    engine = ConverterEngine()

    try:
        print("=" * 60)
        print("OBITO CONVERTER - INICIADO")
        print("=" * 60)
        print(f"Directorio de salida: {engine.output_dir}")
        print("Motores disponibles:")
        for motor, status in engine.check_engines().items():
            estado = "OK" if status else "No disponible"
            print(f"   {motor}: {estado}")
        print("=" * 60)
    except UnicodeEncodeError:
        pass

    app = MainLayout(engine)
    app.mainloop()


if __name__ == "__main__":
    main()
