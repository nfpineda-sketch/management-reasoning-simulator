# Fase 3 · La relación temporal del Management Reasoning: evidencia, distinciones y límites

**Fecha:** 2026-12-22 (encargo docente del 2026-12-22) · **Rama:** `phase-3-reasoning-evidence`, desde `efc7e65`
(`phase-2-amendment-5-common-mechanisms`) · **Filas propuestas:** `FD-REASON-01` a `FD-REASON-10` · **Deuda:**
`TD-230` a `TD-234`

Consolida la relación **temporal** de las siete dimensiones del encargo

> hipótesis fisiopatológica → decisión → expectativa → respuesta fisiológica → reevaluación → interpretación → nueva decisión

sobre el registro que ya existe, y comprueba que la secuencia se puede **reconstruir con la evidencia real del
encuentro**. No añade ninguna casilla, ningún formulario y ninguna pregunta: lee lo que el encuentro ya registra.
**No aprueba ningún marco**, no declara ninguna oportunidad, no firma nada, no llama a ningún modelo, no cambia lo
que ve el residente y **ninguna lectura de esta línea aparece en pantalla**. El piloto sigue pospuesto y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No se tocaron `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`.

## 1 · Qué faltaba

`clinical_trace` conserva, paso por paso, lo expresado, lo ejecutado y lo que el encuentro produjo.
`curricular_view` y `curricular_behaviors` lo leen **campo por campo y paso por paso**. Mientras la unidad de
lectura sea el campo, dos cosas distintas comparten renglón:

| | Dónde vive | Cuándo ocurrió |
|---|---|---|
| «Espero que la frecuencia respiratoria baje» | `expected_by_resident` del paso 1 | minuto 0, antes de que el reloj avanzara |
| «Lo que esperaba es lo que observé» | `expected_by_resident` del **paso 2** | minuto 10, con la respuesta del paso 1 ya delante |

El **mismo campo**. Momentos distintos. Un criterio que nombre `expected_by_resident` recibe evidencia en los dos
casos y no puede decir cuál es cuál — y el criterio `IM4` de `curricular_view`, que lee a la vez
`expected_by_resident` y `observed.changes`, es exactamente donde esa confusión cabría.

Lo que falta no es un dato: es la **unidad de lectura**. El ciclo.

## 2 · El ciclo, y lo que decide el lado es el reloj

`test_reasoning_evidence.cycles` arma un ciclo por paso: el **ancla** (la entrada con la que se decidió), la
**respuesta** (lo que el encuentro produjo entre el minuto de la decisión y el de la respuesta) y los **pasos
posteriores** que el reloj permite ligarle. Un paso es posterior cuando su minuto de decisión es `>=` al minuto de
respuesta del ancla y `>` al de su decisión: es decir, cuando el residente **ya tenía la respuesta delante** al
escribir. Un paso sin minuto no se liga: sin reloj no hay lado, y adivinarlo sería inventar el orden de dos actos.

Cada pieza de evidencia viaja con su paso, su minuto y su lado. Medido sobre los dos conjuntos de la cadena E2E,
que esta línea **reutiliza** sin tocarlos (`test_competency_e2e_chain.play`, semilla `1234`):

| Conjunto | Caso real | Minutos | Piezas prospectivas | Piezas posteriores | El mismo campo en los dos lados | De ellas, escritas en ese minuto |
|---|---|---|---|---|---|---|
| `E2E-R1-04-PULMONARY-EDEMA` | `pulmonary_edema_58m` | 0→10, 10→20 | 4 y 4 | 4 y 0 | **4** | **3** |
| `E2E-R2-01-GI-BLEED` | `gi_bleed_57m` | 0→15, 15→30 | 4 y 3 | 3 y 0 | **3** | **3** |

Las cuatro del edema son `expected_by_resident`, `priority`, `reasoning.problem_representation` y
`reassessment.resident` del paso 2: prospectivas en el ciclo 2 y posteriores en el ciclo 1, las mismas palabras y
los mismos campos. Las tres de la hemorragia son las mismas menos la expectativa, porque en su segunda decisión el
residente no enunció ninguna. **El nombre del campo no distingue los dos momentos; el reloj sí** — y, dentro del
lado posterior, el **origen** distingue todavía una cosa más (§6.5).

## 3 · Las seis distinciones, cada una con su evidencia y su control

