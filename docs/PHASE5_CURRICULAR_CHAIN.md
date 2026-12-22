# La cadena curricular completa, la verificación documental humana y los candidatos docentes (2026-12-22)

**Estado: implementado y verificado experimentalmente. Ningún marco aprobado, ningún documento verificado, ningún
caso autorizado, ninguna validación educativa.** Rama `phase-5-curriculum`. Decisiones propuestas: `FD-CURR5-01` a
`FD-CURR5-20`. Paquete `curricular_chain/`; arnés `test_curricular_chain_analysis.py`; pruebas
`test_curricular_chain.py` (**40**, verdes con la vista previa de certificación, pedida dos veces). Deuda: `TD-420`
a `TD-427`.

Encargo docente del 2026-12-22, literal:

> «Continúa construyendo una **arquitectura curricular independiente de la especialidad**. La estructura debe
> permitir: **documento oficial → competencia → comportamiento observable → oportunidad clínica → evidencia del
> Management Trace → retroalimentación formativa**.»
>
> «Para **Medicina Interna**, prioriza los documentos oficiales de **ACGME**. Para **Hospital Medicine**, utiliza un
> marco independiente basado en los documentos oficiales de **SHM**. **Prepara la verificación documental humana
> indicando exactamente qué PDF, versión, página y competencia necesitamos comprobar.**»
>
> «Continúa con: marcos curriculares configurables; vinculación de competencias por nivel de formación;
> **generación de casos sintéticos**; **variantes clínicas de casos existentes**; **propuestas de casos originales
> basadas en necesidades curriculares**; **interfaces exclusivamente docentes para revisar candidatos**;
> retroalimentación formativa sustentada en evidencia.»
>
> «Puedes generar nuevas narrativas clínicas **como candidatos no aprobados**, dejando explícito qué requiere
> revisión. **No confundas la aprobación para desarrollo formativo con la validación educativa ni con la
> autorización para evaluación sumativa.**»

---

## 1 · La cadena, ejecutable de punta a punta y con el estado de cada eslabón

Seis eslabones, los seis que el encargo nombra y en su orden. Cada uno dice **qué módulo lo posee** y **quién puede
suministrarlo**, y cada uno tiene **su propio estado** — resuelto, declarado ausente o rechazado por una compuerta.
De los seis, cinco se **leen** de donde ya estaban; el único que esta línea añade es el último.

| eslabón | lo posee | estado en la corrida completa |
|---|---|---|
| `OFFICIAL_DOCUMENT` | `competency_mapping.SOURCES` / `curricular_program.declare_document` | resuelto |
| `COMPETENCY` | `curricular_registry.<programa>()` | resuelto |
| `OBSERVABLE_BEHAVIOR` | `curricular_behaviors` (a través de las vinculaciones del programa) | resuelto |
| `CLINICAL_OPPORTUNITY` | `observation_opportunities.resolve` | resuelto (regla `generation_target`) |
| `MANAGEMENT_TRACE_EVIDENCE` | `clinical_trace.read` + `curricular_behaviors.classify` | resuelto |
| `FORMATIVE_FEEDBACK` | `curricular_chain.formative_feedback` (esta línea) | resuelto, **mostrado a nadie** |

**Corrida de verdad, no descrita.** Un encuentro real de la hemorragia digestiva (`gi_bleed_57m`, semilla 17), por
la ruta real de la página: `app.py` cargado sin la página ni la compuerta de cuentas, el encuentro generado por
`encounter_generator`, y **dos turnos escritos como los escribiría un residente** —el modelo, la prioridad, las
órdenes, lo que espera y lo que reevaluará— ejecutados por el lector congelado, la tubería de órdenes y el motor
heredado. De ahí sale el registro determinista, y de él la lectura de los tres comportamientos observables de la
competencia.

**Y las cuatro respuestas distintas, que es lo que hace legible la verde.** La **misma** llamada devuelve:

| caso | primer eslabón sin resolver |
|---|---|
| la competencia que el encuentro ofrece por construcción (`R2-05`) | **ninguno**: la cadena sale entera |
| una competencia que **este** encuentro no ofrece (`R1-04`) | `CLINICAL_OPPORTUNITY` |
| Medicina Interna, documento sin verificar | `OFFICIAL_DOCUMENT` |
| Hospital Medicine, documento sin verificar | `OFFICIAL_DOCUMENT` |
| sin nombrar ningún encuentro | `CLINICAL_OPPORTUNITY` |

