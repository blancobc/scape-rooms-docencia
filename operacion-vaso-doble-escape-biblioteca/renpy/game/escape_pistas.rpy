# Pistas graduadas del botón «Llamar a la encargada» (DISENO.md, sección 5).
# Nivel 1: dónde mirar. Nivel 2: la regla que se aplica. Nivel 3: solución casi completa.
# Coinciden con los diagramas defectuosos y las piezas del editor de cada reto (escape_retoN.rpy).

define PISTAS = {
    1: (
        "Anoche alguien tiró a la papelera el ticket que imprime la máquina. Ahí está la secuencia de eventos de cada devolución.",
        "Una acción escrita tras la barra, como / abonar(1 €), se ejecuta cada vez que se dispara esa transición. Cuenta cuántas transiciones con abono recorre un solo vaso en el ticket.",
        "En el ticket, cada vaso pasa por validarVaso() y por confirmarRecogida(), y las dos transiciones abonan 1 €. Deja el abono solo en la que confirma que el vaso ha caído al depósito.",
    ),
    2: (
        "En la bandeja que hay junto a la máquina están los tres vasos de prueba del técnico. Estúdialos con las guardas de la validación.",
        "Las guardas que salen de un mismo estado con el mismo evento deben excluirse entre sí y cubrir todos los casos, también el valor límite. Evalúa cada altura en las dos guardas.",
        "Ahora el vaso de 8,0 cm cumple las dos guardas. La aceptación debe incluir el límite, [altura ≥ 8], y el rechazo excluirlo, [altura < 8].",
    ),
    3: (
        "La pantalla de la máquina conserva el registro de la última devolución. Compáralo con el temporizador instalado.",
        "after(...) empieza a contar al entrar en el estado de origen de su transición. Su parámetro es el plazo que espera.",
        "Con after(0 s) la compuerta se cierra en el mismo instante en que se abre. Deja el after en «Esperando vaso» con un plazo de 5 s.",
    ),
    4: (
        "La encargada dejó en el mostrador una nota con la hora de la revisión semanal.",
        "Una transición sin evento se dispara nada más entrar en su estado. after(...) cuenta un plazo; at(...) espera a una fecha y hora concretas.",
        "Ahora la revisión arranca nada más guardar. after(8 h) la llevaría a las 15:35 y at(08:00) a la apertura de hoy. Usa at(mañana 08:00).",
    ),
    5: (
        "Mira el depósito por la rejilla del frontal de la máquina y consulta el registro del sensor de lleno.",
        "when(condición) se dispara en el instante en que la condición pasa de falsa a verdadera. Una guarda solo se comprueba cuando llega el evento de su transición.",
        "La guarda [depositoLleno] espera a que llegue comprobarCapacidad(), así que entra un vaso más. Usa when(depositoLleno).",
    ),
}
