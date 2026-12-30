# Reconciliación curricular y las ocho piezas del Management Trace

**Fecha:** 2026-12-30 · **Rama:** `phase-12-curriculum` · **Mandato:** docente del 2026-12-30 (puntos 1 y 2)
**Estado:** medido. **Nada adoptado, nada aprobado, nada concedido, ninguna casilla añadida.**

Este documento registra **dos mediciones** y las decisiones que dejan abiertas. No cambia una línea de producción:
las dos capas nuevas son arneses `test_*` de **sólo lectura** que la aplicación no alcanza
(`test_the_application_reaches_no_analysis_harness.py`).

| capa | qué mide | pruebas |
|---|---|---|
| `test_curricular_coverage_reconciliation_analysis.py` (`CR-1`) | las cuatro afirmaciones del mandato sobre la cobertura | — |
| `test_management_trace_eight_pieces_analysis.py` (`EP-1`) | las ocho piezas de evidencia contra el registro determinista | — |
| `test_curricular_coverage_reconciliation.py` | las guardas de las dos, con su control positivo | **32** |

---

## 1 · Lo que el mandato dice, separado en cuatro enunciados

> «Reconcilia `TD-250`, `TD-531` y sus sucesores: las órdenes demuestran ejecución pero no comprensión causal; la
> priorización no equivale a razonamiento; la reevaluación no equivale a comprensión. **No infles la cobertura
> curricular para reducir el número de huecos.** La oportunidad educativa **no debe depender exclusivamente de que
> un observable cambie**.»

Son **cuatro** afirmaciones y el repositorio las trataba como una. `TD-559` declaró `TD-250` resuelta y `TD-560`
declaró `TD-531` resuelta, con su código en el árbol: `curricular_behaviors.WEAK_FOR_REASONING` y
`curricular_gap_kind.classify_binding`. Lo que sigue **no cree esa declaración ni la niega**: la mide enunciado por
enunciado, derivando la respuesta de las propias declaraciones del repositorio
(`curricular_behaviors.EVIDENCE_OF_THE_KIND` y `REQUIRES_REASONING`), sin una sola tabla escrita a mano.

| afirmación | campos que nombra | estado medido |
|---|---|---|
| las órdenes demuestran ejecución pero no comprensión causal | `action.orders` | **implementada** · está en `WEAK_FOR_REASONING` |
| la priorización no equivale a razonamiento | `priority` | **implementada** · está en `WEAK_FOR_REASONING` |
| **la reevaluación no equivale a comprensión** | `reassessment.resident`, `reassessment.timing` | **NO implementada** · los dos siguen **fuertes** |
| la oportunidad educativa no depende de que un observable cambie | — (habla de una ocasión, no de un campo) | **se cumple** · medido en §4 |

**La resolución del 2026-12-28 cubre dos de las tres, no las tres.** No es un matiz de redacción: `REASSESSMENT` no
está en `REQUIRES_REASONING` y sus dos campos no están en `WEAK_FOR_REASONING`, de modo que un comportamiento que
pretende observar **razonamiento causal** puede quedar observado sólo por la casilla de la reevaluación.

### 1.1 · La contradicción, declarada y no resuelta

`curricular_behaviors` dice, con todas sus letras, lo contrario del mandato:

> `WEAK_FOR_REASONING = ("priority", "action.orders")` · «los dos únicos campos que no bastan» · «todo lo demás que
> el registro lleva son palabras del residente sobre el problema, su expectativa o **su reevaluación**, y ésas sí
> evidencian lo suyo».

Las dos son fuentes del proyecto. CLAUDE.md manda señalar la contradicción y **pedir decisión**, no elegir en
silencio ni crear una tercera versión, así que la tercera afirmación queda **medida y no adoptada**, exactamente
como `TD-250` dejó la regla conjuntiva. Es `TD-830`.

---

## 2 · Las cifras de cobertura, antes y después de la medición

| lectura | vinculados | huecos |
|---|---:|---:|
| publicada hoy (`TD-566`, 2026-12-28) | **30** de 33 | **3** |
| con la tercera afirmación aplicada | **29** de 33 | **4** |

**Los huecos suben**, y ése es el resultado correcto: el mandato prohíbe inflar la cobertura, y la única dirección
en la que esta medición puede mover el conteo es hacia abajo. `test_a5` lo exige sobre cuatro conjuntos débiles
distintos, no sólo sobre el de la tercera afirmación.

**Cambia exactamente un comportamiento**, y se nombra entero:

