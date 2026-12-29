# Juegos en modo escape

Escape rooms digitales para practicar contenidos de una asignatura. Se juegan de forma individual y contra el reloj: el alumnado explora salas, busca el material, resuelve los retos y abre cerraduras. Incluyen encuestas antes y después, y un CSV por partida.

| Juego | Asignatura | Uso | Duración | ODS | Cómo jugar |
|---|---|---|---|---|---|
| [Operación Vaso Doble](vaso-doble/README.md) | Ingeniería del Software I | Adquisición | 30 minutos | 12, Producción y consumo responsables | [Windows y Linux](vaso-doble/README.md#jugar) |
| [Que no falte nadie](que-no-falte-nadie/README.md) | Estructuras de Datos | Adquisición | 30 minutos | 13, Acción por el clima | [Windows y Linux](que-no-falte-nadie/README.md#jugar) |
| [Signatura perdida](signatura-perdida/README.md) | Introducción al Software | Repaso | 30 minutos | 12, Producción y consumo responsables | [Windows y Linux](signatura-perdida/README.md#jugar) |
| [La vasija desaparecida](vasija-desaparecida/README.md) | Bases de Datos | Repaso | 45 minutos | 16, Paz, justicia e instituciones sólidas | [Windows y Linux](vasija-desaparecida/README.md#jugar) |

- **Adquisición** significa que el tema se está dando: hay intentos sin límite, una explicación tras cada error y pistas.
- **Repaso** significa que el tema ya se ha dado: hay dos intentos por paso, una pista por reto, y las explicaciones y las soluciones se ven al final.
- **La duración** es la del reloj. Las encuestas y la presentación llevan unos 10 minutos más. Es una estimación: todavía no se ha medido con alumnado.

Para jugar se descarga un ZIP, sin instalar nada. Cada juego explica también cómo modificarlo con Ren'Py.

Los juegos se crean con la [skill escape-room-evaluable](../skills/escape-room-evaluable/SKILL.md), que sirve para hacer otros a partir de los apuntes de cualquier asignatura.

**Para docentes:** `juego.yaml` contiene las respuestas de todos los retos. También van dentro de cada ZIP.

**Para cambiar la plantilla o un juego:** las pruebas automáticas están en [pruebas](pruebas/README.md).
