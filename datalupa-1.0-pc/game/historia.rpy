## historia.rpy — DataLupa: la estafa de las entradas
## Generado a partir de 03_estructura.twee (twee_a_renpy.py) y completado escena a escena.
## Los label y los saltos reflejan la estructura validada: no los cambies sin actualizar el Twine.
## Las opciones de cada pregunta se barajan en pantalla; el CSV guarda la letra ORIGINAL (A, B, C en este orden).

define CONCEPTOS = {
    "c01": "Modelo documental (_id, campo ausente frente a null)",
    "c02": "Consultas y modificaciones (find, proyección, updateOne/updateMany)",
    "c03": "Arrays y documentos embebidos ($elemMatch, notación con punto)",
    "c04": "Agregación ($match, $group, $sort, $lookup)",
    "c05": "Modelado: embeber o referenciar",
    "c06": "Índices y plan de ejecución (explain)",
    "c07": "Datos geoespaciales (GeoJSON, 2dsphere)",
    "c08": "Replicación y sharding",
}

default ods = ""
default hub_visitas = 0

## ---------------------------------------------------------------------------
## Fragmentos de código (se muestran tal cual; no hace falta escapar llaves)
## ---------------------------------------------------------------------------

define COD_FICHAS = """> db.sospechosos.find()
{ _id: ObjectId("...a1"), nombre: "Marco Ruiz",
  alias: "MRZ_tickets", telefonos: ["600111222"] }
{ _id: ObjectId("...a2"), nombre: "Sonia Paz",
  alias: null, ciudad: "Santander" }
{ _id: ObjectId("...a3"), nombre: "Iván Toca",
  telefonos: ["611333444", "622555666"] }
{ _id: ObjectId("...a4"), nombre: "Carla Mena",
  alias: "carlamena", ciudad: "Torrelavega" }"""

define COD_EXISTS = """> db.sospechosos.find({ alias: { $exists: false } })"""

define COD_INSERT = """> db.sospechosos.insertOne({
    nombre: "Rubén Sáez",
    alias: "festi_ruben"
  })"""

define COD_BANCO = """Datos que envía el banco:
  · 40 cuentas sospechosas (titular, IBAN, fecha de alta)
  · movimientos: miles por cuenta, desde hace años,
    y llegan nuevos cada día

Consultas frecuentes:
  · movimientos de una cuenta entre dos fechas
  · ficha de una cuenta"""

define COD_LLAMADA = """> db.llamadas.findOne()
{ _id: 918244,
  origen: "699000111",
  destino: "612345678",
  fecha: ISODate("2026-11-14T22:31:00Z"),
  duracion: 95,              // segundos
  antena: "ANT-SDR-017",
  revisada: false }"""

define COD_UPDATE = """> db.llamadas.updateOne(
    { origen: "699000111" },
    { $set: { revisada: true } }
  )"""

define COD_EXPLAIN = """> db.llamadas.find({ destino: "612345678" }).explain()
...
winningPlan: {
  stage: "COLLSCAN",
  filter: { destino: { $eq: "612345678" } },
  direction: "forward"
}
...
// 30 millones de documentos, 41 segundos"""

define COD_EXTRACTO = """> db.extractos.findOne({ cuenta: "ES21...0457" })
{ cuenta: "ES21...0457", titular: "Paula Gil", semana: 46,
  movimientos: [
    { importe: 620, concepto: "alquiler",          tipo: "cargo" },
    { importe: 50,  concepto: "entradas festival", tipo: "cargo" }
  ] }

> db.extractos.find({
    "movimientos.importe": { $gt: 500 },
    "movimientos.concepto": "entradas festival"
  })
// devuelve, entre otros, el extracto de ES21...0457"""

define COD_ELEMMATCH = """> db.extractos.find({
    movimientos: { $elemMatch: {
        importe: { $gt: 500 },
        concepto: "entradas festival" } }
  })
// solo extractos con UN movimiento que cumple las dos"""

define COD_MOVIMIENTO = """> db.movimientos.findOne()
{ _id: ObjectId("..."), cuenta: "ES76...9930",
  fecha: ISODate("2026-11-16T18:02:00Z"),
  importe: 50, concepto: "entradas festival", tipo: "abono" }

Objetivo: total cobrado por cuenta con concepto
"entradas festival" esta semana, de mayor a menor."""

define COD_PIPELINE = """> db.movimientos.aggregate([
    { $match: { concepto: "entradas festival",
                fecha: { $gte: ISODate("2026-11-16") } } },
    { $group: { _id: "$cuenta", total: { $sum: "$importe" } } },
    { $sort:  { total: -1 } },
    { $limit: 1 }
  ])
{ _id: "ES76...9930", total: 14950 }"""

define COD_LOOKUP = """  { $lookup: { from: "cuentas",
               localField: "_id",
               foreignField: "_id",
               as: "datos_cuenta" } }

datos_cuenta: [ { _id: "ES76...9930",
                  titular: "Rubén Sáez", alta: 2026-10-02 } ]"""

define COD_GPS = """> db.posiciones_gps.insertOne({
    dispositivo: "movil-RS",
    fecha: ISODate("2026-11-18T23:10:00Z"),
    ubicacion: { type: "Point",
                 coordinates: [ 43.4623, -3.8099 ] }
  })
// copiado de una hoja de cálculo: "43.4623, -3.8099"
// en el mapa, el punto aparece frente a la costa de Kenia"""

define COD_INDICE_GEO = """> db.posiciones_gps.createIndex({ ubicacion: "2dsphere" })

const recinto = { type: "Polygon", coordinates: [[
   [-3.7905, 43.4712], [-3.7860, 43.4712],
   [-3.7860, 43.4745], [-3.7905, 43.4745],
   [-3.7905, 43.4712] ]] }"""

