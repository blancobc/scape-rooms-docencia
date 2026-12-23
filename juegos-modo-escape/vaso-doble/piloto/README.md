# Operación Vaso Doble · Piloto del modo escape

Versión escape room de [Operación Vaso Doble](../../../operacion-vaso-doble/README.md). Son las 07:30 y la cafetería abre a las 08:00: hay que explorar la cafetería, diagnosticar cinco averías de la máquina de devolución y repararlas en un editor de diagramas de estados UML antes de que se acabe la cuenta atrás. El diseño completo está en [DISENO.md](DISENO.md).

Los contenidos, el ODS 12 y las encuestas comunes son los del original, para poder comparar ambas versiones. Cambia la mecánica: el alumnado busca el material, construye las respuestas en vez de elegirlas, repara los diagramas pieza a pieza y abre un candado con los dígitos que obtiene.

Es el primer juego del modo escape y está programado a mano. De él salió la plantilla de la skill `escape-room-evaluable`, con la que se ha vuelto a hacer: [qué cambia entre las dos versiones](../README.md).

## Ejecutar y probar

Desde la carpeta del SDK de Ren'Py (8.6), pasando la carpeta del proyecto, que es la que contiene `game/`:

```bash
./renpy.sh <ruta>/juegos-modo-escape/vaso-doble/piloto/renpy                                    # jugar
./renpy.sh <ruta>/juegos-modo-escape/vaso-doble/piloto/renpy lint                               # revisar el código
./renpy.sh <ruta>/juegos-modo-escape/vaso-doble/piloto/renpy test --overwrite-screenshots      # pruebas automáticas
```

Las pruebas juegan dos partidas: una completa, con errores previstos en cada reto, que termina en la prórroga, y otra que se abandona desde el menú de pausa. Guardan capturas en `renpy/tests/screenshots/`, que git ignora.

Ren'Py guarda las partidas y sus datos en la carpeta `operacion-vaso-doble-escape-biblioteca`, el nombre que tenía antes este proyecto.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `escape_datos.rpy` | Tiempo límite, penalizaciones, código del candado, salas, zonas clicables y objetos |
| `escape_pistas.rpy` | Pistas graduadas de cada reto |
| `escape_reto1.rpy` … `escape_reto5.rpy` | Diagrama defectuoso, piezas, casos del banco, diagnóstico, errores previstos y textos de cada reto |
| `escape_editor.rpy` | Editor de transiciones, banco de pruebas y diagnóstico (genéricos) |
| `escape_flujo.rpy`, `escape_pantallas.rpy` | Exploración, inventario, reloj, candado e interruptor |
| `maquina_estados.py` | Simulador de máquinas de estados del banco, independiente de Ren'Py |
| `reloj_partida.py`, `registro_partida.py` | Cuenta atrás y registro CSV |
| `prueba_recorrido.rpy` | Pruebas automáticas |
| `images/` | Imágenes de la biblioteca (WebP) y la marca de zona (`marca-zona.png`) |

Para ajustar el pilotaje basta con editar los datos: `LIMITE_S`, `COSTE_PISTA_S` y `PENALIZACION_CANDADO_S` en `escape_datos.rpy`; textos, objetivos y errores en cada `escape_retoN.rpy`. Las imágenes salen de la biblioteca: para cambiar una, se sustituye allí, se copia a `images/` con el mismo nombre y, si cambian sus zonas o la posición de una capa, se actualizan `escape_datos.rpy` o `escape_pantallas.rpy` con los valores de `catalogo.yaml`.

## Registro CSV (versión 2)

Un archivo por partida, `vaso_doble_escape_<partida_id>.csv`, separado por punto y coma y en UTF-8. Conserva las 16 columnas de la versión 1 y añade siete:

| Columna | Contenido |
| --- | --- |
| `respuesta_texto` | Entrada literal del jugador. En la reparación, las transiciones editables tal como quedaron |
| `tipo_respuesta` | `construida` (diagnóstico y reparación) o `eleccion` (aviso del ODS) |
| `error_tipo` | Error conceptual previsto, `otro` si no está previsto, vacío si es correcta |
| `paso` | `diagnostico`, `reparacion` u `ods` |
| `objeto` | Zona u objeto en los eventos `explorar` y `recoger` |
| `pista_nivel` | 1, 2 o 3 en los eventos `pista` y `penalizacion` |
| `reloj_restante_s` | Segundos que quedaban para la apertura; negativo en la prórroga |

