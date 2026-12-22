# Fase 3 · La adaptación ante nueva información: el par consecutivo, la compuerta y el material

**Fecha:** 2026-12-22 (encargo docente del 2026-12-22, apartado 1-2 del mandato) · **Rama:** `phase-3-adapt`, desde
`60280f9` · **Filas propuestas:** `FD-ADAPT-01` a `FD-ADAPT-11` · **Deuda:** `TD-280` a `TD-284` ·
**Arnés:** `test_reasoning_adaptation_analysis.py` · **Pruebas:** `test_reasoning_adaptation.py` (**38**, verdes).

Mide la **relación temporal** entre las dimensiones del razonamiento sobre el registro que ya existe. No añade
ninguna casilla, ningún formulario y ninguna pregunta al encuentro; no aprueba ningún marco; no llama a ningún
modelo; no cambia lo que ve el residente y **no llega a ninguna pantalla**. No se tocaron `clinical_core/`, el
lector, `validation/`, los baselines ni ningún registro sellado de `docs/revision/`; ninguna autoridad se amplió y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 1 · Qué ya estaba medido, y qué falta

`test_reasoning_evidence` (FD-REASON-01 a 10, `docs/PHASE3_REASONING_EVIDENCE.md`) ya lee los siete eslabones por
**ciclo**: ancla una decisión, le liga todos los pasos posteriores que el reloj permite y devuelve, con los cuatro
estados del repositorio y las cuatro clases de limitación, si había expectativa antes del resultado y si el registro
conserva palabras escritas después. `FD-CURR3-06` ya dejó declarado que la adaptación **no tiene campo**, porque es
una relación entre pasos, y `adaptation_series` dejó esbozada la serie. Nada de eso se rehace aquí: se importa.

Lo que faltaba es **contar**, y contar obliga a tres decisiones que una lectura que sólo muestra no necesita:

| | El ciclo (capa anterior) | El par consecutivo (esta capa) |
|---|---|---|
| Ventana | el ancla y **todos** los pasos posteriores | el ancla y **sólo** el paso `k+1` |
| Casillas del lado posterior | cualquiera escrita en ese minuto | **sólo** las que miran hacia atrás |
| Indicador | no se cruza | el **mismo** indicador en los dos lados, y que el encuentro lo haya movido |

## 2 · La compuerta, que es la prohibición hecha código

> «No utilices una declaración prospectiva como evidencia de que ocurrió una comparación retrospectiva.»

Toda pieza que este módulo cuenta del lado posterior pasa por `as_retrospective`, que **levanta** con la razón
exacta. Seis negativas, cada una con su sonda en `test_b4`:

| Razón | Cuándo |
|---|---|
| `A_PROSPECTIVE_STATEMENT_IS_NOT_A_RETROSPECTIVE_COMPARISON` | la pieza es del lado prospectivo |
| `THE_SAME_ENTRY_THAT_TOOK_THE_DECISION_IS_NOT_A_LATER_ONE` | es del paso ancla |
| `WRITTEN_BEFORE_THE_RESPONSE_WAS_ON_SCREEN` | su minuto es anterior al de respuesta del ancla |
| `WORDS_THE_APPLICATION_RE_ATTACHED_FROM_AN_EARLIER_ENTRY` | origen `carried`: son las palabras de antes |
| `THE_RECORD_DOES_NOT_SAY_WHEN_THESE_WORDS_WERE_WRITTEN` | sin minuto no hay lado, y no se adivina |
| `A_FORWARD_FACING_SLOT_OF_THE_LATER_ENTRY_IS_THAT_DECISIONS_OWN_EXPECTATION` | la casilla mira adelante |

La última es la que esta capa añade, y no es una impresión: el propio repositorio ya distingue las casillas que se
**arrastran** de las que no (`reasoning_provenance.CARRYABLE` deja fuera la expectativa y la reevaluación «because
they were about a different action», decisión docente 12 del 2026-09-25). En una entrada posterior conviven lo que
el residente dice que **está pasando** —`problem_representation`, `rationale`— con la expectativa, el plan y la
prioridad de la decisión **nueva**. Contar las segundas como lectura de la respuesta anterior sería exactamente la
confusión prohibida, cometida por dentro.

**Los dos controles positivos del encargo, los dos sobre material real:**

* `conflate_the_same_indicator` ofrece la expectativa como si fuera la interpretación **en el caso peor**: el par de
  la hemorragia digestiva, donde los dos lados hablan del **mismo** indicador (`crt`) y el encuentro lo movió. La
  guarda se niega igual, porque lo que distingue a las dos piezas no es el indicador: es el momento. En el mismo
  par, las dos piezas quedan **contadas por separado**, con paso, minuto y origen distintos, y ninguna cita a la
  otra (`test_c1`).
