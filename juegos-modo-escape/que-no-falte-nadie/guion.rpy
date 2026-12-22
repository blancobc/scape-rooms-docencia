# «Que no falte nadie»: presentación, diálogos, decisión final y desenlaces.

label presentacion:
    "Son las 17:30. La graduación empieza a las 18:00 y en el aula magistral solo estáis tres personas."
    show salma preocupada at a_la_izquierda with dissolve
    salma "Menos mal que sabes Java. El programa que llama a la gente al estrado se salta a personas que sí han venido."
    salma "Bruno lo cambió de madrugada para apuntar altas y bajas. Ahora está en la sala de servidores y no coge el teléfono."
    hide salma
    show ramon neutro at a_la_izquierda
    with dissolve
    ramon "Y la puerta se ha cerrado sola. La llave la tiene Bruno. Bueno, la tiene su maletín, que está aquí."
    ramon "Llevo treinta graduaciones. Si te atascas, pregúntame. Eso sí, mientras hablamos el reloj no se para."
    hide ramon with dissolve
    "Explora las salas y arregla el programa. Lo que todavía no has mirado tiene una marca que destella. Las flechas llevan a otro sitio."
    return

label llegada_servidores:
    scene expression fondo_de("sala-servidores")
    show bruno preocupado at a_la_izquierda
    with dissolve
    bruno "¡Mi maletín! O sea, ¡la puerta! Perdón. Con las prisas me lo dejé dentro."
    bruno "Hay dos cosas rotas: la llamada al estrado, en la consola, y la cadena de avisos, en el armario abierto."
    show bruno pensativo at a_la_izquierda
    bruno "Cuando estén las dos, copio el programa en una memoria y lo llevas al atril."
    hide bruno with dissolve
    return

label entrega_memoria:
    show bruno contento at a_la_izquierda with dissolve
    bruno "Llama a todo el mundo y avisa a quien toca. Toma la memoria. ¡Al atril!"
    hide bruno with dissolve
    return

label decision_final:
    show salma contenta at a_la_izquierda with dissolve
    salma "La facultad quiere usar el programa en todos sus actos, unos diez al año. ¿Dónde lo dejamos?"
    hide salma with dissolve
    call decidir("donde-ejecutar", "¿Dónde se va a ejecutar el programa?", "Un ordenador encendido gasta energía aunque no haya ningún acto. Pero el día que lo hay, el programa no puede fallar.", [
        ("servidor", "Servidor de la facultad", "El programa está siempre listo y con repuesto. A cambio, gasta energía todo el año para diez tardes."),
        ("nube", "Nube, solo los días de acto", "Solo gasta cuando se usa. A cambio, alguien tiene que acordarse de encenderlo y todo depende de la conexión."),
        ("portatil", "Portátil recuperado", "Se aprovecha un equipo que iba a retirarse y gasta muy poco. A cambio, hay que cuidarlo, y si falla no hay otro."),
    ], ods=13, datos=[
        ["", "Servidor", "Nube", "Portátil"],
        ["Consumo al año", "Unos 500 kWh", "Unos 5 kWh", "Unos 3 kWh"],
        ["Coste", "100 € al año de luz", "40 € al año", "60 € una vez, en batería y disco"],
        ["Trabajo", "Ninguno: ya lo mantiene el servicio técnico", "Encenderlo y apagarlo en cada acto", "Actualizarlo y probarlo antes de cada acto"],
        ["Si algo falla", "Hay otro servidor que lo sustituye", "Sin conexión, no funciona", "No hay repuesto"],
    ])
    return

label final_a_tiempo:
    show ramon contento at a_la_izquierda with dissolve
    ramon "Las seis menos algo y todo listo. Esto no lo había visto en treinta graduaciones."
    hide ramon
    show salma contenta at a_la_izquierda
    with dissolve
    salma "Iker, Luis, Vera, Hugo, Noa… ¡No falta nadie! Que pasen las familias."
    return

label final_prorroga:
    show ramon neutro at a_la_izquierda with dissolve
    ramon "Pasan de las seis. Tranquilidad: una graduación puntual levanta sospechas."
    hide ramon
    show salma contenta at a_la_izquierda
    with dissolve
    salma "Ha merecido la pena esperar. No falta nadie. Que pasen las familias."
    return

label final_abandono:
    show salma preocupada at a_la_izquierda with dissolve
    salma "Leeré los nombres en papel, uno a uno. Gracias por intentarlo."
    return
