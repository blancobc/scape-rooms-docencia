# Banco de situaciones para temáticas

Este fichero lo lee `scripts/sortear_tematicas.py`. **No lo leas entero**: ejecuta el script, que sortea unas pocas situaciones de aquí. Así ahorras tokens y no tiendes a elegir siempre las primeras.

Formato: `## Categoría`, y debajo una situación por línea `- texto`, con etiquetas de área al final entre comillas invertidas. El script da más peso a las situaciones que coinciden con el área de la asignatura (`--area`). Una situación sin etiquetas es válida para cualquier área.

Etiquetas: `ing` (ingenierías, física, química), `inf` (informática, datos), `mat` (matemáticas, estadística), `eco` (economía, empresa, derecho), `sal` (ciencias de la salud), `bio` (biología, ciencias ambientales, geología), `hum` (educación, humanidades, ciencias sociales).

Para ampliar el banco, añade líneas con el mismo formato. Evita los ejemplos de manual de cada materia, que ya salen solos.

## Vida en la facultad
- El grupo de prácticas en el que nadie entrega su parte y quedan 48 horas `inf eco hum`
- La biblioteca pone un sistema de reserva de puestos que nadie entiende en época de exámenes `inf mat`
- La delegación de clase negocia con el profesorado el calendario de exámenes `mat hum eco`
- El laboratorio de la facultad tiene un equipo averiado y hay que repetir las medidas a tiempo `ing bio sal`
- Un TFG que mezcla datos de tres asignaturas y la tutora pide justificar cada decisión `mat inf`
- La asociación de estudiantes quiere reabrir el huerto abandonado del campus `bio eco`
- Montar las jornadas de puertas abiertas para el alumnado de bachillerato `hum eco`
- El club de debate prepara la final interuniversitaria con un tema técnico `hum eco`
- La máquina de vending del pasillo cobra mal y alguien quiere averiguar por qué `ing inf mat`
- Preparar el póster para un congreso de estudiantes con la impresora a punto de cerrar `ing bio sal`
- La residencia universitaria discute el reparto de turnos de la cocina común `eco mat`
- Un intercambio de apuntes entre facultades que acaba con versiones contradictorias `inf hum`

## Piso compartido y día a día
- La caldera del piso falla en pleno enero y el casero no responde `ing eco`
- Cuatro compañeros de piso intentan comer sano con 25 € a la semana cada uno `sal eco mat`
- Una plaga de humedad en el baño y nadie sabe de dónde viene `ing bio sal`
- Repartir la factura de internet cuando uno teletrabaja y otro juega en línea `eco mat inf`
- La nevera compartida, el yogur que desaparece y el sistema de etiquetas que propone alguien `inf mat`
- Mudanza exprés: hay que vaciar el piso en un fin de semana con una furgoneta pequeña `mat ing`
- Las plantas del balcón se mueren una tras otra `bio`
- El contrato de alquiler tiene una cláusula rara que nadie había leído `eco hum`
- Montar un mueble con instrucciones mal traducidas y piezas que sobran `ing mat`
- La vecina mayor de arriba pide ayuda con el móvil y la banca en línea `inf hum eco`

## Ocio, deporte y aficiones
- El equipo de fútbol sala de la facultad no gana un partido y alguien saca la estadística `mat sal`
- Preparar una media maratón en tres meses sin lesionarse `sal bio`
- Una partida de rol semanal cuyo máster quiere crear su propio sistema de reglas `mat inf hum`
- El club de escalada revisa su material después de un susto `ing sal`
- Grabar un cortometraje para un concurso con un móvil y sin presupuesto `ing hum inf`
- Un canal de cocina en redes que quiere crecer sin comprar seguidores `inf eco`
- La banda de música del barrio prepara su primera grabación casera `ing inf`
- Un club de lectura que adapta un libro clásico a un pódcast `hum`
- El grupo de senderismo se desorienta en una ruta de montaña `bio mat sal`
- Una liga de ajedrez en línea entre facultades `mat inf`
- Restaurar una bicicleta antigua encontrada en un trastero `ing`
- Organizar un torneo de pádel para recaudar dinero para una protectora `eco mat`
- Fotografía nocturna: cazar la Vía Láctea lejos de la contaminación lumínica `ing bio`

## Ciudad y barrio
- El barrio pide un carril bici y el ayuntamiento quiere datos antes de decidir `mat eco ing`
- El mercado municipal pierde clientela y los puestos buscan cómo recuperarla `eco hum`
- Una calle se inunda cada vez que llueve fuerte `ing bio`
- La asociación vecinal quiere convertir un solar vacío en un espacio útil `eco hum bio`
- El autobús nocturno se suprime y hay que demostrar que hace falta `mat eco hum`
- Un banco de alimentos del barrio necesita organizar su almacén `eco mat inf`
- La biblioteca municipal quiere atraer a gente joven `hum inf`
- Ruido nocturno en una plaza: vecinos, bares y estudiantes buscan un acuerdo `hum eco sal`
- El edificio antiguo del barrio necesita rehabilitación y los vecinos no se ponen de acuerdo `ing eco`

