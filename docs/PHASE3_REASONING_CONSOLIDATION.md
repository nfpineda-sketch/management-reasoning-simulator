# Fase 3 · La secuencia consolidada: la reflexión ligada, la comparación escrita y la adaptación

**Fecha:** 2026-12-22 (encargo docente del 2026-12-22) · **Rama:** `phase-4-reasoning`, desde `75c6d06` ·
**Filas propuestas:** `FD-REAS2-01` a `FD-REAS2-10` · **Deuda:** `TD-330` a `TD-333`, con nota en `TD-280`,
`TD-281` y `TD-282` · **Arnés:** `test_reasoning_consolidation_analysis.py` ·
**Pruebas:** `test_reasoning_consolidation.py` (**53**, verdes).

Consolida en **una sola lectura** la secuencia que el encargo nombra —hipótesis → decisión → expectativa →
respuesta → reevaluación → interpretación → nueva decisión—, liga la reflexión posterior a la decisión de la que
habla, distingue por código lo prospectivo de lo retrospectivo, captura mejor la comparación entre expectativa y
resultado, identifica la adaptación ante un resultado que el residente dice que no esperaba y devuelve una lectura
formativa **sin un solo puntaje**. No añade ninguna casilla, ningún formulario y ninguna pregunta al encuentro; no
aprueba ningún marco; no llama a ningún modelo; no cambia lo que ve el residente y **no llega a ninguna pantalla**.
No se tocaron `clinical_core/`, el lector, `validation/`, los baselines ni ningún registro sellado de
`docs/revision/`; ninguna autoridad se amplió y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 1 · Qué ya estaba medido, y qué faltaba

`test_reasoning_evidence` (FD-REASON-01 a 10) lee los siete eslabones por **ciclo**.
`test_reasoning_adaptation_analysis` (FD-ADAPT-01 a 11) estrecha la unidad al **par consecutivo**, cruza los dos
lados por indicador y cruza el cambio de decisión con la cita de una respuesta observada, todo detrás de la
compuerta `as_retrospective` y sus siete razones. **Las dos se importan enteras y ninguna se rehace.** Tampoco se
relaja ninguna: esta capa vuelve a pasar por la misma compuerta y, donde cuenta algo más, lo cuenta **aparte** y
dice por qué.

Lo que faltaba son cuatro cosas que ninguna de las dos capas tiene:

| | Capa del ciclo | Capa del par | Esta capa |
|---|---|---|---|
| Unidad | la decisión ancla y todos sus pasos posteriores | el par `(k, k+1)` | el **tramo**: los siete eslabones del mismo par, leídos seguidos |
| Reflexión posterior | se reporta como otra fuente | se lee campo por campo | se **liga** a la decisión de la que habla, con su minuto |
| Dirección de la pregunta | — | se clasifica y se reporta | **decide** si la respuesta se admite, por código |
| Comparación escrita | se muestra y se deja leer | no se cuenta (dirección de casilla) | se cuenta **aparte**, por el texto y frase por frase |

## 2 · La reflexión posterior, ligada a su decisión (`TD-280`)

El encuentro no tiene casilla donde el residente diga qué vio; el único mecanismo que se lo pregunta es la
**revisión posterior** del intento. Lo que faltaba no era la pregunta —ya existe— sino que su respuesta quedara
ligada al paso del que habla. `reflection_linked_to_its_decision` lo hace por el identificador que el propio
intento guarda (`decision-{n}`, `decisions-{a}-{b}`) y devuelve, por respuesta: el paso, sus dos minutos, el estado
del vínculo, la pregunta que contesta y hacia dónde mira esa pregunta.

**Hallazgo material.** El identificador **no cuenta pasos del registro: cuenta decisiones EJECUTADAS**
(`app._reflect_compare_items` enumera los eventos con `execution_status` en `{executed, terminal_locked}`). En los
tres encuentros del material real todos los turnos se ejecutaron, así que los dos números coinciden y suponerlo
habría pasado inadvertido; una sonda con el primer turno no ejecutado muestra que `decision-1` es entonces el
**paso 2** (`test_c2`). La lectura resuelve contra los pasos ejecutados y **dice** si en ese registro coinciden.

