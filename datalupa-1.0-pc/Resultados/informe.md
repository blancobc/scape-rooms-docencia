# Informe de resultados

- Partidas encontradas: 4 ({'completada': 4}).
- Analizadas: 4 (4 completadas).
- Tiempo de juego (sin encuestas): mediana 21.4 min, mín. 18.1, máx. 30.3.

## Por concepto

| Concepto | Acierto a la primera | Tiempo medio | Confianza pre → post (cambio emparejado, n) |
|---|---|---|---|
| c01 Modelo documental | 87.5 % | 143.36 s | 2.25 → 4.5 (2.25, n=4) |
| c02 Consultas y modificaciones (CRUD) | 37.5 % | 158.2 s | 3.0 → 4.0 (1.0, n=4) |
| c03 Consultas sobre arrays y documentos embebidos | 75.0 % | 153.64 s | 3.0 → 4.25 (1.25, n=4) |
| c04 Agregación | 75.0 % | 269.22 s | 2.75 → 4.0 (1.25, n=4) |
| c05 Modelado: embeber o referenciar | 100.0 % | 151.63 s | 4.0 → 4.75 (0.75, n=4) |
| c06 Índices y plan de ejecución | 100.0 % | 97.04 s | 1.5 → 3.75 (2.25, n=4) |
| c07 Datos geoespaciales (GeoJSON) | 58.3 % | 172.31 s | 2.75 → 3.5 (0.75, n=4) |
| c08 Replicación y sharding | 75.0 % | 152.61 s | 2.5 → 4.0 (1.5, n=4) |

## Preguntas con más dificultad (acierto a la primera < 50 %)

- **c02_p1** (c02): 0.0 % a la primera. Distractor más elegido: B — find({duracion: {$gt: 60}}, {origen: 1, fecha: 1})

## Cómo leer estos datos

- El acierto a la primera es el mejor indicador de comprensión; el acierto final depende de los reintentos.
- La confianza es autopercepción, no conocimiento. El cambio solo se calcula con partidas que tienen pre y post.
- Los tiempos incluyen lectura y pausas. Con pocos alumnos, las diferencias no permiten conclusiones causales.
- El distractor más elegido señala el error conceptual más frecuente: buen punto de partida para la siguiente clase.
