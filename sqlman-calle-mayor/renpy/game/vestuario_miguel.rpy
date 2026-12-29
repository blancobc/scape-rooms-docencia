## vestuario_miguel.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: miguel)
## Uso: show miguel <pose> <cara>   poses: casual, enfermero, entrenador, informatico, repartidor, cruzados, saludo
##                                  caras: normal, contento, confundido, avergonzado, emocionado
## La pose y la cara se recuerdan: 'show miguel seria' cambia solo la cara.

layeredimage miguel:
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
        attribute normal default if_all "casual" "vestuario/miguel/casual_normal.webp"
        attribute normal default if_all "enfermero" "vestuario/miguel/enfermero_normal.webp"
        attribute normal default if_all "entrenador" "vestuario/miguel/entrenador_normal.webp"
        attribute normal default if_all "informatico" "vestuario/miguel/informatico_normal.webp"
        attribute normal default if_all "repartidor" "vestuario/miguel/repartidor_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/miguel/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/miguel/saludo_normal.webp"
        attribute contento if_all "casual" "vestuario/miguel/casual_contento.webp"
        attribute contento if_all "enfermero" "vestuario/miguel/enfermero_contento.webp"
        attribute contento if_all "entrenador" "vestuario/miguel/entrenador_contento.webp"
        attribute contento if_all "informatico" "vestuario/miguel/informatico_contento.webp"
        attribute contento if_all "repartidor" "vestuario/miguel/repartidor_contento.webp"
        attribute contento if_all "cruzados" "vestuario/miguel/cruzados_contento.webp"
        attribute contento if_all "saludo" "vestuario/miguel/saludo_contento.webp"
        attribute confundido if_all "casual" "vestuario/miguel/casual_confundido.webp"
        attribute confundido if_all "enfermero" "vestuario/miguel/enfermero_confundido.webp"
        attribute confundido if_all "entrenador" "vestuario/miguel/entrenador_confundido.webp"
        attribute confundido if_all "informatico" "vestuario/miguel/informatico_confundido.webp"
        attribute confundido if_all "repartidor" "vestuario/miguel/repartidor_confundido.webp"
        attribute confundido if_all "cruzados" "vestuario/miguel/cruzados_confundido.webp"
        attribute confundido if_all "saludo" "vestuario/miguel/saludo_confundido.webp"
        attribute avergonzado if_all "casual" "vestuario/miguel/casual_avergonzado.webp"
        attribute avergonzado if_all "enfermero" "vestuario/miguel/enfermero_avergonzado.webp"
        attribute avergonzado if_all "entrenador" "vestuario/miguel/entrenador_avergonzado.webp"
        attribute avergonzado if_all "informatico" "vestuario/miguel/informatico_avergonzado.webp"
        attribute avergonzado if_all "repartidor" "vestuario/miguel/repartidor_avergonzado.webp"
        attribute avergonzado if_all "cruzados" "vestuario/miguel/cruzados_avergonzado.webp"
        attribute avergonzado if_all "saludo" "vestuario/miguel/saludo_avergonzado.webp"
        attribute emocionado if_all "casual" "vestuario/miguel/casual_emocionado.webp"
        attribute emocionado if_all "enfermero" "vestuario/miguel/enfermero_emocionado.webp"
        attribute emocionado if_all "entrenador" "vestuario/miguel/entrenador_emocionado.webp"
        attribute emocionado if_all "informatico" "vestuario/miguel/informatico_emocionado.webp"
        attribute emocionado if_all "repartidor" "vestuario/miguel/repartidor_emocionado.webp"
        attribute emocionado if_all "cruzados" "vestuario/miguel/cruzados_emocionado.webp"
        attribute emocionado if_all "saludo" "vestuario/miguel/saludo_emocionado.webp"
