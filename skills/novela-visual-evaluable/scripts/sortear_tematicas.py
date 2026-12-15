"""Sortea situaciones del banco de temáticas para la Fase 2.

Uso:
    python sortear_tematicas.py --area inf mat [--n 10] [--semilla 123]

Lee references/banco_tematicas.md y saca N situaciones al azar (10 por
defecto), con dos condiciones:
  - como máximo 2 de cada categoría, para que salgan ambientes variados;
  - las situaciones con alguna etiqueta del área indicada pesan el triple, para
    que encajen más con la asignatura sin cerrar la puerta a las demás.

Áreas: ing (ingenierías, física, química), inf (informática, datos),
mat (matemáticas, estadística), eco (economía, empresa, derecho),
sal (salud), bio (biología, ambientales, geología), hum (educación,
humanidades, ciencias sociales). Sin --area, todas pesan igual.

Cada ejecución da un resultado distinto, salvo que se pase --semilla.
"""
import argparse
import os
import random
import re
import sys

AREAS = {"ing", "inf", "mat", "eco", "sal", "bio", "hum"}
BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "banco_tematicas.md")


def leer_banco(ruta):
    situaciones, categoria = [], None
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.rstrip()
            if linea.startswith("## "):
                categoria = linea[3:].strip()
            elif linea.startswith("- ") and categoria:
                m = re.match(r"- (.*?)\s*(?:`([^`]*)`)?\s*$", linea)
                texto, etiquetas = m.group(1), set((m.group(2) or "").split())
                situaciones.append({"cat": categoria, "texto": texto, "areas": etiquetas})
    return situaciones


def sortear(situaciones, areas, n, rng, max_por_cat=2):
    def peso(s):
        if not areas or not s["areas"]:
            return 1.0
        return 3.0 if s["areas"] & areas else 1.0

    pendientes, elegidas, por_cat = list(situaciones), [], {}
    while pendientes and len(elegidas) < n:
        s = rng.choices(pendientes, weights=[peso(x) for x in pendientes])[0]
        pendientes.remove(s)
        if por_cat.get(s["cat"], 0) >= max_por_cat:
            continue
        por_cat[s["cat"]] = por_cat.get(s["cat"], 0) + 1
        elegidas.append(s)
    return elegidas


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--area", nargs="*", default=[], help="Áreas de la asignatura: " + " ".join(sorted(AREAS)))
    p.add_argument("--n", type=int, default=10, help="Situaciones a sortear (por defecto 10)")
    p.add_argument("--semilla", type=int, help="Semilla para repetir un sorteo")
    p.add_argument("--banco", default=BANCO, help="Ruta del banco (por defecto references/banco_tematicas.md)")
    a = p.parse_args()

    areas = set(a.area)
    desconocidas = areas - AREAS
    if desconocidas:
        p.error(f"Áreas desconocidas: {', '.join(sorted(desconocidas))}. Usa: {' '.join(sorted(AREAS))}")

    rng = random.Random(a.semilla) if a.semilla is not None else random.SystemRandom()
    situaciones = leer_banco(a.banco)
    if not situaciones:
        sys.exit(f"No hay situaciones en {a.banco}")
    elegidas = sortear(situaciones, areas, a.n, rng)
    rng.shuffle(elegidas)

    print(f"Sorteo de {len(elegidas)} situaciones (de {len(situaciones)} en el banco)"
          + (f", área: {' '.join(sorted(areas))}" if areas else "") + "\n")
    for i, s in enumerate(elegidas, 1):
        print(f"{i:2}. [{s['cat']}] {s['texto']}")


if __name__ == "__main__":
    main()
