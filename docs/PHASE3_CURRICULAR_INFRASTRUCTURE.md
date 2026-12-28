# Infraestructura curricular transversal: arquitectura (FD-CT-14)

**Fecha:** 2026-12-18 · **ampliado el 2026-12-19 y el 2026-12-21** · **Rama:** `phase-3-curriculum-wiring` ·
**Decisiones:** FD-CT-14 (el puente), FD-CT-18 (comportamiento por comportamiento) y FD-CT-19 (el flujo de una
especialidad nueva) · **Deuda:** `TD-172`, `TD-173`.

**Lo del 2026-12-21** (§6, §9, §10 y `docs/PHASE3_CASE_GENERATION_PROCESS.md` §1.1): consolidación de los 33
comportamientos —**29 vinculados, 4 huecos con su motivo declarado**—, el **encuadre que el encuentro entrega**
leído y medido sobre el banco, la separación de las tres clases de actor **verificada con las tres en el mismo
encuentro**, y el eslabón de **oportunidad de observación** dentro de la especificación de caso. Nada de esto
aprueba un marco, nada se muestra en ninguna pantalla y nada convierte un conteo en un puntaje.

Qué autoriza este documento: nada. Ningún marco curricular queda aprobado, ningún documento oficial se convierte
en criterio de puntuación, y nada de esto evalúa. La evaluación sigue siendo la rúbrica que confirma una persona
docente.

---

## 1. Lo que ya existía, y se reutiliza sin copiarlo

El repositorio **ya tiene** infraestructura curricular verificada contra los documentos oficiales. Lo que faltaba
no era un currículo: era el **puente** entre ese currículo y el registro de un encuentro.

| Componente | Qué aporta | Se reutiliza |
|---|---|---|
| `competency_mapping.SOURCES` | los **documentos oficiales**: organización, documento, versión, URL, fecha de verificación y convención de páginas | tal cual, por referencia |
| `competency_mapping.CHALLENGE_MAPPINGS` | por desafío: códigos ACGME, vínculos del Royal College, **comportamientos observables** y la oportunidad que los permite | tal cual |
| `competency_mapping.ASSESSMENT_LIMITATION` | la limitación permanente que toda lectura debe llevar | **verbatim**, nunca reformulada |
| `curriculum.CHALLENGES` | los desafíos, su **año de formación** y sus `evidence_fields`: dónde puede estar la evidencia de cada uno | tal cual |
| `objectives.OBJECTIVES` | los objetivos, su alcance, su meta de observaciones y su limitación | tal cual |
| `rubric*`, `progress_store` | la evaluación aprobada: rúbrica confirmada por una persona docente | **no se toca** |

## 2. Lo único que se agrega: el puente y sus huecos

`curricular_sources.py` no contiene ninguna competencia, ningún comportamiento, ninguna meta ni ningún umbral. Una
prueba lo exige: ningún código ACGME ni vínculo del Royal College puede escribirse en ese archivo.

Contiene **dos** cosas:

1. **`EVIDENCE_FIELD_PATHS`** — de cada `evidence_field` del currículo a los campos del Management Trace que pueden
   llevar su evidencia:

   | `evidence_field` del currículo | campos del registro |
   |---|---|
   | `working_model` | `reasoning.problem_representation` |
   | `management_priority` | `priority` |
   | `expected_effect` | `expected_by_resident` |
   | `reassessment` | `reassessment.resident`, `reassessment.timing` |

2. **`KNOWN_GAPS`** — lo que el currículo pide y el registro **no** puede llevar, con el motivo. Hoy: `reflection`,
   porque la reflexión posterior es otra capa del intento, escrita después de cerrar el encuentro, y no es una
   decisión del encuentro.

Un `evidence_field` sin ruta declarada **no** se convierte en un criterio vacío (que informaría «sin evidencia» para
siempre, indistinguible de una ausencia real): se reporta como **hueco**, aparte de los criterios, en
`Framework.not_yet_readable` y en la lectura. **Un comportamiento que nada puede observar no es un comportamiento
ausente.**

### 2.1 Dos maneras de declarar un marco

* `framework_from_challenge("R1-03")` — construido **desde el currículo del propio repositorio**: sus criterios son
  los `evidence_fields` del desafío, y su `source` lleva los códigos, los comportamientos observables, el año de
  formación, las versiones de currículo y de mapeo y la limitación permanente, tomados de donde ya viven.
