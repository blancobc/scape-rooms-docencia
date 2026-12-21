"""Añade personajes y fondos a la biblioteca por defecto de la skill y rehace sus hojas de contactos.

Uso (requiere Pillow; viene incluido en el Python de ComfyUI portable):
    <python con Pillow> ampliar_biblioteca.py --imagenes <carpeta con PNG> --fichas fichas.json
                                              [--prompts prompts.json] [--biblioteca <ruta>]
    <python con Pillow> ampliar_biblioteca.py --solo-hojas       (rehace catalogo*.jpg)

- <carpeta con PNG>: "<personaje> <expresion>.png" (retratos con fondo transparente) y
  "bg <fondo>.png", como los deja generar_imagenes.py.
- fichas.json: {"personajes": {"<id>": {ficha como en catalogo.json, con "categoria" y
  "expresiones": {"<expr>": "uso"}}}, "fondos": {"<id>": {"descripcion": "...", "categoria": "..."}}}
- --prompts: se guarda en la biblioteca (prompts/) para mantener el estilo en futuras ampliaciones.
Genera catalogo.jpg (todos los personajes) y catalogo_fondos_<categoria>.jpg.
"""
import argparse
import json
import os
import shutil
import sys

from PIL import Image, ImageDraw

BIBLIOTECA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "biblioteca_imagenes")


def hojas(bib, cat):
    ## Personajes: una fila por personaje
    w, h = 210, 307
    pers = list(cat["personajes"].items())
    hoja = Image.new("RGB", (w * 5, h * len(pers)), (200, 200, 200))
    d = ImageDraw.Draw(hoja)
    for r, (pid, p) in enumerate(pers):
        for c, expr in enumerate(list(p["expresiones"])[:5]):
            im = Image.open(os.path.join(bib, "personajes", pid, expr + ".webp")).convert("RGBA").resize((w, h))
            hoja.paste(im, (c * w, r * h), im)
            d.rectangle([c * w, r * h, c * w + 200, r * h + 18], fill="black")
            d.text((c * w + 4, r * h + 4), f"{pid} {expr} [{p.get('categoria', '')}]", fill="white")
    hoja.save(os.path.join(bib, "catalogo.jpg"), quality=85)
    ## Fondos: una hoja por categoría
    por_cat = {}
    for fid, f in cat["fondos"].items():
        por_cat.setdefault(f.get("categoria", "general"), []).append(fid)
    for categoria, ids in por_cat.items():
        w2, h2 = 420, 240
        filas = (len(ids) + 2) // 3
        hoja = Image.new("RGB", (w2 * 3, h2 * filas), "white")
        d = ImageDraw.Draw(hoja)
        for i, fid in enumerate(ids):
            x, y = (i % 3) * w2, (i // 3) * h2
            hoja.paste(Image.open(os.path.join(bib, "fondos", fid + ".webp")).convert("RGB").resize((w2, h2)), (x, y))
            d.rectangle([x, y, x + 230, y + 18], fill="black")
            d.text((x + 4, y + 4), "bg " + fid, fill="white")
        hoja.save(os.path.join(bib, f"catalogo_fondos_{categoria}.jpg"), quality=85)
    print("Hojas de contactos rehechas:", ", ".join(["catalogo.jpg"] + [f"catalogo_fondos_{c}.jpg" for c in por_cat]))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--imagenes")
    ap.add_argument("--fichas")
    ap.add_argument("--prompts")
    ap.add_argument("--biblioteca", default=BIBLIOTECA)
    ap.add_argument("--solo-hojas", action="store_true")
    a = ap.parse_args()
    bib = os.path.abspath(a.biblioteca)
    ruta_cat = os.path.join(bib, "catalogo.json")
    cat = json.load(open(ruta_cat, encoding="utf-8"))

    if not a.solo_hojas:
        if not (a.imagenes and a.fichas):
            sys.exit("Indica --imagenes y --fichas (o --solo-hojas).")
        fichas = json.load(open(a.fichas, encoding="utf-8"))
        for pid, ficha in fichas.get("personajes", {}).items():
            carpeta = os.path.join(bib, "personajes", pid)
            os.makedirs(carpeta, exist_ok=True)
            for expr in ficha["expresiones"]:
                origen = os.path.join(a.imagenes, f"{pid} {expr}.png")
                Image.open(origen).save(os.path.join(carpeta, expr + ".webp"), "WEBP", quality=90, method=6)
            cat["personajes"][pid] = ficha
            print(f"personaje {pid}: {len(ficha['expresiones'])} expresiones")
        for fid, ficha in fichas.get("fondos", {}).items():
            origen = os.path.join(a.imagenes, f"bg {fid}.png")
            Image.open(origen).convert("RGB").save(os.path.join(bib, "fondos", fid + ".webp"), "WEBP", quality=88, method=6)
            cat["fondos"][fid] = ficha
            print(f"fondo {fid}")
        if a.prompts:
            os.makedirs(os.path.join(bib, "prompts"), exist_ok=True)
            shutil.copy2(a.prompts, os.path.join(bib, "prompts", os.path.basename(os.path.dirname(os.path.abspath(a.prompts))) + "_" + os.path.basename(a.prompts)))
        json.dump(cat, open(ruta_cat, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    hojas(bib, cat)


if __name__ == "__main__":
    main()
