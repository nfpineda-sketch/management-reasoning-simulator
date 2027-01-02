# Fase 3 · Qué costaría enrutar cada lector, medido (2026-12-22)

**Estado: medición.** Ningún lector enrutado, ninguna pantalla cambiada, ninguna persistencia tocada, ninguna
compuerta cruzada. El apartado 8 del mandato pide integrar ocho cosas «respetando las compuertas existentes»; lo que
faltaba para **decidir** por dónde se empieza no era otra cuenta de cuántos lectores hay —`TD-290` ya la dio— sino
cuánto cuesta cada uno.

## 1 · El censo, ahora por función y por AST

`TD-290` contó **56 módulos** y **445 lecturas** por coincidencia textual, y lo declaró cota inferior.
Medido por AST, atribuyendo cada lectura a la función que la contiene:

| | `TD-290` (textual, por módulo) | aquí (AST, por función) |
|---|---|---|
| módulos raíz de la aplicación | 351 | 369 + `conftest.py` = 370 |
| módulos que leen el dominio | 56 | 56 |
| lecturas | 445 | 412 |
| **sitios** (`módulo.py::función`) | no medido | **115** |
| enrutados por una vista explícita | 0 | **11** |

La diferencia es de **0 módulos y 33 lecturas**, y tiene dos causas que conviene no mezclar:

- `regression_v06019_neuro_hypotension.py` no lee el dominio: **fija el texto** de quien lo lee
  (`'current_map < 45 or o["sbp"] < 70' in src`), y el censo textual contaba ese literal como una
  lectura. Es el mismo mecanismo que aquí se mide como bloqueo de nivel 2, visto desde el otro lado;
- los **11** lectores que los lotes de enrutado del dominio de presión (FD-ROUTE-01, el primer lote de 5 y el segundo de 6) pasaron por la
  vista explícita ya no leen el campo con un subíndice, así que este censo deja de contarlos. Algunos
  siguen siendo un sitio porque la **escritura** en el campo vivo también es un subíndice, y esta
  medida cuenta nodos y no contextos de lectura.

El grafo de llamadas tiene **2868 nodos** y **7888 aristas** resueltas, y no
resuelve:

> Las cifras de arriba se re-midieron el 2026-12-27 sobre el árbol fusionado. Las anteriores --2704
> nodos y 7461 aristas-- se habían medido antes de la consolidación, sobre una de las dos líneas, de
> modo que no describían el árbol que hay. La diferencia es la plomería de las pantallas que la
> consolidación trajo, no un cambio del motor; lo que la medida sigue sin resolver es lo de abajo.

- una llamada a un método de un objeto (`self.f()`, `store.save()`) no se resuelve: el tipo no se infiere;
- una llamada a un valor guardado en una variable, un diccionario o una lista de despacho no se resuelve;
- una llamada a través de `getattr` o de un espacio de nombres construido en tiempo de ejecución no se resuelve;
- dos definiciones con el mismo nombre simple en un módulo (un método y una función suelta) se confunden: la última declarada gana;
- un import dentro de una función sí cuenta: en este repositorio es la forma habitual de romper un ciclo;

de modo que el número de dependientes de cada sitio es una **cota inferior**, igual que el censo
textual lo era del número de lectores.

## 2 · Los cinco criterios, y por qué cada uno es medible

| criterio | qué se mide exactamente |
|---|---|
| `sello` | los bytes del módulo entran en un digesto que una prueba **viva** exige reproducir |
| `persistencia` | el valor llega a algo que se almacena, por llamada o **por argumento** |
| `bytes_fijados` | una prueba que **abre** este módulo fija un literal dentro de estas líneas |
| `pantalla` | el módulo está en el cierre de imports de alguna de las 21 pantallas reales |
| `dependientes` | cuántas funciones llaman a ésta, transitivamente |

**El sello no es «lo nombra un registro sellado».** 8 registros de `docs/revision/` guardan el digesto del código que los generó, y el número de módulos que guardaron (316, 318, 367, 369) ya no es el de hoy (369). El contrato de versionado
dice que un registro generado es inmutable y que una representación nueva es un registro **sucesor**:
ese digesto describe el código de su día. Si contara como sello, **todo** el árbol sería caro y la
medida no distinguiría nada. Lo que sí bloquea:

- los módulos de `clinical_core.calibration.INPUT_PATH_SOURCES`: sus bytes entran en el componente `input_path_sources` del congelamiento de la Fase 2, que una prueba compara contra un digesto fijado;
- el lector de órdenes (`reader_succession.READER`): su sha256 está fijado y sus dos predecesores se reconstruyen byte a byte desde él;