* `framework_from_declaration({...})` — un programa declara su marco como **datos** (un dict, o un JSON leído a
  uno): id, etiqueta, criterios (id, etiqueta, pregunta y los campos que lee) y, opcionalmente, especialidad,
  **nivel de formación**, **rotación** y el documento de origen. Una ruta que no es un campo del registro falla
  **al declararse**, no al leerse.

Ambas llevan `approval: NOT_APPROVED_FOR_ASSESSMENT`.

### 2.2 El mapa del terreno

`catalogue()` responde, para los once desafíos del currículo: qué se puede leer hoy, qué queda como hueco y cuántos
comportamientos observables tiene declarados. Es un mapa, no una evaluación. Hoy: los once desafíos tienen al menos
un campo legible, y los once declaran el mismo hueco (`reflection`).

## 3. Lo que esta arquitectura permite, capacidad por capacidad

| Capacidad futura pedida | Qué existe | Qué permite ya la arquitectura | Qué falta (decisión docente) |
|---|---|---|---|
| Incorporar **documentos oficiales** de competencias de distintas especialidades | `competency_mapping.SOURCES` con organización, documento, versión, URL, verificación y convención de páginas | un marco declarado lleva su documento de origen y su versión en `source`; una especialidad nueva es una declaración nueva | **quién verifica** cada documento nuevo y lo registra en `SOURCES`; ninguna especialidad fuera de Urgencia está verificada hoy |
| Definir objetivos por **nivel de formación y rotación** | `curriculum.CHALLENGES[...]["year"]`, `objectives.OBJECTIVES` | `training_stage` y `rotation` se declaran y viajan en `source` de cada marco | la **rotación** no existe como entidad del repositorio: hoy es un campo declarado, no un catálogo |
| Traducir competencias a **comportamientos observables** | `CHALLENGE_MAPPINGS[...]["observable_behaviors"]`, ya redactados y referenciados | viajan con el marco y se muestran con la lectura | la **liga comportamiento → campo del registro** es hoy por `evidence_field`, no por comportamiento individual: afinarla es una decisión |
| Identificar los **mecanismos clínicos** necesarios para observar esos comportamientos | `CHALLENGE_MAPPINGS[...]["opportunity"]`, `observation_opportunities.py`, `docs/tdfc/MATRIZ_OPORTUNIDADES.md` | los huecos (`not_yet_readable`) son exactamente la entrada de ese análisis: dicen qué no se puede observar y por qué | conectar los huecos con la matriz de oportunidades y con la fisiología disponible, caso por caso |
| **Generar propuestas de casos** alineados con esos objetivos | `encounter_generator.py`, `cognitive_generator.py`, `challenge_targeting.py`, `generated_case*` | nada de esta capa lo impide: un marco dice qué debería poder observarse | está **fuera** de este ciclo y usa IA: requiere autorización aparte, y el motor de casos generados sigue sin integrar |
| **Validar clínicamente** los casos antes de habilitarlos | `catalog_reviews.py`, `case_assessment*`, los paquetes de revisión docente de la Fase 3 | la validación es anterior e independiente de esta capa | el flujo de validación por especialidad, y quién firma |
| **Interpretar** el Management Trace según el marco seleccionado | `curricular_view.interpret` | **hecho**: dos marcos de ejemplo y los once del propio currículo leen el mismo registro sin modificarlo | **qué marcos se aprueban** y **si la lectura se muestra en pantalla**: hoy no se muestra ninguna |

## 4. Lo que esta capa nunca hace

* No puntúa, no pondera, no suma, no ordena y no dice que un criterio se cumplió.
* No lee una ausencia como un fracaso: distingue «no lo expresó», «el runtime no lo registró» y «el encuentro lo
  registró y está vacío».
* No escribe el registro: los valores se copian en profundidad y el registro se niega a ser leído si está editado.
* No convierte un documento curricular en un criterio de puntuación: un marco construido aquí es
  `NOT_APPROVED_FOR_ASSESSMENT` hasta que una decisión docente diga otra cosa.
* **No se muestra en ninguna pantalla todavía.** La pantalla docente muestra el **registro**, no una lectura
  curricular: mostrar una lectura exige antes aprobar un marco.

## 6. Comportamiento por comportamiento, y los cuatro estados (2026-12-19, FD-CT-18)

