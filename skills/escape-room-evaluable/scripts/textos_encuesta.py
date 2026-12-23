"""Textos comunes de la encuesta final. Los usan leer_juego.py y analizar_resultados.py, que
tiene que funcionar sin PyYAML. `{tema}` es `juego.tema`."""

EXPERIENCIA = (
    ("comprension", "El juego me ha ayudado a comprender mejor {tema}."),
    ("explicaciones", "Las explicaciones de las respuestas me han ayudado a entender mis errores."),
    ("historia", "La historia ha mantenido mi interés durante la actividad."),
    ("motivacion", "La actividad ha aumentado mi motivación para practicar con ejercicios sobre {tema}."),
    ("adecuacion", "Considero adecuado utilizar juegos de este tipo para aprender contenidos de la asignatura."),
)
ESCAPE = (
    ("escape_interes", "Buscar objetos y abrir candados ha hecho la actividad más interesante."),
    ("escape_presion", "La cuenta atrás me ha hecho sentir una presión excesiva."),
)
DIFICULTAD = ("dificultad", "¿Cómo valorarías la dificultad del juego?")


def texto_experiencia(item, texto, tema, propios=None):
    """El que lee el alumnado: el propio del juego o el común con su tema."""
    return str((propios or {}).get(item) or texto.replace("{tema}", tema))
