## vestuario_sara.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: sara)
## Uso: show sara <pose> <cara>   poses: casual, camarera, detective, estudiante, investigadora, limpiadora, vigilante, cruzados, saludo
##                                  caras: normal, explicando, sonrisa_ligera, seria, exasperada
## La pose y la cara se recuerdan: 'show sara seria' cambia solo la cara.

layeredimage sara:
    at Transform(fit="contain", xsize=840, ysize=840, yalign=1.0)
    group pose:
        attribute casual default null
        attribute camarera null
        attribute detective null
        attribute estudiante null
        attribute investigadora null
        attribute limpiadora null
        attribute vigilante null
        attribute cruzados null
        attribute saludo null
    group cara:
        attribute normal default if_all "casual" "vestuario/sara/casual_normal.webp"
        attribute normal default if_all "camarera" "vestuario/sara/camarera_normal.webp"
        attribute normal default if_all "detective" "vestuario/sara/detective_normal.webp"
        attribute normal default if_all "estudiante" "vestuario/sara/estudiante_normal.webp"
        attribute normal default if_all "investigadora" "vestuario/sara/investigadora_normal.webp"
        attribute normal default if_all "limpiadora" "vestuario/sara/limpiadora_normal.webp"
        attribute normal default if_all "vigilante" "vestuario/sara/vigilante_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/sara/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/sara/saludo_normal.webp"
        attribute explicando if_all "casual" "vestuario/sara/casual_explicando.webp"
        attribute explicando if_all "camarera" "vestuario/sara/camarera_explicando.webp"
        attribute explicando if_all "detective" "vestuario/sara/detective_explicando.webp"
        attribute explicando if_all "estudiante" "vestuario/sara/estudiante_explicando.webp"
        attribute explicando if_all "investigadora" "vestuario/sara/investigadora_explicando.webp"
        attribute explicando if_all "limpiadora" "vestuario/sara/limpiadora_explicando.webp"
        attribute explicando if_all "vigilante" "vestuario/sara/vigilante_explicando.webp"
        attribute explicando if_all "cruzados" "vestuario/sara/cruzados_explicando.webp"
        attribute explicando if_all "saludo" "vestuario/sara/saludo_explicando.webp"
        attribute sonrisa_ligera if_all "casual" "vestuario/sara/casual_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "camarera" "vestuario/sara/camarera_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "detective" "vestuario/sara/detective_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "estudiante" "vestuario/sara/estudiante_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "investigadora" "vestuario/sara/investigadora_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "limpiadora" "vestuario/sara/limpiadora_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "vigilante" "vestuario/sara/vigilante_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "cruzados" "vestuario/sara/cruzados_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "saludo" "vestuario/sara/saludo_sonrisa_ligera.webp"
        attribute seria if_all "casual" "vestuario/sara/casual_seria.webp"
        attribute seria if_all "camarera" "vestuario/sara/camarera_seria.webp"
        attribute seria if_all "detective" "vestuario/sara/detective_seria.webp"
        attribute seria if_all "estudiante" "vestuario/sara/estudiante_seria.webp"
        attribute seria if_all "investigadora" "vestuario/sara/investigadora_seria.webp"
        attribute seria if_all "limpiadora" "vestuario/sara/limpiadora_seria.webp"
        attribute seria if_all "vigilante" "vestuario/sara/vigilante_seria.webp"
        attribute seria if_all "cruzados" "vestuario/sara/cruzados_seria.webp"
        attribute seria if_all "saludo" "vestuario/sara/saludo_seria.webp"
        attribute exasperada if_all "casual" "vestuario/sara/casual_exasperada.webp"
        attribute exasperada if_all "camarera" "vestuario/sara/camarera_exasperada.webp"
        attribute exasperada if_all "detective" "vestuario/sara/detective_exasperada.webp"
        attribute exasperada if_all "estudiante" "vestuario/sara/estudiante_exasperada.webp"
        attribute exasperada if_all "investigadora" "vestuario/sara/investigadora_exasperada.webp"
        attribute exasperada if_all "limpiadora" "vestuario/sara/limpiadora_exasperada.webp"
        attribute exasperada if_all "vigilante" "vestuario/sara/vigilante_exasperada.webp"
        attribute exasperada if_all "cruzados" "vestuario/sara/cruzados_exasperada.webp"
        attribute exasperada if_all "saludo" "vestuario/sara/saludo_exasperada.webp"
