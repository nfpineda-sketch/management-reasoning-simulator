# La intoxicación por opioides, consolidada sobre el núcleo común y lista para revisión humana

**Qué es.** El cierre técnico de la familia que la medición anterior recomendó: que corre por el núcleo común en
sombra con sus invariantes, y que sus dieciocho trayectorias están **almacenadas, selladas, indexadas y verificadas
por un lector** —es decir, listas para que una persona docente las revise por lotes—, con lo que falta dicho.

**Qué no es, y esto es la mitad del documento.** **Ninguna persona docente ha revisado todavía ninguna de estas
dieciocho trayectorias.** El paquete **no está cableado** a ninguna pantalla: el lanzador docente no lo ofrece y
ninguna retención cambió. Que un conjunto exista y valide no es que alguien lo haya revisado, y este documento no
confunde las dos cosas.

**La limitación dura va delante, no al final.** El curso sin tratar de esta familia termina en el minuto 20, así que
los minutos 25 a 60 **no tienen control con qué compararse**. Es una limitación medida y declarada en el propio
registro, no un defecto que se tape alargando el curso sin tratar: el mandato prohíbe mover la fisiología para
producir oportunidades, y no se movió.

**Derivado, no escrito a mano.** Cada cifra sale del registro sellado o de la medición que lo produjo, y ninguna se
teclea.

## 1 · Que la familia corre por el núcleo común, medido y no afirmado

La familia está en la lista de familias vivas de la sombra (`runtime_shadow.LIVE_FAMILIES`, leída): **sí**. Las vivas
son `gi_bleed`, `opioid`, y no se añadió ninguna.

| qué | medido |
|---|---|
| adaptador | `opioid/P3-141L` |
| casos que nombra | `opioid_35m`, `opioid_67f` |
| órdenes que mapea al núcleo | `oxygen`, `naloxone` |
| huecos declarados | `bag_mask`, `intubation`, `naloxone_infusion`, `niv`, `opioid_analgesia` |
| autoridad en tiempo de ejecución | apagada |

**Lo que la sombra registró al abrirse.** El núcleo vivo de este árbol es un **candidato** del linaje y la compuerta
lo dice; la sesión abre igual y entrega sus minutos. Es anterior a este trabajo y se publica porque un lector tiene
que saber con qué núcleo se midió.

**Y una cosa que hubo que medir para poder publicar el registro.** La vista previa de certificación se pide dos veces
—la variable y el plugin de pytest—, y el fallo de linaje **desaparece sólo cuando están las dos**: con la variable
sola, con el plugin solo y sin nada, aparece. Por eso el registro declara bajo cuál condición se midió —vista previa
pedida: `ninguna`, la compuerta refusó el núcleo activo: sí— y una prueba comprueba que una regeneración bajo la otra
condición difiere **exactamente** en estas rutas y en ninguna otra:

* `.summary.shadow_failures`
* `.generated_under.core_certification_preview_requested`
* `.generated_under.the_lineage_gate_refused_the_active_core`
* `.provenance.source_data_digest`
* `.record_digest`

Si la diferencia tocara una serie, un arribo o un título, esa prueba lo diría. `TD-351` recoge que la deuda anterior
describía esto de forma incompleta.

## 2 · Los invariantes, sobre las dieciocho trayectorias

Los once de la etapa 3B se corren **sin tocarlos**, y los que esta familia añade van aparte. Ninguno impone una
presentación clínica.

| qué | cuántos |
|---|---|
| trayectorias | 18 |
| violaciones, como las cuenta la capa heredada | 8 |
| requalificadas porque ninguna autoridad posee la variable | 8 |
| **violaciones tras la requalificación** | **0** |
| violaciones de los invariantes que esta familia añade | 0 |
| violaciones de los que cruzan las trayectorias | 0 |
| divergencias entre los dos motores | 60 |
| invariantes que no pudieron correr | ninguno |

**Lo que una requalificación NO es.** No es una violación perdonada: el hallazgo entero sigue publicado, con su texto,
y lo que se dice al lado es que su premisa —que una autoridad posee la variable— no vale en esta familia, leído de las
concesiones.

**Los invariantes que esta familia añade** (5): `drive_rises_only_after_an_order_acted`,
`saturation_rises_only_after_an_oxygenating_order`, `consciousness_and_the_drive_move_together`,
`a_reversal_does_not_come_back_by_itself`, `an_untreated_poisoning_does_not_improve_by_itself`.