Las dos primeras son dos valores de una misma lectura de la **forma del registro** (`decision_shape`), no dos
estados de desempeño: una orden aislada no está por debajo de una decisión con hipótesis. Las otras cuatro usan los
**cuatro estados del propio repositorio** (`curricular_behaviors.STATES`), con su significado en sus palabras.

| # | Distinción | Cómo se mide | Control negativo, y su resultado |
|---|---|---|---|
| 1 | **una orden aislada** | hay órdenes y **ninguna** casilla con palabras, con el bloque de razonamiento **registrado** | el mismo encuentro real con el residente callado: **2 de 2** pasos `AN_ORDER_WITH_NO_EXPRESSED_REASONING`, las órdenes intactas y el motor haciendo lo mismo |
| 2 | **una decisión con una hipótesis** | hay órdenes y `problem_representation` o `rationale` | se distingue además **si se volvió a enunciar aquí**: el edema la arrastra (`carried`, no reenunciada), la hemorragia la reenuncia (`stated`) |
| 3 | **una expectativa ANTES del resultado** | la casilla lleva palabras cuyo origen **no** es `retrospective`, y después el reloj **avanzó** | tres: el mismo texto en un turno que no mueve el reloj → `NOT_ASSESSABLE`; el origen `retrospective` → `NOT_ASSESSABLE` con clase del mecanismo de captura; el mismo evento con origen `stated` → `OBSERVED` |
| 4 | **un plan de reevaluación explícito** | **dos mitades**: las variables, ligadas por el léxico declarado; y el momento, leído de la orden de reevaluación que el residente escribió | sin orden de reevaluación: el momento queda `stated: false` y el avance del reloj **no** se presenta como su plan |
| 5 | **la interpretación posterior** | palabras **escritas en ese minuto** en un paso posterior, con la prueba de que la respuesta del ancla estaba en pantalla | dos: expectativa enunciada y **ni una palabra después** → `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` con **0** piezas, no heredada; y una casilla **arrastrada** citada como escrita allí → la guarda la caza (§6.5) |
| 6 | **la adaptación del manejo** | qué clases se repitieron, se añadieron y se retiraron, y si la prioridad y el modelo cambiaron de texto | los dos conjuntos adaptan distinto y el registro dice cómo: el edema **retira** `niv` y repite `nitroglycerin`; la hemorragia **añade** una clase y retira otra |

Y el emparejamiento que une la dimensión 5 con la 4, en cuatro cubos medibles y ningún veredicto: las variables que
nombró **y se movieron** (edema: `respiratory_rate` bajó, `spo2` subió, `work_of_breathing` cambió; hemorragia:
`crt` y `hr` bajaron), las que nombró y **no se movieron** (edema, ciclo 2: `spo2`), las que nombró y **este caso
no muestra** (ninguna, §6.4) y las que **se movieron sin que las nombrara** (`dbp`, `hr`, `sbp` y `dbp`,
`respiratory_rate`, `sbp`).

**Lo que no se hace, y se declara:** inferir la **dirección** que el residente esperaba. «Espero que la saturación
suba y la frecuencia baje» es una cláusula con dos variables y dos direcciones, y atribuir cada dirección a su
variable es la misma heurística que el endurecimiento de las órdenes vasoactivas rechazó (`FD-ORDER-01`, «sin
heurística del número más cercano»). El registro cita sus palabras; la dirección la lee una persona.

## 4 · Las dos reglas duras, hechas cumplir por el código

### 4.1 · «No utilices una declaración prospectiva como evidencia de que ocurrió una comparación retrospectiva»

`temporal_problems` comprueba, sobre la lectura ya construida, que ninguna pieza esté fuera de su ventana y que la
lectura de la interpretación **sólo** cite piezas del lado posterior. Medido: **0** problemas en los dos conjuntos.
Y `conflate` fabrica la confusión a propósito —pone la expectativa del ancla como evidencia de la interpretación—
para que la guarda tenga qué cazar: **6** problemas en el edema y **3** en la hemorragia, entre ellos, con esas
palabras, *«la lectura de la interpretación cita una declaración PROSPECTIVA como evidencia de una comparación
retrospectiva»*.

Que la guarda es real se comprobó **mutando el código** y viendo fallar la prueba, no sólo leyéndola:

| Mutación | Qué falla |
|---|---|
| la interpretación cae de vuelta en la expectativa del ancla cuando no hay nada posterior | `test_h1_control…` en los dos conjuntos; y `temporal_problems` devuelve las dos frases de la confusión |
| el lado posterior admite el propio paso ancla | `test_h1…` y `test_h1_control…`, **8** pruebas |
| `_runtime_recorded_reasoning` devuelve siempre `True` | `test_h2…` en los dos conjuntos |
| el filtro de las casillas **arrastradas** desaparece de la interpretación | `test_s5…`, sus dos controles y `test_h1…` en el edema, **4** pruebas |