En el modo escape, `reto` indica el reto de cada fila y `tiempo_reto_s` cuenta desde que se estudia por primera vez su objeto o zona (`inicio_reto`) hasta que se supera la reparación (`fin_reto`). Después queda fijo. `intento`, `errores_acumulados` y `acierto_primera` se calculan por reto y paso. En la reparación, `opcion` guarda la pieza elegida en cada ranura (`t2.accion=0,t3.accion=1…`).

### Eventos

| Evento | Cuándo |
| --- | --- |
| `inicio_partida`, `inicio_juego`, `fin_juego`, `fin_partida` | Como en el original |
| `inicio_encuesta`, `encuesta`, `fin_encuesta` | Encuestas; `decision` es `pre.<ítem>` o `post.<ítem>` |
| `inicio_reloj` | Empieza la cuenta atrás, al terminar la presentación |
| `explorar` | Clic en una zona (`objeto`), en una salida o en un objeto del inventario (`decision` = sala o `inventario`) |
| `recoger` | Un objeto pasa al inventario |
| `ver_zonas` | El jugador muestra (1) u oculta (0) todas las zonas clicables |
| `inicio_reto`, `fin_reto` | Primer estudio del reto y reparación superada |
| `respuesta` | Diagnóstico, reparación (cada ejecución del banco) o decisión del aviso |
| `pista`, `penalizacion` | Pista pedida y segundos restados (`opcion`; `decision` = `pista` o `candado`) |
| `candado` | Código probado (`opcion`, `correcta`, `intento`) o interruptor (`decision` = `interruptor`; `opcion` = retos pendientes) |
| `reloj_agotado` | La cuenta atrás llega a cero |
| `final` | `a_tiempo`, `prorroga` o `abandono`. Una partida abandonada termina con `estado_partida` = `abandonada` |
| `boton` | Botones de avance, como en el original |

### Encuesta final

Las matrices comunes no cambian. La última pantalla añade, con la escala de acuerdo de 1 a 5, `post.escape_interes` («Buscar objetos y abrir candados ha hecho la actividad más interesante») y `post.escape_presion` («La cuenta atrás me ha hecho sentir una presión excesiva»).

### Errores previstos

| Reto | Diagnóstico | Reparación |
| --- | --- | --- |
| 1 | `esperado` (1 €), `una_pasada` (2 €), `solo_validar` (3 €), `todos_eventos` (7 €) | `sin_cambios`, `abono_al_validar`, `abono_al_iniciar`, `abono_al_retirar`, `sin_abono`, `varios_abonos` |
| 2 | `limite_rechazado`, `solo_primera_guarda`, `limite_ninguna` (respuesta para 8,0 cm), `lectura_guardas` | `sin_cambios`, `limite_en_rechazo`, `limite_sin_salida`, `valores_distintos`, `operadores` |
| 3 | `plazo_previsto` (11), `cuenta_desde_disponible` (5), `al_detectar` (8) | `origen_desde_disponible`, `origen_desde_validando`, `plazo_0_s`, `plazo_3_s`, `plazo_8_s` |
| 4 | `after_como_hora` (08:00), `en_el_acto` (07:35) | `sin_evento`, `after_como_hora`, `at_hoy` |
| 5 | `guarda_como_cambio` (07:58:10), `al_detectar` (07:58:25) | `guarda_sin_evento`, `plazo`, `condicion_inversa` |

## Imágenes

Son las de la fase 1 de la [biblioteca de la skill](../../../skills/escape-room-evaluable/assets/biblioteca/LICENCIA.md), copiadas a `renpy/game/images/`. Se han generado con inteligencia artificial. `catalogo.yaml`, en la biblioteca, guarda su procedencia, sus zonas y la posición de las capas. Solo la marca de las zonas sin explorar está dibujada con un script.

Los primeros planos en blanco (`detalle-ticket-blanco.webp` y `detalle-nota-blanca.webp`) están copiados, pero todavía no se usan. La primera versión del piloto, con imágenes provisionales, está en el historial de git, en `operacion-vaso-doble-escape/`.
