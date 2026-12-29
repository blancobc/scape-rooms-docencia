## historia.rpy — generado por twee_a_renpy.py desde 03_estructura.twee
## Completa cada TODO con el guion. Mantén los label y los saltos: reflejan la estructura validada.

define CONCEPTOS = {
    "c01": "BD, SGBD e independencia de datos",
    "c02": "Modelo relacional y claves",
    "c03": "Restricciones semánticas",
    "c04": "Tipos de datos e índices",
    "c05": "Consultas simples",
    "c06": "Consultas multitabla y agregación",
    "c07": "DDL/DML, vistas y seguridad",
    "c08": "Transacciones, procedimientos y disparadores",
}

default hub_visitado = False

label historia:
    jump inicio

label inicio:
    # Twine: Inicio  []
    # | Noche en la calle Mayor: asaltan una tienda de antigüedades y los ladrones huyen con los objetos de valor. En la comisaría el archivo es de papel, hay fichas repetidas y nadie encuentra nada. La inspectora y el agente al que todos llaman SQLman te dan la misión: montar una base de datos para cruzar pistas, testigos y sospechosos.
    # | [[Empezar|Hub]]
    scene bg comisaria with fade
    show sara detective seria at left with dissolve
    show nerea casual normal at center with dissolve
    show iker casual normal at right with dissolve

    "Calle Mayor, las 3:12 de la madrugada. Alguien ha vaciado la tienda de antigüedades de la esquina."
    sa "Tres personas, un coche y una tienda vacía. Y en este archivo no hay nada que se pueda cruzar."
    show nerea sorprendida
    ne "¿Nada? Pero si hay cajas enteras de fichas."
    show sara exasperada
    sa "Precisamente. Cada ficha dice una cosa distinta."
    show iker entusiasmado
    ik "¡Por eso hace falta una base de datos! De SQL me encargo yo. Para eso me llaman SQLman."
    sa "Te llaman así porque lo has repetido mil veces."
    ik "Y me lo he ganado. Nerea, tú haces las prácticas de Bases de Datos, ¿verdad?"
    show nerea preocupada
    ne "Sí, pero mis conocimientos son básicos. Nunca he montado una de verdad."
    show sara sonrisa_ligera
    sa "Pues hoy toca. Delincuentes, objetos robados y testigos, todo en un mismo sitio."
    ik "No hace falta pillar a nadie con las manos en la masa. Si los datos están bien, nos llevan hasta ellos."
    show sara normal
    sa "En el tablón hay casos pendientes. Ve abriéndolos: algunos dependen de otros."
    show nerea contenta
    ne "Vamos allá."
    jump hub

