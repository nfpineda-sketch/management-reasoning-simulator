# Fase 3 · Los ocho pasos, y la casilla donde el residente dice qué vio

**Fecha:** 2026-12-22 (encargo docente del 2026-12-22) · **Rama:** `phase-5-reasoning`, desde `86ba95f` ·
**Filas propuestas:** `FD-REAS3-01` a `FD-REAS3-20` · **Deuda:** `TD-410` a `TD-419`, con nota en `TD-280`,
`TD-282`, `TD-330` y `TD-332` · **Mecanismo:** `retrospective_capture/` · **Arnés:**
`test_retrospective_capture_analysis.py` · **Pruebas:** `test_retrospective_capture.py` (**49**) y
`test_retrospective_capture_page.py` (**8**), verdes.

Cierra el circuito del encargo —prospectivo → intervención → reevaluación → adaptación— midiendo **primero** qué
dan los campos y los flujos que ya existen de los pasos 6 y 7 de la secuencia, y añadiendo después **una** casilla
donde el residente diga qué vio y cómo lo compara, ligada a su decisión, detrás de una compuerta reversible y
apagada por omisión. Los ocho pasos se leen seguidos, la retroalimentación formativa no lleva un solo número, y las
tres fuentes —la evidencia del residente, el contexto fisiológico del motor y la interpretación posterior— quedan
separadas por código y comprobadas con sondas que fabrican cada confusión a propósito.

No se tocaron `clinical_core/`, el lector, `validation/`, los baselines, los registros sellados de
`docs/revision/`, las concesiones ni las instantáneas; ninguna autoridad se amplió y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No hay puntaje, ni orden, ni cifra por residente, y ninguna ruta
de esta lectura llama a un modelo.

## 1 · Lo que el encargo ordena como método

> «Evalúa si los campos y flujos existentes permiten obtener esa evidencia antes de añadir nuevos campos.»

Por eso este ciclo mide antes de construir, y la medición es la que decide que haga falta **un** campo y **dónde**.
Las dos mitades del razonamiento se registran por separado y nunca se suman, porque el encargo las separa:

> «Registrar una expectativa constituye evidencia del razonamiento prospectivo. Compararla posteriormente con la
> respuesta del paciente constituye evidencia de reevaluación y adaptación. Ninguna de las dos, aislada, demuestra
> competencia clínica.»

## 2 · Los ocho pasos, y cuáles ya tenían dónde vivir

| | Paso | Lo lee | ¿Nuevo? |
|---|---|---|---|
| 1 | Qué cree que está ocurriendo | `the_cycle.decision_shape` (hipótesis) | no |
| 2 | Qué problema considera prioritario | la casilla `management_priority` del paso ancla | no |
| 3 | Qué intervención decide realizar y por qué | el libro de órdenes y la casilla `rationale` | no |
| 4 | Qué respuesta espera | `the_cycle.expectation_before_the_result` | no |
| 5 | Qué variables reevaluará y cuándo | `the_cycle.reassessment_plan` | no |
| **6** | **Qué observó después de intervenir** | **la captura; donde no la hay, una casilla ajena declarada** | **sí** |
| **7** | **Cómo interpreta la diferencia** | **la captura; donde no la hay, `the_written_comparison`** | **sí** |
| 8 | Si mantiene, modifica o abandona | `the_pair.adaptation` y la celda del lenguaje | no |

Seis de los ocho salen de capas ya certificadas y se leen **tal cual**. Lo que esta capa añade es el puente, la
medición de los dos que faltaban y su captura.

**El cuarto momento.** Las capas anteriores declaraban tres (`AT_THE_DECISION`, `AFTER_THE_CLOCK_ADVANCED`,
`AT_A_LATER_DECISION`). Los pasos 6 y 7 no caben en ninguno: no se escriben al decidir, y no exigen que haya una
decisión nueva. Se declara `AFTER_THE_RESPONSE_WAS_ON_SCREEN`, y los tres anteriores no se tocan.

## 3 · LA MEDICIÓN: qué dan hoy los campos y los flujos existentes

### 3.1 · Las preguntas que el encuentro pone en pantalla

Leídas de la aplicación (`reasoning_questions.QUESTIONS` y `app.REASONING_GATE_FIELD_STEMS`, con `ast`) y
clasificadas con el clasificador que ya existe (`mra.question_tense`). **Cinco** preguntas, y **ninguna** pregunta
por lo que ya pasó:

| Campo | Pregunta | El clasificador dice |
|---|---|---|
| `working_model` | What do you think is going on? | no la clasifica (presente) |
| `action` | What are you going to do? | mira adelante |
| `expected_effect` | What do you expect to happen, or what are you trying to clarify? | mira adelante |
| `reassessment_target` | What will you check, and when? | mira adelante |
| `management_priority` | Which problem are you addressing first? (optional) | no la clasifica (presente) |

De las **cuatro** de la revisión POSTERIOR, **1** mira atrás (`working_model_update`), y se escribe con el encuentro
ya cerrado: la compuerta de la capa anterior la rechaza por
`WORDS_WRITTEN_AFTER_THE_ENCOUNTER_ARE_NOT_CONDUCT_INSIDE_IT`, que es una razón del **momento** y no del texto.

### 3.2 · Las diez frases del material real, una por una

Tres tramos con palabras de alguien, **10** frases escritas en una entrada posterior. Tres lecturas, y las dos
primeras no eran lo mismo:

| Lo que la frase hace | Frases | Tramos | Dónde cayeron |
|---|---|---|---|
| **enuncia** lo que el encuentro mostró | **2** | 2 de 3 | `problem_representation` (hemorragia) y `expected_effect` (edema) |
| **se refiere** a haberlo visto | **2** | 2 de 3 | `management_priority` (hemorragia) y `expected_effect` (edema) |
| nombra **los dos lados** (la comparación) | **1** | 1 de 3 | `expected_effect` (edema) |

**Hallazgo.** *Enunciar* lo que se vio y *referirse* a haberlo visto son dos cosas, y hasta aquí el repositorio sólo
medía la segunda: el léxico `WHAT_THE_ENCOUNTER_SHOWED` se construyó para la regla conjuntiva de la comparación, que
necesita una referencia («lo que observé», «me dijo»), y por eso no veía «The pressure rose and the refill moved far
less», que es **como un residente dice lo que vio**. La lectura nueva exige las dos cosas en la misma frase —una
variable que este encuentro llegó a mostrar y una palabra de movimiento o de quietud **en pasado**— y nunca empareja
una variable con una dirección, que es la heurística que `FD-ORDER-01` rechazó.

**Las dos tablas nuevas, medidas frase por frase** (la disciplina de `TD-333`): **42** declaradas, **3** ejercitadas
por el material real (`rose`, `fell`, `moved`), **4** coincidencias, **0** de ellas en una frase escrita en la
entrada que **decidió**. Las tablas están en pasado a propósito, y esa es la propiedad que lo demuestra: al decidir,
el residente *enuncia* su expectativa; sólo después se refiere a lo que pasó. La coincidencia es por **palabra
entera** y no por subcadena, al revés que en la capa anterior, porque `removed` lleva dentro `moved` y `arose` lleva
dentro `rose`.

### 3.3 · El flujo ya existía; la casilla, no

`urgent_interventions.record_retrospective` (decisión docente 12 del 2026-09-25) ya escribe, **dentro** del
encuentro, unas palabras posteriores sobre una decisión anterior, con el minuto en que se escribieron y con el
origen `retrospective`, y nunca como razonamiento mostrado cuando se tomó la decisión. Lo que a ese mecanismo le
falta no es la forma: es **una casilla donde quepa la observación** y **la ocasión de ofrecerla** después de
cualquier decisión cuya respuesta ya llegó, no sólo después de una maniobra urgente.

## 4 · EL HUECO: las cuatro cosas que ningún campo existente da

| | Medido sobre los tres tramos |
|---|---|
| `NO_QUESTION_..._ASKS_WHAT_WAS_OBSERVED` | **3 de 3**: 0 de las 5 preguntas en pantalla miran atrás |
| `IT_IS_RECORDED_ONLY_WHERE_THE_RESIDENT_VOLUNTEERED_IT...` | **2 de 3**: 0 casillas cuya pregunta lo pidiera |
| `A_RESIDENT_WHO_WROTE_NOTHING_...` | **1 de 3**: el encuentro de la página, con 3 frases y 0 que lo lleven |
| `THE_ONLY_BACKWARD_FACING_SLOT_ASKS_STEP_ONE...` | **3 de 3**: `problem_representation` pregunta el paso 1 |

