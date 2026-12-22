# Retos

Un reto mide **un concepto** en uno o dos pasos. Cada paso es de un tipo. Dos pasos sirven para separar «ver qué ocurre» de «arreglarlo».

## 1. Elegir el tipo

Según lo que el alumno debe saber hacer, no según la asignatura.

| Tipo | El alumno… | Úsalo para |
|---|---|---|
| `escribir` | Escribe un número, una hora o una palabra | Calcular, predecir, identificar |
| `tabla` | Elige una opción en cada fila | Clasificar, distinguir casos |
| `completar` | Coloca piezas en los huecos de un texto, un código o una imagen | Corregir, construir, rotular |
| `ordenar` | Pone de 3 a 7 elementos en orden | Procesos, cronologías, jerarquías |
| `senalar` | Pulsa la línea, la celda o la zona | Localizar un error o un dato |

- **La elección múltiple no existe** como tipo. Si lo que tienes es una pregunta con cuatro opciones, busca qué haría el alumno para llegar a la respuesta.
- **Que no se acierte por azar.** Dos piezas o dos celdas son mitad y mitad: mejor varias filas, varios huecos o un segundo paso.
- **Con solo dos opciones, marcar el fallo ya da la respuesta:** si «Sí» está mal, es «No». Pon tres o más opciones o piezas siempre que tengan sentido. Importa más en repaso, que solo tiene dos intentos (apartado 5).
- **`escribir` solo para respuestas cortas y sin ambigüedad.** Si hay varias formas correctas, ponlas todas en `correctas`.

## 2. Partes de un reto

```yaml
retos:
  dilucion:
    concepto: c01
    titulo: La etiqueta borrada
    sala: laboratorio           # donde se estudia; también puede ser una vista cercana
    material: {…}               # lo que se ve a la izquierda (apartado 4)
    pasos: [{…}, {…}]           # uno o dos (apartado 3)
    pistas:                     # siempre tres
      - Dónde mirar.
      - La regla que se aplica.
      - La solución casi completa.
    solucion: Por qué es así, en dos o tres frases.
    recompensa: {digito: 4, descripcion: matraces que faltan}
```

- **Pistas:** de menos a más. En repaso solo se ofrece la segunda, así que tiene que servir sola.
- **`solucion`:** la explicación completa. Obligatoria en repaso, donde se lee al final.
- **`recompensa`:** `digito: 3`, `digitos: [8, 3]`, `objeto: llave-pequena` o `informacion: "…"`, que se guarda en el cuaderno. Admite `descripcion`, `texto` y `guion`. Es opcional.
- **`pistas_desde`:** condición para que el reto aparezca entre las pistas. Úsalo en el reto final, para no descubrirlo antes de tiempo.
- **Con dos pasos, las tres pistas valen para los dos.** Que la primera diga dónde está el material y la segunda, la regla de ambos.

Cada paso lleva:

- `tipo` y `pregunta`.
- `correctas`: **siempre una lista,** aunque haya una sola.
- `errores`: las respuestas equivocadas que esperas, cada una con un nombre.
- `explicaciones`: un texto por nombre de error, y `otro` para las demás respuestas.
- `conclusion`: opcional. Se lee al acertar y resume por qué.
- `material`: opcional, si el paso necesita uno distinto del reto.

## 3. Los cinco tipos

### `escribir`

```yaml
- tipo: escribir
  pregunta: Se toman 25 ml de una disolución de 2 mol/l y se añade agua hasta 250 ml. ¿Qué concentración queda?
  campos:
    - {etiqueta: Concentración en mol/l, formato: numero}
  correctas: ["0,2"]
  errores:
    20: volumenes_al_reves
    "0,18": suma_los_volumenes
    2: sin_diluir
  explicaciones:
    volumenes_al_reves: Al añadir agua, la concentración baja. Revisa qué volumen divide.
    suma_los_volumenes: Los 250 ml son el volumen final y ya incluyen los 25 ml.
    sin_diluir: La cantidad de soluto es la misma, pero ahora está en más volumen.
    otro: La cantidad de soluto no cambia. Calcúlala primero y repártela después en el volumen final.
```