* Con **sólo** la expectativa —el encuentro de desarrollo publicado—, el lado posterior queda
  `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`, nunca «fallido», y su significado del propio repositorio dice que *no es un
  hallazgo sobre la capacidad del residente*. Lo que el paso siguiente **sí** lleva se cita al lado, con la clase de
  limitación que le toca (`test_c2`).

## 3 · Lo medido, par por par

Material con palabras de alguien: **3 pares consecutivos** (uno del encuentro real publicado, dos de los encuentros
que el motor real juega con decisiones autoradas).

| | Celda | Mismo indicador | Adaptación | Órdenes |
|---|---|---|---|---|
| Encuentro publicado (página real) | sólo expectativa antes | — | cambió **sin** citar | +`norepinephrine`, −`blood`, −`fluid` |
| `E2E-R1-04-PULMONARY-EDEMA` (motor) | sólo expectativa antes | — | cambió **sin** citar | −`niv`, =`nitroglycerin` |
| `E2E-R2-01-GI-BLEED` (motor) | **los dos lados** | `crt`, y el encuentro lo movió | cambió **citando** | +`consult`, −`blood`, −`fluid` |

* pares con expectativa antes **y** interpretación posterior del mismo indicador: **1 de 3**;
* pares con sólo la expectativa: **2 de 3**; con sólo palabras posteriores: **0**; con ninguno: **0**;
* la decisión cambió en **3 de 3** y la cita de una respuesta observada está en **1 de 3**.

Una celda es de la pareja de pasos, **no** de la persona, y las cuatro de la adaptación no son cuatro grados: un
cambio no es mejor que una continuación y citar no es mejor que no citar.

## 4 · El material real, con su número

| Fuente | Qué es | Encuentros | Pasos | Pares |
|---|---|---|---|---|
| `test_data/clinical_trace_example_events.json` | texto escrito en la **página** | 1 | 2 | **1** |
| `test_competency_e2e_chain.SETS` | motor real, decisiones **autoradas** | 2 | 4 | **2** |
| `PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET.json` | diez caminos **guionados** | 10 | 80 | 70 |
| `PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json` | los mismos diez sobre **dos** casos | 20 | 160 | 140 |

Los dos conjuntos guionados **se solapan** (los diez caminos del varón son el mismo plan registrado dos veces,
FD-3B-01), así que se reportan aparte y no se suman. Y lo que llevan es material **prospectivo**: de sus 80 pasos,
**0** tienen expectativa del residente y **80** tienen expectativa del modelo. Sirven para medir la capa de lectura y
la compuerta; no pueden mostrar la adaptación de nadie, porque no llevan una sola palabra de un residente.

**Dicho con el número y sin sustituirlo por sondas:** el material con palabras de un residente real es **un
encuentro, dos pasos, un par**. Las sondas de este ciclo —el encuentro truncado, el paso sin bloque de razonamiento
y las piezas sueltas de la compuerta— se nombran como sondas en el nombre de su prueba y no son evidencia de que
nadie razonara ni dejara de hacerlo.

## 5 · Las cuatro clases de limitación, sobre el material real

Cada eslabón que falta lleva **una** de las cuatro, con su porqué medido y su `what_would_close_it`, por
`mre.limitation` y su precedencia declarada. Ninguna salida dice «desempeño insuficiente»: `score_problems` recorre
toda la salida contra las palabras prohibidas del propio registro más las del puntaje, y devuelve **0**.

| Clase | Veces en el material real | Dónde |
|---|---|---|
| mecanismo de captura | **5** | el paso siguiente sólo lleva casillas de la decisión nueva, o el runtime no registró nada |
| interpretación del lenguaje | **1** | «A higher perfusion pressure» nombra la presión **sin decir cuál**, y el léxico no elige por él |
| diseño del caso | **0** | ninguno de los 5 pasos lleva una limitación que el simulador decidiera |
| oportunidad ofrecida | **0** | los tres encuentros avanzaron el reloj en **cada** paso |

Las dos últimas sólo se ven con sondas construidas a propósito (`test_e3`, un paso cuyo reloj no avanza), y eso se
declara en vez de rellenarse. **`TD-283`**.

## 6 · Hallazgos materiales

### 6.1 · El encuentro no tiene dónde decir qué vio, y el mecanismo que sí lo pregunta está fuera del encuentro