**Los que cruzan las trayectorias** (3): `the_arrival_is_the_same_in_every_path`,
`plans_with_different_orders_do_not_record_the_same_course`, `every_step_the_plan_did_not_take_is_declared`. Los dos
últimos protegen el **registro** y no la fisiología, y se dicen así.

**Los heredados que aquí no dijeron nada** (8): `no_effect_before_its_cause`, `loss_is_not_undone`,
`debt_follows_delivery`, `perfusion_follows_output_not_pressure`, `haemoglobin_follows_red_cells_and_volume`,
`consciousness_follows_a_mechanism`, `no_arrest_is_invented`, `source_control_is_recorded`. Un invariante heredado que
no dijo nada o bien no halló nada que decir o bien no tiene entradas que leer en esta familia.

## 3 · Las dieciocho trayectorias, listas para revisión humana

El registro está sellado, indexado y **verificado por un lector**: carga sin un solo problema, con 18 escenarios y el
digesto que el índice fija. Cada escenario lleva su arribo, lo que se hizo turno por turno con lo que el modelo espera
de cada turno, el cuadro completo del núcleo común, lo que la sala mostró al lado en cada punto de decisión, la
consciencia con sus dos lecturas, las intervenciones marcadas, la frontera de desarrollo, los pasos del plan que el
encuentro no dio y de quién repite el curso.

| camino | categoría propuesta (de autor) |
|---|---|
| **A** | `REASONABLE` |
| **B** | `TEMPORIZING` |
| **C** | `REASONABLE` |
| **D** | `INCOMPLETE` |
| **E** | `REASONABLE` |
| **F** | `CLEARLY_NONBENEFICIAL` |
| **G** | `CLEARLY_NONBENEFICIAL` |
| **H** | `CLEARLY_NONBENEFICIAL` |
| **K** | `TEMPORIZING` |

**Un plan cuyo paso no ocurrió, y el curso que por eso se repite.** Es el defecto que halló la revisión preliminar de
E4 convertido en propiedad del registro: el camino condicional se corrió sobre los dos casos, su paso no ocurrió en
ninguno, y el registro lo dice en vez de prometerlo en el título.

| escenario | repite el curso de | paso que no ocurrió |
|---|---|---|
| `opioid_35m:K` | `opioid_35m:B` | «Give naloxone 0.4 mg IV.» |
| `opioid_67f:K` | `opioid_67f:B` | «Give naloxone 0.4 mg IV.» |

## 4 · Lo que falta, declarado en el propio registro

No es una nota al pie de este documento: cada una está **dentro** del registro almacenado, de modo que quien lo abra
las lea con él. Van **citadas tal como están guardadas**, en el idioma del paquete de revisión, que es el de la
pantalla clínica: traducirlas aquí sería tener dos versiones de una misma limitación y que una de las dos envejeciera.

**`UNTREATED_COURSE_ENDS_AT_MINUTE_20`** · The untreated course of this family reaches minute 20 and the engine then
stops advancing the clock. Whatever happens after that minute -- the fading of the reversal among it -- is visible in
these trajectories and cannot be compared with waiting: minutes 25 to 60 have no control. This is a measured limit of
the family, not something that was fixed by lengthening the untreated course.

**`NO_AUTHORITY_OWNS_ANY_VARIABLE_HERE`** · No authority owns any variable in this family: it is read from the
published grants, not asserted. Every reading a resident would see is produced by the earlier engine, and the shared
mechanism beside it governs nothing. The inherited invariant that calls a difference a violation 'at a minute the
authority owns' therefore has no premise here, and its findings are published in full beside the reason their premise
does not hold.

**`TWO_ENGINES_IN_ONE_ROOM`** · The findings beside each reading are what the earlier engine showed at the same
minute. The two differ, and the difference is reported with the review: neither is a reference standard for the other.

**`CONSCIOUSNESS_HAS_TWO_READINGS`** · Consciousness is shown twice: as the room showed it, and as the shared
mechanism would read it on its own sedation scale. Neither reaches a resident today, and the choice between them is a
faculty decision this review feeds.

**`THE_FAMILY_DECLARES_TWO_DEFINITIVE_ACTIONS`** · This family declares two definitive actions it models -- the
reversal and bag-mask ventilation. Supplemental oxygen, non-invasive ventilation and crystalloid are executed by the
engine all the same, without being declared, and crystalloid shows nothing at all within the measured scope.

