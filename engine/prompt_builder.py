"""
engine/prompt_builder.py
========================
Traduce una escena (en espanol) a un prompt tecnico (en ingles)
para los modelos de imagen y video.

MEJORA v0.3: Prompts más cinematográficos y específicos.
Los prompts ahora incluyen:
- Posiciones y planos (wide shot, close-up, etc.)
- Composición (what's in frame, what's not)
- Emociones y atmósfera
- Instrucciones de cámara explícitas
"""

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
    "lluvia": "heavy rain, wet ground", "tormenta": "thunderstorm, dramatic lightning, dark sky",
    "nieve": "snowfall, winter atmosphere", "niebla": "thick fog, misty", "soleado": "bright daylight, golden hour",
    "viento": "strong wind, movement in fabrics",
}

# Estilos cinematográficos mejorados
ESTILO_CINEMATICO = {
    "lighting": "cinematic lighting, dramatic chiaroscuro, volumetric rays",
    "quality": "4K, ultra high detail, professional color grading",
    "composition": "rule of thirds, depth of field, rich textures",
}


def build_character_prompt(nombre: str, ficha: dict, is_in_scene: bool = True) -> str:
    """
    Convierte la ficha de un personaje en un fragmento de prompt.
    Si is_in_scene=True, aparece en el frame. Si False, está ausente.
    """
    if not is_in_scene:
        return f"NO {nombre} in frame"
    
    partes = [f"{nombre}"]
    if ficha.get("descripcion"):
        partes.append(ficha["descripcion"])
    return ", ".join(partes)


def infer_shot_type(escena_texto: str) -> str:
    """
    Heurística simple: adivina el tipo de plano según palabras clave.
    v0.3: Mejora la composición cinematográfica.
    """
    lower = escena_texto.lower()
    if any(w in lower for w in ["entra", "corre", "sale", "camina"]):
        return "wide establishing shot"
    elif any(w in lower for w in ["observa", "mira", "ve", "detalle"]):
        return "close-up"
    elif any(w in lower for w in ["conversación", "hablan", "dice"]):
        return "medium two-shot"
    return "medium shot"


def build_scene_prompt(escena: dict, personajes: dict, escenarios: dict) -> str:
    """
    v0.3: Prompts mejorados con instrucciones cinematográficas explícitas.
    
    Estructura:
    1. Shot type (qué tipo de plano)
    2. Personajes (quién está EN el frame, quién NO)
    3. Escenario (dónde)
    4. Clima y atmósfera
    5. Acción
    6. Instrucciones de cámara
    7. Estilo cinematográfico
    """
    partes = []
    
    # 1. Tipo de plano
    texto_escena = escena.get("texto", "").strip()
    plano = infer_shot_type(texto_escena)
    partes.append(f"A {plano} of")
    
    # 2. Personajes EN FRAME (principales de esta escena)
    personajes_escena = escena.get("personajes", [])
    if personajes_escena:
        chars_in = []
        for nombre in personajes_escena:
            ficha = personajes.get(nombre, {})
            chars_in.append(build_character_prompt(nombre, ficha, is_in_scene=True))
        partes.append(", ".join(chars_in))
    
    # 3. Escenario
    escenarios_escena = escena.get("escenarios", [])
    if escenarios_escena:
        locs = [TRADUCCION_LUGARES.get(l.lower(), l) for l in escenarios_escena]
        partes.append(f"in a {', '.join(locs)}")
    
    # 4. Clima y atmósfera
    clima = escena.get("clima", "")
    if clima:
        partes.append(TRADUCCION_CLIMA.get(clima, clima))
    
    # 5. Acción del guion (primeras líneas)
    if texto_escena:
        resumen = " ".join(texto_escena.split("\n")[:2])[:150]
        partes.append(f". Action: {resumen}")
    else:
        partes.append(".")
    
    # 6. Instrucciones de cámara
    partes.append("Professional cinematography, steady camera work")
    
    # 7. Estilo final
    estilo = f"{ESTILO_CINEMATICO['lighting']}, {ESTILO_CINEMATICO['quality']}"
    partes.append(estilo)
    
    return " ".join(partes)
