# Tipo `escribir`: uno o varios campos.

init python:
    CARACTERES = {"numero": "0123456789,.-", "hora": "0123456789:."}

    def campo_siguiente(paso, actual):
        ids = [c["id"] for c in paso["campos"]]
        return ids[(ids.index(actual) + 1) % len(ids)]

screen respuesta_escribir(paso):
    $ activo = hueco_activo or paso["campos"][0]["id"]
    for campo in paso["campos"]:
        $ mal = esta_mal(paso, campo["id"])
        $ fondo_activo = COLOR_MAL_ACTIVO if mal else COLOR_ACENTO
        $ longitud = campo.get("longitud", 20)
        $ ancho_campo = min(420, 60 + 19 * longitud)
        hbox:
            spacing 12
            if campo.get("etiqueta"):
                text tx(campo["etiqueta"]) size 22 min_width 180 xmaximum 180 yalign 0.5
            button:
                id ("campo_" + campo["id"])
                xsize ancho_campo
                ysize 54
                padding (14, 8)
                background Solid(fondo_activo if activo == campo["id"] else COLOR_MAL if mal else "#173b41")
                hover_background Solid(fondo_activo if activo == campo["id"] else "#a84040" if mal else "#316760")
                foreground (sello_mal(paso, campo["id"], COLOR_FONDO if activo == campo["id"] else COLOR_TEXTO) if mal else None)
                action SetVariable("hueco_activo", campo["id"])
                if activo == campo["id"]:
                    input:
                        value DictInputValue(respuesta_paso, campo["id"])
                        length longitud
                        allow CARACTERES.get(campo.get("formato"))
                        copypaste True
                        size 26
                        color COLOR_FONDO
                        yalign 0.5
                else:
                    text tal_cual(respuesta_paso.get(campo["id"], "")) size 26 yalign 0.5
            if campo.get("unidad"):
                text tx(campo["unidad"]) size 24 yalign 0.5
    if len(paso["campos"]) > 1:
        text "Pulsa un campo, o el tabulador, para cambiar de uno a otro." size 17 color COLOR_ACENTO
        key "K_TAB" action SetVariable("hueco_activo", campo_siguiente(paso, activo))
