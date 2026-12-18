# Management Trace determinista, independiente de especialidad y de currículo (FD-MANDATE-06)

**Fecha:** 2026-12-18 · **Rama:** `phase-3-runtime-integration` · **Decisiones:** FD-CT-01 a FD-CT-10, FD-P3-314 ·
**Deuda:** `TD-171` · **Registro publicado:** `docs/revision/CLINICAL_MANAGEMENT_TRACE_EXAMPLE.json`
(`CLINICAL_MANAGEMENT_TRACE_EXAMPLE_V1`, sellado e indexado).

Qué autoriza este documento: nada. Describe lo implementado, lo efectivamente probado y lo que queda a decisión
docente. **No** cambia fisiología, autoridad, parámetros, puntuación, el lector ni `clinical_core/`;
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; el piloto sigue pospuesto; **lo que ve el residente no cambió**.

---

## 1. Auditoría previa: qué había antes de escribir una línea

El encargo pide no desarrollar componentes paralelos. La traza de manejo ya existía en **cuatro** capas, y este
trabajo no toca ninguna de ellas:

| Capa | Dónde | Qué es | Estado |
|---|---|---|---|
| 0 · evento crudo | `app.record_management_trace()` (`app.py`) | Un evento por turno: `management_trace_v1` con `decision_time_min`, `response_time_min`, `learner_input`, `interpreted_action`, `reasoning`, `execution_status`, `state_before`, `state_after`; con `trace_extensions: ["phase0_v1"]` añade `submission`, `orders` (libro con `fate`), `events`, `time_semantics`, `observation_snapshot`, `limitations`, `versions` (`trace_phase0.py`) | **Completo y en producción.** Es la fuente de todo lo demás |
| 1 · espejos tipados | `contracts_v2/` | Espejos versionados y «representational only» de órdenes, eventos, observaciones, destinos, tiempo, envíos y traza | **Cerrado** (Fase 1, `6fad310`). No se modifica |
| 2 · lectura determinista de GI | `development_management_trace.py` | Los siete pasos (estado → prioridad → acción → efecto esperado → respuesta observada → reevaluación → nuevo estado) **para la hemorragia digestiva de desarrollo**, con procedencia por valor y la frontera del modelo | **Ratificado** (`GI_MANAGEMENT_TRACE_V1`, FD-PILOT-01..08). No se modifica |
| 3 · síntesis con IA | `management_trace_analysis.py`, `management_trace_portal.py`, `management_trace_report.py` | El texto que hoy ve el residente en «Your Management Trace»: una llamada al proveedor, con `PROMPT_VERSION`, modelo y huella de origen | **En producción.** Sin IA, el portafolio **no** incluye traza: es exactamente lo que FD-MANDATE-06 señala |
| — · procedencia del razonamiento | `reasoning_provenance.py` | Las seis categorías (`stated`, `carried`, `completed`, `composed`, `shared`, `retrospective`) y la ausencia como «no explicitado» | **Vigente.** Esta capa la **lee**; no define una séptima |

**Lo que faltaba**, y es lo único que este trabajo agrega: una lectura determinista **que no pertenezca a una
enfermedad ni a un currículo**. La capa 2 es la lectura correcta, pero sabe de hemorragia digestiva (su frontera,
sus clases de orden, sus escaleras); la capa 3 es transversal, pero depende de un modelo de lenguaje.

---

## 2. Qué se implementó

Tres módulos nuevos, fuera de `clinical_core/` y fuera del motor, que **sólo leen** eventos ya registrados.

### 2.1 `clinical_trace.py` — el registro (`CT-1`, `clinical_management_trace_v1`)

`read(events, *, encounter=None, arrival=None, profile=None)` devuelve el registro de un encuentro a partir de sus
propios eventos y de nada más. Cada paso reconstruye, **cuando hay evidencia explícita**:

| Campo del paso | De dónde sale | Procedencia |
|---|---|---|
| `decision_minute`, `response_minute`, `advance_minutes` | el reloj del encuentro | `OBSERVED` |
| `state_before` / `state_after` | `state_before.observable` / `observation_snapshot.visible` | `OBSERVED` |
| `available_information.visible_at_the_decision` | lo visible **al decidir**, no lo que el reloj produjo después: la pantalla que la persona tenía delante —el cierre del turno anterior cuando el reloj coincide— y, si no, el observable filtrado por la **lista de campos visibles del propio encuentro** (`trace_phase0._VISIBLE`, leída de ahí: una segunda copia se desviaría) | `OBSERVED` |
| `available_information.visible_after_the_turn`, `results_pending`, `static_results_reported`, `inconsistencies` | el cierre del turno y lo pendiente | `OBSERVED` |
| `priority`, `reasoning.*` | los seis huecos de `reasoning_provenance`, **con su propio origen** | `RESIDENT_EXPRESSED` |
| `action.text` | el texto tal como se escribió, **con la procedencia de quien lo escribió**: sólo el registro de la página es de la persona; un paso de una trayectoria guionada es `AUTHORED`, porque nadie lo tecleó (la misma regla de la capa 2 ratificada) | `RESIDENT_EXPRESSED` / `AUTHORED` / `UNKNOWN` |
| `action.submission`, `action.interpreted`, `action.orders` | por dónde entró el envío, lo que leyó el lector y el libro de órdenes con su destino y sus minutos | `OBSERVED` |
| `action.execution_status` | «ejecutada» o «no ejecutada» **sólo si el encuentro lo registró**; si no registró ninguna de las dos palabras, `UNKNOWN`: «no ejecutada» es una conducta, y otros lectores de este repositorio leen esa misma ausencia al revés | `OBSERVED` / `UNKNOWN` |
| `expected_by_resident` | el hueco `expected_effect`, **sólo si lo expresó** | `RESIDENT_EXPRESSED` |
| `expected_by_model` | la frase que el **perfil declarado** publica para esa orden | `MODEL_DERIVED` |
| `observed.events`, `observed.changes`, `observed.reading` | los eventos del curso y qué se movió, con dirección y sin umbral | `OBSERVED` / `MODEL_DERIVED` |
| `observed.not_comparable` | los campos que una lectura tiene y la otra no: una dirección necesita dos valores, y lo que no se puede comparar se **declara** en vez de desaparecer | `OBSERVED` |
| `reassessment.resident`, `reassessment.timing` | lo que dijo que reevaluaría y las palabras de tiempo que aplicó el motor | `RESIDENT_EXPRESSED` / `OBSERVED` |
| `limitations`, `versions` | dónde decidió el **simulador** y con qué código | `OBSERVED` |
| `links` | el paso anterior, las órdenes de este paso y los eventos que siguen a una orden | `OBSERVED` |

Reglas que el registro sostiene:

1. **Las dos expectativas nunca se mezclan.** `expected_by_resident` es lo que la persona dijo esperar;
   `expected_by_model` es lo que el modelo declarado representa para esa orden. Son dos campos, con dos clases de
   procedencia, y un registro sin perfil **no tiene ningún valor `MODEL_DERIVED`**.
2. **Nunca se atribuye lo no expresado.** La ausencia de un hueco es `NOT_EXPRESSED`, no una omisión ni un fallo.
   El **origen** de cada hueco es el que registró el encuentro: una prioridad que la aplicación compuso aparece
   como `composed` y con `own_words: false`; un modelo de trabajo traído de un turno anterior, como `carried`. Si
   el encuentro no registró el origen, se dice `NOT_RECORDED`: **nunca** se lee como `stated`. Y la regla alcanza
   al **texto de la acción**: sólo lo que entró por la página es de la persona; un paso guionado es `AUTHORED`.
3. **Cuatro ausencias distintas:** `NOT_EXPRESSED` (la persona no lo dijo), `UNKNOWN` (el runtime no lo registró;
   un encuentro antiguo sin los campos Phase-0 cae aquí), `NOT_RECORDED` (no hay valor alguno, o no consta de
   dónde salió el hueco) y `limitations` (decidió el simulador: de ahí no se lee ninguna conducta). Un turno sin
   razonamiento registrado es `NOT_RECORDED`, **no** «la persona no lo expresó».
4. **Determinismo y trazabilidad.** `canonical()` ordena las claves, `digest()` sella el cuerpo entero en
   `trace_digest`, y `problems()` detecta un registro editado, pasos fuera de orden o una procedencia desconocida.
   `reproduces(trace, events)` vuelve a leer y compara.
