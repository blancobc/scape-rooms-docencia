# Twee 3 + SugarCube: convenciones del proyecto

El fichero `03_estructura.twee` es la **fuente de verdad de la estructura**. Es un prototipo jugable en Twine, no el juego final: textos breves (resumen de la escena + la pregunta), sin pulir. El guion completo va en `05_guion.md` y en Ren'Py.

## Formato Twee 3 básico

```
:: StoryTitle
La factura de la luz

:: StoryData
{
  "ifid": "8F1C2E2A-6B1D-4C8E-9C51-2B7F0B6A1D23",
  "format": "SugarCube",
  "format-version": "2.37.3",
  "start": "Inicio"
}

:: NombreDelPasaje [etiqueta1 etiqueta2] {"position":"600,200","size":"100,100"}
Texto del pasaje con [[un enlace|OtroPasaje]].
```

- El IFID debe ser un UUID v4 en mayúsculas y único por historia (genera uno con `python -c "import uuid;print(str(uuid.uuid4()).upper())"`).
- Las posiciones (`position`) son opcionales; ponerlas en rejilla (múltiplos de 150) hace que Twine muestre un mapa ordenado. Organiza por columnas: inicio a la izquierda, final a la derecha, cada concepto en una fila.
- Nombres de pasaje: sin tildes ni espacios raros es más fácil convertirlos a Ren'Py (`Hub`, `C01_Cafeteria`, `C01_P1`). El script los normaliza igualmente.

## Enlaces reconocidos por los scripts

- `[[Texto|Destino]]`, `[[Texto->Destino]]`, `[[Destino<-Texto]]`, `[[Destino]]`
- `[[Texto|Destino][$var to 1]]` (enlace con asignación)
- `<<goto "Destino">>`, `<<link "Texto" "Destino">>`, `<<button "Texto" "Destino">>`

## Etiquetas (tags) con significado

| Etiqueta | Significado |
|---|---|
| `meta` | Pasaje de información, no forma parte del grafo (p. ej. `ConceptosClave`) |
| `c:c01` | El pasaje trabaja el concepto c01 (puede tener varias) |
| `pregunta` | El pasaje contiene una pregunta evaluable (junto a `c:c0X`) |
| `hub` | Pasaje central de un patrón hub |
| `gate` | Puerta: solo se cruza si se han visto los conceptos indicados con `req:` |
| `req:c01` | Concepto requerido para cruzar la puerta (una etiqueta por concepto) |
| `final` | Pasaje final (puede haber varios) |
| `extra` | Contenido opcional (curiosidad, ampliación) |
| `ods` | Pasaje donde aparece el vínculo con el ODS |

## Pasaje `ConceptosClave` (obligatorio)

Lista los conceptos clave; el validador lo usa como referencia.

```
:: ConceptosClave [meta]
c01: Primer principio de la termodinámica
c02: Rendimiento de una máquina térmica
c03: Bomba de calor y COP
```

## Seguimiento en SugarCube (para que el prototipo sea jugable)

```
:: StoryInit
<<set $vistos to []>>
<<set $aciertos to 0>>
```

En cada pasaje de concepto: `<<run $vistos.pushUnique("c01")>>`.

Hub:
```
:: Hub [hub]
Estás en la cafetería. ¿A dónde vas?
<<if not $vistos.includes("c01")>>[[Ir al laboratorio|C01_Lab]]<</if>>
<<if not $vistos.includes("c02")>>[[Hablar con Dani|C02_Dani]]<</if>>
<<if $vistos.includesAll("c01","c02")>>[[Salir hacia la reunión|Puerta]]<</if>>
```

Pregunta (prototipo; en Ren'Py tendrá feedback completo):
```
:: C01_P1 [pregunta c:c01]
Marta: "Si el radiador gasta 1 kWh, ¿cuánto calor da?"
[[1 kWh (correcta)|C01_P1_ok][$aciertos++]]
[[Más de 1 kWh|C01_P1_mal]]
```

Para no inflar el grafo, se permite que las respuestas de una pregunta apunten todas al mismo pasaje siguiente; anota la correcta entre paréntesis en el texto del enlace o en un comentario `/* correcta: B */`.
