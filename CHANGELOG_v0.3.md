# AI Novel Studio v0.3 - Cambios principales

## 🎬 Mejoras en generación de imagen

### Cambio: SDXL-Turbo → SDXL completo
- **Antes:** Imágenes rápidas (2-3 seg) pero baja calidad
- **Ahora:** Imágenes de alta calidad (30-60 seg) optimizadas para T4
- **Optimizaciones:**
  - fp16 (half precision) para reducir VRAM
  - Attention slicing para procesar en bloques
  - VAE tiling para tiles de imagen
  - CPU offload automático

**Resultado:** Imágenes mucho más detalladas y cinematográficas en el mismo T4.

---

## 🎥 Mejoras en generación de video

### Cambio: Wan2.1-I2V → CogVideoX-2B
- **Antes:** Wan2.1-I2V-14B (37.6 GB) → NO CABE en T4, timeout, error
- **Ahora:** CogVideoX-2B (4-6 GB) → FUNCIONA perfectamente en T4
- **Ventajas:**
  - 10x más ligero (6 GB vs 37.6 GB)
  - Sigue siendo de buena calidad
  - Video generado en 5-15 minutos (vs 60+ minutos en Wan2.1)
  - Selecciona automáticamente resolución según VRAM disponible

**Resultado:** Video funcional en Colab T4 gratuito sin timeouts.

---

## 📝 Mejoras en generación de prompts (v0.3)

### Nueva arquitectura de prompts más cinematográfica

#### Antes:
```
A cinematic scene. character named Juan. location: medieval castle. 
location: throne room. thunderstorm, lightning. action: Juan entra lentamente 
al castillo...
```

#### Ahora:
```
A wide establishing shot of Juan, Ana in a medieval castle, throne room.
Thunderstorm, dramatic lightning, dark sky. Action: Juan entra lentamente 
al castillo. Professional cinematography, steady camera work. 
Cinematic lighting, dramatic chiaroscuro, volumetric rays, 4K, ultra high detail
```

**Cambios técnicos:**
- ✅ Tipo de plano automático (wide shot, close-up, medium two-shot)
- ✅ Composición explícita (qué está EN frame, qué NO)
- ✅ Instrucciones de cámara
- ✅ Atmósfera y clima mejorados
- ✅ Descripción de acción más coherente

**Resultado:** Imágenes y videos más fieles al guion original.

---

## 📊 Tabla de rendimiento

| Aspecto | v0.2 | v0.3 | Mejora |
|---------|------|------|--------|
| **Imagen** | SDXL-Turbo 2-3s | SDXL 30-60s | Calidad ↑↑↑ |
| **Video** | Wan2.1 37.6GB ❌ | CogVideoX 6GB ✅ | Funciona en T4 |
| **Tiempo video** | 60+ min timeout | 5-15 min | 4-10x más rápido |
| **Prompts** | Genéricos | Cinematográficos | Fidelidad ↑↑ |

---

## 🚀 Uso en Colab (v0.3)

No cambió el flujo de usuario. Sigue siendo:
1. Crear proyecto
2. Pegar guion
3. Generar imagen (ahora más detallada)
4. Generar video (ahora funciona sin error)

---

## 📋 Cambios internos para desarrolladores

### Archivos modificados:
- `engine/prompt_builder.py` → Prompts cinematográficos + `infer_shot_type()`
- `models/image.py` → SDXL completo con optimizaciones
- `models/video.py` → CogVideoX-2B con detección automática de VRAM
- `requirements.txt` → Actualizadas dependencias (diffusers ≥0.31)

### Compatibilidad:
- ✅ Sigue siendo compatible con interfaz Gradio existente
- ✅ No requiere cambios en `ui/interface.py`
- ✅ No requiere cambios en `engine/script_parser.py`
- ✅ Funciona en Colab sin modificación de notebook

---

## 🔮 Próximos pasos (v0.4+)

- [ ] Soporte para DOCX/PDF en importación de guiones
- [ ] Detector de clima mejorado con IA (Llama 2 1B)
- [ ] Generación de voces (Kokoro / XTTS)
- [ ] Exportación de capítulos completos (video + voz + música)
- [ ] Editor de fichas de personajes mejorado
- [ ] Storyboard visual interactivo