### 4.2 · «No confundas la ausencia de información registrada con la ausencia de razonamiento clínico»

Los dos silencios se miden por separado, sobre el **mismo** encuentro real y el **mismo** motor:

| | Qué cambia | Estados de las cuatro lecturas × dos ciclos | Formas |
|---|---|---|---|
| el runtime **no guardó** razonamiento (un encuentro anterior) | falta el bloque | `INSUFFICIENT_INFORMATION` **5**, `NOT_OBSERVED` **0** | `THE_RUNTIME_DID_NOT_RECORD_THE_REASONING` 2 |
| el residente **no dijo** nada | el bloque está, vacío | `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` **5**, `INSUFFICIENT` **0** | `AN_ORDER_WITH_NO_EXPRESSED_REASONING` 2 |

Son lecturas opuestas y ninguna de las dos dice nada de la persona. En los **dos** casos una sola lectura sigue
`OBSERVED`, y siempre la misma: la adaptación, porque lee el **libro de órdenes**. Es la consecuencia que §5.4 de
`docs/PHASE3_COMPETENCY_E2E_CHAIN.md` ya declaró —una orden también es conducta— medida ahora sobre el ciclo.

## 5 · La clasificación de la limitación

Cuando falta evidencia, la ausencia se clasifica por **criterio medible**, nunca por impresión, y la lectura
devuelve **todas** las clases que se cumplen con una primaria por un orden **declarado y dicho**:

    THE_OPPORTUNITY_OFFERED  >  THE_DESIGN_OF_THE_CASE  >  THE_CAPTURE_MECHANISM  >  THE_INTERPRETATION_OF_THE_LANGUAGE
    (de lo más aguas arriba a lo más aguas abajo: si nunca hubo ocasión, no tiene sentido decir que el mecanismo no supo capturarla;
     y para que el lenguaje sea el límite hacen falta palabras, que es lo más abajo que se puede estar)

| Clase | Criterio medido | Dónde se mide en estos dos encuentros |
|---|---|---|
| **la oportunidad ofrecida** | el reloj no avanzó tras la decisión, o no hay paso posterior situable | el **segundo** ciclo de los dos conjuntos: la interpretación y la adaptación quedan `NOT_ASSESSABLE` |
| **el diseño del caso** | el paso lleva una limitación del simulador, o una variable nombrada no está entre las que el caso muestra | la orden que el lector congelado no reconoce: `unrecognized_order`, con esta clase **al lado** de la primaria |
| **el mecanismo de captura** | el runtime no guardó nada, o esta versión del registro no tiene campo para eso | el encuentro sin bloque de razonamiento; y el origen `retrospective` de una expectativa (§6.2) |
| **la interpretación del lenguaje** | hay palabras del residente que la lectura determinista no ligó | la hemorragia nombra «pressure» sin decir cuál: la clase **convive** con la evidencia, que sigue `OBSERVED` |

Y una **quinta respuesta, que no es una quinta clase**: `NO_LIMITATION_OF_THE_SIMULATOR_EXPLAINS_IT`. Cuando el
encuentro ofreció la ocasión, el registro tenía dónde ponerlo, el runtime lo guardó y nada quedó sin ligar,
**ninguna de las cuatro** explica la ausencia, y decirlo es la respuesta honesta: el registro no dice por qué no
está, y no decirlo es lo correcto, porque inventar una razón sería atribuírsela a alguien. Es justo lo que devuelve
el control central —expectativa enunciada y ni una palabra después— en los dos conjuntos. Una prueba comprueba que
**toda** lectura sin evidencia, en las tres configuraciones medidas, lleva clasificación: **0** sin clasificar.

## 6 · Hallazgos materiales

### 6.1 · El momento de la reevaluación sí está en el registro, y no donde la capa curricular lo busca

`TD-204` registró que `reassessment.timing` se queda vacío salvo cuando el lector **no** entiende la cláusula.
Medido ahora sobre el ciclo, el momento que el residente nombró **sí llega al registro**, y llega como una **orden
suya**: `action.orders[class=reassessment].timing`, con `delay_min` **10,0** en el edema y **15,0** en la
hemorragia, `fate: EXECUTED`, y el avance del reloj coincidiendo exactamente con lo que pidió en los dos casos.

