# La tercera casilla del Management Trace: la ocasión, medida antes de cablearla

**Fecha:** 2027-01-01 · **Rama:** `phase-15-parallel`, desde `origin/phase-13-integration` (`19b7425f`) ·
**Intérprete:** `python3.11` · **Deuda:** `TD-2700` a `TD-2703` · **Arneses:**
`test_non_intervention_occasion_analysis.py`, `test_non_intervention_occasion.py` (22 pruebas),
`test_non_intervention_capture_page.py` (7 pruebas) · **Mecanismo:** `non_intervention_capture` (`NI-1` → `NI-2`) y
un bloque nuevo en `app.py` detrás de `MRS_NON_INTERVENTION_CAPTURE`, **apagada por omisión**.

**Qué es.** El cierre de la única de las tres capturas con compuerta del repositorio que no llegaba a ninguna
pantalla —la pieza «qué mantiene, detiene o modifica» del apartado 28—, con la medición que dice **por qué cablearla
tal como estaba escrita habría sido un error**, y con la corrección de su ocasión hecha sobre hechos del registro y
no sobre un criterio clínico nuevo.

**Qué NO es.** No valida nada clínica ni educativamente, no aprueba ningún marco curricular, no concede ninguna etapa
de la escalera, no declara ninguna oportunidad de observación —eso sigue siendo firma docente—, no puntúa, no usa
IA, no amplía ninguna autoridad y no inicia el piloto. No tocó `clinical_core/`, el lector (`family_parser.py`,
`active_order_context.py`), `family_engine.py`, `clinical_cases.py`, `cognitive_generator.py`, `validation/`, los
baselines, las concesiones, las instantáneas, ningún `docs/revision/*.json` sellado, `demo-estable`,
`substitution_site/` ni `runtime_authority.py`. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

---

## 1 · El punto de partida, citado y no supuesto

De las **tres** capturas con compuerta del repositorio, dos están cableadas a la página del encuentro y una no:

| captura | compuerta | ¿la dibuja una pantalla? | pieza del apartado 28 que atiende |
|---|---|---|---|
| `retrospective_capture` (`RC-1`) | `MRS_RETROSPECTIVE_COMPARISON` | sí | «qué observa después», «cómo lo interpreta» |
| `framing_capture` (`FC-1`) | `MRS_FRAMING_CAPTURE` | sí | — |
| `non_intervention_capture` (`NI-1`) | `MRS_NON_INTERVENTION_CAPTURE` | **no** | «qué mantiene, detiene o modifica» |

Su lector en el registro existe desde `CT-5`, y `curricular_view.READABLE` la declara legible. Lo que faltaba era la
pantalla, y el propio `clinical_trace._non_intervention` lo decía con todas sus letras: el campo «rinde `UNKNOWN` en
todo encuentro real hasta que una decisión docente cablee la página».

**Esa frase presupone que lo único que falta es el cableado.** Medido, no.

## 2 · La medición: qué turnos cumplen la ocasión escrita

`NI-1` define la ocasión como `ordered_nothing(entry) and clock_moved(entry)` —«un turno que movió el reloj y no
ordenó nada»—, y esa regla se probó, correctamente, contra **tres eventos escritos a mano** (`SIN_ORDEN`,
`CON_ORDEN`, `NO_OP` de `test_contextual_opportunities.py`). Probar la regla contra eventos de prueba es lo correcto
para probar la regla, y **no contesta** si alguno de los tres ocurre en un encuentro.

Jugando la página real con `AppTest` —sin autoridad, sin instantánea, sin almacén y sin red—, sobre `gi_bleed_57m`:

| turno | `ordered_nothing` | `clock_moved` | ¿cumple la ocasión escrita? |
|---|---|---|---|
| pregunta de historia (`history_question`) | sí | sí (0 → 2 min) | **sí** |
| exploración (`examination`) | sí | sí (2 → 4 min) | **sí** |
| segunda pregunta de historia | sí | sí (4 → 6 min) | **sí** |
| «Wait 15 minutes.» | no | sí | no |
| «I will observe for 15 minutes without intervening.» | no | sí | no |
| «Observe for 15 minutes.» | no | sí | no |
| «I am not going to intervene right now; I will watch the patient for 15 minutes.» | no | sí | no |

