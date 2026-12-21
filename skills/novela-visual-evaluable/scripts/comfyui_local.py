"""Generación local de imágenes con ComfyUI (API HTTP) + quitado de fondo con rembg.

Lo usa generar_imagenes.py con --proveedor comfyui. Solo biblioteca estándar.

Coherencia de personajes: el sprite "<personaje> normal.png" es la REFERENCIA.
Las demás expresiones se generan por img2img a partir de su versión original
(fondo blanco, guardada en la carpeta de originales) con --fuerza (0.45-0.65).

Variables de entorno opcionales:
    COMFYUI_URL      (por defecto http://127.0.0.1:8188)
    COMFYUI_MODELO   (por defecto animagine-xl-4.0-opt.safetensors, en models/checkpoints)
    REMBG_PYTHON     Python con rembg instalado (por defecto el de ComfyUI portable)
"""
import hashlib
import json
import os
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")
MODELO = os.environ.get("COMFYUI_MODELO", "animagine-xl-4.0-opt.safetensors")
REMBG_PYTHON = os.environ.get(
    "REMBG_PYTHON", os.path.expanduser(r"~\ComfyUI_windows_portable\python_embeded\python.exe"))

## Recomendaciones de Animagine XL 4.0 (etiquetas de calidad y negativo).
CALIDAD = "masterpiece, high score, great score, absurdres, safe"
NEGATIVO = ("lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, letters, signature, "
            "watermark, username, logo, error, cropped, worst quality, low quality, low score, bad score, "
            "average score, blurry, jpeg artifacts, nsfw, child, loli, shota")
TAMANOS = {"sprite": (832, 1216), "fondo": (1344, 768), "cg": (1344, 768)}


def disponible():
    try:
        with urllib.request.urlopen(URL + "/system_stats", timeout=3) as r:
            return r.status == 200
    except Exception:
        return False


def _json(ruta, datos=None):
    req = urllib.request.Request(URL + ruta, data=None if datos is None else json.dumps(datos).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")


def _subir(png_bytes, nombre):
    limite = "----cfy" + uuid.uuid4().hex
    cuerpo = (f"--{limite}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{nombre}\"\r\n"
              f"Content-Type: image/png\r\n\r\n").encode() + png_bytes + \
             (f"\r\n--{limite}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n"
              f"--{limite}--\r\n").encode()
    req = urllib.request.Request(URL + "/upload/image", data=cuerpo,
                                 headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["name"]


def semilla_de(texto, extra=0):
    return (int(hashlib.sha256(texto.encode()).hexdigest()[:8], 16) + extra) % (2 ** 31)


def flujo(positivo, ancho, alto, semilla, referencia=None, fuerza=1.0, pasos=28, cfg=5.0, negativo_extra=""):
    negativo = NEGATIVO + (", " + negativo_extra if negativo_extra else "")
    g = {
        "ckpt": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": MODELO}},
        "pos": {"class_type": "CLIPTextEncode", "inputs": {"text": positivo, "clip": ["ckpt", 1]}},
        "neg": {"class_type": "CLIPTextEncode", "inputs": {"text": negativo, "clip": ["ckpt", 1]}},
        "sampler": {"class_type": "KSampler", "inputs": {
            "seed": semilla, "steps": pasos, "cfg": cfg, "sampler_name": "euler_ancestral",
            "scheduler": "normal", "denoise": fuerza, "model": ["ckpt", 0],
            "positive": ["pos", 0], "negative": ["neg", 0], "latent_image": ["latente", 0]}},
        "decode": {"class_type": "VAEDecode", "inputs": {"samples": ["sampler", 0], "vae": ["ckpt", 2]}},
        "guardar": {"class_type": "SaveImage", "inputs": {"filename_prefix": "novela_visual", "images": ["decode", 0]}},
    }
    if referencia:
        g["cargar"] = {"class_type": "LoadImage", "inputs": {"image": referencia}}
        g["escalar"] = {"class_type": "ImageScale", "inputs": {
            "image": ["cargar", 0], "upscale_method": "lanczos", "width": ancho, "height": alto, "crop": "center"}}
        g["latente"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["escalar", 0], "vae": ["ckpt", 2]}}
    else:
        g["latente"] = {"class_type": "EmptyLatentImage", "inputs": {"width": ancho, "height": alto, "batch_size": 1}}
    return g


def ejecutar(grafo, espera_max=600):
    pid = _json("/prompt", {"prompt": grafo, "client_id": uuid.uuid4().hex})["prompt_id"]
    inicio = time.time()
    while time.time() - inicio < espera_max:
        hist = _json("/history/" + pid)
        if pid in hist:
            estado = hist[pid].get("status", {})
            if estado.get("status_str") == "error":
                raise RuntimeError("ComfyUI devolvió un error: " + json.dumps(estado.get("messages", []))[:500])
            for salida in hist[pid].get("outputs", {}).values():
                for img in salida.get("images", []):
                    q = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img["subfolder"],
                                                "type": img["type"]})
                    with urllib.request.urlopen(URL + "/view?" + q, timeout=60) as r:
                        return r.read()
        time.sleep(1)
    raise RuntimeError("Tiempo de espera agotado en ComfyUI.")


