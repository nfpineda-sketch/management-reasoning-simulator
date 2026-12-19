# Infraestructura curricular transversal: arquitectura (FD-CT-14)

**Fecha:** 2026-12-18 · **ampliado el 2026-12-19** · **Rama:** `phase-3-runtime-integration` ·
**Decisiones:** FD-CT-14 (el puente), FD-CT-18 (comportamiento por comportamiento) y FD-CT-19 (el flujo de una
especialidad nueva) · **Deuda:** `TD-172`, `TD-173`.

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
queda **sin vincular** —nunca adivinado, nunca informado como ausente—. Hoy: **25 de 33** comportamientos
vinculados, **8** declarados como huecos. Todo el conjunto es `PROPOSED_NOT_APPROVED`.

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
| Comportamientos observables | **33**, de los cuales **25 vinculados** y **8 huecos declarados** |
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
