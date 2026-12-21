# Encuestas y registro CSV

Adaptado del diseño de evaluación de la skill escape-room-docente.

## Contenido

1. Encuestas (diseño con el profesor)
2. Registro CSV (esquema v2)
3. Entrega del CSV por el alumnado
4. Análisis de resultados de la clase
5. Privacidad

## 1. Encuestas

Se definen con el profesor en la Fase 5 y se guardan en `05_encuestas.md` y en `game/encuestas_items.rpy`.

**Encuesta previa (confianza)**, al empezar y antes de la historia:
- Una **tarea concreta y observable por concepto clave**, con la clave igual al id del concepto (`c01`, `c02`...) para poder cruzarla con los aciertos. Ejemplo: «Explicar por qué un `wait()` debe ir dentro de un `while`.», no «Entiendo wait/notify».
- Escala 1-5: Ninguna, Poca, Moderada, Bastante, Mucha.
- En evaluación inicial es el dato más valioso junto a los aciertos: muestra lo que creen saber frente a lo que saben.

**Encuesta posterior**, tras el último reto y después de la pantalla de resultados si `MOSTRAR_RESULTADOS = True`:
1. **Las mismas preguntas de confianza, con idéntica redacción y escala.** No las cambies entre pre y post: el cambio emparejado deja de ser válido.
2. **Experiencia** (acuerdo 1-5, de Totalmente en desacuerdo a Totalmente de acuerdo): comprensión, explicaciones, historia, motivación, adecuación. La de explicaciones se mantiene aunque el alumno lo acierte todo; el registro permite cruzarla con los errores.
3. **Dificultad:** Muy baja, Baja, Adecuada, Alta, Muy alta.
4. **Dos preguntas abiertas opcionales** (dudas, mejoras), de hasta 500 caracteres.

Decisiones que debe tomar el profesor:
- **Usar o no cada encuesta:** `ENCUESTA_PREVIA` y `ENCUESTA_POSTERIOR`.
- **Pedir o no un alias:** `PEDIR_ALIAS`. El identificador aleatorio de la partida basta si la entrega en Moodle ya identifica al alumno.
- **Mostrar o no los resultados antes de la encuesta final:** `MOSTRAR_RESULTADOS`. Mostrarlos da feedback, pero influye en la confianza posterior. En evaluación inicial suele convenir mostrarlos; para medir el cambio de confianza «puro», no.
- **Retocar o no los ítems de experiencia:** mantener los cinco estándar permite comparar entre juegos y cursos.
- **Formato de las escalas:** `ENCUESTA_MATRIZ`. Con `True` (recomendado) cada escala ocupa una sola pantalla en forma de tabla: ítems en filas y los 5 niveles en columnas, con los mismos textos de escala. «Continuar» no se activa hasta responder todas las filas, y hasta entonces se pueden cambiar las respuestas. Con más de `ITEMS_POR_PAGINA` ítems (7 por defecto) se reparten en varias pantallas. Así, la encuesta previa suele quedar en 1 pantalla y la posterior en 5 (confianza, experiencia, dificultad y las 2 abiertas), en lugar de 3 + n·2. Con `False`, una pregunta por pantalla. El CSV es idéntico en ambos casos: una fila por ítem y en el mismo orden, así que los datos son comparables entre juegos con uno u otro formato.

## 2. Registro CSV (esquema v2)

Un fichero por partida: `<PREFIJO_CSV>_<partida_id>.csv`. Mientras se juega se guarda como copia de seguridad en `<carpeta de guardado de Ren'Py>/registros/`; al final, el alumno guarda su copia donde quiera (ver la sección 3). UTF-8 con BOM, separador `;` (se abre bien en Excel en español) y guardado atómico tras cada evento.

| Columna | Contenido |
|---|---|
| version | 2 |
| partida_id | identificador aleatorio de la partida |
| alias | alias del alumno (si se pide) |
| modo | adquisicion / evaluacion / repaso |
| evento | inicio_partida, alias, inicio_encuesta, encuesta, fin_encuesta, inicio_juego, inicio_reto, respuesta, fin_reto, fin_juego, partida_cargada, fin_partida |
| fecha_hora | ISO 8601 con zona horaria |
| inicio_partida / fin_partida | fechas de la partida (fin_partida se rellena en todas las filas al terminar) |
| tiempo_total_s | segundos desde el inicio (reloj monotónico) |
| reto | concepto en curso (`c01`...) o `ods` |
| tiempo_reto_s | segundos desde que empezó ese concepto |
| decision | id de la pregunta (`c01_p1`), de la decisión (`ods_lanzamiento`) o de la encuesta (`pre.c01`, `post.historia`) |
| opcion | letra ORIGINAL de la opción (A, B, C… en el orden de `historia.rpy`, aunque se muestren barajadas), `NS` = No lo sé, `texto` = respuesta escrita; en encuestas, 1-5 o el texto |
| texto_opcion | texto de la opción elegida o lo escrito |
| correcta | 1 / 0; vacío en decisiones de criterio (ODS) y encuestas |
| intento | nº de intento en esa pregunta |
| errores_acumulados | fallos acumulados en esa pregunta |
| acierto_primera | 1 si acertó al primer intento |
| estado_partida | en_curso, completada o interrumpida |

