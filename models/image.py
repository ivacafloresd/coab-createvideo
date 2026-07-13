"""
models/image.py
===============
Adaptador del modelo de imagenes.

v0.3: Cambio de SDXL-Turbo a SDXL completo.
- Turbo: ultra rapido (2-3 seg) pero baja calidad
- SDXL completo: mejor calidad (30-60 seg) y sigue siendo rapido para T4 con optimizaciones

OPTIMIZACIONES PARA T4:
- fp16 (half precision): reduce VRAM de 12GB a 6-8GB
- enable_attention_slicing: reduce pico de VRAM durante inferencia
- enable_vae_tiling: procesa imagen en tiles para ahorrar memoria
"""

from pathlib import Path
from datetime import datetime

MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"


class ImageGenerator:
    def __init__(self):
        self.pipe = None

    def _load(self):
        """Carga SDXL completo con optimizaciones para T4."""
        if self.pipe is not None:
            return
        
        import torch
        from diffusers import StableDiffusionXLPipeline

        device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if device == "cuda" else torch.float32

        # Cargar con fp16 (usar memoria reducida)
        self.pipe = StableDiffusionXLPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=dtype,
            variant="fp16" if device == "cuda" else None,
            use_safetensors=True
        )

        # Optimizaciones para T4 (15GB VRAM)
        self.pipe.enable_attention_slicing()      # Procesa atencion en bloques
        self.pipe.enable_vae_tiling()              # Procesa VAE en tiles

        if device == "cuda":
            self.pipe.enable_model_cpu_offload()   # Offload a CPU cuando no se usa

        self.pipe = self.pipe.to(device)

    def generate(self, prompt: str, output_dir: str) -> str:
        """
        Genera una imagen de ALTA CALIDAD desde un prompt.
        Tarda ~30-60 segundos pero el resultado es mucho mejor.
        """
        self._load()

        # SDXL completo: 25-30 pasos es buen balance
        # guidance_scale=7.5 es el default recomendado (vs 0.0 en Turbo)
        imagen = self.pipe(
            prompt=prompt,
            num_inference_steps=30,
            guidance_scale=7.5
        ).images[0]

        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        nombre = f"img_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        ruta = out / nombre
        imagen.save(ruta)
        return str(ruta)


# Instancia unica compartida por toda la aplicacion
generator = ImageGenerator()
