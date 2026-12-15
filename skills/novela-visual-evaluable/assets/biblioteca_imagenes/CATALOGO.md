# Biblioteca de imágenes por defecto

Personajes y escenarios listos para usar cuando no se pueden generar imágenes nuevas, o para prototipar rápido. Estilo anime/manga de novela visual, en color pastel.

- **Hojas de contactos:** `catalogo.jpg` (personajes), `catalogo_fondos_universidad.jpg`, `catalogo_fondos_prehistoria.jpg` y `catalogo_fondos_ciudad.jpg`.
- **Formato:** WebP. Los retratos tienen fondo transparente y Ren'Py los carga directamente.
- **Retratos:** 832×1216, plano medio (de cintura para arriba).
- **Fondos:** 1344×768 (16:9); el juego los ajusta a 1920×1080.

Para usarlos ejecuta `scripts/usar_biblioteca.py` (`--listar`, `--categoria`, `--todo`). Ver `references/imagenes.md` → «Biblioteca por defecto».

**Cualquier personaje se puede combinar con cualquier fondo.** Las categorías solo ayudan a encontrar lo adecuado para cada asignatura.

## Personajes (5 expresiones cada uno)

`leo`, `ainhoa` y `jon` se crearon para «Copa Facultad: el bot que no sabía esperar» (Tema 3, el thread Java). En `leo entusiasmado` y en `jon pensativo`/`jon cansado` el cambio de expresión es sutil.

Los **nombres se pueden cambiar** al copiarlos (`--personajes sara=lucia`). El aspecto es fijo, la personalidad la decide el guion y la columna «Encaja como» es orientativa.

| id | Categoría | Aspecto | Encaja como | Expresiones |
|---|---|---|---|---|
| `sara` | universidad | Mujer de 20-22 años, piel morena, coleta baja negra, gafas, rebeca mostaza, portátil | Estudiante experta, calmada, que explica | normal · explicando · sonrisa ligera · seria · exasperada |
| `iker` | universidad | Hombre de 21-23 años, pelo castaño ondulado, americana azul marino, reloj inteligente, móvil | Líder entusiasta, delegado; impulsivo | normal · entusiasmado · agobiado · sorprendido · pensativo |
| `leo` | universidad | Hombre de 21-23 años, piel morena, pelo negro corto con undercut, cascos azules al cuello, cazadora bomber naranja, acreditación | Delegado, streamer u organizador; carismático e impulsivo, propone soluciones rápidas | normal · entusiasmado · agobiado · sorprendido · risa |
| `ainhoa` | universidad | Mujer de 20-22 años, coleta alta castaño claro, camiseta deportiva morada sin texto, guantes sin dedos, brazos cruzados | Capitana de equipo, deportista o usuaria exigente; competitiva y directa | normal · enfadada · seria · sonrisa · sorprendida |
| `jon` | universidad | Hombre de 22-24 años, pelo castaño rojizo corto, gafas redondas, ojeras, barba de pocos días, sudadera gris, lata en la mano. **Encuadre más cercano** (usar `alto_sprite` 640) | Programador que trasnocha; sabe mucho pero falla por cansancio; tranquilo y autocrítico | normal · pensativo · avergonzado · cansado · aliviado |
| `miguel` | universidad | Hombre de 19-21 años, pelo rojo rizado, pecas, sudadera verde, cascos | Compañero simpático que comete los errores típicos | normal · contento · confundido · avergonzado · emocionado |
| `carmen` | prehistoria | Mujer de 40-55 años, pelo gris corto, piel curtida, gafas de sol en la cabeza, chaleco de campo, paleta | Directora de excavación, profesora de Prehistoria, conservadora de museo, mentora | normal · explicando · sonriente · pensativa · sorprendida |
| `nerea` | prehistoria | Mujer de 20-22 años, pañuelo rojo, peto vaquero, guantes, pincel | Estudiante en prácticas de campo o de laboratorio (Arqueología, Geología, Biología…) | normal · contenta · concentrada · preocupada · sorprendida |

## Fondos — universidad (13)