## Medio ambiente y naturaleza
- Un río cercano aparece con espuma y peces muertos `bio sal ing`
- Voluntariado de limpieza de playas que acaba contando y clasificando residuos `bio mat`
- Una ola de calor y un aula sin aire acondicionado durante los exámenes `ing sal`
- Una especie invasora aparece en el parque del campus `bio`
- La cooperativa agrícola de un pueblo quiere ahorrar agua de riego `bio ing eco`
- Medir la calidad del aire en el trayecto diario a la facultad `ing sal mat`
- Un incendio forestal del verano pasado y la repoblación del monte `bio hum`
- La granja escuela necesita ayuda para cuidar a sus animales `bio sal`
- Montar placas solares en el tejado de la asociación de vecinos `ing eco`
- Censo de aves en el humedal para una ONG `bio mat`

## Salud y bienestar
- Semana de exámenes: dormir poco, cafeína y concentración que cae en picado `sal bio`
- Primeros auxilios en una excursión de clase cuando alguien se tuerce el tobillo `sal`
- Una campaña de donación de sangre en el campus que no consigue donantes `sal hum`
- La app de contar pasos que da números imposibles `inf mat sal`
- El comedor universitario quiere menús más saludables sin subir el precio `sal eco`
- Una compañera empieza a tener alergias raras en primavera `sal bio`
- El gimnasio del campus quiere reorganizar horarios porque se satura `mat eco`
- Un bulo de salud se hace viral en el grupo de clase `sal hum inf`

## Trabajo, prácticas y emprendimiento
- Primer día de prácticas en una empresa donde nadie tiene tiempo para explicarte nada `eco inf ing`
- Una entrevista de trabajo con una prueba técnica sorpresa `inf ing eco`
- Dos amigas montan una tienda de ropa de segunda mano `eco`
- Un trabajo freelance cuyo cliente cambia los requisitos cada semana `inf eco`
- La startup de un amigo necesita convencer a un inversor en cinco minutos `eco mat`
- Prácticas en un hospital comarcal con pocos recursos `sal`
- Un taller mecánico familiar que se tiene que adaptar a los coches eléctricos `ing eco`
- Trabajo de verano en un hotel con overbooking y clientes enfadados `eco mat`
- Una panadería de barrio quiere desperdiciar menos pan `eco bio mat`
- Una granja de insectos para pienso: negocio raro pero prometedor `bio eco`
- Una pequeña editorial independiente que lucha por sobrevivir `hum eco`

## Tecnología cotidiana y redes
- El móvil de un compañero se queda sin batería a mediodía y nadie sabe por qué `ing inf`
- Una cuenta de redes de la facultad sufre un hackeo `inf hum`
- Un grupo de clase organiza un trabajo con demasiadas herramientas a la vez `inf hum`
- El wifi de la residencia va fatal a ciertas horas `inf ing mat`
- Una IA genera un trabajo con citas inventadas y el profesor lo nota `inf hum`
- Montar un servidor casero para guardar fotos familiares `inf ing`
- Un videojuego indie de estudiantes en una game jam de 48 horas `inf mat ing`
- La impresora 3D del makerspace imprime piezas que se rompen `ing`
- Una página web para la peña del pueblo que se cae en fiestas `inf`

## Viajes y movilidad
- Un viaje de fin de curso en furgoneta con presupuesto ajustado `mat eco`
- Interrail con amigos y un tren cancelado a mitad de recorrido `mat eco hum`
- Primer mes de Erasmus en un país cuyo idioma nadie domina `hum eco`
- Compartir coche para ir a la facultad desde los pueblos de alrededor `mat eco bio`
- Una ruta en bici de varios días con desnivel y averías `ing sal`
- Un vuelo retrasado y una reclamación a la aerolínea `eco hum`
- Planificar una excursión de campo de la asignatura a un parque natural `bio mat`

## Familia, pueblo y comunidad
- El pueblo de los abuelos se queda sin tienda y los vecinos buscan una solución `eco hum`
- Ayudar a un abuelo a entender la factura de la luz y la letra pequeña `eco ing`
- La bodega familiar sufre una helada y la cosecha peligra `bio eco ing`
- Recuperar el archivo de fotos y documentos de la familia `hum inf`
- Las fiestas del pueblo con un presupuesto recortado a la mitad `eco mat hum`
- Un hermano pequeño que no entiende los deberes de mates `mat hum`
- La casa rural de una tía que no consigue reservas `eco inf`
- Un grupo de vecinos organiza una cooperativa de consumo `eco`

## Cultura y patrimonio
- El museo local quiere digitalizar su colección con un presupuesto mínimo `inf hum`
- Restaurar un mural deteriorado del instituto `ing hum`
- Un hallazgo arqueológico en las obras de un aparcamiento `hum bio ing`
- El teatro del barrio monta una obra y la escenografía se complica `ing hum`
- Un documental sobre oficios que están desapareciendo `hum eco`
- Traducir y subtitular una película para un cineclub `hum inf`
- Una exposición en el campus sobre mujeres científicas olvidadas `hum ing bio sal`

## Actualidad (refréscala con una búsqueda web)
- Una noticia reciente de la ciudad o la región que toque la materia, contada desde la vida de unos estudiantes
- El precio de la vivienda obliga a un grupo a buscar alternativas al alquiler tradicional `eco mat`
- Un apagón general deja la ciudad sin luz durante horas `ing inf`
- Una nueva normativa de reciclaje o envases que nadie sabe aplicar `bio eco`
- La IA llega a la empresa de prácticas y cambia cómo se trabaja `inf eco hum`
- Un evento deportivo internacional en la ciudad y su impacto en el barrio `eco hum`
