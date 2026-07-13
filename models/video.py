"""
models/video.py
================
Adaptador del modelo de Image-to-Video (Wan2.1-I2V-14B, familia Wan2.2).

CONCEPTO PARA APRENDER (deteccion automatica de recursos):
Antes de cargar el modelo, preguntamos a PyTorch cuanta VRAM esta libre
en la GPU (torch.cuda.mem_get_info). Con ese dato decidimos:
  - si activar 'offloading' (mover partes del modelo a RAM normal)
  - que resolucion y cuantos frames generar

Esto es lo que llamamos una decision "adaptativa": el mismo codigo
se comporta distinto en un T4 gratuito que en una A100 de pago,
sin que el usuario tenga que configurar nada a mano.
"""

from pathlib import Path
from datetime import datetime

MODEL_ID = "Wan-AI/Wan2.1-I2V-14B-480P-Diffusers"


def get_free_vram_gb() -> float:
    """
    Devuelve la VRAM libre en GB, o 0.0 si no hay GPU.
    torch.cuda.mem_get_info() devuelve (bytes_libres, bytes_totales).
    """
    import torch
    if not torch.cuda.is_available():
        return 0.0
    libres, _total = torch.cuda.mem_get_info()
    return libres / (1024 ** 3)


def choose_config(vram_gb: float) -> dict:
    """
    Decide los parametros de generacion segun la VRAM libre detectada.
    Estos umbrales son conservadores (dejamos margen para el resto del
    sistema: Gradio, el modelo de imagenes, etc.)
    """
    if vram_gb >= 20:
        # A100 40GB, L4 24GB con margen: sin offloading, mas calidad
        return {"offload": False, "height": 480, "width": 832,
                "num_frames": 81, "steps": 40, "nota": "Alta calidad (GPU amplia detectada)"}
    elif vram_gb >= 8:
        # T4 gratuito (~15 GB libres tipicamente): offloading obligatorio
        return {"offload": True, "height": 480, "width": 832,
                "num_frames": 49, "steps": 25, "nota": "Modo ahorro de VRAM (offloading activado, T4 tipico)"}
    else:
        return {"offload": True, "height": 320, "width": 576,
                "num_frames": 25, "steps": 20, "nota": "VRAM muy limitada: clip corto de baja resolucion"}


class VideoGenerator:
    def __init__(self):
        self.pipe = None
        self.config = None

    def _load(self):
        if self.pipe is not None:
            return

        import torch
        from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
        from transformers import CLIPVisionModel

        vram_libre = get_free_vram_gb()
        self.config = choose_config(vram_libre)

        image_encoder = CLIPVisionModel.from_pretrained(
            MODEL_ID, subfolder="image_encoder", torch_dtype=torch.float32
        )
        vae = AutoencoderKLWan.from_pretrained(MODEL_ID, subfolder="vae", torch_dtype=torch.float32)
        self.pipe = WanImageToVideoPipeline.from_pretrained(
            MODEL_ID, vae=vae, image_encoder=image_encoder, torch_dtype=torch.bfloat16
        )

        if self.config["offload"]:
            # enable_model_cpu_offload mueve cada bloque a la GPU solo
            # cuando se necesita, y lo regresa a RAM despues. Mas lento,
            # pero permite correr un modelo grande en poca VRAM.
            self.pipe.enable_model_cpu_offload()
        else:
            self.pipe = self.pipe.to("cuda")

    def generate(self, prompt: str, imagen_path: str, output_dir: str) -> tuple:
        """
        Genera un video a partir de una imagen inicial + un prompt.
        Devuelve (ruta_del_video, mensaje_informativo).
        """
        from diffusers.utils import export_to_video, load_image

        self._load()
        cfg = self.config
        imagen = load_image(imagen_path)
        imagen = imagen.resize((cfg["width"], cfg["height"]))

        resultado = self.pipe(
            image=imagen,
            prompt=prompt,
            height=cfg["height"],
            width=cfg["width"],
            num_frames=cfg["num_frames"],
            num_inference_steps=cfg["steps"],
            guidance_scale=5.0,
        )
        frames = resultado.frames[0]

        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        nombre = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        ruta = out / nombre
        export_to_video(frames, str(ruta), fps=16)

        duracion = round(cfg["num_frames"] / 16, 1)
        mensaje = f"{cfg['nota']} · {cfg['width']}x{cfg['height']} · ~{duracion}s"
        return str(ruta), mensaje


# Instancia unica compartida (igual patron que ImageGenerator)
generator = VideoGenerator()
