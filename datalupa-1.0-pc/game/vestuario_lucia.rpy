## vestuario_lucia.rpy — generado por usar_biblioteca.py (vestuario de la biblioteca: sara)
## Uso: show lucia <pose> <cara>   poses: casual, camarera, detective, estudiante, investigadora, limpiadora, vigilante, cruzados, saludo
##                                  caras: normal, explicando, sonrisa_ligera, seria, exasperada
## La pose y la cara se recuerdan: 'show lucia seria' cambia solo la cara.

layeredimage lucia:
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
        attribute normal default if_all "casual" "vestuario/lucia/casual_normal.webp"
        attribute normal default if_all "camarera" "vestuario/lucia/camarera_normal.webp"
        attribute normal default if_all "detective" "vestuario/lucia/detective_normal.webp"
        attribute normal default if_all "estudiante" "vestuario/lucia/estudiante_normal.webp"
        attribute normal default if_all "investigadora" "vestuario/lucia/investigadora_normal.webp"
        attribute normal default if_all "limpiadora" "vestuario/lucia/limpiadora_normal.webp"
        attribute normal default if_all "vigilante" "vestuario/lucia/vigilante_normal.webp"
        attribute normal default if_all "cruzados" "vestuario/lucia/cruzados_normal.webp"
        attribute normal default if_all "saludo" "vestuario/lucia/saludo_normal.webp"
        attribute explicando if_all "casual" "vestuario/lucia/casual_explicando.webp"
        attribute explicando if_all "camarera" "vestuario/lucia/camarera_explicando.webp"
        attribute explicando if_all "detective" "vestuario/lucia/detective_explicando.webp"
        attribute explicando if_all "estudiante" "vestuario/lucia/estudiante_explicando.webp"
        attribute explicando if_all "investigadora" "vestuario/lucia/investigadora_explicando.webp"
        attribute explicando if_all "limpiadora" "vestuario/lucia/limpiadora_explicando.webp"
        attribute explicando if_all "vigilante" "vestuario/lucia/vigilante_explicando.webp"
        attribute explicando if_all "cruzados" "vestuario/lucia/cruzados_explicando.webp"
        attribute explicando if_all "saludo" "vestuario/lucia/saludo_explicando.webp"
        attribute sonrisa_ligera if_all "casual" "vestuario/lucia/casual_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "camarera" "vestuario/lucia/camarera_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "detective" "vestuario/lucia/detective_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "estudiante" "vestuario/lucia/estudiante_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "investigadora" "vestuario/lucia/investigadora_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "limpiadora" "vestuario/lucia/limpiadora_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "vigilante" "vestuario/lucia/vigilante_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "cruzados" "vestuario/lucia/cruzados_sonrisa_ligera.webp"
        attribute sonrisa_ligera if_all "saludo" "vestuario/lucia/saludo_sonrisa_ligera.webp"
        attribute seria if_all "casual" "vestuario/lucia/casual_seria.webp"
        attribute seria if_all "camarera" "vestuario/lucia/camarera_seria.webp"
        attribute seria if_all "detective" "vestuario/lucia/detective_seria.webp"
        attribute seria if_all "estudiante" "vestuario/lucia/estudiante_seria.webp"
        attribute seria if_all "investigadora" "vestuario/lucia/investigadora_seria.webp"
        attribute seria if_all "limpiadora" "vestuario/lucia/limpiadora_seria.webp"
        attribute seria if_all "vigilante" "vestuario/lucia/vigilante_seria.webp"
        attribute seria if_all "cruzados" "vestuario/lucia/cruzados_seria.webp"
        attribute seria if_all "saludo" "vestuario/lucia/saludo_seria.webp"
        attribute exasperada if_all "casual" "vestuario/lucia/casual_exasperada.webp"
        attribute exasperada if_all "camarera" "vestuario/lucia/camarera_exasperada.webp"
        attribute exasperada if_all "detective" "vestuario/lucia/detective_exasperada.webp"
        attribute exasperada if_all "estudiante" "vestuario/lucia/estudiante_exasperada.webp"
        attribute exasperada if_all "investigadora" "vestuario/lucia/investigadora_exasperada.webp"
        attribute exasperada if_all "limpiadora" "vestuario/lucia/limpiadora_exasperada.webp"
        attribute exasperada if_all "vigilante" "vestuario/lucia/vigilante_exasperada.webp"
        attribute exasperada if_all "cruzados" "vestuario/lucia/cruzados_exasperada.webp"
        attribute exasperada if_all "saludo" "vestuario/lucia/saludo_exasperada.webp"
