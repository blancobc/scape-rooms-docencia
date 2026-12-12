## encuestas_items.rpy — preguntas de las encuestas de ESTE juego (ver 04_encuestas.md)
## Claves cortas, sin espacios ni acentos: aparecen en el CSV como pre.<clave> / post.<clave>.

## Confianza (1 Ninguna – 5 Mucha). Se repiten IDÉNTICAS antes y después.
## Una tarea concreta y observable por concepto clave.
define ENCUESTA_CONFIANZA = (
    ("c01", "Predecir qué documentos devuelve una consulta con $exists: false cuando unos documentos no tienen el campo y otros lo tienen a null."),
    ("c02", "Escribir un find con filtro, proyección (sin _id) y orden, y decir cuántos documentos modifica updateOne frente a updateMany."),
    ("c03", "Explicar cuándo una consulta sobre un array de subdocumentos necesita $elemMatch."),
    ("c04", "Escribir un pipeline aggregate que sume un importe por grupo y ordene el resultado."),
    ("c05", "Decidir y justificar si embeber o referenciar una relación 1:N según su cardinalidad."),
    ("c06", "Interpretar COLLSCAN frente a IXSCAN en explain() y elegir el índice que acelera una consulta."),
    ("c07", "Escribir un punto GeoJSON correcto y elegir entre $near, $geoWithin, $geoIntersects y $geoNear."),
    ("c08", "Explicar qué ocurre cuando cae el primario de un replica set y elegir una shard key adecuada."),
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
