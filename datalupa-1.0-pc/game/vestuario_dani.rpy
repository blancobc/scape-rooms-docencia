## vestuario_dani.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: miguel)
## Uso: show dani <pose> <cara>   poses: casual, enfermero, entrenador, informatico, repartidor, cruzados, saludo
##                                  caras: normal, contento, confundido, avergonzado, emocionado
## La pose y la cara se recuerdan: 'show dani seria' cambia solo la cara.

layeredimage dani:
    at Transform(fit="contain", xsize=840, ysize=840, yalign=1.0)
    group pose:
        attribute casual default null
        attribute enfermero null
        attribute entrenador null
        attribute informatico null
        attribute repartidor null
        attribute cruzados null
        attribute saludo null
    group cara:
        attribute normal default if_all "casual" "vestuario/dani/casual_normal.webp"
        attribute normal default if_all "enfermero" "vestuario/dani/enfermero_normal.webp"
        attribute normal default if_all "entrenador" "vestuario/dani/entrenador_normal.webp"
        attribute normal default if_all "informatico" "vestuario/dani/informatico_normal.webp"
        attribute normal default if_all "repartidor" "vestuario/dani/repartidor_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/dani/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/dani/saludo_normal.webp"
        attribute contento if_all "casual" "vestuario/dani/casual_contento.webp"
        attribute contento if_all "enfermero" "vestuario/dani/enfermero_contento.webp"
        attribute contento if_all "entrenador" "vestuario/dani/entrenador_contento.webp"
        attribute contento if_all "informatico" "vestuario/dani/informatico_contento.webp"
        attribute contento if_all "repartidor" "vestuario/dani/repartidor_contento.webp"
        attribute contento if_all "cruzados" "vestuario/dani/cruzados_contento.webp"
        attribute contento if_all "saludo" "vestuario/dani/saludo_contento.webp"
        attribute confundido if_all "casual" "vestuario/dani/casual_confundido.webp"
        attribute confundido if_all "enfermero" "vestuario/dani/enfermero_confundido.webp"
        attribute confundido if_all "entrenador" "vestuario/dani/entrenador_confundido.webp"
        attribute confundido if_all "informatico" "vestuario/dani/informatico_confundido.webp"
        attribute confundido if_all "repartidor" "vestuario/dani/repartidor_confundido.webp"
        attribute confundido if_all "cruzados" "vestuario/dani/cruzados_confundido.webp"
        attribute confundido if_all "saludo" "vestuario/dani/saludo_confundido.webp"
        attribute avergonzado if_all "casual" "vestuario/dani/casual_avergonzado.webp"
        attribute avergonzado if_all "enfermero" "vestuario/dani/enfermero_avergonzado.webp"
        attribute avergonzado if_all "entrenador" "vestuario/dani/entrenador_avergonzado.webp"
        attribute avergonzado if_all "informatico" "vestuario/dani/informatico_avergonzado.webp"
        attribute avergonzado if_all "repartidor" "vestuario/dani/repartidor_avergonzado.webp"
        attribute avergonzado if_all "cruzados" "vestuario/dani/cruzados_avergonzado.webp"
        attribute avergonzado if_all "saludo" "vestuario/dani/saludo_avergonzado.webp"
        attribute emocionado if_all "casual" "vestuario/dani/casual_emocionado.webp"
        attribute emocionado if_all "enfermero" "vestuario/dani/enfermero_emocionado.webp"
        attribute emocionado if_all "entrenador" "vestuario/dani/entrenador_emocionado.webp"
        attribute emocionado if_all "informatico" "vestuario/dani/informatico_emocionado.webp"
        attribute emocionado if_all "repartidor" "vestuario/dani/repartidor_emocionado.webp"
        attribute emocionado if_all "cruzados" "vestuario/dani/cruzados_emocionado.webp"
        attribute emocionado if_all "saludo" "vestuario/dani/saludo_emocionado.webp"