| id (`bg <id>`) | Sirve para |
|---|---|
| `laboratorio` | Laboratorio de informática de día: prácticas, sala de ordenadores |
| `laboratorio noche` | El mismo laboratorio de noche: trabajo de última hora, crisis |
| `sala estudio` | Aula con pared de notas adhesivas: planificar, equipo, hub de tareas |
| `sala ensayo` | Aula con gran pantalla: presentaciones, pruebas, ensayos |
| `explanada concierto` | Explanada del campus al atardecer con escenario: finales, eventos |
| `cafeteria` | Cafetería con barra y cafetera: conversaciones informales, arranque de historias |
| `salon actos` | Salón de actos con butacas y escenario: defensas de TFG, jornadas, finales |
| `biblioteca` | Biblioteca con estanterías y mesas: estudio, búsqueda de información |
| `aula magistral` | Aula en anfiteatro con pizarra: clases teóricas, exámenes |
| `pasillo facultad` | Pasillo con puertas de aulas y tablones: transiciones, notas publicadas |
| `despacho tutoria` | Despacho de profesor con libros: tutorías, revisiones |
| `campus jardines` | Jardines del campus de día: exteriores, descansos |
| `residencia` | Habitación de estudiante al atardecer: estudiar en casa, la noche antes del examen |

## Fondos — prehistoria (6)

Pensados para asignaturas de **Prehistoria y Arqueología**: Neolítico, Edades de los Metales, megalitismo, poblamiento. La historia se puede ambientar hoy (prácticas de excavación, laboratorio, visita al museo) y usar los paisajes y reconstrucciones para escenas de «así era».

| id (`bg <id>`) | Sirve para |
|---|---|
| `yacimiento excavacion` | Excavación con zanja, muros y niveles al descubierto, herramientas: prácticas de campo, estratigrafía, hallazgos |
| `laboratorio arqueologia` | Mesas de material y estanterías con cajas: clasificar, inventariar, analizar hallazgos |
| `museo prehistoria` | Vitrinas con cerámica e industria lítica: visitas, identificar piezas |
| `dolmen` | Dolmen (ortostatos con losa de cubierta) en un prado: megalitismo, ritual funerario |
| `castro hierro` | Restos de una cabaña circular de piedra junto al mar: poblamiento castreño, Edad del Hierro |
| `poblado neolitico` | Reconstrucción de cabañas con techo vegetal y campo de cereal: economía productora, sedentarización |

⚠️ **Rigor histórico.** Las imágenes de IA pueden tener imprecisiones. El **profesor de la asignatura debe revisar** los fondos de Prehistoria antes de usarlos:
- El **dolmen** se generó a partir de un boceto para asegurar la forma correcta. El modelo dibujaba menhires, obeliscos o cuevas, así que su estilo es más sencillo que el del resto.
- El **poblado neolítico** es una recreación genérica, sin un yacimiento concreto como modelo.
- El **castro** muestra una sola cabaña circular, no un poblado completo con murallas.

Si una imagen no encaja con el contenido, es preferible no usarla que transmitir una idea errónea.

## Fondos — ciudad (32)

Escenarios urbanos para **cualquier asignatura**: muchos se corresponden con las profesiones del vestuario (comisaría → detective, sala de juicio → abogada, cocina → cocinero, taller → mecánica…). Hoja: `catalogo_fondos_ciudad.jpg`.

