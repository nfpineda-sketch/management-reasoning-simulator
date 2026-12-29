# Los escritores sin consecuencia observable, uno por uno (TD-596)

**Decisión que lo autoriza:** punto 3 del mandato del 2026-12-29 — «Diagnostica individualmente los tres
escritores … Corrige los defectos de integración y **ajusta la matriz para que no atribuya funcionalidad
inexistente**. **No confundas la ausencia de un cambio visible inmediato con la ausencia de efecto fisiológico.**»

## 1. Primero hubo que arreglar la medición

Preguntar «¿qué mueve este escritor?» comparando el minuto 0 con el minuto 20 le atribuye al escritor **la deriva
del propio núcleo**. La pregunta correcta compara dos corridas del mismo paciente, mismo arribo y mismo perfil, una
con el escritor y otra sin ninguno, al mismo minuto: la diferencia **atribuible**.

## 2. El diagnóstico

| escritor | clase | ¿defecto? |
|---|---|:-:|
| `acs:acs-congestion` | activación depende de una condición legítimamente ausente | **no** |
| `pulmonary_embolism:pe-lung-water` | activación depende de una condición legítimamente ausente | **no** |
| `asthma:p3-asthma-obstruction` | activo pero **desconectado** de sus consecuencias | **sí** |

La cuarta clase, «no escribe ningún estado», queda **vacía**.

### `acs:acs-congestion` — no es un defecto
Su condición es `state.P < 1`: la bomba por debajo del arribo. Aislado, `P` nunca baja y por eso no contribuye.
**Junto a su compañero `acs-pump`, que es quien la baja, aporta +0,061781 de agua pulmonar en veinte minutos** sobre
`acs_70f_left_main`. Medirlo solo era lo que lo hacía parecer muerto.

### `pulmonary_embolism:pe-lung-water` — no es un defecto
Su condición es `congestion_per_min > 0`: que el caso declare edema pulmonar **independiente** de la embolia. Vale
`0.0` en los **dos** casos de la familia, porque ninguno lo declara, y eso es clínicamente correcto: no toda
embolia tiene edema. El cero es la respuesta, no un hueco.

### `asthma:p3-asthma-obstruction` — el único defecto
Contribuye **siempre** y mueve `aux.mechanics_efficiency` (1,0 → 0,905 en veinte minutos), y **ningún observable la
lee**. El hueco está en la **lectura**, no en el mecanismo: el núcleo no lee el trabajo respiratorio, que es el
mismo hueco que `TD-352` ya midió en el edema. Conectarlo **no exige inventar una constante**.

## 3. La matriz, corregida

Decía «tres mecanismos activos sin consecuencia observable». Dice ahora: **seis hablan, dos tienen su condición de
activación ausente y uno es un defecto**. La corrección va en las dos direcciones — ni infla la funcionalidad, ni
atribuye una disfunción que no existe.
