# El calcio no baja el potasio: actúa sobre el umbral

**Fecha:** 2026-12-28 · **Mandato:** punto 3 · **Estado:** candidato experimental, sin magnitud elegida, sin
validación clínica · **Deuda:** `TD-570`

## 1. Lo desconocido no es lo normal

El mandato lo dice con todas sus letras: «la ausencia de un valor de potasio en un caso no equivale a un potasio
normal. Conserva la distinción entre dato desconocido, valor declarado y estado fisiológico candidato».

Hasta hoy esta capa hacía exactamente lo que el mandato prohíbe: un caso sin potasio declarado entraba con
`NEUTRAL_K_MMOL_L = 4.2`. Los tres estados son ahora explícitos y tienen **consecuencia ejecutable**:

| Estado | Qué es | Consecuencia |
|---|---|---|
| `UNKNOWN_NOT_A_NORMAL_VALUE` | el caso no lo declara | la vía del potasio **no se lee**; la conducción sale sólo de las vías con entrada, y `potassium_pathway_not_read` lo dice |
| `DECLARED_BY_THE_CASE` | el caso declara un valor | es un dato del paciente y se lee |
| `CANDIDATE_PHYSIOLOGICAL_STATE_OF_THIS_LAYER` | esta capa propondría un valor | sería un **candidato, no un dato**; hoy ninguno está aprobado |

Medido: **1 de 4 casos** declara potasio. Los otros tres ya no reciben 4,2: reciben `None`, y su lectura dice qué
vías se leyeron.

| Caso | Vías leídas | Deterioro | Estado | Potasio |
|---|---|---|---|---|
| `bradycardia_ccb_68m` | bloqueo farmacológico | 0,550 | `slowed` | desconocido |
| `bradycardia_avb3_78f` | bloqueo estructural | 1,000 | `complete_block` | desconocido |
| `bradycardia_bb_54f` | bloqueo farmacológico | 0,600 | `high_grade` | desconocido |
| `bradycardia_hyperk_63m` | membrana del potasio | 0,315 | `slowed` | **7,6 declarado** |

## 2. El mecanismo: dos extremos, dos intervenciones

La excitabilidad de una célula cardíaca no la fija el potasio ni el calcio por separado: la fija la **distancia
entre el potencial de reposo y el potencial umbral**. Las dos intervenciones actúan por extremos distintos.

- El **potasio** extracelular fija el potencial de **reposo** (Nernst: es el ion al que la membrana en reposo es más
  permeable). Al subir, el reposo se hace **menos negativo** y se acerca al umbral; un reposo menos negativo mantiene
  **inactivados** los canales rápidos de sodio, y un canal de sodio inactivado no participa del ascenso rápido: la
  conducción se enlentece.
- El **calcio** no cambia el potasio ni el reposo: desplaza el **umbral** hacia valores menos negativos. La distancia
  se restablece **con el potasio todavía alto**.

Ésa es la razón clínica de que se den las dos cosas y no una en lugar de la otra: el calcio compra tiempo sobre la
membrana en minutos y **no corrige la causa**; lo que baja el potasio tarda más y sí mueve la concentración; y sólo
la diálisis lo saca del cuerpo.

**La firma, medida sobre el paciente real** (`bradycardia_hyperk_63m`, calcio al minuto 5):

| Minuto | Reposo | Umbral | Distancia | Deterioro | Estado | Potasio |
|---|---|---|---|---|---|---|
| 4 | −83,7 | −70,0 | 13,7 | 0,315 | `slowed` | 7,6 |
| 7 | −83,7 | **−63,0** | 20,7 | **0,000** | `intact` | **7,6** |
| 20 | −83,7 | −63,0 | 20,7 | 0,000 | `intact` | 7,6 |
| 40 | −83,7 | −70,0 | 13,7 | **0,315** | `slowed` | 7,6 |

El reposo **no se mueve en ninguna fila**: sólo el umbral. Y al minuto 40 el efecto se agota y el paciente vuelve
exactamente a donde estaba, con el potasio intacto. Ésa es la enseñanza que un mapeo «calcio → baja el potasio»
habría destruido.

## 3. Qué es evidencia y qué es decisión de modelado

Se separan, porque mezclarlas sería presentar una elección como un hecho. Cada cantidad lleva su grado en `GROUNDING`:

**Mecanismo establecido** (electrofisiología clásica, no un hallazgo de este proyecto) — 4 entradas: que el potasio
extracelular fija el reposo; que un reposo menos negativo inactiva los canales rápidos de sodio y enlentece la
conducción; que el calcio desplaza el umbral **sin** cambiar el potasio; que su efecto es rápido y transitorio.

**Inferencia razonada** — 1: que la conducción de este simulador se deje describir por una sola cantidad, la
distancia reposo↔umbral normalizada, en vez de por el curso temporal del potencial de acción.

**Decisión de modelado, NO evidencia** — 4: la pendiente del desplazamiento del reposo por mmol/L, el potasio desde
el que empieza, el tamaño del desplazamiento del umbral por dosis, y el inicio y la duración del efecto. Las cuatro
son **candidatos con tres testigos y ninguno elegido**, y los tres testigos dan tres lecturas distintas (comprobado).
**Que el mecanismo esté establecido no elige ninguna de esas magnitudes.**

## 4. El hallazgo material: dos lecturas de la misma cantidad

Esta capa y la rampa de potasio ya publicada son **dos lecturas de lo mismo** —cuánto deteriora el potasio la
conducción— y **no coinciden**:

| K (mmol/L) | Rampa previa | Membrana LOW | CENTER | HIGH |
|---|---|---|---|---|
| 5,5 | 0,000 | 0,000 | 0,000 | 0,000 |
| 6,5 | 0,400 | 0,100 | 0,150 | 0,225 |
| 7,6 | 0,840 | 0,210 | 0,315 | 0,473 |
| 8,5 | 1,000 | 0,300 | 0,450 | 0,675 |
| 9,0 | 1,000 | 0,350 | 0,525 | 0,787 |

Coinciden en el umbral (5,5: cero las dos) y divergen cada vez más. La rampa **satura** en bloqueo completo desde
8,0; **ningún testigo de la membrana llega a bloqueo completo ni en el límite superior del canal (9,0)** — el más
agresivo se queda en grado alto.

Un potasio de 9,0 sí puede producir bloqueo completo y paro, así que es probable que la membrana sea **demasiado
suave en el extremo alto**. Pero corregirla exige **elegir** la pendiente, el inicio o la referencia, y eso es una
decisión clínica que esta capa no toma. **Las dos lecturas se conservan, medibles lado a lado, y ninguna se elige
aquí** (`TWO_READINGS_OF_THE_SAME_QUANTITY`, con `chosen: None`).

La membrana existe de todos modos por una razón que la rampa no puede cubrir: **la rampa no tiene dónde poner el
calcio**, porque una rampa de concentración no tiene umbral que desplazar.

## 5. Verificación

CPython 3.11.18. `test_phase6_membrane_excitability.py`: **32 aprobadas**. Con la familia y los mecanismos:
**76 aprobadas**. No escribe ningún canal (medido por AST, no por mención) y no importa `clinical_core`. No toca el
núcleo, el lector, el motor heredado ni el banco (comprobado contra el diff).