5. **Sin IA.** El módulo no importa ningún cliente de proveedor y no hace ninguna llamada: una prueba lo comprueba
   **estáticamente** sobre el árbol de sintaxis, no por confianza.
6. **Sin currículo, y sin juicio por la puerta de atrás.** No nombra competencia, milestone, nivel de formación
   ni objetivo, y no dice de ninguna conducta que estuvo bien o mal. El vocabulario prohibido de una lectura
   `MODEL_DERIVED` es **del módulo** (`FORBIDDEN_MODEL_CLAIMS`), no de la honestidad del perfil: un perfil que no
   declara ninguna palabra prohibida se comprueba igual, y un registro que lleve semejante lectura queda
   **ilegible**, de modo que la capa curricular tampoco lo lee. Las palabras del residente nunca se censuran.

`render(trace)` entrega el mismo registro como texto legible —una línea por campo, con su procedencia entre
corchetes y, para los huecos del residente, cómo llegó al registro—. Es una función pura del registro: **es lo que
permite que una pantalla muestre la traza sin una sola llamada de IA**.

### 2.2 `curricular_view.py` — la capa curricular (`CV-1`, `curricular_view_v1`)

Un **marco** es una declaración: un id, una etiqueta y sus criterios; cada criterio nombra los campos del paso
donde puede estar su evidencia. `interpret(trace, framework)` devuelve, por criterio, los pasos cuyos campos
declarados **llevan** evidencia, con la evidencia misma y su procedencia. Y nada más:

* no dice que el criterio se cumplió o no se cumplió —ese juicio lo hace una persona—;
* no puntúa, no pondera, no suma y no ordena;
* **no lee una ausencia como un fracaso**: el estado es `EVIDENCE_IN_THIS_RECORD` o
  `NO_EVIDENCE_IN_THIS_RECORD`, y un paso donde decidió el simulador se reporta aparte
  (`unreadable_steps`);
* no puede escribir el registro: `interpret` recibe el registro, no lo copia ni lo modifica, y se **niega** a leer
  uno cuyo `problems()` no esté vacío.

Un criterio sólo puede nombrar **rutas completas que existen** (`STEP_PATHS`, calculadas de un paso real de esta
versión del registro, no de una lista a mano); un error de tipeo falla **al declararse**, no al leerse, porque «sin
evidencia» es indistinguible de una ausencia real. Las ausencias tampoco se aplanan: cuando un campo declarado no
lleva nada, la lectura dice **cuál** de las ausencias es (`THE_RESIDENT_DID_NOT_EXPRESS_IT`,
`THE_RUNTIME_DID_NOT_RECORD_IT`, `THE_ENCOUNTER_RECORDED_IT_AND_IT_IS_EMPTY`). Un criterio que lee un **grupo**
conserva, por cada hueco, cómo llegó la frase al registro (`how`, `own_words`), que es lo que decide cómo leerla.
Y la lectura no alcanza al registro ni por accidente: los valores se copian en profundidad, así que editar una
vista no edita la traza. Agregar una especialidad es agregar una de estas declaraciones: **ni el registro, ni el
encuentro, ni este módulo cambian**.

### 2.3 `clinical_trace_example.py` — el ejemplo, como registro sellado

El ejemplo trabajado no es una figura: es un registro sellado bajo el contrato de registros históricos
(FD-RECORD-01..04), construido desde una **captura de entrada** (`test_data/clinical_trace_example_events.json`,
los eventos verbatim de un encuentro real de desarrollo). Reconstruirlo da los mismos bytes; si cambia el código
que lo genera, la prueba falla y lo que corresponde es publicar un **sucesor**, no editarlo en el sitio.

---

## 3. El ejemplo concreto, leído desde dos marcos curriculares

**El encuentro.** `gi_bleed_57m`, encuentro de desarrollo en el entorno de revisión docente, con la autoridad viva
de presión de GI y el control manual de norepinefrina tal como están publicados. Dos turnos, minutos 0 → 15 → 30.

**Turno 1 (minuto 0 → 15).** La persona escribió: «Give 1 litre of normal saline over 15 minutes. Transfuse 2
units of packed red cells. Reassess in 15 minutes. I expect the blood pressure and perfusion to improve.»

