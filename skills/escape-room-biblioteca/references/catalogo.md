# Plan de la biblioteca

Qué salas, personajes y objetos tendrá y en qué orden se producen. Aprobado el 21/12/2026. Lo que ya existe está en el `catalogo.yaml` de la biblioteca, en `escape-room-evaluable`; el estilo y las medidas, en [assets.md](assets.md).

## Idea principal: kits de sala en lugar de fondos sueltos

`novela-visual-evaluable` ofrece 51 fondos porque en una novela el fondo solo acompaña. En un escape room la sala es el tablero: hace falta que tenga cosas que tocar, abrir y llevarse. Por eso aquí la unidad es el **kit de sala**:

| Pieza | Cantidad por kit |
| --- | --- |
| Sala base, sin los objetos que se mueven | 1 |
| Zonas clicables ya definidas | 3 a 5 |
| Capas: objetos que aparecen o desaparecen | 2 |
| Vista cercana de un punto de interés, para un reto | 1 |
| Objetos de inventario propios del lugar | 3 |

Son 7 imágenes por kit. Cada kit sirve para cualquier asignatura: el reto lo pone el docente.

## Salas

### Fase 1: Vaso Doble

| Kit | Vista cercana | Capas | Objetos |
| --- | --- | --- | --- |
| `cafeteria` | Frontal de la máquina (cerrada y abierta) y panel técnico | Papelera, bandeja de vasos | Llave, ticket, vasos, nota |

Este kit es mayor que el resto porque el juego ya está diseñado.

### Fase 2: universidad y comunes

| Kit | Vista cercana | Ideas de objetos |
| --- | --- | --- |
| `laboratorio-informatica` | Puesto con monitor | Memoria USB, cable de red, tarjeta de acceso |
| `biblioteca` | Estantería | Libro marcado, ficha de préstamo, lupa |
| `aula-magistral` | Mesa del profesor | Mando del proyector, tiza, examen doblado |
| `despacho` | Escritorio con cajones | Agenda, sobre, sello |
| `laboratorio-quimica` | Mesa de trabajo | Matraz, guantes, etiqueta |
| `sala-servidores` | Armario abierto | Disco duro, linterna, destornillador |
| `cuarto-tecnico` (nuevo) | Cuadro eléctrico | Fusible, llave inglesa, plano |
| `archivo` (nuevo) | Archivador | Carpeta, microfilm, llave pequeña |

### Fase 3: ciudad, oficios y patrimonio

`salon-actos`, `residencia`, `taller-mecanico`, `invernadero`, `laboratorio-arqueologia`, `museo`, `comisaria`, `sala-juicio`, `consulta-medica`, `oficina`, `cocina-restaurante`, `plato-television`, `anden-estacion` y `almacen` (nuevo).

En total son 23 kits: 20 tienen equivalente en `novela-visual-evaluable` y 3 son nuevos, típicos del género.

### Qué queda fuera, y por qué

- **Exteriores abiertos** (parque, plaza, paseo marítimo, dolmen, castro…): cuesta justificar un encierro y tienen pocos objetos. Si un juego los necesita, sirven como imagen de introducción o de final.
- **Lugares casi iguales a otro ya elegido** (laboratorio de noche, sala de ensayo, sala de reuniones, cocina de casa…): se obtienen editando la luz o los muebles de un kit. **Por probar.**

En `museo` y `laboratorio-arqueologia`, el docente de la asignatura revisa el rigor antes de usarlos, como ya advierte `novela-visual-evaluable`.

## Personajes

En un escape room hablan menos que en una novela. Tienen tres funciones: dar la misión, dar pistas y cerrar la historia. Son diseños propios, no copias de los de `novela-visual-evaluable`.

| Id | Aspecto | Encaja como |
| --- | --- | --- |
| `encargada` | Mujer de unos 50, melena corta negra con mechón gris, gafas redondas, delantal verde | Responsable del lugar, encarga la misión |
| `conserje` | Hombre de unos 60, pelo blanco, bigote, mono azul marino | Conoce el edificio, da pistas |
| `profesora` | Mujer de unos 40, piel morena, pelo rizado recogido, americana granate | Docente, experta |
| `tecnico` | Hombre de unos 30, barba corta, polo gris | Informático, técnico, causante del fallo |
| `investigadora` | Mujer de unos 35, pelo negro liso en un moño, bata blanca | Ciencia, salud, laboratorio |
| `vigilante` | Hombre de unos 45, cabeza rapada, jersey azul oscuro | Seguridad, obstáculo o aliado |
| `alumna` | Mujer de 20 a 22, pañuelo azul claro en la cabeza, rebeca crema | Compañera |
| `alumno` | Hombre de 20 a 22, pelo rubio corto, sudadera naranja | Compañero |

- **Fases:** `encargada` en la 1; `conserje`, `profesora`, `tecnico`, `alumna` y `alumno` en la 2; `investigadora` y `vigilante` en la 3.
- **Expresiones:** `neutra`, `contenta`, `preocupada` y `pensativa`, con la concordancia que toque en cada nombre.
- **Ropa de oficios:** `novela-visual-evaluable` tiene 35 combinaciones de personaje y pose. Aquí se probaría a cambiar solo la ropa editando la cara neutra, como con las expresiones. Si funciona, cada personaje podría tener varios oficios sin rehacerlo. **Por probar** en la fase 2.

## Objetos comunes

Quince que valen para casi cualquier juego: llave, nota, ticket, carta, tarjeta de acceso, candado, linterna, lupa, memoria USB, teléfono, libro, plano, caja, reloj y destornillador.

Los que llevan texto (nota, ticket, carta, plano) incluyen también su primer plano en blanco.

## Recuento

| Fase | Contenido | Imágenes finales aproximadas |
| --- | --- | --- |
| 1 | Kit de la cafetería, `encargada` y dos primeros planos | 16 |
| 2 | 8 kits, 5 personajes y objetos comunes | 90 |
| 3 | 14 kits y 2 personajes | 105 |

Cada fase se puede usar sin esperar a la siguiente. Entre una y otra se revisa el método, y la lista de la fase 3 se decide con lo que pidan los docentes.