**Los turnos que la cumplen son exactamente los de información**, y son las **dos únicas** rutas por las que el reloj
avanza sin libro de órdenes: `app.spend_clinical_time`, **un** escritor (`record_information_activity`) y **dos**
etiquetas, comprobado por AST sobre la fuente y no por lectura. Un turno de información es un turno en el que el
residente **sí** hizo algo.

**Y ninguna de las cuatro maneras de declarar una no-intervención la cumple.**

### 2.1 · Lo que habría pasado si se cablea tal cual

La casilla habría preguntado, justo después de que el residente pasara dos minutos tomando la historia:

> *You ordered nothing this turn. Was that a decision, and what is it?*

Es decir, le habría **atribuido una decisión de no intervenir a un turno en el que actuó**. Es exactamente la
atribución que el apartado 28 prohíbe, y la habría producido **la regla de ocasión, no la pantalla**. Por eso esta
línea midió antes de cablear y no al revés (`TD-2700`).

## 3 · La otra mitad: dónde aterriza una no-intervención declarada

Sin esta mitad, «ningún turno cumple la ocasión» no distingue una casilla que falta de una regla que mira al sitio
equivocado. Medido sobre el mismo encuentro, con el lector congelado:

Las **cuatro** maneras aterrizan como **una** orden de clase `reassessment`, con `timing.wait` cierto y **ninguna**
orden terapéutica. El libro de órdenes **sí** lleva la forma estructural de una no-intervención declarada, y la lleva
con una clase propia.

**Consecuencia para la premisa escrita** (`TD-2701`). `curricular_chain.contextual_opportunities.CAPTURE_VERDICT`
justifica la casilla con dos afirmaciones medibles, citadas y no parafraseadas:

| mitad de la premisa | ¿se sostiene? | contra qué se midió |
|---|---|---|
| «su evidencia no está en ningún otro campo —es la ausencia de uno—» | **no** | el libro de órdenes la lleva: clase `reassessment`, `timing.wait` cierto, ninguna terapéutica |
| «su ocasión … un turno que movió el reloj y no ordenó nada» | **no** | en el encuentro real la cumplen sólo los turnos de información |

**El veredicto sobrevive, por una razón distinta de la escrita.** Lo que no está en ningún otro campo no es la
no-intervención: son las **palabras** del residente sobre **por qué** esperó. La conclusión —que una casilla de
captura está justificada— se mantiene; cambian el porqué y la ocasión.

**El texto publicado no se reescribe, se supera.** `why` queda **byte a byte** como estaba, y al lado se declaran
`why_superseded: True`, `why_superseded_by: "TD-2701"` y `why_as_measured` con lo medido. El `verdict` no se tocó.

## 4 · La corrección, y por qué no inventa ningún criterio clínico

`NI-2` (`non_intervention_capture`) declara **dos** clases de ocasión, las dos hechos del propio registro:

| clase | qué la decide | de dónde sale el hecho |
|---|---|---|
| `THE_ONLY_ORDER_OF_THE_TURN_WAS_A_WAIT` | todas las órdenes del turno son esperas | `timing.wait`, que escribe el lector congelado |
| `THE_TURN_CARRIED_NO_ORDER_AND_OBTAINED_NO_INFORMATION` | ni órdenes ni información | `execution_status == "information"`, que escribe el único escritor de turnos sin libro de órdenes |

**Ninguna magnitud nueva, ningún juicio clínico y ninguna palabra del paciente.** No hace falta declarar qué es
«estable» ni suponer nada del enfermo, que era justo el filtro que `RECOGNIZE_STABILITY` no pasa y por el que sigue
declarada como hueco.

Una razón nueva de negativa, con su significado: `THE_TURN_OBTAINED_INFORMATION`. `THERE_WERE_ORDERS` pasa a
significar «órdenes que no son una espera».

**Lo que NO se tocó, y es lo que protege los registros sellados.** `ordered_nothing` y `clock_moved` quedan byte a
byte como estaban. `clinical_trace` (`CT-5`) llama **a esas dos y a ninguna más** —comprobado por AST sobre
`clinical_trace.py`—, de modo que **ningún registro cambia de digesto** por esta corrección. Lo que cambia es
`offered_for`, al que la aplicación no llamaba todavía.

