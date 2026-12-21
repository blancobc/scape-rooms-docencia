# Guía de assets

Cómo son las imágenes de los juegos de modo escape y qué deben cumplir. El formato con el que se registran está en `../../escape-room-evaluable/references/biblioteca.md`. Lo marcado como **por probar** aún no se ha comprobado con el modelo; el resto sale de las pruebas del 21/12/2026 o del código del piloto.

## 1. Estilo

- **Trazo:** contorno oscuro, limpio y continuo; más grueso en objetos y personajes que en las salas.
- **Sombreado:** *cel shading*, con dos o tres tonos por color. Sin degradados suaves ni texturas realistas.
- **Luz:** de día y suave en las salas; neutra y sin sombra proyectada en objetos y personajes.
- **Color:** algo apagado en paredes, suelo y muebles; más vivo en los objetos con los que se juega.
- **Texto:** ninguno. El modelo inventa letras.

| Uso | Colores de referencia |
|---|---|
| Interfaz del juego | `#103c3b`, `#a6ead5`, `#fff6e5`, resaltado `#ffcd9a` |
| Contornos | `#262429` |
| Paredes y luz | `#f3f8f0`, `#dcddd3` |
| Madera | `#b77c5b`, `#d9a278` |
| Verdes de la cafetería | `#375045` máquina, `#4f6550` delantal |
| Acentos | `#dfb869` mostaza, `#d0a859` dorado |

Una pista nunca depende solo del color, para no dejar fuera a quien no lo distingue.

### Cómo escribir las peticiones

El modelo entiende frases normales en inglés. En la lista solo se escribe el **contenido**; `scripts/comun.py` añade el cierre de estilo de cada tipo.

- **Salas:** un objeto por frase, con su posición y separado de los muebles. En la prueba, una mochila sobre una silla se mezcló con ella en tres de cuatro.
- **Expresiones:** describe la emoción, no la mueca, y con intensidad suave. «Smiles warmly and happy» funcionó; «eyes slightly narrowed» dio una sonrisa inquietante. «Worried, with raised inner eyebrows and a slightly open mouth» dio cara de susto y arrugas; «a little worried and concerned, with a gentle frown, mouth closed» salió bien. Para pensativa, «calm and thoughtful, as if considering an idea, glancing up to one side, with a faint closed-mouth smile» (sin eso, parecía triste).
- **Personajes:** rasgos de edad explícitos y sin accesorios pequeños. Un lápiz tras la oreja no salió bien ninguna vez. «Light wrinkles» salió como gotas de sudor; «a few fine smile lines at the corners of the eyes, smooth matte skin» quedó limpio.
- **Ediciones:** un solo cambio cada vez, y decir qué se conserva.
- **Ediciones: describe el resultado, no la acción.** «Open the shutter» solo encendió la pantalla; «a deep, empty, open round hole, no slats» salió bien en las cuatro.
- **Partes parecidas:** nombra la forma y di qué no cambia. «A shutter with horizontal slats» acabó en la pantalla rectangular; «a round lid that fills the whole circle; the screen stays plain black glass» acertó.
- **Posiciones relativas:** «the chair on the right side of the table» borró otra mesa en cuatro de cuatro. Señala por lo que hay alrededor y, si aun así falla, aprovecha un candidato que borre de más pegando solo una zona (`elegir.py --zona`).
- **Colores que se contagian:** al pedir una pantalla verde, también se tiñeron las ventanas. Dilo en `conservar` («same white daylight in the windows») y pega solo la zona del objeto.
- **Vistas cercanas:** pedirlas «de frente» hace que el modelo invente la máquina y el fondo. Mejor partir de un recorte de la sala ([produccion.md](produccion.md), «Si algo sale mal»).
- **Detalles pequeños en una sala:** en la sala entera, el modelo no añadió tres vasos de color a la bandeja en ocho intentos, o los puso en lugar de los blancos. Sobre un recorte ampliado salió a la primera. Para un retoque pequeño, retoca un recorte (`elegir.py --recortar` y `--pegar`).
- **Iconos de papel:** un papel en blanco es, a 52 px, un rectángulo sin rasgos. Para el icono, unas franjas grises de impresión (sin letras) lo hacen reconocible; el primer plano para leer sigue en blanco.
- **Palabras con doble sentido:** evítalas. «Bow» es la cabeza de una llave, pero también un lazo.

