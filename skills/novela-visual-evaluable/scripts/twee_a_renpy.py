"""Convierte la estructura Twee 3 en un esqueleto Ren'Py (historia.rpy).

Uso:
    python twee_a_renpy.py historia.twee -o game/historia.rpy [--forzar]

Genera:
  - define CONCEPTOS desde el pasaje ConceptosClave
  - label historia -> salta al pasaje de inicio
  - un label por pasaje, con el texto de Twine como comentario y marcadores TODO
  - menús para elecciones (en el hub, condicionados a conceptos no vistos;
    la puerta, condicionada a todos sus requisitos)
  - 'call pregunta(...)' para pasajes etiquetados 'pregunta'
  - los finales saltan a 'resultados_finales' (definido en script.rpy)
El esqueleto es ejecutable; después se completa con el guion (05_guion.md).
"""
import argparse
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twee_comun import Historia, utf8_stdout  # noqa: E402

RESERVADOS = {"start", "main_menu", "after_load", "splashscreen", "quit", "after_warp",
              "historia", "resultados_finales", "mostrar_resultados", "pregunta", "pregunta_texto",
              "before_main_menu", "after_main_menu", "save", "load", "preferences"}
I = "    "


def nombre_label(nombre, usados):
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    s = re.sub(r"[^0-9a-zA-Z]+", "_", s).strip("_").lower() or "pasaje"
    if s[0].isdigit():
        s = "p_" + s
    if s in RESERVADOS:
        s = "h_" + s
    base, k = s, 2
    while s in usados:
        s = f"{base}_{k}"
        k += 1
    usados.add(s)
    return s


def cadena(texto):
    """Literal Ren'Py seguro (escapa comillas, interpolación [ ] y etiquetas { })."""
    t = texto.replace("\\", "\\\\").replace('"', '\\"').replace("[", "[[").replace("{", "{{")
    return f'"{t}"'


def limpiar(texto):
    t = re.sub(r"/\*.*?\*/", "", texto, flags=re.S)
    t = re.sub(r"<<.*?>>", "", t, flags=re.S)
    t = re.sub(r"\[\[.*?\]\]", "", t)
    return " ".join(t.split())


def es_correcta(texto):
    return bool(re.search(r"\((correcta|ok|bien)\)", texto, re.I))


def sin_marca(texto):
    return re.sub(r"\s*\((correcta|ok|bien)\)", "", texto, flags=re.I).strip()


