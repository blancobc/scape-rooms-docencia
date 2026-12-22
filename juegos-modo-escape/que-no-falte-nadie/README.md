# Que no falte nadie

Son las 17:30 y la graduación empieza a las 18:00. El programa que llama a la gente al estrado recibió altas y bajas de madrugada, y ahora se salta a personas que sí han venido. Hay que arreglarlo antes de que entren las familias, y la puerta del aula magistral se ha cerrado con todos dentro.

El juego trabaja las listas en Java: las operaciones `add`, `set` y `remove`, cómo guardan los datos `ArrayList` y `LinkedList`, borrar elementos mientras se recorre una lista, enlazar nodos y elegir la lista según el coste de las operaciones. Termina con una decisión sobre dónde ejecutar el programa, vinculada al **ODS 13, Acción por el clima**. Está pensado para Estructuras de Datos, mientras se da el tema.

La actividad incluye encuestas antes y después del juego. Al finalizar permite obtener un CSV con sus respuestas, los tiempos, los intentos, el tipo de cada error y las pistas. El alumnado puede entregar ese archivo en una tarea de Moodle. Las columnas y la forma de analizar una clase están en la [guía de evaluación](../../skills/escape-room-evaluable/references/evaluacion.md).

## Jugar

No hace falta instalar nada:

1. Descarga [que-no-falte-nadie-pc.zip](que-no-falte-nadie-pc.zip) (51 MB). Sirve para Windows y Linux.
2. Descomprímelo entero antes de abrir el juego.
3. **En Windows,** abre `que-no-falte-nadie.exe`. Puede salir un aviso de editor desconocido, porque el programa no está firmado: pulsa «Más información» y «Ejecutar de todas formas».
4. **En Linux,** ejecuta `que-no-falte-nadie.sh`.

Al terminar, el botón «Abrir carpeta del CSV» enseña el archivo que hay que entregar.

## Modificarlo con Ren'Py

Para cambiar el juego hacen falta Python con PyYAML y el SDK de Ren'Py (probado con la versión 8.6.2). Desde la raíz del repositorio:

```bash
python3 skills/escape-room-evaluable/scripts/crear_juego.py juegos-modo-escape/que-no-falte-nadie
<sdk>/renpy.sh juegos-modo-escape/que-no-falte-nadie/renpy
```

La primera orden crea la carpeta `renpy/`, que git ignora. Se puede volver a crear siempre: los cambios se hacen en los archivos de esta carpeta. Para repartir la versión modificada hay que [exportarla](../../skills/escape-room-evaluable/references/renpy.md#7-publicar): el ZIP no se actualiza solo.

- [juego.yaml](juego.yaml): salas, retos, pistas, encuestas y ajustes, como la duración. Contiene las respuestas.
- [guion.rpy](guion.rpy): diálogos, decisión y finales.
- [pruebas.rpy](pruebas.rpy): partidas automáticas. Solo se copian al juego con `--pruebas`.
- [material](material): el esquema de uno de los retos.

Las ilustraciones de salas, personajes y objetos se han generado con inteligencia artificial. Salen de la [biblioteca de la skill](../../skills/escape-room-evaluable/assets/biblioteca/LICENCIA.md). Los nombres, los turnos y los datos de la decisión final son inventados.