que en el dominio de presión alcanza a **7 módulos lectores**: `clinical_cases.py`, `cognitive_generator.py`, `event_provenance.py`, `family_engine.py`, `hypoglycemia_catalog.py`, `pe_obstruction.py`, `trauma_hemorrhage.py`.

**La persistencia se mide con dos caminos, y el segundo es decisivo.** Los puntos de entrada se
derivan por AST (174 sitios):

- toda función definida en un módulo raíz cuyo nombre termina en `_store.py`;
- toda función que añade a una colección de eventos (`....events.append(...)`);
- toda función que construye un registro de traza (un diccionario con la clave `trace_schema`);

y un valor llega a ellos llamándolos o **siendo su argumento**:
`record_management_trace(..., management_state_snapshot(state))` no llama al lector, lo recibe. Sin
esa segunda regla, uno de los dos lectores que el encargo nombra saldría barato.

**`pantalla` es una cota SUPERIOR de «cambia lo que el residente ve»**, y no la misma cosa: una
vista que devuelve el valor heredado mientras no haya superposición no cambia ninguna pantalla, que
es lo que `observable_view.py` ya hace con `mental_status`. Las pantallas alcanzan
**237 módulos** del árbol.

## 3 · Los niveles, derivados y no elegidos

El nivel de un sitio es el del bloqueo **más caro** que esté presente. No es una suma de puntos:
sumar exigiría pesos, y los pesos serían el juicio que esta medida evita. Los dependientes no definen
nivel; ordenan dentro de uno.

| nivel | bloqueo | sitios | qué significa |
|---|---|---|---|
| `N4_SELLADO` | `sello` | **16** | sus bytes entran en un digesto que una prueba viva exige reproducir: enrutarlo exige una sucesión declarada y una decisión docente, como la que el lector de órdenes ya tuvo dos veces |
| `N3_PERSISTENCIA` | `persistencia` | **4** | el valor llega a lo que se almacena: cambiarlo cambia la evidencia de la que cuelgan la traza determinista, las revisiones y los registros ya escritos |
| `N2_BYTES_FIJADOS` | `bytes_fijados` | **13** | una prueba que abre este módulo fija un literal dentro de esta función: enrutarlo rompe esa prueba y hay que decidir si el literal se mueve |
| `N1_PANTALLA` | `pantalla` | **64** | el módulo está en el cierre de imports de una pantalla: hay que comprobar el comportamiento real y no sólo las pruebas |
| `N0_SIN_BLOQUEO_MEDIDO` | — | **18** | ninguno de los cuatro bloqueos: se podría enrutar sin tocar la persistencia, sin cambiar ninguna pantalla y sin mover ningún byte que una prueba exija |

### El orden de menor coste empieza por los 20 primeros