### 4.1 · La corrección muerde en las dos direcciones

Medido sobre el **mismo** encuentro (comparar dos reglas sobre dos encuentros no probaría ninguna de las dos cosas):

| | ofrecidos |
|---|---|
| con la ocasión de `NI-1` | **3** · los tres turnos de información |
| con la ocasión de `NI-2` | **1** · el turno cuya única orden fue una espera |
| turnos de información que **dejan** de recibirla | **3** |
| turnos de espera que **pasan** a recibirla | **1** |

### 4.2 · El residuo, declarado y no escondido

En un turno que declara una espera, `non_intervention.the_turn_carried_no_order_and_the_clock_moved` del registro
vale `False` mientras la captura está presente. El campo dice la verdad estructural —ese turno **sí** llevó una
orden— y la captura dice lo que el residente escribió. Reconciliarlos dentro del registro exigiría que
`clinical_trace` leyera la ocasión corregida, y eso es un **lector nuevo**: `CT-6` y una representación sucesora
(`FD-RECORD-01..04`). **No se abre aquí**: es una decisión de versión del registro, no de esta casilla (`TD-2700`).

## 5 · La casilla en la página real

Un bloque nuevo en `app.py`, calcado del de `retrospective_capture`, detrás de `MRS_NON_INTERVENTION_CAPTURE=on` y
**apagado por omisión**. Siete pruebas sobre la página real (`test_non_intervention_capture_page.py`):

| afirmación | resultado |
|---|---|
| con la compuerta cerrada la pregunta **no existe**: ni desplegable, ni botón, ni casilla, ni nada escrito | `PASSED` |
| con la compuerta abierta **no** aparece tras una pregunta de historia ni tras una exploración | `PASSED` |
| con la compuerta abierta aparece **una**, tras el turno cuya única orden fue una espera | `PASSED` |
| lo escrito queda en el evento de **ese** turno, con su minuto, su clase de ocasión y el origen de lo expresado al decidir | `PASSED` |
| nada más se mueve: ni el estado clínico, ni los eventos, ni el libro de órdenes, ni el razonamiento del turno | `PASSED` |
| la primera mano queda y se ofrece **una sola a la vez** | `PASSED` |
| una casilla vacía **no registra nada** y no deja rastro | `PASSED` |
| un turno con una orden terapéutica **nunca** la dibuja | `PASSED` |

### 5.1 · ANTES / DESPUÉS con la compuerta apagada

El mismo encuentro guionizado —llegada, pregunta, exploración, espera, orden, espera— jugado en dos árboles: el base
`19b7425f` y este candidato, con las tres compuertas de captura **ausentes** del entorno. Texto visible completo por
turno (markdown, avisos, métricas, rótulos de botón y **etiquetas de las casillas de texto**), por `sha256`:

| turno | ANTES `19b7425f` | DESPUÉS | |
|---|---|---|---|
| llegada | `26493f5d…` | `26493f5d…` | **idéntico** |
| tras la pregunta | `bb0002ee…` | `bb0002ee…` | **idéntico** |
| tras la exploración | `796a183b…` | `796a183b…` | **idéntico** |
| tras la espera | `c3c23078…` | `c3c23078…` | **idéntico** |
| tras la orden | `1b96a96d…` | `1b96a96d…` | **idéntico** |
| tras la segunda espera | `352dcbcb…` | `352dcbcb…` | **idéntico** |

Los **seis** turnos coinciden byte a byte, y el registro del encuentro tiene los mismos **5** eventos.

**Lo que no se pudo afirmar, dicho en vez de callado.** El estado clínico completo **no** es reproducible de una
corrida a otra ni en el árbol base: comparando dos corridas del **mismo** árbol base, los campos que difieren son
`case_id`, `encounter_spec` y `seed`, y son **exactamente los mismos tres** que difieren entre ANTES y DESPUÉS. Es
decir: no hay ningún campo del estado que cambie por este cambio, y la afirmación se acota a lo que el método puede
sostener.

