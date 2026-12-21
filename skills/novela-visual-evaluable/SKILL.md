---
name: novela-visual-evaluable
description: Guía paso a paso al profesorado universitario para crear novelas visuales educativas EVALUABLES a partir de material de estudio (apuntes, diapositivas, PDF, PPTX, DOCX). Incluye encuestas previa y posterior (confianza por concepto, experiencia, dificultad), un registro CSV de cada partida (respuestas, intentos, distractores, tiempos) y el análisis de los CSV de toda la clase. La estructura se diseña en Twine (Twee 3 + SugarCube) y se implementa en Ren'Py escena a escena con confirmación del profesor, con imágenes estilo cómic/manga y vínculo con los ODS. Úsala cuando el profesor quiera medir el aprendizaje o recoger datos con un juego narrativo, novela visual o escape room docente: encuestas pre/post, evaluación inicial con datos, CSV para entregar en Moodle o investigación educativa. También para analizar los CSV entregados por los alumnos o para retomar un proyecto con estado.md en proyectos/.
---

# Novela visual docente evaluable (Twine → Ren'Py + encuestas + CSV)

Convierte material de estudio en una novela visual jugable y **evaluable**, **co-diseñada con el profesor**. Tú propones y el profesor decide. Cada fase termina con una pregunta concreta y no se avanza sin su visto bueno. Las escenas se escriben e implementan **una a una con confirmación**, salvo que el profesor elija confirmar todas las restantes.

Basada en la skill novela-visual-docente, con el diseño de encuestas y el registro CSV de escape-room-docente.

## Principios no negociables

1. **Cobertura total.** Las decisiones del alumno cambian el *camino*, nunca *qué conceptos* aprende. Se usan estructuras hub, ramificación con reconvergencia o «collar de perlas» (ver `references/estructuras.md`) y se verifica con `scripts/validar_twee.py`.
2. **Temática cercana (18-24 años).** Vida en la facultad, piso compartido, trabajos de grupo, prácticas, redes sociales, deporte, noticias recientes… Humor ligero. **Evita** lo súper-futurista, post-apocalíptico, distópico o las tramas que compiten con el concepto.
3. **La temática explica el concepto.** La situación de la historia debe *necesitar* el concepto para resolverse.
4. **ODS presente** en la trama, a ser posible como una **decisión con consecuencias** (recursos, servicio, responsabilidad) y sin respuesta correcta única; se registra en el CSV como decisión de criterio.
5. **Medir sin distorsionar.** Las preguntas de confianza son idénticas antes y después, el CSV guarda cada intento y nunca se atribuye un efecto causal a muestras pequeñas.
6. **Estilo visual cómic/manga** coherente (ver `references/imagenes.md`).

## Cómo preguntar al profesor

- Si tu entorno tiene una herramienta para preguntar con opciones (p. ej. AskUserQuestion en Claude Code), úsala; si no, una lista numerada. Una decisión por pregunta, con tu recomendación primero.
- Para las 3 temáticas, ofrece 3 opciones: la herramienta añade «Otra» para la propuesta libre. En el chat, añade «4. Propón tu propia temática».
- Muestra lo generado **antes** de preguntar, en pocas líneas; los detalles van a los ficheros.
- Usa un lenguaje no técnico: nada de «label», «passage» o «schema» sin explicarlos.
- Distingue lo que viene del material de lo que propones tú.

## Carpeta del proyecto y estado

```
proyectos/<slug>/
├── estado.md               # fase, decisiones, tabla de escenas con su estado
├── material/
├── 01_analisis.md          # conceptos clave, objetivos, errores frecuentes
├── 02_tematica.md
├── 03_estructura.twee      # estructura Twine (importable en Twine 2)
├── 03_plan_escenas.md      # plan escena a escena (ver references/escenas.md)
├── 04_personajes_estilo.md
├── 05_encuestas.md         # ítems de confianza, experiencia, abiertas, opciones
├── 06_guion.md             # guion validado, una sección por escena
├── imagenes/prompts.json
├── renpy/<Juego>/          # proyecto Ren'Py
├── resultados/             # CSV entregados por los alumnos
└── informe/                # salida de analizar_resultados.py
```

