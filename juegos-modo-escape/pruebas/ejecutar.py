#!/usr/bin/env python3
"""Ejecuta todas las pruebas a la vez, cada partida en su propia copia.

    python3 ejecutar.py --sdk <SDK de Ren'Py>

Escribe solo en .trabajo (copias, partidas y CSV) y capturas, en esta carpeta. Al empezar vacía las dos.
La skill y los juegos publicados solo se leen: su ruta está en rutas.py.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import BIBLIOTECA, CAPTURAS, DE_PRUEBA, EJEMPLO, PRUEBAS, PUBLICADOS, QUE_NO_FALTE_NADIE, SCRIPTS, SIGNATURA_PERDIDA, SKILL, TRABAJO, VASO_DOBLE

# «muestra» es el ejemplo de la skill. Todos se copian a .trabajo: en su carpeta no se crea nada.
JUEGOS = {"muestra": EJEMPLO,
          "vaso-doble": VASO_DOBLE, "signatura-perdida": SIGNATURA_PERDIDA, "que-no-falte-nadie": QUE_NO_FALTE_NADIE,
          **{n: DE_PRUEBA / n for n in ("una-sala", "dos-salas", "ida-y-vuelta", "cinco-tipos", "medidas", "marcas")}}

# El mismo juego en repaso, solo para probarlo: sus pruebas están en juegos/<nombre>.
EN_REPASO = {"muestra-repaso": "muestra", "vaso-doble-repaso": "vaso-doble", "cinco-tipos-repaso": "cinco-tipos", "marcas-repaso": "marcas"}
# Donde hay pasos de `tabla`, `completar` u `ordenar`: medidas.rpy compara las cuentas con lo dibujado.
CON_MEDIDAS = ("muestra", "muestra-repaso", "signatura-perdida", "que-no-falte-nadie", "una-sala", "cinco-tipos", "medidas", "marcas", "marcas-repaso")


def pruebas_de(juego):
    return (DE_PRUEBA / juego if juego in EN_REPASO else JUEGOS[juego]) / "pruebas.rpy"


def copiar(juego, carpeta):
    shutil.copytree(JUEGOS[EN_REPASO.get(juego, juego)], carpeta, ignore=shutil.ignore_patterns("renpy"))
    if juego in EN_REPASO:
        ficha = carpeta / "juego.yaml"
        texto, cambios = re.subn(r"\buso: adquisicion\b", "uso: repaso", ficha.read_text(encoding="utf-8"))
        assert cambios == 1, "no se ha podido pasar %s a repaso" % juego
        ficha.write_text(texto, encoding="utf-8")
        shutil.copyfile(pruebas_de(juego), carpeta / "pruebas.rpy")


def lanzar(orden, entorno):
    try:
        r = subprocess.run([str(o) for o in orden], env=entorno, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        return 1, "TIEMPO AGOTADO\n%s" % (e.stdout or "")


def unitarias(nombre, _opciones, entorno):
    codigo, salida = lanzar([sys.executable, PRUEBAS / nombre], entorno)
    return nombre, codigo, salida.strip().splitlines()[-3] + " " + salida.strip().splitlines()[-1], salida


def regenerar(_nombre, opciones, entorno):
    shutil.rmtree(TRABAJO / "regenerar", ignore_errors=True)
    codigo, salida = lanzar([sys.executable, PRUEBAS / "regenerar.py", opciones.sdk, TRABAJO / "regenerar"], entorno)
    return "regenerar con el juego abierto", codigo, salida.strip().splitlines()[-1], salida


def partida(tarea, opciones, entorno):
    juego, caso = tarea
    carpeta = TRABAJO / ("%s-%s" % (juego, caso))
    shutil.rmtree(carpeta, ignore_errors=True)
    copiar(juego, carpeta)
    if caso == "medidas":
        shutil.copyfile(PRUEBAS / "medidas.rpy", carpeta / "pruebas.rpy")
    codigo, salida = lanzar([sys.executable, SCRIPTS / "crear_juego.py", carpeta, "--biblioteca", BIBLIOTECA, "--pruebas"], entorno)
    if codigo == 0:
        orden = [opciones.sdk / "renpy.sh", carpeta / "renpy", "--savedir", carpeta / "partidas"]
        orden += ["lint", "--error-code"] if caso == "lint" else ["test", caso, "--overwrite-screenshots"]
        codigo, salida = lanzar(orden, entorno)
    capturas = carpeta / "renpy" / "tests" / "screenshots"
    if capturas.is_dir():
        shutil.copytree(capturas, CAPTURAS / juego, dirs_exist_ok=True)
    resumen = re.findall(r"(?:Assertions|Test cases)[^\n]*", salida)
    return "%s · %s" % tarea, codigo, " / ".join(" ".join(r.split()) for r in resumen), salida


def analizar_partidas(entorno):
    """Los CSV que han dejado las partidas de repaso, con el script de análisis. Devuelve los fallos."""
    fallos = 0
    esperado = {"muestra-repaso": ("muestra", ["1 completada", "0 de 1 (0,0 %)", "comprender mejor la citación de fuentes"]),
                "vaso-doble-repaso": ("vaso-doble", ["1 completada", "0 de 1 (0,0 %)", "practicar con diagramas de estados"]),
                # Una sin fallos, otra que los agota todos, un abandono y la de las flechas, que se interrumpe.
                "signatura-perdida": ("signatura-perdida", ["2 completadas y 2 sin completar", "1 de 2 (50,0 %)", "comprender mejor los punteros en C", "código con `&` y `*`"])}
    for juego, (original, textos) in esperado.items():
        salida = TRABAJO / ("informe-" + juego)
        codigo, texto = lanzar([sys.executable, SCRIPTS / "analizar_resultados.py",
                                *TRABAJO.glob(juego + "-*/partidas/registros"), "--salida", salida, "--juego", JUEGOS[original]], entorno)
        informe = (salida / "informe.md").read_text(encoding="utf-8") if codigo == 0 else ""
        bien = all(x in informe for x in ["uso «repaso»"] + textos)
        print("%s  análisis de %s  %s" % ("BIEN " if bien else "FALLA", juego, texto.strip()))
        fallos += not bien
    return fallos


def estado_del_repositorio():
    return {str(r): (r.stat().st_size, r.stat().st_mtime_ns) for c in (SKILL, PUBLICADOS) for r in c.rglob("*")
            if r.is_file() and PRUEBAS not in r.parents}


def repositorio_intacto(antes):
    """Las pruebas no crean, cambian ni quitan nada en la skill ni en los juegos publicados. Devuelve los fallos."""
    ahora = estado_del_repositorio()
    cambios = sorted(r for r in antes.keys() | ahora.keys() if antes.get(r) != ahora.get(r))
    print("%s  la skill y los juegos publicados siguen igual  %s" % ("FALLA" if cambios else "BIEN ", " ".join(cambios)))
    return bool(cambios)


def main():
    argumentos = argparse.ArgumentParser(description="Ejecuta todas las pruebas.")
    argumentos.add_argument("--sdk", type=Path, required=True)
    argumentos.add_argument("--solo", default="", help="solo las tareas cuyo nombre contiene este texto, como «muestra-default»")
    opciones = argumentos.parse_args()
    antes = estado_del_repositorio()
    for carpeta in (TRABAJO, CAPTURAS):
        if not opciones.solo:
            shutil.rmtree(carpeta, ignore_errors=True)
        carpeta.mkdir(exist_ok=True)
    entorno = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                   # Con --savedir, Ren'Py sigue dejando copias de los .rpy en ~/.renpy: así van a .trabajo.
                   RENPY_PATH_TO_SAVES=str(TRABAJO / "renpy"))
    tareas = [(unitarias, n) for n in ("test_motor.py", "test_comprobar.py", "test_diagrama.py", "test_repaso.py", "test_analisis.py", "test_signatura_perdida.py")]
    tareas.append((regenerar, "regenerar"))
    for juego in (*JUEGOS, *EN_REPASO):
        casos = re.findall(r"^testcase (\w+):", pruebas_de(juego).read_text(encoding="utf-8"), re.M)
        casos += ["medidas"] if juego in CON_MEDIDAS else []
        tareas += [(partida, (juego, caso)) for caso in ["lint"] + casos]
    if opciones.solo:
        tareas = [t for t in tareas if re.search(opciones.solo, "-".join(t[1]) if isinstance(t[1], tuple) else t[1])]
    fallos = 0
    with ThreadPoolExecutor(max_workers=max(1, min(12, (os.cpu_count() or 1) * 3 // 4))) as grupo:
        for nombre, codigo, resumen, salida in grupo.map(lambda t: t[0](t[1], opciones, entorno), tareas):
            print("%s  %s  %s" % ("BIEN " if codigo == 0 else "FALLA", nombre, resumen))
            if codigo:
                fallos += 1
                print(salida[-3500:])
    if not opciones.solo:
        fallos += analizar_partidas(entorno)
    fallos += repositorio_intacto(antes)
    print("Todo pasa" if not fallos else "%d tareas fallan" % fallos)
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