**`THE_CORE_LINEAGE_IS_A_CANDIDATE`** · The shadow session of these trajectories opened with a declared failure that
is older than them: the live common core of this tree is a CANDIDATE of the lineage and the gate says so. The session
opens all the same and delivers its minutes. It is published because a reader has to know which core the measurement
was made with.

**`A_CONDITIONAL_STEP_NEVER_OCCURRED`** · One path is conditional and its second order was never given, on either
case: the record says which step did not happen, in the plan's own words, and whose course the screen repeats. A title
never promises an order the encounter did not give.

**`SCRIPTED_PATHS`** · Every path is a scripted development path: no resident typed these orders and no resident
reasoning is shown. The priorities and the proposed categories are proposals for faculty review.

Y el registro dice de sí mismo lo que no es: `NO_FACULTY_PERSON_HAS_REVIEWED_ANY_OF_THESE_TRAJECTORIES` y
`THE_FACULTY_LAUNCHER_DOES_NOT_OFFER_THIS_SET_AND_NO_RETENTION_CHANGED`.

## 5 · Qué costaría enchufarlo, medido sobre el paquete que ya está enchufado

No es una estimación: es el tamaño del paquete de la etapa 3B, que ya está cableado, leído de sus archivos.

* Módulos que un paquete cableado necesita: `faculty_gi_review.py` (503 líneas), `faculty_gi_review_ui.py` (406
  líneas).
* Puntos de contacto en `app.py`: 3.
* Interruptores de operador que hoy existen: `MRS_FACULTY_MANAGEMENT_GATE`, `MRS_FACULTY_REREVIEW_GATE`,
  `MRS_FACULTY_STAGE3B_GATE`, `MRS_FACULTY_TITRATION_GATE`, `MRS_FACULTY_TONE_GATE`.

**Qué cambiaría.** Un lector fuera de `test_`, una pantalla, un punto de importación y una retención en `app.py`, y un
interruptor de operador. Es decir: lo que el residente y la persona docente ven al iniciar sesión.

**Por qué no se hizo aquí.** Cambiar lo que el lanzador ofrece es una decisión docente y arquitectónica, y el encargo
de esta línea no la incluye. El paquete queda listo, verificado y sin cablear.

## 6 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni
  `family_parser.py`, ni `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado
  anterior de `docs/revision/`.
- No amplió ninguna autoridad, no tocó ninguna concesión ni ninguna instantánea, no abrió ninguna familia nueva a
  la sombra y `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No cableó el paquete a ninguna pantalla, no cambió ninguna retención del lanzador y no escribió nada en ningún
  almacén de revisión.
- No sometió estas trayectorias a ninguna revisión, y no dice de ninguna conducta que estuviera bien o mal.
- No alargó el curso sin tratar para que el desvanecimiento de la reversión fuera medible contra esperar.
- No usó ningún modelo de lenguaje en ninguna ruta.


---

## Apéndice técnico

- **El registro.** `docs/revision/PHASE4_OPIOID_REVIEW_SET.json`, identidad
  `OPIOID_ALTERNATIVE_TRAJECTORY_FACULTY_REVIEW_V1`, digesto
  `95925054b1ad930bc48b28e6845a26cc98ee15341bb77e70f0e457479fd6e3b0`, fijado
  por el índice de registros históricos bajo el contrato `P3-388_HISTORICAL_RECORD_VERSIONING`. Un registro
  generado es **inmutable**: una representación nueva sería un registro **sucesor**, nunca una corrección de éste.
- **Quién lo construye y quién lo lee.** `test_opioid_review_set.py`: el constructor **sólo lee** lo que
  `test_next_family_analysis` ya midió, y el lector (`load_set`) **nunca levanta una excepción** —un paquete de
  revisión que no carga dice por qué—. El prefijo `test_` es deliberado: las guardas que cuentan los módulos raíz
  de la aplicación lo excluyen y ningún módulo del runtime lo importa.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj. La semilla es la del motor y dos corridas dan
  los mismos bytes.
- **Deuda que este documento nombra.** `TD-300` (la premisa del invariante heredado), `TD-301` (el mensaje que
  nombra otro perfil), `TD-302` (el alcance de 20 minutos), `TD-303` (el linaje candidato) y la que esta línea
  abre: `TD-351`.
- **Huella de lo medido:**

  - `opioid_consolidation_v1` → `fd6e48eaaebda5b312baab3621449a990c3d3753f328fdad2f800972cc14198d`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado anterior; sin ampliar ninguna autoridad; sin cablear ninguna pantalla; sin
revisión humana; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
