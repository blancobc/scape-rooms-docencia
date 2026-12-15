"""Copia personajes y fondos de la biblioteca por defecto de la skill a un juego Ren'Py.

Uso:
    python usar_biblioteca.py --listar
    python usar_biblioteca.py <proyecto>/game/images --personajes sara=lucia iker miguel=dani \\
                              --fondos laboratorio "sala estudio" [--sobrescribir]
    python usar_biblioteca.py <proyecto>/game/images --todo [--categoria prehistoria]
    python usar_biblioteca.py --listar --categoria prehistoria
    python usar_biblioteca.py <proyecto>/game/images --vestuario sara=lucia iker
    python usar_biblioteca.py --listar-vestuario

- Personajes: "id" o "id=nuevo_nombre" (minúsculas, sin espacios ni tildes). Se copian sus
  5 expresiones como "<nombre> <expresion>.webp" -> en Ren'Py: show lucia explicando
- Fondos: "id" o "id=nuevo_id" -> "bg <id>.webp" -> scene bg sala estudio
- Vestuario (poses de profesión, solo sara, iker, miguel, carmen y nerea): "id" o "id=nuevo".
  Hay una imagen completa por cada pose y cara. Las copia a <proyecto>/game/vestuario/<nombre>/ y escribe
  <proyecto>/game/vestuario_<nombre>.rpy con un layeredimage -> en Ren'Py: show lucia camarera explicando
  (pose + cara; ambas opcionales). Un mismo nombre no puede ir a la vez en --personajes y en --vestuario.
- Al final imprime las líneas para personajes.rpy e imagenes.rpy.
La biblioteca está en assets/biblioteca_imagenes (catálogo: CATALOGO.md y catalogo.jpg).
"""
import argparse
import json
import os
import re
import shutil
import sys

BIBLIOTECA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "biblioteca_imagenes")


def cargar_catalogo():
    with open(os.path.join(BIBLIOTECA, "catalogo.json"), encoding="utf-8") as f:
        return json.load(f)


def separar(valor):
    origen, _, destino = valor.partition("=")
    origen, destino = origen.strip(), (destino or origen).strip()
    return origen, destino


def listar(cat, categoria=None):
    cats = sorted({x.get("categoria", "general") for x in list(cat["personajes"].values()) + list(cat["fondos"].values())})
    for c in cats:
        if categoria and c != categoria:
            continue
        pers = [(k, p) for k, p in cat["personajes"].items() if p.get("categoria", "general") == c]
        fond = [(k, f) for k, f in cat["fondos"].items() if f.get("categoria", "general") == c]
        print(f"=== {c.upper()} ===")
        if pers:
            print("PERSONAJES (5 expresiones cada uno; el nombre se puede cambiar):")
        for pid, p in pers:
            print(f"  {pid:8} {p['genero']}, {p['edad_aparente']} años — {p['descripcion_visual']}")
            print(f"           encaja como: {p['encaja_como']}")
            print(f"           expresiones: {', '.join(p['expresiones'])}")
        if fond:
            print("FONDOS (en el juego: bg <id>):")
        for fid, f in fond:
            print(f"  {fid:24} {f['descripcion']}")
        hoja = os.path.join(BIBLIOTECA, f"catalogo_fondos_{c}.jpg")
        if os.path.exists(hoja):
            print(f"  Hoja de fondos: {os.path.abspath(hoja)}")
        print()
    print(f"Hoja de personajes: {os.path.abspath(os.path.join(BIBLIOTECA, 'catalogo.jpg'))}")
    print("Los personajes de cualquier categoría se pueden usar con fondos de otra.")


def listar_vestuario(cat):
    v = cat.get("vestuario")
    if not v:
        print("Esta biblioteca no tiene vestuario.")
        return
    print("VESTUARIO (una imagen por pose y cara: show <nombre> <pose> <cara>)")
    for pid, d in v.items():
        if pid.startswith("_"):
            continue
        print(f"  {pid}")
        for pose, desc in d["poses"].items():
            print(f"      pose {pose:14} {desc}")
        print(f"      caras: {', '.join(d['caras'])}  (la primera es la de por defecto; todas valen en todas las poses)")
    print(f"Hoja: {os.path.abspath(os.path.join(BIBLIOTECA, 'catalogo_vestuario.jpg'))}")


