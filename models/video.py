"""
models/video.py
================
Adaptador del modelo de Image-to-Video (CogVideoX-2B, v0.3).

v0.3: Cambio de Wan2.1-I2V a CogVideoX-2B.
- Wan2.1-I2V-14B: 37.6 GB (NO CABE en T4 gratuito)
- CogVideoX-2B: 4-6 GB (FUNCIONA bien en T4)

CogVideoX es:
✅ 10x más ligero que Wan2.1
✅ Mantiene buena calidad de video
✅ Soporta Image-to-Video (I2V)
✅ Genera video a 480p-720p según VRAM
"""

from pathlib import Path
from datetime import datetime

MODEL_ID = "THUDM/CogVideoX-2b"  # Modelo ligero, apto para T4 gratuito


def get_free_vram_gb() -> float:
    """
    Devuelve la VRAM libre en GB, o 0.0 si no hay GPU.
    """
    import torch
    if not torch.cuda.is_available():
        return 0.0
    libres, _total = torch.cuda.mem_get_info()
    return libres / (1024 ** 3)


def choose_config(vram_gb: float) -> dict:
    """
    Decide parámetros según VRAM libre detectada.
    CogVideoX es mucho más eficiente que Wan2.1.
    """
    if vram_gb >= 12:
        # A100 o L4: sin offloading
        return {
            "offload": False,
            "height": 480,
            "width": 848,
            "num_frames": 49,
            "steps": 50,
            "nota": "Alta calidad (GPU amplia detectada)"
        }
    elif vram_gb >= 6:
        # T4 gratuito (~15GB, pero necesitamos margen)
        return {
            "offload": True,
            "height": 480,
            "width": 848,
            "num_frames": 49,
            "steps": 30,
            "nota": "Modo T4 (offloading activado, clip de ~3-4 segundos)"
        }
    else:
        # VRAM muy limitada
        return {
            "offload": True,
            "height": 320,
            "width": 576,
            "num_frames": 25,
            "steps": 20,
            "nota": "VRAM muy limitada (clip corto de baja resolucion)"
        }


class VideoGenerator:
    def __init__(self):
        self.pipe = None
        self.config = None

    def _load(self):
        if self.pipe is not None:
            return

        import torch
        from diffusers import CogVideoXImageToVideoPipeline
        from diffusers.utils import export_to_video

        vram_libre = get_free_vram_gb()
        self.config = choose_config(vram_libre)

        dtype = torch.bfloat16
        device = "cuda"

        self.pipe = CogVideoXImageToVideoPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=dtype
        )

        if self.config["offload"]:
            # Offloading para T4: mueve modelos entre GPU y CPU
            self.pipe.enable_model_cpu_offload()
        else:
            self.pipe = self.pipe.to(device)

    def generate(self, prompt: str, imagen_path: str, output_dir: str) -> tuple:
        """
        Genera un video a partir de una imagen inicial + prompt.
        Devuelve (ruta_del_video, mensaje_informativo).
        
        Nota: CogVideoX es mucho más rápido que Wan2.1 (~5-15 min en T4 vs ~60+ min).
        """
        from diffusers.utils import export_to_video, load_image

        self._load()
        cfg = self.config

        # Cargar y redimensionar imagen
        imagen = load_image(imagen_path)
        imagen = imagen.resize((cfg["width"], cfg["height"]))

        # Generar video
        resultado = self.pipe(
            prompt=prompt,
            image=imagen,
            num_inference_steps=cfg["steps"],
            num_videos_per_prompt=1,
            height=cfg["height"],
            width=cfg["width"],
            num_frames=cfg["num_frames"],
        )

        frames = resultado.frames[0]

        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        nombre = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        ruta = out / nombre
        export_to_video(frames, str(ruta), fps=8)

        duracion = round(cfg["num_frames"] / 8, 1)
        mensaje = f"{cfg['nota']} · {cfg['width']}x{cfg['height']} · ~{duracion}s"
        return str(ruta), mensaje


# Instancia unica compartida
generator = VideoGenerator()
