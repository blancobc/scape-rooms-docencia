## registro.rpy — conecta registro_partida.py con el juego
## (adaptado de escape-room-docente). El CSV se guarda tras cada evento en
## <carpeta de guardado de Ren'Py>/registros/<PREFIJO_CSV>_<partida_id>.csv (copia de seguridad).
## Al final, en escritorio, el alumno elige dónde guardar su copia («Guardar CSV en…»,
## con el diálogo del sistema) y en la versión web se descarga con un botón.

## El registro no se puede deshacer: sin rollback no hay respuestas "borradas".
define config.rollback_enabled = False

init python:
    import json
    import os
    import registro_partida
    from pathlib import Path

    def reg():
        """Registro en curso (o None)."""
        return registro_partida.actual

    def iniciar_registro():
        anterior = registro_partida.actual
        if anterior is not None:
            anterior.terminar("interrumpida")
        carpeta = os.path.join(config.savedir or config.basedir, "registros")
        registro_partida.actual = registro_partida.Registro(carpeta, PREFIJO_CSV, modo=MODO)
        copia_csv.update(ruta="", error="", sin_dialogo=False)

    def anotar(evento, **datos):
        if reg() is not None:
            reg().anotar(evento, **datos)

    def empezar_reto(reto):
        if reg() is not None:
            reg().empezar_reto(reto)

    def cerrar_reto():
        if reg() is not None:
            reg().cerrar_reto()

    def registrar_respuesta(decision, opcion, correcta=None, texto_opcion=""):
        if reg() is not None:
            reg().respuesta(decision, opcion, correcta, texto_opcion)

    def decision_narrativa(reto, decision, opcion):
        """Elecciones sin respuesta correcta (p. ej. ODS): correcta vacía en el CSV."""
        empezar_reto(reto)
        registrar_respuesta(decision, opcion, None, opcion)

    def terminar_registro(estado="completada"):
        if reg() is not None:
            reg().terminar(estado)

    def _registro_interrumpido():
        if reg() is not None:
            reg().terminar("interrumpida")

    def _tras_cargar():
        ## Las partidas guardadas no contienen el registro (vive fuera del store).
        ## Al cargar se abre un CSV nuevo, enlazado por el alias y marcado.
        if reg() is None or reg().estado != "en_curso":
            iniciar_registro()
            if store.alias_alumno and store.alias_alumno != "anonimo":
                reg().poner_alias(store.alias_alumno)
            anotar("partida_cargada")

    config.quit_callbacks.append(_registro_interrumpido)
    config.after_load_callbacks.append(_tras_cargar)

    def descargar_csv():
        r = reg()
        nombre = os.path.basename(r.ruta)
        contenido = "﻿" + r.contenido()
        renpy.emscripten.run_script(
            "var blob = new Blob([" + json.dumps(contenido) + "], {type: 'text/csv;charset=utf-8'});"
            "var enlace = document.createElement('a');"
            "var url = URL.createObjectURL(blob); enlace.href = url;"
            "enlace.download = " + json.dumps(nombre) + ";"
            "document.body.appendChild(enlace); enlace.click(); enlace.remove();"
            "setTimeout(function(){ URL.revokeObjectURL(url); }, 1000);"
        )

    def abrir_carpeta_registros():
        r = reg()
        r.guardar()
        if not r.error:
            renpy.run(OpenURL(Path(r.carpeta).as_uri()))

    ## ---- Copia del CSV donde elija el alumno ----
    ## La copia de seguridad sigue en la carpeta de guardado de Ren'Py (difícil de
    ## encontrar); al final se ofrece guardar una copia en la carpeta que se quiera.
    ## Estado de la última copia (fuera del store: no viaja en las partidas guardadas).
    copia_csv = {"ruta": "", "error": "", "sin_dialogo": False}

    def carpetas_habituales():
        """[(nombre visible, ruta)] de Escritorio, Documentos y Descargas que existan."""
        casa = os.path.expanduser("~")
        candidatas = [
            ("Escritorio", ["Desktop", "Escritorio", os.path.join("OneDrive", "Desktop"), os.path.join("OneDrive", "Escritorio")]),
            ("Documentos", ["Documents", "Documentos", os.path.join("OneDrive", "Documents"), os.path.join("OneDrive", "Documentos")]),
            ("Descargas", ["Downloads", "Descargas"]),
        ]
        encontradas = []
        for nombre, subcarpetas in candidatas:
            for sub in subcarpetas:
                ruta = os.path.join(casa, sub)
                if os.path.isdir(ruta):
                    encontradas.append((nombre, ruta))
                    break
        return encontradas

    def copiar_csv_a(destino):
        r = reg()
        destino = os.path.normpath(destino)
        try:
            carpeta = os.path.dirname(destino)
            if carpeta:
                os.makedirs(carpeta, exist_ok=True)
            with open(destino, "w", encoding="utf-8-sig", newline="") as fichero:
                fichero.write(r.contenido())
            copia_csv["ruta"], copia_csv["error"] = destino, ""
        except OSError as exc:
            copia_csv["ruta"], copia_csv["error"] = "", "No se pudo guardar en " + destino + ": " + str(exc)
        renpy.restart_interaction()

    def guardar_csv_en_carpeta(carpeta):
        copiar_csv_a(os.path.join(carpeta, os.path.basename(reg().ruta)))

    def guardar_csv_como():
        """Diálogo «Guardar como» del sistema (tinyfiledialogs, incluido en Ren'Py)."""
        r = reg()
        r.guardar()
        habituales = carpetas_habituales()
        inicial = habituales[0][1] if habituales else os.path.expanduser("~")
        try:
            import renpy.tfd as tfd
            destino = tfd.saveFileDialog("Guardar el registro de tu partida",
                                         os.path.join(inicial, os.path.basename(r.ruta)),
                                         ["*.csv"], "Fichero CSV")
        except Exception:
            ## Sin diálogo nativo (p. ej. Linux sin zenity): se ofrecen las carpetas habituales.
            copia_csv["sin_dialogo"] = True
            renpy.restart_interaction()
            return
        if not destino:
            return
        if not destino.lower().endswith(".csv"):
            destino += ".csv"
        copiar_csv_a(destino)

    def abrir_carpeta_copia():
        renpy.run(OpenURL(Path(os.path.dirname(copia_csv["ruta"])).as_uri()))