| comportamiento | frase | clases que pretende | campos exigidos hoy | lo llevaría |
|---|---|---|---|---|
| `R3-01·b2` | «Compares that action with monitored reassessment using the actual response.» | `CAUSAL_REASONING`, `REASSESSMENT` | `reassessment.resident`, `reassessment.timing` | `reasoning.problem_representation`, `reasoning.rationale` |

La frase pide que el residente **compare**. La casilla de la reevaluación dice **qué** va a volver a mirar y
**cuándo**; no dice que haya comparado nada. Es el mismo argumento, palabra por palabra, con el que la decisión del
2026-12-28 retiró `priority` y `action.orders`: ninguna de esas dos cosas es la comprensión.

### 2.1 · La degeneración de `TD-250` sigue cerrada, y el detector no es vacuo

| lectura | comportamientos que un campo débil, solo, volvería observados |
|---|---:|
| hoy, con la regla de campos exigidos | **0** |
| control positivo: la regla anterior a `TD-250` (cualquier campo vinculado basta) | **10** |

Los diez son material real, no un caso inventado, y entre ellos están los tres que `TD-250` nombró (`R1-04·b1`,
`R3-01·b2`, `R2-01·b2`). Un detector que nunca dispara no demuestra nada.

### 2.2 · La regla conjuntiva: medida, no adoptada

Su **alcance estructural** son **12** de los 33 comportamientos —los que exigen más de un campo— y no depende de lo
que nadie haya escrito. Su efecto sobre una lectura concreta ya lo mide
`test_curricular_strategy_space_analysis.strict_reading`, que **no se rehace** (`test_c2` comprueba que esta capa la
nombra y no la copia). Adoptarla mueve conteos publicados: es decisión docente (`TD-250`, todavía abierta).

---

## 3 · Las ocho piezas de evidencia, con el campo exacto de cada una

El repositorio ya declara **siete** dimensiones del razonamiento de manejo, cada una con los caminos del registro que
la llevan y el momento al que pertenece (`test_reasoning_evidence.DIMENSIONS`). Esta capa **las lee**; ningún campo
de la tabla se eligió aquí, y `test_e2` comprueba contra `curricular_view.STEP_PATHS` que ninguno esté inventado.

| # | pieza del mandato | campo del registro | momento | casilla que la pregunta | estado |
|---|---|---|---|---|---|
| 1 | qué cree que está pasando | `reasoning.problem_representation`, `reasoning.rationale` | al decidir | `working_model` | **la lleva y una casilla la pregunta** |
| 2 | qué intenta conseguir | `priority` | al decidir | **ninguna** | **la lleva y ninguna casilla la pregunta** |
| 3 | qué interviene | `action.orders`, `action.execution_status` | al decidir | `action` | **la lleva y una casilla la pregunta** |
| 4 | qué espera que ocurra | `expected_by_resident` | al decidir | `expected_effect` | **la lleva y una casilla la pregunta** |
| 5 | cuándo planea reevaluar | `reassessment.resident`, `reassessment.timing` | al decidir | `reassessment_target` | **la lleva y una casilla la pregunta** |
| 6 | qué observa después | `observed.changes`, `observed.events`, `observed.not_comparable` | tras avanzar el reloj | ninguna | **la lleva, pero su procedencia es el simulador, no el residente** |
| 7 | cómo lo interpreta | `priority`, `reasoning`, `expected_by_resident`, `reassessment.resident` | **en una decisión posterior** | — | **sin campo propio: se lee de las casillas de la decisión siguiente** |
| 8 | qué mantiene, detiene o modifica | `action.orders`, `priority` | **en una decisión posterior** | `action` | **sin campo propio: se lee de las casillas de la decisión siguiente** |

**Cuatro de las ocho** tienen campo y casilla. **Cuatro no**, cada una por una razón distinta:

* **la 2** tiene campo y **ninguna casilla la pregunta**: de las seis ranuras del razonamiento, el encuentro pregunta
  **cuatro** (`reasoning_questions.QUESTIONS`) y las otras tres —`rationale`, `management_priority`,
  `preservation_goal`— las **compone un analizador** del texto libre. El registro lo dice en la procedencia de la
  ranura (`reasoning_provenance.COMPOSED`). **Componer no es preguntar**, y esa diferencia importa para una pieza que
  además está en `WEAK_FOR_REASONING`;
* **la 6** tiene campo, y el campo es del **simulador**: `observed.*` lleva lo que el encuentro produjo, con
  procedencia `OBSERVED`. Que algo cambiara no es que el residente lo viera. Es `TD-280`, que sigue abierta;
