---
name: escape-room-evaluable
description: Crear escape rooms digitales docentes y evaluables en Ren'Py, para cualquier grado o asignatura, a partir de los apuntes del docente. El alumno explora salas, recoge objetos, resuelve retos de respuesta construida y abre cerraduras contra el reloj; el juego lleva encuestas antes y después, un CSV por partida y el análisis de la clase. Usar para diseñar, crear, modificar o revisar un juego de este tipo, retomar uno empezado (juego.yaml, PROPUESTA.md o CONTENIDO.md) o analizar los CSV que entrega el alumnado. Para historias lineales sin exploración, novela-visual-evaluable.
---

# Escape room evaluable

Convierte los apuntes de una asignatura en un escape room individual que mide lo que el alumnado sabe hacer. El docente aporta y aprueba el contenido; la skill pone la mecánica, las imágenes, las encuestas y el análisis.

## Principios

1. **El docente decide.** Cada paso termina con una pregunta concreta. No se sigue sin su respuesta, salvo que pida que lo decidas tú.
2. **El contenido sale de los apuntes.** Distingue siempre lo que está en el material de lo que propones tú. Si algo no se puede leer, dilo; no lo supongas.
3. **Un reto mide un concepto,** y el alumno construye la respuesta: la escribe, la completa, la ordena, la clasifica o la señala.
4. **Todos los retos son obligatorios.** Explorar cambia el orden, no lo que se practica.
5. **Las cerraduras dan la sensación de escape y no miden contenido.**
6. **La única elección sin respuesta buena es la decisión del ODS,** y es propia del ámbito del grado.
7. **La plantilla no se toca.** Lo propio de un juego va en `juego.yaml`, `guion.rpy` y `material/`. Si hace falta cambiar la plantilla, háblalo antes con el docente.

## Usos

| Uso | Cuándo | Diferencias |
|---|---|---|
| `adquisicion` | El tema se está dando | Intentos sin límite, explicación tras cada error y tres pistas |
| `repaso` | El tema ya se ha dado | Dos intentos por paso, una pista, y explicaciones y soluciones al final |

El diagnóstico inicial, sin corrección durante el juego, todavía no está disponible: dilo si lo piden.

## Cómo preguntar

- Enseña primero lo que has preparado y pregunta después, con tu recomendación. Si hay una herramienta para preguntar con opciones, úsala.
- Pocas preguntas cada vez y sin términos técnicos: nada de «YAML», «label» o identificadores.
- Al pedir una revisión, di qué tiene que mirar y qué puede saltarse. «Revisa el contenido» no basta: «Comprueba que las respuestas correctas lo son y que los errores son los que comete tu alumnado».

## Carpeta de un juego

Pregunta dónde guardarla. Nunca dentro de la skill.

```
<juego>/
  PROPUESTA.md   conceptos, historia y mapa (pasos 2 a 4)
  CONTENIDO.md   textos completos de retos, encuesta y diálogos (pasos 5 y 6)
  juego.yaml     el juego: conceptos, salas, objetos, cerraduras, retos y ajustes
  guion.rpy      presentación, diálogos, decisión del ODS y finales
  material/      imágenes que aporta el docente, si las hay
  pruebas.rpy    partidas automáticas
  renpy/         proyecto generado: no se edita
  resultados/    CSV del alumnado
  informe/       análisis de la clase
```

`PROPUESTA.md` y `CONTENIDO.md` empiezan con una línea **Estado** que dice qué está aprobado y con qué fecha. Al retomar un juego, léelas, resume en qué punto está y pregunta si se sigue.

## Proceso

### 1. Material y contexto

Lee los apuntes completos y las duraciones de [diseño](references/diseno.md) §5. Lo que ya digan los apuntes, como la asignatura o el curso, no lo preguntes: dilo para que lo corrijan. Pregunta lo que falte:

- grado, asignatura y curso (del grado depende la decisión del ODS);
- uso y duración: 15, 30 o 45 minutos;
- si algo debe entrar o quedar fuera;
- si se pueden publicar las figuras de los apuntes y si hay que citar a alguien;
- dónde guardar el juego, si no lo ha dicho.

### 2. Conceptos

Lee [diseño](references/diseno.md) §1. Propón los conceptos en una tabla, tantos como pida la duración: qué debe saber hacer el alumno, dónde está en los apuntes y qué error frecuente se trabaja.

**Comprueba los apuntes:** ejecuta su código y repite sus cálculos, porque leyendo no se ven todas las erratas. Anótalas en `PROPUESTA.md`, en «Observaciones sobre los apuntes», y cuéntalas con tacto. El juego usa siempre la versión correcta.

**Decide el docente:** qué conceptos entran y si esos errores son los que ve en clase.

