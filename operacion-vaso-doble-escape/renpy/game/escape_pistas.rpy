# Pistas graduadas del botón «Llamar a la encargada» (DISENO.md, sección 5).
# Nivel 1: dónde mirar. Nivel 2: la regla que se aplica. Nivel 3: solución casi completa.
# BORRADOR: revisar los niveles 2 y 3 al implementar cada reto (pasos 3 y 4),
# para que coincidan con los diagramas defectuosos y las piezas del editor.

define PISTAS = {
    1: (
        "Anoche alguien tiró a la papelera el ticket que imprime la máquina. Ahí está la secuencia de eventos de cada devolución.",
        "Una acción escrita tras la barra, como / abonar(1 €), se ejecuta cada vez que se dispara esa transición. Cuenta cuántas transiciones con abono recorre un solo vaso en el ticket.",
        "En el ticket, cada vaso pasa por validarVaso() y por confirmarRecogida(), y las dos transiciones abonan 1 €. Deja el abono solo en la que confirma que el vaso ha caído al depósito.",
    ),
    2: (
        "En la bandeja que hay junto a la máquina están los tres vasos de prueba del técnico. Pruébalos con las guardas de la validación.",
        "Las guardas que salen de un mismo estado con el mismo evento deben excluirse entre sí y cubrir todos los casos, también el valor límite. Evalúa cada altura en las dos guardas.",
        "Con las guardas actuales, el vaso de 8,0 cm no sale por la rama de aceptación. La aceptación debe incluir el límite, [altura >= 8 cm], y el rechazo excluirlo, [altura < 8 cm].",
    ),
    3: (
        "La pantalla de la máquina conserva el registro de la última devolución. Fíjate en cuándo se abre la compuerta y cuándo se cierra.",
        "after(...) empieza a contar al entrar en el estado de origen de su transición, no cuando ocurrió el evento anterior.",
        "El plazo se cuenta desde un estado anterior, así que la compuerta se cierra antes de tiempo. Pon after(5 s) en la transición que sale de «Esperando vaso».",
    ),
    4: (
        "La encargada dejó junto a la caja una nota con la hora de la revisión semanal.",
        "after(...) cuenta un plazo desde que se entra en un estado. at(...) dispara la transición en una fecha y hora concretas.",
        "Si guardas la programación a las 07:35, el evento actual arranca el diagnóstico en el acto y after(8 h) lo haría a las 15:35. Usa at(...) con mañana a las 08:00.",
    ),
    5: (
        "Mira el depósito por la rejilla del frontal de la máquina. Fíjate en el sensor de lleno.",
        "when(condición) se dispara una sola vez, en el instante en que la condición pasa de falsa a verdadera. Una guarda solo se evalúa cuando llega otro evento.",
        "La máquina solo comprueba [lleno] cuando entra un vaso nuevo, por eso admite uno más. Usa when(lleno) para pasar a «Lleno» en cuanto cambie el sensor.",
    ),
}