style registro_boton is button:
    background Solid("#2a9d8f")
    hover_background Solid("#21786d")
    xpadding 28
    ypadding 14
style registro_boton_text is button_text:
    color "#ffffff"
    hover_color "#ffffff"
    size 28


screen exportar_registro():
    modal True
    add Solid("#00000088")
    frame:
        align (0.5, 0.5)
        xsize 1200
        xpadding 50
        ypadding 40
        vbox:
            spacing 22
            text "Registro de tu partida" size 44
            if renpy.emscripten:
                text "Descarga tu CSV y entrégalo donde indique tu profesor o profesora." size 28
                textbutton "Descargar CSV" action Function(descargar_csv) style "registro_boton"
            elif reg() is None:
                text "No hay registro de esta partida." size 28
            elif reg().error:
                text "No se pudo guardar el CSV. Comprueba el espacio y los permisos y vuelve a intentarlo." size 28 color "#c0392b"
                textbutton "Reintentar guardado" action Function(reg().guardar) style "registro_boton"
            else:
                text "Guarda tu CSV donde quieras y entrégalo donde indique tu profesor o profesora." size 28
                text "Incluye tus respuestas, reintentos, tiempos y encuestas." size 26
                textbutton "Guardar CSV en…" action Function(guardar_csv_como) style "registro_boton"
                if copia_csv["sin_dialogo"]:
                    text "No se pudo abrir el diálogo para elegir carpeta. Guárdalo en una de estas:" size 24
                hbox:
                    spacing 16
                    text "Guardar directamente en:" size 24 yalign 0.5
                    for _nombre, _ruta in carpetas_habituales():
                        textbutton _nombre action Function(guardar_csv_en_carpeta, _ruta) style "registro_boton"
                if copia_csv["ruta"]:
                    text "Guardado en:" size 24 color "#2a9d8f"
                    text copia_csv["ruta"] size 22 substitute False
                    textbutton "Abrir carpeta" action Function(abrir_carpeta_copia) style "registro_boton"
                if copia_csv["error"]:
                    text copia_csv["error"] size 22 color "#c0392b" substitute False
                text "Copia de seguridad automática: " + os.path.basename(reg().ruta) size 20 color "#777777" substitute False
            if renpy.emscripten or reg() is None or copia_csv["ruta"]:
                textbutton "Terminar" action Return() style "registro_boton"
            else:
                textbutton "Terminar" style "registro_boton" action Confirm(
                    "Aún no has guardado tu CSV donde puedas encontrarlo.\n¿Terminar igualmente?", Return())