def generar(h):
    g = h.grafo()
    usados = set()
    labels = {n: nombre_label(n, usados) for n in g}
    clave = h.conceptos_clave()
    out = []
    out.append("## historia.rpy — generado por twee_a_renpy.py desde " + os.path.basename(h.ruta))
    out.append("## Completa cada TODO con el guion. Mantén los label y los saltos: reflejan la estructura validada.")
    out.append("")
    out.append("define CONCEPTOS = {")
    for c, d in clave.items():
        out.append(f"    {cadena(c)}: {cadena(d)},")
    out.append("}")
    out.append("")
    out.append("label historia:")
    out.append(f"{I}jump {labels.get(h.inicio, 'h_start')}")
    out.append("")

    for n, p in g.items():
        lab = labels[n]
        out.append(f"label {lab}:")
        out.append(f"{I}# Twine: {n}  [{' '.join(p.tags)}]")
        for linea in p.texto.splitlines():
            if linea.strip():
                out.append(f"{I}# | {linea.rstrip()}")
        for c in p.conceptos:
            if not p.tiene("pregunta"):
                out.append(f"{I}$ marcar_concepto({cadena(c)})")
        resumen = limpiar(p.texto)[:140] or n
        destinos = [(t, d) for t, d in p.enlaces if d in g]

        if p.tiene("pregunta"):
            concepto = p.conceptos[0] if p.conceptos else "c00"
            opciones = [sin_marca(t) or d for t, d in destinos] or ["Opción A", "Opción B", "Opción C"]
            idx = next((i for i, (t, _) in enumerate(destinos) if es_correcta(t)), 0)
            out.append(f"{I}# TODO: escena previa a la pregunta")
            out.append(f"{I}call pregunta(")
            out.append(f"{I}{I}pid={cadena(lab)},")
            out.append(f"{I}{I}concepto={cadena(concepto)},")
            out.append(f"{I}{I}enunciado={cadena(resumen)},  # TODO: enunciado definitivo")
            out.append(f"{I}{I}opciones=[")
            for o in opciones:
                out.append(f"{I}{I}{I}{cadena(o)},")
            out.append(f"{I}{I}],")
            out.append(f"{I}{I}correcta={idx},  # TODO: comprobar")
            out.append(f"{I}{I}feedback=None,  # TODO: lista con un feedback por opción")
            out.append(f"{I}{I}pista=None,")
            out.append(f"{I}{I}explicacion=None,")
            out.append(f"{I})")
            siguientes = list(dict.fromkeys(d for _, d in destinos))
            if siguientes:
                sig = destinos[idx][1] if idx < len(destinos) else siguientes[0]
                if len(siguientes) > 1:
                    otros = ", ".join(s for s in siguientes if s != sig)
                    out.append(f"{I}# Nota: en Twine había ramas por respuesta ({otros}); en Ren'Py son feedback.")
                out.append(f"{I}jump {labels[sig]}")
            else:
                out.append(f"{I}jump resultados_finales")
            out.append("")
            continue

        out.append(f"{I}# TODO: escena (scene/show) y diálogos")
        out.append(f"{I}{cadena('[TODO] ' + resumen)}")

        if p.tiene("final"):
            out.append(f"{I}jump resultados_finales")
        elif len(destinos) == 1:
            out.append(f"{I}jump {labels[destinos[0][1]]}")
        elif len(destinos) > 1:
            if p.tiene("hub"):
                reqs = sorted({c for _, d in destinos for c in g[d].conceptos})
                gate_reqs = sorted({r for _, d in destinos if g[d].tiene("gate") for r in g[d].requisitos})
                todos = gate_reqs or reqs
                out.append(f"{I}if todos_vistos({todos!r}):")
                gates = [d for _, d in destinos if g[d].tiene("gate")]
                out.append(f"{I}{I}jump {labels[gates[0]] if gates else labels[destinos[-1][1]]}")
            out.append(f"{I}menu:")
            vistos = set()
            for t, d in destinos:
                if d in vistos:
                    continue
                vistos.add(d)
                cond = ""
                if p.tiene("hub"):
                    if g[d].tiene("gate"):
                        continue  # se salta arriba cuando se cumplen los requisitos
                    if g[d].conceptos:
                        cond = " if not visto(%s)" % cadena(g[d].conceptos[0])
                out.append(f"{I}{I}{cadena(t or d)}{cond}:")
                out.append(f"{I}{I}{I}jump {labels[d]}")
        else:
            out.append(f"{I}# AVISO: pasaje sin salida en Twine")
            out.append(f"{I}jump resultados_finales")
        out.append("")
    return "\n".join(out) + "\n"


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("twee")
    ap.add_argument("-o", "--salida", required=True)
    ap.add_argument("--forzar", action="store_true", help="sobrescribe aunque el fichero ya exista")
    a = ap.parse_args()
    if os.path.exists(a.salida) and not a.forzar:
        with open(a.salida, encoding="utf-8") as f:
            if "generado por twee_a_renpy.py" not in f.read(300):
                sys.exit(f"{a.salida} existe y no parece generado por este script. Usa --forzar si quieres sobrescribirlo.")
    h = Historia(a.twee)
    codigo = generar(h)
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    with open(a.salida, "w", encoding="utf-8") as f:
        f.write(codigo)
    print(f"Esqueleto Ren'Py escrito en {a.salida} ({len(h.grafo())} labels).")


if __name__ == "__main__":
    main()
