# Operación Vaso Doble · Modo escape (piloto)

**Estado.** Pasos 1 a 5 del plan hechos (sección 8); imágenes provisionales a la espera de las definitivas. Formato del CSV en el [README](README.md). Rama `modo-escape` del fork.
**Base.** [Operación Vaso Doble](../operacion-vaso-doble/README.md), Ren'Py 8.6.0. El juego original no se modifica.

## 1. Motivación

En las 37 partidas analizadas del original, cuatro de los cinco retos superan el 90 % de acierto a la primera ([análisis](../operacion-vaso-doble/resultados/analisis.md)). Con dos o tres opciones y el diagrama a la vista, la elección apenas discrimina, y la experiencia es la de una novela visual con preguntas.

El modo escape conserva los contenidos, el ODS 12, las encuestas y el registro, y cambia la mecánica:

- **Explorar** la cafetería para encontrar el material de cada reto.
- **Construir la respuesta** (un número, una hora, una guarda) en lugar de elegirla.
- **Abrir candados** cuyo código depende de haber resuelto los retos.
- **Pedir pistas graduadas**, que quedan registradas.

Partida individual. Las preguntas de las encuestas no cambian, para poder comparar con el original.

## 2. Premisa

Son las 07:30 y la cafetería abre a las 08:00. Anoche el técnico instaló una actualización del controlador de la máquina de devolución y se marchó sin probarla. Desde entonces circula por el grupo de clase el vídeo «Cómo financiar el café de todo el cuatrimestre»: la máquina abona dos euros por vaso. Antes del cierre, varios estudiantes estuvieron devolviendo los mismos vasos una y otra vez, y el depósito amaneció lleno.

La encargada te da la llave del panel técnico. Necesita la máquina en servicio antes de abrir y, de paso, programar la revisión semanal para mañana a las 08:00. El humor del original se conserva en sus comentarios, en el vídeo y en los mensajes del grupo de clase que llegan al móvil durante la partida.

### Tiempo límite

La cuenta atrás empieza en 30:00 al terminar la presentación y se detiene al reparar el reto 5, de modo que la decisión del aviso (ODS 12) y la encuesta final quedan fuera del límite.

- **Penalizaciones.** Cada pista cuesta tiempo: 1, 2 y 3 minutos según el nivel. Cada código erróneo en un candado resta 30 segundos, para desanimar los intentos al azar. Los errores en el editor de transiciones no penalizan, para no castigar el aprendizaje.
- **Al llegar a cero, la facultad abre.** La partida no se corta: el jugador termina los retos pendientes en una prórroga con el reloj en rojo. El final narrativo cambia, y el CSV conserva todos los datos de los retos.
- **Finales.** Hay tres: máquina en servicio antes de las 08:00, en servicio durante la prórroga y abandono voluntario. A cada uno se añade el cierre correspondiente a la decisión del ODS.

## 3. Espacios y objetos

| Espacio | Zonas clicables | Imagen base |
| --- | --- | --- |
| Cafetería | Máquina, mostrador (encargada), mesas, bandeja de vasos, cubo | `cafeteria.png` |
| Frontal de la máquina | Pantalla, cerradura, compuerta, rejilla del depósito | `maquina-*.png` |
| Panel técnico | Editor de transiciones, banco de pruebas, candado de puesta en servicio | Nueva (marcador provisional) |

Objetos de inventario: **ticket de la máquina** (registro de eventos de la noche), **tres vasos** de 7,9, 8,0 y 8,1 cm, **nota de la encargada** con la programación de la revisión y **llave** del panel.

Ubicación: la encargada entrega la llave en la presentación; el ticket está en la papelera, los vasos en la bandeja junto a la máquina y la nota en el mostrador. Las mesas solo tienen ambientación (una servilleta con las cuentas del vídeo).

## 4. Mecánica común: diagnóstico y reparación

Cada reto se divide en dos pasos, registrados por separado:

1. **Diagnóstico con respuesta construida.** El jugador aplica el diagrama defectuoso a un caso que ha encontrado y escribe el resultado.
2. **Reparación en el editor de transiciones.** La transición se compone con piezas: tipo de evento, parámetro, guarda y acción. El banco de pruebas ejecuta los casos juntos y muestra «Solución correcta» en verde o «Solución incorrecta» en rojo, con el caso que falla.

En el editor, los diagramas se dibujan como pantallas de Ren'Py, no como PNG, para que sean manipulables. Las respuestas erróneas previstas se asocian a errores conceptuales, igual que los distractores del original.

## 5. Retos

| Reto | Objeto que lo desbloquea | Diagnóstico (construido) | Reparación | Dígito |
| --- | --- | --- | --- | --- |
| 1. Un vaso, dos euros | Ticket | Euros abonados en la secuencia del ticket | Colocar `/ abonar(1 €)` en una sola transición | **1** € por vaso |
| 2. Le falta un milímetro | Tres vasos | Salida de cada vaso con las guardas actuales (aceptado, rechazado, ambas, ninguna) | Operador y valor de cada guarda | **2** vasos aceptados |
| 3. Cinco segundos | Pantalla de la máquina | Segundo en que se cierra la compuerta, según el registro | Estado de origen y plazo del `after` | **5** s de espera |
| 4. Revisión programada | Nota de la encargada | Al guardar a las 07:35, el diagnóstico arranca en el acto y bloquea la máquina. Hora de inicio si se usara `after(8 h)` (15:35, en plena comida) | Tipo de evento temporal y parámetro | **8**:00 |
| 5. Todavía cabe uno más | Rejilla del depósito | Qué ocurre al pasar el sensor de falso a verdadero | `when(...)` frente a guarda, plazo o condición inversa | — |

