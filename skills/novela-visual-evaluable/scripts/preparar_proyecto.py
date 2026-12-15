"""Crea un proyecto Ren'Py listo para usar a partir de la plantilla de la skill.

Uso:
    python preparar_proyecto.py <destino> --titulo "Título del juego" --id identificador-unico
                                [--sdk RUTA_SDK] [--acento "#2a9d8f"] [--fondo "#fdf6ec"]

Pasos:
  1. Copia assets/renpy_template al destino (debe no existir o estar vacío).
  2. Pone TITULO_JUEGO, PREFIJO_CSV y PORTADA_ACENTO en configuracion.rpy.
  3. Si encuentra el SDK de Ren'Py 8: genera la interfaz en español a 1920x1080
     (screens.rpy, gui.rpy, options.rpy, gui/), completa las imágenes de botones
     que el generador no crea (desde the_question) y ajusta config.name,
     build.name y config.save_directory en options.rpy.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parents[1] / "assets" / "renpy_template"


def buscar_sdk():
    candidatos = []
    for base in [Path.home(), Path.home() / "Downloads", Path.home() / "Desktop", Path("C:/")]:
        candidatos += sorted(glob.glob(str(base / "renpy-8*-sdk")), reverse=True)
    for c in candidatos:
        if (Path(c) / "renpy.py").exists():
            return Path(c)
    return None


def python_sdk(sdk):
    for sub in ["py3-windows-x86_64/python.exe", "py3-linux-x86_64/python", "py3-mac-universal/python"]:
        p = sdk / "lib" / sub
        if p.exists():
            return p
    return None


def generar_gui(sdk, destino, acento, fondo):
    py = python_sdk(sdk)
    if py is None:
        print("AVISO: no encuentro el Python del SDK; no se genera la interfaz.")
        return False
    with tempfile.TemporaryDirectory() as tmp:
        objetivo = Path(tmp) / destino.name
        cmd = [str(py), "renpy.py", "launcher", "generate_gui", str(objetivo), "--start",
               "--width", "1920", "--height", "1080", "--accent", acento, "--boring", fondo,
               "--light", "--language", "spanish", "--template", "gui"]
        r = subprocess.run(cmd, cwd=sdk, capture_output=True, text=True)
        game_gen = objetivo / "game"
        if r.returncode != 0 or not (game_gen / "screens.rpy").exists():
            print("AVISO: falló generate_gui:\n" + (r.stdout + r.stderr)[-1500:])
            return False
        juego = destino / "game"
        for nombre in ["gui.rpy", "options.rpy", "screens.rpy"]:
            shutil.copy2(game_gen / nombre, juego / nombre)
        shutil.copytree(game_gen / "gui", juego / "gui", dirs_exist_ok=True)
    ## Imágenes de botones/barras que generate_gui no crea
    ejemplo = sdk / "the_question" / "game" / "gui"
    copiadas = 0
    if ejemplo.exists():
        for f in ejemplo.rglob("*"):
            if f.is_file():
                dest = destino / "game" / "gui" / f.relative_to(ejemplo)
                if not dest.exists():
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, dest)
                    copiadas += 1
    print(f"Interfaz generada; imágenes de interfaz completadas: {copiadas}.")
    return True


def ajustar_options(destino, titulo, ident):
    ruta = destino / "game" / "options.rpy"
    texto = ruta.read_text(encoding="utf-8-sig")
    texto = re.sub(r'^define config\.name = .*$', 'define config.name = _(' + _cadena(titulo) + ')', texto, flags=re.M)
    texto = re.sub(r'^define build\.name = .*$', 'define build.name = "' + ident + '"', texto, flags=re.M)
    texto = re.sub(r'^define config\.save_directory = .*$', 'define config.save_directory = "' + ident + '"', texto, flags=re.M)
    ruta.write_text(texto, encoding="utf-8")


def ajustar_configuracion(destino, titulo, ident, acento):
    ruta = destino / "game" / "configuracion.rpy"
    texto = ruta.read_text(encoding="utf-8")
    texto = re.sub(r'^define TITULO_JUEGO = .*$', "define TITULO_JUEGO = " + _cadena(titulo), texto, flags=re.M)
    texto = re.sub(r'^define PREFIJO_CSV = .*$', 'define PREFIJO_CSV = "' + ident.replace("-", "_") + '"', texto, flags=re.M)
    texto = re.sub(r'^define PORTADA_ACENTO = .*$', 'define PORTADA_ACENTO = "' + acento + '"', texto, flags=re.M)
    ruta.write_text(texto, encoding="utf-8")


def _cadena(t):
    return '"' + t.replace("\\", "\\\\").replace('"', '\\"').replace("[", "[[").replace("{", "{{") + '"'


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--id", required=True, help="minúsculas, números y guiones; único por juego")
    ap.add_argument("--sdk", type=Path, help="carpeta del SDK de Ren'Py 8 (si no, se busca)")
    ap.add_argument("--acento", default="#2a9d8f")
    ap.add_argument("--fondo", default="#fdf6ec")
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.id):
        ap.error("--id debe usar minúsculas, números y guiones")
    if a.destino.exists() and (not a.destino.is_dir() or any(a.destino.iterdir())):
        ap.error("el destino debe no existir o estar vacío")

    shutil.copytree(PLANTILLA, a.destino, dirs_exist_ok=True)
    ajustar_configuracion(a.destino, a.titulo, a.id, a.acento)
    print(f"Plantilla copiada en {a.destino.resolve()}")

    sdk = a.sdk or buscar_sdk()
    if sdk is None:
        print("AVISO: no se ha encontrado el SDK de Ren'Py 8. El juego funciona, pero sin interfaz "
              "completa; vuelve a generarla cuando esté instalado (ver references/renpy.md).")
        return
    print(f"SDK: {sdk}")
    if generar_gui(sdk, a.destino, a.acento, a.fondo):
        ajustar_options(a.destino, a.titulo, a.id)
        print("options.rpy ajustado (nombre, build y carpeta de guardado).")


if __name__ == "__main__":
    main()
