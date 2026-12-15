# Temáticas y ODS

## Qué funciona con alumnado de 18-24 años

Situaciones cotidianas con un problema concreto que el concepto ayuda a resolver: vida en la facultad, piso compartido, ocio y deporte, ciudad y barrio, medio ambiente, salud, trabajo y prácticas, tecnología cotidiana, viajes, familia y pueblo, cultura y actualidad.

## Cómo elegir las 3 propuestas (sorteo)

Si las ideas salen solo de la cabeza, las propuestas se parecen mucho de un proyecto a otro. Para variarlas:

1. Decide el área o áreas de la asignatura: `ing` (ingenierías, física, química), `inf` (informática, datos), `mat` (matemáticas, estadística), `eco` (economía, empresa, derecho), `sal` (salud), `bio` (biología, ambientales, geología), `hum` (educación, humanidades, ciencias sociales).
2. Ejecuta `python scripts/sortear_tematicas.py --area <áreas>`. Saca 10 situaciones al azar de `references/banco_tematicas.md` (más de 100). Las del área de la asignatura pesan más, pero también salen otras. **No leas el banco entero**: basta con la salida del script.
3. De esas 10, elige las 3 que mejor expliquen los conceptos (criterios de abajo), **de 3 categorías distintas**. Adapta cada una a la materia: el sorteo da el escenario, la trama la construyes tú.
4. Si ninguna encaja de forma natural con algún concepto clave, vuelve a ejecutar el script (como mucho 2 veces más) antes de inventar fuera del banco.
5. Si la temática necesita actualidad, busca en la web noticias de los últimos meses y evita temas que dividan políticamente al aula o que sean dolorosos (tragedias recientes, conflictos armados).

No muestres el sorteo al profesor, solo las 3 propuestas y la opción libre. Si el profesor pide otras propuestas, vuelve a sortear.

**Evita el ejemplo de manual de la materia**, porque es el que sale siempre. Por ejemplo: venta de entradas o cuenta bancaria para concurrencia, lanzar dados o monedas para probabilidad, la tienda en línea para bases de datos, la factura de la luz para energía. Úsalo solo si el profesor lo pide.

La temática no tiene que adaptarse a los fondos de la biblioteca de imágenes: los fondos se eligen en la Fase 4.

## Qué evitar (y por qué)

- **Súper-futurista, ciencia ficción espacial, post-apocalíptico, distópico, zombis**: obligan a explicar un mundo nuevo y roban atención al concepto.
- **Tramas complejas** con muchos personajes, giros o misterios largos: carga cognitiva extra.
- **Fantasía épica o mitología** salvo que sea el propio contenido de la asignatura.
- **Humor a costa de colectivos**, estereotipos de género, origen o físico; el profesor como villano ridiculizado.
- **Drama intenso** (muerte, enfermedad grave, acoso) salvo que sea el contenido y el profesor lo pida.

## Cómo comprobar que la temática "explica" el concepto

Responde para cada propuesta:
1. ¿Qué problema de la historia no se puede resolver sin el concepto? (si la respuesta es "ninguno", descártala).
2. ¿Se pueden ambientar *todos* los conceptos clave en esa situación sin forzar?
3. ¿El alumno se reconoce en la situación en menos de 10 segundos?
4. ¿Dónde aparece el ODS dentro de la trama (no como discurso final)?

## Ficha de propuesta (formato para presentar al profesor)

```
### Opción A — «Título gancho»
Premisa: 2-3 frases.
Por qué encaja: qué conceptos resuelve la situación y cómo.
ODS: nº y nombre — cómo aparece en la trama.
Personajes: 2-4, una línea cada uno.
Tono: p. ej. comedia de situación / misterio ligero / reto contrarreloj.
```

## Los 17 ODS (Agenda 2030)

1. Fin de la pobreza
2. Hambre cero
3. Salud y bienestar
4. Educación de calidad
5. Igualdad de género
6. Agua limpia y saneamiento
7. Energía asequible y no contaminante
8. Trabajo decente y crecimiento económico
9. Industria, innovación e infraestructura
10. Reducción de las desigualdades
11. Ciudades y comunidades sostenibles
12. Producción y consumo responsables
13. Acción por el clima
14. Vida submarina
15. Vida de ecosistemas terrestres
16. Paz, justicia e instituciones sólidas
17. Alianzas para lograr los objetivos

Vínculos fáciles por área (orientativos):
- Ingenierías/física/química: 6, 7, 9, 11, 12, 13.
- Informática/datos: 4, 9, 10, 16 (privacidad, accesibilidad, brecha digital, consumo energético de centros de datos → 7, 13).
- Economía/empresa/derecho: 1, 5, 8, 10, 12, 16.
- Ciencias de la salud: 2, 3, 5, 6.
- Biología/ciencias ambientales: 13, 14, 15.
- Educación/humanidades: 4, 5, 10, 16, 17.

## Ejemplos de propuestas bien hechas

Sirven para ver el nivel de detalle y cómo la situación *necesita* el concepto. **No las copies como propuestas**: las tuyas salen del sorteo.

- *Termodinámica* — «La caldera de enero»: la caldera del piso falla en plena ola de frío y el casero no responde; para decidir entre repararla o cambiarla por una bomba de calor necesitan entender calor, rendimiento y ciclos. ODS 7 y 13.
- *Estadística* — «El equipo que no gana»: el equipo de fútbol sala de la facultad pierde todos los partidos y una jugadora sospecha que la rotación del entrenador no es la causa; lo comprueban con contrastes de hipótesis. ODS 3 (deporte y salud).