Un documento rechazado **rechaza con él** los tres eslabones que leerían un encuentro, y cada uno dice que lo
rechaza el primero (`refused_by`): no se evalúan a su espalda. Los dos que **no** leen un encuentro —la competencia
y los comportamientos— siguen resolviéndose, porque una declaración se puede leer aunque su documento no esté
verificado. Y una evidencia que el registro lleva para una competencia que el encuentro no ofrecía se reporta como
**incidental** (decisión D-6), con el rechazo al lado y no en su lugar.

### 1.1 · Independiente de la especialidad, medido en dos direcciones

No basta con decirlo. Primera dirección: la **misma** llamada resuelve los **tres** programas declarados —
`emergency_medicine`, `internal_medicine`, `hospital_medicine` —, cada uno con su clave de especialidad y con el
estado que le corresponde, sin que ninguno tenga una rama propia. Segunda: **ningún** módulo del paquete contiene
una clave de especialidad como literal, medido sobre el AST, así que no puede haber una rama escondida. Una
especialidad se añade donde ya se añadía: con una declaración del registro, que es lo que el ciclo anterior midió
que costaba.

### 1.2 · La retroalimentación formativa: compuesta, no redactada

Una línea por comportamiento observable, y cada línea es la **frase declarada de su estado** —uno de los cuatro de
`curricular_behaviors`— con las palabras del propio comportamiento y los campos que su vinculación nombra dentro, y
la **evidencia citada del registro** al lado, con su paso, su campo y su procedencia. Es composición, la misma
disciplina de la narrativa sintética: **0 llamadas de modelo**.

Lo que no puede contener se **mide** sobre el texto compuesto, con la lista del propio repositorio
(`clinical_trace.FORBIDDEN_MODEL_CLAIMS`) más las palabras que convertirían una lectura en un veredicto: 31
términos, **0 encontrados**. El control en la otra dirección va con él: una línea falsificada que diga «should have»
se marca.

No hay total, ningún conteo que sume a nada y ninguna frase sobre la persona. **Y no llega a nadie**: ningún marco
está aprobado como marco de lectura formativa, así que `may_be_shown` es `False` para los tres programas declarados
y la estructura lo dice donde está la retroalimentación, nombrando la decisión pendiente (`E-C1`).

## 2 · La verificación documental humana: qué PDF, qué versión, qué página y qué competencia

El documento es `docs/PHASE5_DOCUMENT_VERIFICATION_CHECKLIST.md`, **generado** por `render_all()` y comparado byte
a byte por una prueba. Candidato por candidato, las cuatro columnas que el encargo pide, más la firma y las trampas
que la recopilación ya dejó escritas.

**Lo que esta lista añade sobre los seis pasos del ciclo anterior**, que estaban declarados y no listados:

* el **archivo**, no sólo la URL: `internalmedicinemilestones.pdf`, `InternalMedicineSupplementalGuide.pdf`,
  `epa-guide-internal-medicine-v2-e.pdf`, `epa-guide-general-internal-medicine-e.pdf`, `jhm012040283.pdf`;
* que **«la página» son dos respuestas** —la convención y la página bajo ella—, y por qué: en la fuente de Urgencia
  que este repositorio ya verificó, el **mismo** elemento del hito es la página **7** del PDF y la página **1** de
  la hoja impresa, y así lo escribe su propia localización;
* **qué competencia localizar primero**: la que nombre `reasoning.problem_representation`, porque es el campo que
  el léxico compartido vincula para «el modelo de trabajo antes de actuar», es lo primero que el registro
  determinista lleva de una decisión, y el marco de referencia ya tiene una competencia vinculada a él — así la
  primera competencia localizada de un documento nuevo se puede comparar con una que funciona;
* un **ejemplo resuelto**, leído de `competency_mapping` y no copiado: la fuente de ACGME de Urgencia con cada
  celda llena, incluidas las dos respuestas de la página, el nivel que el documento describe y su alcance («no
  level is assigned»).

Los campos exigidos salen del **validador** (`curricular_program.DOCUMENT_FIELDS`), no de la lista: si el validador
cambia, la lista cambia con él y la prueba de bytes lo dice. Medido hoy: **5** candidatos, **5** filas
`AWAITING_A_PERSON_WITH_THE_DOCUMENT`, **0** campos suministrables por máquina, **0** candidatos declarables. Lo que
falta en los cinco es lo mismo: `version` de la portada, `verified_on`, `verified_by` y `page_convention`.

**No se descargó nada, no se abrió ningún PDF y no se tocó la red**, medido sobre el AST.

## 3 · La vinculación por nivel de formación: son **dos** ejes, y uno de ellos está donde nadie llega