## 6 · El hallazgo de la cifra de cobertura (`TD-2702`)

`TD-2352` publica que, de las **ocho** piezas que el árbol declara del Management Trace, **cuatro** llegan a la
lectura curricular ofrecida, y lo explica por la frontera entre el registro y la lectura. Medido, hay además una
razón **mecánica** que esa lectura no nombra:

* el mapa pieza→campo sale de `test_reasoning_evidence.DIMENSIONS`, la capa de **dimensiones del razonamiento**,
  anterior a los tres lectores de captura de `CT-5`;
* de las **8** piezas, **0** nombran entre sus campos ninguna de las **3** cabezas de captura del registro
  (`observed_by_resident`, `non_intervention`, `framing_use`), que la capa curricular **sí** declara legibles;
* el control positivo comprueba que el registro **sí** lleva las tres cabezas en cada paso.

**La consecuencia, que es la que importa:** la cifra mediría 4 de 8 aunque un residente llenara las tres casillas en
todos los turnos de todos los encuentros, porque no hay por dónde llegar. **La cifra mide lo que ese mapa puede ver,
no lo que el registro lleva.** Cerrarlo cambia una cifra publicada de otra línea y **no se hace aquí**: queda
nombrado con su medición.

## 7 · Por qué este frente y no otro

El encargo ofrecía cuatro, y pedía elegir y decir por qué. Medido sobre el árbol de hoy:

| frente | estado medido | por qué no / por qué sí |
|---|---|---|
| **familias clínicas** | 12 en el banco, **11** con adaptador registrado (falta `renal_colic`), **6** en el corredor certificado, **2** vivas | abrir una familia es **registrar un adaptador**, que el apartado 33 nombra explícitamente como lo que **no** cuenta como integración fisiológica. La contradicción de `TD-353` ya está cerrada por medición en los anexos A y B de `docs/PHASE4_FAMILY_PRIORITIES.md`, incluido el hallazgo de que `acs` encabeza la cola y tiene 3 de 3 acciones sin contribuyente del núcleo. No hay nada que cerrar que no esté cerrado |
| **currículo multiespecialidad** | Urgencia `APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK` con las seis etapas `NOT_GRANTED`; Interna y Hospital Medicine **provisionales**, con sus documentos recopilados y **ninguno verificado** | lo que falta es **obtener un documento oficial**, y esta sesión tiene la red restringida a paquetes y GitHub. Fabricar la verificación está prohibido por el mandato; declararlo es lo único honesto |
| **Management Trace** | tres capturas, **dos** cableadas, una no; su lector existe y su ocasión **nunca se midió contra un encuentro** | **elegido.** Es la única pieza del apartado 28 que faltaba en el producto, y medirla antes de cablearla destapó que la regla seleccionaba lo contrario de lo que su nombre dice |
| **generación de casos** | un caso candidato sintético, **no registrado** en ningún banco, trayectorias corridas y **no revisadas** | registrarlo exigiría tocar `clinical_cases.py`, que esta línea no toca, y revisarlo es **humano** |

---

## Apéndice técnico

- **Determinismo.** 0 llamadas de IA en ninguna ruta. La medición de la página usa el `AppTest` de Streamlit sin
  red, sin credenciales y sin almacén. La parte estructural —quién escribe un turno sin libro de órdenes, a qué
  llama `clinical_trace`— se deriva por **AST sobre la fuente**, no por lectura.
- **Censo de módulos raíz.** Los tres arneses son `test_*`, así que `reader_census()['application_root_modules']`
  sigue en **370**; una prueba lo exige.
- **Sin `skip`, `xfail`, deselecciones, tolerancias ni normalizaciones nuevas.**
- **Lo que queda abierto a decisión docente.** Si la ocasión corregida es la que las personas docentes quieren;
  si la casilla debe ofrecerse además tras un turno de información bajo **otra** pregunta (que sería otra casilla);
  si el registro recibe `CT-6` para reconciliar el residuo de §4.2; y si el mapa pieza→campo declara las rutas de
  captura (`TD-2702`). **Ninguna de las cuatro se decide aquí.**

---

## Anexo · La cláusula de `CLAUDE.md`, propuesta y **no** escrita

