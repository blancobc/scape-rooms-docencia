"""Comprueba la biblioteca: archivos, tamaños, transparencia, zonas, capas y registro.

    python validar.py [--biblioteca carpeta]

Termina con código 1 si hay errores. Los avisos no impiden usar la biblioteca.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

from comun import BIBLIOTECA, ID_VALIDO, TIPOS, cargar_catalogo

ANCHO, ALTO = 1280, 720
BARRA, AYUDA = 64, 640
ZONA_MIN, ZONA_COMODA = 70, 100


def comprobar_zonas(ident, zonas, error, aviso):
    if not zonas:
        aviso(f"{ident}: la sala no tiene zonas definidas en su lista")
        return
    if not 3 <= len(zonas) <= 6:
        aviso(f"{ident}: tiene {len(zonas)} zonas; lo recomendado es de 3 a 6")
    vistas, buenas = set(), []
    for z in zonas:
        faltan = [c for c in ("id", "etiqueta", "x", "y", "ancho", "alto") if c not in z]
        if faltan:
            error(f"{ident}: a la zona {z.get('id', '?')} le falta {', '.join(faltan)}")
            continue
        n = f"{ident}/{z['id']}"
        if not ID_VALIDO.match(z["id"]) or z["id"] in vistas:
            error(f"{n}: identificador no válido o repetido")
        vistas.add(z["id"])
        x0, y0, x1, y1 = z["x"], z["y"], z["x"] + z["ancho"], z["y"] + z["alto"]
        if x0 < 0 or y0 < 0 or x1 > ANCHO or y1 > ALTO:
            error(f"{n}: se sale de la pantalla")
        if min(z["ancho"], z["alto"]) < ZONA_MIN:
            error(f"{n}: mide menos de {ZONA_MIN} px")
        elif min(z["ancho"], z["alto"]) < ZONA_COMODA:
            aviso(f"{n}: mide menos de {ZONA_COMODA} px; se puede pulsar, pero justo")
        if y0 < BARRA:
            aviso(f"{n}: empieza bajo la barra superior (y < {BARRA})")
        if y0 >= AYUDA:
            aviso(f"{n}: queda en la franja de la ayuda (y > {AYUDA})")
        for otra, (a0, b0, a1, b1) in buenas:
            if x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1:
                error(f"{n}: se solapa con {otra}")
        buenas.append((z["id"], (x0, y0, x1, y1)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--biblioteca", default=BIBLIOTECA)
    a = p.parse_args()
    assets = cargar_catalogo(a.biblioteca)["assets"]
    errores, avisos = [], []
    error, aviso = errores.append, avisos.append
    registrados = set()

    for ident, f in assets.items():
        t = TIPOS.get(f.get("tipo"))
        if not t:
            error(f"{ident}: tipo desconocido «{f.get('tipo')}»")
            continue
        if not ID_VALIDO.match(ident):
            error(f"{ident}: identificador no válido")
        if f["archivo"] != f"{t['carpeta']}/{t['prefijo']}{ident}.webp":
            error(f"{ident}: el archivo «{f['archivo']}» no sigue la norma de nombres")
        registrados.add(f["archivo"])
        ruta = os.path.join(a.biblioteca, f["archivo"])
        if not os.path.exists(ruta):
            error(f"{ident}: falta {f['archivo']}")
            continue
        with Image.open(ruta) as img:
            formato, tamano, con_alfa = img.format, img.size, "A" in img.getbands()
            alfa = np.asarray(img.convert("RGBA"))[..., 3]
        if formato != "WEBP":
            error(f"{ident}: no es WebP")
        if list(tamano) != f.get("tamano"):
            error(f"{ident}: mide {tamano} y el registro dice {f.get('tamano')}")
        if t["entrega"] and tamano != t["entrega"]:
            error(f"{ident}: mide {tamano} y debería medir {t['entrega']}")
        if t["transparente"]:
            if not con_alfa or alfa.min() > 0:
                error(f"{ident}: no tiene zonas transparentes")
            if alfa.max() < 250:
                error(f"{ident}: no tiene ninguna zona opaca")
        elif alfa.min() < 255:
            error(f"{ident}: una sala no puede tener transparencia")
        if f["tipo"] == "objeto":
            ys, xs = np.where(alfa > 128)
            if len(xs):
                if max(np.ptp(xs), np.ptp(ys)) < 0.85 * tamano[0]:
                    aviso(f"{ident}: ocupa poco cuadro; se verá pequeño en el inventario")
                if (alfa > 128).mean() < 0.12:
                    aviso(f"{ident}: es muy fino; comprueba que se reconoce a 52 px")
        if f["tipo"] == "personaje" and (alfa[0] > 128).any():
            aviso(f"{ident}: la cabeza toca el borde superior")
        if f["tipo"] == "sala":
            comprobar_zonas(ident, f.get("zonas"), error, aviso)
        if f["tipo"] == "capa":
            pos = f.get("posicion") or {}
            if (assets.get(f.get("sala")) or {}).get("tipo") != "sala":
                error(f"{ident}: su sala «{f.get('sala')}» no está en la biblioteca")
            if not all(k in pos for k in ("x", "y", "ancho", "alto")):
                error(f"{ident}: falta su posición")
            elif pos["x"] < 0 or pos["y"] < 0 or pos["x"] + pos["ancho"] > ANCHO or pos["y"] + pos["alto"] > ALTO:
                error(f"{ident}: se sale de la pantalla")
        pr = f.get("procedencia") or {}
        faltan = [c for c in ("modelo", "semilla", "lote", "posicion", "prompt", "original") if pr.get(c) in (None, "")]
        if faltan:
            aviso(f"{ident}: no se podrá repetir; falta anotar {', '.join(faltan)}")

    for carpeta in sorted({t["carpeta"] for t in TIPOS.values()}):
        d = os.path.join(a.biblioteca, carpeta)
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not n.startswith(".") and f"{carpeta}/{n}" not in registrados:
                error(f"{carpeta}/{n}: no está en el registro")

    for m in avisos:
        print("AVISO  " + m)
    for m in errores:
        print("ERROR  " + m)
    print(f"\n{len(assets)} imágenes registradas, {len(errores)} errores y {len(avisos)} avisos.")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
