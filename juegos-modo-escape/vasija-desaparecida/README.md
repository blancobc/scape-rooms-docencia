# La vasija desaparecida

Son las 21:45 y acaba de saltar la alarma del museo: ha desaparecido la vasija. La furgoneta de los ladrones saldrá de la ciudad en 45 minutos. Para saber quién fue hay que meter las pistas de los testigos en una base de datos, investigar en la comisaría, el museo y la sala de servidores, y consultar esos datos.

El juego repasa las bases de datos relacionales: diseño de tablas y claves, tipos de datos e índices, restricciones de integridad, transacciones, seguridad y consultas SQL. El código usa la sintaxis de SQL Server. Termina con una decisión sobre los datos de los visitantes del museo, vinculada al **ODS 16, Paz, justicia e instituciones sólidas**. Está pensado para Bases de Datos, cuando el temario ya se ha dado: hay dos intentos por paso y una pista por reto, y las explicaciones y las soluciones se ven al final.

La actividad incluye encuestas antes y después del juego. Al finalizar permite obtener un CSV con sus respuestas, los tiempos, los intentos, el tipo de cada error y las pistas. El alumnado puede entregar ese archivo en una tarea de Moodle. Las columnas y la forma de analizar una clase están en la [guía de evaluación](../../skills/escape-room-evaluable/references/evaluacion.md).

## Jugar

No hace falta instalar nada:

1. Descarga [vasija-desaparecida-pc.zip](vasija-desaparecida-pc.zip) (51 MB). Sirve para Windows y Linux.
2. Descomprímelo entero antes de abrir el juego.
3. **En Windows,** abre `vasija-desaparecida.exe`. Puede salir un aviso de editor desconocido, porque el programa no está firmado: pulsa «Más información» y «Ejecutar de todas formas».
4. **En Linux,** ejecuta `vasija-desaparecida.sh`.

Al terminar, el botón «Abrir carpeta del CSV» enseña el archivo que hay que entregar.

## Modificarlo con Ren'Py

Para cambiar el juego hacen falta Python con PyYAML y el SDK de Ren'Py (probado con la versión 8.6.2). Desde la raíz del repositorio:

```bash
python3 skills/escape-room-evaluable/scripts/crear_juego.py juegos-modo-escape/vasija-desaparecida
<sdk>/renpy.sh juegos-modo-escape/vasija-desaparecida/renpy
```

La primera orden crea la carpeta `renpy/`, que git ignora. Se puede volver a crear siempre: los cambios se hacen en los archivos de esta carpeta. Para repartir la versión modificada hay que [exportarla](../../skills/escape-room-evaluable/references/renpy.md#7-publicar): el ZIP no se actualiza solo.

- [juego.yaml](juego.yaml): salas, retos, pistas, encuestas y ajustes, como la duración. Contiene las respuestas.
- [guion.rpy](guion.rpy): diálogos, decisión y finales.
- [pruebas.rpy](pruebas.rpy): partidas automáticas. Solo se copian al juego con `--pruebas`.

Las ilustraciones de salas, personajes y objetos se han generado con inteligencia artificial. Salen de la [biblioteca de la skill](../../skills/escape-room-evaluable/assets/biblioteca/LICENCIA.md). Las personas, las horas, los vehículos y las cuentas del juego son inventados, igual que los datos de la decisión final.