label hub:
    # Twine: Hub  [hub]
    # | Tablón de casos de la comisaría. Cada caso es una pieza de la base de datos y de la investigación.
    # | <<if not $vistos.includes("c01")>>[[Caso 1: el archivo en papel|C01_Escena]]<</if>>
    # | <<if not $vistos.includes("c02") and $vistos.includes("c01")>>[[Caso 2: las fichas y sus claves|C02_Escena]]<</if>>
    # | <<if not $vistos.includes("c03") and $vistos.includes("c02")>>[[Caso 3: las reglas de las fichas|C03_Escena]]<</if>>
    # | <<if not $vistos.includes("c04") and $vistos.includes("c02")>>[[Caso 4: la foto y la matrícula|C04_Escena]]<</if>>
    # | <<if not $vistos.includes("c05") and $vistos.includes("c02")>>[[Caso 5: primeras pistas|C05_Escena]]<</if>>
    # | <<if not $vistos.includes("c06") and $vistos.includes("c05")>>[[Caso 6: cruzar testigos y objetos|C06_Escena]]<</if>>
    # | <<if not $vistos.includes("c07") and $vistos.includes("c03") and $vistos.includes("c05")>>[[Caso 7: testigos protegidos|C07_Escena]]<</if>>
    # | <<if not $vistos.includes("c08") and $vistos.includes("c03")>>[[Caso 8: el traslado del detenido|C08_Escena]]<</if>>
    # | <<if $vistos.includesAll("c01","c02","c03","c04","c05","c06","c07","c08")>>[[Reunir al equipo para detener a los ladrones|Puerta]]<</if>>
    scene bg comisaria
    show sara detective normal at left

    if todos_vistos(['c01', 'c02', 'c03', 'c04', 'c05', 'c06', 'c07', 'c08']):
        show sara sonrisa_ligera
        sa "Ya está todo. Hay que decidir qué hacemos con los datos."
        jump puerta

    ## Los dos primeros casos van en cadena (solo hay uno disponible cada vez)
    ## La frase de Sara se muestra junto a las opciones, en la misma pantalla
    if not hub_visitado:
        $ hub_visitado = True
        $ hub_frase = "Este es el tablón de casos. Cada uno es una pieza de la base de datos. Empezamos por el primero."
    elif not visto("c02"):
        $ hub_frase = "El siguiente caso depende del que acabas de cerrar. Es el único que puedes abrir ahora."
    else:
        $ hub_frase = "Los que no puedes abrir aún esperan a que termines otro. ¿Qué caso abres?"

    menu:
        sa "[hub_frase]"
        "Caso 1: el archivo en papel" if not visto("c01"):
            jump c01_escena
        "Caso 2: las fichas y sus claves" if not visto("c02") and visto("c01"):
            jump c02_escena
        "Caso 3: las reglas de las fichas" if not visto("c03") and visto("c02"):
            jump c03_escena
        "Caso 4: la foto y la matrícula" if not visto("c04") and visto("c02"):
            jump c04_escena
        "Caso 5: primeras pistas" if not visto("c05") and visto("c02"):
            jump c05_escena
        "Caso 6: cruzar testigos y objetos" if not visto("c06") and visto("c05"):
            jump c06_escena
        "Caso 7: testigos protegidos" if not visto("c07") and visto("c03") and visto("c05"):
            jump c07_escena
        "Caso 8: el traslado del detenido" if not visto("c08") and visto("c03"):
            jump c08_escena

label c01_escena:
    $ marcar_concepto("c01")
    scene bg oficina with fade
    show sara detective seria at left with dissolve
    show iker casual normal at right with dissolve

    sa "Mira esto. Marga Salas aparece en tres fichas, con tres teléfonos distintos. ¿Cuál es el bueno?"
    show iker agobiado
    ik "Ninguno es seguro. Cada ficha se rellenó por separado. Con una base de datos, Marga tendría una sola."
    show sara exasperada
    sa "Llevamos años con las fichas. ¿Por qué tendría que cambiar?"
    jump c01_p1

label c01_p1:
    show sara normal
    call pregunta(
        pid="c01_p1",
        concepto="c01",
        enunciado="Sara duda de que merezca la pena cambiar el archivo en papel. ¿Cuál es una razón real para usar una base de datos?",
        opciones=[
            "Garantizar la integridad semántica y la consistencia: los datos cumplen las reglas del problema y no se contradicen.",  # A (correcta)
            "Visualizar la información en forma de tabla.",  # B
            "Usar técnicas de compresión eficientes para que los datos ocupen menos.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. La base de datos hace cumplir las reglas y evita que Marga tenga tres versiones contradictorias.",
            "Una hoja de cálculo también muestra tablas y no evita fichas contradictorias.",
            "La compresión persigue optimizar el espacio de almacenamiento, no resuelve datos duplicados ni contradictorios.",
        ],
        pista="Piensa en qué falla cuando una misma persona tiene tres fichas distintas.",
        explicacion="Una base de datos se justifica por garantizar la integridad semántica (los datos cumplen las reglas del problema) y la consistencia (no se contradicen), además de la concurrencia y la seguridad.",
        quien=sa,
    )
    jump c01_p2