Cuatro estados del vínculo, y ninguno se adivina: ligado, ligado a un rango, «el identificador nombra una decisión
que este registro no tiene» y «la forma de este identificador no está declarada». Los dos últimos llevan su clase
de limitación (mecanismo de captura) y **ninguna** respuesta se liga al paso más parecido.

El **minuto** que lleva es el de la decisión de la que habla, **no** el minuto en que escribió esas palabras: el
intento no guarda cuándo las escribió, y la advertencia viaja con cada lectura (`REFLECTION_CAVEAT`).

Nunca entra en el tramo. `as_retrospective_conduct` la rechaza **antes** que las siete razones de la capa anterior,
por lo que es —otra fuente y otro momento—, `conflate_the_reflection` fabrica la confusión a propósito y
`the_reflection_is_never_in_a_pair` comprueba sobre la lectura construida que no esté en ninguno de los dos lados:
**0** en los tres encuentros.

## 3 · Prospectivo y retrospectivo, distinguidos por el código (`TD-281`)

El intento marca el bloque entero `"decision_review": {"retrospective": True}` y, de las cuatro preguntas que la
aplicación declara, **1** pregunta por lo que ya pasó, **2** preguntan qué haría después y **1** pide las dos cosas
en una sola pregunta. Esta capa admite una respuesta **por la pregunta que contesta**, nunca por la marca del
bloque y nunca por lo que la respuesta diga:

| Campo | La pregunta mira | La compuerta |
|---|---|---|
| `working_model_update` | atrás | **admite** |
| `alternative_action`, `expected_response_reassessment` | adelante | rechaza: `THE_QUESTION_THIS_ANSWERS_ASKS_WHAT_WOULD_BE_DONE_NEXT` |
| `priority_trigger` | las dos cosas | rechaza: `..._ASKS_FOR_A_PAST_FINDING_AND_A_NEXT_STEP_AT_ONCE` |

La que pide las dos cosas **no** se parte en dos: decidir qué mitad de la respuesta es cuál sería decidir por el
residente. Sobre la sonda de intento de tres respuestas: **1** admitida, **1** rechazada por mirar adelante y **1**
por pedir las dos cosas (`test_d1`), con una sonda por razón en `test_d3`.

**`reflection_of` ya distingue a qué pregunta contesta cada respuesta.** Era lo que `TD-281` señalaba como el único
lector existente de esa reflexión: devolvía `answers: len(...)` sin distinguir nada. Ahora devuelve además
`answers_by_question` —el campo bajo el que el intento guardó cada respuesta, que es el único vínculo que el
intento tiene— y dice que la marca del bloque es del bloque y no de cada pregunta. `answers` **sigue contando lo
que siempre contó** (los prompts que llevan algo), así que ninguna lectura anterior cambia de número. La dirección
de cada pregunta no se declara ahí: se toma de la declaración de la propia aplicación (`REVIEW_RESPONSE_FIELDS`).
Lo que **no** se tocó es la marca del bloque, que viaja dentro de intentos ya guardados: cambiarla es una decisión
docente (`TD-281`, nota del 2026-12-22).

## 4 · La comparación expectativa↔resultado, mejor capturada (`TD-282`)

La regla estructural de la capa anterior cuenta por **dónde** pone el registro las palabras, y por eso no cuenta una
comparación escrita dentro de una casilla que mira adelante. Esta capa la cuenta **en su propio renglón**, con un
léxico declarado de **dos lados** y una regla conjuntiva: una frase es una comparación escrita sólo si nombra, en la
**misma frase**, algo que el residente ya había dicho **y** algo que el encuentro le mostró.

* **El léxico corre DESPUÉS de la compuerta.** La pieza pasa entera por `as_retrospective_conduct`, y sólo se
  admite la que ésta rechazó **únicamente** por la dirección de la casilla. Las cinco condiciones temporales y la
  del origen se evalúan igual: ninguna se relaja, y la compuerta de la capa anterior no se modificó.
