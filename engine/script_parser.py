"""
engine/script_parser.py
=======================
Analizador de guiones: divide el texto en escenas y detecta
personajes y escenarios automaticamente.

CONCEPTO PARA APRENDER:
Aqui usamos FUNCIONES (def). Una funcion recibe datos de entrada
(parametros), hace un trabajo y devuelve un resultado (return).
A diferencia de una clase, no guarda estado: entra texto, salen escenas.
"""

import re

# Palabras que empiezan con mayuscula pero NO son personajes
STOPWORDS = {
    "El", "La", "Los", "Las", "Un", "Una", "Unos", "Unas", "Se", "Su", "Sus",
    "Escena", "ESCENA", "Y", "En", "De", "Del", "Al", "Ambos", "Ambas",
    "Aparece", "Entra", "Sale", "Mira", "Escucha", "Luego", "Despues",
    "Mientras", "Cuando", "Pero", "Todos", "Tres", "Dos", "Corre", "Camina",
    "Habla", "Dice", "Grita", "Llora", "Rie", "Interior", "Exterior",
    "Dia", "Noche", "Amanecer", "Atardecer", "Fin", "Corte", "Fundido",
}

# Escenarios comunes que buscamos en el texto (en minusculas)
LUGARES_CONOCIDOS = [
    "castillo", "bosque", "ciudad", "pueblo", "playa", "montana", "montaña",
    "desierto", "iglesia", "templo", "casa", "habitacion", "habitación",
    "calle", "plaza", "mercado", "rio", "río", "lago", "cueva", "torre",
    "palacio", "jardin", "jardín", "campo", "puente", "puerto", "barco",
    "taberna", "posada", "prision", "prisión", "trono", "salon", "salón",
]

CLIMAS = {
    "lluvia": ["lluvia", "llueve", "lloviendo"],
    "tormenta": ["tormenta", "trueno", "relampago", "relámpago", "rayo"],
    "nieve": ["nieve", "nevando", "nevada"],
    "niebla": ["niebla", "neblina", "bruma"],
    "soleado": ["sol brillante", "soleado", "dia claro"],
    "viento": ["viento", "ventisca"],
}


def split_scenes(texto: str) -> list:
    """
    Divide el guion en escenas.
    Regla 1: si hay encabezados 'ESCENA 1', 'Escena 2:', los usa.
    Regla 2: si no hay encabezados, todo el texto es una sola escena.
    """
    patron = re.compile(r"^\s*ESCENA\s+(\d+)\s*[:.\-]?\s*$", re.IGNORECASE | re.MULTILINE)
    partes = patron.split(texto)

    escenas = []
    if len(partes) > 1:
        # partes = [texto_previo, "1", contenido1, "2", contenido2, ...]
        for i in range(1, len(partes), 2):
            numero = int(partes[i])
            contenido = partes[i + 1].strip() if i + 1 < len(partes) else ""
            if contenido:
                escenas.append({"numero": numero, "texto": contenido})
    else:
        limpio = texto.strip()
        if limpio:
            escenas.append({"numero": 1, "texto": limpio})
    return escenas


def detect_characters(texto: str) -> list:
    """
    Detecta posibles personajes: palabras con mayuscula inicial que
    aparecen dentro de las oraciones (no solo al inicio) o se repiten.
    Es una heuristica: la interfaz permitira corregir manualmente.
    """
    candidatos = {}
    for match in re.finditer(r"\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\b", texto):
        palabra = match.group(1)
        if palabra in STOPWORDS:
            continue
        inicio_oracion = match.start() == 0 or texto[max(0, match.start() - 2):match.start()].strip() in ("", ".", "!", "?", ":")
        info = candidatos.setdefault(palabra, {"total": 0, "en_medio": 0})
        info["total"] += 1
        if not inicio_oracion:
            info["en_medio"] += 1

    # v0.1: aceptamos todos los candidatos que no sean stopwords.
    # Es preferible detectar de mas (el usuario corrige en la interfaz)
    # que dejar personajes fuera.
    return sorted(candidatos.keys())


def detect_backgrounds(texto: str) -> list:
    """Busca escenarios conocidos dentro del texto."""
    texto_lower = texto.lower()
    encontrados = [lugar.capitalize() for lugar in LUGARES_CONOCIDOS if lugar in texto_lower]
    # Eliminar duplicados por tildes (Rio/Río) manteniendo orden
    unicos = []
    for e in encontrados:
        if e not in unicos:
            unicos.append(e)
    return unicos


def detect_weather(texto: str) -> str:
    texto_lower = texto.lower()
    for clima, palabras in CLIMAS.items():
        if any(p in texto_lower for p in palabras):
            return clima
    return ""


def analyze_script(texto: str) -> dict:
    """
    Funcion principal: recibe el guion completo y devuelve el analisis.
    Este es el 'Director' automatico de la version 0.1.
    """
    escenas = split_scenes(texto)
    todos_personajes = set()
    todos_escenarios = set()

    # Detectamos personajes en TODO el guion (mas contexto = mejor deteccion)
    personajes_globales = detect_characters(texto)

    for escena in escenas:
        # Un personaje pertenece a la escena si su nombre aparece en ella
        # (sin importar mayusculas: 'el rey' tambien cuenta para 'Rey')
        texto_esc = escena["texto"].lower()
        escena["personajes"] = [
            pj for pj in personajes_globales
            if re.search(r"\b" + re.escape(pj.lower()) + r"\b", texto_esc)
        ]
        escena["escenarios"] = detect_backgrounds(escena["texto"])
        escena["clima"] = detect_weather(escena["texto"])
        escena["duracion_sugerida"] = 8  # segundos, por defecto
        todos_personajes.update(escena["personajes"])
        todos_escenarios.update(escena["escenarios"])

    return {
        "escenas": escenas,
        "personajes": sorted(todos_personajes),
        "escenarios": sorted(todos_escenarios),
    }