El tercero es el que ninguna lectura puede cerrar: donde no escribió nada sobre la respuesta, el registro **no
distingue** «lo observó y no lo escribió» de «no lo observó». La lectura no elige entre las dos, lo dice, y la
ausencia cae en la clase **mecanismo de captura** —nunca en un hallazgo sobre la persona.

## 5 · La captura: UNA pregunta, y una lectura que se sustituye

`retrospective_capture/` es un **paquete hoja** (no un módulo raíz: el censo sellado de 351 no se mueve) con una
sola pregunta:

> *What did you observe after your last order, and how does it compare with what you had said would happen?*
> («¿Qué observaste después de tu última orden, y cómo se compara con lo que habías dicho que pasaría?»)

* **Es una, y no duplica ninguna de las nueve que ya hay.** Medido, no declarado.
* **No es la pregunta que pide dos cosas.** Sus dos mitades son del **mismo** momento y la segunda no se puede
  responder sin la primera; `priority_trigger` pide un hallazgo pasado y un paso siguiente, que son dos momentos, y
  por eso aquélla no se parte y ésta no se divide en dos campos. El propio clasificador del repositorio la lee como
  `ASKS_ABOUT_WHAT_ALREADY_HAPPENED`. *(La redacción natural «…with what you expected?» la clasifica como las dos
  cosas, porque el marcador `expect` del léxico es ciego al tiempo verbal: se eligió la redacción que apunta al
  registro, y la limitación del léxico se declara en vez de rodearse.)*
* **Se ofrece sólo donde hay una respuesta que mirar**: tras la decisión más reciente que corrió y cuyo minuto de
  respuesta ya pasó, una a la vez, y nunca en la llegada.
* **Sustituye, no suma.** Donde hay captura, los pasos 6 y 7 se leen de ella y la lectura de la casilla ajena viaja
  entera, citada y marcada como **sustituida**.
* **Compuerta reversible y apagada por omisión**: `MRS_RETROSPECTIVE_COMPARISON=on` es lo único que la abre;
  cualquier otro valor y la ausencia de la variable la dejan cerrada.
* **No crece ninguna casilla del registro.** La captura vive en su propia clave del evento, al lado de
  `entry["retrospective"]`, no dentro de `reasoning`: `reasoning_provenance.SLOTS` sigue teniendo seis,
  `clinical_trace.RESIDENT_SLOTS` no cambia y **ningún registro sellado cambia de digesto**.
* **Ligada por el número de la decisión EJECUTADA**, que es lo que la revisión cuenta, y no por el número de paso
  (`TD-330`). La regla vive ahora en el paquete, que una lectura puede importar sin arrastrar Streamlit, y la prueba
  la confronta con la línea literal de `app.py`.
* **Dos barreras temporales, y cada una protege sola**: al escribir, `record` se niega si el minuto es anterior al
  de la respuesta; al leer, `as_the_capture_of_this_decision` vuelve a negarse por la misma razón.
* **Siete razones medibles para no escribir**, ninguna genérica: nada escrito, ya escrita (la primera mano queda),
  el motor no corrió el turno, no hay minuto de respuesta, no se sabría cuándo se escribió, se escribió antes de la
  respuesta, y el turno no es una de las decisiones que la revisión enumera.

### 5.1 · Hallazgo: con una casilla propia, el léxico deja de sostener nada

El léxico de dos lados existe porque las palabras estaban en una casilla que pedía otra cosa: había que distinguir,
**por el texto**, una comparación de una expectativa nueva. En una casilla que pregunta exactamente esto, esa
distinción ya la hizo la pregunta. La sonda lo muestra: la redacción que la propia pregunta invita («…than I had
said would happen») **no** coincide con el léxico de dos lados, y sigue siendo la respuesta a la pregunta que la
pidió. Las tres lecturas se aplican igual —con el mismo instrumento, para que las dos columnas se lean una al lado
de la otra— y ninguna decide si la captura cuenta.

### 5.2 · Hallazgo material: la última decisión no tiene tramo

La unidad de la secuencia es el **tramo**, y un tramo necesita una decisión **posterior** para su paso 8. La captura
se ofrece tras la decisión más reciente cuya respuesta llegó, que normalmente es la **última** del encuentro. Esas
palabras existen, son suyas y están escritas con la respuesta delante, y los pasos 6 y 7 no necesitan un paso 8 para
ser lo que son: lo que falta es el tramo, no la evidencia. La lectura la reporta al lado de la secuencia
(`captures_no_stretch_covers`), entera y citada, en vez de dejarla caer. Darle su propio sitio dentro de la
secuencia es una decisión docente (`TD-412`).

