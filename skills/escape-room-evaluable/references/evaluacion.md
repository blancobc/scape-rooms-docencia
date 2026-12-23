# Evaluación

Encuestas, registro de cada partida y lectura de los resultados.

## 1. Encuestas

**Antes del juego:** «¿Qué seguridad tienes de poder realizar estas tareas?», de 1 (ninguna) a 5 (mucha).
**Después:** la misma pregunta con las mismas tareas, la valoración de la experiencia, la dificultad y un comentario opcional.

Las tareas son lo único que se redacta para cada juego: una por concepto, en `tarea`.

- **Empieza por un verbo y describe algo que el juego practica:** «Clasificar una variable estadística según su tipo». Evita «entender», «conocer» o «dominar».
- **Que se entienda antes de jugar.** El nombre del tema se puede usar; los términos que se presentan en el juego, no.
- **Una cosa por tarea** y no más de dos líneas.
- **No se cambia entre las dos encuestas** ni de un grupo a otro, si se van a comparar.

Lo demás viene hecho:

1. El juego me ha ayudado a comprender mejor **{tema}**.
2. Las explicaciones de las respuestas me han ayudado a entender mis errores.
3. La historia ha mantenido mi interés durante la actividad.
4. La actividad ha aumentado mi motivación para practicar con ejercicios sobre **{tema}**.
5. Considero adecuado utilizar juegos de este tipo para aprender contenidos de la asignatura.
6. Buscar objetos y abrir candados ha hecho la actividad más interesante.
7. La cuenta atrás me ha hecho sentir una presión excesiva.
8. ¿Cómo valorarías la dificultad del juego? De «Muy baja» a «Muy alta».
9. ¿Qué cambiarías para mejorar la actividad? Opcional.

Del 1 al 7 se contestan de 1 (totalmente en desacuerdo) a 5 (totalmente de acuerdo).

- `{tema}` es `juego.tema`. Escríbelo con artículo, como «las listas en Java», y lee las dos frases.
- En repaso no se pregunta por las explicaciones, porque se leen después. Sin reloj, no se pregunta por la cuenta atrás.
- **Sin respuesta marcada de antemano.** `encuestas.preseleccion: 3` existe solo para comparar con datos antiguos que la tenían.
- Se puede cambiar el texto de un ítem en `encuestas.experiencia`, pero entonces deja de compararse con otros juegos.

**El resumen de la partida sale después de la encuesta final,** para no influir en la confianza que se declara.

## 2. Datos personales

- El juego **no pide nombre ni correo.** Cada partida lleva un identificador al azar.
- `ajustes.alias: true` pide un alias. Solo si el docente lo necesita, y avisando de que no pongan su nombre.
- El comentario es libre: puede contener datos personales.
- Los CSV del alumnado no se suben a un repositorio público sin revisarlos.
- Si los resultados se van a usar en una investigación o se van a publicar, recuerda al docente que consulte los requisitos de su universidad.

## 3. El CSV

Una partida, un archivo. Separador `;`, UTF-8 y versión 3. Se guarda tras cada acción, así que una partida interrumpida también deja datos.

| Grupo | Columnas |
|---|---|
| Partida | `version`, `juego`, `partida_id`, `alias`, `modo`, `estado_partida`, `inicio_partida`, `fin_partida` |
| Evento | `evento`, `fecha_hora`, `tiempo_total_s`, `reloj_restante_s`, `sala`, `objeto`, `pista_nivel` |
| Reto | `concepto`, `reto`, `paso`, `tiempo_reto_s`, `decision` |
| Respuesta | `tipo_respuesta`, `opcion`, `respuesta_texto`, `correcta`, `error_tipo`, `intento`, `errores_acumulados`, `acierto_primera` |

- `decision` es `<reto>.<paso>`, como `dilucion.1`. En las encuestas, `pre.c01` o `post.c01`, y en el ODS, `ods.<decisión>`.
- `error_tipo` es el nombre del error previsto, u `otro`.
- `estado_partida` es `completada`, `abandonada` o `interrumpida`. Quien abandona y cierra sin contestar la encuesta final sale como `interrumpida`.

**Dónde queda:** en escritorio, en la carpeta `registros` de la partida, que se abre con un botón al terminar. En web, se descarga con otro botón. El alumnado lo entrega a mano, por ejemplo en una tarea de Moodle que admita `.csv`.

## 4. Preparar la clase

Déjalo hablado con el docente antes de repartir el juego:

- **Tiempo:** el del reloj y unos 10 minutos más para encuestas, presentación y decisión.
- **Reparto:** las distribuciones de escritorio en el aula virtual, o la versión web ([Ren'Py](renpy.md) §7). Pruébalo antes en un ordenador como los del aula.
- **Entrega:** una tarea que admita `.csv`. Si es posible, durante la clase.
- **Qué decir al alumnado:** que no se puede guardar y seguir otro día, que contesten la encuesta final aunque abandonen, dónde se entrega el CSV y para qué se usa.
- **Ensayo:** analiza los CSV de las partidas automáticas en una carpeta temporal. Así se ve qué informe saldrá.

## 5. Analizar una clase

```bash
python3 scripts/analizar_resultados.py <juego>/resultados --salida <juego>/informe --juego <juego>
```

Escribe `informe.md`, `partidas.csv`, `conceptos.csv`, `retos.csv`, `pasos.csv` y `encuesta.csv`. Con `--juego` pone los nombres y los textos que leyó el alumnado. Lee también los formatos anteriores del proyecto. Si hay juegos o usos distintos, hace un informe de cada uno.

**Antes de interpretar,** aparta las partidas de prueba y pregunta si alguien ha entregado más de una.

**Qué mirar, en este orden:**

1. **Acierto a la primera por concepto.** Es lo que mejor indica qué se sabe. No le afecta que el juego marque los fallos, porque ocurre después.
2. **Error más frecuente de cada paso.** Dice qué confusión hay detrás y qué explicar en clase.
3. **`otro` muy repetido.** Hay un error que nadie previó. Mira qué respondieron en el CSV y propón añadirlo.
4. **Pistas y tiempo.** Muchas pistas con pocos errores suele indicar que no se encontraba el material, no que faltara el concepto.
5. **Confianza frente a acierto.** Confianza alta y poco acierto es lo más urgente de tratar en clase.
6. **Partidas sin completar:** en qué reto se quedaron.
7. **Presión de la cuenta atrás y dificultad.** Si son altas, sube el límite o quita el reloj.
8. **Comentarios,** agrupados por temas.

**Cómo contarlo:**

- Empieza por dos o tres cosas que reforzar, con la cifra que lo apoya y una propuesta para clase.
- Da el número de partidas junto a cada porcentaje. Con pocas, una sola cambia mucho el resultado.
- **La confianza es lo que cada persona cree saber.** Que suba no demuestra que se haya aprendido.
- **No atribuyas mejoras al juego:** no hay grupo de comparación.
- El tiempo de un reto incluye lo que se haga entre medias. Usa la mediana.
- En repaso, el límite de dos intentos cambia el acierto final. No lo compares con adquisición.
- **Desde el segundo intento es más fácil acertar,** porque el juego marca qué partes están mal. En repaso, por eso, el acierto final dice menos que antes: fíjate en el acierto a la primera.
- **No compares los intentos ni el acierto final con partidas de versiones anteriores,** que no marcaban los fallos. El CSV no indica con cuál se jugó: guíate por la fecha en que repartiste el juego.
- La decisión del ODS no tiene aciertos: describe el reparto.
