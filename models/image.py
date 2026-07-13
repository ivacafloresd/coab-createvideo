"""
models/image.py
===============
Adaptador del modelo de imagenes.

CONCEPTO PARA APRENDER (patron Adaptador):
Este archivo 'envuelve' al modelo de IA. Si manana cambiamos SDXL-Turbo
por FLUX, solo modificamos ESTE archivo; el resto del sistema no se toca.

CONCEPTO (carga perezosa / lazy loading):
El modelo pesa varios GB. No lo cargamos al iniciar la app, sino la
primera vez que el usuario pide generar una imagen.
"""

from pathlib import Path
from datetime import datetime

MODEL_ID = "stabilityai/sdxl-turbo"   # Modelo gratuito, rapido, apto para GPU T4


class ImageGenerator:
    def __init__(self):
        self.pipe = None  # Aqui vivira el modelo cuando se cargue

    def _load(self):
        """Carga el modelo solo una vez (la primera llamada)."""
        if self.pipe is not None:
            return
        import torch
        from diffusers import AutoPipelineForText2Image

        device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if device == "cuda" else torch.float32

        self.pipe = AutoPipelineForText2Image.from_pretrained(
            MODEL_ID, torch_dtype=dtype, variant="fp16" if device == "cuda" else None
        )
        self.pipe = self.pipe.to(device)

    def generate(self, prompt: str, output_dir: str) -> str:
        """
        Genera una imagen desde un prompt y la guarda en output_dir.
        Devuelve la ruta del archivo PNG creado.
        """
        self._load()
        # SDXL-Turbo esta disenado para 1-4 pasos y guidance_scale=0.0
        imagen = self.pipe(prompt=prompt, num_inference_steps=2, guidance_scale=0.0).images[0]

        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        nombre = f"img_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        ruta = out / nombre
        imagen.save(ruta)
        return str(ruta)


# Instancia unica compartida por toda la aplicacion
generator = ImageGenerator()