define COD_GEONEAR = """Para cada punto de entrega:
  ¿cuál es la antena más cercana y a cuántos metros está?

Colección antenas: { _id: "ANT-SDR-017",
                     ubicacion: { type: "Point", coordinates: [...] } }"""

define COD_GEONEAR_OK = """> db.antenas.aggregate([
    { $geoNear: {
        near: { type: "Point", coordinates: [ -3.8121, 43.4598 ] },
        distanceField: "distancia",     // metros
        spherical: true } },
    { $limit: 1 }
  ])
{ _id: "ANT-SDR-017", distancia: 84.3 }"""

define COD_REPLICA = """[ALERTA 20:14:07] rs-datalupa
  mongo-1  PRIMARY    -> sin respuesta (heartbeat)
  mongo-2  SECONDARY  OK
  mongo-3  SECONDARY  OK"""

define COD_SHARD = """> sh.status()
llamadas  shard key: { fecha: 1 }   (rangos)
  shard-A : chunks hasta 2026-09   carga  4 %
  shard-B : chunks hasta 2026-11   carga  6 %
  shard-C : chunk  2026-11 -> max   carga 90 %   <- todas las nuevas"""


## ---------------------------------------------------------------------------
## Escena 1 — Inicio
## ---------------------------------------------------------------------------

label historia:
    jump inicio

label inicio:
    scene bg oficina with fade
    "Lunes, 9:00. Oficina de DataLupa, una pequeña agencia de detectives de datos en Santander."
    show dani casual emocionado at left with dissolve
    show lucia casual sonrisa_ligera at right with dissolve
    da "¡Primer día de prácticas! ¿Crees que nos darán gabardina y lupa?"
    lu "Dani, es una agencia de {i}datos{/i}. Como mucho nos darán un portátil."
    show elena cruzados sonriente at center with dissolve
    er "Os daré algo mejor: un caso. Bienvenidos a DataLupa. Soy Elena Robles."
    show elena casual explicando
    er "Llevamos tres semanas recibiendo denuncias. Más de 300 universitarios han comprado entradas para el festival de fin de curso."
    er "Las compraron por redes sociales y las pagaron por transferencia. Todas son falsas."
    show lucia seria
    lu "¿300 entradas? A 50 euros cada una, son 15.000 euros."
    er "Y el festival es el sábado. Si no lo encontramos antes, el estafador desaparece con el dinero."
    show dani confundido
    da "¿Y cómo se atrapa a alguien que solo existe en redes sociales?"
    show elena explicando
    er "Por sus rastros. La policía nos ha cedido tres fuentes: registros de llamadas, movimientos bancarios y posiciones GPS."
    er "Todo está en MongoDB: documentos, no tablas. Cada fuente tiene su propia estructura."
    show lucia explicando
    lu "O sea, que vamos a hacer de detectives… a base de consultas."
    show elena sonriente
    er "Exacto. Empezamos por las fichas de los sospechosos. Venid a la sala de casos."
    show dani contento
    da "¡Una sala de casos! Esto ya parece una serie."
    jump c01_fichas


## ---------------------------------------------------------------------------
## Escena 2 — c01 · Fichas de sospechosos
## ---------------------------------------------------------------------------

label c01_fichas:
    $ marcar_concepto("c01")
    scene bg comisaria with fade
    show dani casual normal at left
    show elena casual explicando at right
    with dissolve
    er "La policía tiene cuatro sospechosos fichados por reventa. Están en la colección {i}sospechosos{/i}."
    show screen codigo(COD_FICHAS, "Colección sospechosos")
    er "Fijaos: no todas las fichas tienen los mismos campos."
    show dani confundido
    da "¿Eso no es un error? En SQL todas las filas tienen las mismas columnas."
    er "En MongoDB no hay esquema fijo: cada documento guarda solo los campos que tiene."
    er "Sonia tiene {i}alias: null{/i}. Iván ni siquiera tiene el campo alias. Y no es lo mismo."
    show dani normal
    show screen codigo(COD_FICHAS + "\n\n" + COD_EXISTS, "Colección sospechosos")
    da "Yo quiero los sospechosos de los que no conocemos el alias. He escrito esta consulta: la última línea."
    call pregunta(
        pid="c01_p1",
        concepto="c01",
        enunciado="¿Qué fichas devuelve la consulta de Dani?",
        opciones=[
            "Solo la de Iván, que no tiene el campo alias",                 # A (correcta)
            "La de Iván y la de Sonia: alias ausente o a null",              # B
            "Solo la de Sonia, que tiene alias: null",                       # C
        ],
        correcta=0,
        feedback=[
            "¡Eso es! $exists: false solo mira si el campo está en el documento. Sonia tiene el campo, aunque valga null.",
            "Eso es lo que devolvería {{alias: null}, que encaja con el campo ausente y con el valor null. $exists: false solo mira si el campo falta.",
            "Al revés: Sonia sí tiene el campo alias, con valor null, así que $exists: false la descarta.",
        ],
        pista="$exists pregunta si el campo está en el documento, no qué valor tiene.",
        explicacion="{{alias: {{$exists: false}} devuelve solo los documentos sin el campo (Iván). Para «ausente o null» se usa {{alias: null}; para «solo null», {{alias: {{$type: \"null\"}}.",
        quien=er,
    )
    hide screen codigo
    show elena casual normal
    er "Bien. Ahora, una novedad: una víctima nos ha pasado el perfil del vendedor."
    show lucia casual seria at center with dissolve
    lu "Lo añado como sospechoso. No sé su _id, así que no lo pongo."
    show screen codigo(COD_INSERT, "Nueva ficha")
    call pregunta(
        pid="c01_p2",
        concepto="c01",
        enunciado="¿Qué pasa con el _id de la ficha de Rubén?",
        opciones=[
            "MongoDB genera automáticamente un ObjectId único",              # A (correcta)
            "Da error: el _id hay que darlo siempre al insertar",            # B
            "Se guarda sin _id; solo es obligatorio si hay un índice",       # C
        ],
        correcta=0,
        feedback=[
            "Correcto. Si no se indica, MongoDB genera un ObjectId. Lo que sí da error es insertar un _id repetido.",
            "No hace falta darlo: si falta, se genera solo. El error aparece si insertas un _id que ya existe.",
            "Todo documento tiene _id, siempre. Además, el _id tiene un índice único creado por defecto.",
        ],
        pista="¿Puede existir en una colección un documento sin _id?",
        explicacion="El _id está siempre presente y es único en la colección. Si no se da al insertar, MongoDB genera un ObjectId; si se repite un _id existente, la inserción falla.",
        quien=er,
    )
    hide screen codigo
    show lucia sonrisa_ligera
    lu "Rubén Sáez, alias festi_ruben. Ya está en la colección."
    show elena casual explicando
    er "Antes de recibir los datos del banco, toca decidir cómo guardarlos. Vamos a la sala de reuniones."
    jump c05_modelo


