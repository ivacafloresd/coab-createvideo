"""
engine/project.py
=================
Gestor de Proyectos de AI Novel Studio.

CONCEPTO PARA APRENDER:
Este archivo es un MODULO de Python. Un modulo es simplemente un archivo .py
que agrupa codigo relacionado. Otros archivos pueden usarlo con:
    from engine.project import Project
"""

import json
import shutil
from pathlib import Path
from datetime import datetime

# Carpeta raiz donde viven todas las novelas.
# Path(__file__) es la ruta de ESTE archivo; .parent.parent sube dos niveles
# (de engine/project.py a la raiz del proyecto).
BASE_DIR = Path(__file__).parent.parent
PROJECTS_DIR = BASE_DIR / "projects"

# Subcarpetas que tendra cada novela
SUBFOLDERS = ["guion", "personajes", "escenarios", "escenas",
              "salidas/imagenes", "salidas/videos", "salidas/voces", "salidas/musica"]


class Project:
    """
    CONCEPTO PARA APRENDER:
    Una CLASE es un molde para crear objetos. Cada novela sera un objeto
    de tipo Project, con sus propios datos (self.name, self.path) y sus
    propias acciones (los metodos: save, add_character, etc.).
    """

    def __init__(self, name: str):
        """
        __init__ es el CONSTRUCTOR: se ejecuta al crear el objeto.
        'self' es el propio objeto; asi cada proyecto recuerda sus datos.
        """
        self.name = name.strip()
        self.path = PROJECTS_DIR / self.name
        self.meta_file = self.path / "storyboard.json"
        self.data = {
            "nombre": self.name,
            "creado": datetime.now().isoformat(),
            "guion": "",
            "personajes": {},   # {"Juan": {"edad": "", "descripcion": "", "imagen": ""}}
            "escenarios": {},   # {"Castillo": {"descripcion": "", "imagen": ""}}
            "escenas": [],      # [{"numero": 1, "texto": "...", "personajes": [...]}]
        }

    # ---------- Ciclo de vida ----------

    def create(self):
        """Crea las carpetas del proyecto en disco."""
        if self.path.exists():
            raise FileExistsError(f"El proyecto '{self.name}' ya existe.")
        for sub in SUBFOLDERS:
            (self.path / sub).mkdir(parents=True, exist_ok=True)
        self.save()
        return self

    def save(self):
        """Guarda el estado del proyecto en storyboard.json."""
        self.path.mkdir(parents=True, exist_ok=True)
        with open(self.meta_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, name: str):
        """
        CONCEPTO: un @classmethod crea un objeto de forma alternativa.
        Aqui: en lugar de crear un proyecto vacio, lo carga desde disco.
        """
        p = cls(name)
        if not p.meta_file.exists():
            raise FileNotFoundError(f"No existe el proyecto '{name}'.")
        with open(p.meta_file, "r", encoding="utf-8") as f:
            p.data = json.load(f)
        return p

    @staticmethod
    def list_all():
        """Devuelve la lista de nombres de proyectos existentes."""
        PROJECTS_DIR.mkdir(exist_ok=True)
        return sorted([d.name for d in PROJECTS_DIR.iterdir() if d.is_dir()])

    @staticmethod
    def delete(name: str):
        target = PROJECTS_DIR / name
        if target.exists():
            shutil.rmtree(target)
            return True
        return False

    # ---------- Guion ----------

    def set_script(self, text: str):
        self.data["guion"] = text
        (self.path / "guion" / "guion.txt").write_text(text, encoding="utf-8")
        self.save()

    # ---------- Personajes ----------

    def add_character(self, nombre: str, descripcion: str = "", imagen_path: str = ""):
        """Crea o actualiza la ficha de un personaje."""
        nombre = nombre.strip()
        ficha = self.data["personajes"].get(nombre, {})
        ficha["descripcion"] = descripcion or ficha.get("descripcion", "")
        if imagen_path:
            # Copiamos la imagen dentro del proyecto para no perderla
            destino = self.path / "personajes" / f"{nombre}{Path(imagen_path).suffix}"
            shutil.copy(imagen_path, destino)
            ficha["imagen"] = str(destino)
        self.data["personajes"][nombre] = ficha
        self.save()
        return ficha

    # ---------- Escenarios ----------

    def add_background(self, nombre: str, descripcion: str = "", imagen_path: str = ""):
        nombre = nombre.strip()
        ficha = self.data["escenarios"].get(nombre, {})
        ficha["descripcion"] = descripcion or ficha.get("descripcion", "")
        if imagen_path:
            destino = self.path / "escenarios" / f"{nombre}{Path(imagen_path).suffix}"
            shutil.copy(imagen_path, destino)
            ficha["imagen"] = str(destino)
        self.data["escenarios"][nombre] = ficha
        self.save()
        return ficha

    # ---------- Escenas ----------

    def set_scenes(self, escenas: list):
        self.data["escenas"] = escenas
        self.save()

    def get_scene(self, numero: int):
        for esc in self.data["escenas"]:
            if esc["numero"] == numero:
                return esc
        return None