Notas:
- **Tiempo de juego sin encuestas:** `tiempo_total_s` de `fin_juego` menos el de `inicio_juego`.
- **Tiempo por concepto:** el valor de `tiempo_reto_s` en `fin_reto`. Un concepto empieza con `marcar_concepto()` y termina cuando empieza otro.
- **Rollback desactivado:** el registro no se puede deshacer y una respuesta no se «borra» con la rueda del ratón.
- **Partidas guardadas:** el registro no viaja dentro de ellas. Al cargar una partida se abre un CSV nuevo con el evento `partida_cargada` y el mismo alias. En el análisis se trata como otra partida, normalmente incompleta.
- **Cierre del juego:** si se cierra a mitad, el CSV queda `interrumpida` con lo anotado hasta ese momento.
- **Cambios de esquema:** si añades columnas, sube `VERSION_ESQUEMA`. El script de análisis tolera columnas ausentes.

## 3. Entrega del CSV por el alumnado

- **Escritorio:** al final, la pantalla «Registro de tu partida» tiene un botón «Guardar CSV en…» que abre el diálogo «Guardar como» del sistema (empieza en el Escritorio), y botones para guardarlo directamente en Escritorio, Documentos o Descargas. Después muestra la ruta completa y un botón «Abrir carpeta». Si el alumno pulsa «Terminar» sin haber guardado la copia, el juego le avisa. La copia de seguridad sigue en la carpeta de guardado de Ren'Py (`%APPDATA%\RenPy\<save_directory>\registros` en Windows) por si se olvida.
- **Web:** el botón «Descargar CSV» lo descarga desde el navegador. Comprueba en el navegador real que la descarga funciona, porque una compilación correcta no lo garantiza. En plataformas como itch.io el juego corre dentro de un iframe; pruébalo allí.
- **Flujo de aula recomendado:** enlace al juego desde Moodle (o similar) → partida con encuestas → descarga del CSV → entrega en una tarea que acepte `.csv`. La subida automática necesitaría integración adicional.
- **Distribución:** excluye de la versión publicada los CSV de prueba y las partidas guardadas. En la versión web debe viajar `registro_partida.py`.

## 4. Análisis de resultados de la clase

Reúne los CSV entregados en `proyectos/<slug>/resultados/` y ejecuta:

```
python scripts/analizar_resultados.py proyectos/<slug>/resultados --salida proyectos/<slug>/informe --conceptos proyectos/<slug>/01_analisis.md
```

Genera `partidas.csv`, `preguntas.csv`, `conceptos.csv`, `encuesta.csv`, `abiertas.md` e `informe.md`. Prioridades al comentar los resultados con el profesor:
1. **Acierto a la primera por concepto y por pregunta.** Con reintentos, el acierto final casi siempre es del 100 %.
2. **Distractor más elegido:** el error conceptual más extendido, para trabajarlo en la siguiente clase.
3. **Cambio de confianza emparejado** (pre → post de la misma partida), comparado con los aciertos. Si la confianza es alta y los aciertos bajos, hay sobreconfianza.
4. **Tiempos:** detectan escenas demasiado largas, aunque incluyen lectura y pausas.
5. **Respuestas abiertas:** léelas enteras, no las resumas en exceso.

Limitaciones que hay que decir siempre: la confianza es autopercepción; con pocos alumnos no hay conclusiones causales; las pruebas automáticas o al azar no sirven para calibrar dificultad ni duración.

## 5. Privacidad

- Por defecto no se pide alias (`PEDIR_ALIAS = False`): el CSV solo tiene un identificador aleatorio.
- Si se pide alias, recomienda que no sea el nombre completo.
- Los CSV de alumnos son datos personales del curso: guárdalos en la carpeta del proyecto, no los publiques ni los subas a servicios externos sin que el profesor lo indique.