## ---------------------------------------------------------------------------
## Escena 3 — c05 · ¿Cómo guardamos los datos?
## ---------------------------------------------------------------------------

label c05_modelo:
    $ marcar_concepto("c05")
    scene bg sala reuniones with fade
    show dani casual normal at left
    show lucia casual normal at center
    show elena casual explicando at right
    with dissolve
    er "El banco nos va a enviar los datos de 40 cuentas sospechosas. Esto es lo que llega y lo que vamos a consultar."
    show screen codigo(COD_BANCO, "Datos del banco")
    show dani emocionado
    da "¡Fácil! Metemos todos los movimientos dentro de la cuenta, en un array. MongoDB es documental, ¿no?"
    show lucia seria
    lu "Algunas cuentas tienen movimientos desde hace años, Dani. Y siguen llegando."
    call pregunta(
        pid="c05_p1",
        concepto="c05",
        enunciado="¿Cómo guardáis las cuentas y sus movimientos?",
        opciones=[
            "Colección movimientos aparte; cada movimiento guarda la referencia a su cuenta",   # A (correcta)
            "Array movimientos embebido en el documento de cada cuenta",                         # B
            "Array con los _id de todos los movimientos dentro de la cuenta",                    # C
        ],
        correcta=0,
        feedback=[
            "Exacto. N es muchísimos y no deja de crecer: la referencia va en el lado N, como en los logs de un servidor.",
            "Es lo que propone Dani. El array crecería sin límite, cada documento pesaría cada vez más (un documento no puede pasar de 16 MB) y las búsquedas serían ineficientes.",
            "Mejor que embeber todo, pero el array de referencias también crece sin límite. Con N tan grande, la referencia va en el movimiento.",
        ],
        pista="Piensa en la cardinalidad: ¿cuántos movimientos tendrá una cuenta dentro de cinco años?",
        explicacion="Si N es «muchos» o «millones» y no deja de crecer, se referencia desde el lado N: cada movimiento apunta a su cuenta. Embeber solo compensa si N es pequeño y acotado.",
        quien=er,
    )
    hide screen codigo
    show elena casual normal
    er "Otra decisión. Cada sospechoso tiene entre uno y tres teléfonos, y siempre los consultamos junto con su ficha."
    show dani normal
    call pregunta(
        pid="c05_p2",
        concepto="c05",
        enunciado="¿Cómo guardáis los teléfonos de cada sospechoso?",
        opciones=[
            "Embebidos como array en la ficha del sospechoso",                       # A (correcta)
            "En una colección telefonos, con referencia al sospechoso",              # B
            "En una colección telefonos, copiando en cada uno la ficha completa",    # C
        ],
        correcta=0,
        feedback=[
            "Eso es: pocos, acotados y siempre leídos con su ficha. Con un solo documento se lee todo.",
            "Funcionaría, pero cada consulta de la ficha necesitaría un $lookup para algo pequeño y acotado.",
            "Repetiría la ficha en cada teléfono, y lo que consultamos es la ficha, no el teléfono.",
        ],
        pista="Relación 1:pocos, acotada y que siempre se lee con el documento padre…",
        explicacion="Una relación 1:pocos acotada, que se lee siempre con el padre, se embebe. Es el caso de los contactos de las entidades sociales del ejercicio de excedentes.",
        quien=er,
    )
    show lucia sonrisa_ligera
    lu "Diseño listo: movimientos con referencia y teléfonos embebidos."
    show elena sonriente
    er "Perfecto. Ahora, a la pizarra del caso."
    jump hub


## ---------------------------------------------------------------------------
## Escena 4 — Pizarra del caso (hub)
## ---------------------------------------------------------------------------

label hub:
    scene bg sala estudio with fade
    if todos_vistos(["c02", "c03", "c04", "c06", "c07"]):
        jump puerta
    $ hub_visitas += 1
    show dani casual normal at left
    show lucia casual normal at right
    with dissolve
    if hub_visitas == 1:
        show elena casual explicando at center with dissolve
        er "Tres pistas, tres fuentes de datos. Elegid por dónde empezáis: al final tendremos que cruzarlas todas."
        er "Llamadas, movimientos bancarios y posiciones GPS. Yo estaré en mi despacho."
        hide elena with dissolve
    else:
        show lucia sonrisa_ligera
        lu "Una pista menos en la pizarra. ¿Cuál investigamos ahora?"
    menu:
        "¿Qué pista investigáis ahora?"
        "Pista 1: registros de llamadas" if not visto("c02"):
            jump c02_llamadas
        "Pista 2: movimientos bancarios" if not visto("c03"):
            jump c03_banco
        "Pista 3: ubicaciones GPS" if not visto("c07"):
            jump ods_volcado