| id (`bg <id>`) | Grupo | Sirve para |
|---|---|---|
| `comisaria` | Seguridad y justicia | Despacho de investigación de una comisaría: mesa con ordenador, archivadores, mapas y una gorra. Para casos, investigaciones, resolver un misterio (detective, vigilante). |
| `sala interrogatorio` | Seguridad y justicia | Sala de interrogatorios gris y vacía con una mesa, una silla y cámara de vigilancia. Para interrogar, contrastar versiones, preguntas difíciles. |
| `sala juicio` | Seguridad y justicia | Sala de juicio con estrado del juez, mazo, banquillo de testigos y mesas de abogados. Para juicios, argumentar, Derecho (abogada). |
| `callejon noche` | Seguridad y justicia | Callejón estrecho de noche con ladrillo, escalera de incendios y luz de neón. Para misterio, persecuciones, momentos de tensión. |
| `cabina telefono` | Seguridad y justicia | Calle de noche con una cabina telefónica roja iluminada y suelo mojado. Para llamadas misteriosas, pistas, escenas de suspense. |
| `hospital pasillo` | Salud | Pasillo de hospital con puertas de habitaciones, control de enfermería y silla de ruedas. Para urgencias, esperas, casos clínicos (enfermero, médica). |
| `habitacion hospital` | Salud | Habitación de hospital con cama, monitor, gotero y ventana. Para visitar a un paciente, casos clínicos, recuperación. |
| `consulta medica` | Salud | Consulta médica con mesa, ordenador, camilla y póster de anatomía. Para diagnósticos, entrevistas clínicas, atención al paciente. |
| `oficina` | Trabajo | Oficina diáfana moderna con puestos, pantallas y vistas a la ciudad. Para empresa, proyectos, trabajo diario (ejecutivo, informático). |
| `sala reuniones` | Trabajo | Sala de reuniones con mesa larga, paredes de cristal y pantalla con gráficos. Para reuniones, negociaciones, presentar resultados. |
| `plato television` | Trabajo | Plató de informativos con mesa de presentador, pantallas y cámaras. Para noticias, entrevistas, debates, comunicación (periodista). |
| `cocina restaurante` | Trabajo | Cocina profesional de acero inoxidable con fogones y utensilios. Para cocinar, seguridad alimentaria, trabajo en equipo (cocinero). |
| `restaurante` | Trabajo | Comedor de restaurante con manteles, velas y barra, luz cálida. Para cenas, celebraciones, atención al cliente (camarera). |
| `taller mecanico` | Trabajo | Taller mecánico con coche en elevador, panel de herramientas y neumáticos. Para reparar, diagnosticar averías, tecnología (mecánica). |
| `obra` | Trabajo | Obra en construcción con andamios, grúa torre y hormigonera. Para ingeniería, arquitectura, seguridad laboral (ingeniero). |
| `sala servidores` | Trabajo | Centro de datos con armarios de servidores, cables y luz azul. Para informática, redes, ciberseguridad (informático). |
| `laboratorio quimica` | Trabajo | Laboratorio de investigación con material de vidrio, microscopio y campana. Para química, biología, experimentos (científica, investigadora). |
| `invernadero` | Trabajo | Invernadero con techo de cristal, plantas en macetas y semilleros. Para botánica, agricultura, sostenibilidad (jardinera). |
| `polideportivo` | Trabajo | Pabellón deportivo con pista de madera, canasta y gradas. Para deporte, salud, entrenamientos, competiciones (entrenador). |
| `aula colegio` | Trabajo | Aula de colegio con pupitres pequeños, pizarra verde y dibujos infantiles. Para Magisterio, prácticas docentes, didáctica (profesora). |
| `plaza ciudad` | Calle y transporte | Plaza mayor con fuente, soportales, ayuntamiento con reloj y terraza. Para el centro de la ciudad, citas, vida pública, política local. |
| `calle comercial` | Calle y transporte | Calle peatonal comercial con tiendas, toldos y balcones, de día. Para compras, economía, encuentros en la ciudad. |
| `parque` | Calle y transporte | Parque urbano con camino, bancos, árboles y estanque. Para paseos, conversaciones tranquilas, encuentros, medio ambiente. |
| `paseo maritimo` | Calle y transporte | Paseo marítimo con barandilla, playa, palmeras y mar en calma. Para paseos, vacaciones, medio ambiente costero. |
| `azotea` | Calle y transporte | Azotea de un edificio al atardecer con vistas a la ciudad. Para confidencias, reflexiones, finales emotivos. |
| `estacion tren` | Calle y transporte | Andén de estación de tren con techo de cristal, tren y panel de salidas. Para viajes, despedidas, llegadas, inicio de una aventura. |
| `metro` | Calle y transporte | Andén de metro con paredes de azulejo, plano y túnel. Para desplazamientos diarios, transiciones, encuentros casuales. |
| `parada autobus` | Calle y transporte | Calle de la ciudad con paso de cebra, árboles y una marquesina. Para esperas, trayectos, conversaciones de camino. |
| `mercado` | Comercio | Mercado de abastos cubierto con puestos de fruta, verdura, pescado y pan. Para comercio local, alimentación, negociar. |
| `supermercado` | Comercio | Pasillo de supermercado con estanterías llenas y carro. Para consumo, nutrición, precios, economía doméstica. |
| `salon casa` | Casa | Salón de un piso con sofá, televisión, estantería y plantas. Para escenas en casa, familia, conversaciones privadas. |
| `cocina casa` | Casa | Cocina de casa con encimera, nevera con imanes y mesa pequeña. Para desayunos, vida cotidiana, nutrición. |

