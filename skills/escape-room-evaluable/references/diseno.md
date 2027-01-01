# Diseño del juego

De los conceptos al mapa. El formato de los archivos está en [renpy.md](renpy.md) y el de los retos, en [retos.md](retos.md).

## 1. Conceptos

Uno por reto, con identificador `c01`, `c02`… Preséntalos así:

| Id | Concepto | El alumno debe saber… | En los apuntes | Error frecuente |
|---|---|---|---|---|
| c01 | Variables estadísticas | Clasificar una variable por su tipo | págs. 3-6 | Tomar un recuento por una medida |

- **«Debe saber…» describe algo que se hace** y se puede comprobar: calcular, clasificar, ordenar, corregir, localizar. «Entender» o «conocer» no sirven.
- **El error frecuente es lo más valioso:** de ahí salen los errores previstos y las explicaciones. Marca los que propones tú y pide al docente que los confirme.
- **Cuántos:** los del apartado 5, según la duración. Si el tema da para más, pregunta cuáles son los importantes.
- **Deja fuera** lo que sea de criterio y no tenga una respuesta correcta. Di qué queda fuera y por qué.

## 2. Historia

Una situación cotidiana con un problema urgente, que el alumno reconozca en segundos.

- **La situación necesita los conceptos.** Si se puede resolver sin ellos, descártala. Lo mejor es una idea que recorra todo el juego: en *Signatura perdida*, un puntero es como la signatura de un libro, que no es el libro sino dónde está.
- **El plazo tiene un motivo:** un cierre, una entrega, un programa que arranca. Que la hora de la historia coincida con el reloj.
- **El final cambia** si se acaba el tiempo, pero nunca castiga a quien termina en la prórroga.
- **Dos o tres personajes,** y uno da las pistas.
- **Tono:** humor ligero y diálogos cortos. Evita la ciencia ficción, las tramas con muchos giros, el drama y las bromas a costa de colectivos.
- **Huye del ejemplo de manual** de la materia. Las tres propuestas tienen que ser distintas entre sí.

Ficha de cada propuesta: título, premisa en dos o tres frases, por qué necesita los conceptos, salas, personajes, por qué hay prisa y decisión del ODS.

## 3. La decisión del ODS

Va después del último reto. No se corrige: queda registrada.

- **Es del ámbito del grado.** Una situación que alguien de esa profesión podría encontrarse, relacionada con el tema del juego. No tiene que tratar del concepto: basta con que trate de lo que se ha hecho en el juego y de lo que hace esa profesión con ello. El lugar donde ocurre la historia no basta: en un juego de programación ambientado en una biblioteca se decide sobre el programa, no sobre los libros.
- **La relación con el ODS se ve en la pregunta.** El juego escribe debajo su número y su nombre. Si hay que explicar la relación, busca otra decisión.
- **Tres opciones defendibles,** cada una con una ventaja y un coste reales. Si una es claramente mejor, no es una decisión.
- **Con datos para compararlas:** una tabla de tres o cuatro filas, como coste, plazo, quién sale beneficiado y riesgo. Los datos inventados tienen que ser verosímiles; dile al docente que lo son.
- **La consecuencia de cada opción** se cuenta sin decir que era la buena o la mala.

## 4. Salas disponibles

Elige las salas al proponer la historia, porque limitan lo que se puede contar. **Mira antes las láminas:** [1](laminas/salas-1.jpg) (cafetería y despacho), [2](laminas/salas-2.jpg) (informática, servidores y biblioteca), [3](laminas/salas-3.jpg) (aula, química y cuarto técnico), [4](laminas/salas-4.jpg) (archivo, oficina y almacén), [5](laminas/salas-5.jpg) (consulta, comisaría y sala de juicio), [6](laminas/salas-6.jpg) (salón de actos, residencia y taller), [7](laminas/salas-7.jpg) (cocina, invernadero y plató) y [8](laminas/salas-8.jpg) (andén, arqueología y museo). Se ven con sus capas puestas y el nombre de cada zona. Cada una tiene una vista cercana. Entre paréntesis, los identificadores de las zonas; la **capa** es lo que se puede quitar o hacer aparecer.

