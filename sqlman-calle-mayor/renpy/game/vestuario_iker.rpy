## vestuario_iker.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: iker)
## Uso: show iker <pose> <cara>   poses: casual, cocinero, ejecutivo, ingeniero, periodista, cruzados, saludo
##                                  caras: normal, entusiasmado, agobiado, sorprendido, pensativo
## La pose y la cara se recuerdan: 'show iker seria' cambia solo la cara.

layeredimage iker:
    at Transform(fit="contain", xsize=840, ysize=840, yalign=1.0)
    group pose:
        attribute casual default null
        attribute cocinero null
        attribute ejecutivo null
        attribute ingeniero null
        attribute periodista null
        attribute cruzados null
        attribute saludo null
    group cara:
        attribute normal default if_all "casual" "vestuario/iker/casual_normal.webp"
        attribute normal default if_all "cocinero" "vestuario/iker/cocinero_normal.webp"
        attribute normal default if_all "ejecutivo" "vestuario/iker/ejecutivo_normal.webp"
        attribute normal default if_all "ingeniero" "vestuario/iker/ingeniero_normal.webp"
        attribute normal default if_all "periodista" "vestuario/iker/periodista_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/iker/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/iker/saludo_normal.webp"
        attribute entusiasmado if_all "casual" "vestuario/iker/casual_entusiasmado.webp"
        attribute entusiasmado if_all "cocinero" "vestuario/iker/cocinero_entusiasmado.webp"
        attribute entusiasmado if_all "ejecutivo" "vestuario/iker/ejecutivo_entusiasmado.webp"
        attribute entusiasmado if_all "ingeniero" "vestuario/iker/ingeniero_entusiasmado.webp"
        attribute entusiasmado if_all "periodista" "vestuario/iker/periodista_entusiasmado.webp"
        attribute entusiasmado if_all "cruzados" "vestuario/iker/cruzados_entusiasmado.webp"
        attribute entusiasmado if_all "saludo" "vestuario/iker/saludo_entusiasmado.webp"
        attribute agobiado if_all "casual" "vestuario/iker/casual_agobiado.webp"
        attribute agobiado if_all "cocinero" "vestuario/iker/cocinero_agobiado.webp"
        attribute agobiado if_all "ejecutivo" "vestuario/iker/ejecutivo_agobiado.webp"
        attribute agobiado if_all "ingeniero" "vestuario/iker/ingeniero_agobiado.webp"
        attribute agobiado if_all "periodista" "vestuario/iker/periodista_agobiado.webp"
        attribute agobiado if_all "cruzados" "vestuario/iker/cruzados_agobiado.webp"
        attribute agobiado if_all "saludo" "vestuario/iker/saludo_agobiado.webp"
        attribute sorprendido if_all "casual" "vestuario/iker/casual_sorprendido.webp"
        attribute sorprendido if_all "cocinero" "vestuario/iker/cocinero_sorprendido.webp"
        attribute sorprendido if_all "ejecutivo" "vestuario/iker/ejecutivo_sorprendido.webp"
        attribute sorprendido if_all "ingeniero" "vestuario/iker/ingeniero_sorprendido.webp"
        attribute sorprendido if_all "periodista" "vestuario/iker/periodista_sorprendido.webp"
        attribute sorprendido if_all "cruzados" "vestuario/iker/cruzados_sorprendido.webp"
        attribute sorprendido if_all "saludo" "vestuario/iker/saludo_sorprendido.webp"
        attribute pensativo if_all "casual" "vestuario/iker/casual_pensativo.webp"
        attribute pensativo if_all "cocinero" "vestuario/iker/cocinero_pensativo.webp"
        attribute pensativo if_all "ejecutivo" "vestuario/iker/ejecutivo_pensativo.webp"
        attribute pensativo if_all "ingeniero" "vestuario/iker/ingeniero_pensativo.webp"
        attribute pensativo if_all "periodista" "vestuario/iker/periodista_pensativo.webp"
        attribute pensativo if_all "cruzados" "vestuario/iker/cruzados_pensativo.webp"
        attribute pensativo if_all "saludo" "vestuario/iker/saludo_pensativo.webp"
