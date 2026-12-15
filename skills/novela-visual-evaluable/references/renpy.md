# Implementación en Ren'Py

## Contenido

1. Crear el proyecto
2. Plantilla
3. Convenciones
4. Preguntas, decisiones y hub
5. Encuestas, resultados y CSV
6. Comprobación
7. Publicación

## 1. Crear el proyecto

Hazlo en cuanto esté aprobado el plan de escenas, para que cada escena se pueda implementar y probar en cuanto se confirme:

```
python scripts/preparar_proyecto.py proyectos/<slug>/renpy/<Juego> --titulo "Título" --id <slug-unico>
python scripts/twee_a_renpy.py proyectos/<slug>/03_estructura.twee -o proyectos/<slug>/renpy/<Juego>/game/historia.rpy
```

`preparar_proyecto.py`:
- copia la plantilla en el destino, que debe no existir o estar vacío;
- fija `TITULO_JUEGO` y `PREFIJO_CSV`;
- si encuentra el SDK de Ren'Py 8, genera la interfaz en español a 1920×1080 (`screens.rpy`, `gui.rpy`, `options.rpy`, `gui/`);
- completa las imágenes de botones que el generador no crea; sin ellas, el menú principal falla con «DynamicImage … could not find image»;
- ajusta `config.name`, `build.name` y `config.save_directory`.

Si aún no hay SDK, ver «6. Comprobación» para instalarlo, y vuelve a crear el proyecto en una carpeta vacía o genera solo la interfaz.

## 2. Plantilla (`assets/renpy_template/game/`)

| Fichero | Para qué |
|---|---|
| `configuracion.rpy` | MODO, título, PREFIJO_CSV, alias, encuestas sí/no y formato, portada, barajar |
| `encuestas_items.rpy` | preguntas de encuesta de ESTE juego (desde `05_encuestas.md`) |
| `encuestas.rpy` | motor y pantallas de encuesta previa y posterior (tabla `encuesta_matriz` o una a una) |
| `portada.rpy` | menú principal temático; se configura con `PORTADA_*` en `configuracion.rpy` |
| `registro_partida.py` + `registro.rpy` | CSV por eventos, descarga web y carpeta en escritorio |
| `sistema_preguntas.rpy` | `call pregunta` / `pregunta_texto`, registro de cada intento, resumen por concepto |
| `script.rpy` | orden: registro → alias → encuesta previa → historia → resultados → encuesta posterior → exportar |
| `historia.rpy` | generado por `twee_a_renpy.py` y completado escena a escena |
| `personajes.rpy`, `imagenes.rpy`, `codigo.rpy` | personajes, imágenes con marcador provisional, panel de código |
| `pruebas_auto.rpy` | partidas automáticas: hay que **adaptarlas** a cada juego |

## 3. Convenciones

- Un `label` por pasaje de Twine, con el nombre normalizado (minúsculas, `_`): `C01_Lab` → `c01_lab`.
- Personajes con variables de 2 o más letras (`sa`, `ik`), para no chocar con variables de bucle como `i`.
- `scene bg cafeteria with fade`, `show marta feliz at left with dissolve`, `hide marta`.
- Al inicio de cada escena de concepto, `$ marcar_concepto("c01")`. Marca el concepto como visto **y abre su reto en el CSV** (tiempo por concepto).
- Código, fórmulas o tablas: guárdalos en `define COD_X = """..."""` y muéstralos con `show screen codigo(COD_X)` / `hide screen codigo`. Si se hace una pregunta con el código a la vista, `mostrar_pregunta` lo detecta: el panel pasa a la izquierda y las opciones a la derecha, con la pantalla `choice_codigo`. Así no se tapan y el alumno puede leer el código mientras elige. Durante esa pregunta se ocultan los personajes de la mitad izquierda, donde va el panel, y al responder vuelven a su posición exacta. Ren'Py no da la posición de `left`/`right` con `get_at_list`, así que se guarda la caja en pantalla con `get_image_bounds`. En las pruebas automáticas espera con `advance until screen "choice" or screen "choice_codigo"`.
- En diálogos y opciones evita `{` y `[` (escribe `{{` y `[[` si son imprescindibles) y las comillas invertidas de Markdown.
- No escribas «80 %» en diálogos: Ren'Py puede tomarlo como formato. Escribe «80 por ciento».
- Las pantallas se evalúan muchas veces: nunca escribas en el registro desde una pantalla, solo en acciones de botón o en el guion.
- El rollback está desactivado (`registro.rpy`): el alumno no puede deshacer respuestas.