| Sala | Zonas | Capa | Vista cercana, zonas y capa | Cerraduras que encajan |
|---|---|---|---|---|
| `biblioteca` | `estanteria`, `mesa`, `corcho`, `fichero`, `carrito` | `carrito-libros` | `biblioteca-estanteria`: `libros`, `caja`, `libros-balda`, `libro-rojo` · `libro-estanteria` | Código en `fichero`, que tiene cajones para numerar. Llave en `caja`, con ojo de cerradura |
| `archivo` | `estantes`, `lector`, `puerta`, `archivadores`, `cajas` | `cajas-archivo` | `archivo-cajon`: `carpetas`, `carpeta`, `carpetas-derecha`, `tirador`, `cerradura` · `carpeta-cajon` | Llave en `cerradura`. `puerta` sirve de paso |
| `despacho` | `estanteria`, `cuadro`, `globo`, `escritorio` | `cuadro` | `despacho-cajon`: `agenda`, `sobres`, `sello`, `tinta` · `agenda-cajon` | Código en `cuadro`: al quitarlo aparece una caja fuerte |
| `laboratorio-informatica` | `ordenadores`, `pizarra`, `taquilla`, `puesto`, `mochila` | `mochila` | `laboratorio-informatica-puesto`: `pantalla`, `teclado`, `torre`, `usb` · `usb-puesto` | Llave en `taquilla`. Colocar `memoria-usb` en `usb` |
| `sala-servidores` | `armarios`, `puerta`, `consola`, `armario`, `herramientas` | `caja-herramientas` | `sala-servidores-armario`: `pantalla`, `conexiones`, `bandejas`, `disco` · `disco-armario` | Colocar `disco-duro` en `disco`. Llave en `puerta` |
| `laboratorio-quimica` | `campana`, `armario`, `extintor`, `mesa`, `bidon` | `bidon-residuos` | `laboratorio-quimica-mesa`: `gradilla`, `matraz`, `balanza` · `matraz-mesa` | Colocar `matraz` en `matraz`. Llave en `armario`, aunque la cerradura no se ve: dilo en el texto |
| `aula-magistral` | `puerta`, `atril`, `pizarra`, `mesa`, `maletin` | `maletin` | `aula-magistral-mesa`: `pizarra`, `tizas`, `mando`, `papeles` · `mando-mesa` | Código o llave en `maletin`, que tiene cierres. Llave en `puerta` |
| `cuarto-tecnico` | `estante`, `valvula`, `puerta`, `cuadro-electrico`, `caja` | `caja-carton` | `cuarto-tecnico-cuadro`: `interruptores`, `pantalla`, `cables`, `fusible` · `fusible-cuadro` | Llave en `cuadro-electrico`. Colocar `fusible` en `fusible` |
| `cafeteria` | `maquina`, `bandeja`, `mostrador`, `mesas`, `papelera` | `papelera`, `vasos-prueba` | `maquina-cerrada` y `maquina-abierta`: `pantalla`, `compuerta`, `cerradura`, `rejilla`. `panel-tecnico`: `editor`, `banco`, `candado` | Llave en `cerradura`. Código en `candado` |
| `oficina` | `puestos`, `planta`, `ventana`, `archivador`, `fotocopiadora` | `planta` | `oficina-fotocopiadora`: `pantalla`, `toner`, `bandeja` · `toner-fotocopiadora` | Código en `fotocopiadora`, que tiene pantalla. Colocar `toner` en `toner` |
| `almacen` | `estanterias`, `transpaleta`, `porton`, `mesa`, `embalaje` | `transpaleta` | `almacen-caja`: `paquetes`, `lector`, `tubo` · `lector-caja` | Colocar `lector-codigos` en `lector`. `porton` sirve de paso |
| `consulta-medica` | `camilla`, `biombo`, `ventana`, `botiquin`, `escritorio` | `biombo` | `consulta-medica-botiquin`: `vendas`, `cajas`, `pastillas`, `tensiometro` · `pastillas-botiquin` | Llave en `botiquin`, aunque la cerradura no se ve: dilo en el texto. Colocar `bote-pastillas` en `pastillas` |
| `comisaria` | `taquillas`, `pizarra`, `mapa`, `puerta`, `escritorio` | `pizarra-ruedas` | `comisaria-taquilla`: `carpetas`, `caja`, `bolsa`, `camara` · `bolsa-taquilla` | Llave en `caja`, que tiene cierre, o en `taquillas`. `puerta` sirve de paso |
| `sala-juicio` | `banquillo`, `toga`, `puerta`, `testigo`, `estrado` | `perchero-toga` | `sala-juicio-estrado`: `expedientes`, `mazo`, `codigo` · `mazo-estrado` | Colocar `mazo` en `mazo`. `puerta` sirve de paso |
| `salon-actos` | `telon`, `altavoz`, `pantalla`, `puerta`, `atril` | `altavoz` | `salon-actos-atril`: `panel`, `papeles`, `microfono`, `botella` · `microfono-atril` | Código en `panel`, que tiene pantalla y mandos. Colocar `microfono` en `microfono` |
| `residencia` | `cama`, `ventana`, `guitarra`, `armario`, `mesa` | `guitarra` | `residencia-mesa`: `auriculares`, `portatil`, `lampara` · `auriculares-mesa` | Código en `portatil`, como contraseña. Llave en `armario`, aunque la cerradura no se ve |
| `taller-mecanico` | `coche`, `neumaticos`, `porton`, `panel`, `carro` | `neumaticos` | `taller-mecanico-carro`: `llaves`, `bujia`, `medidor`, `aceite` · `bujia-carro` | Colocar `bujia` en `bujia`. `porton` sirve de paso |
| `cocina-restaurante` | `fogones`, `estante`, `saco`, `puerta`, `frigorifico` | `saco-harina` | `cocina-restaurante-frigorifico`: `verduras`, `leche`, `tarro`, `recipientes` · `tarro-frigorifico` | Colocar `tarro-especias` en `tarro`. `puerta` sirve de paso |
| `invernadero` | `plantas`, `carretilla`, `puerta`, `riego`, `mesa` | `carretilla` | `invernadero-mesa`: `semillero`, `tijeras`, `macetas` · `tijeras-mesa` | Código en `riego`, que tiene pantalla. Llave en `puerta` |
| `plato-television` | `mesa-presentador`, `foco`, `pantallas`, `camara`, `control` | `foco` | `plato-television-control`: `monitor`, `claqueta`, `mezclador` · `claqueta-control` | Código en `mezclador`, que tiene ocho botones. Colocar `claqueta` en `claqueta` |
| `anden-estacion` | `tren`, `equipajes`, `panel`, `banco`, `consigna` | `carro-equipajes` | `anden-estacion-consigna`: `maleta`, `paraguas`, `pantalla`, `teclado` · `maleta-consigna` | Código en `teclado`, con nueve teclas en blanco. Colocar `maleta` en `maleta` |
| `laboratorio-arqueologia` | `estantes`, `criba`, `fregadero`, `corcho`, `mesa` | `criba` | `laboratorio-arqueologia-mesa`: `bandeja`, `hacha`, `lampara` · `hacha-mesa` | Colocar `hacha-pulimentada` en `hacha`. Código en `estantes`, con cajas cerradas para numerar |
| `museo` | `panel`, `puerta`, `cordon`, `pedestal`, `vitrina` | `cordon` | `museo-vitrina`: `vasija`, `cartela`, `puntas` · `vasija-vitrina` | `puerta` sirve de paso, tras retirar `cordon`. Colocar `vasija` en `vasija` |

