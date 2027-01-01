# Escape room evaluable — instalación

Skill para agentes de IA que ayuda al profesorado a crear escape rooms digitales **evaluables**
a partir de los apuntes de cualquier asignatura. El alumnado explora salas, recoge objetos,
resuelve retos y abre cerraduras contra el reloj. El juego se hace en Ren'Py e incluye encuestas
antes y después, un CSV por partida y el análisis de los resultados de la clase.

En los retos no se elige entre varias respuestas: se escribe, se completa, se ordena, se clasifica
o se señala. Para historias lineales, sin salas que explorar, está `novela-visual-evaluable`.

Usa el formato abierto de *Agent Skills* (una carpeta con `SKILL.md`), así que se puede instalar en
varios entornos. Es **autocontenida**: no necesita otras skills. Este README es solo para las
personas; el agente lee `SKILL.md`.

## 1. Requisitos

| Qué | Para qué | Obligatorio |
|---|---|---|
| Python 3.9 o superior | Los scripts de `scripts/` | Sí |
| PyYAML (`pip install pyyaml`; en Debian o Ubuntu, `sudo apt install python3-yaml`) | Comprobar y crear el juego | Sí |
| [SDK de Ren'Py 8](https://www.renpy.org/latest.html) (probado con 8.6.2) | Jugar, pasar las pruebas y exportar. El agente puede descargarlo si se lo permites | Sí, a partir de la construcción |

No hace falta generar imágenes: la biblioteca viene incluida. Un **modelo con visión** (capaz de
ver imágenes) permite que el agente elija las salas y revise las capturas del juego. Si el tuyo no
la tiene, revísalas tú.

El alumnado no necesita nada de esto: recibe el juego exportado, lo descomprime y lo abre.

## 2. Instalación según el entorno

Copia la carpeta completa `escape-room-evaluable/` (con `SKILL.md`, `scripts/`, `references/` y
`assets/`) en una de estas rutas. **Por proyecto** significa dentro de la carpeta de trabajo donde
vas a crear tus juegos; **global** sirve para todos tus proyectos.

| Entorno | Por proyecto | Global |
|---|---|---|
| **Claude Code** (CLI, escritorio, IDE) | `.claude/skills/escape-room-evaluable/` | `~/.claude/skills/escape-room-evaluable/` |
| **opencode** | `.opencode/skills/…`, `.agents/skills/…` o `.claude/skills/…` (lee las tres) | `~/.config/opencode/skills/…` o `~/.claude/skills/…` |
| **OpenAI Codex** | `.agents/skills/escape-room-evaluable/` | `~/.agents/skills/…` (en algunas versiones `~/.codex/skills/…`) |
| **Google Antigravity** | `.agents/skills/escape-room-evaluable/` | `~/.gemini/config/skills/…` |

`~` es tu carpeta de usuario (en Windows, `C:\Users\<usuario>`). Las carpetas que empiezan por punto
pueden estar ocultas en el explorador de archivos.

Las rutas cambian entre versiones. Si la skill no aparece, revisa la documentación de la tuya:
[Claude Code](https://code.claude.com/docs/en/skills) ·
[opencode](https://opencode.ai/docs/skills) ·
[Codex](https://developers.openai.com/codex/skills) ·
[Antigravity](https://antigravity.google/docs/skills).
Después de copiarla, reinicia el entorno.

## 3. Comprobar que funciona

1. Abre el agente en tu carpeta de trabajo y pregúntale qué skills tiene disponibles: debe aparecer
   `escape-room-evaluable`.
2. Empieza con algo como: *«Quiero un escape room de 30 minutos para repasar el tema 3»* e indica
   dónde están los apuntes.
3. El agente trabaja por pasos y no sigue sin tu visto bueno: conceptos, historia, recorrido, retos,
   encuesta y construcción.

**Para ver antes un juego terminado,** pide al agente que copie el ejemplo, `assets/ejemplo/`, a tu
carpeta de trabajo y lo cree. Es *La última cita*, un juego de 15 minutos sobre citar fuentes. En el
repositorio del proyecto, la carpeta `juegos-modo-escape/` tiene más, para Windows y Linux.

## 4. Qué decides tú

La skill pone la mecánica, las imágenes, las encuestas y el análisis. El contenido es tuyo:

- **Uso:** adquisición, con intentos sin límite y una explicación tras cada error; o repaso, con dos
  intentos por paso y las explicaciones al final.
- **Duración:** 15, 30 o 45 minutos.
- **Conceptos** que entran y errores que suele cometer tu alumnado.
- **Corrección de cada reto.** Revísalos uno a uno: el agente puede equivocarse, también al leer los
  apuntes.
- **Decisión final,** vinculada a un ODS y al ámbito del grado.

Cada juego es una carpeta con `juego.yaml` (salas, retos, encuestas y ajustes) y `guion.rpy`
(diálogos y finales). Para cambiar algo después, se editan esos archivos y se vuelve a crear.

## 5. Biblioteca de imágenes

- **Salas:** 23, cada una con al menos una vista cercana: universidad, oficina, almacén, consulta
  médica, comisaría, sala de juicio, taller, cocina, invernadero, estación, museo… Todas son
  interiores.
- **Personajes:** seis, con cuatro expresiones, y siete ropas de oficio.
- **Objetos:** 60 para el inventario.

Las láminas de `references/laminas/` sirven para verlo de un vistazo. Las imágenes están generadas
con IA: decláralo en los créditos del juego (ver `assets/biblioteca/LICENCIA.md`).

Puedes aportar tus propias figuras para los retos. Para ampliar la biblioteca está la skill
`escape-room-generador-imagenes`, que necesita ComfyUI y una tarjeta gráfica.

## 6. Datos del alumnado

El juego guarda un CSV por partida con un identificador aleatorio; por defecto no pide nombre. Los CSV
se analizan en tu equipo con `scripts/analizar_resultados.py`: la skill no envía datos a ningún
servicio externo. Si pides al agente que comente los resultados, el modelo que uses sí los leerá.
Antes de usarla en clase, revisa la normativa de protección de datos de tu universidad si vas a pedir
un alias o a usar los resultados en investigación.

## 7. Límites

- **Las respuestas van dentro del juego,** en un archivo que se puede abrir. Tenlo en cuenta si vas a
  calificar con él.
- **Los tiempos son estimados:** todavía no se han medido con alumnado. Juega una partida completa
  antes de usarlo en clase.
- **Una partida no se puede guardar** para seguir otro día.
- **Solo se ha probado en Windows y Linux.** La versión web, macOS y las pantallas táctiles están sin
  comprobar.
- **Solo se ha probado con Claude Code.** En otros entornos el proceso y los scripts son los mismos,
  pero el resultado depende del modelo.