| Lo que el registro dice | Valor | Procedencia |
|---|---|---|
| Estado al decidir | PAS 88, PAD 54, FC 124, relleno 5 s, extremidades frías, alerta | `OBSERVED` |
| Prioridad | «improve arterial pressure and tissue perfusion» | `RESIDENT_EXPRESSED`, **`composed`** · `own_words: false` |
| Modelo de trabajo | «Haemorrhagic shock from an upper gastrointestinal bleed» | `RESIDENT_EXPRESSED`, `completed` |
| Órdenes y destino | cristaloide 1000 mL `EXECUTED`, glóbulos 2 U `EXECUTED`, reevaluación 15 min `EXECUTED` | `OBSERVED` |
| **Esperado por el residente** | «A higher perfusion pressure while the source is controlled» | `RESIDENT_EXPRESSED`, `completed` |
| **Esperado por el modelo** | «Crystalloid adds circulating volume for a while; part of it leaves the circulation. It does not stop the bleeding.» (+ glóbulos, + reevaluación) | `MODEL_DERIVED`, `profile:GI_DEVELOPMENT_MODEL_V1` |
| Respuesta observada | relleno 5 → 3,9 s; PAS 88 → 94; PAD 54 → 58; FC 124 → 117; FR 26 → 22 | `OBSERVED` |
| Reevaluación nombrada | «Blood pressure, heart rate and capillary refill in 15 minutes» | `RESIDENT_EXPRESSED`, `completed` |

**Turno 2 (minuto 15 → 30).** «Start norepinephrine at 5 mcg/min. Reassess in 15 minutes.» La prioridad de este
turno es `NOT_EXPRESSED`; el modelo de trabajo aparece **`carried`** (el mismo texto del turno 1, y por eso su
origen tiene que viajar con él); el modelo espera «A vasopressor supports the pressure while it runs. It does not
replace volume and does not stop the bleeding.»; lo observado: PAS 94 → 106, PAD 58 → 65, relleno 3,9 → 3,5 s.

**Los dos marcos, sobre el mismo registro.** Mismo `trace_digest` en ambas lecturas; ninguna lo modifica.

| Marco | Criterios | Este encuentro |
|---|---|---|
| `EM_RESUSCITATION_V1` · Medicina de Urgencia, reanimación inicial | EM1 representación del problema · EM2 prioridad bajo presión de tiempo · EM3 acción y ejecución · EM4 expectativa enunciada · EM5 reevaluación · EM6 respuesta leída contra el plan | Los seis con evidencia. **EM2 muestra que la frase la compuso la aplicación** (`how: composed`): el dato que decide cómo leerlo está a la vista |
| `IM_WARD_V1` · Medicina Interna, razonamiento y continuidad | IM1 razonamiento expresado · IM2 información utilizada · IM3 decisiones diagnósticas y terapéuticas · IM4 expectativa contra observación · IM5 continuidad del plan | Los cinco con evidencia; IM5 se apoya en la reevaluación nombrada, porque `preservation_goal` no se expresó |

**El contraste que prueba que no es un aprobado automático.** El mismo par de marcos sobre una trayectoria de
desarrollo guionada (camino H, ocho turnos, sin razonamiento expresado) lee: EM, evidencia en EM3 y EM6 y
`NO_EVIDENCE_IN_THIS_RECORD` en EM1, EM2, EM4 y EM5; IM, evidencia en IM2, IM3 e IM4 y sin evidencia en IM1 e
IM5. **Ninguna de esas ausencias es un fracaso**: son un encuentro que no pidió razonamiento.

**Para qué sirve la separación.** El mismo encuentro se lee desde Urgencia y desde Interna sin tocar el registro;
una rotación con sus propios objetivos agrega una declaración y nada más; y cuando una competencia, un milestone o
un nivel de formación cambian, cambia el marco, **no** la historia del encuentro.

---

## 4. Verificación

`test_clinical_trace.py`, 27 pruebas permanentes, todas aprobadas sobre el candidato de este cambio:

* **A · el registro.** Determinismo byte a byte; un registro editado o con pasos fuera de orden lo dice; la
  reconstrucción paso a paso; nunca atribuye lo no expresado; las dos expectativas separadas; las tres ausencias;
  un registro histórico **sin** los campos Phase-0; encuentros **incompleto, abandonado y vacío**; un turno con
  **varias intervenciones a la vez**; el origen de cada hueco es el del encuentro y un texto compuesto no es «de la
  persona»; un origen que el encuentro no registró **no** se lee como enunciado; un estado de ejecución que el
  runtime nunca registró **no** se lee como «no ejecutada»; las dos lecturas de un turno usan la lista de campos
  visibles del propio encuentro, y lo que no se puede comparar se declara; un registro mal formado se **nombra**, no
  se lanza, y las leyendas que explican las ausencias son obligatorias.
* **B · sin IA y sin currículo.** Chequeo **estático** de que ninguno de los tres módulos importa ni nombra un
  proveedor; y el chequeo que de verdad decide: en un **proceso aparte**, leer el registro, construir el perfil,
  renderizarlo e interpretarlo desde los dos marcos y después preguntarle al intérprete qué módulos se cargaron
  —no aparece ningún cliente de proveedor, ni `streamlit`, ni `httpx`—. Además: el registro no nombra competencia,
  milestone ni objetivo, y **un perfil no puede colar un juicio, un puntaje ni una competencia**, porque el
  vocabulario prohibido es del módulo y un registro que lo lleve queda ilegible.
* **C · la capa curricular.** Dos marcos leen el **mismo** registro; no hay puntaje; una ausencia no es un
  fracaso; un paso que decidió el simulador se reporta aparte; un criterio que nombra una ruta inexistente falla
  **al declararse**; las ausencias no se aplanan en una celda vacía; un criterio que lee un grupo conserva el
  origen de cada frase; una vista editada **no** edita la traza; y un registro que no cuadra no se lee.
* **D · encuentros reales.** Los eventos de la **página real** (el encuentro de GI bajo la concesión de
  norepinefrina) se leen con las palabras de la persona exactamente como las tecleó; los dos marcos sobre ese
  encuentro; los caminos de desarrollo de **ambos** casos de GI; y la procedencia de los huecos de la página real
  (`composed` en la prioridad del primer turno, `carried` en el modelo del segundo).
* **E · el ejemplo publicado.** Se reconstruye byte a byte desde su captura, su sello y su entrada en el índice
  son los que el contrato exige, y no nombra competencia ni juzga conducta; el texto legible es determinista y
  conserva cada ausencia.

**Cobertura del desafío R3-01 (pendiente hasta hoy).** El barrido de la pantalla docente
(`test_faculty_portal.py::test_every_objective_of_every_assigned_challenge_opens_without_taking_the_page_down`)
sólo alcanzaba los desafíos de los años 1 y 2, porque la cohorte de prueba no tenía residente de tercer año, y
R3-01 es el **único** desafío de año 3. La cohorte ahora **enrola** uno (`add_resident`, el mismo camino del
fixture), el barrido exige alcanzar **todos** los desafíos asignados —R3-01 nombrado— y pasa. Sobre el código
anterior a la reparación de `faculty_portal.py`, ese mismo barrido falla con `StopIteration` en **once**
combinaciones, y **`('R3-01', 'R3-01')` es una de ellas**: la cobertura nueva es real, no decorativa.

**Revisión adversarial independiente** (subagente de sólo lectura, sobre el candidato, antes de publicar). Halló
dieciséis conductas; se repararon **las nueve materiales y cinco menores**, con una prueba cada una, y las demás
quedan declaradas en `TD-171`:

1. el texto de un paso **guionado** se publicaba como enunciado por el residente (nadie lo tecleó): ahora es
   `AUTHORED`, con la misma regla que aplica la capa 2 ratificada;
2. la ausencia de `execution_status` se publicaba como la conducta «no ejecutada» bajo `OBSERVED`: ahora `UNKNOWN`;
3. «lo visible al decidir» no era lo visible: mostraba un campo que el encuentro oculta (`extremities`) y perdía
   cuatro que sí muestra, y por eso **la PAM —el único número que compromete la autoridad viva de GI— no podía
   aparecer nunca como respuesta observada**; ahora ambas lecturas usan la lista del encuentro, la apertura es la
   pantalla previa cuando el reloj coincide, y lo no comparable se declara;
4. un perfil **sí** podía colar un juicio, un puntaje y una competencia, porque sólo se comprobaban las palabras
   que el propio perfil declaraba: el vocabulario pasa a ser del módulo y hace el registro ilegible;
