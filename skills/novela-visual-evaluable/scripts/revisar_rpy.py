"""Revisión estática de un proyecto Ren'Py de la skill (complementa al lint de Ren'Py).

Uso:
    python revisar_rpy.py <proyecto>/game

Detecta: saltos/call a labels inexistentes, labels duplicados, tabuladores,
imágenes usadas en historia.rpy que no están definidas en imagenes.rpy
(bucles fondo()/sprite()) y llaves o corchetes sin escapar en cadenas
(Ren'Py los interpreta como etiquetas de texto o interpolación).
Los avisos dentro de docstrings de Python pueden ignorarse.
"""
import glob
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

d = sys.argv[1]
## Ficheros de interfaz generados por Ren'Py: usan [ ] y { } a propósito
GENERADOS = {"screens.rpy", "gui.rpy", "options.rpy"}
files = [f for f in glob.glob(os.path.join(d, "*.rpy")) if os.path.basename(f) not in GENERADOS]
labels, jumps, shows, problems = {}, [], [], []
CADENA = re.compile(r'"((?:[^"\\]|\\.)*)"')
PERMITIDAS = ["[alias_alumno]", "[ok]", "[tot]", "[ruta_csv!q]", "[fase]", "[numero]",
              "[total]", "[valor]", "[etiqueta]"]

for f in files:
    base = os.path.basename(f)
    txt = open(f, encoding="utf-8").read()
    if "\t" in txt:
        problems.append(f"{base}: contiene tabuladores")
    in_triple = False
    sangria_python = None  # dentro de un bloque python: las cadenas son Python, no texto de Ren'Py
    bloque_screen = False  # dentro de un screen: [variable] es interpolación deliberada
    for n, line in enumerate(txt.splitlines(), 1):
        if line.count('"""') % 2 == 1:
            in_triple = not in_triple
            continue
        if in_triple:
            continue
        s = line.strip()
        if s.startswith("#") or not s:
            continue
        sangria = len(line) - len(line.lstrip())
        if sangria_python is not None and sangria <= sangria_python:
            sangria_python = None
        if re.match(r"(init(\s+-?\d+)?\s+)?python(\s+(hide|early))?\s*:", s):
            sangria_python = sangria
            continue
        en_python = sangria_python is not None
        if sangria == 0:
            bloque_screen = s.startswith("screen ")
        en_screen = bloque_screen and sangria > 0
        m = re.match(r"label ([\w]+)", s)
        if m:
            if m.group(1) in labels:
                problems.append(f"label duplicado {m.group(1)}")
            labels[m.group(1)] = base
        for m in re.finditer(r"\b(jump|call) (\w+)", s):
            if m.group(2) != "screen":
                jumps.append((m.group(2), base, n))
        m = re.match(r"(show|scene) (?!screen)([a-z][\w ]*?)(?: at | with |$)", s)
        if m:
            shows.append((m.group(2).strip(), base, n))
        if en_python or "Solid(" in line or "def " in line or "replace(" in line:
            continue
        for m in CADENA.finditer(line):
            t = m.group(1)
            for p in PERMITIDAS:
                t = t.replace(p, "")
            t = t.replace("{{", "").replace("[[", "")
            t = re.sub(r"\{/?[bi]\}", "", t)
            if en_screen:  # en pantallas, [variable] muestra un valor a propósito
                t = re.sub(r"\[\w+(\.\w+)*(![a-z]+)?\]", "", t)
            if "{" in t or "[" in t:
                problems.append(f"{base}:{n}: llave/corchete sin escapar: {m.group(1)[:80]}")

for name, base, n in jumps:
    if name not in labels:
        problems.append(f"{base}:{n}: salto a label inexistente '{name}'")

im = open(os.path.join(d, "imagenes.rpy"), encoding="utf-8").read()
imgs = set()
for lst in re.findall(r"for _n in \[(.*?)\]", im, re.S):
    imgs |= set(re.findall(r'"([^"]+)"', lst))
for lst, who in re.findall(r'for _e in \[(.*?)\]:\s*\n\s*sprite\("(\w+) "', im, re.S):
    for e in re.findall(r'"([^"]+)"', lst):
        imgs.add(who + " " + e)
imgs |= set(re.findall(r'^\s*(?:fondo|sprite)\("([^"]+)"', im, re.M))  # llamadas sueltas
imgs |= set(re.findall(r'^\s*image ([\w ]+?)\s*=', im, re.M))          # image xxx = ...
for name, base, n in shows:
    if base == "historia.rpy" and name not in imgs:
        problems.append(f"historia.rpy:{n}: imagen no definida '{name}'")

print(f"labels: {len(labels)}  saltos: {len(jumps)}  show/scene: {len(shows)}  imágenes definidas: {len(imgs)}")
print("\n".join(problems) or "Sin problemas detectados")