El encargo pide la vinculación por nivel «que hoy existe en Urgencia (1–3) y no en las otras». Medido, hay **dos
ejes distintos**, y `curriculum.py` ya lo dice en sus primeras líneas («ACGME milestone levels and Royal College
stages are not PGY years»):

| eje | qué es | Urgencia | Interna | Hospital Medicine |
|---|---|---|---|---|
| `TRAINING_YEAR…` | el año de formación que **este repositorio** asigna, leído de `curriculum` | **1, 2, 3** | ninguno | ninguno |
| `THE_LEVEL_OR_STAGE_THE_OFFICIAL_DOCUMENT_DESCRIBES` | el nivel o la etapa que describe el **documento** | 2, 3, 4, *Foundations of Discipline*, *Core of Discipline* | ninguno | ninguno |

El segundo **nunca se asigna a nadie**: cada cita que lo lleva lleva también «One element of the milestone, where
its level describes it; **no level is assigned**».

**Hallazgo material.** Las únicas competencias cuyo mapeo registra ese nivel son **`R1-03`, `R1-04` y `R2-01`** —
**3 de 11**—, y son exactamente las tres que corren en el motor heredado y que `curriculum.assignable_challenges`
**retira de la asignación automática**. Las otras **8** no registran ninguno. El eje del documento existe, y existe
donde ningún residente llega.

**Qué haría falta para los dos marcos provisionales**: no es una convención que este repositorio pueda elegir. El
nivel de un documento de hitos se lee del documento, como su convención de páginas, y por eso es el paso `V5` de la
verificación y no una fila que se pueda rellenar aquí.

## 4 · Los candidatos: tres clases, no tres grados

| clase | candidato | elementos | reusados literalmente | casos que reusa | fisiología |
|---|---|---|---|---|---|
| `SYNTHETIC_COMPOSITION` | `synthetic_pneumonia_61f_candidate_v1` (del ciclo anterior, intacto: digesto `f59977bda44354b8…`) | 17 | 16 | `pneumonia_46f`, `pneumonia_83m` | 7 copiados / 13 en rango |
| `CLINICAL_VARIANT` | `variant_gi_bleed_72f_low_pressure_candidate_v1` | 17 | 16 | **`gi_bleed_72f` sólo** | 15 copiados / 5 en rango |
| `ORIGINAL_PROPOSAL` | `original_gi_bleed_64m_pressure_flow_perfusion_candidate_v1` | 17 | 16 | `gi_bleed_57m` **y** `gi_bleed_72f` | 8 copiados / 12 en rango |

**La variante clínica** es el **mismo paciente** de un caso del banco llegando distinto: toda su narrativa es de ese
caso, y su presentación sale de la plantilla **idéntica byte a byte** a la del caso de origen, porque la edad y el
sexo no cambian. Lo que cambia es un eje declarado, la llegada: sistólica, diastólica, frecuencia y relleno pasan al
extremo bajo de la envolvente que su propia familia ya muestra. Por eso la pregunta que le pone a quien revisa es
estrecha y afilada: ¿la narrativa reusada sigue describiendo a un paciente que llega así?

**La propuesta original** sale de una necesidad **medida**, no de una familia que apetecía extender (ver §5). Y
compone de **los dos** casos de la familia, que la familia de neumonía no permitía: allí la compuerta de la voz lo
impedía (`TD-363`), aquí las dos historias las cuenta el paciente.

**Lo que cada candidato requiere revisión** va con él, ítem por ítem y en sus propios términos: seis clases de ítem
—narrativa, llegada, consistencia donde las compuertas no miran, enseñanza, oportunidad y pluralidad—, **8** ítems
en cada uno de los dos nuevos y 6 en el del ciclo anterior. Ninguno es un defecto y ninguno se resuelve aquí.

**Hallazgo material: la compuerta de antecedentes rechaza la lista del propio caso.** La compuerta acepta un
antecedente declarado sólo cuando alguna frase reusada lo nombra **literalmente**; los casos de esta familia
declaran «previous peptic ulcer» y «osteoarthritis» mientras sus historias dicen «I had a stomach ulcer years ago
and have arthritis» —las palabras del paciente, no la etiqueta codificada—. Medido: con la lista del caso del que
la variante copia **todo**, la composición se rechaza; con la lista vacía, la misma composición pasa. Así que los
dos candidatos nuevos declaran la lista vacía, **y eso está en lo que requiere revisión**, porque una lista vacía no
es lo que ese paciente tiene (`TD-421`). El arnés del ciclo anterior **no se tocó** y sus conteos publicados siguen
siendo los suyos.