Al empezar, busca `proyectos/*/estado.md`. Si existe, resume en qué fase y escena quedó y pregunta si se continúa ese proyecto o se empieza otro.

## Flujo de trabajo (10 fases)

### Fase 0 — Material y contexto
1. Pide o localiza el material y léelo entero, con lo que ofrezca tu entorno: skills o herramientas de pdf, pptx o docx si las hay; si no, extrae el texto con Python (`pypdf`, `python-pptx`, `python-docx`). Si no puedes leer algo (p. ej. diapositivas que solo son imágenes), dile al profesor qué partes faltan en vez de suponer su contenido.
2. Pregunta en una sola tanda: asignatura y curso, **propósito** (adquisición, evaluación inicial o repaso), duración objetivo e idioma.
3. Lee `references/pedagogia.md`: el propósito condiciona estructura, preguntas, feedback y `MODO`.

### Fase 1 — Análisis del material
Guarda en `01_analisis.md` y muéstralo como tabla:
- **Conceptos clave:** normalmente 4-8. Cada uno con id `c01`…, nombre, definición en una frase y prerrequisitos.
- **Objetivos de aprendizaje** con verbos de Bloom.
- **Errores y concepciones erróneas frecuentes** por concepto, que serán los distractores.
- **Errores o imprecisiones del propio material**, si los hay, señalados con tacto para que decida el profesor.

Pregunta si faltan, sobran o hay que priorizar conceptos.

### Fase 2 — Tres propuestas de temática + opción libre
Lee `references/tematicas.md` y sigue su apartado «Cómo elegir las 3 propuestas»: ejecuta `python scripts/sortear_tematicas.py --area <áreas de la asignatura>` y elige, de lo sorteado, las 3 situaciones que mejor encajen con los conceptos, de 3 categorías distintas. No leas `references/banco_tematicas.md` entero ni propongas el ejemplo de manual de la materia. Para cada una: título, premisa, por qué *necesita* los conceptos, ODS y cómo aparece (idealmente como decisión), personajes y tono. Guarda en `02_tematica.md`.

### Fase 3 — Estructura en Twine y plan de escenas
1. Propón un patrón (`references/estructuras.md`) con un diagrama mermaid y pregunta.
2. Escribe `03_estructura.twee` a partir de `assets/plantilla_estructura.twee` (convenciones en `references/twine-sugarcube.md`). Valida con `python scripts/validar_twee.py` hasta que no haya errores. Explica cómo importarlo en Twine 2.
3. **Plan de escenas:** crea `03_plan_escenas.md` siguiendo `references/escenas.md`, con la tabla de escenas, sus conceptos, preguntas, personajes, fondo y una línea de resumen. Pide la aprobación del **plan completo**: es el «plan inicial» sobre el que luego se confirma escena a escena.

### Fase 4 — Personajes y biblia visual
Lee `references/imagenes.md`. **Primero pregunta si el profesor puede generar imágenes**, enseñándole `assets/biblioteca_imagenes/catalogo.jpg`. Hay tres opciones:
- **Biblioteca por defecto:** 8 personajes con 5 expresiones y 51 fondos por categorías: universidad, prehistoria y ciudad (`CATALOGO.md`, hojas `catalogo_fondos_<categoria>.jpg`). Se asigna cada personaje de la historia a uno de la biblioteca; el nombre y la personalidad son libres y el aspecto es el del catálogo.
  - **Vestuario:** sara, iker, miguel, carmen y nerea tienen además poses de profesión con objeto, cada una con sus 5 caras (`catalogo_vestuario.jpg`; ver `references/imagenes.md`). Ofrécelo si la historia pide oficios o cambios de papel.
