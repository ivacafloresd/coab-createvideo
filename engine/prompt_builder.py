"""
engine/prompt_builder.py
========================
Traduce una escena (en espanol) a un prompt tecnico (en ingles)
para los modelos de imagen y video.

Los modelos como FLUX, SDXL o Wan2.2 entienden mejor el ingles,
por eso el prompt final se construye en ingles.
"""

# Diccionario simple espanol -> ingles para elementos comunes
TRADUCCION_LUGARES = {
    "castillo": "medieval castle", "bosque": "dark forest", "ciudad": "city",
    "pueblo": "small village", "playa": "beach", "montaña": "mountains",
    "montana": "mountains", "iglesia": "old church", "templo": "ancient temple",
    "casa": "house", "habitación": "room interior", "habitacion": "room interior",
    "calle": "street", "plaza": "town square", "mercado": "marketplace",
    "río": "river", "rio": "river", "lago": "lake", "cueva": "cave",
    "torre": "tall tower", "palacio": "royal palace", "jardín": "garden",
    "jardin": "garden", "puente": "stone bridge", "barco": "ship",
    "taberna": "tavern", "trono": "throne room", "salón": "great hall",
    "salon": "great hall",
}

TRADUCCION_CLIMA = {
    "lluvia": "heavy rain", "tormenta": "thunderstorm, lightning",
    "nieve": "snowfall", "niebla": "thick fog", "soleado": "bright sunlight",
    "viento": "strong wind",
}

ESTILO_BASE = "cinematic, realistic, dramatic lighting, high detail, 4K"


def build_character_prompt(nombre: str, ficha: dict) -> str:
    """Convierte la ficha de un personaje en un fragmento de prompt."""
    partes = [f"character named {nombre}"]
    if ficha.get("descripcion"):
        partes.append(ficha["descripcion"])
    return ", ".join(partes)


def build_scene_prompt(escena: dict, personajes: dict, escenarios: dict) -> str:
    """
    Construye el prompt final de una escena combinando:
    - Los personajes detectados (con sus fichas para consistencia visual)
    - El escenario y su traduccion
    - El clima
    - El estilo cinematografico base
    """
    partes = ["A cinematic scene."]

    # Personajes con su memoria de ficha
    for nombre in escena.get("personajes", []):
        ficha = personajes.get(nombre, {})
        partes.append(build_character_prompt(nombre, ficha))

    # Escenario
    for lugar in escena.get("escenarios", []):
        lugar_en = TRADUCCION_LUGARES.get(lugar.lower(), lugar)
        partes.append(f"location: {lugar_en}")

    # Clima
    clima = escena.get("clima", "")
    if clima:
        partes.append(TRADUCCION_CLIMA.get(clima, clima))

    # Accion resumida (primeras lineas del texto de la escena)
    texto = escena.get("texto", "").strip()
    if texto:
        resumen = " ".join(texto.split("\n")[:3])[:200]
        partes.append(f"action: {resumen}")

    partes.append(ESTILO_BASE)
    return ". ".join(partes)
