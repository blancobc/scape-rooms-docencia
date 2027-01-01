# Generador de imágenes para escape rooms

Skill para agentes de IA que crea las imágenes de los escape rooms docentes: salas con zonas que se
pueden pulsar, objetos, primeros planos y personajes. Las genera en tu equipo con ComfyUI.

**No hace falta para crear juegos.** Las imágenes ya hechas están en
[`escape-room-evaluable`](../escape-room-evaluable/README.md#5-biblioteca-de-imágenes), que es la skill
que crea los juegos. Usa esta solo si necesitas una sala, un objeto o un personaje que no esté allí.

Este README es solo para las personas; el agente lee `SKILL.md`.

## 1. Requisitos

| Qué | Detalle |
|---|---|
| Tarjeta gráfica | Probado solo con una AMD RX 9060 XT de 16 GB, en Linux |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | La instalación, paso a paso, está en [references/comfyui.md](references/comfyui.md) |
| Modelo FLUX.2 klein 4B | Gratuito, con licencia Apache 2.0. Las descargas están en la misma guía |
| Python con Pillow, numpy, scipy y PyYAML | El de ComfyUI ya los trae |
| Agente con visión | Tiene que ver las imágenes para descartar las malas y marcar las zonas. Probado con Claude Code |

## 2. Cómo funciona

1. Dices qué necesitas y el agente lo escribe en una lista, en `listas/`.
2. ComfyUI genera varios candidatos de cada imagen.
3. El agente te los enseña en una hoja numerada y **tú eliges**. Si ninguno sirve, se repite o se retoca.
4. Los scripts recortan la elegida, la guardan en la biblioteca y la anotan en `catalogo.yaml`.
5. Un último script comprueba que toda la biblioteca está bien.

Los candidatos y los originales se guardan fuera del repositorio, en la carpeta que indica la lista.

## 3. Empezar

Trabaja sobre una copia completa del repositorio, sin instalar la skill aparte. Los scripts guardan las
imágenes en la carpeta `escape-room-evaluable` que tengan al lado: en una copia instalada, no llegarían
al repositorio. Si tu biblioteca está en otro sitio, indícalo con la variable `BIBLIOTECA_ESCAPE`.

Abre el agente en la raíz del repositorio y pídele, por ejemplo:

> Lee `skills/escape-room-generador-imagenes/SKILL.md`. Quiero añadir a la biblioteca una sala de
> farmacia, con un mostrador y un armario que se pueda abrir.

## 4. Cuánto cuesta

Con la tarjeta de la prueba, cuatro candidatos tardan entre 18 segundos (un objeto) y 43 (un cambio en
una sala). Lo que lleva tiempo es elegir y retocar. Una sala completa son unas seis imágenes: la sala,
una vista cercana, lo que se mueve en cada una y sus objetos.

## 5. Límites

- **Las imágenes no llevan texto:** el modelo inventa letras. Todo lo que se lee lo escribe el juego.
- **Los detalles pequeños fallan a menudo.** Las soluciones que han funcionado están en
  [references/produccion.md](references/produccion.md).
- **Los originales de las imágenes actuales no están en el repositorio.** Con él se pueden añadir
  imágenes nuevas, pero para retocar las que ya hay hacen falta esos originales.
- **Al publicar un juego, hay que declarar que las imágenes están hechas con IA.** El texto propuesto
  está en la [licencia](../escape-room-evaluable/assets/biblioteca/LICENCIA.md).
