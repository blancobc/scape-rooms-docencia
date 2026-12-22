"""Código dentro de una frase: lo que va `entre comillas invertidas` se ve con letra de código.

Independiente de Ren'Py. Una comilla invertida sin pareja en la misma línea se ve tal cual.
"""
import re

CODIGO = re.compile(r"`([^`\n]+)`")
# Un trozo corto no se parte entre dos líneas; uno largo sí, por sus espacios.
MAXIMO_SIN_PARTIR = 24


def _trozo(codigo, fuente):
    codigo = codigo.replace("-", "\u2011")  # se ve igual, pero «->» no se separa
    if len(codigo) <= MAXIMO_SIN_PARTIR:
        codigo = codigo.replace(" ", "\u00a0")
    return "{font=%s}%s{/font}" % (fuente, codigo)


def con_letra(texto, fuente):
    """Cambia las marcas por etiquetas de Ren'Py. Lo demás no se toca."""
    return CODIGO.sub(lambda m: _trozo(m[1], fuente), texto)


def sin_marcas(texto):
    """El texto solo, para el CSV y para medir."""
    return CODIGO.sub(r"\1", str(texto))


def sin_pareja(texto):
    return "`" in sin_marcas(texto)