label c01_p2:
    show iker normal
    ik "Otra cosa: el servidor se está quedando sin disco."
    call pregunta(
        pid="c01_p2",
        concepto="c01",
        enunciado="El servidor de la comisaría se queda sin disco y se añade uno nuevo para guardar la base de datos. ¿Qué propiedad permite que las aplicaciones de consulta sigan funcionando sin tocarlas?",
        opciones=[
            "La independencia física de los datos: se cambia el almacenamiento sin tocar las aplicaciones.",  # A (correcta)
            "La independencia lógica de los datos, porque añadir un disco cambia el esquema.",  # B
            "La integridad referencial, que revisa que las claves ajenas sigan existiendo.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Cambia el nivel interno y el resto no se entera.",
            "Añadir un disco no cambia el esquema. La independencia lógica es la que permite añadir una tabla o un atributo sin tocar las aplicaciones.",
            "La integridad referencial vigila los enlaces entre tablas, no dónde se guardan los datos.",
        ],
        pista="Fíjate en qué cambia: el esquema de tablas o el sitio donde se guardan los ficheros.",
        explicacion="Independencia física: se cambia el nivel interno (discos, índices, particiones) sin tocar el nivel conceptual ni las aplicaciones. Independencia lógica: se cambia el esquema conceptual (por ejemplo, una tabla o un atributo nuevo) sin tocar las vistas ni las aplicaciones.",
        quien=ik,
    )
    show sara normal
    sa "Vale, me has convencido. Primera pieza lista."
    jump hub

label c02_escena:
    $ marcar_concepto("c02")
    scene bg sala reuniones with fade
    show nerea casual concentrada at left with dissolve
    show iker casual normal at right with dissolve

    ne "Empiezo con tres tablas: delincuentes, testigos y casos."
    ik "Bien. Pero cada fila necesita algo que la identifique sin dudas: la clave primaria."
    jump c02_p1

label c02_p1:
    show iker entusiasmado
    ik "Un delincuente puede estar en varios casos, y un caso tiene varios delincuentes. Para registrarlo creamos la tabla participaciones, con clave primaria formada por delincuente y caso."
    ik "Primero, la tabla participaciones."
    show iker normal
    call pregunta(
        pid="c02_p1",
        concepto="c02",
        enunciado="En la tabla participaciones, ¿qué impide esa clave primaria formada por delincuente y caso?",
        opciones=[
            "Que se repita la misma pareja delincuente-caso.",  # A (correcta)
            "Que un mismo delincuente aparezca en más de un caso.",  # B
            "Que un mismo caso tenga más de un delincuente.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. La clave compuesta funciona como una unidad: no se repite la pareja.",
            "Un delincuente puede aparecer en varios casos. Lo que no se repite es la pareja completa.",
            "Un caso puede tener varios delincuentes. Solo se impide repetir la pareja.",
        ],
        pista="La clave compuesta se comprueba como un todo, no columna por columna.",
        explicacion="Una clave primaria de varias columnas impide repetir la combinación completa. Cada valor por separado sí puede repetirse.",
        quien=ik,
    )
    jump c02_p2

label c02_p2:
    show nerea preocupada
    ne "Ahora olvidemos participaciones y miremos otra tabla: testigos. Cada fila de testigos tiene una columna idcaso que apunta a la tabla casos."
    ne "Pero a veces llega un testigo y aún no sabemos de qué caso es."
    show nerea concentrada
    call pregunta(
        pid="c02_p2",
        concepto="c02",
        enunciado="En la tabla testigos, ¿cuál de estas afirmaciones sobre la clave ajena idcaso es correcta?",
        opciones=[
            "Puede ser nula si el testigo aún no tiene caso, pero si tiene valor, ese caso debe existir.",  # A (correcta)
            "Debe ser única en la tabla de testigos para no repetir caso.",  # B
            "No puede referirse a la clave primaria de otra tabla.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Una clave ajena admite nulos salvo que se declare NOT NULL, y si tiene valor debe coincidir con una clave de la tabla referenciada.",
            "Varios testigos pueden pertenecer al mismo caso. La clave ajena no tiene por qué ser única.",
            "Justo para eso sirve: una clave ajena apunta a una clave candidata de otra tabla, normalmente su clave primaria.",
        ],
        pista="Piensa en el testigo que acaba de llegar y aún no está asociado a ningún caso.",
        explicacion="Una clave ajena es un conjunto de atributos cuyos valores deben coincidir con los de una clave candidata de la tabla referenciada. Puede tener nulos, salvo que sea NOT NULL, y no tiene por qué ser única.",
        quien=ne,
    )
    show iker entusiasmado
    ik "Ya tenemos el esqueleto: tablas, claves y enlaces. Con esto se abren más casos en el tablón."
    jump hub

