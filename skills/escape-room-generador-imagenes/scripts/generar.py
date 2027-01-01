"""Genera candidatos con ComfyUI a partir de una lista de producción.

    python generar.py lista.yaml                         todo lo que aún no tiene candidatos
    python generar.py lista.yaml --solo llave encargada  solo esos
    python generar.py lista.yaml --solo llave --otra     otros candidatos, con otra semilla
    python generar.py lista.yaml --retocar cafeteria "Remove the red cloth from the back chair"
    python generar.py lista.yaml --simular               muestra los textos sin generar

ComfyUI debe estar abierto (COMFYUI_URL, por defecto http://127.0.0.1:8188).
Los originales van a la carpeta «trabajo» de la lista, fuera del repositorio.
"""
import argparse
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from comun import MODELO, SKILL, Lista, prompt_cambio, prompt_de, salir, semilla_de

URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")

# Campos editables de cada nodo, en el orden en que los guarda la interfaz de ComfyUI.
# None = valor que solo usa la interfaz. Permite usar el mismo flujo a mano y desde aquí.
CAMPOS = {
    "UNETLoader": ["unet_name", "weight_dtype"],
    "CLIPLoader": ["clip_name", "type", "device"],
    "VAELoader": ["vae_name"],
    "EmptyFlux2LatentImage": ["width", "height", "batch_size"],
    "CLIPTextEncode": ["text"],
    "ConditioningZeroOut": [],
    "RandomNoise": ["noise_seed", None],
    "CFGGuider": ["cfg"],
    "KSamplerSelect": ["sampler_name"],
    "Flux2Scheduler": ["steps", "width", "height"],
    "SamplerCustomAdvanced": [],
    "VAEDecode": [],
    "VAEEncode": [],
    "ReferenceLatent": [],
    "LoadImage": ["image", None],
    "SaveImage": ["filename_prefix"],
}


def cargar_flujo(nombre):
    """Convierte un flujo guardado desde la interfaz al formato de la API."""
    with open(os.path.join(SKILL, "workflows", nombre), encoding="utf-8") as f:
        ui = json.load(f)
    enlaces = {l[0]: [str(l[1]), l[2]] for l in ui["links"]}
    api = {}
    for n in ui["nodes"]:
        if n["type"] not in CAMPOS:
            salir(f"{nombre}: el nodo «{n['type']}» no está en CAMPOS (generar.py); añádelo ahí")
        entradas = {c: v for c, v in zip(CAMPOS[n["type"]], n.get("widgets_values") or []) if c}
        entradas.update({e["name"]: enlaces[e["link"]] for e in n.get("inputs", []) if e.get("link") is not None})
        api[str(n["id"])] = {"class_type": n["type"], "inputs": entradas}
    return api


def poner(api, tipo, **valores):
    nodos = [n for n in api.values() if n["class_type"] == tipo]
    if len(nodos) != 1:
        salir(f"el flujo debe tener un único nodo {tipo} y tiene {len(nodos)}")
    nodos[0]["inputs"].update(valores)


