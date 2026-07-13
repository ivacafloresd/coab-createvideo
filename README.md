# AI Novel Studio v0.1

Estudio de produccion de novelas visuales con Inteligencia Artificial.
Ejecutable gratis en Google Colab. Codigo abierto (Licencia MIT).

## Que hace esta version (v0.1)

1. Crear y abrir proyectos de novela (guardados en Google Drive).
2. Pegar un guion y analizarlo automaticamente: detecta escenas, personajes, escenarios y clima.
3. Crear fichas de personajes (descripcion + imagen) para mantener consistencia visual.
4. Generar el prompt cinematografico de cada escena automaticamente.
5. Generar una imagen por escena con SDXL-Turbo (modelo gratuito) y guardarla en Drive.

## Como usarlo en Google Colab (paso a paso)

1. Crea una cuenta en GitHub (github.com) si no la tienes.
2. Crea un repositorio llamado `AI-Novel-Studio` y sube todos estos archivos.
3. Abre el archivo `AI_Novel_Studio_Colab.ipynb` en Google Colab.
4. En Colab: menu *Entorno de ejecucion > Cambiar tipo de entorno > T4 GPU*.
5. Ejecuta las 4 celdas en orden. En la celda 2, cambia `TU_USUARIO` por tu usuario de GitHub.
6. Haz clic en el enlace `https://....gradio.live` que aparece al final.

## Estructura del proyecto

```
AI-Novel-Studio/
├── app.py                  # Punto de entrada: arranca la interfaz
├── requirements.txt        # Lista de librerias necesarias
├── AI_Novel_Studio_Colab.ipynb  # Lanzador para Colab
├── ui/
│   └── interface.py        # Interfaz web (Gradio)
├── engine/                 # El "cerebro" del sistema
│   ├── project.py          # Gestor de proyectos (clase Project)
│   ├── script_parser.py    # Analizador de guiones
│   └── prompt_builder.py   # Constructor de prompts
├── models/
│   └── image.py            # Adaptador del modelo de imagenes
└── projects/               # Tus novelas (en Colab apunta a Drive)
```

## Conceptos que aprenderas leyendo este codigo

- **Modulo:** cada archivo `.py` es un modulo; se importa con `from engine.project import Project`.
- **Clase:** un molde para crear objetos. `Project` es una clase; cada novela es un objeto creado con ese molde.
- **Funcion:** bloque reutilizable que recibe datos y devuelve un resultado (`def analyze_script(texto):`).
- **Constructor (`__init__`):** codigo que se ejecuta al crear un objeto.
- **Adaptador:** `models/image.py` envuelve al modelo de IA; cambiar de modelo no rompe el resto.
- **Carga perezosa:** el modelo (varios GB) se carga solo cuando se usa por primera vez.
- **Gradio:** convierte funciones de Python en una pagina web con botones y cajas de texto.

## Hoja de ruta

- v0.1: Base, proyectos, analisis de guion, imagenes (esta version).
- v0.2: Editor de escenas mejorado y fichas de escenarios con imagen.
- v0.3: Generacion de video (Wan2.2 / CogVideoX segun VRAM disponible).
- v0.4: Voces (Kokoro / XTTS).
- v0.5: Musica y exportacion de capitulos completos.