label c03_escena:
    $ marcar_concepto("c03")
    scene bg sala interrogatorio with fade
    show sara detective seria at left with dissolve
    show nerea casual preocupada at right with dissolve

    show sara exasperada
    sa "Esto es un desastre. Dos delincuentes con el mismo DNI, un objeto robado valorado en menos cuatro mil euros y un testigo de un caso que no existe."
    show nerea concentrada
    ne "Una base de datos puede impedir todo eso. Solo hay que declarar las reglas."
    jump c03_p1

label c03_p1:
    show sara seria
    call pregunta(
        pid="c03_p1",
        concepto="c03",
        enunciado="Dos delincuentes han quedado registrados con el mismo DNI. Para que no vuelva a pasar, sin que el DNI sea la clave primaria, ¿qué restricción declaras sobre esa columna?",
        opciones=[
            "UNIQUE",  # A (correcta)
            "NOT NULL",  # B
            "CHECK",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. UNIQUE impide repetidos y permite declarar claves alternativas.",
            "NOT NULL solo obliga a que haya un valor. Dos filas pueden tener el mismo.",
            "CHECK evalúa una condición sobre la propia fila. No compara con las demás filas.",
        ],
        pista="Necesitas comparar el valor con el de todas las demás filas.",
        explicacion="UNIQUE impide que se repitan los valores de una o varias columnas y sirve para las claves alternativas. NOT NULL solo obliga a que haya valor, y CHECK evalúa una condición dentro de cada fila.",
        quien=sa,
    )
    jump c03_p2

label c03_p2:
    sa "Otra regla: quien es sospechoso en un caso no puede declarar como testigo en ese mismo caso."
    call pregunta(
        pid="c03_p2",
        concepto="c03",
        enunciado="¿Cómo se garantiza esa regla?",
        opciones=[
            "Con un disparador, porque compara datos de dos tablas y la estructura por sí sola no basta.",  # A (correcta)
            "Con un CHECK en la tabla de testigos.",  # B
            "Con una clave ajena de testigos a delincuentes.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Las reglas de exclusión entre tablas se programan con un disparador.",
            "CHECK está pensado para condiciones sobre la propia fila, no para consultar otras tablas.",
            "La clave ajena exige que el valor exista en la otra tabla. Es lo contrario de excluir.",
        ],
        pista="Piensa si la regla compara dos tablas y si UNIQUE, CHECK o FOREIGN KEY pueden expresarlo.",
        explicacion="La unicidad, los valores requeridos, las claves ajenas y el CHECK de fila se controlan por estructura. Una regla de exclusión entre tablas no siempre se puede declarar así y se programa con un disparador.",
        quien=sa,
    )
    show nerea contenta
    ne "Con estas reglas, los datos incorrectos ya no entran."
    jump hub

label c04_escena:
    $ marcar_concepto("c04")
    scene bg taller mecanico with fade
    show miguel repartidor confundido at left with dissolve
    show iker casual normal at right with dissolve

    mi "Yo estaba repartiendo un paquete y vi el coche: una furgoneta gris. Me quedé con la matrícula... creo."
    show iker entusiasmado
    ik "Perfecto. Hay que guardar la matrícula, la foto del sospechoso y el valor de los objetos. Pero cada dato necesita el tipo adecuado."
    jump c04_p1

label c04_p1:
    show iker normal
    call pregunta(
        pid="c04_p1",
        concepto="c04",
        enunciado="Queremos guardar la foto de cada sospechoso en la base de datos. ¿Qué tipo de dato usas?",
        opciones=[
            "VARBINARY",  # A (correcta)
            "VARCHAR",  # B
            "TEXT",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Una imagen es una secuencia de bytes y se guarda con un tipo binario.",
            "VARCHAR guarda texto, no los bytes de una imagen.",
            "TEXT sirve para texto largo, pero sigue siendo texto.",
        ],
        pista="Una imagen es una secuencia de bytes, no de caracteres.",
        explicacion="Para imágenes y otros ficheros se usan tipos binarios, como VARBINARY o los tipos de objeto grande (BLOB). El tipo se elige según la información que se va a guardar y el uso que se le dará.",
        quien=ik,
    )
    jump c04_p2

