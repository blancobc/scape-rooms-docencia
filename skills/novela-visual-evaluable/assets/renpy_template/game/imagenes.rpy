## imagenes.rpy — fondos y sprites
## Busca images/<nombre>.png, .webp o .jpg (las generadas suelen ser PNG; las de la
## biblioteca por defecto de la skill son WebP). Si no existe ninguna, se muestra
## un marcador para poder probar el juego antes de tener las imágenes.

init -10 python:
    def _ruta_o_marcador(nombre, base):
        for ext in (".png", ".webp", ".jpg"):
            ruta = "images/" + nombre + ext
            if renpy.loadable(ruta):
                return ruta
        return Placeholder(base, text=nombre)

    def fondo(nombre):
        """fondo("bg cafeteria") -> usa images/bg cafeteria.(png|webp|jpg) ajustado a pantalla."""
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
    ## Fondos
    fondo("bg cafeteria")

    ## Sprites ("girl" o "boy" solo afecta al marcador provisional)
    sprite("marta normal", "girl")
    sprite("marta feliz", "girl")
    sprite("dani normal", "boy")
