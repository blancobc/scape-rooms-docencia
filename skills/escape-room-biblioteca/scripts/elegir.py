"""Elige un candidato, por su número en la hoja de revisión.

    python elegir.py lista.yaml llave 2
    python elegir.py lista.yaml cafeteria 5 --zona 300 560 420 304   limita dónde buscar el cambio
    python elegir.py lista.yaml encargada-contenta 1 --entera        usa la edición completa
    python elegir.py lista.yaml llave --importar imagen.png          usa una imagen hecha a mano
    python elegir.py lista.yaml bandeja-encuadre --recortar cafeteria 1152 390 384 216
                                                    recorta y amplía otra imagen ya elegida
    python elegir.py lista.yaml cafeteria --pegar bandeja-vasos   devuelve a la sala un recorte retocado

En las ediciones pega solo la zona cambiada sobre la imagen de partida, para que el
resto quede idéntico. Las coordenadas de --zona son píxeles de la imagen generada.

Un recorte sirve para retocar algo pequeño: el modelo lo ve grande y acierta más. Se crea
con --recortar (imagen intermedia, «final: false»), se retoca con un asset que tenga «de»
y «cambio», y --pegar lo reduce y pega en la sala solo lo que ha cambiado.
"""
import argparse
import os
import shutil

import numpy as np
from PIL import Image

from comun import Lista, salir
from generar import huella
from imagen import abrir, mascara_cambio, medir_edicion, mezclar