label c04_p2:
    show miguel contento
    mi "Los agentes mirarán la matrícula a cada rato. Casi nunca cambiarán los vehículos que ya estén anotados."
    call pregunta(
        pid="c04_p2",
        concepto="c04",
        enunciado="La tabla de vehículos tiene cientos de miles de filas. ¿Qué haces para que las búsquedas por matrícula sean ágiles?",
        opciones=[
            "Crear un índice sobre la matrícula: acelera las búsquedas, aunque encarece un poco las actualizaciones.",  # A (correcta)
            "No crear ningún índice, porque un índice solo sirve para impedir valores repetidos.",  # B
            "Crear un índice sobre todas las columnas por si acaso.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Aquí se busca mucho y se modifica poco, así que compensa.",
            "Un índice también sirve para buscar más rápido, además de garantizar la unicidad.",
            "Demasiados índices ocupan espacio y ralentizan las inserciones y las actualizaciones.",
        ],
        pista="Se busca mucho y se modifica poco.",
        explicacion="Un índice es una estructura adicional que agiliza las búsquedas y puede garantizar la unicidad, a costa de una sobrecarga en las actualizaciones. Conviene sobre las columnas más consultadas y sobre las claves ajenas.",
        quien=ik,
    )
    show miguel confundido
    mi "¿Eso era todo? Yo solo quería entregar mi paquete."
    show iker entusiasmado
    ik "Gracias, Miguel. Con la matrícula ya tenemos por dónde tirar."
    jump hub

label c05_escena:
    $ marcar_concepto("c05")
    scene bg callejon noche with fade
    show nerea casual concentrada at left with dissolve
    show miguel repartidor normal at right with dissolve

    ne "La base de datos ya tiene datos. Ahora toca preguntarles cosas con SELECT."
    mi "Yo me acuerdo de algo. Uno de ellos no dejó ningún teléfono cuando lo ficharon."
    jump c05_p1

label c05_p1:
    call pregunta(
        pid="c05_p1",
        concepto="c05",
        enunciado="Quieres los delincuentes de los que no hay teléfono registrado. ¿Qué condición escribes en el WHERE?",
        opciones=[
            "WHERE telefono IS NULL",  # A (correcta)
            "WHERE telefono = NULL",  # B
            "WHERE telefono = ''",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Un nulo se detecta con IS NULL.",
            "Comparar con = NULL nunca es verdadero, ni siquiera cuando el teléfono es nulo.",
            "Una cadena vacía no es lo mismo que un nulo. Un nulo significa sin valor.",
        ],
        pista="NULL significa sin valor y se comprueba con un operador propio.",
        explicacion="Un valor nulo no es igual a nada, ni siquiera a otro nulo. Para detectarlo se usa IS NULL, y para lo contrario IS NOT NULL.",
        quien=ne,
    )
    jump c05_p2

label c05_p2:
    show miguel emocionado
    mi "Y otra cosa: el nombre del ladrón empezaba por una letra entre la M y la P. ¡Eso sí lo recuerdo!"
    show miguel normal
    call pregunta(
        pid="c05_p2",
        concepto="c05",
        enunciado="¿Qué condición selecciona los nombres que empiezan por una letra entre la M y la P, ambas incluidas?",
        opciones=[
            "WHERE nombre LIKE '[[M-P]%'",  # A (correcta)
            "WHERE nombre LIKE 'M-P*'",  # B
            "WHERE nombre BETWEEN 'M' AND 'P'",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Entre corchetes va el rango de letras y el porcentaje significa cualquier cosa después.",
            "El asterisco es un comodín de Access.",
            "BETWEEN compara la cadena completa: Pedro es mayor que P, así que se quedaría fuera.",
        ],
        pista="Un rango de letras al principio del nombre se escribe con corchetes y un comodín detrás.",
        explicacion="LIKE permite buscar patrones: el porcentaje sustituye a cualquier cadena y el rango entre corchetes a una letra entre la M y la P. BETWEEN compara el valor completo, así que dejaría fuera los nombres que empiezan por P y son más largos que una letra.",
        quien=ne,
    )
    show nerea contenta
    ne "Con estos dos filtros ya tenemos una lista corta de sospechosos."
    jump hub

