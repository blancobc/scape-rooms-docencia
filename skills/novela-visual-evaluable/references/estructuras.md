# Estructuras narrativas con cobertura total

Objetivo: el alumno tiene agencia real (elige orden, compañía, enfoque, tono), pero **todos los caminos que llegan al final pasan por todos los conceptos clave**. Las decisiones cambian la experiencia, no el contenido evaluado.

## Patrón 1 — Hub con puerta (recomendado para evaluación inicial y repaso)

Un lugar central (la cafetería, el piso, el campus) desde el que se accede a zonas; cada zona trabaja un concepto. La salida hacia el final (la "puerta") solo se abre cuando se han completado todas.

```mermaid
graph LR
  I[Inicio] --> H{Hub}
  H --> Z1[Zona c01] --> H
  H --> Z2[Zona c02] --> H
  H --> Z3[Zona c03] --> H
  H -->|todas completadas| P[Puerta] --> F[Final]
```

- El alumno elige el orden → sensación de libertad.
- Si hay prerrequisitos (c02 necesita c01), bloquea la zona hasta completar el prerrequisito y dilo en la historia ("Lucía no te deja entrar al laboratorio sin el carné de seguridad").
- En Twine: el hub muestra los enlaces a zonas no visitadas y la puerta va condicionada. Etiqueta `hub` en el hub, `gate` y `req:c0X` en la puerta.

## Patrón 2 — Ramificada con reconvergencia (rombo / "diamante")

La historia avanza por capítulos; en cada uno el alumno elige entre dos o tres caminos que tratan **el mismo concepto desde ángulos distintos** (p. ej. con un personaje u otro, de forma teórica o práctica) y luego se reúnen.

```mermaid
graph LR
  I[Inicio] --> A1[c01 con Marta] & B1[c01 con Dani]
  A1 --> R1[Reencuentro] 
  B1 --> R1
  R1 --> A2[c02 en el laboratorio] & B2[c02 en la cafetería]
  A2 --> R2[Reencuentro] 
  B2 --> R2
  R2 --> F[Final]
```

- Cada rama del rombo debe etiquetarse con el mismo concepto `c:c01` y contener preguntas de ese concepto.
- Ideal para adquisición: la narrativa guía el orden lógico del temario.

## Patrón 3 — Collar de perlas (lineal con desvíos opcionales)

Secuencia obligatoria de escenas-concepto; entre ellas hay desvíos opcionales (curiosidades, ampliación, humor, el ODS) que vuelven a la línea principal.

```mermaid
graph LR
  I --> C1[c01] --> C2[c02] --> C3[c03] --> F
  C1 -.-> X1[Curiosidad] -.-> C2
  C2 -.-> X2[Ampliación] -.-> C3
```

- Lo más sencillo de producir; útil para lecciones con mucha dependencia entre conceptos.
- Los desvíos opcionales no llevan etiqueta `c:` de concepto clave (pueden llevar `extra`).

## Patrones combinados

Frecuente y recomendable: collar de perlas para la introducción → hub para el núcleo → rombo para el clímax/ODS → final.

## Finales

- Un único final "de contenido" (todos han trabajado todo) con **variantes de tono** según las decisiones narrativas (a quién ayudaste, qué opinas sobre el ODS…). Las variantes pueden ser pasajes distintos etiquetados `final`.
- Nunca un "final malo" por fallar preguntas que deje fuera conceptos. Si se quiere consecuencia, que sea narrativa (el plan sale regular, un personaje bromea) y siempre tras haber recorrido todo.
- Pantalla de resultados por concepto tras el final.

## Reglas que comprueba `validar_twee.py`

1. Todos los pasajes son alcanzables desde el inicio.
2. Ningún pasaje (excepto los `final`) es un callejón sin salida.
3. Existe al menos un final alcanzable.
4. **Para cada concepto clave, no existe ningún camino del inicio a un final que lo evite** (teniendo en cuenta que las puertas `gate` con `req:c0X` no se pueden cruzar sin haber visto c0X).
5. Cada concepto tiene al menos una pregunta (pasaje etiquetado `pregunta` y `c:c0X`).