- **Una cerradura encaja con lo que se ve:** un ojo de cerradura se abre con llave, no con código.
- **No inventes objetos que no están en la imagen.** Un detalle pequeño de algo que sí está, como un puerto USB en el atril, se puede contar en el texto.
- **`cafeteria` solo sirve para historias sobre su máquina de devolución de vasos:** sus tres vistas cercanas son de ella.
- **`laboratorio-arqueologia` y `museo` están pendientes de que los revise un docente de Prehistoria.** Si el juego es de esa materia, avisa al docente y que mire las piezas antes de usarlas.
- **El mazo de `sala-juicio` es propio de los tribunales anglosajones.** Si el juego es de Derecho, avisa al docente antes de usarlo.
- **Una zona de una capa quitada se queda vacía:** adapta su texto con `despues` o con una variante.
- **Personajes** ([lámina](laminas/personajes.jpg)), cada uno con cara neutra, contenta, preocupada y pensativa. El nombre y el carácter son libres, pero tienen que cuadrar con el aspecto:
  - `encargada`: mujer de mediana edad, con gafas y delantal verde;
  - `tecnico`: hombre joven con barba y polo gris;
  - `profesora`: mujer negra, con moño y chaqueta granate;
  - `conserje`: hombre mayor, con bigote blanco y mono azul;
  - `alumna`: chica con hiyab azul y rebeca clara;
  - `alumno`: chico rubio con sudadera naranja.
- **Ropa de oficios** ([lámina](laminas/ropa.jpg)), con las mismas cuatro caras. En `juego.yaml` se pide con `imagen`, como `imagen: tecnico-mono`:
  - `tecnico-mono`: mono azul, para taller o almacén;
  - `tecnico-vigilante`: camisa celeste, corbata y hombreras, para museo, comisaría o estación;
  - `profesora-sanitaria`: uniforme sanitario verde azulado;
  - `profesora-investigadora`: bata blanca de laboratorio;
  - `profesora-toga`: toga negra, para la sala de juicio;
  - `encargada-cocinera`: chaqueta blanca de cocina;
  - `alumna-campo`: chaleco verde de campo, para arqueología o invernadero.