def copiar_vestuario(cat, valor, images, sobrescribir):
    """Copia las imágenes (<pose>_<cara>.webp) a game/vestuario/<nombre>/ y escribe game/vestuario_<nombre>.rpy."""
    pid, nombre = separar(valor)
    v = cat.get("vestuario", {})
    if pid not in v or pid.startswith("_"):
        sys.exit(f"'{pid}' no tiene vestuario. Usa --listar-vestuario.")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", nombre):
        sys.exit(f"Nombre '{nombre}' no válido: minúsculas, sin espacios ni tildes.")
    game = os.path.dirname(os.path.abspath(images))
    dest = os.path.join(game, "vestuario", nombre)
    os.makedirs(dest, exist_ok=True)
    n = 0
    for fn in os.listdir(os.path.join(BIBLIOTECA, "vestuario", pid)):
        d = os.path.join(dest, fn)
        if os.path.exists(d) and not sobrescribir:
            continue
        shutil.copy2(os.path.join(BIBLIOTECA, "vestuario", pid, fn), d)
        n += 1
    poses, caras = list(v[pid]["poses"]), v[pid]["caras"]
    ln = [f"## vestuario_{nombre}.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: {pid})",
          f"## Uso: show {nombre} <pose> <cara>   poses: {', '.join(poses)}",
          f"##                                  caras: {', '.join(caras)}",
          "## La pose y la cara se recuerdan: 'show " + nombre + " seria' cambia solo la cara.", "",
          f"layeredimage {nombre}:",
          '    at Transform(fit="contain", xsize=840, ysize=840, yalign=1.0)',
          "    group pose:"]
    for i, p in enumerate(poses):
        ln.append(f'        attribute {p}{" default" if i == 0 else ""} null')
    ## una imagen completa por combinación: la cara elige el archivo según la pose activa (if_all)
    ln.append("    group cara:")
    for i, c in enumerate(caras):
        for p in poses:
            ln.append(f'        attribute {c}{" default" if i == 0 else ""} if_all "{p}" "vestuario/{nombre}/{p}_{c}.webp"')
    rpy = os.path.join(game, f"vestuario_{nombre}.rpy")
    open(rpy, "w", encoding="utf-8").write("\n".join(ln) + "\n")
    print(f"Vestuario '{pid}' como '{nombre}': {n} imágenes en {dest}; código en {rpy}")
    p = cat["personajes"].get(pid, {})
    return f'define {nombre[:2]} = Character("{nombre.capitalize()}", color="{p.get("color_dialogo", "#ffffff")}", image="{nombre}")'


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("destino", nargs="?", help="carpeta game/images del juego")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--personajes", nargs="*", default=[])
    ap.add_argument("--fondos", nargs="*", default=[])
    ap.add_argument("--todo", action="store_true", help="copia todos los personajes y fondos (de --categoria si se indica)")
    ap.add_argument("--categoria", help="filtra --listar y --todo por categoría (p. ej. universidad, prehistoria)")
    ap.add_argument("--vestuario", nargs="*", default=[], help="personajes con poses de profesión (pose + cara)")
    ap.add_argument("--listar-vestuario", action="store_true")
    ap.add_argument("--sobrescribir", action="store_true")
    a = ap.parse_args()
    cat = cargar_catalogo()

    if a.listar_vestuario:
        listar_vestuario(cat)
        return
    if a.listar or not a.destino:
        listar(cat, a.categoria)
        return
    if a.todo:
        a.personajes = [k for k, p in cat["personajes"].items() if not a.categoria or p.get("categoria") == a.categoria]
        a.fondos = [k for k, f in cat["fondos"].items() if not a.categoria or f.get("categoria") == a.categoria]
    os.makedirs(a.destino, exist_ok=True)

    copiados, lineas_personajes, sprites, fondos = 0, [], [], []
    choque = {separar(x)[1] for x in a.personajes} & {separar(x)[1] for x in a.vestuario}
    if choque:
        sys.exit(f"{', '.join(sorted(choque))}: elige --personajes o --vestuario, no ambos (mismo nombre de imagen).")
    for valor in a.vestuario:
        lineas_personajes.append(copiar_vestuario(cat, valor, a.destino, a.sobrescribir))
    for valor in a.personajes:
        pid, nombre = separar(valor)
        if pid not in cat["personajes"]:
            sys.exit(f"No existe el personaje '{pid}'. Usa --listar.")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", nombre):
            sys.exit(f"Nombre '{nombre}' no válido: minúsculas, sin espacios ni tildes.")
        p = cat["personajes"][pid]
        for expr in p["expresiones"]:
            dest = os.path.join(a.destino, f"{nombre} {expr}.webp")
            if os.path.exists(dest) and not a.sobrescribir:
                print(f"  ya existe, se conserva: {os.path.basename(dest)}")
                continue
            shutil.copy2(os.path.join(BIBLIOTECA, "personajes", pid, expr + ".webp"), dest)
            copiados += 1
        visible = nombre.capitalize()
        lineas_personajes.append(f'define {nombre[:2]} = Character("{visible}", color="{p["color_dialogo"]}", image="{nombre}")')
        sprites.append((nombre, list(p["expresiones"]), p.get("base_marcador", "girl"), p.get("alto_sprite")))
    for valor in a.fondos:
        fid, nuevo = separar(valor)
        if fid not in cat["fondos"]:
            sys.exit(f"No existe el fondo '{fid}'. Usa --listar.")
        dest = os.path.join(a.destino, f"bg {nuevo}.webp")
        if os.path.exists(dest) and not a.sobrescribir:
            print(f"  ya existe, se conserva: {os.path.basename(dest)}")
        else:
            shutil.copy2(os.path.join(BIBLIOTECA, "fondos", fid + ".webp"), dest)
            copiados += 1
        fondos.append("bg " + nuevo)

    print(f"Copiadas {copiados} imágenes a {os.path.abspath(a.destino)}")
    if lineas_personajes:
        print("\n## personajes.rpy (revisa las variables de 2 letras para que no se repitan)")
        print("\n".join(lineas_personajes))
    if sprites or fondos:
        print("\n## imagenes.rpy, dentro de 'init 1 python:'")
        if fondos:
            print("    for _n in " + json.dumps(fondos, ensure_ascii=False) + ":")
            print("        fondo(_n)")
        for nombre, exprs, base, alto in sprites:
            print(f"    for _e in {json.dumps(exprs, ensure_ascii=False)}:")
            ## alto_sprite: para retratos con encuadre más cercano, iguala el tamaño de cabeza
            extra = f", alto={alto}" if alto else ""
            print(f'        sprite("{nombre} " + _e, "{base}"{extra})')
    print("\nRecuerda: declara en los créditos que las imágenes están generadas con IA (ver LICENCIA.md).")


if __name__ == "__main__":
    main()
