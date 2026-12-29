## encuestas_items.rpy — preguntas de las encuestas de ESTE juego (ver 04_encuestas.md)
## Claves cortas, sin espacios ni acentos: aparecen en el CSV como pre.<clave> / post.<clave>.

## Confianza (1 Ninguna – 5 Mucha). Se repiten IDÉNTICAS antes y después.
## Una tarea concreta y observable por concepto clave.
define ENCUESTA_CONFIANZA = (
    ("c01", "Explicar con un ejemplo por qué una base de datos garantiza mejor la consistencia que un conjunto de ficheros y qué cambios no obligan a tocar las aplicaciones."),
    ("c02", "Identificar la clave primaria y las claves ajenas de un esquema de varias tablas."),
    ("c03", "Elegir entre UNIQUE, NOT NULL, CHECK, FOREIGN KEY o un disparador para cada regla de negocio de un enunciado."),
    ("c04", "Escoger el tipo de dato de una columna y decidir en qué columnas conviene crear un índice."),
    ("c05", "Escribir una consulta SELECT con WHERE, NULL, LIKE y ORDER BY."),
    ("c06", "Escribir una consulta con JOIN y GROUP BY ... HAVING, incluido un LEFT JOIN."),
    ("c07", "Crear o modificar una tabla y una vista, y dar permisos sobre la vista en vez de sobre la tabla."),
    ("c08", "Decidir qué instrucciones forman una transacción y qué lógica va en un procedimiento o en un disparador."),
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