- **No uses en el mismo juego dos ropas de la misma persona como si fueran dos personajes:** tienen la misma cara.
- **Objetos de inventario:** `agenda`, `archivador-anillas`, `audioguia`, `auriculares`, `balanza-justicia`, `bateria-coche`, `bolsa-pruebas`, `bote-pastillas`, `bujia`, `cable-red`, `caja`, `candado`, `carpeta`, `carta`, `claqueta`, `destornillador`, `disco-duro`, `examen`, `ficha-prestamo`, `fonendoscopio`, `frasco`, `fusible`, `gorra-estacion`, `guantes`, `hacha-pulimentada`, `hucha`, `invitacion`, `lector-codigos`, `libro`, `linterna`, `llave`, `llave-inglesa`, `llave-pequena`, `lupa`, `maleta`, `mando-proyector`, `matraz`, `mazo`, `memoria-usb`, `microfilm`, `microfono`, `nota`, `paletin`, `placa`, `plano`, `precinto`, `reloj`, `sello`, `sobre-semillas`, `tarjeta-acceso`, `tarjeta-memoria`, `tarro-especias`, `telefono`, `termometro-cocina`, `ticket`, `tijeras-podar`, `tizas`, `toner`, `vasija` y `vasos`.
- **Si no hay sala que sirva,** adapta la historia a las que hay. Hacer imágenes nuevas es otro trabajo, con la skill `escape-room-generador-imagenes`.

## 5. Mapa

| Duración | Salas | Retos | Conceptos |
|---|---|---|---|
| 15 min | 1 | 2 y el final | 3 |
| 30 min | 2 | 4 y el final | 5 |
| 45 min | 3 | 6 y el final | 6: uno lleva dos retos |

- **Son estimaciones del tiempo de reloj.** Fuera quedan las dos encuestas, la presentación y la decisión del ODS: para la clase, calcula unos 10 minutos más.
- Con 3 conceptos, el comprobador avisa de que son pocos. En un juego de 15 minutos es normal.

- **Dentro de una sala, los retos van en cualquier orden.** Para pasar a la siguiente hay que abrir una cerradura.
- **Como mucho dos retos por sala,** más el final. Uno de ellos, en la vista cercana.
- **El reto final** tiene su propio concepto, el que necesita los demás, y se queda cerrado hasta el final. La partida termina al completar todos los retos, así que protégelo con una cerradura que dependa de los anteriores.
- **Al menos una zona por sala es solo ambiente:** un texto con gracia o un detalle de la historia. Da sentido a explorar.
- **Que se vea pronto algo cerrado,** como una caja en la primera sala que no se abre hasta el final.
- **Vuelta atrás:** desde cualquier sala se puede volver a las anteriores.
- **Al menos tres tipos de reto distintos** en el juego.

Preséntalo así:

| Reto | Concepto | Dónde está | Paso 1 | Paso 2 | Qué da |
|---|---|---|---|---|---|
| 1. Título | c01 | Carpeta, tras el carrito | `tabla` | `escribir` | Dígito 2 |

Añade un dibujo sencillo del recorrido: sala, retos, cerradura, sala siguiente.

## 6. Cerraduras y recompensas

| Cerradura | Se abre con | Úsala para |
|---|---|---|
| `codigo` | Los dígitos que dan los retos, hasta siete | Pasar de sala |
| `llave` | Un objeto del inventario, que se conserva | Guardar el reto final o un objeto |
| `colocar` | Un objeto que se deja en su sitio y aparece en la sala | Poner en marcha algo de la historia |

- **No hay atajos.** Una cerradura que lleva a otra sala exige además los retos de la suya, aunque se adivine el código. No hace falta declararlo.
- **Los dígitos significan algo:** el resultado de un reto, un año, una cantidad. Escribe de qué son para que salga en el cuaderno.
- **Un reto da** dígitos, un objeto o un dato. Una sala puede dar algo al completar todos los suyos.
- **En repaso, la recompensa llega aunque el reto no se supere.** Que su texto no diga «has acertado».
- **Nadie se queda atascado sin saber por qué:** el texto de cada cerradura dice qué falta para abrirla.
- **Si lo que se abre no es una puerta,** cuenta cómo se llega a la otra sala: «Dentro está la llave del archivo. Sales al pasillo y entras».

## 7. Reloj

Cuenta atrás con prórroga: al llegar a cero, la partida sigue y cambia el final. Valores de partida: pistas a 60, 120 y 180 segundos, y 30 por código erróneo. En juegos de 15 minutos, la mitad.

Arranca al terminar la presentación y se para al completar el último reto.

Pregunta siempre si se quiere reloj. Recomienda quitarlo si el docente quiere medir solo lo que se sabe, o si hay alumnado al que la presión le perjudica.

## 8. `PROPUESTA.md`

Una o dos páginas: **Estado**, contexto (grado, asignatura, curso, uso, duración), conceptos, qué queda fuera, observaciones sobre los apuntes, historia elegida y descartadas, personajes, decisión del ODS, mapa, cerraduras y reloj.