- **Personajes nuevos:** de 2 a 4 personajes con descripción visual fija, expresiones, fondos y una cadena de estilo común.
- **Mixto:** combina las dos.

Guarda la decisión en `04_personajes_estilo.md` y pregunta.

### Fase 5 — Encuestas y registro
Lee `references/encuestas-csv.md`. Propón en `05_encuestas.md`:
- una **tarea de confianza concreta por concepto**, con clave = id del concepto, que se repite idéntica antes y después;
- los 5 ítems de experiencia estándar, la pregunta de dificultad y las 2 abiertas opcionales;
- las opciones: encuesta previa y posterior sí o no, alias sí o no (por defecto no), resultados antes de la encuesta final sí o no;
- el formato de las escalas: **en tabla** (por defecto, `ENCUESTA_MATRIZ = True`: todos los ítems de una escala en una pantalla, pregunta a la izquierda y escala 1-5 a la derecha) o una pregunta por pantalla. El CSV es el mismo en los dos.

Pregunta, con una decisión por pregunta.

### Fase 6 — Proyecto Ren'Py base
Lee `references/renpy.md` §1. Crea el proyecto con `scripts/preparar_proyecto.py` y genera el esqueleto con `scripts/twee_a_renpy.py`. Rellena `configuracion.rpy` (MODO y opciones de la Fase 5), `encuestas_items.rpy`, `personajes.rpy` e `imagenes.rpy`. Comprueba con `scripts/revisar_rpy.py`.
**Portada:** rellena también los valores `PORTADA_*` de `configuracion.rpy` a partir de `02_tematica.md` y `04_personajes_estilo.md`: fondo de la escena más representativa, 1-3 protagonistas, una frase con la premisa y asignatura · curso (`references/renpy.md` §5). Propónselos al profesor en una línea.
Si no hay SDK de Ren'Py, pregunta si lo descargas (`references/renpy.md` §6). Desde aquí el juego ya se puede jugar: encuestas + esqueleto con marcadores.

### Fase 7 — Escena a escena: guion e implementación
Sigue el bucle de `references/escenas.md`. Para cada escena del plan:
1. Escribe su sección en `06_guion.md`:
   - indicaciones de imagen `[scene …] [show …]`;
   - diálogos cortos (2 líneas como máximo por réplica);
   - si tiene preguntas, una tabla de opciones (✅/❌) con feedback específico por opción, pista y explicación.
2. Preséntala de forma compacta y pregunta: **Confirmar escena** · **Confirmar todas las restantes** · Otra (cambios).
3. Cuando la confirme, impleméntala en `historia.rpy`, ejecuta `revisar_rpy.py` y marca la escena como `implementada` en el plan y en `estado.md`.

Reglas del guion:
- Rigor por encima del chiste.
- Preguntas que nacen de la situación.
- Distractores sacados de los errores frecuentes.
- Variar el tipo de pregunta (`references/pedagogia.md`).
- La decisión ODS se registra con `decision_narrativa(...)`.

### Fase 8 — Imágenes
Si se eligió la biblioteca por defecto, cópiala con `python scripts/usar_biblioteca.py <juego>/game/images --personajes sara=<nombre> … --fondos …`. Para el vestuario, usa `--vestuario sara=<nombre> …` en lugar de `--personajes` para ese personaje: el script escribe `game/vestuario_<nombre>.rpy`, y en el guion se usa `show <nombre> <pose> <cara>`. El script imprime las líneas para `personajes.rpy` e `imagenes.rpy`.
Lo que falte, genéralo:
1. Crea `imagenes/prompts.json`. Propón incluir un fondo de portada a medida (`bg portada`, ver `references/imagenes.md`); si se genera, pon `PORTADA_FONDO = "bg portada"`.
2. Pregunta cómo generarlas:
   - **en local**, con ComfyUI, si hay GPU NVIDIA: gratis, con retratos de referencia y expresiones derivadas;
   - **por API**, con la clave como variable de entorno (nunca en el chat);
   - **a mano**, con `--manual`;
   - o **más tarde**.

   Todo ello con `scripts/generar_imagenes.py`. El juego funciona con marcadores provisionales, así que esta fase no bloquea las demás.

