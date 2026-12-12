# DataLupa: la estafa de las entradas

Eres becario en DataLupa, una agencia de detectives de datos. Las entradas de un festival universitario han desaparecido en minutos y alguien las revende a precio de oro. A lo largo de la jornada analizarás registros de llamadas, transacciones bancarias y ubicaciones GPS con MongoDB para dar con el sospechoso.

El juego repasa ocho conceptos de MongoDB y GeoJSON: el modelo documental (ausente frente a `null`), las consultas y modificaciones (`find`, proyección, `updateOne`, `updateMany`, `upsert`), los arrays y `$elemMatch`, la agregación con `aggregate`, el modelado (embeber o referenciar), los índices y `explain()`, los datos geoespaciales (`2dsphere`, `$near`, `$geoWithin`, `$geoIntersects`) y la replicación y el sharding. Incluye 17 preguntas con dos intentos cada una y una explicación cuando se falla el segundo. La decisión final está vinculada al **ODS 16, Paz, justicia e instituciones sólidas**: ¿usar la ubicación de 8.000 móviles o solo la del sospechoso con orden judicial? Cada opción lleva a un final distinto.

- [Ejecutable para Windows](datalupa.exe), para jugar directamente sin instalar nada.
- [Lanzador para Linux y macOS](datalupa.sh), que ejecuta el juego en esos sistemas. No se ha probado en ellos y, en macOS, el juego no está firmado.
- [`game`](game), con el código compilado y las ilustraciones del juego.
- [`lib`](lib) y [`renpy`](renpy), con el motor Ren'Py 8.6.2 necesario para ejecutarlo.
- [Resultados](resultados), con el [informe](resultados/informe.md) del análisis de las partidas de una clase y las [respuestas abiertas](resultados/abiertas.md) del alumnado.

La actividad incluye encuestas antes y después del juego. Al finalizar permite obtener un CSV con sus respuestas, los tiempos de partida y de cada reto, las opciones elegidas (también los distractores) y los reintentos. El alumnado puede entregar ese archivo en una tarea de Moodle. La confianza en cada concepto se responde en una matriz inicial y otra final con la misma redacción. La valoración de la experiencia se reúne en una matriz final de cinco ítems, seguida de la dificultad percibida y dos preguntas abiertas opcionales (dudas y mejoras). El diseño y los criterios de análisis se detallan en la [fase 4](../Fase4_Diseno_Instrumentos_Evaluacion.md).

| | |
|---|---|
| Asignatura | Bases de Datos Avanzadas: MongoDB y GeoJSON |
| Propósito | Repaso y consolidación |
| Duración estimada | Unos 35 min con encuestas |
| Idioma | Español |
| Motor | Ren'Py 8.6.2 |

Para jugar, descarga esta carpeta completa y ejecuta `datalupa.exe` (Windows) o `datalupa.sh` (Linux y macOS). Los archivos `game`, `lib` y `renpy` deben quedarse junto al ejecutable. No hay versión web; el juego se distribuye solo para escritorio.

Las ilustraciones de DataLupa se han generado con inteligencia artificial (Animagine XL 4.0) y se han seleccionado y adaptado para la actividad.