El problema es quién lo lee. El léxico de `curricular_behaviors` liga la reevaluación a `reassessment.resident` y
`reassessment.timing`, y **nunca** a la orden de reevaluación del libro. Es decir: de las dos mitades del plan —qué
variables y en qué momento— la segunda **está registrada y la capa curricular no la ve**, mientras el campo que sí
mira se queda vacío. Esta capa la lee de la orden y dice de qué fuente viene; ampliar el léxico de los
comportamientos es otra decisión. Queda como **`TD-230`**, que refina `TD-204`.

### 6.2 · El registro no tiene ninguna casilla para la interpretación posterior

Lo que el residente diga sobre lo que pasó cae en las casillas **prospectivas** de su decisión siguiente. Medido en
el edema: la frase *«What I expected is what I observed: the saturation rose and the respiratory rate fell inside
the ten minutes I said I would look at…»* está guardada en `expected_effect`, que es la casilla que el encuentro
pide **antes** de actuar. La lectura no la rechaza —son sus palabras, escritas con la respuesta delante— y tampoco
dice que sean una comparación: la sitúa en el tiempo, dice en qué casilla cayó y acompaña **siempre** la lectura
con la frase que dice lo que no dice.

El mismo mecanismo tiene una segunda cara: una expectativa con origen `retrospective` —que el repositorio define
como escrita después de que la orden ya hubiera corrido (decisión docente 12 del 2026-09-25)— comparte casilla con
una expectativa previa, y **sólo el origen** las distingue. Clase: mecanismo de captura. Qué lo cerraría: un campo
donde quepa, que es una **versión nueva** del registro (`clinical_trace.VERSION`) y una sucesora de la
representación publicada — decisión docente y arquitectónica, y ninguna se toma aquí. **`TD-231`**.

### 6.3 · El léxico de variables es una declaración, y se mide frase por frase

`VARIABLE_LEXICON` liga las palabras con que un residente nombra una variable a los **14** campos que el encuentro
muestra. Una prueba comprueba que **cada frase liga exactamente una** variable, y una frase que no está simplemente
no liga nada: se devuelve **sin ligar**, nunca adivinada. La presión genérica se declara aparte y se marca
*nombrada sin precisar* **sólo** cuando el mismo texto no nombró además una presión concreta, porque «mean arterial
pressure» lleva dentro la palabra genérica y marcarlo sería una imprecisión de esta capa, no del residente. Todo el
léxico queda `PROPOSED_NOT_APPROVED` y sus textos en español **no están aprobados por docentes**: rige TD-46 para
cualquiera que llegue a una pantalla. **`TD-232`**.

### 6.5 · Una casilla arrastrada son palabras de antes, y esta línea lo halló en su propia lectura

La primera versión de esta capa contaba como «palabras escritas con la respuesta delante» **cualquier** casilla
llena de un paso posterior. En el edema eso era falso: el residente **arrastra** su interpretación al segundo turno
(origen `carried`, «stated earlier in this encounter»), de modo que la aplicación vuelve a adjuntar ahí palabras de
**antes** de la respuesta. Contarlas habría sido la misma confusión de momentos que esta capa existe para impedir,
cometida por dentro.

Corregido: la casilla arrastrada **se conserva** en el lado posterior —esconderla sería esconder lo que el registro
lleva— y se marca `words_are_new_at_this_minute: false`, y la lectura de la interpretación **no la cita**: va al
lado, con su frase. Medido: en el edema la evidencia pasa de 4 a **3** piezas, con **1** arrastrada al lado; la
hemorragia **reenuncia** su modelo (`stated`), así que allí las 3 son escritas en ese minuto y no hay ninguna
arrastrada. La guarda temporal lo comprueba, y quitar el filtro hace fallar **4** pruebas.

De paso, la misma regla cerró un agujero gemelo en la expectativa: `BEFORE_THE_RESULT` es ahora la lista declarada
de orígenes con los que una expectativa precede al resultado (`stated`, `completed`, `shared`, `composed`), y un
origen que el encuentro **no registró** deja la lectura en `INSUFFICIENT_INFORMATION` en vez de afirmar que precedió
a nada — que es la misma negativa que el propio registro ya aplica a leer un origen ausente como `stated`.

### 6.4 · Un criterio de «diseño del caso» que estos dos encuentros no alcanzan