Esta línea **no editó `CLAUDE.md`**. La convención del repositorio es que cada ciclo añada su cláusula a las
«Restricciones vigentes de esta etapa», pero ese archivo es el que gobierna el comportamiento del asistente y de
quien venga después, y una línea de trabajo lanzada por otro agente no toma de ahí la autorización para cambiarlo.
Queda el texto, para que lo añada quien corresponda:

> *[2027-01-01, FD-NONINT-01 a FD-NONINT-07 y `TD-2700` a `TD-2703`: **la tercera casilla del Management Trace llega
> a la página, y su ocasión estaba al revés**. De las tres capturas con compuerta, `non_intervention_capture` era la
> única que ninguna pantalla dibujaba. Medida sobre el encuentro real antes de cablearla, su ocasión escrita —«un
> turno que movió el reloj y no ordenó nada»— la cumplen **sólo** los turnos de información, y **ninguna** de las
> cuatro maneras de declarar una no-intervención, que el lector congelado convierte en **una** orden de clase
> `reassessment` con `timing.wait` cierto. Cableada tal cual habría atribuido una decisión de no intervenir a un
> turno de historia. `NI-2` corrige la ocasión con **dos** clases, las dos hechos del registro, sin tocar
> `ordered_nothing` ni `clock_moved` —las dos únicas que `CT-5` llama—, de modo que **ningún registro cambia de
> digesto**; la casilla se dibuja detrás de `MRS_NON_INTERVENTION_CAPTURE`, **apagada por omisión**, y con ella
> apagada el texto visible del encuentro es **idéntico por `sha256`** al del árbol base en los seis turnos del
> guion. Las dos mitades de la premisa escrita de la decisión de capturar **no se sostienen** y el veredicto
> sobrevive por otra razón —las palabras del residente sobre por qué esperó—; el texto publicado se **supera**, no se
> reescribe. Hallazgo aparte: la cifra «4 de 8 piezas llegan a la lectura» **no puede moverse**, porque el mapa
> pieza→campo no nombra ninguna de las tres rutas de captura. **Sin** fisiología nueva, sin parámetro elegido, sin
> marco aprobado, sin etapa concedida, sin oportunidad declarada, sin puntaje, sin IA, sin ampliar ninguna
> autoridad, sin tocar `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los
> baselines, las concesiones, las instantáneas, ningún registro sellado, `demo-estable` ni el despliegue, y con el
> piloto **pospuesto**; `docs/PHASE15_NON_INTERVENTION_OCCASION.md`]*

---

## Anexo · Nueve pruebas que ya fallaban en el árbol base, ajenas a esta línea

Al correr los bloques que el selector pide para este diff, el bloque de documentos generados dio **9 fallas**. Se
midieron **también sobre el árbol base `19b7425f`, sin ningún cambio de esta línea, y son exactamente las mismas 9**:

`test_phase12_gi_matrix.py::test_d1`, `::test_d2`, `::test_d4`, `::test_h4`;
`test_phase3_case_trajectories.py::test_d2`; `test_phase3_faculty_case_package.py::test_d3`;
`test_phase3_physiology_provenance.py::test_e3`; `test_phase4_opioid_consolidation.py::test_a3`;
`test_review_package.py::test_i4`.

**Lo que dicen, leído y no supuesto.** Dos clases. (a) Huellas y digestos fijados de documentos y paquetes, que se
separaron de lo que hoy reproduce su generador. (b) **La compuerta de autoridad**: una concesión que un arnés exige
`granted is False` vale hoy `True`, y las condiciones que siguen sin cumplirse son `authority_flag`,
`approved_snapshot`, `environment` y `explicit_development_grant` —**`phase2_digest` ya no está entre ellas**—. Es
decir: **la autoridad sigue sin abrirse** y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, pero la condición de
linaje dejó de ser la que la cierra, porque la Enmienda 8 quedó certificada.

**No se tocan aquí.** Son las pruebas afectadas por el cambio de estado que el mandato asigna a las otras líneas, y
conservar sus controles negativos es parte de ese encargo. Queda medido que **este candidato no añade ni una sola
falla**: el mismo bloque da el mismo conjunto de 9 antes y después.
