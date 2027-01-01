"""Funciones comunes para producir la biblioteca de imágenes de escape-room-evaluable.

Dependencias: Pillow, numpy, scipy y PyYAML. ComfyUI ya las trae, así que lo más
sencillo es usar su Python: ~/IA/ComfyUI/.venv/bin/python scripts/<script>.py
"""
import hashlib
import json
import os
import re
import sys

import yaml

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# La biblioteca vive en la skill que crea los juegos, para que esa skill se pueda instalar sola.
BIBLIOTECA = os.path.abspath(os.path.expanduser(os.environ.get(
    "BIBLIOTECA_ESCAPE", os.path.join(os.path.dirname(SKILL), "escape-room-evaluable", "assets", "biblioteca"))))
VERSION_CATALOGO = 1  # formato descrito en escape-room-evaluable/references/biblioteca.md
MODELO = "flux-2-klein-4b-fp8"

# Tamaño al generar, tamaño al entregar (None = igual), carpeta y prefijo del archivo final.
TIPOS = {
    "sala": dict(genera=(1536, 864), entrega=(1536, 864), carpeta="salas", prefijo="sala-", transparente=False),
    "personaje": dict(genera=(832, 1216), entrega=(832, 1216), carpeta="personajes", prefijo="", transparente=True),
    "objeto": dict(genera=(1024, 1024), entrega=(512, 512), carpeta="objetos", prefijo="objeto-", transparente=True),
    "detalle": dict(genera=(1024, 1024), entrega=None, carpeta="objetos", prefijo="detalle-", transparente=True),
    "capa": dict(genera=None, entrega=None, carpeta="salas", prefijo="capa-", transparente=True),
}
ESCALA_JUEGO = 1.2  # las salas miden 1536 × 864 y el juego trabaja a 1280 × 720

FONDOS = {
    "magenta": "Completely flat, uniform solid bright magenta background (#ff00ff), no shadow, no gradient",
    "verde": "Completely flat, uniform solid bright green background (#00ff00), no shadow, no gradient",
    "blanco": "Plain pure white background, no shadow",
}
TRAZO = "Clean dark outlines, cel shading"

ID_VALIDO = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def salir(mensaje):
    print("ERROR: " + mensaje, file=sys.stderr)
    sys.exit(1)


def cargar_yaml(ruta, defecto=None):
    if not os.path.exists(ruta):
        if defecto is None:
            salir(f"no existe {ruta}")
        return defecto
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f) or (defecto if defecto is not None else {})


def guardar_yaml(ruta, datos, cabecera=""):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    temporal = ruta + ".tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        f.write(cabecera)
        yaml.safe_dump(datos, f, allow_unicode=True, sort_keys=False, width=110)
    os.replace(temporal, ruta)


def cargar_catalogo(biblioteca):
    if biblioteca == BIBLIOTECA and not os.path.isdir(biblioteca):
        salir(f"no se encuentra la biblioteca en {biblioteca}. Debe estar en la skill escape-room-evaluable, "
              "junto a esta; si está en otro sitio, indícalo con la variable BIBLIOTECA_ESCAPE")
    catalogo = cargar_yaml(os.path.join(biblioteca, "catalogo.yaml"), {"version": VERSION_CATALOGO, "assets": {}})
    if catalogo.get("version") != VERSION_CATALOGO:
        salir(f"el catálogo usa el formato {catalogo.get('version')} y estos scripts, el {VERSION_CATALOGO}")
    catalogo["assets"] = catalogo.get("assets") or {}
    return catalogo


