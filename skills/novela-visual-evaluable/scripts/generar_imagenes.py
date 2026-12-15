"""Genera las imágenes de la novela visual a partir de imagenes/prompts.json.

Uso:
    python generar_imagenes.py prompts.json --salida game/images [--proveedor openai|gemini|stability]
                               [--solo N] [--forzar] [--manual]

Claves (solo variables de entorno, nunca en ficheros):
    OPENAI_API_KEY     (modelo: OPENAI_IMAGE_MODEL, por defecto gpt-image-1)
    GEMINI_API_KEY     (modelo: GEMINI_IMAGE_MODEL, por defecto gemini-2.5-flash-image)
    STABILITY_API_KEY  (Stable Image Core)
Si no se indica proveedor se usa el primero cuya clave exista. Con --manual, o si no hay
ninguna clave, se escribe prompts_para_copiar.md para generarlas a mano.

Local y gratis con ComfyUI (ver references/imagenes.md, «Generación local»):
    python generar_imagenes.py prompts.json --proveedor comfyui --archivos "sara normal.png" --candidatos 3
    python generar_imagenes.py prompts.json --proveedor comfyui --salida game/images
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twee_comun import utf8_stdout  # noqa: E402

CLAVES = {"openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY", "stability": "STABILITY_API_KEY"}
COMUN = "no text, no letters, no watermark, no logos, adult characters"


def prompt_completo(estilo, img, transparente):
    tipo = img.get("tipo", "fondo")
    if tipo == "sprite":
        fondo = "transparent background" if transparente else "plain pure white background"
        extra = f"single character visual novel sprite, centered, {fondo}, no scenery"
    elif tipo == "cg":
        extra = "visual novel event illustration, wide 16:9 composition"
    else:
        extra = "visual novel background art, wide 16:9, no people"
    return f"{estilo}. {img['prompt']}. {extra}. {COMUN}."


def _post(url, cuerpo, cabeceras, timeout=180):
    req = urllib.request.Request(url, data=cuerpo, headers=cabeceras, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"HTTP {e.code}: {detalle}") from None


def gen_openai(prompt, tipo):
    modelo = os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1")
    cuerpo = {"model": modelo, "prompt": prompt, "n": 1,
              "size": "1024x1536" if tipo == "sprite" else "1536x1024"}
    if modelo.startswith("gpt-image"):
        cuerpo["quality"] = os.environ.get("OPENAI_IMAGE_QUALITY", "medium")
        cuerpo["output_format"] = "png"
        if tipo == "sprite":
            cuerpo["background"] = "transparent"
    else:
        cuerpo["response_format"] = "b64_json"
    datos = _post("https://api.openai.com/v1/images/generations", json.dumps(cuerpo).encode(),
                  {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"],
                   "Content-Type": "application/json"})
    return base64.b64decode(json.loads(datos)["data"][0]["b64_json"])


def gen_gemini(prompt, tipo):
    modelo = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    cuerpo = {"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"responseModalities": ["IMAGE"],
                                   "imageConfig": {"aspectRatio": "2:3" if tipo == "sprite" else "16:9"}}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    datos = json.loads(_post(url, json.dumps(cuerpo).encode(),
                             {"x-goog-api-key": os.environ["GEMINI_API_KEY"],
                              "Content-Type": "application/json"}))
    for parte in datos["candidates"][0]["content"]["parts"]:
        dato = parte.get("inlineData") or parte.get("inline_data")
        if dato:
            return base64.b64decode(dato["data"])
    raise RuntimeError("La respuesta no contiene imagen: " + json.dumps(datos)[:300])


def gen_stability(prompt, tipo):
    limite = "----nvd" + uuid.uuid4().hex
    campos = {"prompt": prompt, "output_format": "png",
              "aspect_ratio": "2:3" if tipo == "sprite" else "16:9",
              "negative_prompt": "text, watermark, logo, blurry, deformed hands"}
    cuerpo = b""
    for k, v in campos.items():
        cuerpo += (f"--{limite}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n").encode()
    cuerpo += f"--{limite}--\r\n".encode()
    return _post("https://api.stability.ai/v2beta/stable-image/generate/core", cuerpo,
                 {"Authorization": "Bearer " + os.environ["STABILITY_API_KEY"],
                  "Accept": "image/*", "Content-Type": f"multipart/form-data; boundary={limite}"})


GENERADORES = {"openai": gen_openai, "gemini": gen_gemini, "stability": gen_stability}


def escribir_manual(ruta_json, estilo, imagenes):
    destino = os.path.join(os.path.dirname(os.path.abspath(ruta_json)), "prompts_para_copiar.md")
    with open(destino, "w", encoding="utf-8") as f:
        f.write("# Prompts para generar las imágenes a mano\n\n")
        f.write("Guarda cada imagen con el nombre exacto indicado en la carpeta `game/images` del proyecto Ren'Py.\n")
        f.write("Fondos en horizontal (16:9). Sprites en vertical, idealmente con fondo transparente.\n\n")
        for img in imagenes:
            f.write(f"## {img['archivo']}  ({img.get('tipo', 'fondo')})\n\n")
            f.write("```\n" + prompt_completo(estilo, img, True) + "\n```\n\n")
    return destino


def main():
    utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompts")
    ap.add_argument("--salida", required=False, help="carpeta game/images del proyecto Ren'Py")
    ap.add_argument("--proveedor", choices=sorted(GENERADORES) + ["comfyui"])
    ap.add_argument("--solo", type=int, help="genera solo las N primeras pendientes (prueba de estilo)")
    ap.add_argument("--forzar", action="store_true", help="regenera aunque el archivo exista")
    ap.add_argument("--manual", action="store_true", help="no llama a APIs; escribe prompts_para_copiar.md")
    ## Opciones de ComfyUI local
    ap.add_argument("--archivos", nargs="+", help="genera solo estos archivos (p. ej. \"sara normal.png\")")
    ap.add_argument("--tipo", choices=["sprite", "fondo", "cg"], help="genera solo las imágenes de este tipo")
    ap.add_argument("--candidatos", type=int, default=0,
                    help="comfyui: genera N candidatos por imagen en <originales>/candidatos para elegir")
    ap.add_argument("--fuerza", type=float, default=0.55,
                    help="comfyui: cuánto cambia una expresión respecto a la referencia (0.45-0.65)")
    ap.add_argument("--originales", help="comfyui: carpeta de originales con fondo blanco "
                                         "(por defecto <carpeta de prompts.json>/originales)")
    ap.add_argument("--sin-quitar-fondo", action="store_true", help="comfyui: no aplica rembg a los sprites")
    a = ap.parse_args()

    with open(a.prompts, encoding="utf-8-sig") as f:  # tolera BOM (PowerShell)
        datos = json.load(f)
    estilo, imagenes = datos.get("estilo", ""), datos["imagenes"]

    if a.proveedor == "comfyui":
        return main_comfyui(a, datos.get("estilo_tags") or estilo, imagenes)

    proveedor = a.proveedor or next((p for p, k in CLAVES.items() if os.environ.get(k)), None)
    if a.manual or not proveedor:
        if not a.manual:
            print("No hay ninguna clave de API definida (OPENAI_API_KEY, GEMINI_API_KEY, STABILITY_API_KEY).")
        print("Prompts listos para uso manual en: " + escribir_manual(a.prompts, estilo, imagenes))
        return
    if not os.environ.get(CLAVES[proveedor]):
        sys.exit(f"Falta la variable de entorno {CLAVES[proveedor]}.")
    if not a.salida:
        sys.exit("Indica --salida (carpeta game/images).")
    os.makedirs(a.salida, exist_ok=True)

    pendientes = [i for i in imagenes if a.forzar or not os.path.exists(os.path.join(a.salida, i["archivo"]))]
    if a.solo:
        pendientes = pendientes[:a.solo]
    print(f"Proveedor: {proveedor}. Imágenes a generar: {len(pendientes)} de {len(imagenes)}.")
    transparente = proveedor == "openai"
    fallos = 0
    for n, img in enumerate(pendientes, 1):
        ruta = os.path.join(a.salida, img["archivo"])
        print(f"[{n}/{len(pendientes)}] {img['archivo']} ...", flush=True)
        try:
            png = GENERADORES[proveedor](prompt_completo(estilo, img, transparente), img.get("tipo", "fondo"))
            with open(ruta, "wb") as f:
                f.write(png)
        except Exception as e:  # seguimos con las demás
            fallos += 1
            print(f"   fallo: {e}")
        time.sleep(1)
    print(f"Terminado. Correctas: {len(pendientes) - fallos}. Fallos: {fallos}.")
    if not transparente and any(i.get("tipo") == "sprite" for i in pendientes):
        print("Nota: los sprites tienen fondo blanco; puedes quitarlo con 'rembg' (ver references/imagenes.md).")


def main_comfyui(a, estilo, imagenes):
    import comfyui_local as cl
    if not cl.disponible():
        sys.exit(f"ComfyUI no responde en {cl.URL}. Arráncalo (run_nvidia_gpu.bat) y vuelve a probar.")
    originales = a.originales or os.path.join(os.path.dirname(os.path.abspath(a.prompts)), "originales")
    os.makedirs(originales, exist_ok=True)
    seleccion = [i for i in imagenes if (not a.archivos or i["archivo"] in a.archivos)
                 and (not a.tipo or i.get("tipo", "fondo") == a.tipo)]
    ## Referencias ("<personaje> normal.png") primero: las demás expresiones dependen de ellas
    seleccion.sort(key=lambda i: 0 if i.get("tipo") == "sprite" and i["archivo"].endswith(" normal.png") else 1)

    if a.candidatos:
        carpeta = os.path.join(originales, "candidatos")
        os.makedirs(carpeta, exist_ok=True)
        for img in seleccion:
            for k in range(1, a.candidatos + 1):
                nombre = img["archivo"][:-4] + f" ({k}).png"
                print(f"{nombre} ...", flush=True)
                with open(os.path.join(carpeta, nombre), "wb") as f:
                    f.write(cl.generar(estilo, img, originales, a.fuerza, candidato=k))
        print(f"Candidatos en {carpeta}. Copia el elegido a {originales} con el nombre exacto "
              f"(p. ej. «sara normal.png») y vuelve a ejecutar sin --candidatos.")
        return

    if not a.salida:
        sys.exit("Indica --salida (carpeta game/images).")
    os.makedirs(a.salida, exist_ok=True)
    pendientes = [i for i in seleccion if a.forzar or not os.path.exists(os.path.join(a.salida, i["archivo"]))]
    if a.solo:
        pendientes = pendientes[:a.solo]
    print(f"Proveedor: comfyui ({cl.MODELO}). Imágenes a generar: {len(pendientes)}.")
    fallos = 0
    for n, img in enumerate(pendientes, 1):
        print(f"[{n}/{len(pendientes)}] {img['archivo']} ...", flush=True)
        try:
            ruta_original = os.path.join(originales, img["archivo"])
            ## Una referencia ya validada en originales/ no se regenera: se reutiliza.
            if os.path.exists(ruta_original) and not a.forzar:
                png = open(ruta_original, "rb").read()
            else:
                png = cl.generar(estilo, img, originales, a.fuerza)
                with open(ruta_original, "wb") as f:
                    f.write(png)
            if img.get("tipo") == "sprite" and not a.sin_quitar_fondo:
                png = cl.quitar_fondo(png)
            with open(os.path.join(a.salida, img["archivo"]), "wb") as f:
                f.write(png)
        except Exception as e:
            fallos += 1
            print(f"   fallo: {e}")
    print(f"Terminado. Correctas: {len(pendientes) - fallos}. Fallos: {fallos}. Originales en {originales}.")


if __name__ == "__main__":
    main()
