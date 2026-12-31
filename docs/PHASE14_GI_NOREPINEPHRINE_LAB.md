# Fase 14 · La sexta intervención de la hemorragia digestiva, con sus tres capas separadas

**Estado:** conectada al laboratorio y medida en sesión real. **No se cambió ninguna física, ninguna constante,
ningún adaptador registrado y ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

**Encargo que lo autoriza:** «conecta la sexta intervención […] Mantén explícita la diferencia entre **efecto
fisiológico**, **ejecución logística** y **orden solicitada**.»

## 1. Qué faltaba, exactamente

`docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §7 mide que la norepinefrina «no llega por **ningún** camino hoy». Eso es
cierto del **camino del núcleo** y falso de los otros dos: el motor heredado la lee, la ejecuta y la asienta, y
`runtime_tone_support` ya sabía convertir esa ejecución en **un** escritor del soporte vasoconstrictor común. Lo que
faltaba no era ni la física ni el mapeo: era que el laboratorio pudiera **leer las tres capas por separado dentro de
una sesión real**.

## 2. Las tres capas, que no son la misma cosa

Medido sobre `gi_bleed_57m` con el guion «reevaluar 10 · iniciar a 8 mcg/min · reevaluar 15 · aumentar a 16 mcg/min
· reevaluar 20» (`test_gi_norepinephrine_lab.py`, 13 pruebas).

### 1 · La orden **solicitada** — lo que el lector congelado entendió

| minuto | tal como se escribió | operación | tasa | unidades |
|---:|---|---|---:|---|
| 10 | `Start norepinephrine at 8 mcg/min` | `start` | 8,0 | mcg/min |
| 26 | `Increase norepinephrine to 16 mcg/min` | `adjust` | 16,0 | mcg/min |

Se lee **como está escrita**, antes de que ningún motor la complete, y **existe aunque el núcleo no represente el
fármaco**.

### 2 · Su **ejecución logística** — qué hizo con la ÚNICA infusión del encuentro

| minuto | desenlace | llevada | tasa ordenada | actúa por primera vez sobre |
|---:|---|:-:|---:|---|
| 10 | `STARTED` | sí | 8,0 mcg/min | `[10, 11]` |
| 26 | `INCREASED` | sí | 16,0 mcg/min | `[26, 27]` |

Huecos declarados: **0**. Esto es la ejecución del **motor**, espejada; **no es un efecto**.

### 3 · Su **efecto fisiológico** — lo que la presión del núcleo hizo con ello

La **misma** entrada capturada, repetida por la **misma** primitiva única, una vez con el escritor y otra sin él:

| cantidad | con el escritor | sin él | mayor diferencia | al minuto |
|---|---:|---:|---:|---:|
| `map` | 69,21 | 56,14 | **13,64** | 33 |

Separan **12** cantidades: `sbp`, `dbp`, `map`, `monitor_rate_bpm`, `respiratory_rate`, `crt_s`, `lactate`,
`consciousness_level`, `T`, `D`, `aux.sympathetic_drive`, `aux.lactate_excess_mmol_l`.

### Los dos controles que hacen que la tercera capa signifique algo

| control | resultado |
|---|:-:|
| **no hay efecto antes de su causa**: las dos corridas son idénticas hasta el minuto de la primera orden llevada | **sí** |
| **declarar el lector sin escribir en él no mueve nada**: una tercera corrida con la ganancia declarada y sin escritor es idéntica a la del perfil comprometido | **sí** |

El segundo es el que separa «declarar el lector» de «escribir en él». Si fuera falso, la ganancia sola estaría
moviendo al paciente.

### Un minuto de retraso, medido y declarado

La orden del minuto 10 actúa por primera vez sobre `[10, 11]` —el escritor contribuye en `start_minute + 1`— y la
presión que un lector vería se separa en el minuto **12**. Es la estructura ordinaria del integrador, **no** un
defecto, y la cifra está fijada para que un cambio se vea. Deuda: `TD-913`.

## 3. Las siete comprobaciones de «conectado»

| # | comprobación | dónde se mide | resultado |
|---|---|---|:-:|
| 1 | existencia del lector | `test_a1` | `ShadowSession.tone_support_witness`, invocable |
| 2 | disponibilidad del dato | `test_c1` | tres capas, `refused = None` |
| 3 | procedencia | `test_a2`, `test_d1` | testigo, sus cuatro cantidades, contrafactual y veredicto del linaje |
| 4 | **paso por la sesión** | `test_c1`, `test_c2` | `LabSession.norepinephrine()` en sesión real |
| 5 | escritura | `test_b2` | `NorepinephrineRateHistory`, contribuidor del núcleo, reconstruido desde su especificación |
| 6 | lectura en pantalla | `test_e1` | tres bloques separados en `candidate_lab/ui.py` |
| 7 | **persistencia durante la evolución** | `test_c3` | la diferencia sigue en el último minuto y sigue el cambio de tasa |

## 4. La compuerta de linaje: publicada, no desactivada

`runtime_tone_support.availability()` devuelve hoy:

> «the live common core PHASE2_AMENDMENT_7 is not a certified member of the core lineage: CANDIDATE
> (active_core_certified)»

Esta lectura **lo publica palabra por palabra** dentro del propio dato (`core_lineage`) y **no lo evade para
nadie**: `with_tone_support` y `ToneSupport.profile` siguen exactamente como estaban y siguen deteniéndose ante el
linaje — hay un control marcado `real_core_lineage` que lo comprueba. La ganancia del lector se declara en una
**copia del perfil que se construye y se descarta**, que es el mismo contrato que el testigo ácido-base de P13-01 usa
ante la negativa de `GI-D3`.

Correr un núcleo `CANDIDATE` **es la razón de existir de este laboratorio** y su cabecera ya lo declara
(`candidate_lab/session.py`: «la compuerta de linaje tampoco [lo detiene]: el candidato ES `CANDIDATE`»). Lo que
sería deshonesto es no decir que lo es.

## 5. La cuenta de las intervenciones, sin forzarla

| indicador | antes | después | qué cuenta |
|---|:-:|:-:|---|
| intervenciones que actúan sobre un mecanismo del núcleo · **adaptador registrado** | 5 / 6 | **5 / 6** | sangre, cristaloide, oxígeno, IBP y la hemostasia por la regla del motor (P13-06). **No se movió** |
| intervenciones que actúan sobre un mecanismo del núcleo · **laboratorio** | 5 / 6 | **6 / 6** | la sexta llega por la lectura del laboratorio, sobre una copia del perfil |

**La diferencia entre las dos filas es la deuda `TD-910`,** y está declarada: ningún adaptador registrado declara el
lector, así que la corrida de sombra propia de un encuentro, el conjunto de regiones y los registros certificados
**no cambian**. Cerrarlo exige dos cosas que esta línea no puede dar: que el núcleo vivo sea un miembro
**certificado** del linaje, y una **decisión docente** sobre qué testigo de la región se declara —`CENTER_REFERENCE`
es el que el repositorio ya usa y esta lectura lo nombra, pero **nombrarlo no es elegirlo**.

## 6. Lo que no se tocó

`clinical_core/`, `family_parser.py`, `active_order_context.py`, `family_engine.py`, `clinical_cases.py`,
`validation/`, los baselines, las concesiones, las instantáneas y los registros sellados de `docs/revision/`.
`runtime_authority.SUPPORTED_ACTIONS` no cambió; la concesión viva sigue sin conceder la norepinefrina por esta vía;
ningún adaptador registrado declara el lector; el laboratorio sigue **apagado por omisión** y la sexta intervención
tiene además su propia bandera, `MRS_CANDIDATE_LAB_NOREPINEPHRINE`, también apagada por omisión. Sin titulación
automática, sin objetivo de PAM, sin lazo cerrado, sin dosis por peso y sin validación clínica. Ningún residente ve
nada de esto y nada de esto entra en la puntuación.