| # | sitio | nivel | dependientes | lecturas |
|---|---|---|---|---|
| 1 | `regression_v0713_longitudinal_intent_treatment_state.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 2 |
| 2 | `regression_v082_persistent_vitals.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 2 |
| 3 | `regression_v084_antibiotic_intent.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 2 |
| 4 | `regression_v086_ps001_classroom_review.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 2 |
| 5 | `regression_v073_clinical_coherence.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 3 |
| 6 | `regression_v06013.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 4 |
| 7 | `regression_v06014.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 4 |
| 8 | `regression_v06015.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 4 |
| 9 | `regression_v0821_lower_initial_ps001_bp.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 4 |
| 10 | `regression_v0714_interactive_decision_review.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 5 |
| 11 | `regression_v0818_reassessment_checkpoint_and_fluid_trajectory.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 6 |
| 12 | `regression_v075_counterfactual_coherence.py::<module>` | `N0_SIN_BLOQUEO_MEDIDO` | 0 | 10 |
| 13 | `synthetic_case_generator.py::build_case` | `N0_SIN_BLOQUEO_MEDIDO` | 1 | 2 |
| 14 | `tools_case_bodies.py::cases` | `N0_SIN_BLOQUEO_MEDIDO` | 3 | 1 |
| 15 | `gi_pressure_calibration_preview.py::committed_in_behavioural_coordinates` | `N0_SIN_BLOQUEO_MEDIDO` | 3 | 2 |
| 16 | `synthetic_case_generator.py::_substitute` | `N0_SIN_BLOQUEO_MEDIDO` | 3 | 2 |
| 17 | `validation_corpus.py::case_sheet` | `N0_SIN_BLOQUEO_MEDIDO` | 5 | 2 |
| 18 | `tools_rubric_runs.py::play_orders` | `N0_SIN_BLOQUEO_MEDIDO` | 8 | 2 |
| 19 | `runtime_authority.py::authority_scenario_battery` | `N1_PANTALLA` | 0 | 1 |
| 20 | `clinical_physiology.py::amiodarone_transition` | `N1_PANTALLA` | 0 | 2 |

### Y los cinco más caros

| sitio | nivel | dependientes |
|---|---|---|
| `family_engine.py::_discharge_alarm` | `N4_SELLADO` | 25 |
| `cognitive_generator.py::generate_cognitive_encounter` | `N4_SELLADO` | 32 |
| `family_engine.py::_arrival_anchors` | `N4_SELLADO` | 52 |
| `family_engine.py::_pe_attributable` | `N4_SELLADO` | 56 |
| `clinical_cases.py::_from_catalog` | `N4_SELLADO` | 178 |

El sitio más caro del árbol es `clinical_cases.py::_from_catalog`: sellado por el congelamiento de la
Fase 2 y con el mayor número de dependientes medido. El de la persistencia que el encargo nombra
—`app.py::learner_vitals_snapshot` y `app.py::management_state_snapshot`— cae en `N3_PERSISTENCIA`
**sin que nadie lo pusiera ahí**: la clasificación los encontró.

## 4 · Qué se podría enrutar sin tocar la persistencia, la pantalla ni un byte sellado

**18 sitios de 115** no tienen ningún bloqueo medido. Y el número que de verdad contesta la pregunta es otro:

- de esos 18, **16** están en módulos que **nadie importa** —arneses de regresión y herramientas de línea de comandos— y que la
  aplicación no ejecuta: enrutarlos no acerca nada a ninguna pantalla;
- **lectores de la aplicación sin ningún bloqueo: 0**.

Y ese cero **no es un hallazgo**: `pantalla` es uno de los cuatro bloqueos, así que ningún lector alcanzado por una pantalla puede quedar sin bloqueo. Se dice para que el cero no se lea como una medición que no es.

La respuesta que sí decide algo es el nivel siguiente: **64 sitios** cuyo único
bloqueo medido es estar en una pantalla. No tocan la persistencia, ninguna prueba fija su texto y ningún digesto vivo cubre sus bytes. Enrutarlos exige comprobar el comportamiento real, no mover un byte sellado ni tocar un almacén.

Los diez primeros de ese nivel, en el orden derivado:

- `runtime_authority.py::authority_scenario_battery`;
- `clinical_physiology.py::amiodarone_transition`;
- `clinical_physiology.py::cardioversion_transition`;
- `runtime_authority_pair.py::PairAuthorityTransaction.commit`;
- `runtime_authority_pair.py::PairDryEvaluator._shown`;
- `runtime_authority.py::AuthoritySite._no_advance`;
- `generated_pe.py::_track_support`;
- `runtime_authority_pair.py::legacy_point`;
- `clinical_physiology.py::advance_beta_pharmacodynamics`;
- `faculty_tone_review_ui.py::sensitivity_chart`;

Ése es el primer lote que una decisión docente podría mirar: **no toca la persistencia, no rompe
ninguna prueba de texto y no mueve ningún byte que un digesto vivo cubra.** Lo que sí exige es
comprobar el comportamiento real, porque una pantalla los alcanza.

## 5 · Los dos controles, sin los cuales la clasificación no mide nada

Que la clasificación distingue: el mismo código pone un extremo en el nivel más barato y el otro en el más caro. Sin los dos extremos, un nivel no mide nada.

| control | sitio | sello | persistencia | bytes fijados | pantalla | nivel |
|---|---|---|---|---|---|---|
| barato | `un_lector_barato.py::presion_visible` | no | no | no | no | `N0_SIN_BLOQUEO_MEDIDO` |
| caro | `un_lector_caro.py::instantanea` | sí | sí | sí | sí | `N4_SELLADO` |

Los dos se clasifican con **el mismo código** que clasifica el árbol, sobre fuentes sintéticas que
no están en el repositorio. El caro ejercita la regla del argumento: su lector entra en el registro
de traza **como argumento** de quien lo almacena, que es exactamente la forma que un grafo de
llamadas no ve.

## 6 · Las ocho piezas del apartado 8: qué falta, en tres cubos que no se mezclan

Código es lo que alguien tendría que escribir; decisión docente es lo que nadie ha decidido; autorización es lo que una compuerta publicada exige. No se mezclan porque confundirlos es lo que hace parecer que falta código cuando falta permiso.

| pieza | pantallas | código | decisión docente | autorización |
|---|---|---|---|---|
| `fisiologia_certificada` | 1 de 21 | una vista explícita del dominio de presión, como la que `mental_status` ya tiene: una función por la que cada lector pide el valor PARA SÍ y recibe el heredado mientras nadie decida otra cosa, y el enrutado de los lectores por el orden que mide esta capa | qué lectores pueden ver un valor del núcleo y cuáles quedan congelados al heredado; hoy el equivalente de `COMMON_VIEW_READERS` estaría vacío, igual que para la consciencia | ninguna: enrutar un lector detrás de una vista que devuelve el valor heredado no amplía ninguna autoridad. Darle autoridad en tiempo de ejecución sí, y eso exige las diez condiciones de la compuerta y un núcleo activo CERTIFICADO |
| `intervenciones_disponibles` | 13 de 21 | ninguno medido: llega a 13 pantallas y el motor heredado las ejecuta hoy | qué intervenciones del núcleo común que el motor heredado no ejecuta se declaran disponibles, y en qué familia | ampliar la autoridad más allá de la excepción acotada de presión y norepinefrina de GI |
| `captura_del_razonamiento` | 13 de 21 | ninguno medido: llega a 13 pantallas y el registro determinista ya toma el razonamiento expresado | si el razonamiento se le pide al residente en algún momento más del encuentro, que es un cambio de pantalla | ninguna para lo que ya hay |
| `evolucion_del_paciente` | 13 de 21 | la vista explícita del dominio de presión es la misma pieza: hoy la evolución que el residente ve la escribe el motor heredado y el núcleo corre al lado sin autoridad | qué familias se abren a la sombra, y con qué fisiología de arribo | migrar fisiología más allá del trabajo en sombra aprobado expresamente |
| `management_trace` | 13 de 21 | ninguno medido: el registro determinista está en dos pantallas reales y sin IA | la política de retención, que es institucional y sigue pendiente por indicación expresa | ninguna para lo que ya hay |
| `retroalimentacion_formativa` | 13 de 21 | la lectura curricular existe y NINGUNA pantalla la llama: enchufarla es la pieza de código que falta | aprobar un marco para lectura formativa, que es la primera de las dos aprobaciones | `may_be_read_formatively`; evaluar competencia es una SEGUNDA decisión que no se sigue de la primera |
| `objetivos_curriculares` | 13 de 21 | ninguno medido para Urgencia: 11 competencias y 33 comportamientos declarados, 25 vinculados | verificar el documento oficial de Interna / Hospital Medicine, que hoy hace que su marco sea provisional y no pueda leer la evidencia de ningún encuentro real | `may_read_evidence` por programa |
| `generacion_de_casos` | 0 de 21 | la máquina de estados existe y se detiene antes de ESCRIBIR el caso: faltan el redactor de la narrativa y la fisiología de arribo del caso nuevo, que hoy nadie escribe | la validación clínica del caso generado, que es la etapa que ningún estado de la máquina alcanza | ninguna concedida: NINGÚN estado del proceso habilita el uso con residentes, y por eso que no llegue a una pantalla es coherente y no un defecto |

**`generacion_de_casos` llega a 0 pantallas, y lo que falta es concreto:** la máquina de estados
existe y se detiene antes de **escribir** el caso; faltan el redactor de la narrativa y la fisiología
de arribo del caso nuevo, que hoy nadie escribe. Lo que **no** falta es permiso para enchufarla:
ningún estado del proceso habilita el uso con residentes, así que no llegar a una pantalla es hoy
coherente y no un defecto.

## 7 · Las compuertas que cualquier integración tendría que respetar, leídas

Cada compuerta se LEE de donde vive y se evalúa aquí; ninguna se declara cerrada sin su valor al lado. Medir una compuerta no la abre.

| compuerta | qué comprueba | valor hoy | ¿sigue cerrada? |
|---|---|---|---|
| `COMMON_CORE_RUNTIME_AUTHORITY` | que el núcleo común no tenga autoridad en tiempo de ejecución; el motor de familias heredado sigue siendo la única autoridad | `False` | sí |
| `core_lineage_ok` | que el núcleo activo sea un miembro CERTIFICADO del linaje, leído del registro REAL y nunca a través de una vista previa de certificación; es un REQUISITO y no una compuerta que deba seguir cerrada, así que su valor sigue al estado que el registro sellado del miembro activo declara: se cumple con una etapa CERTIFIED y no se cumple mientras una etapa recién abierta diga CANDIDATE, sin que eso abra nada | `active_core: PHASE2_AMENDMENT_8, real_status: CERTIFIED` | requisito **cumplido** |
| `runtime_authority.gate` | las diez condiciones de la autoridad acotada de desarrollo de presión de GI, evaluadas todas y no hasta el primer fallo | `conditions: 10, granted: False` | sí |
| `MRS_PHASE3_GI_PILOT` | la configuración del piloto con residentes, apagada por omisión; el piloto sigue pospuesto | `False` | sí |
| `may_read_evidence` | que el documento oficial del programa esté verificado; un marco provisional no puede leer la evidencia de ningún encuentro real | `EMERGENCY_MEDICINE_REFERENCE: True, HOSPITAL_MEDICINE_ADAPTABILITY_TEST: False, INTERNAL_MEDICINE_ADAPTABILITY_TEST: False` | sí |
| `may_be_read_formatively` | la primera de las dos aprobaciones del marco curricular; ninguna concedida | `EMERGENCY_MEDICINE_REFERENCE: False, HOSPITAL_MEDICINE_ADAPTABILITY_TEST: False, INTERNAL_MEDICINE_ADAPTABILITY_TEST: False` | sí |
| `may_assess_competence` | la segunda, que NO se sigue de la primera; ninguna concedida | `EMERGENCY_MEDICINE_REFERENCE: False, HOSPITAL_MEDICINE_ADAPTABILITY_TEST: False, INTERNAL_MEDICINE_ADAPTABILITY_TEST: False` | sí |
| `observable_view.live_field_mapping_blockers` | que ninguna superposición pueda escribirse en el campo vivo mientras queden lectores consecuentes sin enrutar; el conjunto NO está vacío | `7` | sí |
| `application_module_count` | que esta capa no añada ningún módulo raíz sin prefijo `test_`: un registro sellado fija ese número y las guardas lo cuentan | `370` | sí |

**Todas las que deben seguir cerradas lo están: sí.** Sólo las filas que DEBEN seguir cerradas. Una fila que es un requisito y ya se cumple se publica en `requirements_met` y no cuenta como compuerta abierta; cuáles son unas y otras está declarado, no se deduce del valor. Cada una tiene su prueba en
`test_integration_cost.py`, y `COMMON_CORE_RUNTIME_AUTHORITY` se lee y se afirma en `False`.

Dos lecturas se hacen con cuidado y hay que decirlo. El estado del linaje se lee del registro **real**
y nunca a través de la vista previa de certificación, que dentro de una corrida de pruebas hace que un
estado CANDIDATE se lea como CERTIFIED. Y de la compuerta de la autoridad se publica `granted` y
cuántas condiciones se evalúan, no cuáles fallan: cuáles de las diez condiciones fallan depende de si la corrida pidió la vista previa de certificación, así que no va en el documento; `granted` no depende de ella.

## 8 · Lo que esta capa NO hizo

- **No enrutó ningún lector.** Los 0 enrutados del censo siguen siendo 0 después de este trabajo.
- **No cambió ninguna pantalla** y **no tocó la persistencia**: no importa ninguna pantalla y no escribe en
  ningún almacén. Lo único que escribe este arnés es este documento, con `write_document()`, que ninguna
  prueba llama para comprobar nada; una prueba comprueba que la medición en sí no escribe.
- No tocó `clinical_core/`, el lector, `active_order_context.py`, `validation/`, los baselines ni ningún
  registro sellado de `docs/revision/`.
- No eligió ni calibró ningún parámetro, no amplió ninguna autoridad, no tocó ninguna concesión ni
  instantánea, no inició el piloto y no cambió ninguna puntuación.
- **Sin IA**: 0 llamadas, y una prueba lo comprueba por AST.
- No dice que un lector **deba** enrutarse, ni en qué orden hay que hacerlo: dice lo que cuesta cada uno.
  Elegir el lote es una decisión docente, y esta capa existe para que sea decidible, no para tomarla.

## Apéndice · cómo se reproduce

Arnés `test_integration_cost_analysis.py`; pruebas `test_integration_cost.py`. Esquema `integration_cost_v1`. Llamadas de IA:
**0**. Huella de la medición: `1cb5139963a221d507bc9869150457c9847a1e151a58a2ff1c11439c46c879fc`.

La huella cubre lo que este documento enseña —el censo, los niveles, el orden, las compuertas y el alcance de las
ocho piezas— y **no** la versión del código: cambia cuando cambia una medición, no cuando cambia el commit.
