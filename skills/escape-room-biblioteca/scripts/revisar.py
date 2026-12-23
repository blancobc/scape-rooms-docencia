"""Hojas para revisar de un vistazo. Se guardan en la carpeta de trabajo, fuera del repositorio.
Las láminas, en cambio, son para quien diseña un juego y se guardan en escape-room-evaluable.

    python revisar.py candidatos lista.yaml [--solo ID ...]     candidatos numerados
    python revisar.py zonas lista.yaml cafeteria                zonas sobre la sala
    python revisar.py montaje lista.yaml cafeteria [--personaje encargada-neutra] [--objetos llave nota]
    python revisar.py biblioteca lista.yaml                     todo lo terminado
    python revisar.py laminas [--destino carpeta]               láminas de salas, personajes y ropa

«zonas», «montaje», «biblioteca» y «laminas» usan los archivos finales: antes hay que ejecutar preparar.py.
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFont

from comun import BIBLIOTECA, Lista, cargar_catalogo, salir
from imagen import abrir, encuadrar, recortar_fondo

FONDO, TARJETA, CLARO, CREMA, RESALTE = "#071e22", "#103c3b", "#a6ead5", "#fff6e5", "#ffcd9a"
ROJO, PAPEL = "#e00000", "#e7edef"

# Vistas de la fase 1 que no llevan delante el nombre de su sala.
VISTAS_SUELTAS = {"maquina-cerrada": "cafeteria", "maquina-abierta": "cafeteria", "panel-tecnico": "cafeteria"}


def letra(n):
    return ImageFont.load_default(size=n)


def ajustar(img, ancho, alto):
    img = img.copy()
    img.thumbnail((ancho, alto), Image.LANCZOS)
    return img


def rejilla(piezas, columnas, ancho, alto, titulo):
    """piezas = [(imagen, texto)]"""
    filas = -(-len(piezas) // columnas)
    pie, hueco, cab = 34, 14, 56
    hoja = Image.new("RGB", (columnas * (ancho + hueco) + hueco, cab + filas * (alto + pie + hueco) + hueco), FONDO)
    d = ImageDraw.Draw(hoja)
    d.text((hueco, 14), titulo, fill=CLARO, font=letra(26))
    for i, (img, texto) in enumerate(piezas):
        x, y = hueco + i % columnas * (ancho + hueco), cab + i // columnas * (alto + pie + hueco)
        d.rectangle((x, y, x + ancho, y + alto), fill=TARJETA)
        img = ajustar(img, ancho, alto)
        hoja.paste(img, (x + (ancho - img.width) // 2, y + (alto - img.height) // 2), img if img.mode == "RGBA" else None)
        d.text((x + 4, y + alto + 6), texto, fill=CREMA, font=letra(18))
    return hoja


def guardar(lista, img, nombre):
    os.makedirs(lista.hojas_dir, exist_ok=True)
    ruta = os.path.join(lista.hojas_dir, nombre)
    img.save(ruta)
    print(ruta)


def candidatos(lista, solo):
    reg = lista.registro()
    hay = False
    for ident in lista.elegir_ids(solo):
        tipo = lista.assets[ident]["tipo"]
        piezas = []
        for nombre, c in reg["candidatos"].items():
            if c["id"] != ident:
                continue
            ruta = os.path.join(lista.candidatos_dir, nombre)
            img = Image.open(ruta).convert("RGB")
            texto = f"{c['numero']}" + (" · retoque" if c["modo"] == "retoque" else "")
            if tipo == "objeto":  # al lado, el icono a su tamaño real en el inventario
                lienzo = Image.new("RGB", (img.width + 260, img.height), TARJETA)
                lienzo.paste(img, (0, 0))
                try:
                    mini = encuadrar(recortar_fondo(abrir(ruta))[0], 52)
                    escala = 400 / img.width  # la hoja reduce la imagen a 400 px: se compensa
                    mini = mini.resize((round(52 / escala),) * 2, Image.LANCZOS)
                    lienzo.paste(mini, (img.width + (260 - mini.width) // 2, 60), mini)
                except ValueError as e:
                    texto += f" · {e}"
                img = lienzo
            piezas.append((img, texto))
        if piezas:
            hay = True
            ancho, alto, col = {"sala": (900, 506, 2), "capa": (900, 506, 2), "personaje": (420, 614, 4)}.get(
                tipo, (502, 400, 2) if tipo == "objeto" else (400, 400, 4))
            guardar(lista, rejilla(piezas, col, ancho, alto, f"{ident} ({tipo})"), f"candidatos-{ident}.png")
    if not hay:
        print("No hay candidatos que revisar.")


def ficha(cat, ident, tipo=None):
    f = cat.get(ident)
    if not f or (tipo and f["tipo"] != tipo):
        salir(f"«{ident}» no está en la biblioteca{' como ' + tipo if tipo else ''}; ejecuta antes preparar.py")
    return f


def abrir_final(biblioteca, f):
    return Image.open(os.path.join(biblioteca, f["archivo"])).convert("RGBA")


def sala_montada(biblioteca, cat, ident):
    img = abrir_final(biblioteca, ficha(cat, ident, "sala")).resize((1280, 720), Image.LANCZOS)
    for f in cat.values():
        if f["tipo"] == "capa" and f["sala"] == ident:
            p = f["posicion"]
            img.alpha_composite(abrir_final(biblioteca, f).resize((p["ancho"], p["alto"]), Image.LANCZOS), (p["x"], p["y"]))
    return img


def zonas(lista, biblioteca, cat, ident):
    # Las zonas se leen de la lista: así se pueden ajustar y volver a mirar sin repetir preparar.py.
    img = sala_montada(biblioteca, cat, ident)
    capa = Image.new("RGBA", img.size)
    d = ImageDraw.Draw(capa)
    d.rectangle((0, 0, 1280, 64), fill=(7, 30, 34, 170))
    d.rectangle((0, 640, 1280, 720), fill=(7, 30, 34, 90))
    d.text((12, 20), "inventario y reloj", fill=CREMA, font=letra(18))
    d.text((12, 690), "volver · ayuda", fill=CREMA, font=letra(18))
    for x in range(0, 1280, 100):
        d.line((x, 64, x, 720), fill=(255, 255, 255, 60))
        d.text((x + 2, 66), str(x), fill=(0, 0, 0, 200), font=letra(12))
    for y in range(100, 720, 100):
        d.line((0, y, 1280, y), fill=(255, 255, 255, 60))
        d.text((2, y + 1), str(y), fill=(0, 0, 0, 200), font=letra(12))
    for z in lista.assets[ident].get("zonas") or []:
        c = (z["x"], z["y"], z["x"] + z["ancho"], z["y"] + z["alto"])
        d.rectangle(c, outline=RESALTE, width=4, fill=(255, 205, 154, 50))
        t = f"{z['id']} {z['ancho']} x {z['alto']}"
        caja = d.textbbox((c[0] + 8, c[1] + 6), t, font=letra(17))
        d.rectangle((caja[0] - 4, caja[1] - 3, caja[2] + 4, caja[3] + 3), fill=(7, 30, 34, 220))
        d.text((c[0] + 8, c[1] + 6), t, fill=CREMA, font=letra(17))
    img.alpha_composite(capa)
    guardar(lista, img.convert("RGB"), f"zonas-{ident}.png")


def montaje(lista, biblioteca, cat, ident, personaje, objetos):
    img = sala_montada(biblioteca, cat, ident)
    if personaje:  # misma caja que usa el juego: 660 × 610, a la izquierda y abajo
        p = ajustar(abrir_final(biblioteca, ficha(cat, personaje, "personaje")), 660, 610)
        img.alpha_composite(p, (round((1280 - 660) * 0.16) + (660 - p.width) // 2, 720 - p.height))
    barra = Image.new("RGBA", (1280, 64), (7, 30, 34, 200))
    for i, o in enumerate(objetos or []):
        ico = abrir_final(biblioteca, ficha(cat, o, "objeto")).resize((52, 52), Image.LANCZOS)
        x = 400 + i * 66
        ImageDraw.Draw(barra).rectangle((x, 3, x + 57, 60), fill="#173b41")
        barra.alpha_composite(ico, (x + 3, 6))
    img.alpha_composite(barra)
    guardar(lista, img.convert("RGB"), f"montaje-{ident}.png")


def etiqueta(d, x, y, texto, tam, fondo):
    caja = d.textbbox((x, y), texto, font=letra(tam))
    d.rectangle((caja[0] - 4, caja[1] - 3, caja[2] + 4, caja[3] + 3), fill=fondo)
    d.text((x, y), texto, fill="white", font=letra(tam))


def lamina_salas(biblioteca, cat, idents):
    """Dos columnas: la sala y su vista cercana, con las capas puestas y el nombre de cada zona."""
    an, al = 800, 450
    hoja = Image.new("RGB", (2 * an, -(-len(idents) // 2) * al), PAPEL)
    for i, ident in enumerate(idents):
        img = sala_montada(biblioteca, cat, ident).convert("RGB").resize((an, al), Image.LANCZOS)
        d = ImageDraw.Draw(img)
        zonas_sala = [([round(v * an / 1280) for v in (z["x"], z["y"], z["x"] + z["ancho"], z["y"] + z["alto"])], z["id"])
                      for z in cat[ident].get("zonas") or []]
        for c, _ in zonas_sala:
            d.rectangle(c, outline=ROJO, width=2)
        for c, nombre in zonas_sala:  # después de los marcos, para que ninguno cruce un nombre
            etiqueta(d, c[0] + 6, c[1] + 5, nombre, 15, ROJO)
        etiqueta(d, 8, al - 24, ident, 16, TARJETA)
        hoja.paste(img, (i % 2 * an, i // 2 * al))
    return hoja


def lamina_personajes(biblioteca, cat, idents, columnas):
    an, al, pie = 400, 450, 44
    hoja = Image.new("RGB", (columnas * an, -(-len(idents) // columnas) * (al + pie)), PAPEL)
    d = ImageDraw.Draw(hoja)
    for i, ident in enumerate(idents):
        img = ajustar(abrir_final(biblioteca, cat[ident]), an, al - 14)
        x, y = i % columnas * an, i // columnas * (al + pie)
        hoja.paste(img, (x + (an - img.width) // 2, y + al - img.height), img)
        d.text((x + 16, y + al + 8), ident.rsplit("-", 1)[0], fill=TARJETA, font=letra(24))
    return hoja


def laminas(biblioteca, cat, destino):
    salas = [i for i, f in cat.items() if f["tipo"] == "sala"]
    kits = {}
    for i in salas:
        de = VISTAS_SUELTAS.get(i) or max((s for s in salas if i.startswith(s + "-")), key=len, default=i)
        kits.setdefault(de, []).append(i)
    paginas = [[]]
    for vistas in kits.values():  # un kit no se parte entre dos láminas
        if len(paginas[-1]) + len(vistas) > 6 and paginas[-1]:
            paginas.append([])
        paginas[-1] += vistas
    neutras = [i for i, f in cat.items() if f["tipo"] == "personaje" and i.rsplit("-", 1)[1] in ("neutra", "neutro")]
    hojas = {f"salas-{n}": lamina_salas(biblioteca, cat, p) for n, p in enumerate(paginas, 1)}
    hojas["personajes"] = lamina_personajes(biblioteca, cat, [i for i in neutras if i.count("-") == 1], 3)
    con_ropa = [i for i in neutras if i.count("-") > 1]
    if con_ropa:
        hojas["ropa"] = lamina_personajes(biblioteca, cat, con_ropa, 4)
    os.makedirs(destino, exist_ok=True)
    for nombre, hoja in hojas.items():
        ruta = os.path.join(destino, nombre + ".jpg")
        hoja.save(ruta, quality=85, optimize=True)
        print(ruta)
    for n, p in enumerate(paginas, 1):
        print(f"salas-{n}: " + ", ".join(i for i in p if i in kits))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("modo", choices=["candidatos", "zonas", "montaje", "biblioteca", "laminas"])
    p.add_argument("lista", nargs="?")
    p.add_argument("sala", nargs="?")
    p.add_argument("--solo", nargs="+", metavar="ID")
    p.add_argument("--personaje")
    p.add_argument("--objetos", nargs="+")
    p.add_argument("--biblioteca", default=BIBLIOTECA)
    p.add_argument("--destino", help="con laminas: otra carpeta, para probar")
    a = p.parse_args()
    if a.modo == "laminas":
        cat = cargar_catalogo(a.biblioteca)["assets"]
        if not cat:
            salir("la biblioteca está vacía")
        # La biblioteca está en <skill>/assets/biblioteca y las láminas, en <skill>/references/laminas.
        skill = os.path.dirname(os.path.dirname(os.path.abspath(a.biblioteca)))
        return laminas(a.biblioteca, cat, os.path.expanduser(a.destino) if a.destino else os.path.join(skill, "references", "laminas"))
    if not a.lista:
        salir("indica la lista de producción")
    lista = Lista(a.lista)
    if a.modo == "candidatos":
        return candidatos(lista, a.solo)
    cat = cargar_catalogo(a.biblioteca)["assets"]
    if a.modo == "biblioteca":
        if not cat:
            salir("la biblioteca está vacía")
        for tipo, col, an, al in (("sala", 3, 560, 315), ("capa", 6, 240, 240), ("personaje", 6, 260, 380),
                                  ("objeto", 6, 240, 240), ("detalle", 5, 280, 280)):
            piezas = [(abrir_final(a.biblioteca, f), i) for i, f in cat.items() if f["tipo"] == tipo]
            if piezas:
                guardar(lista, rejilla(piezas, min(col, max(2, len(piezas))), an, al, tipo), f"biblioteca-{tipo}.png")
        return
    if not a.sala or a.sala not in lista.assets:
        salir("indica una sala de la lista")
    if a.modo == "zonas":
        zonas(lista, a.biblioteca, cat, a.sala)
    else:
        montaje(lista, a.biblioteca, cat, a.sala, a.personaje, a.objetos)


if __name__ == "__main__":
    main()