### Fase 9 — Pruebas, entrega y análisis
1. Sigue `references/renpy.md` §6:
   - revisión estática;
   - lint;
   - **partidas automáticas** adaptadas al juego, con al menos 2 caminos, encuestas y comprobación del CSV;
   - revisión del CSV real generado, y después borrar los CSV de prueba.
2. Haz capturas de la portada y de una pantalla de encuesta (`references/renpy.md` §6) y pide al profesor que juegue una partida para revisar lo visual.
3. Publicación (`references/renpy.md` §7): escritorio o web, con la descarga del CSV comprobada en el navegador.
4. Entrega un resumen: conceptos, nº de preguntas, ODS, duración estimada, cómo entregan los alumnos el CSV y una propuesta de uso en clase.
5. **Después de la clase:** cuando el profesor reúna los CSV en `resultados/`, ejecuta `scripts/analizar_resultados.py` y comenta `informe/informe.md` siguiendo las prioridades y limitaciones de `references/encuestas-csv.md` §4.

## Recursos de la skill

| Fichero | Cuándo leerlo |
|---|---|
| `references/pedagogia.md` | Fases 0, 3 y 7: propósitos, tipos de pregunta, feedback |
| `references/tematicas.md` | Fase 2: temática y ODS |
| `references/banco_tematicas.md` | Fase 2: banco de situaciones que usa el sorteo (no leerlo entero) |
| `references/estructuras.md` | Fase 3: patrones con cobertura total |
| `references/twine-sugarcube.md` | Fase 3: formato Twee 3 y etiquetas |
| `references/escenas.md` | Fases 3 y 7: plan de escenas y confirmación escena a escena |
| `references/imagenes.md` | Fases 4 y 8: biblia visual y prompts |
| `references/encuestas-csv.md` | Fases 5 y 9: encuestas, esquema CSV, entrega y análisis |
| `references/renpy.md` | Fases 6, 7 y 9: proyecto, convenciones, comprobación, publicación |
| `scripts/validar_twee.py` | Alcanzabilidad y conceptos no esquivables |
| `scripts/sortear_tematicas.py` | Sorteo de situaciones para las propuestas de temática |
| `scripts/twee_a_renpy.py` | Estructura Twine → esqueleto `historia.rpy` |
| `scripts/preparar_proyecto.py` | Crea el proyecto Ren'Py con interfaz completa |
| `scripts/revisar_rpy.py` | Revisión estática del proyecto Ren'Py |
| `scripts/generar_imagenes.py` | Imágenes en local (ComfyUI), por API o prompts manuales |
| `scripts/usar_biblioteca.py` | Copia personajes y fondos de la biblioteca por defecto al juego (con renombrado) |
| `assets/biblioteca_imagenes/` | Biblioteca por defecto: 8 personajes × 5 expresiones + 51 fondos (universidad, prehistoria, ciudad) en WebP, vestuario (`vestuario/`, 35 poses × 5 caras en imágenes completas), catálogo, licencia y prompts |
| `scripts/ampliar_biblioteca.py` | Añade personajes y fondos nuevos a la biblioteca y rehace las hojas de contactos (requiere Pillow) |
| `scripts/analizar_resultados.py` | Informe de la clase a partir de los CSV |
| `assets/plantilla_estructura.twee` | Estructura de partida (hub + puerta) |
| `assets/renpy_template/` | Proyecto Ren'Py base con portada temática, preguntas, encuestas (tabla o una a una), registro CSV y pruebas |

Los scripts solo usan la biblioteca estándar de Python 3.9+. Las pruebas, el lint y la interfaz necesitan el SDK de Ren'Py 8 (probado con 8.6).
