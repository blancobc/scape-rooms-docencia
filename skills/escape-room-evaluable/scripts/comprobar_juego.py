#!/usr/bin/env python3
"""Comprueba un juego antes de abrir Ren'Py.

    python3 comprobar_juego.py <carpeta del juego> --biblioteca <ruta>

Termina con código 1 si hay errores. Los avisos no impiden crear el juego.
"""
import argparse
import sys

# Antes de importar nada propio: Python no debe dejar __pycache__ en la carpeta de la skill.
sys.dont_write_bytecode = True

from leer_juego import ErrorDeLectura, Lector, buscar_biblioteca


def comprobar(carpeta, biblioteca):
    return Lector(carpeta, biblioteca).leer()


def mostrar(lector, salida=sys.stdout):
    for titulo, lista in (("ERROR", lector.errores), ("aviso", lector.avisos)):
        for codigo, donde, mensaje in lista:
            print("%s [%s] %s: %s" % (titulo, codigo, donde, mensaje), file=salida)
    print("%d errores y %d avisos" % (len(lector.errores), len(lector.avisos)), file=salida)


def main():
    argumentos = argparse.ArgumentParser(description="Comprueba un juego antes de abrir Ren'Py.")
    argumentos.add_argument("juego", help="carpeta con juego.yaml y guion.rpy")
    argumentos.add_argument("--biblioteca", help="carpeta con catalogo.yaml")
    opciones = argumentos.parse_args()
    try:
        lector = comprobar(opciones.juego, buscar_biblioteca(opciones.biblioteca))
    except ErrorDeLectura as error:
        sys.exit("ERROR [lectura] %s" % error)
    mostrar(lector)
    sys.exit(1 if lector.errores else 0)


if __name__ == "__main__":
    main()