## ---------------------------------------------------------------------------
## Escena 5 — c02 · Registros de llamadas
## ---------------------------------------------------------------------------

label c02_llamadas:
    $ marcar_concepto("c02")
    scene bg cabina telefono with fade
    "Noche del 14 de noviembre. Decenas de estudiantes reciben la misma llamada."
    "«Me quedan entradas para el festival. 50 euros, solo por transferencia. Date prisa, que vuelan.»"
    scene bg oficina with fade
    show dani informatico normal at left
    show lucia casual normal at right
    with dissolve
    lu "Las víctimas recibieron llamadas esa noche. Están en la colección {i}llamadas{/i}."
    show screen codigo(COD_LLAMADA, "Un documento de llamadas")
    lu "Quiero las llamadas de más de 60 segundos: las cortas son buzones de voz."
    lu "Y solo el número de origen y la fecha. Sin el _id, que no me dice nada."
    call pregunta(
        pid="c02_p1",
        concepto="c02",
        enunciado="¿Qué consulta escribe Lucía?",
        opciones=[
            "find({{duracion: {{$gt: 60}}, {{origen: 1, fecha: 1, _id: 0})",     # A (correcta)
            "find({{duracion: {{$gt: 60}}, {{origen: 1, fecha: 1})",             # B
            "find({{origen: 1, fecha: 1, _id: 0}, {{duracion: {{$gt: 60}})",      # C
            "find({{duracion: {{$gte: 60}}, {{origen: 1, fecha: 1, _id: 0})",    # D
        ],
        correcta=0,
        feedback=[
            "¡Bien! Filtro primero, proyección después, y _id: 0 para ocultarlo.",
            "Casi: el _id aparece siempre en la proyección, salvo que se ponga _id: 0 explícitamente.",
            "Los argumentos están al revés: el primero es el filtro y el segundo, la proyección.",
            "«Más de 60» es $gt. Con $gte también saldrían las llamadas de 60 segundos exactos.",
        ],
        pista="find(filtro, proyección): ¿qué documentos quieres y qué campos? ¿Y el _id?",
        explicacion="El primer argumento de find es el filtro y el segundo, la proyección. El _id se muestra siempre salvo que se ponga _id: 0. «Más de» es $gt; $gte incluye el valor.",
        quien=lu,
    )
    hide screen codigo
    show lucia explicando
    lu "Con .sort({{fecha: 1}) las ordeno por hora… ¡212 llamadas desde el mismo número: 699000111!"
    show dani informatico emocionado
    da "¡Nuestro primer número! Las marco todas como revisadas."
    show screen codigo(COD_UPDATE, "Dani marca las llamadas")
    call pregunta(
        pid="c02_p2",
        concepto="c02",
        enunciado="¿Qué ocurre al ejecutar la orden de Dani?",
        opciones=[
            "Solo se marca como revisada la primera llamada que cumple el filtro",   # A (correcta)
            "Se marcan como revisadas las 212 llamadas de ese número",               # B
            "Se marcan las 212 y, si no hubiera ninguna, crea una llamada nueva",     # C
        ],
        correcta=0,
        feedback=[
            "Exacto: updateOne modifica como mucho un documento, el primero que encaja.",
            "Eso haría updateMany. updateOne se detiene en el primer documento que cumple el filtro.",
            "Doble error: updateOne solo cambia uno, y solo con la opción upsert: true se inserta un documento si no hay coincidencias.",
        ],
        pista="Fíjate en el nombre del método: update…One.",
        explicacion="updateOne modifica como mucho un documento; updateMany, todos los que cumplen el filtro. Solo con {{upsert: true} se crea un documento nuevo cuando no hay ninguno que coincida.",
        quien=lu,
    )
    hide screen codigo
    show dani informatico avergonzado
    da "Vale, vale: updateMany. Ahora sí están las 212."
    show lucia normal
    lu "Siguiente paso: ver todas las llamadas que recibió una víctima. A ver qué más números la llamaron."
    jump c06_indices


## ---------------------------------------------------------------------------
## Escena 6 — c06 · La consulta lentísima
## ---------------------------------------------------------------------------

