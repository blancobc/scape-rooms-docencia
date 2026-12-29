## vestuario_nerea.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: nerea)
## Uso: show nerea <pose> <cara>   poses: casual, cientifica, jardinera, mecanica, cruzados, saludo
##                                  caras: normal, contenta, concentrada, preocupada, sorprendida
## La pose y la cara se recuerdan: 'show nerea seria' cambia solo la cara.

layeredimage nerea:
    at Transform(fit="contain", xsize=840, ysize=840, yalign=1.0)
    group pose:
        attribute casual default null
        attribute cientifica null
        attribute jardinera null
        attribute mecanica null
        attribute cruzados null
        attribute saludo null
    group cara:
        attribute normal default if_all "casual" "vestuario/nerea/casual_normal.webp"
        attribute normal default if_all "cientifica" "vestuario/nerea/cientifica_normal.webp"
        attribute normal default if_all "jardinera" "vestuario/nerea/jardinera_normal.webp"
        attribute normal default if_all "mecanica" "vestuario/nerea/mecanica_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/nerea/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/nerea/saludo_normal.webp"
        attribute contenta if_all "casual" "vestuario/nerea/casual_contenta.webp"
        attribute contenta if_all "cientifica" "vestuario/nerea/cientifica_contenta.webp"
        attribute contenta if_all "jardinera" "vestuario/nerea/jardinera_contenta.webp"
        attribute contenta if_all "mecanica" "vestuario/nerea/mecanica_contenta.webp"
        attribute contenta if_all "cruzados" "vestuario/nerea/cruzados_contenta.webp"
        attribute contenta if_all "saludo" "vestuario/nerea/saludo_contenta.webp"
        attribute concentrada if_all "casual" "vestuario/nerea/casual_concentrada.webp"
        attribute concentrada if_all "cientifica" "vestuario/nerea/cientifica_concentrada.webp"
        attribute concentrada if_all "jardinera" "vestuario/nerea/jardinera_concentrada.webp"
        attribute concentrada if_all "mecanica" "vestuario/nerea/mecanica_concentrada.webp"
        attribute concentrada if_all "cruzados" "vestuario/nerea/cruzados_concentrada.webp"
        attribute concentrada if_all "saludo" "vestuario/nerea/saludo_concentrada.webp"
        attribute preocupada if_all "casual" "vestuario/nerea/casual_preocupada.webp"
        attribute preocupada if_all "cientifica" "vestuario/nerea/cientifica_preocupada.webp"
        attribute preocupada if_all "jardinera" "vestuario/nerea/jardinera_preocupada.webp"
        attribute preocupada if_all "mecanica" "vestuario/nerea/mecanica_preocupada.webp"
        attribute preocupada if_all "cruzados" "vestuario/nerea/cruzados_preocupada.webp"
        attribute preocupada if_all "saludo" "vestuario/nerea/saludo_preocupada.webp"
        attribute sorprendida if_all "casual" "vestuario/nerea/casual_sorprendida.webp"
        attribute sorprendida if_all "cientifica" "vestuario/nerea/cientifica_sorprendida.webp"
        attribute sorprendida if_all "jardinera" "vestuario/nerea/jardinera_sorprendida.webp"
        attribute sorprendida if_all "mecanica" "vestuario/nerea/mecanica_sorprendida.webp"
        attribute sorprendida if_all "cruzados" "vestuario/nerea/cruzados_sorprendida.webp"
        attribute sorprendida if_all "saludo" "vestuario/nerea/saludo_sorprendida.webp"
