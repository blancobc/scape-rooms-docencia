"""Convierte las imágenes elegidas en archivos finales y las registra en la biblioteca
de escape-room-evaluable.

    python preparar.py lista.yaml                 todo lo elegido
    python preparar.py lista.yaml --solo llave
    python preparar.py lista.yaml --destino /tmp/prueba     sin tocar la biblioteca

Recorta el fondo, separa las capas de cada sala, ajusta el tamaño, guarda en WebP y
actualiza catalogo.yaml. Se puede repetir las veces que haga falta.
"""
import argparse
import os

import numpy as np
from PIL import Image

from comun import BIBLIOTECA, ESCALA_JUEGO, TIPOS, Lista, cargar_catalogo, guardar_yaml, salir
from imagen import abrir, caja, caja_multiplo, encuadrar, mascara_cambio, mezclar, recortar_fondo, reducir

CABECERA = ("# Registro de la biblioteca. Lo escribe la skill escape-room-generador-imagenes: no lo edites a mano.\n"
            "# Formato: references/biblioteca.md.\n")
CALIDAD = 90
ALTO_DETALLE = 900


def guardar_webp(img, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    img.save(ruta, "WEBP", quality=CALIDAD, alpha_quality=100, method=6)


def procedencia(e):
    """Datos para repetir la imagen: los de su creación y los de cada edición."""
    campos = ("modelo", "flujo", "semilla", "lote", "posicion", "prompt", "original", "de", "pegado", "zona", "recorte",
              "importada")
    datos = {k: e[k] for k in campos if e.get(k) is not None}
    if e.get("ediciones"):
        datos["ediciones"] = [{k: x[k] for k in campos if x.get(k) is not None} for x in e["ediciones"]]
    return datos


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lista")
    p.add_argument("--solo", nargs="+", metavar="ID")
    p.add_argument("--destino", default=BIBLIOTECA)
    a = p.parse_args()
    lista = Lista(a.lista)
    elegidas = lista.registro()["elegidas"]
    ruta_cat = os.path.join(a.destino, "catalogo.yaml")
    catalogo = cargar_catalogo(a.destino)
    ids = lista.elegir_ids(a.solo)
    if not any(i in elegidas for i in ids):
        salir("todavía no hay ninguna imagen elegida (elegir.py)")
    # Una sala y sus capas se preparan siempre juntas.
    salas = {lista.assets[i]["sala"] if lista.assets[i]["tipo"] == "capa" else i
             for i in ids if lista.assets[i]["tipo"] in ("sala", "capa")}
    ids = [i for i in lista.assets if i in salas or (i in ids and lista.assets[i]["tipo"] not in ("sala", "capa"))]

    def anotar(ident, img, **extra):
        asset, t = lista.assets[ident], TIPOS[lista.assets[ident]["tipo"]]
        archivo = f"{t['carpeta']}/{t['prefijo']}{ident}.webp"
        guardar_webp(img, os.path.join(a.destino, archivo))
        ficha = dict(archivo=archivo, tipo=asset["tipo"], uso=asset.get("uso", ""), tamano=list(img.size), **extra)
        ficha["procedencia"] = procedencia(elegidas[ident])
        catalogo["assets"][ident] = ficha
        print(f"- {archivo}  {img.width} × {img.height}  {os.path.getsize(os.path.join(a.destino, archivo)) / 1024:.0f} KB")

    pendientes = []
    for ident in ids:
        asset = lista.assets[ident]
        if ident not in elegidas:
            pendientes.append(ident)
            continue
        if asset.get("final") is False:
            continue
        rgb = abrir(lista.ruta_elegida(ident))
        tipo = asset["tipo"]
        if tipo == "sala":
            base, capas = rgb, []
            for c in (x for x in lista.assets.values() if x["tipo"] == "capa" and x["sala"] == ident):
                if c["id"] not in elegidas:
                    pendientes.append(c["id"])
                    continue
                if elegidas[c["id"]]["base"] != elegidas[ident]["huella"]:
                    salir(f"la capa «{c['id']}» salió de una versión anterior de «{ident}»; vuelve a generarla")
                sin_objeto = abrir(lista.ruta_elegida(c["id"]))
                mascara = mascara_cambio(rgb, sin_objeto)
                for otra, m in capas:
                    if (np.minimum(m, mascara) > 0.05).any():
                        salir(f"las capas «{otra}» y «{c['id']}» se tocan: júntalas en una sola")
                base = mezclar(base, sin_objeto, mascara)
                capas.append((c["id"], mascara))
            extra = {"zonas": asset["zonas"]} if asset.get("zonas") else {}
            anotar(ident, Image.fromarray(base.astype("uint8")), **extra)
            for cid, mascara in capas:
                x0, y0, x1, y1 = caja_multiplo(mascara)
                rgba = np.dstack([rgb, np.rint(mascara * 255)]).astype("uint8")[y0:y1, x0:x1]
                juego = {k: round(v / ESCALA_JUEGO) for k, v in dict(x=x0, y=y0, ancho=x1 - x0, alto=y1 - y0).items()}
                anotar(cid, Image.fromarray(rgba), sala=ident, posicion=juego)
            continue
        try:
            rgba, avisos = recortar_fondo(rgb, huecos_blancos=tipo != "personaje")
        except ValueError as e:
            salir(f"{ident}: {e}")
        for aviso in avisos:
            print(f"  AVISO ({ident}): {aviso}")
        if tipo == "personaje":
            anotar(ident, Image.fromarray(rgba))
        elif tipo == "objeto":
            anotar(ident, encuadrar(rgba, TIPOS["objeto"]["entrega"][0]))
        else:
            x0, y0, x1, y1 = caja(rgba[..., 3])
            img = Image.fromarray(rgba[y0:y1, x0:x1])
            if img.height > ALTO_DETALLE:
                img = reducir(img, (round(img.width * ALTO_DETALLE / img.height), ALTO_DETALLE))
            anotar(ident, img)
    guardar_yaml(ruta_cat, catalogo, CABECERA)
    if pendientes:
        print("\nSin elegir todavía: " + ", ".join(pendientes))
    print("\nSiguiente paso: validar.py y revisar.py biblioteca")


if __name__ == "__main__":
    main()