DATOS = ("modelo", "flujo", "semilla", "lote", "posicion", "prompt")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lista")
    p.add_argument("id")
    p.add_argument("numero", type=int, nargs="?")
    p.add_argument("--zona", type=int, nargs=4, metavar=("X", "Y", "ANCHO", "ALTO"))
    p.add_argument("--entera", action="store_true")
    p.add_argument("--importar", metavar="PNG")
    p.add_argument("--recortar", nargs=5, metavar=("DE", "X", "Y", "ANCHO", "ALTO"),
                   help="crea esta imagen recortando y ampliando DE, ya elegida")
    p.add_argument("--pegar", metavar="ID", help="pega en esta imagen el recorte retocado ID")
    a = p.parse_args()
    lista = Lista(a.lista)
    lista.elegir_ids([a.id])
    asset, reg = lista.assets[a.id], lista.registro()
    destino = lista.ruta_elegida(a.id)
    os.makedirs(lista.elegidas_dir, exist_ok=True)

    if a.importar:
        if asset["tipo"] == "capa" or asset.get("cambio"):
            salir("solo se importan imágenes creadas desde cero")
        img = Image.open(a.importar)
        if img.size != lista.tamano(asset):
            salir(f"mide {img.size[0]} × {img.size[1]} y debería medir {lista.tamano(asset)[0]} × {lista.tamano(asset)[1]}")
        img.convert("RGB").save(destino)
        reg["elegidas"][a.id] = dict(original=os.path.basename(a.importar), importada=True, ediciones=[],
                                     huella=huella(destino))
        lista.guardar_registro(reg)
        print(f"{a.id}: importada. Completa a mano su registro (modelo, semilla y texto) en {lista.registro_ruta}")
        return

    if a.recortar:
        de, caja = a.recortar[0], [int(v) for v in a.recortar[1:]]
        if asset.get("final") is not False:
            salir("un recorte es una imagen intermedia: ponle «final: false» en la lista")
        if de not in reg["elegidas"]:
            salir(f"«{de}» todavía no tiene una imagen elegida")
        x, y, w, h = caja
        fuente = Image.open(lista.ruta_elegida(de)).convert("RGB")
        ancho, alto = lista.tamano(asset)
        if x < 0 or y < 0 or x + w > fuente.width or y + h > fuente.height:
            salir(f"el recorte se sale de la imagen ({fuente.width} × {fuente.height})")
        if abs(w * alto - h * ancho) > max(w, h):
            salir(f"el recorte debe tener la proporción de {ancho} × {alto}")
        fuente.crop((x, y, x + w, y + h)).resize((ancho, alto), Image.LANCZOS).save(destino)
        reg["elegidas"][a.id] = dict(recorte=dict(de=de, zona=caja, base=huella(lista.ruta_elegida(de))),
                                     ediciones=[], huella=huella(destino))
        lista.guardar_registro(reg)
        print(f"{a.id}: recorte de {de} ({x}, {y}, {w} × {h}) ampliado a {ancho} × {alto}\n  {destino}")
        return

    if a.pegar:
        enc = lista.assets.get(a.pegar, {}).get("de")
        rec = reg["elegidas"].get(enc or "", {}).get("recorte")
        if a.pegar not in reg["elegidas"] or not rec or rec["de"] != a.id:
            salir(f"«{a.pegar}» debe estar elegido y salir de un recorte de «{a.id}» hecho con --recortar")
        partida = lista.ruta_elegida(a.id)
        if huella(partida) != rec["base"]:
            salir(f"«{a.id}» ha cambiado desde que se hizo el recorte «{enc}»; vuelve a recortarlo")
        x, y, w, h = rec["zona"]
        original = abrir(partida)
        editada = original.copy()
        pequena = Image.open(lista.ruta_elegida(a.pegar)).convert("RGB").resize((w, h), Image.LANCZOS)
        editada[y:y + h, x:x + w] = np.asarray(pequena).astype(np.int16)
        mascara = mascara_cambio(original, editada, a.zona or rec["zona"])
        if not mascara.any():
            salir("no se encuentra ningún cambio claro en el recorte")
        m = medir_edicion(original, editada, mascara)
        Image.fromarray(mezclar(original, editada, mascara).astype("uint8")).save(destino)
        retoque = reg["elegidas"][a.pegar]
        edicion = dict({k: retoque[k] for k in DATOS if k in retoque}, original=retoque.get("original"),
                       pegado="recorte retocado y reducido", recorte=rec["zona"])
        if a.zona:
            edicion["zona"] = a.zona
        nueva = reg["elegidas"][a.id]
        nueva["ediciones"].append(edicion)
        print(f"{a.id}: pegado el recorte {a.pegar}. Zona editada: {m['zona_editada_pct']} % de la imagen.")
    elif a.numero is None:
        salir("indica el número del candidato")
    else:
        nombre = f"{a.id}-{a.numero:02d}.png"
        cand = reg["candidatos"].get(nombre)
        if not cand:
            salir(f"no existe el candidato {nombre}")
        ruta = os.path.join(lista.candidatos_dir, nombre)
        datos = {k: cand[k] for k in DATOS}

        if cand["modo"] == "nueva":
            shutil.copyfile(ruta, destino)
            nueva = dict(datos, original=nombre, de=cand["de"], base=cand["base"], ediciones=[])
            print(f"{a.id}: elegido el candidato {a.numero}")
        else:
            partida = lista.ruta_elegida(cand["de"])
            if huella(partida) != cand["base"]:
                salir(f"«{cand['de']}» ha cambiado desde que se generó este candidato; vuelve a generarlo")
            original, editada = abrir(partida), abrir(ruta)
            mascara = mascara_cambio(original, editada, a.zona)
            if not a.entera and not mascara.any():
                salir("no se encuentra ningún cambio claro; prueba con otro candidato, con --zona o con --entera")
            m = medir_edicion(original, editada, mascara)
            final = editada if a.entera else mezclar(original, editada, mascara)
            Image.fromarray(final.astype("uint8")).save(destino)
            edicion = dict(datos, original=nombre, pegado="entera" if a.entera else "solo la zona cambiada")
            if a.zona:
                edicion["zona"] = a.zona
            if cand["modo"] == "retoque":
                nueva = reg["elegidas"][a.id]
                nueva["ediciones"].append(edicion)
            else:
                nueva = dict(edicion, de=cand["de"], base=cand["base"], ediciones=[])
            print(f"{a.id}: elegido el candidato {a.numero}. Zona editada: {m['zona_editada_pct']} % de la imagen. "
                  f"Fuera de ella: desplazamiento {m['desplazamiento_px']} px, cambio {m['cambio_fuera_pct']} %")
            if any(abs(d) >= 1 for d in m["desplazamiento_px"]) or m["cambio_fuera_pct"] > 2:
                print("  AVISO: la edición ha movido o cambiado el resto más de lo admitido. Mejor otro candidato.")
            if m["zona_editada_pct"] > 45 and not a.entera:
                print("  AVISO: la zona editada es muy grande. Comprueba el resultado o limita con --zona.")
    nueva["huella"] = huella(destino)
    reg["elegidas"][a.id] = nueva
    lista.guardar_registro(reg)
    print(f"  {destino}")
    dependen = [i for i, e in reg["elegidas"].items() if e.get("de") == a.id and e.get("base") not in (None, nueva["huella"])]
    if dependen:
        print("  AVISO: estas imágenes salieron de la versión anterior y hay que rehacerlas: " + ", ".join(dependen))


if __name__ == "__main__":
    main()
