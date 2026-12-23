# Pruebas de `escape-room-evaluable`

Comprueban la plantilla, los scripts de la [skill](../../skills/escape-room-evaluable/README.md) y los juegos de esta carpeta. Solo hacen falta para cambiar la plantilla o un juego: para jugar o crear juegos nuevos no se necesitan.

## Pasar las pruebas

Desde esta carpeta:

```bash
python3 ejecutar.py --sdk <SDK de Ren'Py>
```

- **Tarda menos de un minuto** y termina con «Todo pasa». Hace falta PyYAML.
- **`--solo <texto>`** ejecuta solo las tareas cuyo nombre lo contiene: `--solo muestra-default`, `--solo test_motor`.
- **Si algo cambia de sitio en el repositorio,** se corrige en `rutas.py`. No hay otra ruta que tocar.
- **En la skill y en los juegos no se escribe nada:** cada juego se copia a `.trabajo/`, y al final se comprueba que siguen igual. No los edites ni los crees mientras se ejecutan, o esa comprobación fallará.
- **`.trabajo/` y `capturas/`** se vacían al empezar y git no las sube. No guardes nada ahí. Ocupan unos 700 MB y se pueden borrar.
- **`muestra`** es el ejemplo de la skill. Los nombres acabados en `-repaso` son el mismo juego con `uso: repaso`; solo sus partidas están en `juegos/`.

| Archivo | Qué comprueba |
|---|---|
| `test_motor.py` | Corrección, reloj y CSV, cuyas columnas compara con `references/evaluacion.md` |
| `test_comprobar.py` | Juegos rotos que el comprobador debe rechazar, y la creación del proyecto |
| `test_diagrama.py` | La extensión, con las respuestas clasificadas como en el piloto de Vaso Doble |
| `test_repaso.py` | Los dos intentos y el resumen final |
| `test_analisis.py` | El análisis, con los 37 CSV reales del repositorio y los formatos antiguos |
| `test_signatura_perdida.py` | Respuestas y errores de *Signatura perdida*. Los valores esperados están en la prueba: si cambias un reto, cámbialos también |
| `juegos/marcas` y `marcas-repaso` | Lo que se marca al fallar cada tipo de paso, y que nada cambie de tamaño |
| `medidas.rpy` | Que el alto calculado de cada paso sea el que dibuja Ren'Py |
| `regenerar.py` | Volver a crear un juego mientras está abierto |

## Por qué está hecho así

- **La partida se simula antes de crear el juego.** El comprobador usa el mismo `estado_partida.py` que el juego. Para saber qué retos exige una puerta, simula la partida sin abrirla, y lo hace dos veces: en la segunda, las demás puertas ya exigen los suyos. Con una sola vuelta, dos puertas de una misma sala podían bloquearse entre sí.
- **Las medidas están en un solo sitio,** `medidas_material.py` y `medidas_texto.py`, para el juego y el comprobador. Si cambias un tamaño de letra o un margen en las pantallas, cámbialo ahí y pasa `medidas.rpy`.
- **Los botones de `tabla` no cambian de tamaño al fallar.** Las filas se juntan desde el principio si el paso no va a caber con su aviso más largo.
- **La espera de 0,35 s al cambiar de pantalla** evita que un doble clic conteste la siguiente. No se guarda en `persistent`: al conservar `saves/`, un juego real podía quedarse sin ella después de una prueba.
- **Un número con punto y tres cifras se rechaza.** `1.500` puede ser mil quinientos o uno y medio. Por eso `2.125` avisa y hay que escribirlo con coma.
- **Los textos comunes de la encuesta** están en `scripts/textos_encuesta.py`, aparte de `leer_juego.py`, para que el análisis funcione sin PyYAML.
- **Las extensiones no se declaran.** `crear_juego.py` copia la que se llama como el tipo de algún paso o material. El código común no puede nombrar nada de una disciplina ni de un juego: hay una prueba que lo impide.
- **En `diagrama-estados` no hay lista de respuestas correctas.** Vale cualquier combinación que supere los casos del simulador. En repaso no se admiten más de 5000, porque hay que encontrar la correcta.

## Trampas de Ren'Py

- **Redondea el ancho de cada letra a píxeles enteros.** A tamaño 16, la letra de código ocupa 10 px y no 9,63. Los anchos de `medidas_texto.py` se midieron con Ren'Py 8.6.2: con otra versión hay que pasar `medidas.rpy`.
- **`--savedir` no basta para aislar una prueba.** Ren'Py sigue dejando copias de los `.rpy` en `~/.renpy/backups`. `ejecutar.py` lo evita con la variable `RENPY_PATH_TO_SAVES`.
- **Regenerar un juego abierto fallaba** al cerrarlo, porque desaparecía `game/saves/`. Por eso `crear_juego.py` conserva esa carpeta y sustituye el resto.
- **El YAML normal cambia algunos textos:** «No» pasa a `false`, `12:30` a 750 y las fechas dejan de ser texto. `leer_yaml` lo evita. No leas `juego.yaml` con `yaml.safe_load`.

## Exportar para Windows y Linux

`<juego>` es la carpeta con `juego.yaml`, copiada fuera del repositorio. Los paquetes publicados se hicieron con Ren'Py 8.6.2.

```bash
python3 <skill>/scripts/crear_juego.py <juego>
RENPY_PATH_TO_SAVES=<carpeta temporal> <sdk>/renpy.sh <sdk>/launcher distribute <juego>/renpy --destination exportados --package pc --no-update
```

- **Crea el juego sin `--pruebas`.** El paquete se llama `<id>-pc.zip`, con el `id` de `juego.yaml`, y sirve para los dos sistemas.
- **No exportes dos juegos a la vez con el mismo SDK.** El lanzador los mezcla: un paquete salió con el contenido de otro juego y sin dar ningún error. De uno en uno, o cada uno con una copia del SDK.
- **Para probar el paquete con partidas automáticas,** descomprímelo, copia `pruebas.rpy` en su carpeta `game/` y ejecuta `<paquete>/<id>.sh <paquete> --savedir <carpeta temporal> test default`. Hay que repetir la carpeta del paquete antes de `test`.
- **Las respuestas van dentro,** en `game/datos_juego.json`, que se lee con cualquier editor.

## Sin probar

- Web, macOS y pantalla táctil. En la táctil, sobre todo los botones de `tabla` de 33 px y las flechas.
- *Que no falte nadie*, jugado entero por una persona.
- Los relojes, con alumnado: las duraciones son estimadas.
- Un doble clic físico y el botón de cerrar la ventana: las pruebas los simulan.
- El resumen final con la rueda del ratón o con el dedo.
- Encuestas de más de siete filas, que se reparten en varias pantallas.
- `completar` sobre una imagen con rótulos largos, que pueden taparse entre sí.
- `diagrama-estados` con otro juego: las ranuras `destino` y los diagramas de más de tres estados no se han visto en pantalla.
- El análisis con partidas de alumnado en la versión 3, y con la versión 2 del modo escape.

## Limitaciones conocidas

- `libro-abierto` no sirve de `soporte`: tiene dos páginas y habría que repartir el texto.
- Los pasos cuyo material es de una extensión no se miden: su pantalla es otra.
- Vaso Doble en repaso diría al final «Reparaste los cinco fallos» aunque no fuera así.
