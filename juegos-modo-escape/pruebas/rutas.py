"""Dónde está cada cosa. Si algo cambia de sitio en el repositorio, se corrige aquí.

La skill y los juegos publicados solo se leen: lo que crean las pruebas va a .trabajo.
"""
from pathlib import Path

PRUEBAS = Path(__file__).resolve().parent
REPO = PRUEBAS.parents[1]
SKILL = REPO / "skills" / "escape-room-evaluable"
PUBLICADOS = REPO / "juegos-modo-escape"
SCRIPTS = SKILL / "scripts"
PLANTILLA = SKILL / "assets" / "plantilla" / "game"
EJEMPLO = SKILL / "assets" / "ejemplo"
BIBLIOTECA = SKILL / "assets" / "biblioteca"

TRABAJO = PRUEBAS / ".trabajo"
CAPTURAS = PRUEBAS / "capturas"
DE_PRUEBA = PRUEBAS / "juegos"          # juegos sin historia, cada uno para probar algo
VASO_DOBLE = PUBLICADOS / "vaso-doble" / "plantilla"
PILOTO = PUBLICADOS / "vaso-doble" / "piloto"
QUE_NO_FALTE_NADIE = PUBLICADOS / "que-no-falte-nadie"
SIGNATURA_PERDIDA = PUBLICADOS / "signatura-perdida"