label c06_indices:
    $ marcar_concepto("c06")
    scene bg sala servidores with fade
    show dani informatico confundido at left
    show elena casual normal at right
    with dissolve
    da "Lleva 40 segundos y no termina. La colección tiene 30 millones de llamadas."
    show elena explicando
    er "No adivines: pregúntale a MongoDB cómo está resolviendo la consulta."
    show screen codigo(COD_EXPLAIN, "Plan de ejecución")
    call pregunta(
        pid="c06_p1",
        concepto="c06",
        enunciado="¿Qué significa COLLSCAN y qué hacéis?",
        opciones=[
            "Recorre toda la colección: hay que crear un índice sobre destino",     # A (correcta)
            "Recorre toda la colección: hay que crear un índice sobre _id",         # B
            "Es un fallo del servidor: hay que reiniciar mongod",                   # C
        ],
        correcta=0,
        feedback=[
            "¡Eso es! Con createIndex({{destino: 1}), explain() mostrará IXSCAN y la consulta irá muchísimo más rápida.",
            "El _id ya tiene un índice por defecto, y la consulta no filtra por _id sino por destino.",
            "No es un fallo: es el plan que elige el optimizador porque no hay un índice útil para ese filtro.",
        ],
        pista="COLL = colección, SCAN = recorrer. ¿Por qué campo filtra la consulta?",
        explicacion="COLLSCAN significa recorrer la colección entera documento a documento. Con un índice sobre el campo del filtro, el plan pasa a IXSCAN y solo se leen los documentos que encajan.",
        quien=er,
    )
    hide screen codigo
    show dani informatico emocionado
    da "¡0,02 segundos! ¡Vamos a crear índices en todos los campos: origen, destino, fecha, duración, antena, revisada…!"
    show elena pensativa
    er "Cada día entran dos millones de llamadas nuevas en esa colección…"
    call pregunta(
        pid="c06_p2",
        concepto="c06",
        enunciado="¿Quién tiene razón?",
        opciones=[
            "Elena: cada inserción actualiza todos los índices; solo hay que crear los que usen las consultas frecuentes",   # A (correcta)
            "Dani: más índices siempre es más rápido, también al insertar",                                              # B
            "Dani: los índices no cuestan nada porque MongoDB solo usa uno por consulta",                                  # C
        ],
        correcta=0,
        feedback=[
            "Correcto. Cada insert, update o delete tiene que mantener todos los índices de la colección.",
            "Los índices aceleran lecturas, pero ralentizan las escrituras: hay que actualizarlos en cada inserción.",
            "Aunque el optimizador use uno, todos se mantienen en cada escritura y todos ocupan espacio.",
        ],
        pista="¿Qué tiene que hacer MongoDB con los índices cada vez que inserta una llamada?",
        explicacion="Tras cada inserción, modificación o borrado, MongoDB actualiza todos los índices de la colección. Solo compensa crear los que benefician a consultas frecuentes más de lo que penalizan las escrituras.",
        quien=er,
    )
    show dani informatico avergonzado
    da "Vale: índice en origen y en destino, que son los que consultamos. Ni uno más."
    show elena sonriente
    er "Así me gusta. Pista de las llamadas, cerrada: el número 699000111 llamó a casi todas las víctimas."
    jump hub


## ---------------------------------------------------------------------------
## Escena 7 — c03 · Movimientos bancarios
## ---------------------------------------------------------------------------

label c03_banco:
    $ marcar_concepto("c03")
    scene bg oficina with fade
    show dani casual normal at left
    show lucia casual normal at right
    with dissolve
    lu "El banco también nos manda extractos semanales: un documento por cuenta y semana, con sus movimientos embebidos."
    show dani contento
    da "Eso es embeber con límite: una semana, unos pocos movimientos. ¡Lo he entendido!"
    lu "Busco cargos de más de 500 euros con concepto «entradas festival». Alguien compró un lote grande."
    show screen codigo(COD_EXTRACTO, "Colección extractos")
    show lucia exasperada
    lu "¿Por qué sale la cuenta de Paula Gil? No es sospechosa: es una de las víctimas."
    lu "Mira su extracto: pagó el alquiler y una sola entrada."
    call pregunta(
        pid="c03_p1",
        concepto="c03",
        enunciado="¿Por qué aparece el extracto de Paula en el resultado?",
        opciones=[
            "Cada condición la cumple un movimiento distinto del array: falta $elemMatch",   # A (correcta)
            "Falta un índice sobre movimientos, y sin él el resultado es incorrecto",         # B
            "$gt no funciona dentro de arrays y MongoDB ignora esa condición",               # C
        ],
        correcta=0,
        feedback=[
            "¡Exacto! El alquiler cumple «más de 500» y la entrada cumple el concepto. Sin $elemMatch, basta con eso.",
            "Un índice cambia la velocidad de una consulta, nunca su resultado.",
            "$gt sí funciona con arrays: el alquiler de 620 euros lo cumple. El problema es que el concepto lo cumple otro movimiento.",
        ],
        pista="¿Las dos condiciones las cumple el mismo movimiento?",
        explicacion="Sin $elemMatch, cada condición sobre un array puede cumplirla un elemento distinto. $elemMatch exige que un mismo elemento las cumpla todas a la vez, como en la consulta C1 del ejercicio de excedentes.",
        quien=lu,
    )
    show screen codigo(COD_ELEMMATCH, "Con $elemMatch")
    show lucia sonrisa_ligera
    lu "Con $elemMatch, Paula desaparece y quedan tres extractos con compras grandes de entradas."
    hide screen codigo
    show dani normal
    da "Y si quiero los extractos con algún movimiento de concepto «entradas festival», ¿cómo lo escribo?"
    call pregunta(
        pid="c03_p2",
        concepto="c03",
        enunciado="¿Qué filtro escribe Dani?",
        opciones=[
            "{{\"movimientos.concepto\": \"entradas festival\"}",           # A (correcta)
            "{{movimientos: {{concepto: \"entradas festival\"}}",          # B
            "{{movimientos.concepto: \"entradas festival\"}, sin comillas en la clave",   # C
        ],
        correcta=0,
        feedback=[
            "¡Bien! Notación con punto y la clave entre comillas.",
            "Ese filtro pide un elemento exactamente igual a {{concepto: \"entradas festival\"}, sin más campos. Ningún movimiento real es así.",
            "Con un punto en la clave, las comillas son obligatorias.",
        ],
        pista="La notación con punto entra en los subdocumentos. ¿Cómo se escribe una clave que lleva un punto?",
        explicacion="Para entrar en los campos de un subdocumento o de un array de subdocumentos se usa la notación con punto, con la clave entre comillas. {{movimientos: {{...}} compara el elemento completo, campo a campo.",
        quien=lu,
    )
    show lucia normal
    lu "Bien. Ahora hay que seguir el dinero: ¿a qué cuenta fueron todos esos pagos?"
    jump c04_agregacion


## ---------------------------------------------------------------------------
## Escena 8 — c04 · ¿Quién cobró más?
## ---------------------------------------------------------------------------

