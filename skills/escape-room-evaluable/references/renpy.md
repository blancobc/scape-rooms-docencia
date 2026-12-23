# Construcción en Ren'Py

`juego.yaml` lleva los datos y `guion.rpy`, los diálogos. El proyecto de Ren'Py se genera a partir de ellos. El modelo completo está en `assets/ejemplo/`: léelo antes de escribir el primero.

## 1. `juego.yaml`

```yaml
juego:
  id: ultima-cita                # sin tildes ni espacios; también da nombre a los CSV
  titulo: La última cita
  subtitulo: Escape room sobre citar fuentes
  tema: la citación de fuentes   # completa «…comprender mejor {tema}»
  uso: adquisicion               # o repaso
  creditos: [Las obras citadas son inventadas.]

ajustes:
  reloj:                         # o reloj: false
    limite_min: 15
    rotulo: CIERRE EN
    aviso_agotado: 14:00 · El edificio ha cerrado. Termina el trabajo en la prórroga.
  coste_pista_s: [30, 60, 90]
  penalizacion_codigo_s: 30
  texto_pistas: Preguntar al conserje

conceptos:
  c01: {nombre: Qué hay que citar, tarea: Decidir qué frases de un trabajo necesitan citar una fuente.}

personajes:
  conserje: {nombre: Conserje, expresiones: [neutro, contento]}
  jefa: {nombre: Jefa de prácticas, imagen: profesora, color: "#ffcd9a", expresiones: [neutra]}

inicio: biblioteca
objetos_iniciales: [carta]       # opcional
```

La declaración de imágenes generadas con IA se añade sola a los créditos. `juego.portada` cambia la imagen del menú y `juego.final`, los textos de la tarjeta del final (`completada` y `abandonada`).

### Salas y zonas

```yaml
salas:
  biblioteca:                    # si coincide con la biblioteca de imágenes, no hace falta «imagen»
    nombre: Biblioteca
    capas:
      carrito-libros: {hasta: {objetos: [carpeta]}}
    zonas:
      carrito:
        texto: Apartas el carrito. Detrás está la carpeta con el borrador.
        da: carpeta
        despues: Aquí estaba la carpeta. No queda nada más.
      mesa:
        texto: Alguien ha dejado la lámpara encendida.
      estanteria: {va_a: estanteria}
      fichero: {cerradura: cajon}
  estanteria:
    nombre: Estantería
    imagen: biblioteca-estanteria
    vista_de: biblioteca         # vista cercana: sus retos cuentan para la biblioteca
    salida: {a: biblioteca, etiqueta: Volver a la biblioteca}
    capas:
      libro-estanteria: {hasta: {objetos: [libro]}}
    zonas:
      libro-rojo: {da: libro}
```

- **Las zonas son las de la imagen.** No se inventan: si pones una que no existe, el comprobador te dice cuáles hay. `area` la recorta y `etiqueta` le cambia el nombre.
- **Una zona puede hacer varias cosas,** en este orden: `texto`, `guion`, `da`, `cerradura`, `pasos`, `reto` y `va_a`.
- **Zona de ambiente:** solo `texto`.
- **Capas:** `hasta` la quita y `desde` la hace aparecer cuando se cumple la condición. Declara todas las de la imagen, aunque sea sin condiciones (`mochila:`), o no se verán.
- **Condiciones:** `objetos`, `retos`, `cerraduras` y `zonas` (como `biblioteca.mesa`). Se tienen que cumplir todas.
- **Variantes:** cambian la zona cuando se cumple `si`. `null` quita algo:

```yaml
      ordenadores:
        texto: El trabajo está abierto, con dos frases a medias.
        reto: frases-con-cita
        variantes:
          - si: {retos: [frases-con-cita]}
            texto: Las dos frases ya tienen su cita.
            reto: null
```

- **`recompensa` en una sala:** lo que se da al completar todos sus retos.
- **Sala con `variantes`:** cambia de imagen, como `maquina-cerrada` por `maquina-abierta`.
- **Las flechas salen solas** en las zonas que llevan a otro sitio, con el `nombre` de la sala. Que sea corto.