El formulario guiado pide cuatro cosas —modelo, prioridad, efecto esperado y reevaluación— y las cuatro miran al
futuro de la decisión que se está tomando. En **2 de 3** pares reales la decisión cambió y lo único que el paso
siguiente lleva son casillas de la decisión nueva: la cita de la respuesta observada **no tiene dónde ponerse dentro
del encuentro**. Que el registro no tenga campo ya estaba dicho (`TD-231`); lo que este ciclo añade es que el cruce
«cambio de decisión × cita de la respuesta» tampoco se puede cerrar, y que el único mecanismo del simulador que
pregunta por lo que ya pasó es la **revisión posterior** (`decision_review`), que es otra fuente y otro momento.
Ligarla al paso del que habla —el identificador `decision-{n}` ya lo permite— es una decisión docente y
arquitectónica. **`TD-280`**.

### 6.2 · El intento marca el bloque entero como retrospectivo, y tres de sus cuatro preguntas no lo son

El intento guarda `"decision_review": {"retrospective": True, …}`. Leídas del propio módulo de la aplicación con
`ast` —no copiadas—, sus cuatro preguntas quedan así por su propio tiempo verbal: **1** pregunta por lo que ya pasó
(«How has your working model changed?»), **2** preguntan qué haría después («What alternative action would you
take?», «What response would you expect…?») y **1** pide las dos cosas en una sola pregunta («What finding or
threshold should influence your next priority?»). Contar el bloque como evidencia de una comparación retrospectiva
sería contar declaraciones prospectivas como si lo fueran. Y la única lectura que hoy existe de esa reflexión
(`curricular_behaviors.reflection_of`) cuenta respuestas **sin distinguir** a qué pregunta contestan. Esta capa lee
campo por campo y nunca la marca del bloque; además, la frase de la pregunta la compone la aplicación («You expected
X. Instead, Y») y **no** entra como evidencia: sólo entra lo que el residente escribió debajo
(`as_the_residents_words`). **`TD-281`**.

### 6.3 · La regla estrecha deja sin contar una comparación que está escrita, y lo dice

En el edema, el residente escribió *«What I expected is what I observed: the saturation rose and the respiratory
rate fell…»* **dentro** de `expected_effect`, que es la casilla que el encuentro pide **antes** de actuar. Esta capa
**no la cuenta** —la casilla mira adelante— y la deja citada con la clase `THE_CAPTURE_MECHANISM` y la frase de que
una persona puede encontrar ahí una lectura de la respuesta que el conteo no lleva. La capa anterior la **muestra**
y dice que qué son esas palabras lo decide quien las lee; las dos lecturas viajan juntas en cada par
(`the_wider_reading_of_the_previous_layer`) y **ninguna corrige a la otra**: una muestra, la otra cuenta, y para
contar hace falta una regla que no se pueda inflar. **`TD-282`**.

### 6.4 · El conteo sigue al material, no a la persona

Las mismas palabras del mismo residente, medidas sobre el encuentro publicado entero y sobre el mismo encuentro sin
su segundo turno, dan **1** par y **0** pares (`the_count_follows_the_material`). Un conteo que se mueve con lo que
el encuentro ofreció no ordena a dos personas, y por eso aquí no hay ninguna cifra por residente: ni grado, ni
proporción, ni orden. Todos los conteos son enteros y nada se divide entre nada (`test_f3`).

## 7 · Verificación

* `test_reasoning_adaptation.py`: **38 pruebas, verdes** con la vista previa de certificación (variable **y**
  `-p test_core_certification_preview`, `TD-271`).
* Junto a las guardas y a las dos líneas anteriores —`test_phase3_reasoning_evidence.py`,
  `test_curricular_strategy_space.py`, `test_phase3_tone_review_records.py` (conteo sellado de módulos raíz) y
  `test_shadow_core_isolation.py`—: **173 pruebas, verdes**.
* `python3 run_regressions.py`: ver el informe del ciclo.
* Los dos módulos nuevos llevan prefijo `test_`, **ningún** módulo de la aplicación los importa, ninguno importa
  `clinical_core` y ninguno importa ni llama a un modelo (`test_i2`, `test_i3`).

## 8 · Lo que esta línea no hizo

No aprobó ningún marco, no declaró ninguna oportunidad, no eligió ni calibró ningún parámetro, no añadió fisiología,
no tocó el lector, `clinical_core/`, las instantáneas, las concesiones ni ningún registro sellado, no amplió ninguna
autoridad, no persistió nada, no cambió lo que ve el residente, no llegó a ninguna pantalla, no inició el piloto y no
llamó a ninguna IA. **Ninguna persona docente ha revisado esta lectura.**
