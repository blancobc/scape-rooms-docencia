## encuestas_items.rpy — preguntas de las encuestas de ESTE juego (ver 04_encuestas.md)
## Claves cortas, sin espacios ni acentos: aparecen en el CSV como pre.<clave> / post.<clave>.

## Confianza (1 Ninguna – 5 Mucha). Se repiten IDÉNTICAS antes y después.
## Una tarea concreta y observable por concepto clave.
define ENCUESTA_CONFIANZA = (
    ("c01", "Explicar con un ejemplo el concepto de ejemplo 1."),
    ("c02", "Resolver un ejercicio que use el concepto de ejemplo 2."),
)

## Experiencia (1 Totalmente en desacuerdo – 5 Totalmente de acuerdo). Solo al final.
define ENCUESTA_EXPERIENCIA = (
    ("comprension", "El juego me ha ayudado a comprender mejor los contenidos de la actividad."),
    ("explicaciones", "Las explicaciones de las respuestas me han ayudado a entender mis errores."),
    ("historia", "La historia ha mantenido mi interés durante la actividad."),
    ("motivacion", "La actividad ha aumentado mi motivación para practicar estos contenidos."),
    ("adecuacion", "Considero adecuado utilizar juegos de este tipo para aprender contenidos de la asignatura."),
)

## Preguntas abiertas opcionales (solo al final). Siempre hay además "dificultad".
define ENCUESTA_ABIERTAS = (
    ("dudas", "¿Qué aspecto de los contenidos te sigue generando más dudas?"),
    ("mejoras", "¿Qué cambiarías para mejorar la actividad?"),
)
