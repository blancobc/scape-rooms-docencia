## imagenes.rpy — fondos (los personajes con vestuario se definen en vestuario_<nombre>.rpy)
## Busca images/<nombre>.png, .webp o .jpg. Si no existe ninguna, se muestra un marcador.

init -10 python:
    def _ruta_o_marcador(nombre, base):
        for ext in (".png", ".webp", ".jpg"):
            ruta = "images/" + nombre + ext
            if renpy.loadable(ruta):
                return ruta
        return Placeholder(base, text=nombre)

    def fondo(nombre):
        """fondo("bg comisaria") -> usa images/bg comisaria.(png|webp|jpg) ajustado a pantalla."""
        img = _ruta_o_marcador(nombre, "bg")
        if isinstance(img, str):
            img = Transform(img, fit="cover", xsize=config.screen_width, ysize=config.screen_height)
        renpy.image(nombre, img)

    def sprite(nombre, base="girl", alto=840):
        """sprite("marta feliz", "girl") -> images/marta feliz.png escalado a 'alto' px."""
        img = _ruta_o_marcador(nombre, base)
        if isinstance(img, str):
            img = Transform(img, fit="contain", xsize=alto, ysize=alto, yalign=1.0)
        renpy.image(nombre, img)

init 1 python:
    for _n in ["bg comisaria", "bg oficina", "bg sala reuniones", "bg sala interrogatorio",
               "bg taller mecanico", "bg callejon noche", "bg calle comercial",
               "bg sala servidores", "bg plaza ciudad"]:
        fondo(_n)
