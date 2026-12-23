init python:
    def filas_csv(**filtro):
        return [f for f in registro_actual.filas if all(str(f[k]) == str(v) for k, v in filtro.items())]

testcase default:
    $ guarda.sin_espera = True
    pause 0.3
    screenshot "00-menu.png"
    click "Créditos"
    click "Cerrar"
    click "Empezar"
    type "ana7"
    click "Continuar"
    # Preselección pedida por el juego: se puede seguir sin tocar nada.
    click "Siguiente"
    advance until screen "sala"
    assert eval (registro_actual.alias == "ana7" and all(f["alias"] == "ana7" for f in registro_actual.filas))
    assert eval (partida.inventario == ["linterna"] and not renpy.get_screen("reloj_hud"))
    pause 0.6
    screenshot "01-sala.png"

    # Llave antes de tiempo: la puerta no se abre con retos pendientes.
    click id "zona_estante"
    advance until screen "sala"
    click id "zona_puerta"
    pause 0.3
    screenshot "02-pendiente.png"
    advance until screen "sala"
    assert eval (partida.sala == "cuarto-tecnico" and len(filas_csv(evento="cerradura", decision="pendiente")) == 1)
    click id "zona_valvula"
    advance until screen "sala"

    # Colocar: primero sin el objeto; después desaparece del inventario y aparece en la sala.
    click id "zona_cuadro-electrico"
    pause 0.6
    click id "zona_fusible"
    advance until screen "sala"
    assert eval ("hueco" not in partida.cerraduras and not partida.capas())
    screenshot "03-hueco.png"
    click id "salida"
    pause 0.6
    click id "zona_caja"
    pause 0.2
    advance
    pause 0.3
    screenshot "04-dialogo.png"
    advance until screen "sala"
    click id "zona_cuadro-electrico"
    pause 0.6
    click id "zona_fusible"
    advance until screen "sala"
    pause 0.3
    screenshot "05-colocado.png"
    assert eval ("fusible" not in partida.inventario and [c["id"] for c in partida.capas()] == ["fusible-cuadro"])

    click id "zona_pantalla"
    advance until screen "reto"
    pause 0.3
    screenshot "06-imagen.png"
    type "4"
    click "Comprobar"
    click "Seguir"
    advance until screen "tarjeta"
    pause 0.3
    screenshot "07-sala-completada.png"
    click "Seguir"
    assert eval (partida.salas_completas == {"cuarto-tecnico"} and len(partida.notas) == 1)
    click id "pedir_ayuda"
    pause 0.3
    screenshot "08-pistas-sin-reloj.png"
    click "Cerrar"

    # La misma llave abre ahora la puerta. Se puede ir y volver.
    click id "salida"
    pause 0.6
    click id "zona_puerta"
    advance until screen "sala"
    assert eval (partida.sala == "archivo")
    pause 0.6
    click id "zona_puerta"
    pause 0.6
    assert eval (partida.sala == "cuarto-tecnico")
    click id "zona_puerta"
    pause 0.6
    click id "zona_lector"
    pause 0.3
    screenshot "09-codigo.png"
    type "25:00"
    click "Comprobar"
    assert eval (len(filas_csv(evento="respuesta", reto="horas")) == 0)
    keysym "K_BACKSPACE" repeat 5
    type "10.05"
    click "Comprobar"
    click "Seguir"
    advance until screen "tarjeta"
    click "Responder encuesta final"
    click "Siguiente"
    pause 0.3
    screenshot "10-preseleccion.png"
    click "Siguiente"
    pause 0.3
    screenshot "11-sin-presion.png"
    assert eval (len(ENCUESTAS["escape"]) == 1)
    click "Continuar"
    pause 0.3
    assert eval (registro_actual.estado == "completada")
    assert eval (len(filas_csv(evento="final", opcion="completado")) == 1)
    assert eval (all(f["reloj_restante_s"] == "" for f in registro_actual.filas))
    assert eval (len(filas_csv(evento="penalizacion")) == 0)
    assert eval (filas_csv(evento="respuesta", reto="horas")[0]["opcion"] == "c1=10:05:00")
    assert eval ({f["objeto"] for f in filas_csv(evento="explorar")} >= {"cuarto-tecnico.puerta", "archivo.puerta"})