label c04_agregacion:
    $ marcar_concepto("c04")
    scene bg sala reuniones with fade
    show lucia casual normal at left
    show elena casual explicando at right
    with dissolve
    er "Ahora usad la colección {i}movimientos{/i}, la que diseñasteis con referencias."
    show screen codigo(COD_MOVIMIENTO, "Colección movimientos")
    er "Necesito saber qué cuenta ha cobrado más dinero esta semana por «entradas festival»."
    show lucia explicando
    lu "Eso es un aggregate. Pero ¿en qué orden pongo las etapas?"
    call pregunta(
        pid="c04_p1",
        concepto="c04",
        enunciado="¿Qué orden de etapas usa Lucía?",
        opciones=[
            "$match (concepto y fecha) → $group (suma por cuenta) → $sort (total, descendente)",   # A (correcta)
            "$group (suma por cuenta) → $sort (total) → $match (concepto y fecha)",               # B
            "$sort (importe) → $match (concepto y fecha) → $group (suma por cuenta)",              # C
        ],
        correcta=0,
        feedback=[
            "¡Perfecto! Primero filtras, luego agrupas y al final ordenas los totales.",
            "Después de $group solo existen _id y total: el $match final ya no ve ni el concepto ni la fecha, y además sumarías todos los movimientos.",
            "Ordenar al principio no sirve de nada: $group no garantiza el orden de su salida. El orden va después de agrupar.",
        ],
        pista="Primero quita lo que sobra, luego suma, y ordena lo que ya está sumado.",
        explicacion="$match al principio reduce los documentos que procesan las demás etapas. $group suma por cuenta (_id: \"$cuenta\", total: {{$sum: \"$importe\"}) y $sort ordena los totales. Tras $group solo existen los campos que define.",
        quien=er,
    )
    show screen codigo(COD_PIPELINE, "Pipeline")
    show lucia seria
    lu "14.950 euros en la cuenta ES76…9930. Pero aquí no pone de quién es."
    show elena pensativa
    er "El titular está en la colección {i}cuentas{/i}. ¿Cómo lo traéis al resultado?"
    call pregunta(
        pid="c04_p2",
        concepto="c04",
        enunciado="¿Cómo se obtiene el titular de la cuenta dentro del pipeline?",
        opciones=[
            "Añadiendo una etapa $lookup con la colección cuentas",          # A (correcta)
            "No hace falta: MongoDB une las colecciones solo, como una clave ajena",   # B
            "Añadiendo otro $group, esta vez por titular",                   # C
        ],
        correcta=0,
        feedback=[
            "Exacto: $lookup sigue la referencia y trae los documentos de cuentas.",
            "MongoDB no sigue las referencias automáticamente: hay que pedirlo con $lookup.",
            "$group solo agrupa por campos que ya tiene el documento, y el titular está en otra colección.",
        ],
        pista="Hay que «ir a buscar» datos a otra colección…",
        explicacion="MongoDB no resuelve referencias por sí solo. $lookup (from, localField, foreignField, as) añade los documentos relacionados de otra colección, como en el apartado r del laboratorio 8.",
        quien=er,
    )
    show screen codigo(COD_LOOKUP, "Con $lookup")
    show lucia exasperada
    lu "¡Titular: Rubén Sáez! El del perfil que nos pasó la víctima."
    hide screen codigo
    show elena sonriente
    er "Pista del dinero, cerrada. Buen trabajo."
    jump hub


## ---------------------------------------------------------------------------
## Escena 9 — ODS 16 · El volcado de la policía
## ---------------------------------------------------------------------------

label ods_volcado:
    scene bg comisaria with fade
    show dani casual normal at left
    show lucia casual normal at right
    show elena casual pensativa at center
    with dissolve
    er "Acaba de llamar la policía. Nos ofrecen un atajo para la pista del GPS."
    er "Un volcado con la ubicación de TODOS los móviles que pasaron por los puntos de entrega estas semanas."
    show elena explicando
    er "Son más de 8.000 personas. Casi todas, estudiantes que iban a clase o salían de fiesta."
    show lucia explicando
    lu "¡Con eso lo pillamos hoy mismo! El festival es pasado mañana."
    show dani confundido
    da "Ya, pero son datos de ubicación de miles de inocentes. La protección de datos dice que solo se use lo necesario."
    er "La alternativa: pedir al juzgado solo los datos del móvil del sospechoso. Es lo proporcionado, pero puede tardar un día."
    show elena normal
    er "Decidid vosotros. Aquí no hay respuesta de examen: hay consecuencias."
    menu:
        "¿Qué hacéis?"
        "Usar el volcado completo: atraparlo cuanto antes":
            $ ods = "volcado"
            $ decision_narrativa("ods", "ods_volcado", "volcado")
            show lucia sonrisa_ligera
            show dani normal
            er "Entendido. Lo tendremos en una hora."
            show elena pensativa
            er "Eso sí: tendremos que justificar por qué hemos tratado los datos de 8.000 personas."
        "Pedir solo los datos del sospechoso con orden judicial":
            $ ods = "orden"
            $ decision_narrativa("ods", "ods_volcado", "orden")
            show dani contento
            show lucia seria
            er "Prudente. Llamo al juzgado. Crucemos los dedos para que llegue a tiempo."
            "Pasan las horas. La orden judicial llega a las 19:00 del jueves."
    show elena explicando
    er "Una institución sólida investiga respetando los derechos de todos. También eso es el ODS 16."
    jump c07_gps


## ---------------------------------------------------------------------------
## Escena 10 — c07 · Ubicaciones GPS
## ---------------------------------------------------------------------------

