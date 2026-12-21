# Creación colaborativa escena a escena

El profesor valida primero el **plan de escenas** completo y después cada escena, una a una: guion, preguntas e implementación. Así detecta pronto un error de rigor o de tono, sin tener que revisar un guion entero de golpe. En cualquier momento puede **confirmar todas las escenas restantes** para acelerar.

## 1. Plan de escenas (al final de la Fase 3)

Tras validar la estructura de Twine, crea `03_plan_escenas.md`. Una **escena** es una unidad narrativa con un mismo lugar y momento: normalmente un pasaje de Twine o un pasaje y sus preguntas (p. ej. `C01_Sara` + `C01_P1`). Un hub, un final o la escena del ODS son escenas propias.

```markdown
| Nº | Escena (labels) | Conceptos | Preguntas | Personajes · fondo | Qué pasa (1 línea) | Estado |
|---|---|---|---|---|---|---|
| 1 | inicio | — | — | Iker, Sara, Miguel · bg laboratorio | El contador vende 300 de 200 | pendiente |
| 2 | c01_sara / c01_miguel + c01_p1, c01_p2 | c01 | 2 | Sara/Miguel · bg laboratorio | Condición de carrera y synchronized | pendiente |
```

Estados: `pendiente` → `propuesta` → `confirmada` → `implementada` (→ `revisar` si una escena posterior obliga a cambiarla).
Copia la tabla en `estado.md`. Enséñala al profesor y pide aprobación del **plan** antes de escribir ninguna escena.

## 2. Bucle por escena (Fase 7)

Para cada escena, en el orden del plan:

1. **Escribe la escena** en su sección de `06_guion.md`: indicaciones de imagen, diálogo y, si tiene preguntas, enunciado, opciones, feedback por opción, pista y explicación (formato del guion: ver la Fase 7 de SKILL.md).
2. **Preséntala de forma compacta** en el chat:
   - una línea de contexto («Escena 3 de 11 · c02 · 2 preguntas»);
   - el diálogo (si es largo, los momentos clave y el enlace al fichero);
   - las preguntas completas: es lo que más rigor necesita;
   - qué decisiones has tomado tú y conviene revisar (p. ej. un ejemplo nuevo que no está en el material).
3. **Pregunta** con la herramienta de opciones (o lista numerada si no hay):
   - «Confirmar escena» (recomendada);
   - «Confirmar todas las restantes»;
   - la opción libre «Otra» sirve para pedir cambios.
4. **Si confirma:** implementa la escena en `historia.rpy`, sustituyendo el esqueleto de sus labels. Ejecuta `scripts/revisar_rpy.py` (y el lint si hay SDK), marca la escena como `implementada` en `03_plan_escenas.md` y `estado.md` y pasa a la siguiente.
5. **Si pide cambios:** aplícalos, enseña solo lo que ha cambiado y vuelve a preguntar.
6. **Si elige «Confirmar todas las restantes»:** escribe e implementa el resto de escenas sin parar. Después entrega una tabla resumen (escena, preguntas, respuesta correcta abreviada) con los enlaces a `06_guion.md`, ejecuta las pruebas automáticas y ofrece revisar cualquier escena por su número. Las escenas generadas así quedan como `implementada (confirmación global)` para que se sepa que no se revisaron una a una.

## Reglas

- **No cambies en silencio una escena confirmada.** Si una escena posterior obliga a tocar otra anterior (un personaje, un dato, una variable), dilo, márcala como `revisar` y pide confirmación.
- **Conserva los acuerdos entre turnos y sesiones:** `estado.md` y `03_plan_escenas.md` deben bastar para retomar el trabajo.
- **Distingue lo que viene del material de lo que propones tú**, sobre todo en ejemplos, datos y cifras de la historia.
- **El juego debe poder ejecutarse siempre:** las escenas aún no implementadas conservan el esqueleto generado por `twee_a_renpy.py`, con sus saltos, así que se puede probar en cualquier momento.
- **Si el profesor pide ver una escena antes de confirmarla en el juego**, impleméntala en una copia temporal, lánzala con el SDK y deja que la juegue.
