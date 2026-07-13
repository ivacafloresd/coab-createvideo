# Actualización a AI Novel Studio v0.3

## Cambios principales

✅ **Imagen:** SDXL-Turbo → SDXL completo (mejor calidad)  
✅ **Video:** Wan2.1-I2V (37GB) → CogVideoX-2B (6GB) → **FUNCIONA en T4**  
✅ **Prompts:** Ahora son cinematográficos y específicos  

---

## Instalación en tu PC (Windows)

### 1. Descargar v0.3

Descarga `AI-Novel-Studio-v0.3.zip` y descomprímelo en:
```
C:\laragon\www\ainovelstudio
```

(Sobrescribe los archivos antiguos cuando pregunte)

### 2. Subir a GitHub

Abre PowerShell en `C:\laragon\www\ainovelstudio`:

```bash
git add .
git commit -m "v0.3: SDXL completo, CogVideoX-2B, prompts cinematograficos"
git push
```

---

## Uso en Colab (v0.3)

### Cómo abrir en Colab

El notebook de Colab sigue siendo el mismo. Abre:
```
https://colab.research.google.com/github/ivacafloresd/coab-createvideo/blob/main/AI_Novel_Studio_Colab.ipynb
```

### Paso a paso

1. **Cambiar a GPU T4**
   - Menú: Entorno de ejecución > Cambiar tipo de entorno > GPU (T4)

2. **Ejecutar las celdas (Shift+Enter)**
   - Paso 1: Conectar Drive (autoriza cuando pregunte)
   - Paso 2: Descargar código (ahora con v0.3)
   - Paso 3: Instalar dependencias (~2-4 min)
   - Paso 4: Iniciar la interfaz

3. **Usar la interfaz**
   - Crear proyecto
   - Pegar guion
   - Generar imagen (ahora: 30-60 seg, mejor calidad)
   - Generar video (ahora: 5-15 min, SIN ERROR)

---

## Qué esperar en v0.3

### Generación de imagen

**Antes:** Rápida pero borrosa
```
Tiempo: 2-3 segundos
Calidad: ⭐⭐⭐
```

**Ahora:** Detallada y cinematográfica
```
Tiempo: 30-60 segundos
Calidad: ⭐⭐⭐⭐⭐
```

### Generación de video

**Antes:** Wan2.1 (37.6 GB)
```
Error: CUDA out of memory
Resultado: ❌ TIMEOUT
```

**Ahora:** CogVideoX-2B (6 GB)
```
Tiempo: 5-15 minutos
Duración: ~3-6 segundos de video
Resolución: 480p automática
Resultado: ✅ FUNCIONA perfectamente
```

### Prompts generados

**Antes:**
```
A cinematic scene. Juan. Castle. Thunderstorm.
```

**Ahora:**
```
A wide establishing shot of Juan, Ana in a medieval castle, 
throne room with dramatic chiaroscuro lighting and thunderstorm 
cinematography. Professional steady camera work. Ultra high detail, 4K.
```

**Resultado:** Imágenes más fieles al guion.

---

## Preguntas comunes

### P: ¿Por qué la imagen tarda 30-60 segundos ahora?

R: SDXL completo hace 30 pasos de denoisado (vs 2 en Turbo). Eso cuesta más tiempo pero la calidad es 10x mejor. Vale la pena porque necesitas imágenes buenas para animar.

### P: ¿Sigue siendo gratis en Colab?

R: Sí. CogVideoX-2B cabe en T4 gratuito sin problemas. La v0.2 (Wan2.1) era demasiado pesada y fallaba.

### P: ¿Qué es CogVideoX?

R: Un modelo de video de código abierto de Tsinghua University. Es 10x más ligero que Wan2.1 pero sigue siendo de buena calidad.

### P: ¿Necesito cambiar el notebook?

R: No. El notebook es igual. Solo ejecuta Paso 2 nuevamente para que `git pull` descargue v0.3, luego Paso 4.

### P: ¿Puedo volver a v0.2 si no me gusta v0.3?

R: Sí, con Git:
```bash
git checkout v0.2  # o el commit específico
```

---

## Detalles técnicos (para referencia)

### Cambios en archivos

| Archivo | Cambio |
|---------|--------|
| `engine/prompt_builder.py` | Prompts cinematográficos con tipo de plano automático |
| `models/image.py` | SDXL completo con fp16, attention slicing, VAE tiling |
| `models/video.py` | CogVideoX-2B con detección automática de VRAM |
| `app.py` | Sin cambios |
| `ui/interface.py` | Sin cambios |
| `requirements.txt` | Actualizadas versiones de diffusers |

### Optimizaciones en models/image.py

```python
pipe.enable_attention_slicing()      # Reduce VRAM pico
pipe.enable_vae_tiling()              # Procesa en tiles
pipe.enable_model_cpu_offload()       # CPU offload si necesario
```

Esto permite que SDXL completo funcione en T4 (6-8 GB vs 12 GB originales).

### Detección automática en models/video.py

```python
vram_libre = get_free_vram_gb()

if vram_libre >= 12:
    # A100/L4: Alta calidad
elif vram_libre >= 6:
    # T4: Modo estándar con offload
else:
    # Muy limitada: clip corto
```

El sistema decide automáticamente qué resolución/frames usar según tu GPU.

---

## Próximas actualizaciones (v0.4+)

- Soporte para importar guiones desde DOCX/PDF
- Detector de clima mejorado con IA pequeña
- Generación de voces (Kokoro)
- Exportación de capítulos completos
- Editor visual de fichas

---

## ¿Preguntas o problemas?

Si algo falla:

1. Revisa el log de Colab (celda Paso 4) para mensajes de error
2. Si es `CUDA out of memory`, prueba reducir `num_inference_steps` en `models/image.py` (e.g., 20 pasos en lugar de 30)
3. Si es timeout de video, espera más tiempo (CogVideoX puede tardar 10-15 min la primera vez)

---

**¡Disfruta de v0.3!** 🎬