def prompt_comfy(estilo, img):
    """Usa img["tags"] (etiquetas cortas, mejor para Animagine) si existe; si no, img["prompt"].
    'estilo' puede venir de "estilo_tags" en prompts.json."""
    tipo = img.get("tipo", "fondo")
    if img.get("tags"):
        img = dict(img, prompt=img["tags"])
    if tipo == "sprite":
        extra = "solo, upper body, looking at viewer, simple background, white background, standing, visual novel sprite"
    elif tipo == "cg":
        extra = "scenery, detailed background, visual novel event illustration"
    else:
        extra = "scenery, no humans, detailed background, visual novel background"
    return f"{CALIDAD}, {estilo}, {img['prompt']}, {extra}"


def generar(estilo, img, originales, fuerza=0.55, candidato=0):
    """Devuelve PNG (bytes) con fondo blanco. Usa img2img desde la referencia si procede."""
    tipo = img.get("tipo", "fondo")
    ancho, alto = TAMANOS.get(tipo, TAMANOS["fondo"])
    referencia = None
    personaje = img.get("personaje")
    ref_nombre = img.get("referencia") or (f"{personaje} normal.png" if personaje else None)
    if tipo == "sprite" and ref_nombre and ref_nombre != img["archivo"]:
        ruta_ref = os.path.join(originales, ref_nombre)
        if not os.path.exists(ruta_ref):
            raise RuntimeError(f"Falta la referencia {ref_nombre} en {originales}: genérala y valídala antes.")
        with open(ruta_ref, "rb") as f:
            referencia = _subir(f.read(), "ref_" + ref_nombre.replace(" ", "_"))
    grafo = flujo(prompt_comfy(estilo, img), ancho, alto, semilla_de(img["archivo"], candidato),
                  referencia=referencia, fuerza=fuerza if referencia else 1.0,
                  negativo_extra=img.get("negativo_extra", ""))
    return ejecutar(grafo)


def quitar_fondo(png_bytes):
    """Fondo transparente con rembg (modelo isnet-anime). Devuelve PNG RGBA."""
    with tempfile.TemporaryDirectory() as tmp:
        ent, sal = os.path.join(tmp, "e.png"), os.path.join(tmp, "s.png")
        with open(ent, "wb") as f:
            f.write(png_bytes)
        codigo = ("import sys;from rembg import remove,new_session;"
                  "s=new_session('isnet-anime');"
                  "d=open(sys.argv[1],'rb').read();open(sys.argv[2],'wb').write(remove(d,session=s))")
        r = subprocess.run([REMBG_PYTHON, "-c", codigo, ent, sal], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(sal):
            raise RuntimeError("rembg falló: " + (r.stderr or r.stdout)[-400:])
        with open(sal, "rb") as f:
            return f.read()
