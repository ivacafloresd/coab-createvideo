"""
app.py - Punto de entrada de AI Novel Studio.
Ejecutar con:  python app.py
En Colab, share=True genera un enlace publico temporal (*.gradio.live).
"""

from pathlib import Path
from ui.interface import build_app

if __name__ == "__main__":
    app = build_app()
    # Calcular la ruta base y permitir que Gradio sirva archivos desde la carpeta de proyectos
    # Esto es necesario porque Gradio 6.0+ tiene restricciones de seguridad
    base_dir = Path(__file__).parent
    projects_dir = str(base_dir / "projects")
    
    app.launch(share=True, allowed_paths=[projects_dir])
