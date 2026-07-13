"""
app.py - Punto de entrada de AI Novel Studio.
Ejecutar con:  python app.py
En Colab, share=True genera un enlace publico temporal (*.gradio.live).
"""

from ui.interface import build_app

if __name__ == "__main__":
    app = build_app()
    app.launch(share=True)