### Objetos

```yaml
objetos:
  carpeta:
    nombre: Borrador del trabajo
    descripcion: En la portada pone «Faltan citas».
    reto: frases-sin-cita        # se estudia desde el inventario
  llave-del-tecnico: {nombre: Llave del técnico, descripcion: Pequeña y plana., imagen: llave-pequena}
```

Hasta siete, para que quepan en la barra.

### Cerraduras

```yaml
cerraduras:
  cajon:
    tipo: codigo
    nombre: ¿Qué cajón abres?
    texto: "En la carpeta hay una nota: «Cajón: citas que faltan y las dos últimas cifras del año»."
    codigo_de: [frases-sin-cita, datos-del-libro]   # el código se calcula; sala:<id> usa el de una sala
    lleva_a: ordenadores
    texto_abre: El cajón 221 se abre. Dentro está la tarjeta de la sala de ordenadores.
  taquilla:
    tipo: llave
    nombre: Taquilla
    objeto: llave-pequena
    da: [memoria-usb]
    texto_cerrada: Hace falta una llave pequeña.
    texto_abre: La llave gira. Dentro hay una memoria USB.
    texto_abierta: Está abierta y vacía.
  memoria:
    tipo: colocar                # el objeto se gasta y aparece la capa que lo tenga en «desde»
    nombre: Ordenador de entregas
    objeto: memoria-usb
    exige: [frases-con-cita]
    texto_pendiente: "Antes hay que resolver: {pendientes}."
    texto_abre: En la pantalla aparece la versión final.
```

`da`, `lleva_a` y `guion` valen en las tres clases. `lleva_a` exige además los retos de la sala que se pueden hacer antes de abrirla. `exige` añade otros, y sirve para guardar el reto final.

### Trampas de YAML