La vinculación por `evidence_field` es gruesa: los tres comportamientos de un desafío comparten esos campos y
compartían una sola respuesta. `curricular_behaviors.py` vincula **cada comportamiento** y dice, para cada uno,
cuál de **cuatro** cosas sostiene la evidencia:

| Estado | Qué significa, dicho siempre junto al estado |
|---|---|
| `OBSERVED` | el registro lleva evidencia **del residente** de ese comportamiento. **No** dice que estuviera bien hecho |
| `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` | el encuentro ofreció la ocasión y el registro no lleva nada. **No** es un hallazgo sobre su capacidad |
| `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` | este encuentro no pudo mostrarlo: no hubo oportunidad, o decidió el simulador, o nada del registro está vinculado a ese comportamiento. **No** dice nada del residente |
| `INSUFFICIENT_INFORMATION` | el runtime no registró nada donde estaría la evidencia (un encuentro antiguo, un campo que no existía). **No** es ausencia de conducta |

**Ninguno de los cuatro es un puntaje, un nivel ni un juicio de competencia, y no suman.** Una prueba lo exige:
ninguna palabra de puntaje aparece en la lectura, y los cuatro conteos suman exactamente el número de
comportamientos, nada más.

**Qué no se decide aquí.** Si el encuentro ofreció la oportunidad **no** lo decide esta capa: lo decide
`observation_opportunities.resolve`, la compuerta del propio repositorio, desde la declaración congelada **con**
el encuentro (DF-1), y su regla y su nota viajan con el estado.

**El léxico, declarado y revisable.** `BEHAVIOR_LEXICON` mapea las **palabras del propio currículo** a los campos
del registro; cada vínculo informa **qué frases** lo produjeron, y un comportamiento que ninguna frase alcanza
queda **sin vincular** —nunca adivinado, nunca informado como ausente—. Todo el conjunto es
`PROPOSED_NOT_APPROVED`.

**Consolidación del 2026-12-21: 29 de 33 vinculados, 4 huecos declarados** (antes 25 y 8). Los cuatro se cerraron
contra ranuras del registro que **ya existían** y que el léxico nunca leía:

| Comportamiento | Ranura del registro | Por qué es esa y no otra |
|---|---|---|
| R2-04·b2 «Keeps consequential alternatives in consideration **using clinical evidence**» | `reasoning.rationale` | la justificación del residente se registra en cada decisión y la pantalla la muestra como «Rationale»; **ninguna** entrada del léxico la leía |
| R2-03·b3 «**Justifies** priorities using patient-specific evidence» *(ya vinculado a `priority`; se afina)* | `priority` + `reasoning.rationale` | un comportamiento que dice «justifica» debe leer la ranura donde vive la justificación |
| R2-04·b3 «**Protects** immediate patient needs while working through uncertainty» | `reasoning.preservation_goal` | es exactamente la restricción que el residente enuncia y que la aplicación separa de la mejoría que busca («while preserving X», «without compromising X») |
| R2-05·b1 «States what the first positive finding explains and what it leaves **unresolved**» | `reasoning.problem_representation` | lo que un hallazgo explica y lo que deja sin explicar es el modelo de trabajo, igual que «the explanation does not cover», ya vinculado |
| R2-01·b1 «**Integrates** several circulatory observations rather than the pressure alone» | `reasoning.problem_representation` + contexto `available_information.visible_at_the_decision` | la integración es suya; las observaciones son lo que el encuentro le puso delante, y viajan como **contexto** |

**Nada se aflojó para conseguirlo.** Cada frase añadida alcanza **exactamente un** comportamiento de los 33, y una
prueba lo mide frase por frase: ningún comportamiento quedó vinculado por ensanchar las palabras de otro.

**Los cuatro huecos que quedan llevan su motivo declarado** (`DECLARED_GAPS`), que dice de cuál de **tres problemas
distintos** se trata —no son grados de una escala—, de dónde se leyó esa respuesta y qué lo cerraría:

| Hueco | Clase | Motivo, en una línea |
|---|---|---|
| R1-06·b1, R1-06·b2 | `ITS_EVIDENCE_WOULD_BE_IN_THE_POST_ENCOUNTER_REFLECTION` | ninguna de las seis ranuras afirma que el problema quedó resuelto ni qué podría recurrir: las preguntas de debriefing de R1-06 piden esas dos cosas **después** de cerrar el encuentro, y la reflexión nunca se lee como conducta |
| R1-07·b1, R2-03·b2 | `THE_ENCOUNTER_SUPPLIES_IT_AND_THE_RECORD_CARRIES_NO_FIELD_FOR_IT` | el material **existe** en el encuentro (§9) y no llega al registro: ni como campo de un paso, ni rellenando el `arrival` que el registro reserva y nadie llena |