**La prohibición del encargo, contestada sobre los dos candidatos nuevos** con tres medidas, corriendo el lector
congelado y el motor heredado:

1. **hay más de una secuencia** — A `[[fluid, blood], [ppi, consult]]` y B `[[ppi, consult], [fluid, blood]]`: las
   **mismas** clases de orden en orden distinto;
2. **llegan al mismo sitio** — 6 mmHg de sistólica y 0,5 s de relleno de distancia;
3. **el motor distingue** — C, sólo cristaloide, se separa **16 mmHg y 1,5 s**, mucho más de lo que se separan A y B
   entre sí.

Los dos candidatos dan las mismas tres cifras, lo que era de esperar: comparten familia y sus llegadas difieren
poco. Las categorías propuestas de cada manejo son **autoradas**: no son de la persona docente, no son del
residente y no son un puntaje. Y el estado de las corridas es
`RUN_ON_THIS_CANDIDATE_AND_NOT_REVIEWED_BY_FACULTY`.

## 5 · Las necesidades curriculares, medidas

| medición | resultado |
|---|---|
| competencias del marco de referencia | **11** |
| sin **ningún** contexto clínico declarado | **3** — `R1-03`, `R1-04`, `R2-01` |
| ¿son exactamente las que la asignación automática retira? | **sí** (`curriculum.LEGACY_ENGINE_CHALLENGES`) |
| familias alcanzables desde **una sola** competencia | **5** — asma, bradicardia, hemorragia digestiva, opioide, cólico renal |
| familias que **ninguna** competencia declara | 0 |
| competencias para las que **algún caso del banco** declara una oportunidad de observación | **0**, sobre **31** casos |

La necesidad que la propuesta original responde es la que **este repositorio ya escribió**: `curriculum.py` retira
esas tres de la asignación automática porque corren en el motor heredado PS001, y dice de su código que «se
conserva para la migración que volvería a expresar su escenario sobre el núcleo común». `R2-01` —«Distinguish
pressure, flow, and perfusion»— se propone en la hemorragia digestiva porque es la única familia donde este
repositorio ya corrió **y revisó** manejos alternativos, y porque es donde la etapa 3B halló que la presión, la
frecuencia y el relleno se separan en la transfusión, que es la distinción que la competencia nombra.

**Y un caso no cierra esa necesidad por sí solo**, lo que la propuesta dice de sí misma: haría falta además una
decisión docente que declare esa familia contexto clínico de la competencia y una decisión sobre el motor heredado.
Ninguna se toma aquí, y el caso no las toma por existir.

## 6 · La interfaz exclusivamente docente (`TD-365`)

`TD-365` decía el problema entero: el candidato generado no está en `clinical_cases.FAMILIES`, no es un candidato de
revisión, no está en el banco de evaluación y `variant_by_id` **levanta** al pedírselo — que es lo que el encargo
pide, y a la vez significa que **ninguna persona docente puede verlo en el simulador**. Esta página lo cierra **sin**
lo que `TD-365` advertía: no registra nada en ninguna parte y **`clinical_cases.py` no se tocó**.

**Cómo está apagada.** Una sola búsqueda en el entorno. Con `MRS_CURRICULUM_CANDIDATE_REVIEW` ausente —todo
despliegue ordinario, el primer piloto, toda prueba que no lo nombre— el módulo **no se importa**. Nombrada, se
decide antes de dibujar nada y **falla cerrado**: nueve configuraciones medidas y **una sola** habilita.

| configuración | ¿entra? |
|---|---|
| bandera ausente | no, y **no evalúa ninguna condición** |
| bandera que no es exactamente `on` | no |
| bandera nombrada en Streamlit Secrets | no |
| otro entorno docente o el piloto nombrados en el mismo proceso | no |
| contraseña compartida (sin cuentas individuales) | no |
| cuenta de residente, o ninguna cuenta | no |
| Streamlit Community Cloud | no |
| configuración completa y cuenta docente | **sí** |

A un residente, **una frase** y ninguna condición nombrada; a una cuenta docente con la configuración incompleta,
las razones. Medido en las dos direcciones.

**Qué dibuja**, con la compuerta abierta: 100 elementos, 18 129 caracteres. Las necesidades medidas, el candidato
elegido con su clase y su digesto, lo que un residente leería —sin el diagnóstico, que está en el bloque docente—,
la procedencia elemento por elemento, la llegada con el rango que la familia muestra, las cinco compuertas con lo
que **no** pueden comprobar, la oportunidad que **propone** y no declara, lo que requiere revisión, los seis
eslabones de la cadena para su competencia, la lista de verificación y dónde **no** está el candidato.

