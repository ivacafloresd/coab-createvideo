"""
ui/interface.py
===============
Interfaz web construida con Gradio.

CONCEPTO PARA APRENDER (Gradio):
Gradio convierte funciones de Python en paginas web. Tu defines una
funcion (por ejemplo, crear_proyecto) y la conectas a un boton con
boton.click(funcion, entradas, salidas). Gradio se encarga del HTML,
del servidor web y de darte un enlace publico en Colab.
"""

import gradio as gr
from engine.project import Project
from engine.script_parser import analyze_script
from engine.prompt_builder import build_scene_prompt

# Estado global sencillo: el proyecto abierto actualmente
current = {"project": None}


# ---------------- Funciones conectadas a la interfaz ----------------

def crear_proyecto(nombre):
    if not nombre or not nombre.strip():
        return "Escribe un nombre para el proyecto.", gr.update(choices=Project.list_all())
    try:
        current["project"] = Project(nombre).create()
        return f"Proyecto '{nombre}' creado y abierto.", gr.update(choices=Project.list_all(), value=nombre)
    except FileExistsError as e:
        return str(e), gr.update(choices=Project.list_all())


def abrir_proyecto(nombre):
    if not nombre:
        return "Selecciona un proyecto."
    current["project"] = Project.load(nombre)
    return f"Proyecto '{nombre}' abierto."


def analizar_guion(texto):
    p = current["project"]
    if p is None:
        return "Primero crea o abre un proyecto.", "", "", gr.update(choices=[])
    if not texto.strip():
        return "Pega el guion antes de analizar.", "", "", gr.update(choices=[])

    p.set_script(texto)
    resultado = analyze_script(texto)
    p.set_scenes(resultado["escenas"])

    # Registrar personajes y escenarios detectados (fichas vacias por ahora)
    for nombre in resultado["personajes"]:
        if nombre not in p.data["personajes"]:
            p.add_character(nombre)
    for lugar in resultado["escenarios"]:
        if lugar not in p.data["escenarios"]:
            p.add_background(lugar)

    resumen = (
        f"Analisis completado:\n"
        f"- {len(resultado['escenas'])} escena(s) detectada(s)\n"
        f"- Personajes: {', '.join(resultado['personajes']) or 'ninguno'}\n"
        f"- Escenarios: {', '.join(resultado['escenarios']) or 'ninguno'}"
    )
    lista_escenas = [f"Escena {e['numero']}" for e in resultado["escenas"]]
    return (
        resumen,
        "\n".join(resultado["personajes"]),
        "\n".join(resultado["escenarios"]),
        gr.update(choices=lista_escenas, value=lista_escenas[0] if lista_escenas else None),
    )


def guardar_personaje(nombre, descripcion, imagen):
    p = current["project"]
    if p is None:
        return "Primero crea o abre un proyecto."
    if not nombre.strip():
        return "El personaje necesita un nombre."
    p.add_character(nombre, descripcion, imagen if imagen else "")
    return f"Ficha de '{nombre}' guardada."


def ver_escena(seleccion):
    p = current["project"]
    if p is None or not seleccion:
        return "", ""
    numero = int(seleccion.replace("Escena ", ""))
    escena = p.get_scene(numero)
    if escena is None:
        return "", ""
    detalle = (
        f"Personajes: {', '.join(escena.get('personajes', [])) or '-'}\n"
        f"Escenarios: {', '.join(escena.get('escenarios', [])) or '-'}\n"
        f"Clima: {escena.get('clima') or '-'}\n\n"
        f"{escena['texto']}"
    )
    prompt = build_scene_prompt(escena, p.data["personajes"], p.data["escenarios"])
    return detalle, prompt


def generar_imagen(seleccion, prompt_editado):
    p = current["project"]
    if p is None or not seleccion:
        return None, "Abre un proyecto y selecciona una escena."
    try:
        from models.image import generator
        salida = str(p.path / "salidas" / "imagenes")
        ruta = generator.generate(prompt_editado, salida)
        # Guardamos la ruta en la escena para poder animarla despues
        numero = int(seleccion.replace("Escena ", ""))
        escena = p.get_scene(numero)
        escena["imagen_base"] = ruta
        p.save()
        return ruta, f"Imagen guardada en: {ruta}"
    except Exception as e:
        return None, f"Error al generar: {e}"