## 2. Especificación

El juego trabaja a 1280 × 720. Las salas miden 1536 × 864, 1,2 veces más: las coordenadas se convierten dividiendo entre 1,2.

| Tipo | Se genera a | Archivo final, en la biblioteca | Se ve en el juego a |
|---|---|---|---|
| `sala` | 1536 × 864 | `salas/sala-<id>.webp`, opaca, igual tamaño | 1280 × 720 |
| `capa` | Sale de su sala | `salas/capa-<id>.webp`, transparente | Tamaño ÷ 1,2, en su posición |
| `objeto` | 1024 × 1024 | `objetos/objeto-<id>.webp`, transparente, 512 × 512 | 52 px y 300 px |
| `detalle` | 1024 × 1024 | `objetos/detalle-<id>.webp`, transparente, hasta 900 px de alto | Hasta 600 px de alto |
| `personaje` | 832 × 1216 | `personajes/<id>.webp`, transparente, igual tamaño | Dentro de 660 × 610 |

Identificadores en minúsculas, sin tildes ni espacios y con guiones. Un personaje se nombra `<personaje>-<expresion>`. Formato final: WebP con calidad 90.

### Salas y zonas

- **De 3 a 6 zonas**, cada una sobre un objeto reconocible, sin solaparse.
- **Mínimo 70 × 70 px**, mejor 100 × 100: la marca que late mide 72.
- **y < 64:** lo tapan el inventario y el reloj.
- **y > 640:** la ayuda aparece en el centro y el botón de volver, a la izquierda. Nada pequeño ahí.
- **A la izquierda** aparece el personaje en los diálogos. Puede tapar objetos, porque entonces no se explora.

### Capas

Una capa es un objeto que aparece o desaparece. Se recorta de la propia sala, y por eso encaja en luz, tamaño y posición. La sala final va **sin** esos objetos. Dos objetos que se tocan forman una sola capa.

### Objetos

En diagonal, gruesos, sin sombra y ocupando casi todo el cuadro. Si no se reconoce a 52 px sobre `#103c3b`, se descarta. Un conjunto (como los tres vasos) se compone como un único bloque; con `colocacion` se cambia la diagonal por otra postura.

### Primeros planos

Para lo que hay que leer: ticket, nota, carta, plano. La imagen es el soporte en blanco y Ren'Py escribe encima, así el contenido docente se corrige o traduce sin regenerar nada. Comprobado en la fase 1: los ocho candidatos de ticket y nota salieron sin letras ni líneas.

### Personajes

Adultos, de cintura para arriba y con la misma postura en todas las expresiones. La cara `neutra` es la referencia. Mínimo: neutra, contenta, preocupada y pensativa.

### Lo que no se genera con IA

Diagramas, editor, candados con números, reloj, botones, la marca de zona y todo lo que lleve texto exacto.

## 3. Fondos para recortar

Personajes, objetos y detalles se piden sobre un **color plano**, que permite recortar también los huecos interiores sin borrar dientes, ojos o papel blanco. Por defecto, `fondo: magenta`. Usa `verde` si la imagen lleva rosa o morado, y `blanco` como último recurso.

Comprobado en la fase 1 (21/12/2026): con FLUX.2 klein, el magenta sale bastante plano y no tiñe los contornos. El fallo es otro: a veces dibuja una sombra bajo el objeto aunque se pida sin ella, y al recortar queda un borde morado (5 de 16 candidatos). Descarta esos candidatos y mira siempre el recorte, porque `preparar.py` no avisa en todos los casos.

En las ediciones de personajes el tono del magenta varía un poco. No importa, porque el fondo se recorta después.

## 4. Controles

| Control | Criterio | Quién |
|---|---|---|
| Nombre, tamaño, transparencia, zonas y registro | Lo anterior | `validar.py` |
| Desplazamiento al editar | Menos de 1 px | `elegir.py` |
| Cambio fuera de la zona editada | Hasta un 2 % de píxeles con diferencia mayor de 25 | `elegir.py` |
| Lectura a 52 px | Se reconoce sin ayuda | Persona |
| Continuidad y defectos | Sin letras falsas, piezas de más ni detalles que cambien | Persona |
| Montaje | Sala, personaje y objeto parecen del mismo dibujante | Persona |