Dos pruebas lo sostienen en las dos direcciones: cada hueco tiene su motivo, y cada motivo nombra un comportamiento
que de verdad no se vincula.

**La conducta del residente y lo que hizo el motor, separados.** Un comportamiento como «compara la respuesta
observada con su explicación» nombra dos cosas: lo que dijo (suyo) y lo que el encuentro mostró (del motor). El
vínculo las separa (`reads` frente a `context`): **un cambio que produjo el motor nunca es evidencia de conducta
del residente**, y un comportamiento al que sólo se le vincula contexto es `NOT_ASSESSABLE`, no `OBSERVED`. Lo
encontró una prueba al escribirla, y es el defecto de diseño que esta separación repara.

**La reflexión posterior, una fuente distinta.** `reflection_of(record)` lee la reflexión del intento —no del
Management Trace— y la reporta bajo su propia fuente (`REFLECTION_AFTER_THE_ENCOUNTER`), **al lado** de los
comportamientos y nunca mezclada con ellos. Es la misma regla que el repositorio ya tenía
(`competency_mapping.objective_evidence_is_eligible`: una observación de razonamiento cita una decisión real, no
la reflexión sola), hecha explícita: su presencia es evidencia de que **reflexionó**, nunca de que **actuó**.

## 7. El flujo de una especialidad nueva (2026-12-19, FD-CT-19)

`curricular_program.py` define las **seis etapas**, y ninguna se salta:

1. **documento** — se declara: organización, título, versión, URL, **quién** lo verificó y **cuándo**, su
   convención de páginas y la especialidad. Falta uno y se rechaza: un documento que nadie verificó no es fuente.
2. **competencias** — código, etiqueta y **dónde** está cada una en el documento.
3. **comportamientos** — los comportamientos observables de cada competencia, con su localizador. Una competencia
   sin ninguno **no se puede observar**, y se dice así.
4. **capacidades** — cada comportamiento contra lo que el simulador puede **registrar**, por el **mismo** léxico
   que usa el currículo ya cargado (no hay un segundo léxico).
5. **mecanismos** — lo que faltaría: un comportamiento que nada puede registrar es un **hueco de mecanismo**, con
   su motivo; los contextos clínicos disponibles son las **doce familias** que este repositorio ya modela.
6. **propuesta** — `proposal_inputs(competencia, nivel, contexto)` arma el encargo que una propuesta de caso
   necesitaría —documento, competencia, nivel de formación, contexto, los comportamientos a observar con los
   campos donde se registran, y los que **todavía no se pueden observar**— y **se detiene ahí**: generar un caso
   usa un modelo de lenguaje, es un paso aparte y no está autorizado, y la validación clínica va antes de usar
   cualquier caso con un residente. El propio encargo lo dice.

`framework_of(program)` cierra el circuito: el programa declarado se vuelve un marco que **lee** un Management
Trace por la capa curricular que ya existía, con los huecos viajando aparte como `not_yet_readable`.

**Prueba de que no es un sistema paralelo:** ninguna familia clínica y ningún código de competencia puede
escribirse en `curricular_program.py`; los contextos son exactamente `clinical_cases.FAMILIES` y el vínculo es
`curricular_behaviors.match`, el mismo del currículo existente.

## 8. Los programas declarados: Urgencia de referencia, Interna/Hospital de prueba (2026-12-19, FD-CT-21)

`curricular_registry.py` **no escribe currículo**: declara qué programas existen y en qué estado está el documento
de cada uno. Una prueba prohíbe que aparezca en ese archivo un comportamiento del mapeo existente o un código
ACGME; lo único escrito ahí es la **muestra** de la prueba de adaptabilidad, rotulada como tal.

### 8.1 Medicina de Urgencia: el marco de referencia

Ensamblado de lo que **este repositorio ya verificó**: los tres documentos de `competency_mapping.SOURCES` —las
*Emergency Medicine Milestones* de ACGME, la *Emergency Medicine EPA Guide* y la *Pathway to Competence* del Royal
College, con su versión, su URL, su fecha de verificación y su convención de páginas—, los once desafíos con su
**año de formación**, sus códigos, sus **comportamientos observables** y la limitación permanente, todo verbatim.