def usar_imagen_subida(seleccion, imagen_subida):
    """Permite usar una imagen propia como base de la escena en vez de generarla."""
    p = current["project"]
    if p is None or not seleccion or not imagen_subida:
        return "Abre un proyecto, selecciona una escena y sube una imagen."
    numero = int(seleccion.replace("Escena ", ""))
    escena = p.get_scene(numero)
    escena["imagen_base"] = imagen_subida
    p.save()
    return f"Imagen propia asignada a la Escena {numero}."


def generar_video(seleccion, prompt_editado):
    p = current["project"]
    if p is None or not seleccion:
        return None, "Abre un proyecto y selecciona una escena."
    numero = int(seleccion.replace("Escena ", ""))
    escena = p.get_scene(numero)
    imagen_base = escena.get("imagen_base") if escena else None
    if not imagen_base:
        return None, "Esta escena aun no tiene imagen base. Genera una o sube la tuya primero."
    try:
        from models.video import generator
        salida = str(p.path / "salidas" / "videos")
        ruta, mensaje = generator.generate(prompt_editado, imagen_base, salida)
        return ruta, mensaje
    except Exception as e:
        return None, f"Error al generar video: {e}"


# ---------------- Construccion de la interfaz ----------------

def build_app():
    with gr.Blocks(title="AI Novel Studio", theme=gr.themes.Soft()) as app:
        gr.Markdown("# AI Novel Studio v0.1\nTu estudio de produccion de novelas visuales con IA.")

        with gr.Tab("Proyecto"):
            nombre_nuevo = gr.Textbox(label="Nombre del nuevo proyecto")
            btn_crear = gr.Button("Crear proyecto", variant="primary")
            lista = gr.Dropdown(choices=Project.list_all(), label="Proyectos existentes")
            btn_abrir = gr.Button("Abrir proyecto")
            estado_proy = gr.Textbox(label="Estado", interactive=False)

        with gr.Tab("Guion"):
            texto_guion = gr.Textbox(label="Pega tu guion aqui", lines=15,
                                     placeholder="ESCENA 1\nJuan entra al castillo...")
            btn_analizar = gr.Button("Analizar guion", variant="primary")
            resumen = gr.Textbox(label="Resultado del analisis", lines=5, interactive=False)
            with gr.Row():
                pers_detectados = gr.Textbox(label="Personajes detectados", interactive=False)
                esc_detectados = gr.Textbox(label="Escenarios detectados", interactive=False)

        with gr.Tab("Personajes"):
            pj_nombre = gr.Textbox(label="Nombre")
            pj_desc = gr.Textbox(label="Descripcion (edad, cabello, vestimenta...)",
                                 placeholder="35 anos, cabello negro, chaqueta marron, cicatriz")
            pj_img = gr.Image(label="Imagen principal", type="filepath")
            btn_pj = gr.Button("Guardar personaje", variant="primary")
            estado_pj = gr.Textbox(label="Estado", interactive=False)

        with gr.Tab("Escenas"):
            selector = gr.Dropdown(choices=[], label="Selecciona una escena")
            detalle = gr.Textbox(label="Detalle de la escena", lines=8, interactive=False)
            prompt_box = gr.Textbox(label="Prompt generado (puedes editarlo)", lines=4)

            with gr.Row():
                btn_img = gr.Button("1) Generar imagen (SDXL-Turbo)", variant="primary")
                imagen_propia = gr.Image(label="...o sube tu propia imagen", type="filepath")
            imagen_out = gr.Image(label="Imagen base de la escena")
            estado_img = gr.Textbox(label="Estado imagen", interactive=False)

            gr.Markdown("---")
            btn_video = gr.Button("2) Generar video (anima la imagen base)", variant="primary")
            video_out = gr.Video(label="Resultado")
            estado_video = gr.Textbox(label="Estado video", interactive=False)

        # Conexiones boton -> funcion
        btn_crear.click(crear_proyecto, [nombre_nuevo], [estado_proy, lista])
        btn_abrir.click(abrir_proyecto, [lista], [estado_proy])
        btn_analizar.click(analizar_guion, [texto_guion],
                           [resumen, pers_detectados, esc_detectados, selector])
        btn_pj.click(guardar_personaje, [pj_nombre, pj_desc, pj_img], [estado_pj])
        selector.change(ver_escena, [selector], [detalle, prompt_box])
        btn_img.click(generar_imagen, [selector, prompt_box], [imagen_out, estado_img])
        imagen_propia.change(usar_imagen_subida, [selector, imagen_propia], [estado_img])
        btn_video.click(generar_video, [selector, prompt_box], [video_out, estado_video])

    return app