label c06_escena:
    $ marcar_concepto("c06")
    scene bg calle comercial with fade
    show sara detective seria at left with dissolve
    show nerea casual concentrada at right with dissolve

    sa "Tenemos delincuentes, declaraciones de testigos y objetos robados. Cada dato está en una tabla distinta."
    ne "Hay que cruzarlas. Y no quiero perder nada por el camino."
    jump c06_p1

label c06_p1:
    call pregunta(
        pid="c06_p1",
        concepto="c06",
        enunciado="Las tablas delincuentes y declaraciones se enlazan por el identificador del delincuente. Quieres ver todos los delincuentes, con su declaración si la tienen, y también los que no tienen ninguna. ¿Qué unión usas?",
        opciones=[
            "delincuentes LEFT JOIN declaraciones",  # A (correcta)
            "delincuentes INNER JOIN declaraciones",  # B
            "delincuentes UNION declaraciones",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Conserva todos los delincuentes y deja en nulo los datos de la declaración cuando no la hay.",
            "Solo devuelve los delincuentes que tienen pareja en declaraciones. Los que no tienen testigo desaparecen.",
            "UNION apila los resultados de dos consultas con las mismas columnas. No empareja filas por una condición.",
        ],
        pista="¿Qué pasa con un delincuente sin ninguna declaración cuando solo se devuelven las filas emparejadas?",
        explicacion="INNER JOIN devuelve solo las filas con pareja en las dos tablas. LEFT JOIN conserva todas las filas de la tabla de la izquierda y rellena con nulos lo que no tiene pareja. UNION no relaciona tablas: junta resultados.",
        quien=sa,
    )
    jump c06_p2

label c06_p2:
    show sara sonrisa_ligera
    sa "Bien. Ahora lo que de verdad me interesa: qué bandas han robado más de un objeto."
    show sara seria
    call pregunta(
        pid="c06_p2",
        concepto="c06",
        enunciado="La tabla objetos_robados tiene una columna banda. ¿Qué consulta devuelve las bandas con más de un objeto robado?",
        opciones=[
            "SELECT banda, COUNT(*) FROM objetos_robados GROUP BY banda HAVING COUNT(*) > 1",  # A (correcta)
            "SELECT banda, COUNT(*) FROM objetos_robados WHERE COUNT(*) > 1 GROUP BY banda",  # B
            "SELECT banda FROM objetos_robados HAVING COUNT(*) > 1",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. GROUP BY forma los grupos y HAVING filtra los grupos.",
            "WHERE filtra filas antes de agrupar y no admite agregados. Para filtrar grupos se usa HAVING.",
            "Sin GROUP BY no hay grupos que filtrar, y la consulta no se puede ejecutar así.",
        ],
        pista="Primero se agrupan las filas por banda y después se filtran los grupos.",
        explicacion="GROUP BY agrupa las filas, los agregados como COUNT resumen cada grupo y HAVING filtra los grupos. WHERE filtra filas individuales y se ejecuta antes de agrupar.",
        quien=sa,
    )
    show nerea contenta
    ne "Dos bandas con más de un objeto. Ya sabemos a quién seguir."
    jump hub

label c07_escena:
    $ marcar_concepto("c07")
    scene bg sala servidores with fade
    show miguel repartidor avergonzado at left with dissolve
    show iker casual normal at right with dissolve

    mi "Si cuento todo lo que vi, ¿saldrán mi nombre y mi dirección en la base de datos? Me da un poco de miedo."
    ik "Tranquilo. Crearemos una vista que oculte tus datos personales. Y con WITH CHECK OPTION, nadie podrá meter por ella filas que luego no vería."
    show iker pensativo
    ik "Proteger a los testigos también es parte de hacer bien la justicia."
    jump c07_p1

