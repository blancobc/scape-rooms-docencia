# Entradas a las doce

El viernes a las 12:00 salen a la venta las entradas del festival de la facultad y el año pasado el único servidor se cayó. Leo, Sara y Jon tienen una semana para montar la venta sobre Apache Cassandra, y tú te unes al equipo para que no vuelva a pasar.

El juego repasa seis conceptos de Cassandra: la arquitectura distribuida y la replicación, la consistencia configurable, la escritura, la lectura y el borrado (commit log, MemTable, SSTables y tombstones), la clave primaria y el upsert, las consultas CQL con `ALLOW FILTERING` e índices, y el modelado guiado por consultas. Incluye 12 preguntas con dos intentos cada una y una explicación cuando se falla el segundo. El último reto incorpora una decisión sobre cuántos nodos y réplicas mantener encendidos tras la venta, vinculada al **ODS 12, Producción y consumo responsables**. Cada opción lleva a un final distinto.

- [Ejecutable para Windows](entradas-a-las-doce.exe), para jugar directamente sin instalar nada.
- [Lanzador para Linux y macOS](entradas-a-las-doce.sh), que ejecuta el juego en esos sistemas. No se ha probado en ellos y, en macOS, el juego no está firmado.
- [`game`](game), con el código compilado y las ilustraciones del juego.
- [`lib`](lib) y [`renpy`](renpy), con el motor Ren'Py 8.6.1 necesario para ejecutarlo.
- [Resultados](resultados), con el [informe](resultados/informe.md) del análisis de las partidas de una clase y las [respuestas abiertas](resultados/abiertas.md) del alumnado.

La actividad incluye encuestas antes y después del juego. Al finalizar permite obtener un CSV con sus respuestas, los tiempos de partida y de cada reto, las opciones elegidas y los reintentos. El alumnado puede entregar ese archivo en una tarea de Moodle. La confianza en cada concepto se responde en una matriz inicial y otra final con la misma redacción. La valoración de la experiencia se reúne en una matriz final de cinco ítems, seguida de la dificultad percibida y dos preguntas abiertas opcionales (dudas y mejoras). Esta versión pide un alias al comenzar, que conviene que no sea el nombre completo. El diseño y los criterios de análisis se detallan en la [fase 4](../Fase4_Diseno_Instrumentos_Evaluacion.md).

| | |
|---|---|
| Asignatura | Bases de Datos Avanzadas, 4.º Grado en Ingeniería Informática |
| Propósito | Repaso y consolidación |
| Duración estimada | Unos 25 min |
| Idioma | Español, con los términos técnicos y el CQL en inglés |
| Motor | Ren'Py 8.6.1 |

Para jugar, descarga esta carpeta completa y ejecuta `entradas-a-las-doce.exe` (Windows) o `entradas-a-las-doce.sh` (Linux y macOS). Los archivos `game`, `lib` y `renpy` deben quedarse junto al ejecutable. No hay versión web; el juego se distribuye solo para escritorio.

Las ilustraciones se han generado con inteligencia artificial y se han seleccionado y adaptado para la actividad. El juego se ha desarrollado en el marco del proyecto de innovación «Escape rooms digitales narrativos como herramienta de aprendizaje activo y de evaluación» de la Universidad de Cantabria.