## Vestuario (profesiones con pose y objeto)

Hoja: `catalogo_vestuario.jpg`. Las imágenes están en `vestuario/<personaje>/<pose>_<cara>.webp`: una imagen completa por combinación, en un lienzo de 1024×1216 con el cuello centrado. Se copian con `usar_biblioteca.py --vestuario`.

| Personaje | Poses | Caras |
|---|---|---|
| sara | casual, estudiante (portátil), camarera (bandeja), detective (lupa, fedora), vigilante (walkie, gorra), limpiadora (pulverizador), investigadora (tubo de ensayo), cruzados, saludo | normal, explicando, sonrisa_ligera, seria, exasperada |
| iker | casual, ejecutivo (tableta), periodista (micrófono), cocinero (cucharón, gorro), ingeniero (planos, casco), cruzados, saludo | normal, entusiasmado, agobiado, sorprendido, pensativo |
| miguel | casual, repartidor (caja, gorra), enfermero (carpeta), entrenador (balón), informatico (portátil abierto), cruzados, saludo | normal, contento, confundido, avergonzado, emocionado |
| carmen | casual, medica (carpeta), abogada (documentos), profesora (libros), cruzados, saludo | normal, explicando, sonriente, pensativa, sorprendida |
| nerea | casual, cientifica (matraz), mecanica (llave inglesa), jardinera (maceta), cruzados, saludo | normal, contenta, concentrada, preocupada, sorprendida |

Cómo se hicieron:
- El cuerpo se dibuja como boceto (pose, ropa y objeto) junto a la cabeza del retrato, sobre un fondo de color plano (verde, o magenta si la pose lleva algo verde).
- Se genera con img2img y después se redibuja la imagen entera, para que cabeza, pelo, sombrero y cuerpo salgan juntos.
- La transparencia se saca del color plano del fondo. No se recorta con ningún modelo de eliminación de fondo.
- Las caras se repintan dentro del óvalo de la cara, así que todas las caras de una pose tienen la misma silueta.

Los scripts de producción están fuera de la skill, en `biblioteca_trabajo/vestuario/` del proyecto de innovación docente (`completo.py`).

## Limitaciones

- **Sin ilustraciones con varios personajes:** se montan con fondo, retratos y elementos dibujados por Ren'Py.
- **Una sola pose por personaje** en los retratos normales, de cintura para arriba. Para cambiar de pose o de ropa, usa el vestuario (solo sara, iker, miguel, carmen y nerea).
- **Ambientación:** universidad, arqueología y ciudad (sin texto legible en carteles). Para otros lugares hay que generar fondos nuevos y añadirlos.

## Ampliar la biblioteca

Con el generador local (ComfyUI) y `scripts/ampliar_biblioteca.py`:
1. Genera las imágenes con `generar_imagenes.py --proveedor comfyui`, partiendo del **mismo estilo**: los prompts usados están en `prompts/`.
2. Escribe un `fichas.json` con la ficha de cada personaje y fondo nuevo, incluida su `categoria`.
3. Ejecuta `<python con Pillow> scripts/ampliar_biblioteca.py --imagenes <carpeta> --fichas fichas.json --prompts prompts.json`. Convierte a WebP, actualiza `catalogo.json` y rehace las hojas de contactos.
4. Añade las filas a este `CATALOGO.md`.

Lecciones aprendidas al ampliar:
- **Rasgos de edad:** el modelo rejuvenece a los personajes adultos, así que hay que pedir rasgos de edad explícitos.
- **Sombreros:** los de ala ancha suelen salir cortados.
- **Objetos inventados:** a veces aparecen objetos que nadie pidió, como un cuervo. Si aparecen en la referencia, se borran antes de generar las expresiones.
- **Objetos que el modelo no conoce** (como un dolmen): dibuja un boceto con la forma correcta y estilízalo con img2img a fuerza 0,55-0,62.