def pedir(ruta, datos=None):
    req = urllib.request.Request(URL + ruta, data=None if datos is None else json.dumps(datos).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        salir(f"ComfyUI rechaza la petición ({e.code}): {e.read().decode('utf-8', 'replace')[:1500]}")
    except (urllib.error.URLError, OSError) as e:
        salir(f"no se puede hablar con ComfyUI en {URL}: {e}. ¿Está abierto?")


def subir(ruta):
    with open(ruta, "rb") as f:
        png = f.read()
    # El nombre lleva la huella: si la imagen cambia, ComfyUI no reutiliza la anterior.
    nombre = f"escape-{hashlib.sha256(png).hexdigest()[:16]}.png"
    lim = "----esc" + uuid.uuid4().hex
    cuerpo = (f"--{lim}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{nombre}\"\r\n"
              "Content-Type: image/png\r\n\r\n").encode() + png + (
              f"\r\n--{lim}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{lim}--\r\n").encode()
    req = urllib.request.Request(URL + "/upload/image", data=cuerpo,
                                 headers={"Content-Type": f"multipart/form-data; boundary={lim}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())["name"]
    except (urllib.error.URLError, OSError) as e:
        salir(f"no se ha podido subir la imagen de referencia: {e}")


def ejecutar(api, espera=900):
    pid = pedir("/prompt", {"prompt": api, "client_id": uuid.uuid4().hex})["prompt_id"]
    inicio = time.time()
    while time.time() - inicio < espera:
        hecho = pedir("/history/" + pid).get(pid)
        if hecho:
            estado = hecho.get("status", {})
            if estado.get("status_str") == "error":
                detalle = [m[1].get("exception_message") for m in estado.get("messages", []) if m[0] == "execution_error"]
                salir("ComfyUI ha fallado: " + (detalle[0] if detalle and detalle[0] else json.dumps(estado)[:800]))
            imagenes = [i for s in hecho.get("outputs", {}).values() for i in s.get("images", []) if i["type"] == "output"]
            if not imagenes:
                salir("ComfyUI ha terminado sin devolver imágenes; prueba con otra semilla (--otra)")
            salida = []
            for i in imagenes:
                q = urllib.parse.urlencode({k: i[k] for k in ("filename", "subfolder", "type")})
                with urllib.request.urlopen(f"{URL}/view?{q}", timeout=60) as r:
                    salida.append(r.read())
            return salida, time.time() - inicio
        time.sleep(0.5)
    salir(f"ComfyUI no ha terminado en {espera} s")


def huella(ruta):
    with open(ruta, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("lista")
    p.add_argument("--solo", nargs="+", metavar="ID")
    p.add_argument("--otra", action="store_true", help="más candidatos con otra semilla")
    p.add_argument("--retocar", nargs=2, metavar=("ID", "CAMBIO"), help="edita la imagen ya elegida")
    p.add_argument("--conservar", help="con --retocar: lo que no debe cambiar")
    p.add_argument("--lote", type=int, help="cuántas imágenes (por defecto, 4 al crear y 2 al editar)")
    p.add_argument("--semilla", type=int)
    p.add_argument("--simular", action="store_true")
    a = p.parse_args()
    lista = Lista(a.lista)
    reg = lista.registro()

    if a.retocar:
        ident, cambio = a.retocar
        lista.elegir_ids([ident])
        if ident not in reg["elegidas"]:
            salir(f"«{ident}» todavía no tiene una imagen elegida que retocar")
        if lista.assets[ident]["tipo"] == "capa":
            salir("una capa no se retoca: cambia su texto en la lista y genera otra")
        trabajos = [(ident, "retoque", prompt_cambio(cambio, a.conservar, lista.assets[ident]["tipo"]), ident)]
    else:
        trabajos = []
        for ident in lista.elegir_ids(a.solo):
            hecha = reg["elegidas"].get(ident, {})
            if any(hecha.get(k) for k in ("importada", "recorte", "traida", "combinada")) and not a.simular:
                print(f"- {ident}: imagen hecha con elegir.py, sin ComfyUI; no se genera")
                continue
            tiene = any(c["id"] == ident for c in reg["candidatos"].values())
            if tiene and not (a.otra or a.semilla is not None or a.simular):
                print(f"- {ident}: ya tiene candidatos (usa --otra para generar más)")
                continue
            asset = lista.assets[ident]
            modo = "variante" if asset.get("cambio") else "nueva"
            trabajos.append((ident, modo, prompt_de(lista, asset), lista.referencia(asset)))

    esperan = []
    for ident, modo, texto, ref in trabajos:
        asset = lista.assets[ident]
        if a.simular:
            print(f"\n## {ident} ({asset['tipo']}, {modo}{', a partir de ' + ref if ref else ''})\n{texto}")
            continue
        if ref and ref not in reg["elegidas"]:
            esperan.append(f"{ident} (falta elegir {ref})")
            continue
        previos = [c for c in reg["candidatos"].values() if c["id"] == ident]
        tandas = len({c["tanda"] for c in previos})
        semilla = a.semilla if a.semilla is not None else semilla_de(ident + (f"#{tandas}" if tandas else ""))
        lote = a.lote or asset.get("lote") or (4 if modo == "nueva" else 2)
        ancho, alto = lista.tamano(asset)
        flujo = "editar-flux.json" if ref else "crear-flux.json"
        api = cargar_flujo(flujo)
        poner(api, "CLIPTextEncode", text=texto)
        poner(api, "EmptyFlux2LatentImage", width=ancho, height=alto, batch_size=lote)
        poner(api, "Flux2Scheduler", width=ancho, height=alto)
        poner(api, "RandomNoise", noise_seed=semilla)
        poner(api, "SaveImage", filename_prefix=f"escape/{ident}")
        base = None
        if ref:
            base = huella(lista.ruta_elegida(ref))
            poner(api, "LoadImage", image=subir(lista.ruta_elegida(ref)))
        print(f"- {ident}: generando {lote} ({modo}, semilla {semilla})…", flush=True)
        imagenes, segundos = ejecutar(api)
        os.makedirs(lista.candidatos_dir, exist_ok=True)
        numero = max([c["numero"] for c in previos], default=0)
        for pos, png in enumerate(imagenes, 1):
            nombre = f"{ident}-{numero + pos:02d}.png"
            with open(os.path.join(lista.candidatos_dir, nombre), "wb") as f:
                f.write(png)
            reg["candidatos"][nombre] = dict(
                id=ident, numero=numero + pos, tanda=tandas + 1, modo=modo, modelo=MODELO, flujo=flujo,
                semilla=semilla, lote=lote, posicion=pos, prompt=texto, de=ref, base=base)
        lista.guardar_registro(reg)
        print(f"  {len(imagenes)} imágenes en {segundos:.0f} s: números {numero + 1} a {numero + len(imagenes)}")
    if esperan:
        print("\nEsperan a que elijas otra imagen antes:\n  " + "\n  ".join(esperan))
    if trabajos and not a.simular:
        print("\nSiguiente paso: revisar.py candidatos, y después elegir.py")


if __name__ == "__main__":
    main()
