# SQLman y el robo de la calle Mayor

Son las 3:12 de la madrugada y alguien ha vaciado la tienda de antigüedades de la calle Mayor. En la comisaría el archivo es de papel, hay fichas repetidas y nadie encuentra nada. Toca montar una base de datos para cruzar delincuentes, objetos robados, testigos y sospechosos.

Novela visual de repaso para Bases de Datos, de 2.º curso, con código en T-SQL (SQL Server). El alumnado resuelve ocho casos sobre:

1. SGBD e independencia de datos.
2. Modelo relacional y claves.
3. Restricciones semánticas.
4. Tipos de datos e índices.
5. Consultas simples.
6. Consultas multitabla y agregación.
7. DDL, DML, vistas y permisos.
8. Transacciones, procedimientos y disparadores.

Termina con una decisión, vinculada al **ODS 16, Paz, justicia e instituciones sólidas**, sobre qué datos de los sospechosos se publican cuando uno es menor, y tiene dos finales.

Incluye una encuesta antes y otra después de la historia. Al finalizar permite guardar un CSV para entregarlo, por ejemplo, en una tarea de Moodle. La duración estimada es de 20 a 30 minutos; todavía no se ha medido con alumnado.

## Jugar

No hace falta instalar nada:

1. Descarga [sqlman-calle-mayor-1.0-pc.zip](sqlman-calle-mayor-1.0-pc.zip) (64 MB). Sirve para Windows y Linux.
2. Descomprímelo entero antes de abrir el juego.
3. **En Windows,** abre `sqlman-calle-mayor.exe`. Si aparece «Windows protegió su PC», pulsa «Más información» y «Ejecutar de todas formas».
4. **En Linux,** ejecuta `sqlman-calle-mayor.sh`.

Al terminar, pulsa «Guardar CSV en…» y entrega ese archivo.

## Modificarlo con Ren'Py

El proyecto está en [renpy](renpy). Ábrelo con el SDK de Ren'Py 8. La historia y las preguntas están en [historia.rpy](renpy/game/historia.rpy), que **contiene las respuestas**; también van dentro del ZIP. Después de cambiar algo hay que volver a generar el ZIP.

El juego se creó con la skill [novela-visual-evaluable](../skills/novela-visual-evaluable/SKILL.md).

## Imágenes y datos

Las imágenes se han generado con inteligencia artificial, con Animagine XL 4.0 (CreativeML Open RAIL++-M). Ver su [licencia](../skills/novela-visual-evaluable/assets/biblioteca_imagenes/LICENCIA.md). Los personajes y los casos son inventados.