| | |
|---|---|
| Competencias | **11** (los once desafíos del currículo) |
| Comportamientos observables | **33**, de los cuales **23 vinculados** y **10 huecos** (2026-12-28, `TD-250`: la cobertura bajó de 29 a 23 porque un comportamiento que pretende observar razonamiento ya no queda ligado por una orden; antes 29 y 4, y antes de eso 25 y 8: §6) |
| Niveles de formación | **1, 2 y 3**; un nivel incluye los anteriores, como ya los asigna `curriculum` |
| Estado del documento | `VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT` |
| Aprobación | `NOT_APPROVED_FOR_ASSESSMENT` |

`framework_for(programa, level=N)` entrega el marco de ese nivel, que **lee** un Management Trace por la capa que
ya existía y no juzga nada.

### 8.2 Interna / Hospital Medicine: la prueba de adaptabilidad

Su documento oficial **no se ha obtenido ni verificado**. Por eso el programa se declara
`PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM`, con una **muestra** de una competencia y tres comportamientos
escritos **para esta prueba** y de ningún documento oficial. Su único propósito es responder a una pregunta:

> ¿Qué costó agregar una segunda especialidad? **Una declaración.** Ningún módulo del simulador cambió, no hay un
> segundo léxico, ni una segunda capa de lectura, ni un cambio del registro.

**La línea que no se cruza:** un programa provisional **no puede leer la evidencia de ningún encuentro real**. Lo
rechaza el registro (`framework_for`) **y** lo rechaza la propia capa de lectura (`curricular_view.interpret`),
porque el estado del documento viaja **dentro** del marco: no hay otra ruta que lo compre. Una prueba lo exige por
las dos vías.

### 8.3 La propuesta de caso, determinista (FD-CT-22)

`propose(programa, competencia, training_level, family)` entrega una **especificación**, no un caso y no prosa:

- la competencia con **dónde está** en el documento, y el nivel de formación;
- los comportamientos que el encuentro tendría que permitir mostrar, **y en qué campos del registro** aparecería
  cada uno;
- los que **no se podrían observar** ni así;
- los **casos que ya existen** en esa familia y las **acciones definitivas que la familia ya modela**, leídas de
  los propios casos;
- **qué tendría que declarar el caso** para que la oportunidad cuente, en el vocabulario del propio repositorio
  (`observation_opportunities`: `rationale`, `observable_component`, `expected_evidence`).

Y se detiene ahí: escribir el caso usa un modelo de lenguaje, es un paso aparte **no autorizado**, y la validación
clínica va antes de que cualquier caso llegue a un residente. El propio documento de salida lo dice.

## 5. Verificación

`test_curricular_behaviors.py` (6) y `test_curricular_program.py` (6) cubren las §6 y §7: los cuatro estados, cada
uno desde una situación real; que ninguno es un puntaje ni suman; que la oportunidad la decide el repositorio;
que la reflexión es otra fuente y nunca se mezcla; que un cambio del motor no es conducta; que un documento sin
verificación se rechaza; que un hueco de mecanismo nunca es criterio; que el programa lee una traza real; que la
etapa de propuesta **no genera**; y que este flujo no construye catálogo propio.

`test_curricular_registry.py` (6) cubre la §8: Urgencia se ensambla de lo verificado y no se escribe aquí; los
niveles son los del currículo y un nivel incluye los anteriores; el marco lee una traza real y no juzga; un
currículo **no verificado no puede leer evidencia por ninguna ruta**; agregar una especialidad costó una
declaración, medido y no afirmado; y la propuesta de caso es una especificación que se detiene antes de escribir
un caso.

`test_curricular_sources.py`, seis pruebas: el marco lleva los documentos del propio repositorio y no una copia;
el hueco se reporta aparte y nunca como criterio; el marco del desafío lee un registro y no juzga nada; un programa
declara un marco como datos y una ruta inexistente falla al declararse; **este módulo no guarda currículo propio**
(chequeo estático de códigos y vínculos); y una lectura construida así sigue sin poder escribir el registro.

