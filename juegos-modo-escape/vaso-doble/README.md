# Operación Vaso Doble · Modo escape

Son las 07:30 y la cafetería de la facultad abre a las 08:00. Desde la última actualización, la máquina de devolución de vasos abona dos euros por cada vaso. Hay que explorar la cafetería, averiguar qué le pasa y repararla antes de que abran las puertas.

Es la versión escape room de [Operación Vaso Doble](../../operacion-vaso-doble/README.md), de Ingeniería del Software I. Trabaja los mismos contenidos sobre diagramas de estados UML: acciones en transiciones, guardas y valores límite, eventos temporales con `after(...)` y `at(...)`, y eventos de cambio con `when(...)`. También mantiene la decisión sobre el aviso de capacidad, vinculada al **ODS 12, Producción y consumo responsables**. Cambia la mecánica: el alumnado busca el material, escribe su diagnóstico y repara cada diagrama pieza a pieza.

La actividad incluye encuestas antes y después del juego, con las mismas preguntas que el original para poder compararlos. Al finalizar permite obtener un CSV con sus respuestas, los tiempos, los intentos, el tipo de cada error y las pistas. El alumnado puede entregar ese archivo en una tarea de Moodle.

## Dos versiones

- **[plantilla](plantilla):** hecha con la [skill escape-room-evaluable](../../skills/escape-room-evaluable/SKILL.md). Es la que conviene usar y adaptar.
- **[piloto](piloto/README.md):** el primer juego del modo escape, programado a mano. De él salió la plantilla de la skill. Se conserva como referencia.

La historia, los retos, las respuestas, el reloj de 30 minutos y las imágenes son los mismos. Esto es lo que cambia:

| | Piloto | Plantilla |
|---|---|---|
| Para modificarlo | Código de Ren'Py | `juego.yaml` y `guion.rpy` |
| Moverse por las salas | Marcas que destellan | Además, flechas con el nombre del destino |
| Cuaderno con los dígitos conseguidos | No | Sí |
| Decisión del ODS | Datos y opciones en dos pantallas | Todo en una |
| Tras la encuesta final | Entrega del CSV | Antes, un resumen por concepto |
| Doble clic | Puede contestar la pantalla siguiente | No |
| CSV | Versión 2, explicada en su [README](piloto/README.md) | Versión 3, explicada en la [guía de evaluación](../../skills/escape-room-evaluable/references/evaluacion.md) |

El análisis de la skill lee los dos formatos, pero hace un informe de cada uno: no mezcla partidas de las dos versiones.

## Jugar

No hace falta instalar nada. El paquete es el de la versión `plantilla`:

1. Descarga [vaso-doble-escape-pc.zip](vaso-doble-escape-pc.zip) (51 MB). Sirve para Windows y Linux.
2. Descomprímelo entero antes de abrir el juego.
3. **En Windows,** abre `vaso-doble-escape.exe`. Puede salir un aviso de editor desconocido, porque el programa no está firmado: pulsa «Más información» y «Ejecutar de todas formas».
4. **En Linux,** ejecuta `vaso-doble-escape.sh`.

Al terminar, el botón «Abrir carpeta del CSV» enseña el archivo que hay que entregar.

## Modificarlo con Ren'Py

Para cambiar el juego hacen falta Python con PyYAML y el SDK de Ren'Py (probado con la versión 8.6.2). Desde la raíz del repositorio:

```bash
python3 skills/escape-room-evaluable/scripts/crear_juego.py juegos-modo-escape/vaso-doble/plantilla
<sdk>/renpy.sh juegos-modo-escape/vaso-doble/plantilla/renpy
```

La primera orden crea la carpeta `renpy/`, que git ignora. Los cambios se hacen en los archivos de `plantilla/`. Para repartir la versión modificada hay que [exportarla](../../skills/escape-room-evaluable/references/renpy.md#7-publicar): el ZIP no se actualiza solo.

El piloto no tiene paquete: se abre con Ren'Py directamente, sin crearlo, como explica su [README](piloto/README.md).

En `plantilla/`, [juego.yaml](plantilla/juego.yaml) lleva las salas, los retos, las encuestas y los ajustes, y contiene las respuestas; [guion.rpy](plantilla/guion.rpy), los diálogos, la decisión y los finales; y [pruebas.rpy](plantilla/pruebas.rpy), las partidas automáticas.

Las ilustraciones se han generado con inteligencia artificial. Salen de la [biblioteca de la skill](../../skills/escape-room-evaluable/assets/biblioteca/LICENCIA.md).