class Lista:
    """Lista de producción: qué imágenes hay que hacer. Ver references/produccion.md."""

    def __init__(self, ruta):
        self.ruta = os.path.abspath(ruta)
        datos = cargar_yaml(self.ruta)
        if not datos.get("trabajo") or not datos.get("assets"):
            salir(f"{ruta} necesita los campos «trabajo» y «assets»")
        self.trabajo = os.path.abspath(os.path.expanduser(datos["trabajo"]))
        repo = os.path.dirname(os.path.dirname(SKILL))
        if os.path.basename(os.path.dirname(SKILL)) == "skills" and (self.trabajo + os.sep).startswith(repo + os.sep):
            salir("la carpeta de trabajo está dentro del repositorio; los originales van fuera")
        self.assets = {}
        for a in datos["assets"]:
            self._comprobar(a)
            self.assets[a["id"]] = a
        for a in self.assets.values():
            for campo in ("de", "sala"):
                if a.get(campo) and a[campo] not in self.assets:
                    salir(f"{a['id']}: «{campo}: {a[campo]}» no está en la lista")
            if a["tipo"] == "capa" and self.assets[a["sala"]]["tipo"] != "sala":
                salir(f"{a['id']}: «{a['sala']}» no es una sala")
        self.candidatos_dir = os.path.join(self.trabajo, "candidatos")
        self.elegidas_dir = os.path.join(self.trabajo, "elegidas")
        self.hojas_dir = os.path.join(self.trabajo, "hojas")
        self.registro_ruta = os.path.join(self.trabajo, "registro.json")

    def _comprobar(self, a):
        ident = a.get("id", "")
        if not ID_VALIDO.match(ident):
            salir(f"identificador no válido: «{ident}» (minúsculas, cifras y guiones, sin tildes)")
        if ident in self.assets:
            salir(f"identificador repetido: {ident}")
        if a.get("tipo") not in TIPOS:
            salir(f"{ident}: tipo desconocido «{a.get('tipo')}» (vale: {', '.join(TIPOS)})")
        if a["tipo"] == "capa":
            if not a.get("sala") or not a.get("cambio"):
                salir(f"{ident}: una capa necesita «sala» y «cambio» (la orden de quitar el objeto)")
        elif a.get("cambio"):
            if not a.get("de"):
                salir(f"{ident}: «cambio» necesita «de» (la imagen de partida)")
        elif not a.get("contenido"):
            salir(f"{ident}: falta «contenido» o «cambio»")
        if a.get("fondo", "magenta") not in FONDOS:
            salir(f"{ident}: fondo desconocido «{a['fondo']}» (vale: {', '.join(FONDOS)})")

    def elegir_ids(self, solo):
        if not solo:
            return list(self.assets)
        for i in solo:
            if i not in self.assets:
                salir(f"«{i}» no está en la lista")
        return [i for i in self.assets if i in solo]

    def referencia(self, a):
        """Id de la imagen de partida, o None si se crea desde cero."""
        return a["sala"] if a["tipo"] == "capa" else a.get("de")

    def tamano(self, a):
        return TIPOS["sala" if a["tipo"] == "capa" else a["tipo"]]["genera"]

    def fondo(self, a):
        """Las variantes heredan el fondo de su imagen de partida."""
        while a.get("cambio") and a.get("de") and "fondo" not in a:
            a = self.assets[a["de"]]
        return a.get("fondo", "magenta")

    def ruta_elegida(self, ident):
        return os.path.join(self.elegidas_dir, ident + ".png")

    def registro(self):
        if not os.path.exists(self.registro_ruta):
            return {"candidatos": {}, "elegidas": {}}
        with open(self.registro_ruta, encoding="utf-8") as f:
            return json.load(f)

    def guardar_registro(self, datos):
        os.makedirs(self.trabajo, exist_ok=True)
        temporal = self.registro_ruta + ".tmp"
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
        os.replace(temporal, self.registro_ruta)


def semilla_de(texto):
    """Semilla fija por nombre: el mismo id da siempre la misma semilla."""
    return int(hashlib.sha256(texto.encode()).hexdigest()[:8], 16) % (2 ** 31)


def _frase(texto):
    texto = " ".join(texto.split())
    return texto if texto.endswith((".", "!", "?")) else texto + "."


def prompt_cambio(cambio, conservar, tipo):
    defecto = {
        "sala": "same room, same objects, same positions, same camera angle, same colors and same drawing style",
        "personaje": "same person, same age, same smooth clean skin, same facial hair, same hair, same clothes, same pose, same framing, "
                     "same drawing style and same flat background color",
    }.get(tipo, "same object, same shape, same position, same colors, same drawing style and same flat background color")
    return f"{_frase(cambio)} Keep everything else exactly the same: {_frase(conservar or defecto)}"


def prompt_de(lista, a):
    """Une el contenido de la imagen con el cierre de estilo de su tipo (references/assets.md)."""
    if a["tipo"] == "capa":
        return prompt_cambio(a["cambio"], a.get("conservar"), "sala")
    if a.get("cambio"):
        return prompt_cambio(a["cambio"], a.get("conservar"), a["tipo"])
    contenido = _frase(a["contenido"])
    fondo = FONDOS[lista.fondo(a)]
    if a["tipo"] == "sala":
        return (f"Anime visual novel background illustration. {contenido} Empty scene, no people. Every object is clearly "
                f"separated from the furniture and easy to recognize. {TRAZO}, soft daylight, slightly muted colors. "
                "No text, no letters, no logos.")
    if a["tipo"] == "personaje":
        return (f"Anime visual novel character illustration of one adult. {contenido} Waist-up portrait, facing the viewer, "
                "arms relaxed at the sides, calm relaxed face, eyebrows level, mouth closed. Head, hair and both arms fully "
                f"inside the frame. {TRAZO}, slightly muted colors. {fondo}, no text, no logos.")
    if a["tipo"] == "objeto":
        colocacion = _frase(a.get("colocacion", "It lies diagonally"))[:-1]
        return (f"Anime style illustration of a single game inventory item. {contenido} {colocacion}, fully visible, "
                f"and fills most of the square frame. {TRAZO}, bold and easy to recognize at small size. {fondo}, "
                "nothing else in the image, no text, no letters.")
    return (f"Anime style illustration, close-up view from directly above. {contenido} Fully visible, upright, and fills most "
            f"of the square frame. The surface is completely blank, with no text, no letters and no lines. {TRAZO}. {fondo}, "
            "nothing else in the image.")