## 6 · Las tres fuentes, separadas por código

| Fuente | Qué es | Procedencias que puede llevar |
|---|---|---|
| `THE_RESIDENTS_OWN_EVIDENCE` | lo que expresó dentro del encuentro, casillas y captura | `RESIDENT_EXPRESSED` |
| `THE_PHYSIOLOGIC_CONTEXT_THE_ENGINE_PRODUCED` | lo que el simulador hizo entre los dos minutos | `OBSERVED`, `AUTHORED` |
| `THE_INTERPRETATION_WRITTEN_AFTER_THE_ENCOUNTER_CLOSED` | la revisión del intento | otra fuente y otro momento |

`sources_are_never_mixed` lo mide sobre la lectura construida: **0** mezclas en los tres tramos. Y dos sondas
fabrican la confusión a propósito —el movimiento del motor ofrecido como palabras suyas, y la reflexión posterior
ofrecida como conducta dentro del encuentro—, y la guarda las caza por el **código**, no por la redacción.

## 7 · La retroalimentación formativa de los ocho pasos

Los ocho en su orden, en segunda persona, con las palabras del residente citadas y la frase de cada estado tomada de
la tabla **cerrada** de la capa anterior (`mre.SAYS`). Las **tres** guardas de la capa anterior corren sobre esta
salida y ninguna se afloja: `total_problems`, `counting_problems` —que no busca la palabra «puntaje» sino **todo**
número con clave no declarada— y `says_problems`. Con `offer=True` falla cerrado mientras el marco no tenga la
decisión docente, que no está concedida.

El cierre lo dice donde no se puede saltar: haber dicho lo que esperaba es evidencia de que miró adelante; haber
vuelto sobre ello con la respuesta delante es evidencia de que reevaluó y adaptó; ninguna de las dos por separado
dice qué sabe hacer, y las dos juntas **tampoco son una nota**.

## 8 · La pantalla: ANTES contra `86ba95f`, DESPUÉS contra el árbol

Por la skill `ux-antes-despues`, en entornos sintéticos aislados, sin red (autoprueba bloqueada, **0** intentos
bloqueados) y sin credenciales:

* **Equivalencia del registro (AppTest, 16 pasos del perfil del encuentro clínico).** Con la compuerta cerrada, el
  **texto visible es idéntico por sha256 en los 16 pasos**. El informe cuenta 776 diferencias, y las **mismas 776
  rutas exactas** aparecen comparando el árbol ANTES **contra sí mismo** en dos corridas: son identificadores y
  marcas de tiempo del entorno (`order_id`, `submission_id`, `submission.id`, `received_at`, `form_id`), no del
  cambio. **0** hechos clínicos visibles nuevos para revisar a mano.
* **La compuerta abierta, en la página real** (`test_retrospective_capture_page.py`, 8 pruebas): con la compuerta
  cerrada la pregunta **no existe** —ni casilla, ni botón, ni aviso—; con la compuerta abierta aparece **una** vez,
  **no** en la llegada, y en cada turno que cambia lo **único** añadido es esa pregunta, su aviso y su botón, y
  **nada deja de verse**. Lo que el residente escribe queda en el evento de **esa** decisión y **nada más se
  mueve**: ni el estado clínico, ni los eventos del curso, ni el libro de órdenes, ni las seis casillas de
  razonamiento. Una casilla vacía **no registra nada y no dice nada** —ni «falta», ni «requerido», ni
  «incompleto»—. La pantalla no lleva ninguna palabra de puntaje ni filtra nada del núcleo común.

**Dos límites declarados.**

1. **No hay capturas de navegador, de ningún lado.** Los dos servidores sintéticos se levantaron y se detuvieron
   correctamente (autoprueba de red bloqueada, **0** intentos de red bloqueados fuera de ella en cada lado), pero
   `capturas.py` no puede correr en este entorno: `playwright` no está instalado
   (`ModuleNotFoundError: No module named 'playwright'`). La evidencia visual es el inventario de elementos de
   `AppTest` y el texto visible comparado por sha256, que es determinista y reproducible, no una imagen.
