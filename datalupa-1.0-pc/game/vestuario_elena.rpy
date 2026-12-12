## vestuario_elena.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: carmen)
## Uso: show elena <pose> <cara>   poses: casual, abogada, medica, profesora, cruzados, saludo
##                                  caras: normal, explicando, sonriente, pensativa, sorprendida
## La pose y la cara se recuerdan: 'show elena seria' cambia solo la cara.

layeredimage elena:
    at Transform(fit="contain", xsize=840, ysize=840, yalign=1.0)
    group pose:
        attribute casual default null
        attribute abogada null
        attribute medica null
        attribute profesora null
        attribute cruzados null
        attribute saludo null
    group cara:
        attribute normal default if_all "casual" "vestuario/elena/casual_normal.webp"
        attribute normal default if_all "abogada" "vestuario/elena/abogada_normal.webp"
        attribute normal default if_all "medica" "vestuario/elena/medica_normal.webp"
        attribute normal default if_all "profesora" "vestuario/elena/profesora_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/elena/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/elena/saludo_normal.webp"
        attribute explicando if_all "casual" "vestuario/elena/casual_explicando.webp"
        attribute explicando if_all "abogada" "vestuario/elena/abogada_explicando.webp"
        attribute explicando if_all "medica" "vestuario/elena/medica_explicando.webp"
        attribute explicando if_all "profesora" "vestuario/elena/profesora_explicando.webp"
        attribute explicando if_all "cruzados" "vestuario/elena/cruzados_explicando.webp"
        attribute explicando if_all "saludo" "vestuario/elena/saludo_explicando.webp"
        attribute sonriente if_all "casual" "vestuario/elena/casual_sonriente.webp"
        attribute sonriente if_all "abogada" "vestuario/elena/abogada_sonriente.webp"
        attribute sonriente if_all "medica" "vestuario/elena/medica_sonriente.webp"
        attribute sonriente if_all "profesora" "vestuario/elena/profesora_sonriente.webp"
        attribute sonriente if_all "cruzados" "vestuario/elena/cruzados_sonriente.webp"
        attribute sonriente if_all "saludo" "vestuario/elena/saludo_sonriente.webp"
        attribute pensativa if_all "casual" "vestuario/elena/casual_pensativa.webp"
        attribute pensativa if_all "abogada" "vestuario/elena/abogada_pensativa.webp"
        attribute pensativa if_all "medica" "vestuario/elena/medica_pensativa.webp"
        attribute pensativa if_all "profesora" "vestuario/elena/profesora_pensativa.webp"
        attribute pensativa if_all "cruzados" "vestuario/elena/cruzados_pensativa.webp"
        attribute pensativa if_all "saludo" "vestuario/elena/saludo_pensativa.webp"
        attribute sorprendida if_all "casual" "vestuario/elena/casual_sorprendida.webp"
        attribute sorprendida if_all "abogada" "vestuario/elena/abogada_sorprendida.webp"
        attribute sorprendida if_all "medica" "vestuario/elena/medica_sorprendida.webp"
        attribute sorprendida if_all "profesora" "vestuario/elena/profesora_sorprendida.webp"
        attribute sorprendida if_all "cruzados" "vestuario/elena/cruzados_sorprendida.webp"
        attribute sorprendida if_all "saludo" "vestuario/elena/saludo_sorprendida.webp"