* **la 7** y **la 8** no tienen campo propio: la propia declaración del repositorio las lee de las casillas de la
  decisión **siguiente** (`AT_A_LATER_DECISION`). Es la lectura parásita que `retrospective_capture` dice que
  **sustituye** donde hay captura, y la pieza 8 además sólo se ve en dos campos que la decisión del 2026-12-28 ya
  declaró débiles para razonamiento.

### 3.1 · La pieza que las siete dimensiones no cubren

De las ocho del mandato, **siete** corresponden una a una con las siete dimensiones declaradas. La que **no** tiene
dimensión es **«qué intenta conseguir»**: `priority` aparece sólo *dentro* de `INTERPRETATION` y de `NEW_DECISION`,
que son de otro momento. El objetivo de la intervención no es hoy una pieza propia del registro.

---

## 4 · Los tres límites del mandato, medidos

### 4.1 · La oportunidad no depende de que un observable cambie

| medición | resultado |
|---|---:|
| comportamientos cuya evidencia **exigida** es un observable | **0** de 33 |
| control positivo: un vínculo escrito a propósito sobre `observed.changes` | el detector **dispara** |

El cero es **estructural, no una lista**: `curricular_behaviors.CONTEXT_PREFIXES` incluye `observed.` y `state_`, y
`bindings_of` manda todo camino con esos prefijos a `context`, que nunca vuelve observado un comportamiento. Y la
ocasión misma la decide `observation_opportunities.resolve`, que lee la declaración congelada **con** el encuentro
(DF-1, 2026-09-27) y su firma docente: no mira ningún valor del paciente, ni antes ni después.

Medido también sobre la casilla con compuerta: el mismo turno con el observable **quieto** y **movido** da la misma
ocasión (`test_d3`). La regla de `retrospective_capture.pending_for` es «la última decisión que corrió y cuya
respuesta ya llegó», no «la última en la que algo cambió».

### 4.2 · Una oportunidad perdida queda declarada y no se reconstruye

* el estado existe por su nombre: `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`, y su significado dice literalmente que
  **no es un hallazgo sobre la capacidad del residente**;
* la evidencia de la reflexión posterior **nunca cambia un estado** (`REFLECTION_BINDINGS[...]["changes_the_state"]`
  es `False` en todas) y se cuenta **aparte** de `states`: sumarla a `OBSERVED` convertiría unas palabras escritas
  después en conducta durante el encuentro;
* las dos fuentes viajan nombradas: `CONDUCT_DURING_THE_ENCOUNTER` y `REFLECTION_AFTER_THE_ENCOUNTER`.

### 4.3 · El comparador experto no es una clave de respuestas

El comparador del registro es `expected_by_model`, con procedencia `MODEL_DERIVED`. La pantalla real lee con
`clinical_trace_view.PROFILE`, que **es** `clinical_trace.NO_PROFILE`, así que el registro que el residente ve lleva
**0** valores del modelo y el campo queda vacío. El campo sigue existiendo: lo que se mide es que hoy no puede
leerse como la respuesta correcta. Qué comparador se ofrece, y dónde, es decisión docente.

---

## 5 · Hallazgo material · ninguna de las tres capturas llega al registro determinista

El repositorio ya tiene **tres** casillas de captura, las tres **apagadas por omisión**. Se midió, construyendo un
turno con las tres claves puestas y **leyendo el registro**, cuál aparece:

| captura | clave del evento | compuerta | ¿llega al registro como lo lee la pantalla? | ¿llega si se le entrega el puente? |
|---|---|---|---|---|
| `retrospective_capture` (`RC-1`) | `retrospective_comparison` | `MRS_RETROSPECTIVE_COMPARISON` | **no** | **no** |
| `framing_capture` (`FC-1`) | `framing_response` | `MRS_FRAMING_CAPTURE` | **no** | **sí** |
| `non_intervention_capture` (`NI-1`) | `non_intervention` | `MRS_NON_INTERVENTION_CAPTURE` | **no** | **no** |

Son **dos** problemas distintos, no uno:

1. **`clinical_trace` no tiene lector** para `retrospective_comparison` ni para `non_intervention`. El único lector
   de una captura que existe es `clinical_trace._framing_use`, que lee `context["framing_responses"]`;