label c07_gps:
    $ marcar_concepto("c07")
    scene bg oficina with fade
    show dani informatico normal at left
    show lucia casual normal at right
    with dissolve
    if ods == "volcado":
        lu "Ya tenemos el volcado: más de 8.000 dispositivos. Empezamos por el móvil de Rubén."
    else:
        lu "Ya tenemos los datos del móvil de Rubén, y solo los suyos."
    show dani informatico contento
    da "Primero cargo a mano un punto que venía en una hoja de cálculo."
    show screen codigo(COD_GPS, "Dani inserta una posición")
    show lucia exasperada
    lu "¿Rubén vendiendo entradas frente a la costa de Kenia? Dani…"
    call pregunta(
        pid="c07_p1",
        concepto="c07",
        enunciado="¿Qué ha pasado con el punto de Dani?",
        opciones=[
            "Lo guardó como [[latitud, longitud] y GeoJSON exige [[longitud, latitud]",   # A (correcta)
            "Falta el índice 2dsphere y sin él los puntos se colocan mal",                # B
            "GeoJSON no admite longitudes negativas: hay que sumarle 360",                # C
        ],
        correcta=0,
        feedback=[
            "¡Eso es! Santander es [[-3.8099, 43.4623]. Y como el punto al revés también es válido, MongoDB no da ningún error.",
            "El índice acelera las consultas, pero no mueve los puntos. El problema está en el orden de las coordenadas.",
            "Las longitudes al oeste de Greenwich son negativas y GeoJSON las admite sin problema.",
        ],
        pista="Las hojas de cálculo y los mapas suelen dar «lat, long». ¿Qué orden pide GeoJSON?",
        explicacion="GeoJSON usa siempre [[longitud, latitud]. Es el error más peligroso: un punto al revés suele seguir siendo válido, así que no salta ningún error y el dato queda mal en silencio.",
        quien=lu,
    )
    hide screen codigo
    show dani informatico avergonzado
    da "Corregido: [[-3.8099, 43.4623]. Santander, como debe ser."
    show lucia explicando
    lu "Ahora, el índice geoespacial. Y el polígono del recinto del festival."
    show screen codigo(COD_INDICE_GEO, "Índice y recinto")
    lu "¿En qué momentos estuvo el móvil de Rubén DENTRO del recinto?"
    call pregunta(
        pid="c07_p2",
        concepto="c07",
        enunciado="¿Qué operador usa Lucía sobre el campo ubicacion?",
        opciones=[
            "$geoWithin con el polígono del recinto",                       # A (correcta)
            "$near con el polígono del recinto",                            # B
            "Ninguno: $geoWithin da error si no hay índice 2dsphere",       # C
        ],
        correcta=0,
        feedback=[
            "¡Correcto! $geoWithin devuelve los documentos cuya geometría está totalmente dentro de la zona.",
            "$near busca por cercanía a un punto y ordena por distancia; su referencia ha de ser un Point, no un polígono.",
            "$geoWithin funciona sin índice, aunque lento. Los que sí exigen un índice geoespacial son $near y $geoNear.",
        ],
        pista="¿Buscas cercanía a un punto o estar contenido dentro de una zona?",
        explicacion="$geoWithin selecciona geometrías contenidas por completo en otra (zona, distrito, recinto) y no ordena por distancia. $geoIntersects basta con que se toquen; $near y $geoNear buscan por proximidad a un punto.",
        quien=lu,
    )
    hide screen codigo
    show lucia seria
    lu "Estuvo en el recinto tres noches seguidas… haciendo entregas en mano en los callejones de detrás."
    scene bg callejon noche with fade
    show dani informatico normal at left
    show lucia casual seria at right
    with dissolve
    da "Para cada punto de entrega quiero la antena de móvil más cercana y a cuántos metros está."
    show screen codigo(COD_GEONEAR, "Antenas")
    call pregunta(
        pid="c07_p3",
        concepto="c07",
        enunciado="¿Qué usan para obtener la antena más cercana y su distancia?",
        opciones=[
            "aggregate con $geoNear como primera etapa y un distanceField",   # A (correcta)
            "find con $geoWithin y después .sort() por distancia",           # B
            "aggregate con $match primero y $geoNear después",               # C
        ],
        correcta=0,
        feedback=[
            "¡Exacto! $geoNear devuelve las antenas ordenadas por cercanía y guarda la distancia en metros.",
            "$geoWithin no calcula distancias ni ordena por cercanía: solo dice si está dentro.",
            "$geoNear tiene que ser la primera etapa del pipeline. Si quieres filtrar, se usa su opción query.",
        ],
        pista="Necesitas proximidad y, además, la distancia calculada…",
        explicacion="$geoNear va siempre en la primera etapa, necesita un índice geoespacial, devuelve los documentos de más cercano a más lejano y guarda la distancia en distanceField (en metros con GeoJSON).",
        quien=da,
    )
    show screen codigo(COD_GEONEAR_OK, "$geoNear")
    show dani informatico emocionado
    da "¡ANT-SDR-017, a 84 metros! Es la misma antena desde la que se hicieron las llamadas del 699000111."
    hide screen codigo
    show lucia sonrisa_ligera
    lu "Pista del GPS, cerrada."
    jump hub


## ---------------------------------------------------------------------------
## Escena 11 — Puerta
## ---------------------------------------------------------------------------

label puerta:
    scene bg sala estudio with fade
    show dani casual normal at left
    show elena casual explicando at center
    show lucia casual seria at right
    with dissolve
    er "Repasemos la pizarra."
    lu "Llamadas: el 699000111 llamó a casi todas las víctimas desde la antena ANT-SDR-017."
    da "Dinero: 14.950 euros en la cuenta ES76…9930, cuyo titular es Rubén Sáez."
    lu "GPS: el móvil de Rubén estuvo en los puntos de entrega, junto a esa misma antena."
    show elena sonriente
    er "Tres fuentes, un solo nombre. Y la policía cree que el sábado venderá las últimas entradas en la puerta del festival."
    show lucia detective sonrisa_ligera
    lu "Pues allí estaremos. Esta vez sí: gabardina y lupa."
    jump c08_festival