label c07_p1:
    show iker normal
    call pregunta(
        pid="c07_p1",
        concepto="c07",
        enunciado="El agente de otra comisaría solo debe ver a los testigos sin datos personales, a través de la vista. ¿Qué permiso concedes?",
        opciones=[
            "Permiso de lectura (SELECT) sobre la vista y ninguno sobre la tabla de testigos.",  # A (correcta)
            "Permiso de lectura sobre la tabla y confiar en que no mire las columnas personales.",  # B
            "Copiar cada noche la tabla de testigos a otra base de datos, sin las columnas personales.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Solo podrá ver las columnas que la vista incluye.",
            "Con acceso a la tabla puede consultar todas las columnas. La seguridad no puede depender de la buena voluntad.",
            "La copia puede quedar desactualizada y se duplican los datos. Una vista siempre refleja los datos actuales.",
        ],
        pista="El permiso se concede sobre aquello que el usuario debe poder consultar y nada más.",
        explicacion="Una vista es una consulta guardada que ofrece una perspectiva de los datos. Si se concede el permiso solo sobre la vista, el usuario no puede acceder a las columnas de la tabla que la vista no incluye.",
        quien=ik,
    )
    jump c07_p2

label c07_p2:
    show iker entusiasmado
    ik "Ahora toca marcar qué testigos están protegidos. Hay que añadir una columna protegido a la tabla testigos, que ya existe y tiene datos."
    show iker normal
    call pregunta(
        pid="c07_p2",
        concepto="c07",
        enunciado="¿Qué instrucción usas para añadir esa columna?",
        opciones=[
            "ALTER TABLE testigos ADD protegido bit",  # A (correcta)
            "UPDATE testigos ADD protegido bit",  # B
            "MODIFY TABLE testigos ADD protegido bit",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. ALTER TABLE modifica el esquema de una tabla que ya existe.",
            "UPDATE modifica los datos de las filas, no la estructura de la tabla.",
            "MODIFY no existe en SQL para cambiar el esquema.",
        ],
        pista="Es un cambio en la estructura de la tabla, no en sus datos.",
        explicacion="Para cambiar el esquema se usa ALTER TABLE, por ejemplo con ADD para añadir una columna. UPDATE cambia los datos de las filas, y DROP TABLE elimina la tabla entera.",
        quien=ik,
    )
    show miguel contento
    mi "Entonces nadie sabrá que fui yo. Me quedo más tranquilo."
    jump hub

label c08_escena:
    $ marcar_concepto("c08")
    scene bg comisaria with fade
    show sara detective seria at left with dissolve
    show iker casual normal at right with dissolve

    ik "Hay que trasladar al detenido a otra celda. Son dos pasos: cambiar su celda y apuntar el traslado en el registro."
    sa "Si falla el segundo, no puede quedar hecho solo el primero."
    jump c08_p1

label c08_p1:
    call pregunta(
        pid="c08_p1",
        concepto="c08",
        enunciado="¿Cómo garantizas que los dos pasos se hagan juntos o no se haga ninguno?",
        opciones=[
            "Agruparlos en una transacción: si uno falla, se deshace todo con ROLLBACK.",  # A (correcta)
            "Ejecutar los dos UPDATE seguidos y, si el segundo falla, repetirlo más tarde.",  # B
            "Usar una transacción solo para el primer paso, porque el segundo es solo un registro.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Una transacción se confirma entera o se deshace entera.",
            "Mientras tanto la base de datos queda a medias: el detenido ya cambió de celda y el traslado no consta.",
            "Los dos pasos deben formar una única unidad. Si el registro falla, también hay que deshacer el cambio de celda.",
        ],
        pista="Los dos pasos deben considerarse uno solo: o se hacen los dos o no se hace ninguno.",
        explicacion="Una transacción es un conjunto de instrucciones SQL que se trata como una unidad. Si todo va bien se confirma con COMMIT, y si algo falla se deshace con ROLLBACK.",
        quien=sa,
    )
    jump c08_p2