2. **la pantalla real no arma ese puente.** `clinical_trace_view.clinical_context_of`, medido sobre un caso del banco
   que sí entrega material de encuadre (`acs_54m_inferior`), devuelve `("handover",)` y **nunca**
   `framing_responses`: arma el **material** que el encuentro entregó y no la **respuesta** del residente. Y no hay
   otro llamador: en todo el árbol, `framing_responses` aparece **sólo** dentro de `clinical_trace.py` y en arneses
   `test_*`, así que **ningún módulo de producción entrega esa clave**. `framing_use` queda vacío en todo encuentro
   aunque la captura haya escrito, y `framing_use.*` son precisamente los dos caminos con los que `CLOSED_GAPS` cerró
   `R1-07·b1` y `R2-03·b2`.

Esto **no** contradice lo que `TD-566` informó —el lector `CT-4` existe y el léxico nombra sus caminos—, pero sí
acota qué significa: la mitad de conducta de esos dos huecos está cerrada **en el léxico y en el lector**, y no en el
camino que va de la casilla al registro. Es `TD-831`.

---

## 6 · Las cuatro condiciones de una casilla nueva, comprobadas sobre código que ya existe

El mandato pone cuatro condiciones a cualquier casilla nueva. No se comprueban sobre una propuesta: se comprueban
sobre las **tres capturas que ya están en el árbol**, que es la única forma de ver que las condiciones *se pueden*
cumplir.

| condición | `RC-1` | `FC-1` | `NI-1` |
|---|:--:|:--:|:--:|
| se ofrece sólo donde la ocasión se **mide**, no en cada turno (regla de ocasión + negativas medibles) | ✅ | ❌ | ✅ |
| no duplica un campo que ya existe (clave propia, nunca una de las seis ranuras) | ✅ | ✅ | ✅ |
| no convierte el encuentro en un cuestionario (una ocasión a la vez; compuerta apagada por omisión) | ✅ | ✅ | ✅ |
| distingue observación contemporánea de recuerdo retrospectivo (minuto escrito + procedencia declarada) | ✅ | ✅ | ✅ |

Lo que le falta a `FC-1` se **declara** en vez de taparse: no tiene vocabulario de negativas medibles (`REFUSALS`),
que las otras dos sí tienen. Eso no la vuelve inválida; dice que su ocasión no se puede auditar razón por razón.

**Ninguna casilla nueva se propone**, y el conteo lo fija una prueba: `proposals()["boxes_proposed"] == 0`. Para las
piezas 6 y 7 **la casilla ya existe** (`RC-1`, con la pregunta «¿Qué observaste después de tu última orden, y cómo se
compara con lo que habías dicho que pasaría?», que el propio clasificador del repositorio lee como
`ASKS_ABOUT_WHAT_ALREADY_HAPPENED`). Lo que falta es el **lector**, y un lector nuevo de `clinical_trace` es una
**versión nueva del registro** y un registro **sucesor**, nunca una corrección (`FD-RECORD-01..04`): es decisión
docente y de arquitectura, y no se toma aquí.

---

## 7 · Vigencia del trabajo previo, comprobada y no rehecha

| medición previa | fuente | vigente |
|---|---|---|
| el encuentro no tiene casilla donde el residente diga qué vio | `TD-280` · `docs/PHASE3_REASONING_TEMPORAL_ADAPTATION.md` | **sí** · pieza 6, §3 |
| el intento marca toda la revisión retrospectiva y tres de sus cuatro preguntas no miran atrás | `TD-281` · `TD-745` | **sí** |
| el material real con palabras de un residente es un encuentro, dos pasos, **un** par | `test_reasoning_adaptation.py` | **sí** |
| la única comparación escrita del material real está en la casilla que pide otra cosa | `TD-332` | **sí** |

Las cuatro se comprobaron corriendo sus propios arneses —`test_reasoning_adaptation.py`,
`test_reasoning_consolidation.py`, `test_retrospective_capture.py`, `test_framing_capture.py`,
`test_contextual_opportunities.py`: **237 pruebas, verdes**— y **ninguna se rehízo**.

---

## 8 · Lo que no se tocó

Sin fisiología nueva, sin parámetro elegido ni calibrado. Sin tocar `clinical_core/`, el lector de órdenes,
`family_parser.py`, `active_order_context.py`, `family_engine.py`, `clinical_cases.py`, `cognitive_generator.py`,
`validation/`, los baselines, las instantáneas, las concesiones ni ningún registro sellado de `docs/revision/`. Sin
ampliar ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`). **Sin añadir ninguna casilla, ninguna
pregunta y ningún campo al encuentro**; lo que el residente ve no cambió. Sin aprobar ningún marco, sin conceder
ninguna etapa —las seis siguen `NOT_GRANTED` para los tres programas declarados, medido— y sin producir ningún
puntaje, ranking, calificación ni certificación de competencia. Sin IA, sin red, sin persistir nada y sin iniciar el
piloto.
