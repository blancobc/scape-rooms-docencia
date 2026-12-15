# Diseño pedagógico según el propósito

El mismo material produce juegos muy distintos según para qué se use. Pregunta siempre el propósito en la Fase 0 y ajusta el diseño con esta tabla.

| Aspecto | Adquisición (aprender algo nuevo) | Evaluación inicial (diagnóstico) | Repaso y consolidación |
|---|---|---|---|
| `MODO` en Ren'Py | `"adquisicion"` | `"evaluacion"` | `"repaso"` |
| Orden dentro de cada concepto | Situación → explicación → ejemplo → pregunta | Situación → pregunta (sin explicación previa) | Situación → pregunta → explicación solo si falla |
| Intentos | Ilimitados con pista progresiva | **Uno solo** | Dos; al segundo fallo se explica y se continúa |
| Feedback | Inmediato y explicativo | Neutro durante el juego ("¡Anotado!"); detallado al final | Inmediato, breve, con remisión al tema |
| Opción "No lo sé" | No | **Sí** (evita adivinar y da información valiosa) | Opcional |
| Dificultad | Progresiva (Bloom bajo → medio) | Mezcla, empezando por prerrequisitos | Media-alta, aplicación y transferencia |
| Estructura recomendada | Collar de perlas o ramificada con reconvergencia | Hub (el alumno elige orden; todas las zonas obligatorias) | Hub o ramificada con reconvergencia |
| Resultado útil al profesor | Conceptos con más intentos | Mapa de conocimientos previos por concepto | Conceptos débiles para reforzar |

## Tipos de pregunta (variar)

Ren'Py maneja con naturalidad la elección entre opciones; el resto se adapta a ese formato.

- **Elección múltiple situada**: un personaje propone una decisión; cada opción es una postura.
- **¿Quién tiene razón?**: dos o tres personajes defienden ideas distintas (una correcta, el resto errores frecuentes). Muy eficaz y divertido.
- **Detecta el error**: un personaje explica algo con un fallo; el alumno elige dónde está.
- **Cálculo o estimación**: se plantea un dato de la historia y se elige el resultado (distractores = resultados de errores típicos de cálculo).
- **Ordenar pasos**: se elige "el siguiente paso" varias veces seguidas.
- **Clasificar**: "¿En qué grupo va esto?" con varios elementos seguidos.
- **Verdadero/falso con justificación**: elegir la afirmación + el motivo.
- **Entrada de texto o número** (`renpy.input`): solo para respuestas cortas y sin ambigüedad (un número, una palabra). Normaliza mayúsculas, tildes y espacios.

## Buenas prácticas de preguntas y feedback

- Distractores plausibles, sacados de los errores frecuentes del `01_analisis.md`. Nada de opciones absurdas "de relleno" salvo una cómica ocasional (y que no cuente como pista).
- Feedback específico por cada opción incorrecta: *por qué* es un error, no solo "incorrecto".
- Longitud similar entre opciones; la correcta no debe ser siempre la más larga ni la misma posición.
- Una pregunta = un concepto (el id `c0X` permite medir por concepto). Si integra dos, asígnala al principal.
- Al menos 2 preguntas por concepto en evaluación inicial para que el diagnóstico sea fiable.
- Las elecciones *narrativas* (a quién acompañar, qué sitio visitar) no se puntúan y no deben confundirse con preguntas: márcalas visualmente distinto (en Ren'Py, las preguntas se muestran con el prefijo del icono 📝 o "Pregunta:").

## Duración orientativa

- ~1 minuto por cada 8-10 líneas de diálogo.
- ~45-60 s por pregunta (con feedback).
- 15 min ≈ 4 conceptos × (1 escena + 2 preguntas).
