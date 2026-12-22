#!/usr/bin/env python3
"""Crea el proyecto de Ren'Py de un juego a partir de juego.yaml y guion.rpy.

    python3 crear_juego.py <carpeta del juego> --biblioteca <ruta> [--pruebas]

Escribe en <carpeta del juego>/renpy, que se puede volver a generar, incluso con el
juego abierto: los cambios se hacen en juego.yaml y guion.rpy, no allí. Solo se
conserva renpy/game/saves. Con --pruebas copia también pruebas.rpy.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

# Antes de importar nada propio: Python no debe dejar __pycache__ en la carpeta de la skill.
sys.dont_write_bytecode = True

from comprobar_juego import comprobar, mostrar
from leer_juego import EXTENSIONES, PLANTILLA, SKILL, ErrorDeLectura, buscar_biblioteca

MARCA = ".generado-por-crear-juego"


def texto_rpy(valor):
    """Cadena de Python válida en un .rpy, sea cual sea el texto."""
    return json.dumps(str(valor), ensure_ascii=False)


def definiciones(lector):
    datos = lector.datos
    lineas = [
        "# Generado por crear_juego.py. No lo edites: cambia juego.yaml.",
        "define config.name = %s" % texto_rpy(datos["titulo"].replace("[", "[[")),
        "define config.window_title = %s" % texto_rpy(datos["titulo"].replace("[", "[[")),
        "define config.save_directory = %s" % texto_rpy(datos["id"]),
        "define build.name = %s" % texto_rpy(datos["id"]),
        "",
    ]
    for i, p in lector.personajes.items():
        lineas.append("define %s = Character(%s, color=%s)" % (i, texto_rpy(p["nombre"]), texto_rpy(p["color"])))
        for expresion, archivo in p["expresiones"].items():
            lineas.append("image %s %s = Transform(%s, xysize=(660, 610), fit=\"contain\")" % (i, expresion, texto_rpy("images/" + archivo)))
    return "\n".join(lineas) + "\n"


def vaciar(juego):
    """Quita todo menos `saves`: si el juego está abierto, escribe ahí al cerrarse."""
    for hijo in juego.iterdir():
        if hijo.name == "saves":
            continue
        if hijo.is_dir() and not hijo.is_symlink():
            shutil.rmtree(hijo)
        else:
            hijo.unlink()


def crear(lector, con_pruebas=False):
    destino = lector.carpeta / "renpy"
    if SKILL in destino.resolve().parents:
        raise ErrorDeLectura("el juego está dentro de la skill: copia su carpeta a otro sitio y créalo allí.")
    if destino.exists() and any(destino.iterdir()) and not (destino / MARCA).is_file():
        raise ErrorDeLectura("%s ya existe y no la creó este script: no se toca." % destino)
    juego = destino / "game"
    if juego.exists():
        vaciar(juego)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / MARCA).write_text("Carpeta generada. Se sustituye al volver a crear el juego.\n", encoding="utf-8")
    ignorar = shutil.ignore_patterns("__pycache__", "*.rpyc", "cache", "saves")
    shutil.copytree(PLANTILLA, destino, dirs_exist_ok=True, ignore=ignorar)
    for extension in sorted(lector.extensiones):
        shutil.copytree(EXTENSIONES / extension / "game", juego, dirs_exist_ok=True, ignore=ignorar)
    for nombre, origen in sorted(lector.imagenes.items()):
        shutil.copyfile(origen, juego / "images" / nombre)
    (juego / "datos_juego.json").write_text(json.dumps(lector.datos, ensure_ascii=False, indent=1), encoding="utf-8")
    (juego / "juego_generado.rpy").write_text(definiciones(lector), encoding="utf-8")
    shutil.copyfile(lector.carpeta / "guion.rpy", juego / "guion.rpy")
    pruebas = lector.carpeta / "pruebas.rpy"
    if con_pruebas and pruebas.is_file():
        shutil.copyfile(pruebas, juego / "pruebas.rpy")
    return destino


def main():
    argumentos = argparse.ArgumentParser(description="Crea el proyecto de Ren'Py de un juego.")
    argumentos.add_argument("juego", type=Path, help="carpeta con juego.yaml y guion.rpy")
    argumentos.add_argument("--biblioteca", help="carpeta con catalogo.yaml")
    argumentos.add_argument("--pruebas", action="store_true", help="copia también pruebas.rpy")
    opciones = argumentos.parse_args()
    try:
        lector = comprobar(opciones.juego, buscar_biblioteca(opciones.biblioteca))
        mostrar(lector)
        if lector.errores:
            sys.exit("No se ha creado el juego: corrige antes los errores.")
        print("Creado en %s (%d imágenes)" % (crear(lector, opciones.pruebas), len(lector.imagenes)))
    except ErrorDeLectura as error:
        sys.exit("ERROR [lectura] %s" % error)


if __name__ == "__main__":
    main()