- **Formatos:** `texto` (por defecto), `numero` y `hora`. Los decimales van con coma y entre comillas. No separes los miles.
- **Texto:** no cuentan mayúsculas ni tildes. Con `estricto: true`, sí.
- **Varios campos:** cada uno con su `id`, y las respuestas como `{apellido: Vega, anio: 2021}`.
- **`longitud`:** máximo de caracteres, 20 en texto y 8 en lo demás. Súbela si la respuesta es más larga.
- **La unidad, en la etiqueta** mejor que en `unidad`: así no se lee «1 frases» en el resumen.
- **Redondeo:** si hay que redondear, di a cuántos decimales.

### `tabla`

```yaml
- tipo: tabla
  pregunta: ¿De qué tipo es cada variable de la encuesta?
  filas:
    - {id: hermanos, texto: Número de hermanos}
    - {id: estatura, texto: Estatura}
    - {id: sangre, texto: Grupo sanguíneo}
    - {id: acuerdo, texto: "Grado de acuerdo, de «nada» a «mucho»"}
  opciones: [Nominal, Ordinal, Discreta, Continua]
  correctas:
    - {hermanos: Discreta, estatura: Continua, sangre: Nominal, acuerdo: Ordinal}
  errores:
    acuerdo=Nominal: ignora_el_orden
    hermanos=Continua: recuento_por_medida
  explicaciones:
    ignora_el_orden: Entre «nada» y «mucho» hay un orden. En las categorías nominales no lo hay.
    recuento_por_medida: Los hermanos se cuentan y no hay valores intermedios.
    otro: Pregúntate si es una cantidad o una categoría. Después, si se cuenta o se mide, o si tiene orden.
```

- Si las filas son textos sueltos, sus identificadores son `f1`, `f2`…
- **Hasta cinco filas de una línea,** con la pregunta y las explicaciones de dos líneas como mucho. Al fallar, el aviso ocupa sitio y empieza con el texto de la fila, así que hazlo corto. Si algo no cabe, el comprobador avisa.
- **Opciones cortas,** para que quepan en una línea: hasta unas 40 letras entre todas.
- `codigo: true` las muestra con letra de código.

### `completar`

```yaml
- tipo: completar
  pregunta: Completa la nota del informe. Todo lo demás se mantiene igual.
  plantilla: |
    Si sube el precio del café, la cantidad demandada {efecto}.
    En el gráfico, eso es un movimiento {movimiento}.
  piezas:
    efecto: [aumenta, disminuye, no cambia]
    movimiento: [a otra curva, a lo largo de la curva]
  correctas:
    - {efecto: disminuye, movimiento: a lo largo de la curva}
  errores:
    movimiento=a otra curva: desplaza_la_curva
    efecto=aumenta: relacion_directa
  explicaciones:
    desplaza_la_curva: La curva solo se desplaza si cambia algo distinto del precio, como la renta o los gustos.
    relacion_directa: Con un precio más alto, se compra menos.
    otro: Piensa primero qué hace quien compra. Después, si ha cambiado el precio o alguna otra cosa.
```

- **Piezas por hueco,** como aquí, o **una lista común** para todos los huecos: `piezas: [Mezcla, Reposo, Filtrado]`. En la lista común cada pieza se usa una vez, salvo con `repetir: true`. Incluye alguna que sobre.
- **Una pieza vacía** (`""`) significa que ahí no va nada.
- **Sobre una imagen:** `imagen: esquema.png` y `huecos: {a: [150, 250], b: [400, 250]}`, en píxeles de la imagen. Usa rótulos cortos.
- **Código:** se supone si el material del reto es código. Se cambia con `codigo: true` o `false`. Las llaves del propio código no molestan: solo es un hueco `{nombre}`, sin espacios y con piezas.

### `ordenar`