label c08_p2:
    show iker entusiasmado
    ik "Queremos que cada vez que el detenido sea cambiado de celda se apunte automáticamente en una tabla de auditoría, sin que dependa de que alguien se acuerde."
    show iker normal
    call pregunta(
        pid="c08_p2",
        concepto="c08",
        enunciado="¿Qué usas para conseguirlo?",
        opciones=[
            "Un disparador sobre la tabla de detenidos, que se ejecuta solo ante la modificación.",  # A (correcta)
            "Un procedimiento almacenado que cada agente debe acordarse de ejecutar con EXEC.",  # B
            "Una vista sobre la tabla de detenidos.",  # C
        ],
        correcta=0,
        feedback=[
            "Eso es. Un disparador se activa automáticamente con INSERT, UPDATE o DELETE.",
            "Un procedimiento solo se ejecuta cuando alguien lo llama. Si se olvida, no queda registro.",
            "Una vista es una consulta guardada y no ejecuta acciones por sí sola.",
        ],
        pista="Debe ocurrir solo, sin que nadie lo llame.",
        explicacion="Un disparador se ejecuta automáticamente cuando se inserta, actualiza o borra una fila de la tabla. Un procedimiento almacenado se ejecuta con EXEC cuando alguien lo invoca.",
        quien=ik,
    )
    show sara sonrisa_ligera
    sa "Con esto, la base de datos funciona de verdad."
    show iker entusiasmado
    ik "Falta lo importante: detener a los ladrones."
    jump hub

label puerta:
    scene bg sala reuniones with fade
    show sara detective seria at left with dissolve
    show nerea casual normal at center with dissolve
    show iker casual agobiado at right with dissolve

    sa "Hemos cruzado las pistas y la banda está localizada. Una periodista del diario local nos pide información sobre los sospechosos."
    show sara normal
    sa "Si la ciudad sabe a quién buscamos, quizá aparezcan más testigos. Ojo: según su fecha de nacimiento, uno de ellos tiene 17 años."
    ik "Aún no hay sentencia, son solo sospechosos. Nada de nombres ni DNI, ni siquiera enmascarado. Como mucho, iniciales, edad y delito."
    show sara seria
    sa "Tú has montado la base de datos. ¿Qué vista le preparamos a la periodista?"
    jump ods_decision

label ods_decision:
    menu:
        "Piensa en las consecuencias antes de elegir. Tu decisión no puntúa, pero queda registrada."
        "Todos los sospechosos, con iniciales, edad y delito":
            $ decision_narrativa("ods", "ods_publicacion", "todos")
            jump final_completa
        "Solo los adultos, con iniciales, edad y delito":
            $ decision_narrativa("ods", "ods_publicacion", "adultos")
            jump final_vista

label final_completa:
    scene bg plaza ciudad with fade
    show sara detective sonrisa_ligera at left with dissolve
    show nerea casual contenta at center with dissolve
    show iker casual entusiasmado at right with dissolve

    "El diario publica las iniciales y la edad de todos. En el barrio no tardan en reconocer al chico de 17 años."
    sa "Hemos detenido a la banda, pero hemos señalado a un menor."
    ik "Sin nombre ni DNI, y aun así lo han identificado. Con un menor no se publica ningún dato que permita reconocerlo."
    show nerea normal
    ne "Quitar el nombre no basta para anonimizar. Había que excluir esa fila de la vista."
    "Fin del caso."
    jump resultados_finales

label final_vista:
    scene bg plaza ciudad with fade
    show sara detective sonrisa_ligera at left with dissolve
    show nerea casual contenta at center with dissolve
    show iker casual entusiasmado at right with dissolve

    "El diario publica los datos de los adultos y nada del menor. El testigo tarda más en aparecer, pero finalmente se detiene a la banda."
    sa "Ha costado un poco más, pero no hemos expuesto a ningún menor."
    ik "Y los nombres y los DNI siguen protegidos dentro de la base de datos."
    show nerea normal
    ne "Una vista con las columnas justas y WHERE fecha_nacimiento <= DATEADD(year, -18, GETDATE()): privacidad desde el diseño."
    "Fin del caso."
    jump resultados_finales
