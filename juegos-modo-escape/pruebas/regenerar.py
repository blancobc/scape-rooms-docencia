#!/usr/bin/env python3
"""Vuelve a crear un juego mientras está abierto y comprueba que se cierra sin error.

    python3 regenerar.py <SDK> <carpeta de trabajo>

Hay una sincronización con archivos: el juego avisa cuando está en marcha, se regenera
y entonces se le pide que se cierre, como al cerrar la ventana.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
from rutas import BIBLIOTECA, DE_PRUEBA, SCRIPTS

PRUEBA = '''
init python:
    import os
    def senal(nombre):
        return os.path.join(os.environ["SENALES"], nombre)

testcase default:
    $ guarda.sin_espera = True
    click "Empezar"
    click id "item_0_3"
    click "Siguiente"
    advance until screen "sala"
    $ persistent.marca_de_prueba = "conservada"
    $ renpy.save_persistent()
    $ open(senal("en_marcha"), "w").close()
    pause until eval (os.path.exists(senal("regenerado"))) timeout 60.0
    click id "zona_mesa"
    advance until screen "sala"
    $ open(senal("sigue"), "w").close()
    run Quit(confirm=False)
'''


def main():
    sdk, carpeta = (Path(a) for a in sys.argv[1:3])
    shutil.copytree(DE_PRUEBA / "ida-y-vuelta", carpeta)
    (carpeta / "pruebas.rpy").write_text(PRUEBA, encoding="utf-8")
    orden = [sys.executable, str(SCRIPTS / "crear_juego.py"), str(carpeta), "--biblioteca", str(BIBLIOTECA), "--pruebas"]
    subprocess.run(orden, check=True, capture_output=True)
    saves = carpeta / "renpy" / "game" / "saves"
    entorno = dict(os.environ, SENALES=str(carpeta))
    # Sin --savedir, como cuando lo abre una persona: se escribe también en game/saves.
    juego = subprocess.Popen([str(sdk / "renpy.sh"), str(carpeta / "renpy"), "test", "default"], env=entorno,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    limite = time.monotonic() + 60
    while not (carpeta / "en_marcha").exists():
        if juego.poll() is not None or time.monotonic() > limite:
            juego.kill()
            sys.exit("El juego no ha llegado a la sala\n" + juego.communicate()[0][-3000:])
        time.sleep(0.05)
    persistente = (saves / "persistent").is_file()
    subprocess.run(orden, check=True, capture_output=True)
    (carpeta / "regenerado").touch()
    salida = juego.communicate(timeout=60)[0]
    fallos = []
    if not persistente:
        fallos.append("no había game/saves/persistent: la prueba no demuestra nada")
    if not (saves / "persistent").is_file():
        fallos.append("se ha perdido game/saves/persistent")
    if not (carpeta / "sigue").exists():
        fallos.append("el juego no siguió después de regenerarlo")
    if (carpeta / "renpy" / "traceback.txt").exists():
        fallos.append("hay traceback.txt:\n" + (carpeta / "renpy" / "traceback.txt").read_text(encoding="utf-8")[:900])
    if juego.returncode:
        fallos.append("código de salida %d\n%s" % (juego.returncode, salida[-1500:]))
    print("Regenerado con el juego abierto y cerrado sin error OK" if not fallos else "\n".join(fallos))
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
