# Signatura perdida

Son las 13:30 y la biblioteca está vacía. A las 14:00, el nuevo programa de préstamos procesará todas las fichas, y las está mezclando: esta mañana ha prestado tres veces un libro que no existe. El técnico que lo instaló dejó sus notas repartidas por la biblioteca. Dice que los punteros «son como las signaturas»: una signatura no es el libro, dice dónde está. Con esa idea hay que arreglar el programa antes de que arranque.

El juego repasa los punteros en C: direcciones y contenido con `&` y `*`, paso por referencia, punteros que no se pueden usar de forma segura, punteros a estructuras y recorrido de arrays con aritmética de punteros. Termina con una decisión sobre los ordenadores de la biblioteca, vinculada al **ODS 12, Producción y consumo responsables**. Está pensado para Introducción al Software, cuando el tema ya se ha dado: hay dos intentos por paso y una pista por reto, y las explicaciones y las soluciones se ven al final.

La actividad incluye encuestas antes y después del juego. Al finalizar permite obtener un CSV con sus respuestas, los tiempos, los intentos, el tipo de cada error y las pistas. El alumnado puede entregar ese archivo en una tarea de Moodle. Las columnas y la forma de analizar una clase están en la [guía de evaluación](../../skills/escape-room-evaluable/references/evaluacion.md).

## Jugar

No hace falta instalar nada:

1. Descarga [signatura-perdida-pc.zip](signatura-perdida-pc.zip) (51 MB). Sirve para Windows y Linux.
2. Descomprímelo entero antes de abrir el juego.
3. **En Windows,** abre `signatura-perdida.exe`. Puede salir un aviso de editor desconocido, porque el programa no está firmado: pulsa «Más información» y «Ejecutar de todas formas».
4. **En Linux,** ejecuta `signatura-perdida.sh`.

Al terminar, el botón «Abrir carpeta del CSV» enseña el archivo que hay que entregar.

## Modificarlo con Ren'Py

Para cambiar el juego hacen falta Python con PyYAML y el SDK de Ren'Py (probado con la versión 8.6.2). Desde la raíz del repositorio:

```bash
python3 skills/escape-room-evaluable/scripts/crear_juego.py juegos-modo-escape/signatura-perdida
<sdk>/renpy.sh juegos-modo-escape/signatura-perdida/renpy
```

La primera orden crea la carpeta `renpy/`, que git ignora. Se puede volver a crear siempre: los cambios se hacen en los archivos de esta carpeta. Para repartir la versión modificada hay que [exportarla](../../skills/escape-room-evaluable/references/renpy.md#7-publicar): el ZIP no se actualiza solo.

- [juego.yaml](juego.yaml): salas, retos, pistas, encuestas y ajustes, como la duración. Contiene las respuestas.
- [guion.rpy](guion.rpy): diálogos, decisión y finales.
- [pruebas.rpy](pruebas.rpy): partidas automáticas. Solo se copian al juego con `--pruebas`.

Las ilustraciones de salas, personajes y objetos se han generado con inteligencia artificial. Salen de la [biblioteca de la skill](../../skills/escape-room-evaluable/assets/biblioteca/LICENCIA.md). Los datos de la decisión final son inventados.
