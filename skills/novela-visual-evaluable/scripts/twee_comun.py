"""Lectura de ficheros Twee 3 y utilidades comunes para los scripts de la skill.

Solo biblioteca estándar. Convenciones de etiquetas en references/twine-sugarcube.md.
"""
import json
import re
import sys
from collections import deque

ESPECIALES = {
    "StoryTitle", "StoryData", "StoryInit", "StoryCaption", "StoryMenu",
    "StoryBanner", "StorySubtitle", "StoryAuthor", "StoryInterface",
    "PassageReady", "PassageDone", "PassageHeader", "PassageFooter",
    "ConceptosClave",
}
ETIQUETAS_NO_GRAFO = {"meta", "widget", "script", "stylesheet", "Twine.private"}

_CABECERA = re.compile(r"^::\s*(?P<nombre>.*?)\s*(?:\[(?P<tags>[^\]]*)\])?\s*(?P<meta>\{.*\})?\s*$")
_ENLACE = re.compile(r"\[\[(.+?)\](?:\[[^\]]*\])?\]")
_MACRO_GOTO = re.compile(r"<<goto\s+[\"'](.+?)[\"']\s*>>")
_MACRO_LINK = re.compile(r"<<(?:link|button)\s+[\"'](.+?)[\"']\s+[\"'](.+?)[\"']\s*>>")


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


class Pasaje:
    def __init__(self, nombre, tags, texto, linea):
        self.nombre = nombre
        self.tags = tags
        self.texto = texto
        self.linea = linea
        self.enlaces = []  # lista de (texto_visible, destino)

    @property
    def conceptos(self):
        return [t[2:] for t in self.tags if t.startswith("c:")]

    @property
    def requisitos(self):
        return [t[4:] for t in self.tags if t.startswith("req:")]

    def tiene(self, tag):
        return tag in self.tags

    @property
    def en_grafo(self):
        return self.nombre not in ESPECIALES and not (set(self.tags) & ETIQUETAS_NO_GRAFO)


def _destino_enlace(interior):
    if "|" in interior:
        texto, destino = interior.rsplit("|", 1)
    elif "->" in interior:
        texto, destino = interior.rsplit("->", 1)
    elif "<-" in interior:
        destino, texto = interior.split("<-", 1)
    else:
        texto = destino = interior
    return texto.strip(), destino.strip()


def extraer_enlaces(texto):
    enlaces = []
    for m in _ENLACE.finditer(texto):
        enlaces.append(_destino_enlace(m.group(1)))
    for m in _MACRO_LINK.finditer(texto):
        enlaces.append((m.group(1).strip(), m.group(2).strip()))
    for m in _MACRO_GOTO.finditer(texto):
        enlaces.append(("", m.group(1).strip()))
    return enlaces


class Historia:
    def __init__(self, ruta):
        self.ruta = ruta
        self.pasajes = {}
        self.orden = []
        self.data = {}
        self._leer()

    def _leer(self):
        with open(self.ruta, encoding="utf-8-sig") as f:
            lineas = f.read().splitlines()
        actual = None
        cuerpo = []

        def cerrar():
            if actual is not None:
                actual.texto = "\n".join(cuerpo).strip("\n")
                actual.enlaces = extraer_enlaces(actual.texto)
                self.pasajes[actual.nombre] = actual
                self.orden.append(actual.nombre)

        for i, linea in enumerate(lineas, 1):
            if linea.startswith("::"):
                cerrar()
                m = _CABECERA.match(linea)
                nombre = m.group("nombre").replace("\\[", "[").replace("\\]", "]") if m else linea[2:].strip()
                tags = (m.group("tags") or "").split() if m else []
                actual = Pasaje(nombre, tags, "", i)
                cuerpo = []
            elif actual is not None:
                cuerpo.append(linea)
        cerrar()
        if "StoryData" in self.pasajes:
            try:
                self.data = json.loads(self.pasajes["StoryData"].texto)
            except ValueError:
                self.data = {}

    @property
    def titulo(self):
        p = self.pasajes.get("StoryTitle")
        return p.texto.strip() if p else "Sin título"

    @property
    def inicio(self):
        return self.data.get("start") or "Start"

    def conceptos_clave(self):
        """Devuelve dict id -> descripción a partir del pasaje ConceptosClave."""
        res = {}
        p = self.pasajes.get("ConceptosClave")
        if not p:
            return res
        for linea in p.texto.splitlines():
            if ":" in linea:
                cid, desc = linea.split(":", 1)
                cid = cid.strip().lstrip("-* ").strip()
                if cid:
                    res[cid] = desc.strip()
        return res

    def grafo(self):
        return {n: p for n, p in self.pasajes.items() if p.en_grafo}

    def finales(self):
        return [n for n, p in self.grafo().items() if p.tiene("final")]

    def alcanzables(self, bloqueados=frozenset()):
        """BFS desde el inicio evitando 'bloqueados'. Devuelve dict nodo -> padre."""
        g = self.grafo()
        if self.inicio not in g or self.inicio in bloqueados:
            return {}
        padres = {self.inicio: None}
        cola = deque([self.inicio])
        while cola:
            n = cola.popleft()
            for _, dest in g[n].enlaces:
                if dest in g and dest not in padres and dest not in bloqueados:
                    padres[dest] = n
                    cola.append(dest)
        return padres


def camino(padres, destino):
    res = []
    while destino is not None:
        res.append(destino)
        destino = padres[destino]
    return list(reversed(res))