## 4. Preguntas, decisiones y hub

```renpy
call pregunta(
    pid="c01_p1",
    concepto="c01",
    enunciado="Si el radiador consume 1 kWh de electricidad, ¿cuánto calor aporta a la habitación?",
    opciones=[
        "Exactamente 1 kWh",                                  # A (correcta)
        "Más de 1 kWh, porque el radiador \"multiplica\" la energía",  # B
        "Menos de 0,5 kWh, el resto se pierde",               # C
    ],
    correcta=0,
    feedback=["¡Eso es! ...", "Eso solo pasa con una bomba de calor...", "La energía no desaparece..."],
    pista="Piensa en el primer principio: la energía no se crea ni se destruye.",
    explicacion="Primer principio: energía eléctrica que entra = calor que sale.",
    quien=ma,
)
```

- `correcta` es el índice desde 0. Las opciones se barajan en pantalla, pero el CSV guarda la **letra original** (A, B, C según este orden), así que no cambies el orden de las opciones después de publicar.
- `feedback` es una lista paralela a `opciones`. `quien` es el personaje que pregunta.
- El comportamiento depende de `MODO` (`references/pedagogia.md`). Cada intento queda en el CSV como un evento `respuesta`.
- Respuesta escrita: `call pregunta_texto(pid=..., concepto=..., enunciado=..., aceptadas=["40", "40 kwh"], ...)`.
- **Decisiones de criterio sin respuesta correcta** (ODS, dilemas): en cada opción de un `menu`, `$ decision_narrativa("ods", "ods_lanzamiento", "tranquilo")`. Quedan en el CSV con `correcta` vacía.

Hub:
```renpy
label hub:
    scene bg cafeteria
    if todos_vistos(["c01", "c02", "c03"]):
        jump puerta
    menu:
        "¿A dónde vas ahora?"
        "Al laboratorio con Marta" if not visto("c01"):
            jump c01_lab
        "A la biblioteca con Dani" if not visto("c02"):
            jump c02_biblio
```

## 5. Encuestas, resultados y CSV

**Portada.** `portada.rpy` sustituye el menú principal genérico de `screens.rpy` (se define después gracias a `init offset`). Muestra el fondo de la historia con un velo oscuro a la izquierda, la etiqueta de asignatura, el título, la premisa y los botones (Jugar, Cargar partida, Opciones y, en escritorio, Salir), y a la derecha los protagonistas, que entran con un fundido. Se configura en `configuracion.rpy`:

```renpy
define PORTADA_FONDO = "bg cafeteria"            # o "bg portada" si se genera una a medida
define PORTADA_PERSONAJES = ("marta feliz", "dani normal")   # 1-3, nombres de imágenes ya definidas
define PORTADA_SUBTITULO = "Marta y Dani tienen una semana para salvar el presupuesto de la cafetería…"
define PORTADA_ETIQUETA = "Termodinámica · 1.º Grado en Ingeniería"   # "" para ocultarla
define PORTADA_ACENTO = "#2a9d8f"                # lo pone preparar_proyecto.py con --acento
```

Usa solo imágenes declaradas en `imagenes.rpy`: si falta un personaje, no se muestra, y si falta el fondo, se usa un color liso. Con la biblioteca por defecto, elige expresiones que existan para ese personaje (p. ej. `sara` no tiene `feliz`, pero sí `sonrisa ligera`). La premisa debe caber en 3 líneas (unos 130 caracteres). El tamaño del título se ajusta solo a su longitud, y los botones van fijos abajo. El último personaje de la lista queda pegado al borde derecho: pon ahí al que tenga el retrato recortado por un lado y deja fuera a los que tengan cortes visibles en otros bordes. Revisa siempre la captura de la portada.

**Encuestas.** Con `ENCUESTA_MATRIZ = True`, cada escala se muestra en la pantalla `encuesta_matriz` (ver `references/encuestas-csv.md` §1). La dificultad y las preguntas abiertas siguen en pantallas propias.

Todos los finales saltan a `resultados_finales` (en `script.rpy`), que cierra el último reto, anota `fin_juego`, muestra los resultados por concepto (`MOSTRAR_RESULTADOS`), lanza la encuesta posterior, cierra el registro y abre la pantalla de exportación. El esquema del CSV y su análisis están en `references/encuestas-csv.md`.

