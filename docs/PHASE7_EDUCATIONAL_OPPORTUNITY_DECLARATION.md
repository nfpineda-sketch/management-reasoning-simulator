# La declaración estructurada de oportunidades educativas

**Decisión que lo autoriza:** punto 6 del mandato del 2026-12-29 (`TD-602`).

Vive en `curricular_chain/opportunity.py` — **dentro del paquete**, para no mover el censo de módulos raíz (369,
intacto) y porque la declaración es parte de la cadena curricular, no de la aplicación.

## 1. Los seis campos, obligatorios y sin relleno vacío

| campo | qué diferencia |
|---|---|
| `competency` | qué competencia pretende ejercitar el caso |
| `situation` | qué situación crea la oportunidad |
| `management_alternatives` | qué alternativas de manejo son posibles |
| `observable_evidence` | qué evidencia sería observable |
| `physiological_capabilities` | qué capacidades fisiológicas necesita el caso |
| `observation_limitations` | qué limitaciones tiene la observación |

Una declaración a la que le falte uno, o que lo deje en blanco, **es un error** — no una declaración incompleta que
ya sirva. Fijado campo por campo.

## 2. La guarda contra el guion, que muerde en los dos sentidos

> «La declaración curricular tampoco debe convertirse en un guion que fuerce una única trayectoria o una única
> respuesta correcta.»

- **una sola** alternativa de manejo → rechazada: «es un guion que fuerza una única trayectoria»;
- **una sola** forma de evidencia observable → rechazada: «un guion que fuerza una única respuesta correcta».

Y la declaración dice de sí misma que **ninguna de las alternativas es la respuesta correcta**: dice qué manejos
son posibles, y el registro guarda cuál eligió el residente y por qué.

## 3. El estado es dinámico y **se calcula**, no se escribe

| estado | cuándo |
|---|---|
| `ABSENT` | el encuentro no la ha creado |
| `AVAILABLE` | la situación existe y el residente aún puede actuar |
| `SUSTAINED` | sigue abierta a lo largo de más de un paso |
| `CLOSED` | el curso o una decisión la terminó |

Sale del curso del encuentro y de lo que el residente decidió, de modo que una oportunidad pueda **aparecer,
mantenerse o desaparecer**. El estado **no es un campo** de la declaración. Y **ninguno es un juicio, una
calificación ni un puntaje**: fijado comprobando que ningún nombre de estado contiene `fail`, `pass`, `score`,
`good` ni `poor`.

## 4. No necesita un deterioro fisiológico

Por omisión `requires_deterioration = False`. Las cuatro formas que el mandato nombra —prevenir una complicación,
mantener estabilidad, decidir no intervenir y planificar una reevaluación— están declaradas como legítimas, y
enlazan con lo ya medido: **cinco de las ocho formas de razonamiento no necesitan un observable en movimiento y
tres lo contradicen**.

## 5. Lo que esto NO hace

- **no declara ninguna oportunidad para ningún caso del banco** (`count = 0`): hacerlo convertiría la estructura en
  un currículo escrito, y es una decisión docente;
- no juzga, no califica y no puntúa;
- no elige una respuesta correcta entre las alternativas;
- no toca `clinical_core/`, el lector, la puntuación ni lo que ve el residente.