**Añadido el 2026-12-21.** `test_curricular_behaviors.py` sube de 6 a **8**: la consolidación (cuatro huecos
cerrados contra ranuras que ya existían, y **cada frase que cerró uno alcanza exactamente un comportamiento** de los
33) y los motivos declarados en las dos direcciones, incluido un comportamiento ajeno al currículo que queda como
`NOTHING_IS_DECLARED_FOR_IT_YET`. `test_encounter_framing.py` (5) cubre la §9: los tres elementos se distinguen y cada uno
se **comprueba** contra lo que el residente leyó; este módulo no copia ninguna frase del banco ni del catálogo
cognitivo; el vínculo desafío → elemento sale de las palabras del propio currículo; el inventario es medido y
reproduce lo que DF-25 ya había auditado para R1-07; no declara oportunidad y no puntúa; y leerlo no toca el banco
ni el registro. `test_curricular_trace_separation.py` (5) cubre la §10. `test_case_specification_flow.py` (5) cubre
la cadena completa hasta la especificación (`docs/PHASE3_CASE_GENERATION_PROCESS.md` §1.1 y §4.1). Los conteos de
vinculados y huecos los exige `test_curricular_registry.py` en las dos direcciones, y el paquete de revisión cita
los números del propio programa.

**Medido en esta corrida:** 69 pruebas enfocadas pasaron (los ocho archivos curriculares más
`test_curriculum_app.py` y `test_curriculum_assignment.py`), 0 fallos. Fuera de esta línea queda **una** falla
preexistente: `test_clinical_trace.py::test_e1` pide publicar un **registro sucesor** del ejemplo porque
`curricular_view.py` cambió el 2026-12-20 (reparación de `_limited`); ningún archivo de los que sellan ese registro
se tocó aquí.

---

## 9. El encuadre que el encuentro entrega (2026-12-21)

**El problema.** Dos comportamientos del currículo hablan de material que el encuentro **sí** entrega y que nadie
podía señalar:

* R1-07·b1, «Separates the handover interpretation from the underlying observations» — la **impresión de entrega**;
* R2-03·b2, «Compares the current presentation with the simulated recent-case context» — el **contexto de casos
  recientes**.

Las dos existían como **texto concatenado en la presentación**: la impresión se añade al final de la presentación
de seis casos catalogados, y la frase del turno simulado se antepone a la de un encuentro generado. Nadie podía
decir qué parte de lo que el residente leyó era la interpretación de otra persona y qué parte era una observación.

**Lo implementado.** `encounter_framing.py` lo dice, de forma determinista y sin IA, leyendo de donde ya vive y
**sin copiar una sola frase** (una prueba estática lo exige):

| Elemento | De dónde se lee | Qué añade |
|---|---|---|
| `HANDOVER_AT_THE_DOOR` | `arrival_brief.brief` | la queja, el comienzo, **quién lo cuenta** y lo que el caso **retiene** hasta que pregunten (`withheld_until_asked`), que es justo lo que hay que ir a buscar |
| `HANDOVER_IMPRESSION` | la tabla del propio banco de casos | la interpretación no confirmada que llega con el paciente |
| `RECENT_CASE_CONTEXT` | `encounter_spec.teaching_context.prime_text` (`cognitive_catalog.BIAS_CONTEXTS`) | la frase del turno explícitamente simulado |

Cada elemento lleva su procedencia (`AUTHORED`: lo escribió alguien antes del encuentro, **nunca** el residente) y
la **comprobación** de que la frase estaba en lo que el residente leyó —presentación más el bloque de entrega que
la aplicación le añade—, en vez de afirmarlo. Lo que no se entrega se declara como no entregado, nunca como
omisión de nadie.

**El vínculo desafío → elemento se deriva**, no se escribe: son las palabras del propio currículo en su
declaración de oportunidad («a supplied **handover impression**…», «an explicit **recent-case context**…») y en el
propio comportamiento («handover **interpretation**»).

**Lo medido** (`survey()` y `coverage()`, sobre el banco congelado):

| | |
|---|---|
| Casos del banco | **31** |
| Con impresión de entrega | **6** (`acs_54m_inferior`, `anaphylaxis_63m_betablocked`, `asthma_49m`, `bradycardia_ccb_68m`, `pneumonia_83m`, `pulmonary_embolism_33f`) |
| Con contexto de casos recientes | **0** — llega sólo a un encuentro **generado** para el desafío |
| R1-07: casos de sus familias declaradas (`acs`, `hypoglycemia`) | **9**, de los cuales **1** entrega la impresión |
| R2-03: casos de sus familias declaradas (`pulmonary_embolism`, `pneumonia`) | **4**, de los cuales **0** entregan el contexto de turno |

