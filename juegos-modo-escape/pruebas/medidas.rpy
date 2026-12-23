# Compara las cuentas de medidas_material.py, que usa el comprobador, con lo que dibuja Ren'Py.
# ejecutar.py lo añade a una copia de cada juego. Escribe tests/medidas.txt y dos capturas por paso.

init python:
    def pasos_medibles():
        return [(r, n, p) for r, d in JUEGO["retos"].items() for n, p in enumerate(d["pasos"])
                if p["tipo"] in ("tabla", "completar", "ordenar") and not p.get("pantalla")]

    def lineas_mal():
        """Textos en los que el cálculo da menos líneas de las dibujadas, y cuántos da de más."""
        import medidas_texto
        textos = set()
        for d in JUEGO["retos"].values():
            for p in d["pasos"]:
                textos.update([p["pregunta"], *p.get("explicaciones", {}).values(), *(f["texto"] for f in p.get("filas", ()))])
        menos, mas, total = [], 0, 0
        for texto in textos:
            for tamano, ancho in ((24, 615), (21, 583), (17, 583), (20, 610), (19, 300)):
                dibujadas = round(Text(tx(texto), size=tamano).size(width=ancho)[1] / medidas_texto.ALTO_LINEA[tamano])
                calculadas = medidas_texto.lineas(texto, tamano, ancho)
                total += 1
                mas += calculadas > dibujadas
                if calculadas < dibujadas:
                    menos.append((texto, tamano, ancho, calculadas, dibujadas))
        return menos, mas, total

    def estados(paso):
        """(hueco elegido, respuesta puesta) con los que se mide un paso."""
        if paso["tipo"] != "completar":
            return [(None, {})]
        return [(h["id"], dict(r)) for h in paso["huecos"] for r in (medidas_material.rellenos(paso) if not paso.get("imagen") else [{}])]

    def medir_paso(reto, indice, paso):
        """Dibuja el paso sin aviso y con cada uno de los posibles. [(con aviso, alto)]"""
        altos = []
        avisos = sorted(correccion.avisos_de_error(paso, partida.repaso), key=lambda a: medidas_material.alto_aviso(a, partida.repaso))
        for aviso in [""] + avisos:
            for hueco, respuesta in estados(paso) if aviso in ("", avisos[-1]) else estados(paso)[:1]:
                store.respuesta_paso = respuesta
                store.respuesta_corregida = dict(respuesta) if aviso else None
                store.aviso_paso = aviso
                store.hueco_activo = hueco
                renpy.show_screen("reto", reto, indice, aviso)
                renpy.call_screen("avanzar_medida")
                panel = renpy.get_widget("reto", "panel_paso")
                altos.append((bool(aviso), int(renpy.render(panel.child, 630, 500, 0, 0).height), panel.yadjustment.range))
                if paso["tipo"] == "tabla":
                    botones = []
                    panel.child.visit_all(lambda d: botones.append(d) if isinstance(d, renpy.display.behavior.Button) else None)
                    altos_boton.append(min(b.window_size[1] for b in botones))
            if aviso in ("", avisos[-1]):
                renpy.screenshot(os.path.join(config.basedir, "tests", "screenshots", "medidas-%s-%d-%s.png" % (reto, indice + 1, "error" if aviso else "limpio")))
            renpy.hide_screen("reto")
        return altos

    def medir_todo():
        lineas, mal = [], []
        for reto, indice, paso in pasos_medibles():
            altos = medir_paso(reto, indice, paso)
            for con_aviso in (False, True):
                dibujado = max(a for c, a, _r in altos if c == con_aviso)
                calculado = medidas_material.alto_paso(paso, partida.repaso, con_aviso)
                desborde = max(r for c, _a, r in altos if c == con_aviso)
                lineas.append("%s.%d %s dibujado %d calculado %d desborde %d" % (reto, indice + 1, "error" if con_aviso else "limpio", dibujado, calculado, desborde))
                if abs(dibujado - calculado) > 2 or desborde != max(0, dibujado - medidas_material.ALTO_PASO):
                    mal.append(lineas[-1])
        with open(os.path.join(config.basedir, "tests", "medidas.txt"), "w") as f:
            f.write("\n".join(lineas) + "\n")
        return mal

default medidas_mal = None
default altos_boton = []

# Va encima del reto, que es modal: así corre el tiempo.
screen avanzar_medida():
    zorder 500
    timer 0.03 action Return(True)

label medir_medidas:
    $ partida = estado_partida.Partida(JUEGO)
    $ medidas_mal = medir_todo()
    pause 5
    return

testcase medidas:
    $ guarda.sin_espera = True
    if not screen "main_menu":
        run MainMenu(confirm=False)
    $ os.makedirs(os.path.join(config.basedir, "tests", "screenshots"), exist_ok=True)
    run Start("medir_medidas")
    pause until eval (medidas_mal is not None) timeout 60.0
    assert eval (medidas_mal == [])
    assert eval (min(altos_boton or [32]) >= 32)
    assert eval (lineas_mal()[0] == [] and lineas_mal()[1] * 50 <= lineas_mal()[2])