```yaml
- tipo: ordenar
  pregunta: Ordena las preparaciones según las fases de la mitosis.
  elementos:
    anafase: Las cromátidas se separan
    telofase: Se forman dos núcleos
    profase: Los cromosomas se condensan
    metafase: Los cromosomas se alinean en el centro
  correctas:
    - [profase, metafase, anafase, telofase]
  errores:
    anafase<metafase: separa_sin_alinear
    telofase!=4: nucleos_antes_de_tiempo
  explicaciones:
    separa_sin_alinear: Para repartirse por igual, los cromosomas se alinean antes de separarse.
    nucleos_antes_de_tiempo: Los núcleos se forman al final, cuando las cromátidas ya están en los polos.
    otro: Sigue a los cromosomas, desde que se hacen visibles hasta que quedan en dos núcleos.
```

- **Los elementos se muestran en el orden en que los escribes,** así que desordénalos.
- **Errores con relaciones:** `a<b` (a va antes que b), `a=1` y `a!=4`. Varias, separadas por comas, se tienen que cumplir a la vez.
- **Mejor cuatro elementos.** Con más, puede que haya que desplazarse.
- Comprueba que solo hay un orden defendible, o añade los demás a `correctas`.

### `senalar`

```yaml
- tipo: senalar
  pregunta: Compra de mercaderías por 500 €, pagada por el banco. ¿Qué anotación está mal hecha?
  material:
    tipo: tabla
    soporte: ficha-blanca
    titulo: Asiento
    filas:
      - [Cuenta, Debe, Haber]
      - [Compras de mercaderías, "500", ""]
      - [Bancos, "500", ""]
  correctas: [f2c2]
  errores:
    f1c2: gasto_al_haber
  explicaciones:
    gasto_al_haber: La compra es un gasto, y los gastos se anotan en el debe. Esa está bien.
    otro: Busca un importe que esté en la columna equivocada.
```

- **En un texto o un código** se señala la línea por su número. En un texto no cuentan las líneas vacías.
- **En una tabla,** la celda: `f2c3` es la segunda fila, sin contar la cabecera, y la tercera columna.
- **En una imagen,** zonas del paso: `zonas: {primera: {etiqueta: Primera fase, area: [60, 120, 180, 260]}}`, con x, y, ancho y alto en píxeles de la imagen.
- **`pulsables`** limita lo que responde: `pulsables: [1, 2, 3, 5]`.
- **Una sola respuesta defendible.** Muchos fallos se pueden arreglar en dos sitios. Si te pasa, cambia el material o di en la pregunta qué tiene que seguir igual.

## 4. Material

| `tipo` | Lleva |
|---|---|
| `texto` | `texto` |
| `codigo` | `texto`, con sus sangrías |
| `tabla` | `filas`; la primera es la cabecera |
| `imagen` | `imagen`, un archivo de `material/` en PNG, JPEG o WebP |

- **`soporte`,** opcional: `folio-blanco`, `ficha-blanca`, `nota-blanca`, `carta-blanca`, `ticket-blanco` o `plano-blanco`. Elige el que cuadre con el objeto de la historia.
- **`titulo`,** opcional, y **`tamano_texto`,** 20 por defecto en `texto`, 18 en `tabla` y 16 en `codigo`. En un texto, no bajes de 17.
- **Cabe poco:** unas quince líneas en un folio, contando las que se parten. En código, 48 caracteres por línea en un folio y 50 si se señala. El comprobador avisa si el código no cabe; con el texto, míralo en una captura.
- **Una imagen** se ve a unos 500 × 490 píxeles como mucho. Hazla al doble, con letra que se lea a ese tamaño.
- **Las fórmulas** entran como imagen.
- **Las figuras de los apuntes,** solo si el docente confirma que se pueden publicar.

## 5. Errores y explicaciones

Es la parte que más enseña, y lo que el docente ve después en el informe.

- **De dos a cuatro errores por paso,** los que comete de verdad el alumnado. El nombre describe la confusión, no la respuesta: `ignora_el_orden`, no `fallo_fila_4`.
- **Se miran en orden y vale el primero que coincide.** Pon antes los más concretos.
- **Una condición parcial basta:** `acuerdo=Nominal` se cumple sin importar las demás filas. Para combinar varias, usa una lista:

```yaml
errores:
  - {cuando: {copias: 5, otras: 3}, error: sin_efecto}
  - {cuando: {copias: 9, otras: 2}, error: no_cambia}
```

- **La explicación dice por qué es un error,** sin dar la respuesta. En adquisición se lee con la pregunta delante y hay que poder seguir pensando.
- **Escribe siempre `otro`** en adquisición: una pregunta que ayude a empezar.
- **Nada de «incorrecto» a secas ni de ironía.**

### Qué ve el alumno al fallar

En los pasos con varias partes, lo que está mal se ve en rojo y con una ✗. Al cambiar una parte, su marca desaparece.

| | Adquisición | Repaso, tras el primer fallo |
|---|---|---|
| **Qué se marca** | Todo lo que está mal. Si el mensaje habla solo de una parte, esa lleva además un borde | Todo lo que está mal, sin borde |
| **Qué se lee** | De qué parte habla y la explicación: «En el hueco con borde: …» | «Lo marcado no es correcto. Te queda un intento.» Las explicaciones salen en el resumen final, que señala lo que estaba mal en la última respuesta fallada |

- **En `ordenar`** solo se marcan los elementos que nombra el error y no están en su puesto. Con `otro`, el primero que no va en su puesto.
- **`senalar`, las extensiones y los pasos de una sola parte** no se marcan.
- **Los comienzos los pone el juego:** «En el hueco marcado: …», «En «texto de la fila»: …», «En «etiqueta del campo»: …» o «En lo marcado: …». Escribe la explicación para que se lea bien detrás: no empieces por «En…» ni repitas el nombre de la fila.
- **El mensaje habla de las partes que nombra `cuando`.** Pon ahí las que explica, y solo esas.

## 6. Dos pasos

- **El primero no puede dar la respuesta del segundo.** Al revés no importa: cuando se ve el segundo, el primero ya está cerrado.
- **En repaso se puede llegar al segundo sin haber acertado el primero.** El juego enseña antes la respuesta correcta, pero el segundo paso tiene que entenderse por sí mismo. Dale su propio `material` con lo ya corregido.
- **En otro sitio:** con `zona: sala.zona`, el segundo paso se hace en otra zona, que lleva `pasos` en `juego.yaml`. `texto_otra_zona` dice adónde ir y `siguiente` lo añade a la conclusión.

## 7. Extensiones

Una extensión añade un tipo de una sola disciplina. Hoy hay una, `diagrama-estados`: se cambian piezas de un diagrama de estados UML y se prueba con un simulador. Su formato está al principio de `assets/extensiones/diagrama-estados/lector.py`.

Intenta siempre resolver el concepto con los cinco tipos comunes. Hacer una extensión nueva es programar una pantalla y su corrección: proponlo solo si ninguno sirve y avisa de que es bastante más trabajo.

## 8. `CONTENIDO.md`

Lo lee el docente, así que va sin YAML. Empieza con **Estado**. Después, una sección por reto:

- **Concepto y dónde está.**
- **Material,** tal como se verá.
- **Cada paso:** tipo, pregunta, piezas u opciones, respuesta correcta y una tabla con los errores previstos (nombre, respuesta que lo delata y explicación), más «otro». Al final, lo que se lee al acertar.
- **Pistas, solución y recompensa.**

Y para terminar: título y subtítulo, presentación, textos de cada zona (también los de cuando ya está resuelta), objetos, cerraduras, aviso de fin de tiempo, finales, decisión del ODS con su tabla, y encuesta. Si se escriben ahora, no aparecen textos sin revisar al construir.

## 9. Antes de enseñárselos al docente

- [ ] He resuelto cada paso solo con el material y los apuntes, y sale lo mismo.
- [ ] No hay otra respuesta defendible sin aceptar.
- [ ] El código se ha ejecutado y los cálculos se han repetido.
- [ ] Cada error previsto lleva de verdad a esa respuesta.
- [ ] La segunda pista sirve sola.
- [ ] El material contiene lo que hace falta y no delata la respuesta.
- [ ] Los datos inventados están marcados como tales.
