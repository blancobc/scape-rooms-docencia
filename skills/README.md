# Skills del proyecto

Una skill es una carpeta con instrucciones, scripts y recursos para un agente de IA, como Claude Code o Codex. Estas ayudan a crear juegos docentes en Ren'Py a partir de los apuntes de una asignatura.

## Cuál elegir

| Quiero… | Skill |
|---|---|
| Un **escape room**: el alumnado explora salas, recoge objetos y abre cerraduras contra el reloj | [escape-room-evaluable](escape-room-evaluable/README.md) |
| Una **novela visual**: una historia por escenas, con preguntas y decisiones | [novela-visual-evaluable](novela-visual-evaluable/README.md) |
| **Imágenes nuevas** para los escape rooms | [escape-room-generador-imagenes](escape-room-generador-imagenes/README.md) |

Las dos primeras crean juegos con encuestas antes y después, un CSV por partida, una decisión vinculada a un ODS y un script para analizar los resultados de la clase. La tercera no crea juegos, y no hace falta para usar las otras.

> **Sobre `escape-room-docente`:** fue la primera skill del proyecto y la prueba de concepto, con [Operación Vaso Doble](../operacion-vaso-doble/README.md) como caso de referencia. De ella viene el diseño de las encuestas y del CSV. Se conserva como referencia; para un juego nuevo, mejor una de las dos primeras de la tabla.

## En qué se diferencian

| | escape-room-evaluable | novela-visual-evaluable |
|---|---|---|
| **Recorrido** | Salas que se exploran, contra el reloj | Escenas, diseñadas en Twine |
| **Imágenes incluidas** | Salas, personajes y objetos | Fondos, personajes y vestuario |
| **Ejemplo en el repositorio** | [Juegos en modo escape](../juegos-modo-escape/README.md) | [SQLman](../sqlman-calle-mayor/README.md) |

## Instalar

Se copia la carpeta de la skill en la de skills del agente. Los README de [escape-room-evaluable](escape-room-evaluable/README.md#2-instalación-según-el-entorno) y [novela-visual-evaluable](novela-visual-evaluable/README.md#2-instalación-según-el-entorno) indican la ruta en cada entorno. La de imágenes es distinta: conviene usarla desde una copia del repositorio, como explica [su README](escape-room-generador-imagenes/README.md#3-empezar).