El reto 5 se apoya en la historia: el depósito está lleno por los vasos devueltos dos veces durante la noche.

Los retos 1 a 4 se pueden resolver en cualquier orden. Sus dígitos forman el código **1258** del candado de puesta en servicio. El banco de pruebas revela cada dígito al superar la reparación. Como varios dígitos se pueden adivinar, el candado se abre con el código, pero el interruptor solo pone la máquina en servicio si las cuatro reparaciones están en verde; si no, indica qué retos fallan. Al abrirlo, la máquina vuelve a funcionar, se llena el depósito y empieza el reto 5. Le sigue la decisión del aviso preventivo (ODS 12), que se mantiene como en el original, con sus cuatro umbrales y finales.

**Pistas.** El botón «Llamar a la encargada» ofrece tres niveles por reto: dónde mirar, la regla que se aplica y una solución casi completa.

## 6. Registro CSV (versión 2)

Se conservan todas las columnas de la versión 1 y se añaden:

- `respuesta_texto`: la entrada literal del jugador.
- `tipo_respuesta`: `eleccion` o `construida`.
- `error_tipo`: el código del error conceptual previsto, o vacío.
- `paso`: `diagnostico` o `reparacion`.
- `objeto`.
- `pista_nivel`.

Eventos nuevos: `explorar` (zona clicada), `recoger`, `pista`, `candado`, `penalizacion` (con los segundos restados), `reloj_agotado` y `final`. Una columna `reloj_restante_s` permite saber en qué momento de la cuenta atrás ocurrió cada evento. `acierto_primera` se calcula por paso y por reto. Los identificadores de reto 1 a 5 coinciden con el original.

### Encuesta final

Las matrices comunes con el original no cambian. En la última pantalla, junto a la dificultad y el comentario, se añaden dos ítems con la misma escala de acuerdo:

- «Buscar objetos y abrir candados ha hecho la actividad más interesante».
- «La cuenta atrás me ha hecho sentir una presión excesiva».

El segundo permite comprobar si el tiempo límite perjudica la experiencia.

## 7. Assets

- **Se reutilizan:** fondos de cafetería, estados de la máquina y poses de la encargada.
- **Se sustituyen por pantallas:** los cinco diagramas.
- **Nuevos:** interior del panel técnico, objetos de inventario como PNG transparentes y una versión de la cafetería sin vasos sueltos, para colocarlos como capas.

Mientras tanto se usan marcadores provisionales. Un `assets.yaml` recogerá nombre, tamaño, uso, *prompt* y *seed* de cada imagen para generarlas después con ComfyUI.

## 8. Plan de implementación

1. Copia en `operacion-vaso-doble-escape/renpy` con identificador, carpeta de guardado y prefijo de CSV propios (`vaso_doble_escape`).
2. Salas, inventario, reloj y pistas con marcadores provisionales.
3. Editor de transiciones genérico y reto 1.
4. Retos 2 a 4, candado y reto 5 con el ODS.
5. CSV versión 2 y recorrido de pruebas (`lint`, reintentos, pistas, reloj agotado, CSV real).
6. Assets definitivos.

Después se extrae lo genérico a la skill: `references/escape.md`, plantilla `renpy-escape` y `crear_proyecto.py --modo escape`.

## 9. Decisiones

**Tomadas (13/12/2026)**

- La jornada se comprime en la media hora previa a la apertura, con la historia adaptada.
- El reloj es un tiempo límite con penalizaciones (sección 2).
- Los retos 1 a 4 se resuelven en orden libre.
- Se añaden ítems propios al final de la encuesta, sin alterar las matrices comunes.
- La cuenta atrás empieza al terminar la presentación, cuando el jugador toma el control (evento `inicio_reloj`), y no se detiene en el menú de pausa.
- El diagnóstico se hace al estudiar el objeto o la zona; la reparación, en el editor del panel técnico, solo para retos ya diagnosticados. Los errores de diagnóstico tampoco penalizan.
- El diagrama del reto 1 añade `retirarVaso()` de «Vaso validado» a «Esperando vaso», necesaria para representar el truco del vídeo.
- La pantalla de pistas muestra desde el principio los retos 1 a 4 pendientes, y el 5 tras la puesta en servicio.
- Candado e interruptor como se describe en la sección 5.
- Reto 3: el fallo es `after(0 s)` desde «Esperando vaso», como en el diagrama del original; las piezas son el estado de origen y el plazo.
- Reto 4: se añade el estado «Programado». El fallo es una transición sin evento, que arranca el diagnóstico al guardar; las piezas son «sin evento», `after(8 h)`, `at(08:00)` y `at(mañana 08:00)`.
- Reto 5: el fallo es la guarda `[depositoLleno]` sobre `comprobarCapacidad()`, como en el original.
- El editor muestra el objetivo del reto, los casos del banco antes de probar y, a petición, el material y la conclusión del diagnóstico.
- Tras un error de diagnóstico se conserva la respuesta para corregirla.
- Abandono voluntario desde el menú de pausa, con confirmación; la partida queda como `abandonada` en el CSV.
- Zonas clicables: una marca que late señala lo no explorado y lo que tiene algo nuevo, y «Ver zonas» (tecla Z) las muestra todas; su uso se registra (`ver_zonas`).
- `tiempo_reto_s` cuenta desde el primer estudio de cada reto (`inicio_reto`) hasta que se supera su reparación (`fin_reto`).

**Para ajustar en el pilotaje**

- El límite de 30 minutos y el coste de las pistas y de los códigos erróneos. En el original, el juego duró de media unos 17 minutos, sin exploración.