### 3. Historia

Lee [diseño](references/diseno.md) §2 a §4 y mira las láminas de salas y personajes. Ofrece tres premisas distintas y la opción de que proponga otra. Cada una con sus salas, sus personajes y una decisión del ODS propia del grado.

**Decide el docente:** cuál se hace, también si el ODS encaja con el ámbito.

### 4. Mapa

Lee [diseño](references/diseno.md) §5 a §7 y [retos](references/retos.md) §1. Presenta el recorrido en una tabla: reto, concepto, dónde está, tipo de cada paso, qué da y qué abre. Añade cuánto dura el reloj y qué deja fuera.

**Decide el docente:** el recorrido completo y el reloj. Con esto queda cerrada `PROPUESTA.md`.

### 5. Retos

Lee [retos](references/retos.md) y las normas de los diálogos, en [Ren'Py](references/renpy.md) §2. Escribe `CONTENIDO.md` con la forma de [retos](references/retos.md) §8: cada reto entero, los textos de las zonas y los objetos, los diálogos y la decisión del ODS.

Resuelve tú cada reto sin mirar la solución. Si es código o un cálculo, ejecútalo.

**Decide el docente:** cada reto, sobre todo su corrección. Puede revisarlos de uno en uno o todos juntos.

### 6. Encuesta

Lee [evaluación](references/evaluacion.md) §1. Redacta una tarea de confianza por concepto, que se pregunta igual antes y después.

**Decide el docente:** la redacción y si quiere alias. Por defecto, no. Enséñale también los ítems comunes, que ya vienen escritos.

### 7. Construcción

Lee [Ren'Py](references/renpy.md). Pasa a `juego.yaml` y `guion.rpy` lo aprobado. Si al ver el juego hay que acortar un texto o escribir uno que faltaba, cámbialo también en `CONTENIDO.md` y dile al docente cuáles son. Después, desde la carpeta de la skill:

```bash
python3 scripts/comprobar_juego.py <juego>     # hasta 0 errores
python3 scripts/crear_juego.py <juego>         # escribe <juego>/renpy
```

Explica al docente los avisos que decidas dejar. Pasa el lint y las partidas automáticas, y mira las capturas.

**Decide el docente:** juega una partida completa y da el visto bueno. Dile que se fije en el tiempo que tarda, porque las duraciones son estimadas.

### 8. Entrega y análisis

- **Antes de la clase:** prepara con el docente el reparto del juego y la recogida de los CSV, con [evaluación](references/evaluacion.md) §4.
- **Publicar:** [Ren'Py](references/renpy.md) §7. Solo cuando el docente lo pida.
- **Tras la clase:** con los CSV en `resultados/`, ejecuta `scripts/analizar_resultados.py` y comenta el informe siguiendo [evaluación](references/evaluacion.md) §5.

**Decide el docente:** qué reforzar en clase.

## Recursos

| Archivo | Para qué |
|---|---|
| [references/diseno.md](references/diseno.md) | Conceptos, historia, ODS, salas disponibles, mapa y cerraduras |
| [references/retos.md](references/retos.md) | Los cinco tipos de reto, su formato y cómo redactarlos |
| [references/evaluacion.md](references/evaluacion.md) | Encuestas, CSV y lectura de resultados |
| [references/renpy.md](references/renpy.md) | `juego.yaml`, `guion.rpy`, comprobación, pruebas y publicación |
| [references/biblioteca.md](references/biblioteca.md) | Cómo está organizada la biblioteca de imágenes |
| `references/laminas/` | Nueve salas con sus zonas, y los seis personajes. Faltan las 14 salas y las ropas de la fase 3 |
| `assets/biblioteca/` | 213 imágenes: 23 salas con sus zonas pulsables, objetos y personajes |
| `assets/ejemplo/` | *La última cita*, juego completo sobre citar fuentes: 5 conceptos, los cinco tipos y las tres cerraduras |
| `assets/extensiones/` | Tipos de reto de una sola disciplina: `diagrama-estados` (UML) |
| `assets/plantilla/` | Juego de Ren'Py sin contenido |
| `scripts/` | `comprobar_juego.py`, `crear_juego.py` y `analizar_resultados.py` |

Los dos primeros scripts necesitan PyYAML. El análisis solo lo usa con `--juego`. Para las pruebas hace falta el SDK de Ren'Py (probado con 8.6.2).

## Límites que hay que avisar

- Las duraciones y las penalizaciones no se han calibrado con alumnado.
- No se puede guardar una partida y seguir otro día.
- Solo se ha probado en Linux y Windows. Web, macOS y pantalla táctil hay que comprobarlos antes de usarlos en clase.
- La biblioteca solo tiene salas de universidad.
- Las fórmulas entran como imagen.