**Qué no hace nunca.** Registrar un candidato, crear un intento, tocar la puntuación, mostrar una lectura del
encuentro de nadie, nombrar un nivel, ni guardar las palabras de quien revisa. Las notas viven en la sesión del
navegador y el acta se copia; la página lo dice donde se escriben.

**Hallazgo material: un Streamlit de mentira no encuentra todo.** Dibujada sobre el Streamlit anotador, la página
pasaba. Dibujada sobre el **real** (`AppTest`), levantaba `ArrowInvalid`: Streamlit dibuja una tabla a través de
pyarrow, que rechaza una columna que mezcle un número con una palabra —la llegada tiene `94` y `Cool`— o que lleve
una lista —los campos que faltan de una fila de la lista de verificación—. Cada celda se convierte a texto antes de
entregarla, y una prueba **renderiza la página en el Streamlit real**: sin excepción, 1 selector con los tres
candidatos, 6 campos de nota, 1 botón y 7 746 caracteres de texto además de las tablas.

**La pantalla vigente, preservada, medido.** Con la compuerta apagada, los **16** pasos del perfil del encuentro
clínico dan **1 030 214** caracteres de texto visible **idénticos carácter por carácter** a los de `86ba95f`
(sha256 `7126fc90c58e1d64a84d9e0b7ca3ecbc04dcc67f13ba24443188da869ae2c566` en los dos lados), con el estado clínico
y los eventos de cada paso iguales y **0** hechos clínicos visibles nuevos. Las **776** rutas que difieren son
identificadores aleatorios y relojes de pared, y el conjunto es **exactamente el mismo** cuando se compara el base
consigo mismo: 23 familias de ruta en los dos informes, ninguna propia del candidato.

## 7 · La verificación

| qué | resultado |
|---|---|
| nivel 1 del ejecutor, con la vista previa pedida **dos veces** (variable `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` **y** plugin `-p test_core_certification_preview`), sobre nueve archivos de prueba | **207** pruebas, **0** fallas, **0** errores, **0** omitidas, `ok: true`, huella `963fa34f…` |
| `test_curricular_chain.py` sola | **40** pruebas verdes |
| `python3 run_regressions.py` sobre el candidato final | **56/56** guiones de regresión activos (10 retirados, no corridos) |
| `test_integration_cost.py` | **46** verdes, sin regenerar el documento |
| censo de módulos raíz de la aplicación | **351**, sin cambio |
| equivalencia ANTES/DESPUÉS con la compuerta apagada | **16** pasos, **1 030 214** caracteres de texto visible idénticos, mismo sha256, estado clínico y eventos iguales, **0** hechos clínicos visibles nuevos; las **776** diferencias son exactamente las del control contra sí mismo (23 familias de ruta, ninguna propia del candidato) |
| aislamiento de la corrida | autoprueba de red bloqueada en los tres destinos, **0** intentos bloqueados (ninguno se hizo) |
| coste | **0** llamadas de modelo, **0** de red, **0** de gasto, sobre el AST de los cinco módulos |

**Lo que no se verificó:** la apariencia de la página encendida en un navegador (`TD-426`), y nada de esta línea se
validó clínica ni educativamente, porque no es lo que esta línea hace.

## 8 · Lo que esta línea no hizo

Sin aprobar ningún marco, sin verificar ningún documento, sin promover ningún estado, sin declarar ninguna
oportunidad, sin registrar ningún caso, sin ninguna lectura curricular que puntúe, sin ninguna evaluación sumativa y
**sin ninguna validación educativa**; sin tocar `clinical_core/`, el lector, `clinical_cases.py`, `family_parser.py`,
`validation/`, los baselines, las concesiones, las instantáneas ni ningún registro sellado de `docs/revision/`; sin
cambiar el arnés ni los conteos publicados del ciclo anterior; sin tocar lo que ve el residente; sin persistencia;
sin puntaje; sin IA, sin red y sin gasto —**0** llamadas de modelo, **0** de red, **0** de gasto, medidas sobre el
AST de los cinco módulos de esta línea—; sin iniciar el piloto; sin despliegue a residentes;
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

**Y el documento generado del coste de integración no se movió.** `TD-367` dice que cualquier módulo raíz nuevo lo
invalida; los dos módulos nuevos de esta línea llevan prefijo `test_`, que `application_modules` excluye, y el resto
va en un **paquete**, que no se recorre. `test_integration_cost.py` pasa (**46**) sin regenerar nada.
