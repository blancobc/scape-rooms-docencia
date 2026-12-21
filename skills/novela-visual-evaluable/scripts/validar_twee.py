"""Valida la estructura de una novela visual docente escrita en Twee 3.

Uso:
    python validar_twee.py historia.twee [--mermaid salida.md]

Comprueba (ver references/estructuras.md):
  - enlaces rotos, pasajes inalcanzables, callejones sin salida, finales alcanzables
  - que NINGÚN concepto clave pueda evitarse en un camino de inicio a final
    (las puertas 'gate' con 'req:cXX' no se cruzan sin haber visto cXX)
  - que cada concepto tenga al menos una pregunta
Devuelve código 1 si hay errores.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twee_comun import Historia, camino, utf8_stdout  # noqa: E402


def validar(h):
    errores, avisos = [], []
    g = h.grafo()
    clave = h.conceptos_clave()

    if h.inicio not in g:
        errores.append(f"El pasaje de inicio '{h.inicio}' no existe (revisa \"start\" en StoryData).")
        return errores, avisos, {}
    if not clave:
        errores.append("Falta el pasaje 'ConceptosClave' [meta] con líneas 'c01: descripción'.")
    if "ifid" not in h.data:
        avisos.append("StoryData no tiene IFID; Twine lo necesita para importar.")

    # Enlaces rotos
    for n, p in g.items():
        for texto, dest in p.enlaces:
            if dest not in h.pasajes:
                errores.append(f"[{n}] enlaza a '{dest}', que no existe.")

    # Alcanzabilidad
    alc = h.alcanzables()
    for n in g:
        if n not in alc:
            avisos.append(f"[{n}] no es alcanzable desde '{h.inicio}'.")

    # Callejones sin salida
    for n, p in g.items():
        if not p.tiene("final") and not [d for _, d in p.enlaces if d in g]:
            errores.append(f"[{n}] no tiene salida y no está etiquetado como 'final'.")

    finales = h.finales()
    if not finales:
        errores.append("No hay ningún pasaje con la etiqueta 'final'.")
    elif not any(f in alc for f in finales):
        errores.append("Ningún final es alcanzable desde el inicio.")

    # Conceptos usados en etiquetas
    usados = {}
    preguntas = {}
    for n, p in g.items():
        for c in p.conceptos:
            usados.setdefault(c, []).append(n)
            if p.tiene("pregunta"):
                preguntas.setdefault(c, []).append(n)
        if p.tiene("pregunta") and not p.conceptos:
            avisos.append(f"[{n}] es 'pregunta' pero no indica concepto (c:cXX).")
    for c in usados:
        if clave and c not in clave:
            avisos.append(f"El concepto '{c}' aparece en etiquetas pero no en ConceptosClave.")

    # Cobertura: ¿se puede llegar a un final evitando el concepto?
    for c in clave:
        if c not in usados:
            errores.append(f"El concepto {c} ({clave[c]}) no tiene ningún pasaje (c:{c}).")
            continue
        bloqueados = set(usados[c])
        bloqueados |= {n for n, p in g.items() if p.tiene("gate") and c in p.requisitos}
        padres = h.alcanzables(frozenset(bloqueados))
        evitables = [f for f in finales if f in padres]
        if evitables:
            ruta = " -> ".join(camino(padres, evitables[0]))
            errores.append(f"El concepto {c} se puede evitar. Camino sin él: {ruta}")
        if c not in preguntas:
            avisos.append(f"El concepto {c} no tiene ningún pasaje 'pregunta'.")

    # Heurística: quien enlaza a una puerta debería comprobar sus requisitos
    for n, p in g.items():
        if not p.tiene("gate"):
            continue
        if not p.requisitos:
            avisos.append(f"[{n}] es 'gate' pero no tiene etiquetas req:cXX.")
        for m, q in g.items():
            if any(d == n for _, d in q.enlaces):
                faltan = [c for c in p.requisitos if c not in q.texto]
                if faltan:
                    avisos.append(f"[{m}] enlaza a la puerta '{n}' sin comprobar en SugarCube: {', '.join(faltan)}")

    stats = {
        "pasajes": len(g),
        "finales": len(finales),
        "conceptos": {c: (len(usados.get(c, [])), len(preguntas.get(c, []))) for c in clave},
        "ods": [n for n, p in g.items() if p.tiene("ods")],
    }
    if not stats["ods"]:
        avisos.append("Ningún pasaje lleva la etiqueta 'ods': ¿dónde aparece el vínculo con el ODS?")
    return errores, avisos, stats


def mermaid(h):
    g = h.grafo()
    ids = {n: f"n{i}" for i, n in enumerate(g)}
    lineas = ["```mermaid", "graph LR"]
    for n, p in g.items():
        etiqueta = n.replace('"', "'")
        extra = ",".join(p.conceptos)
        if extra:
            etiqueta += f" ({extra})"
        forma = ('{{"%s"}}' if p.tiene("hub") else '(["%s"])' if p.tiene("final") else '["%s"]') % etiqueta
        lineas.append(f"  {ids[n]}{forma}")
    for n, p in g.items():
        for _, d in p.enlaces:
            if d in ids:
                lineas.append(f"  {ids[n]} --> {ids[d]}")
    lineas.append("```")
    return "\n".join(lineas)


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("twee")
    ap.add_argument("--mermaid", help="escribe un diagrama mermaid del grafo en este fichero")
    a = ap.parse_args()

    h = Historia(a.twee)
    errores, avisos, stats = validar(h)

    print(f"Historia: {h.titulo}  |  inicio: {h.inicio}")
    if stats:
        print(f"Pasajes: {stats['pasajes']}  |  finales: {stats['finales']}  |  pasajes ODS: {len(stats['ods'])}")
        print("Concepto  pasajes  preguntas")
        for c, (np_, nq) in stats["conceptos"].items():
            print(f"  {c:<8}{np_:>7}{nq:>11}")
    for e in errores:
        print(f"ERROR: {e}")
    for w in avisos:
        print(f"AVISO: {w}")
    if not errores:
        print("OK: estructura válida; todos los caminos al final cubren todos los conceptos clave.")

    if a.mermaid:
        with open(a.mermaid, "w", encoding="utf-8") as f:
            f.write(mermaid(h) + "\n")
        print(f"Diagrama escrito en {a.mermaid}")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
