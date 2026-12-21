# Novela visual docente evaluable — instalación

Skill para agentes de IA que guía al profesorado en la creación de novelas visuales
educativas **evaluables**: análisis del material, temática, estructura en Twine,
juego en Ren'Py con encuestas previa/posterior, registro CSV de cada partida y
análisis de los resultados de la clase.

Usa el formato abierto de *Agent Skills* (una carpeta con `SKILL.md`), así que funciona
en varios entornos. Es **autocontenida**: no necesita otras skills. Este README es solo
para las personas; el agente lee `SKILL.md`.

## 1. Requisitos

| Qué | Para qué | Obligatorio |
|---|---|---|
| Python 3.9 o superior | Todos los scripts de `scripts/` (solo biblioteca estándar) | Sí |
| [SDK de Ren'Py 8](https://www.renpy.org/latest.html) (probado con 8.6) | Interfaz del juego, lint, partidas automáticas y distribución. El agente puede descargarlo si se lo pides | Sí, a partir de la Fase 6 |
| [Twine 2](https://twinery.org/) | Ver o editar la estructura (`03_estructura.twee`) de forma gráfica | No |
| `pypdf`, `python-pptx`, `python-docx` | Leer el material si tu entorno no tiene herramientas propias para PDF, PowerPoint o Word | Solo si hacen falta |
| Pillow | Ampliar la biblioteca de imágenes (`ampliar_biblioteca.py`) y juntar capturas | No |
| ComfyUI con GPU NVIDIA (8 GB o más) **o** una clave de API de imágenes | Generar personajes y fondos propios. Sin ninguna de las dos se usa la biblioteca de imágenes incluida | No |

Un **modelo con visión** (capaz de ver imágenes) permite que el agente revise las
capturas del juego y los retratos generados. Si tu modelo no la tiene, el agente te
indicará dónde están las imágenes para que las revises tú.

## 2. Instalación según el entorno

Copia la carpeta completa `novela-visual-evaluable/` (con `SKILL.md`, `scripts/`,
`references/` y `assets/`) en una de estas rutas. **Por proyecto** significa dentro de la
carpeta de trabajo donde vas a crear tus juegos; **global** sirve para todos tus proyectos.

| Entorno | Por proyecto | Global |
|---|---|---|
| **Claude Code** (CLI, escritorio, IDE) | `.claude/skills/novela-visual-evaluable/` | `~/.claude/skills/novela-visual-evaluable/` |
| **opencode** | `.opencode/skills/…`, `.agents/skills/…` o `.claude/skills/…` (lee las tres) | `~/.config/opencode/skills/…` o `~/.claude/skills/…` |
| **OpenAI Codex** | `.agents/skills/novela-visual-evaluable/` | `~/.agents/skills/…` (en algunas versiones `~/.codex/skills/…`) |
| **Google Antigravity** | `.agents/skills/novela-visual-evaluable/` | `~/.gemini/config/skills/…` |

`~` es tu carpeta de usuario (en Windows, `C:\Users\<usuario>`). Las carpetas que empiezan
por punto pueden estar ocultas en el explorador de archivos.

Si usas varios entornos en la misma carpeta de trabajo, `.agents/skills/` sirve a la vez
para opencode, Codex y Antigravity; Claude Code necesita su propia copia en `.claude/skills/`.

Las rutas de cada entorno cambian entre versiones. Si la skill no aparece, revisa la
documentación de tu versión:
[Claude Code](https://code.claude.com/docs/en/skills) ·
[opencode](https://opencode.ai/docs/skills) ·
[Codex](https://developers.openai.com/codex/skills) ·
[Antigravity](https://antigravity.google/docs/skills).
Después de copiarla, reinicia el entorno.

## 3. Comprobar que funciona

1. Abre el agente en tu carpeta de trabajo y pregúntale qué skills tiene disponibles:
   debe aparecer `novela-visual-evaluable`.
2. Empieza con algo como: *«Quiero convertir el tema 3 de mi asignatura en una novela
   visual con encuesta previa y posterior»* y adjunta o indica dónde está el material.
3. El agente trabaja por fases y te pregunta antes de avanzar. Los proyectos se guardan en
   `proyectos/<nombre>/` dentro de tu carpeta de trabajo, con un `estado.md` para retomarlos
   en otra sesión.

## 4. Generación de imágenes (opcional)

- **Biblioteca incluida** (`assets/biblioteca_imagenes/`): 8 personajes con 5 expresiones,
  51 fondos (universidad, prehistoria y ciudad: comisaría, juzgado, hospital, parque,
  estación, oficina, restaurante, taller, casa…) y vestuario de profesiones para 5 de los
  personajes (camarera, detective, médica, cocinero, abogada, mecánica…, cada pose con sus
  5 caras). Las hojas `catalogo*.jpg` sirven para verlo de un vistazo. No necesita nada más.
  Las imágenes están generadas con IA: decláralo en los créditos del juego (ver `LICENCIA.md`
  en esa carpeta).
- **En local con ComfyUI:** gratis y privado; requisitos y pasos en `references/imagenes.md`.
- **Por API:** define la clave como **variable de entorno** antes de abrir el agente, y no la
  escribas nunca en el chat: `OPENAI_API_KEY`, `GEMINI_API_KEY` o `STABILITY_API_KEY`.
- **A mano:** el agente prepara los prompts para que generes las imágenes con la herramienta
  que prefieras.

## 5. Datos del alumnado

El juego guarda un CSV por partida con un identificador aleatorio; por defecto no pide nombre.
Los CSV se analizan en tu equipo con `scripts/analizar_resultados.py`: la skill no envía
datos a ningún servicio externo. Antes de usarla en clase, revisa la normativa de protección de
datos de tu universidad si vas a pedir un alias o a usar los resultados en investigación.

## 6. Diferencias entre modelos

La skill se ha desarrollado y probado con Claude Code. En otros entornos, el proceso
y los scripts son los mismos, pero la calidad del guion y del código Ren'Py depende del
modelo. Con modelos pequeños o locales es más probable que se salte confirmaciones o que
escriba código con errores. La revisión estática, el lint y las partidas automáticas
detectan los errores de código, pero conviene que juegues tú una partida completa antes de
usarlo en clase.