5. un criterio podía nombrar un campo inexistente y leerse como «sin evidencia»: ahora falla al declararse;
6. la lectura por **grupo** borraba el origen del hueco (una frase compuesta por la aplicación llegaba como
   razonamiento de la persona): ahora viaja con cada frase;
7. la capa curricular aplanaba las ausencias que el registro mantiene separadas: ahora dice cuál es cada una;
8. el renderizado rompía «una línea por campo» con un texto multilínea y dejaba cuatro líneas del bloque guiado sin
   atribución: ahora cada línea va marcada como parte de su campo;
9. el sello declaraba mal su código generador (faltaban `reasoning_provenance.py`, `historical_records.py` y
   `trace_phase0.py`): el registro podía cambiar sin que se moviera su huella;
10. menores reparadas: la vista **aliasaba** el registro (ahora copia en profundidad); `problems()` no vigilaba la
    clase de procedencia de los otros cinco huecos ni exigía las leyendas, y **lanzaba** excepción en vez de
    nombrar el problema; un `set` en un campo daba bytes distintos entre procesos (ahora se ordena); un turno sin
    razonamiento registrado se leía como «la persona no lo dijo» (ahora `NOT_RECORDED` bajo `UNKNOWN`); una entrada
    que no es un turno se descartaba en silencio (ahora se cuenta en el registro).

Lo que **resistió** su mejor intento, con sus sondas: la ausencia de IA, el sello, el índice, el digesto de entradas
y el `supersedes` (es una **primera** representación), que nada toque fisiología, autoridad, el lector,
`clinical_core/` ni lo que ve el residente, el determinismo con datos reales, que `MODEL_DERIVED` no pueda aparecer
en un campo del residente, y la cobertura de R3-01 —verificó que las aserciones nuevas no son tautológicas y
reprodujo las once combinaciones del código anterior—.

**Adaptaciones declaradas.** `test_phase3_tone_review_records.py` suma los tres módulos nuevos a la lista de
módulos «posteriores al conjunto» (la misma excepción que ya llevaba para las revisiones de titulación, de manejo,
del piloto y de la etapa 3B); el pin `ALL_ENTRIES_DIGEST` de
`test_phase3_historical_record_versioning.py` se mueve en este mismo cambio, porque el índice crece con el
registro del ejemplo y mover un pin sin mover esa constante es imposible por diseño.

---

## 4bis. La integración con la aplicación (2026-12-18, FD-CT-12)

**Dónde está, y por qué ahí.**

* **Residente** — «My encounters», sección **1 · Management Trace**, antes de cualquier puntaje (§154AC). Ahí el
  residente ya leía sus documentos finalizados; ahora lee **el registro mismo**, y en la configuración **sin IA**,
  donde esos documentos pueden no existir, el registro sigue estando (FD-MANDATE-06).
* **Persona docente** — la pantalla del intento que está evaluando (`progress_portal.render_attempt_assessment`),
  en un expansor propio, junto a la evidencia que ya leía. Leerlo **no registra nada**: ni crédito, ni evaluación,
  ni cambio del intento.

**Cómo se presenta** (`clinical_trace_view.py`): una línea por decisión —minuto, qué se indicó, qué dijo esperar,
qué mostró el encuentro, qué dijo que reevaluaría— y, por decisión, un expansor con el estado al decidir, lo dicho
antes de actuar, lo decidido, lo que siguió y lo que registró el **simulador**. Sin digestos, sin códigos de
procedencia y sin campos internos: lo técnico vive detrás de **un** expansor y sólo para la persona docente.

**Lo que la pantalla deja claro:** que es el registro y **no** un análisis de IA («aquí no se interpreta, no se
puntúa y no se evalúa nada, y una ausencia no es una carencia»); la síntesis interpretativa conserva su propia
sección y su propio rótulo. Una frase que compuso la aplicación se muestra como tal; una traída de un turno
anterior, también.

**Idioma:** cada palabra que escribe la pantalla pasa por el catálogo revisado (`screen_language` →
`report_language`), con su español; **lo que está guardado se muestra como está guardado**, de modo que las
palabras del residente no se traducen. El módulo entró en la lista de pantallas que el guardián del idioma exige.