El 1 de 9 de R1-07 **reproduce**, medido, lo que la auditoría DF-25 ya había encontrado («R1-07 trae su elemento
explícito en 1 de sus 9 casos»). Es la evidencia que la clase A de esa auditoría pedía para declarar R1-07 por
caso; **declarar la oportunidad sigue siendo la decisión docente**, y este módulo no la toma.

**Lo que esto NO cierra, y por qué.** El encuadre **no llega al registro**. Hoy el Management Trace no lleva
ningún campo de encuadre: ni como campo de un paso, ni rellenando el `arrival` que `clinical_trace.read` reserva y
que **ningún llamador llena**. Y un criterio sólo puede nombrar campos de un paso, así que no hay ruta de lectura.
Cablearlo exige:

1. una **versión nueva del registro** (`clinical_trace.VERSION`, hoy `CT-1`): el almacén rechaza por diseño una
   representación distinta bajo la misma versión (`clinical_trace_store.record` → `CONFLICT`), que es la regla de
   que una versión nueva no sobrescribe;
2. un **registro sucesor** del ejemplo publicado, porque `clinical_trace.py` y `curricular_view.py` están entre los
   archivos cuyo contenido sella ese registro.

Las dos son decisiones docentes y arquitectónicas, y **no se toman aquí**. Mientras tanto, el encuadre es una
lectura que se pone **al lado** del registro —`curricular_behaviors.read(..., framing=...)` dice, para esos dos
huecos, si **este** encuentro entregó el material— y que **no cambia ningún estado**: el comportamiento sigue sin
poder leerse, y la lectura lo dice. Lo que gana el lector es la diferencia entre dos hechos que se veían iguales:
«el registro no tiene campo para esto» y «este encuentro ni siquiera se lo puso delante».

## 10. Las tres clases de actor, verificadas juntas (2026-12-21)

La separación entre **lo que decidió el residente**, **lo que hizo el simulador por su cuenta** y **un fenómeno
fisiológico** ya existía en el registro. Lo que faltaba era medirla con las tres en el **mismo** encuentro, que es
donde se confunden. `test_curricular_trace_separation.py` (5 pruebas) lo hace sobre un encuentro sintético de tres
turnos —una decisión del residente con su orden ejecutada, un evento guionado más una orden que el motor registra
y no modela, y un deterioro sin orden ni palabras— y mide:

* que la orden del residente lleva la suerte que le dio el registro de órdenes, y que el evento de ese turno
  **sigue a su orden** (`links.events_follow_orders == ["t0:0"]`), mientras que el resangrado **no sigue a
  ninguna** (`[]`);
* que lo automático queda bajo `limitations` con su clase (`scripted_event`, `recorded_not_modelled`) y que la
  capa de lectura **marca ese paso** (`steps_where_the_simulator_decided == [1]`) sin convertirlo en ausencia de
  conducta: la ausencia que reporta es `THE_RESIDENT_DID_NOT_EXPRESS_IT`, no «el runtime no lo registró»;
* que un deterioro fisiológico sin orden ni palabras **no** vuelve observado ningún comportamiento;
* y, sobre los **33** comportamientos y no sobre un ejemplo, que ninguna ruta de `reads` empieza por un prefijo de
  contexto, que toda ruta de `context` sí, y que los dos conjuntos son disjuntos.

---

## 11. El estado del documento, declarado con el documento y cerrado por omisión (2026-12-21)

**El agujero, medido antes de repararlo.** La §8.2 decía que un programa provisional no puede leer la evidencia de
ningún encuentro real, y que lo rechazan el registro **y** la capa de lectura porque el estado del documento viaja
dentro del marco. Era verdad **del programa del registro** y no del mecanismo: `curricular_registry` ponía
`document_state`, y `framework_of` emitía `may_read_evidence: False` sólo si ese campo estaba y no era
`VERIFIED`. Un programa declarado derecho por `curricular_program` —`declare_document` exige `verified_by` y
`verified_on` como cadenas no vacías, y «nobody has verified this» / «never» las satisfacen— **no llevaba estado**,
el marco no emitía la clave, y `curricular_view.interpret`, que rechaza sólo un `False` explícito, **leyó un
encuentro real contra un currículo que nadie verificó**. Comprobado ejecutándolo, no deducido.

**La reparación, en una línea:** el estado es parte del **documento**.