* **Los dos lados están en pasado.** Al decidir, el residente *enuncia* su expectativa («I expect…»); sólo en una
  entrada posterior se refiere a ella («I expected…»). Medido frase por frase sobre el corpus real —**12** frases
  escritas en la entrada que decidió y **10** en una entrada posterior—: **0** frases del léxico coinciden con nada
  escrito al decidir (`test_e4`).
* **Medida frase por frase, no «el léxico funciona».** `phrase_by_phrase` mide cada frase sola: **52** declaradas
  (18 + 15 de los dos lados, 7 + 12 de las dos tablas de diferencia), **7** ejercitadas por el material real,
  **0** ambiguas entre los dos lados y **2** compartidas con una tabla de diferencia, declaradas con la razón por la
  que compartirla no vuelve ambiguo ningún lado. Las no ejercitadas son una propiedad del **material**: el único
  encuentro con palabras escritas en la página y los dos que el motor jugó están en inglés, así que ninguna frase en
  español puede coincidir con nada. Se declara en vez de rellenarse con sondas.

**Lo medido sobre los tres tramos reales:** **1** comparación escrita, y está exactamente donde `TD-282` decía —en
`expected_effect` del paso posterior del edema, una casilla que mira adelante—, con su clase de diferencia
«la frase dice que fue lo que había dicho». **1** tramo lleva palabras que nombran lo que el encuentro mostró y
**no** la expectativa (la hemorragia: «…which is what the response just told me»), que es una referencia a la
respuesta y no una comparación, y la lectura las distingue en vez de fundirlas. **1** no lleva ninguna de las dos.

**La estructural no cambia.** El tramo del edema sigue siendo «sólo expectativa antes» con **0** piezas admitidas, y
las dos lecturas viajan en el mismo renglón: ninguna corrige a la otra.

**Los dos controles positivos.** `conflate_the_comparison` pone la frase **real** del material dentro de la casilla
de la entrada que decidió: la guarda la rechaza por `A_PROSPECTIVE_STATEMENT_IS_NOT_A_RETROSPECTIVE_COMPARISON`
aunque la frase nombre los dos lados, porque el léxico corre después de la compuerta. La misma frase en una casilla
**arrastrada** se rechaza por `WORDS_THE_APPLICATION_RE_ATTACHED_FROM_AN_EARLIER_ENTRY` (`test_e3`).

**Qué deja fuera**, declarado entero en `WHAT_IT_LEAVES_OUT` (**9** puntos): una comparación escrita sin ninguna de
las frases declaradas; si la observación coincidió o no (la clase es de la frase, **nunca** del hecho); de qué
variable habla; una frase que nombra «la respuesta» sin verbo en pasado —esa palabra es neutra en el tiempo y se
dejó fuera a propósito—; lo que comparó y no escribió; las palabras arrastradas; cualquier cosa escrita en la misma
entrada que decidió; la reflexión posterior; y una frase del léxico dentro de una frase que no es una comparación,
razón por la cual cada frase se cita entera para que una persona la lea.

## 5 · La adaptación ante un resultado que sus palabras dicen que no esperaba

El cambio de decisión **no se vuelve a medir**: es el del libro de órdenes de la capa anterior, tal cual. Lo que se
añade es la segunda columna —qué dicen sus palabras posteriores de la diferencia— y el cruce de las dos, en siete
celdas que no son siete grados.

Sobre los **3** tramos reales: la decisión cambió en **3 de 3**, y las tres caen en celdas distintas.