## 6. Comprobación (en este orden)

1. **Revisión estática:** `python scripts/revisar_rpy.py <proyecto>/game`. Detecta saltos rotos, imágenes sin definir y `{` `[` sin escapar, y no necesita SDK. Ejecútala después de implementar cada escena.
2. **SDK:** búscalo en rutas habituales (`~/renpy-*`, `C:\renpy-*`, Descargas). Si no está y el profesor lo autoriza, descarga `renpy-<v>-sdk.zip` (unos 165 MB) desde https://www.renpy.org/latest.html, compara su SHA-256 con `https://www.renpy.org/dl/<v>/checksums.txt` y descomprímelo en `~/renpy-<v>-sdk`. En Windows usa `C:\Windows\System32\tar.exe -xf`, porque el `tar` de Git Bash no abre zip.
3. **Lint:** `lib\py3-windows-x86_64\python.exe renpy.py <proyecto> lint`, desde la carpeta del SDK (`./renpy.sh <proyecto> lint` en Linux/Mac). Lee la salida completa, sin filtrarla con grep por «error»: algunos fallos de sintaxis de pantallas no contienen esa palabra, como «keyword argument 'xsize' is incompatible with 'xminimum'».
4. **Partidas automáticas:** adapta `game/pruebas_auto.rpy` al juego con dos caminos como mínimo: uno acertando todo y otro con fallos, en otro orden del hub y con el otro final. Debe recorrer las encuestas y comprobar el CSV con `registro_partida.actual.filas` (ver la plantilla). Se ejecuta con `lib\py3-windows-x86_64\python.exe renpy.py <proyecto> test partidas`. En las pruebas, `click "texto"` no distingue mayúsculas y elige la coincidencia más corta; para las escalas en tabla (`ENCUESTA_MATRIZ = True`) pulsa cada casilla por su texto alternativo `"<clave> <valor>"` y después «Continuar», p. ej. `click "c01 3"`, `click "c02 2"`, `click "Continuar"`; con una pregunta por pantalla, usa el texto completo, p. ej. `click "3 · Moderada"`. La dificultad siempre va en pantalla propia: `click "3 · Adecuada"`.
5. **CSV real:** abre uno de los CSV generados por las pruebas y comprueba la cronología, las encuestas, los acentos y el `;` dentro de los textos. Después **bórralos**: están en la carpeta de guardado de Ren'Py (`%APPDATA%\RenPy\<save_directory>\registros` en Windows; la copia de la prueba automática, en `prueba_copia`).
6. **Capturas para revisar lo visual:** crea una prueba temporal (`testsuite capturas`) que llegue a los momentos clave y haga `screenshot "c1_inicio.png"`. Incluye siempre la portada (`pause 1.5` y `screenshot "portada.png"` antes de `click "Jugar"`) y una pantalla de encuesta en tabla. Las capturas se guardan en `<proyecto>/tests/screenshots/`. Ejecútala con `test capturas --overwrite-screenshots`, junta las capturas en una hoja con PIL (por ejemplo con el Python de ComfyUI) y ábrelas con la herramienta de tu entorno para ver imágenes. Si no puedes verlas, dile al profesor dónde están (ruta completa) y pídele que las revise él. Así salen problemas que ni el lint ni las partidas detectan: personajes que se solapan, botones ilegibles o elementos que tapan caras.
7. Pide al profesor que juegue una partida para dar el visto bueno final.

Errores típicos: tabuladores, comillas sin escapar, `jump` a un label inexistente, labels duplicados e imágenes con mayúsculas en el nombre.

## 7. Publicación

- **Escritorio:** Launcher → «Generar distribuciones».
- **Web:** Launcher → «Web», o el comando `web_build` del launcher. El ZIP debe tener `index.html` en la raíz e incluir `registro_partida.py`. Excluye CSV y partidas de prueba.
- **Comprobación en el navegador real:** prueba que la descarga del CSV funcione, también dentro del iframe de la plataforma (itch.io o Moodle).
- **itch.io:** proyecto de tipo HTML jugable en el navegador. Declara las imágenes generadas con IA en el campo correspondiente. Publica en servicios externos solo cuando el profesor lo pida.
- **Documentación oficial:** https://www.renpy.org/doc/html/web.html y https://itch.io/docs/creators/html5