## ---------------------------------------------------------------------------
## Escena 12 — c08 · El festival
## ---------------------------------------------------------------------------

label c08_festival:
    $ marcar_concepto("c08")
    scene bg explanada concierto with fade
    "Sábado, 20:14. Explanada del campus. El festival está a punto de empezar."
    show dani informatico normal at left
    show lucia detective seria at right
    with dissolve
    da "Tengo el GPS de Rubén en tiempo real y… ¡se ha cortado todo!"
    show screen codigo(COD_REPLICA, "Alerta del servidor")
    show dani informatico confundido
    da "¡El servidor principal no responde! ¿Hemos perdido el seguimiento?"
    er "(por teléfono) Tranquilos. Nuestra base de datos es un replica set."
    call pregunta(
        pid="c08_p1",
        concepto="c08",
        enunciado="Si el primario deja de responder, ¿qué pasa?",
        opciones=[
            "Tras unos segundos sin latido, los secundarios eligen un nuevo primario y las escrituras siguen en él",   # A (correcta)
            "Las escrituras pasan a hacerse en cualquier secundario hasta que el primario vuelva",                    # B
            "El árbitro se convierte en primario y sirve sus copias de los datos",                                    # C
        ],
        correcta=0,
        feedback=[
            "¡Eso es! Si un nodo está unos 10 segundos sin responder al heartbeat, los secundarios votan y uno pasa a ser primario.",
            "Las escrituras solo se hacen en el primario. Por eso hay que elegir uno nuevo.",
            "El árbitro no guarda datos: solo vota para desempatar una elección.",
        ],
        pista="¿Dónde se puede escribir en un replica set? ¿Y quién decide quién ocupa ese puesto?",
        explicacion="En un replica set solo se escribe en el primario. Los nodos se envían un heartbeat cada 2 segundos; si el primario no responde en unos 10 segundos, los secundarios eligen un nuevo primario. El árbitro solo vota.",
        quien=er,
    )
    show dani informatico contento
    da "¡Ya está! mongo-2 es el nuevo primario y vuelve el GPS. Pero las consultas de llamadas van lentísimas…"
    show screen codigo(COD_SHARD, "Estado del clúster")
    show lucia detective explicando
    lu "Todas las llamadas nuevas caen en el mismo shard. Por eso uno está al 90 por ciento y los otros, sin trabajo."
    call pregunta(
        pid="c08_p2",
        concepto="c08",
        enunciado="¿Qué shard key repartiría mejor la colección llamadas?",
        opciones=[
            "Una shard key hash sobre el número de origen",              # A (correcta)
            "La misma shard key por rangos sobre la fecha, con más shards",   # B
            "La ubicación de la antena, con su índice 2dsphere",          # C
        ],
        correcta=0,
        feedback=[
            "¡Bien! El hash reparte las llamadas por igual, y una búsqueda por número de origen sigue yendo a un solo shard.",
            "Con rangos sobre un valor que siempre crece, todo lo nuevo cae en el último chunk: más shards no reparten las escrituras.",
            "Un campo con índice 2dsphere no puede ser shard key.",
        ],
        pista="La fecha siempre crece. ¿Qué tipo de shard key reparte valores consecutivos entre varios shards?",
        explicacion="Una shard key por rangos sobre un campo monótono (fecha, contador) manda todas las escrituras nuevas al mismo shard. Con hash se reparten de forma uniforme. Si la consulta incluye la shard key, mongos solo pregunta al shard que toca.",
        quien=lu,
    )
    hide screen codigo
    show dani informatico emocionado
    da "¡Rubén está en la puerta norte!"
    jump cierre


## ---------------------------------------------------------------------------
## Escena 13 — Cierre y finales
## ---------------------------------------------------------------------------

label cierre:
    scene bg explanada concierto with fade
    show revendedor risa at left with dissolve
    rv "¡Últimas entradas para el festival! 50 euros, solo transferencia. ¡Que vuelan!"
    show lucia detective seria at right with dissolve
    lu "Rubén Sáez, alias festi_ruben. Hoy no vendes ni una más."
    show revendedor sorprendido
    rv "¿Cómo me habéis encontrado? ¡Si cambiaba de perfil cada semana!"
    show lucia detective sonrisa_ligera
    lu "Los perfiles cambian. Los datos, no."
    "La policía detiene al Revendedor a la entrada del festival."
    if ods == "volcado":
        jump final_volcado
    else:
        jump final_orden

label final_volcado:
    scene bg oficina with fade
    show dani casual normal at left
    show elena casual pensativa at center
    show lucia casual normal at right
    with dissolve
    er "Caso cerrado, y con tiempo de sobra. Buen trabajo."
    er "Pero ha llegado una queja a la Agencia de Protección de Datos: tratamos la ubicación de 8.000 personas que no tenían nada que ver."
    show lucia seria
    lu "Lo atrapamos antes… pero usamos muchos más datos de los necesarios."
    show elena explicando
    er "La próxima vez, recordadlo: que podamos consultar algo no significa que debamos hacerlo."
    show elena sonriente
    er "Primer caso cerrado. Mañana, a las nueve: hay otro."
    jump resultados_finales

label final_orden:
    scene bg oficina with fade
    show dani casual contento at left
    show elena casual sonriente at center
    show lucia casual sonrisa_ligera at right
    with dissolve
    er "Caso cerrado. Por los pelos: diez minutos más y se habría ido con el dinero."
    er "Pero el caso es sólido: solo hemos usado los datos del sospechoso, con orden judicial."
    show dani emocionado
    da "Y 8.000 estudiantes ni se han enterado de que existíamos."
    show elena explicando
    er "Así se trabaja: con rigor y respetando la privacidad de todos."
    show elena sonriente
    er "Primer caso cerrado. Mañana, a las nueve: hay otro."
    jump resultados_finales