**Sin perfil:** la aplicación lee el registro con `NO_PROFILE`, así que **ningún** valor `MODEL_DERIVED` llega a una
pantalla. Las frases de efecto esperado de un modelo pertenecen al entorno de desarrollo que las declara.

**Lo que no se integró:** ninguna lectura curricular se muestra, porque ningún marco está aprobado
(`docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md`), y nada se persiste
(`docs/PHASE3_CLINICAL_TRACE_PERSISTENCE.md`).

---

## 5. Limitaciones

1. ~~No está cableado a ninguna pantalla.~~ **Integrado el 2026-12-18** (§4bis, FD-CT-12): el residente lo lee en
   «My encounters» y la persona docente en la pantalla del intento, sin IA. Lo que **sigue** pendiente: nada se
   persiste (§2 de `docs/PHASE3_CLINICAL_TRACE_PERSISTENCE.md`), ninguna lectura curricular se muestra, y la
   verificación **sobre la aplicación desplegada** con una cuenta de prueba no se pudo hacer desde esta sesión
   (no se dispone de credenciales; la verificación se hizo sobre las pantallas reales con AppTest).
2. **El texto del renderizado está en inglés**, como el resto de la capa de la Fase 3. Para una pantalla de
   residente rige TD-46 y lo aprobado por docentes: la traducción es parte de la decisión de cablearlo.
3. **El perfil del ejemplo es de desarrollo.** Reutiliza las frases ya ratificadas de `development_management_trace`
   y no inventa ninguna; no es una autoridad clínica ni una validación.
4. **Los dos marcos son ejemplos declarados**, no currículos aprobados. `EM_RESUSCITATION_V1` e `IM_WARD_V1`
   existen para demostrar que el registro no pertenece a ninguno; los marcos reales (ACGME, Royal College, las
   rúbricas del piloto) no se tocaron y siguen donde están (`competency_mapping.py`, `docs/COMPETENCY_MAPPING.md`).
5. **Un criterio que lee varios campos informa cuál de ellos llevó la evidencia**, y nada más: «IM4 con evidencia»
   puede significar que se observó la respuesta aunque la persona no enunciara expectativa. La lectura lo muestra;
   quien la interpreta debe mirarla.
6. **El texto de la acción llega como lo escribió el encuentro**, y en la página real eso incluye el bloque de
   «Guided reasoning completion» que la aplicación añade al `learner_input`. El registro no lo reescribe: dice por
   dónde entró el envío (`action.submission.entry_point: guided_form`) y, en el texto legible, cada línea de ese
   bloque va marcada como parte del campo. Separar ambas partes exigiría cambiar lo que escribe la capa 0, que no
   se toca aquí.
7. **La capa 2 de GI sigue siendo la autoridad de su revisión ratificada.** Esta capa no la reemplaza ni la
   duplica: lee los mismos eventos con un vocabulario que no sabe de ninguna enfermedad.
8. **El vocabulario prohibido de una lectura del modelo está en inglés** y es una lista de palabras, no un juicio
   semántico: detiene un perfil que puntúe o nombre una competencia en inglés, que es el idioma de esta capa, y no
   detendría uno escrito en otro idioma. Es una barrera, no una garantía.
9. **El origen que el registro repite es el de la capa 0.** El formulario guiado reenvía la expectativa y la
   reevaluación del turno anterior marcándolas `completed`, aunque `reasoning_provenance` declare que una
   expectativa pertenece a la decisión que la produjo. El registro lo repite con fidelidad y no lo corrige: es una
   conducta de la capa 0 y está declarada en `TD-171`.

---

## 6. Decisiones pendientes (docentes o arquitectónicas)

1. **Cablear la traza determinista al portafolio** del residente y a la vista docente, en la configuración sin IA
   —el objetivo explícito de FD-MANDATE-06—. Qué se muestra, en qué idioma y en qué momento del encuentro es
   decisión docente.
2. **Qué marcos curriculares reales se declaran** y quién los aprueba. Los dos de este documento son ejemplos.
3. **Si el registro se persiste** junto al intento (hoy se calcula al leerlo) y, si se persiste, bajo qué contrato
   de versionado.
4. **Si la capa 0 debe separar** el texto de la orden del bloque de razonamiento guiado que hoy concatena.