- **Comillas** si el texto lleva `: ` o ` #`, o si empieza por `` ` ``, `*`, `&`, `{`, `[`, `"`, `-`, `%` o `@`.
- **`|`** conserva los saltos de línea: para textos y código.
- **Código dentro de una frase,** entre comillas invertidas: `` "Cambia `x` por `y`" ``. Vale también en los diálogos.
- `{}` y `[]` se ven tal cual en `juego.yaml`.

## 2. `guion.rpy`

Cuatro etiquetas obligatorias (`final_prorroga` solo con reloj) y una que siempre se usa:

```renpy
label presentacion:
    "Son las 13:45. El edificio cierra a las 14:00."
    show conserje neutro at a_la_izquierda with dissolve
    conserje "En un cuarto de hora cierro. Si os atascáis, preguntadme."
    hide conserje with dissolve
    "Explora las salas. Lo que todavía no has mirado tiene una marca que destella. Las flechas llevan a otro sitio."
    return

label decision_final:
    call decidir("lista", "¿Qué hacéis con la lista de fuentes?", "Otros grupos trabajarán el mismo tema el curso que viene.", [
        ("compartir", "Compartirla con toda la clase", "Más gente parte de fuentes revisadas. Alguien tiene que mantenerla al día."),
        ("comentar", "Compartirla con comentarios", "Quien la use sabrá para qué sirve cada obra. A cambio, os lleva una tarde más."),
        ("guardar", "Guardarla para el grupo", "No os da más trabajo. Los demás tendrán que empezar de cero."),
    ], ods=4, datos=[
        ["", "Compartirla", "Con comentarios", "Guardarla"],
        ["Trabajo", "Mantenerla al día", "Una tarde más", "Ninguno"],
    ])
    return

label final_a_tiempo:
    return

label final_prorroga:
    return

label final_abandono:
    return
```

- **`decidir`:** identificador, pregunta, situación, opciones (`identificador, botón, consecuencia`), `ods` y `datos`. Devuelve la opción en `_return`, por si cambia el final.
- **La última frase de la presentación** explica la marca y las flechas. Ponla siempre.
- **Diálogos de unos 150 caracteres** como mucho, y la presentación, de unas ocho frases.
- **Otras escenas:** cualquier etiqueta terminada en `return`, llamada con `guion:` desde una zona, una recompensa o una cerradura.
- **Una escena al abrir una puerta** se ve todavía sobre la sala de partida. Para verla en la nueva, empieza con `scene expression fondo_de("id-de-la-sala")`.
- **Según cómo ha ido:** `if partida.superado("mi-reto"):`. En repaso, `partida.no_superados` dice si falta alguno; que los finales no afirmen que todo está bien resuelto.
- En los diálogos, `[` se escribe `[[` y `{`, `{{`.

## 3. Comprobar y crear

```bash
python3 scripts/comprobar_juego.py <juego>
python3 scripts/crear_juego.py <juego> --pruebas    # --pruebas copia también pruebas.rpy
```

`--biblioteca <ruta>` si las imágenes están en otro sitio. El juego tiene que estar fuera de la carpeta de la skill: para jugar el ejemplo, copia antes `assets/ejemplo/` a otro sitio. `renpy/` se puede volver a generar siempre: los cambios se hacen en `juego.yaml` y `guion.rpy`.

**Errores:** impiden crear el juego. Revisa que la partida se puede terminar, que ningún objeto queda tras la cerradura que abre, que cada concepto tiene reto y tarea, y que imágenes, zonas y respuestas existen.

**Avisos:** decide uno a uno. Los que más importan:

| Aviso | Qué hacer |
|---|---|
| `error_inalcanzable` | Otro error anterior ya cubre ese caso: cambia el orden |
| `capa_sin_usar` | Añádela a `capas` si tiene que verse |
| `codigo_ancho`, `codigo_alto`, `sin_soporte` | Acorta el código o quita el soporte |
| `paso_alto`, `orden_alto` | El paso no cabe, casi siempre al salir el aviso de error. Acorta la explicación más larga o la pregunta; después, quita filas o elementos |
| `sin_solucion` | Escríbela, aunque sea adquisición: así el juego sirve también para repaso |
| `colocar_sin_capa` | Nada aparece en la imagen al colocar el objeto: cuéntalo en `texto_abre` |
| `diseno` | Vuelve a [diseño](diseno.md) §5 |

**No lo ve el comprobador:** lo que haga `guion.rpy` por su cuenta, si la cerradura encaja con la imagen, si el texto cabe en el papel y si la respuesta es correcta.

## 4. SDK de Ren'Py

Hace falta para jugar y probar. Búscalo en las rutas habituales (`~/renpy-*`, `C:\renpy-*`, Descargas). Si no está, pide permiso para descargar la versión 8.6 o posterior de https://www.renpy.org.

```bash
<sdk>/renpy.sh <juego>/renpy                    # jugar
<sdk>/renpy.sh <juego>/renpy lint --error-code
```

**Al jugar así, los CSV quedan en la carpeta del usuario,** no en la del juego: `~/.renpy/<id>/registros` en Linux, `~/Library/RenPy/<id>/registros` en macOS y `%APPDATA%\RenPy\<id>\registros` en Windows. Son partidas de prueba: apártalas antes de analizar una clase.

En Windows, `lib\py3-windows-x86_64\python.exe renpy.py <juego>\renpy …` desde la carpeta del SDK.

## 5. Partidas automáticas

Escribe `<juego>/pruebas.rpy` a partir de `assets/ejemplo/pruebas.rpy`. Al menos:

1. **`default`:** partida completa, con un error previsto en cada paso y después el acierto, los códigos y la decisión. En repaso, sin fallos.
2. **En repaso, `agotados`:** los dos intentos de cada paso mal, y aun así la partida termina.
3. **`abandono`:** a mitad de un reto.
4. **`flechas`:** los nombres de los destinos no se salen ni tapan otras marcas.

```bash
<sdk>/renpy.sh <juego>/renpy --savedir <carpeta temporal> test default --overwrite-screenshots
```

`--savedir` evita mezclar los CSV de prueba con partidas reales. Lee la salida: tiene que poner `Status: PASSED`.

Identificadores para `click id "…"`:

| Dónde | Identificador |
|---|---|
| Encuesta | `item_<fila>_<valor>`, `escape_<fila>_<valor>`, `dificultad_<valor>`, `continuar` |
| Sala | `zona_<zona>`, `inventario_<objeto>`, `salida`, `cuaderno`, `pedir_ayuda` |
| `escribir` | `campo_<id>`; también `type "8"` y `keysym "K_TAB"` |
| `tabla` | `fila_<fila>_<opción>`, contando desde 0 |
| `completar` | `hueco_<id>`, `pieza_<n>` |
| `ordenar` | `elemento_<id>`, `puesto_<n>` |
| `senalar` | `marca_<línea, celda o zona>` |
| Código | `subir_<posición>`, `bajar_<posición>` |
| Decisión | `decision_<opción>` |

Las piezas se numeran desde 0, en el orden en que están escritas. Al poner una se pasa al siguiente hueco vacío. En una lista común, llevar una pieza ya usada a otro hueco la quita del anterior.

Empieza cada prueba con `$ guarda.sin_espera = True`: quita la espera que evita los dobles clics.

## 6. Mirar el juego

Haz una captura de cada sala, cada paso, **cada paso después de fallar**, la decisión y los finales con `screenshot "nombre.png"`. Quedan en `<juego>/renpy/tests/screenshots/`. Míralas todas y comprueba:

- el material y la respuesta se ven enteros, sin barra de desplazamiento, también con el aviso de error;
- ninguna respuesta está a la vista antes de tiempo;
- el personaje no tapa lo importante;
- los textos no se cortan y las tildes se ven bien;
- las cerraduras y los objetos encajan con lo que se ve.

Si no puedes ver imágenes, di al docente dónde están y pídele que las mire.

Después, una persona tiene que jugar la partida entera. Las pruebas no dicen si el juego se entiende ni cuánto dura.

## 7. Publicar

1. Crea el juego otra vez **sin** `--pruebas`.
2. **Escritorio:** «Generar distribuciones» en el lanzador de Ren'Py, o por órdenes, como se explica abajo.
3. **Web:** «Web» en el lanzador. El ZIP lleva `index.html` en la raíz.
4. **Prueba el resultado real,** no solo que se haya generado: una partida entera en el navegador, con la descarga del CSV, y dentro de la plataforma donde lo verá el alumnado (itch.io o Moodle). Está sin comprobar.
5. **Declara el uso de IA** en las imágenes, también en la ficha de la plataforma.
6. Revisa que no haya CSV de pruebas ni material que no se pueda publicar.

No publiques en ningún servicio si el docente no lo ha pedido.

### Exportar por órdenes

Para Windows y Linux, con el juego ya creado (probado con Ren'Py 8.6.2):

```bash
RENPY_PATH_TO_SAVES=<carpeta temporal> <sdk>/renpy.sh <sdk>/launcher distribute <juego>/renpy --destination <carpeta de salida> --package pc --no-update
```

- **Resultado:** `<id>-pc.zip`, con el `id` de `juego.yaml`. Sirve para los dos sistemas y ocupa unos 50 MB, casi todo del motor.
- **No exportes dos juegos a la vez con el mismo SDK.** El lanzador los mezcla: un paquete puede salir con el contenido del otro juego y sin dar ningún error. Hazlo de uno en uno, o con una copia del SDK para cada uno.
- **Mira qué lleva dentro:** `game/datos_juego.json` tiene que ser el del juego, y no puede haber `pruebas.rpy`, CSV ni partidas guardadas.
- **Las respuestas van en ese archivo,** que se lee con cualquier editor. Díselo al docente.
- **Partidas automáticas con el paquete:** descomprímelo en una carpeta temporal, copia `pruebas.rpy` en su `game/` y ejecuta lo siguiente. La carpeta del paquete se repite antes de `--savedir`:

```bash
<paquete>/<id>.sh <paquete> --savedir <carpeta temporal> test default
```

- **En Windows** puede salir un aviso de editor desconocido, porque el `.exe` no está firmado. Avisa al docente y al alumnado.

Documentación oficial: https://www.renpy.org/doc/html/web.html y https://itch.io/docs/creators/html5