| | Antes | Ahora |
|---|---|---|
| Dónde se declara | en el programa, por quien lo construyera | en `declare_document`, con el documento |
| Valor por omisión | ninguno | `NOT_VERIFIED` — **cerrado por omisión** |
| Quién lo hereda | sólo `curricular_registry` lo ponía | `build` lo toma del documento, sin que nadie se acuerde |
| Qué emite el marco | `may_read_evidence` **sólo** si había estado y no era verificado | **siempre**, calculado del estado con `may_read_evidence()` |

Las tres cadenas son `VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT`, `NOT_VERIFIED_AGAINST_AN_OFFICIAL_DOCUMENT` y
`PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM`, y **sólo la primera** deja leer evidencia: las otras dos son dos
razones distintas de no hacerlo, no grados de la primera. `curricular_registry.VERIFIED` y `.PROVISIONAL` siguen
siendo los nombres del registro y ahora apuntan a las de `curricular_program`, así que nada que las use cambió.

**Un efecto que vale decir:** `test_curricular_program.py::test_p3` leía una traza real desde un documento cuyo
`verified_by` decía «declared for this flow, not yet reviewed». Esa prueba es sobre el **flujo**, no sobre estados
de verificación, así que su documento ahora declara su verificación y la prueba sigue midiendo lo mismo. Que
hiciera falta tocarla **es** la medida de que el agujero era real.

## 12. Los cuatro huecos que quedan, y qué costaría cerrarlos (2026-12-21)

Son **cuatro**, medidos sobre el programa (`behaviors == 33`, `bound == 29`), y cada uno lleva su clase, su motivo,
de dónde se leyó y qué lo cerraría. **Ninguno se cierra con la evidencia que existe hoy**, y el motivo es distinto
en los dos pares.

**Los dos de reflexión** (`R1-06·b1`, `R1-06·b2`, clase `ITS_EVIDENCE_WOULD_BE_IN_THE_POST_ENCOUNTER_REFLECTION`).
Lo que piden —que el problema quedó resuelto, qué podría recurrir— se expresa **después** de cerrar el encuentro, y
la reflexión nunca se lee como conducta (`competency_mapping.objective_evidence_is_eligible`). Medido: con una
reflexión real presente, `reflection_of` la reporta bajo `REFLECTION_AFTER_THE_ENCOUNTER`, los dos comportamientos
siguen `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` con evidencia vacía, y los **33** llevan `CONDUCT_DURING_THE_ENCOUNTER`
como fuente. Cerrarlos exige **una ranura nueva del encuentro** o una decisión docente que permita leer la
reflexión para esos dos, que hoy no está concedida.

**Los dos de encuadre** (`R1-07·b1`, `R2-03·b2`, clase
`THE_ENCOUNTER_SUPPLIES_IT_AND_THE_RECORD_CARRIES_NO_FIELD_FOR_IT`). Aquí el material **existe en el encuentro** y
no llega al registro. El costo está medido en **tres patas independientes**, y ninguna se salta con un vínculo más:

1. la aplicación **nunca llena** el `arrival` que el registro reserva: su única lectura real,
   `clinical_trace_view.trace_of`, llama a `ct.read(...)` sin `arrival`, y en un encuentro real ese campo queda
   `None` con procedencia `UNKNOWN`;
2. **ninguno** de los 32 campos de paso (`curricular_view.STEP_PATHS`) es una ruta de encuadre —ni arribo, ni
   entrega, ni contexto de turno—, y un criterio sólo puede nombrar campos de un paso;
3. declarar un criterio que nombre `arrival.*` **se rechaza al declararse**, no al leerse.

Por eso lo que los cierra es una **versión nueva del registro** (`clinical_trace.VERSION`, hoy `CT-1`) y un
**registro sucesor** del ejemplo publicado, con el almacén negándose por diseño a guardar otra representación bajo
la misma versión. Las dos son decisiones docentes y arquitectónicas, y **no se toman aquí**. Mientras tanto el
encuadre se lee **al lado** y no cambia ningún estado: con el caso que sí entrega la impresión, `R1-07·b1` sigue
`NOT_ASSESSABLE` y la lectura dice que **este** encuentro sí puso el material delante.

### Verificación

`test_curricular_gap_closure.py`, cuatro pruebas: los cuatro huecos y su clase, exigidos en las dos direcciones;
las tres patas del costo de los de encuadre; que leer la reflexión no cierra los de reflexión; y que un documento
sin verificación no lee evidencia **por ninguna ruta**, con la negativa dentro del marco, mientras Urgencia —que sí
declara su verificación— sigue leyendo.
