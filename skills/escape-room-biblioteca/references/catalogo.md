# Plan de la biblioteca

Qué salas, personajes y objetos tendrá y en qué orden se producen. Aprobado el 21/12/2026. Lo que ya existe está en el `catalogo.yaml` de la biblioteca, en `escape-room-evaluable`; el estilo y las medidas, en [assets.md](assets.md).

## Idea principal: kits de sala en lugar de fondos sueltos

`novela-visual-evaluable` ofrece 51 fondos porque en una novela el fondo solo acompaña. En un escape room la sala es el tablero: hace falta que tenga cosas que tocar, abrir y llevarse. Por eso aquí la unidad es el **kit de sala**:

| Pieza | Cantidad por kit |
| --- | --- |
| Sala base, sin el objeto que se mueve | 1 |
| Vista cercana de un punto de interés, para un reto | 1 |
| Capa de la sala: un objeto grande, lejos del punto de interés | 1 |
| Capa de la vista cercana: lo que el jugador se lleva | 1 |
| Zonas clicables ya definidas, en la sala y también en la vista | 3 a 5 en cada una |
| Objetos de inventario propios del lugar | 1 a 3 |

Son unas 6 imágenes por kit. Los demás objetos salen de los comunes. Cada kit sirve para cualquier asignatura: el reto lo pone el docente.

## Salas

### Fase 1: Vaso Doble

| Kit | Vista cercana | Capas | Objetos |
| --- | --- | --- | --- |
| `cafeteria` | Frontal de la máquina (cerrada y abierta) y panel técnico | Papelera, bandeja de vasos | Llave, ticket, vasos, nota |

Este kit es mayor que el resto porque el juego ya está diseñado.

### Fase 2: universidad y comunes

| Kit | Vista cercana | Objetos propios | Objetos comunes que usa |
| --- | --- | --- | --- |
| `laboratorio-informatica` | Puesto con monitor | Cable de red | Memoria USB, tarjeta de acceso |
| `biblioteca` | Estantería | Ficha de préstamo | Libro, lupa |
| `aula-magistral` | Mesa del profesor | Mando del proyector, tizas, examen | |
| `despacho` | Cajón del escritorio | Agenda, sello | Carta |
| `laboratorio-quimica` | Mesa de trabajo | Matraz, guantes, frasco | |
| `sala-servidores` | Armario abierto | Disco duro | Linterna, destornillador |
| `cuarto-tecnico` (nuevo) | Cuadro eléctrico | Fusible, llave inglesa | Plano |
| `archivo` (nuevo) | Cajón del archivador | Carpeta, microfilm, llave pequeña | |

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
| `alumna` | Mujer de 20 a 22, pañuelo azul claro en la cabeza, rebeca crema | Compañera |
| `alumno` | Hombre de 20 a 22, pelo rubio corto, sudadera naranja | Compañero |

- **Fases:** `encargada` en la 1; `conserje`, `profesora`, `tecnico`, `alumna` y `alumno` en la 2. Son los seis definitivos: `investigadora` y `vigilante`, previstos al principio, se resuelven con ropa.
- **Expresiones:** `neutra`, `contenta`, `preocupada` y `pensativa`, con la concordancia que toque en cada nombre.
- **Ropa de oficios:** funciona. En la fase 2 se probaron una bata, un mono y un uniforme sanitario, y los tres pasaron sin costura y con la misma cabeza. Se produce en la fase 3; el método está en [produccion.md](produccion.md), «Zonas de cada personaje». **Por probar:** combinar cabeza y cuerpo sin ComfyUI, para que cada ropa necesite una sola edición en lugar de cuatro.

## Objetos comunes

Quince que valen para casi cualquier juego: llave, nota, ticket, carta, tarjeta de acceso, candado, linterna, lupa, memoria USB, teléfono, libro, plano, caja, reloj y destornillador.

Los que se leen tienen además un primer plano en blanco, y algunos valen para varios objetos:

| Primer plano | Vale para |
| --- | --- |
| `ticket-blanco` | Ticket |
| `nota-blanca` | Nota |
| `carta-blanca` | Carta |
| `plano-blanco` | Plano; el dibujo lo hace Ren'Py |
| `folio-blanco` | Examen, documentos de la carpeta e informes |
| `ficha-blanca` | Ficha de préstamo y etiquetas |
| `libro-abierto` | Libro y agenda, con dos páginas |

## Recuento

| Fase | Contenido | Imágenes finales |
| --- | --- | --- |
| 1 | Kit de la cafetería, `encargada` y dos primeros planos | 16 |
| 2 | 8 kits, 5 personajes, objetos comunes y 5 primeros planos | 85 |
| 3 | 14 kits y ropa de oficios | Unas 84 de los kits, más la ropa que se decida |

Cada fase se puede usar sin esperar a la siguiente. Entre una y otra se revisa el método, y la lista de la fase 3 se decide con lo que pidan los docentes.