2. **El estado con la compuerta abierta no se puede servir en esa corrida.** El arnés de aislamiento de la skill
   construye el entorno de los servidores desde una lista permitida (`aislamiento.PERMITIDAS`) y descarta
   `MRS_RETROSPECTIVE_COMPARISON`, así que un servidor de esa corrida no dibujaría la casilla aunque hubiera
   navegador. El estado **cerrado** —que es el vigente— sí quedó cubierto por los 16 pasos idénticos, y el
   **abierto** por las ocho pruebas de `AppTest`. `TD-415`.

## 9 · Verificación

* `test_retrospective_capture.py`: **49 pruebas, verdes**; `test_retrospective_capture_page.py`: **8, verdes**. Con
  la vista previa de certificación pedida **dos veces** en la misma corrida: variable
  `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` **y** `-p test_core_certification_preview` (`TD-271`).
* Junto a las líneas anteriores —`test_reasoning_consolidation.py`, `test_reasoning_adaptation.py`,
  `test_phase3_reasoning_evidence.py`, `test_curricular_behaviors.py`—: **228 pruebas, verdes**.
* Por el ejecutor, `verificacion.py nivel1` con esos seis archivos y `--pytest-extra "-p
  test_core_certification_preview"`: **236 esperadas, 236 vistas, 0 faltan, 0 duplicadas, 0 inesperadas**, 0
  fallas, 0 errores, 0 omisiones por configuración, **candidato inmutable** (huella
  `9d1c5e6d…` al inicio y al final, sobre `381513d`).
* Vecindad de la pantalla y censo de módulos: `test_prephase1_workspace_fragment.py`,
  `test_encounter_workspace.py`, `test_an_urgent_intervention_is_never_held.py`,
  `test_the_four_belong_to_the_plan.py`, `test_held_order_is_not_a_trap.py`, `test_build_identity.py`,
  `test_physiology_provenance.py` y `test_integration_cost.py`: **86 pruebas, verdes**.
* Guarda de inventario de botones de la página (`test_phase3_stop_page.py::test_t3` y `::test_t4`): verdes con el
  botón nuevo **clasificado** en su región.
* `python3 run_regressions.py`: **56/56** activas, 10 retiradas (conservadas, no corridas).
* **Seis mutaciones del código** hicieron fallar las pruebas que debían fallar; ver §10.
* Los dos módulos de análisis llevan prefijo `test_`, **ningún** módulo de la aplicación los importa, ninguno
  importa `clinical_core` y ninguno importa ni llama a un modelo. El mecanismo es un paquete, así que el censo de
  **351** módulos raíz no se mueve.

## 10 · Las seis mutaciones

Aplicadas sobre el árbol limpio en `381513d` y revertidas una por una; cada una hizo fallar exactamente la prueba
que debía fallar, y el árbol quedó en **0** cambios al terminar.

| | Mutación | La prueba que falló |
|---|---|---|
| M1 | la compuerta temporal de la **escritura** nunca se cumple | `test_d5` (la captura escrita antes de la respuesta, en las dos barreras) |
| M2 | la captura se liga al número de **paso** en vez de al de la decisión ejecutada | `test_d4` (la sonda del turno no ejecutado) |
| M3 | el contexto del motor se declara `RESIDENT_EXPRESSED` | `test_g2` (las tres fuentes nunca mezcladas) |
| M4 | con la compuerta **cerrada** la captura se lee igual | `test_d2` (el comportamiento vigente preservado) |
| M5 | la observación enunciada no exige una **variable** del encuentro | `test_b6` (los cuatro estados de la observación) |
| M6 | el léxico del movimiento coincide por **subcadena** | `test_b7` (`remove` no es `moved`, `arose` no es `rose`) |

## 11 · Lo que esta línea no hizo

No añadió una segunda pregunta a ninguna que ya existiera, no construyó ningún sistema educativo paralelo, no aprobó
ningún marco, no ofreció la lectura formativa a nadie, no eligió ni calibró ningún parámetro, no añadió fisiología,
no tocó el lector, `clinical_core/`, `validation/`, los baselines, las instantáneas, las concesiones ni ningún
registro sellado, no amplió ninguna autoridad, no añadió ningún nombre al registro de operaciones de la autoridad,
no cambió la puntuación, no persistió ninguna lectura, no inició el piloto y no llamó a ninguna IA. **Ninguna
persona docente ha revisado esta lectura ni ha usado esta casilla**, y la compuerta sigue apagada por omisión.