| Tramo | Celda del lenguaje | Celda estructural |
|---|---|---|
| Edema | `CHANGED_..._SAY_IT_WAS_WHAT_HE_HAD_SAID` | `CHANGED_AND_THE_RECORD_CITES_NO_OBSERVED_RESPONSE` |
| Hemorragia | `CHANGED_..._NAME_THE_RESPONSE_WITHOUT_COMPARING_IT` | `CHANGED_AND_THE_RECORD_CITES_AN_OBSERVED_RESPONSE` |
| Página publicada | `CHANGED_AND_THE_RECORD_CARRIES_NO_WORDS_OF_HIS` | `CHANGED_AND_THE_RECORD_CITES_NO_OBSERVED_RESPONSE` |

Las dos lecturas **discrepan en las dos direcciones** —el edema cita por el texto y no por la casilla; la hemorragia
al revés— y por eso las dos viajan juntas y se cruzan sin sumarse.

**Lo que no se afirma.** Que un resultado fuera inesperado **no está en el registro**: atribuir una dirección a cada
variable dentro de una cláusula con varias es la heurística que `FD-ORDER-01` rechazó. Lo único que se afirma es qué
dice la frase, citada. Ningún tramo del material real dice que el resultado no fuera el que esperaba —**0** de 3—, y
la celda se demuestra con una **sonda** declarada sobre el mismo encuentro real (`test_f3`).

## 6 · La retroalimentación formativa, sin un solo número

`formative_sequence` devuelve los siete eslabones en su orden, con el título de cada uno en segunda persona, las
palabras del residente citadas con su minuto y su origen, la frase de cada estado tomada de la tabla **cerrada** de
la capa anterior (`mre.SAYS`), la clase de limitación donde falta algo, la comparación escrita citada y la
reflexión posterior en un **bloque aparte** que dice que es de otro momento.

Tres guardas, no una:

* `total_problems` (del arnés de la cadena): **0** claves que parezcan un total con un número dentro;
* `counting_problems` (nueva): no busca la palabra «puntaje» — mira **todo** número y exige que su clave esté en la
  lista declarada de minutos y lugares del registro. **0** en los tres encuentros, y una clave de prueba con un
  número la hace saltar;
* `says_problems`: cada frase de estado sale de la tabla cerrada, y ninguna frase propia lleva una palabra de
  juicio en español ni en inglés.

Y la lectura **no se le ofrece a nadie**: con `offer=True` falla cerrado mientras el marco no tenga la decisión
docente de lectura formativa, que no está concedida (`test_h4`).

Que no ordena a dos personas se mide, no se declara: las **mismas** palabras del mismo residente, sobre el
encuentro entero y sobre el mismo encuentro sin su segundo turno, dan **1** tramo y **0** tramos. Un conteo que se
mueve con el material no ordena a nadie.

## 7 · Las cuatro clases de limitación, sobre el material real

Toda ausencia lleva una de las cuatro, por `mre.limitation` y con su criterio medido. Sobre los tres tramos:
mecanismo de captura **5**, interpretación del lenguaje **4**, diseño del caso **0**, oportunidad ofrecida **0**.
Las dos últimas siguen sin salir del material real —ninguno de los pasos lleva una limitación que el simulador
decidiera y los tres encuentros avanzaron el reloj en cada paso— y se ven sólo con sondas declaradas
(`test_g2`, `test_g3`). Es la misma observación de `TD-283`, y sigue abierta.

La ausencia **nunca** se lee como desempeño insuficiente: el paso sin bloque de razonamiento cae en
`INSUFFICIENT_INFORMATION` y el silencio **con** bloque en `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`, que son dos
estados distintos y ninguno un hallazgo sobre la persona (`test_g4`).

## 8 · El material real, con su número

Sin sumarlo a ciegas y sin sustituirlo por sondas: **3** tramos consecutivos con palabras de alguien —**1** escrito
por una persona en la página real (2 pasos) y **2** jugados por el motor real con decisiones autoradas (2 pasos cada
uno)—. El corpus de frases es **12** escritas en la entrada que decidió y **10** en una entrada posterior. Los
caminos guionados sellados (10/80 pasos y 20/160) siguen sin llevar **una sola palabra de un residente** y sirven
sólo para medir la capa de lectura. Toda afirmación sobre la relación temporal del razonamiento sigue descansando en
**un** par escrito por una persona (`TD-284`): ampliarlo exige encuentros reales, y el piloto está pospuesto.