El criterio «el residente nombró una variable que este caso no muestra» existe y **ningún** encuentro de estos dos
conjuntos lo alcanza: los dos casos muestran los **14** campos de `trace_phase0._VISIBLE`, así que al léxico no le
falta ninguno. Se mide y se declara en vez de dejarse descubrir. Tampoco aparecen en estos encuentros las
limitaciones `observable_static` ni `scripted_event`, que son las de diseño que más importarían a `R1-04`
(`TD-226`: la acción dirigida a la causa no muestra nada en el horizonte del encuentro). **`TD-233`**.

## 7 · La retroalimentación formativa del ciclo

`formative_reading` devuelve, **por ciclo y nunca agregado**, los tres verbos del encargo —cómo construye, cómo
comprueba y cómo modifica— con los minutos a la vista, las palabras del residente citadas con su origen, lo que el
registro muestra que pasó, las variables que nombró emparejadas con lo que hicieron, el momento que pidió y la
clase de cada ausencia. Lo que no puede ser, y no se deja a la redacción:

- **garantía estructural**: la frase de un estado sale de una tabla **cerrada** de cuatro, elegida por el estado;
  `says_problems` caza cualquier otra. Medido: **0** en los dos conjuntos, y el control inyecta «lo hiciste bien»
  y se caza;
- **garantía léxica**: ninguna frase propia contiene una palabra de juicio, medida contra las **dos** listas del
  repositorio (`clinical_trace.FORBIDDEN_MODEL_CLAIMS` y `test_competency_e2e_chain.JUDGMENT_WORDS`). Lo citado del
  residente y lo citado de otro módulo **no se vigilan**: vigilarlos sería vigilar a quien no escribió esto. El
  control mide las dos direcciones — una frase propia con juicio se caza; unas palabras del residente que digan «mi
  lectura inicial fue incorrecta» no son un problema, porque son suyas;
- **ningún total, ningún nivel, ninguna comparación**: `total_problems` del arnés se reutiliza tal cual y la
  lectura **se niega a construirse** si llevara uno; los conteos técnicos no viajan en ella;
- **no se le ofrece a nadie**: `offer=True` falla cerrado mientras el marco no tenga la decisión docente de lectura
  formativa, y hoy no la tiene. El control en la otra dirección construye una aprobación **en memoria** y entonces
  sí se ofrece — y el marco real sigue `NOT_APPROVED_FOR_ASSESSMENT` después.

## 8 · Verificación

`test_phase3_reasoning_evidence.py`: **80** pruebas deterministas, sin IA, **0** fallos. Además: la lectura
**reproduce byte por byte**, está **ligada a su evidencia** (cambiar un espacio de un evento hace que
`reads_the_same_trace` pase a `False` y cambia el digesto), un registro con un problema estructural se **rechaza**
en vez de leerse alrededor, ningún módulo de la aplicación importa estos dos archivos (medido sobre los **350** que
`application_modules()` cuenta en esta rama, donde ninguno de los dos entra), ninguno importa `clinical_core` ni
nada de un proveedor, y el código de la capa **no nombra ni un valor fisiológico**: los únicos campos que aparece
nombrando son los del léxico declarado, y los únicos números, los de los índices y la tolerancia.

## 9 · Lo que esta línea no hizo

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad ni tocar ninguna
concesión o instantánea; **sin aprobar ningún marco** —la lectura formativa y el instrumento de evaluación siguen
siendo dos decisiones distintas y ninguna está concedida—; **sin declarar ninguna oportunidad** y sin firmar nada;
sin añadir ninguna casilla, ningún formulario ni ninguna pregunta al encuentro; sin generar casos; sin IA; sin
puntaje, ranking ni tabla de posiciones; sin cambiar la puntuación ni lo que ve el residente; sin persistir nada;
sin iniciar el piloto; sin PR, merge ni despliegue.

## 10 · Dónde está

- `test_reasoning_evidence.py` — la capa: el ciclo, las seis distinciones, las cuatro clases de limitación con su
  precedencia declarada, el emparejamiento, las guardas (`temporal_problems`, `absence_problems`, `says_problems`)
  y los cinco controles negativos. **Sólo lee**: el registro determinista es su única entrada.
- `test_phase3_reasoning_evidence.py` — la demostración: 75 pruebas, cada aserción con su contraprueba.

Los dos llevan prefijo `test_` a propósito, por lo mismo que `test_competency_e2e_chain.py`: las dos guardas que
cuentan los módulos raíz de la aplicación excluyen ese prefijo, y un módulo que nadie del runtime importa pertenece
a ese lado de la línea.