## 9 · Hallazgos

### 9.1 · El identificador de la revisión cuenta decisiones ejecutadas, no pasos
Ver §2. En el material real los dos números coinciden, así que un vínculo supuesto habría parecido correcto. Queda
`TD-330`.

### 9.2 · Un defecto hallado y reparado: la revisión no siempre se guarda por campo
Un intento del propio repositorio guarda la respuesta como **una sola cadena** bajo el identificador, y la lectura
de la capa anterior hacía `dict(...)` de esa cadena y **reventaba** (`ValueError`). Reparado en los dos sitios:
ahora la respuesta se conserva citada y **sin pregunta** —decir a cuál de las cuatro contesta sería adivinarlo—, con
su clase de limitación, y `reflection_of` la cuenta aparte. `TD-331`.

### 9.3 · La comparación escrita existe y está donde el encuentro no la pide
La única comparación del material real está dentro de la casilla de la expectativa de la decisión **nueva**. El
encuentro sigue sin tener dónde decir qué vio, y por eso la mejor captura posible sigue siendo leer dentro de una
casilla que pide otra cosa. `TD-332`, ligada a `TD-280`.

### 9.4 · El léxico declarado es grande y el material lo ejercita poco
**52** frases declaradas y **7** ejercitadas. Las **26** frases en español no las puede ejercitar ningún encuentro
real de hoy, porque los tres están en inglés. `TD-333`.

## 10 · Verificación

* `test_reasoning_consolidation.py`: **53 pruebas, verdes**, con la vista previa de certificación pedida **dos
  veces** (variable **y** `-p test_core_certification_preview`, `TD-271`).
* Junto a las líneas anteriores y a las guardas tocadas —`test_reasoning_adaptation.py`,
  `test_phase3_reasoning_evidence.py`, `test_curricular_behaviors.py`, `test_curricular_gap_closure.py`,
  `test_curricular_trace_separation.py`—: **188 pruebas, verdes**, dos corridas seguidas.
* Por el ejecutor, `verificacion.py nivel1` con esos seis archivos: **188 esperadas, 188 vistas, 0 faltan, 0
  duplicadas, 0 inesperadas**, 0 fallas, 0 errores, 0 omisiones por configuración, candidato inmutable
  (huella `a4049f70…` al inicio y al final).
* Guardas de aislamiento y conteo sellado de módulos raíz —`test_phase3_tone_review_records.py`,
  `test_shadow_core_isolation.py`, `test_curricular_strategy_space.py`—: **55 pruebas, verdes**.
* `python3 run_regressions.py`: **56/56** activas, 10 retiradas (conservadas, no corridas).
* **Cinco mutaciones del código** hicieron fallar las pruebas que debían fallar: una frase de un solo lado contada
  como comparación, el léxico corriendo antes que la compuerta, una pregunta que mira adelante admitida como lectura
  de lo que pasó, la reflexión admitida como conducta del encuentro, y el identificador resuelto al número de paso
  en vez de a la decisión ejecutada.
* Los dos módulos nuevos llevan prefijo `test_`, **ningún** módulo de la aplicación los importa, ninguno importa
  `clinical_core` y ninguno importa ni llama a un modelo (`test_i2`, `test_i3`).

## 11 · Lo que esta línea no hizo

No añadió ninguna casilla ni ninguna pregunta al encuentro, no construyó ningún sistema educativo paralelo, no
aprobó ningún marco, no declaró ninguna oportunidad, no eligió ni calibró ningún parámetro, no añadió fisiología, no
tocó el lector, `clinical_core/`, `validation/`, los baselines, las instantáneas, las concesiones ni ningún registro
sellado, no amplió ninguna autoridad, no persistió nada, no cambió lo que ve el residente, no llegó a ninguna
pantalla, no inició el piloto y no llamó a ninguna IA. **Ninguna persona docente ha revisado esta lectura.**
