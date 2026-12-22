# Interna / Hospital Medicine: qué falta exactamente, medido

**Fecha:** 2026-12-21 · **Rama:** `phase-3-internal-medicine-2` · **Decisiones propuestas:** `FD-IM2-01` a
`FD-IM2-09` · **Deuda:** `TD-210`, `TD-211`, `TD-212`.
**Código:** `curricular_internal_medicine.py` · **Pruebas:** `test_curricular_internal_medicine.py` (**27**, todas
verdes).

Qué es: llevar el marco curricular de **Interna / Hospital Medicine** lo más lejos que puede llegar **sin** verificar
documentos que nadie ha abierto y **sin** afirmar currículo que nadie aprobó. Tres mediciones y ninguna declaración
de competencia.

**Nada de esta línea aprueba, promueve ni verifica nada.** El programa sigue
`PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM`, sigue sin poder leer la evidencia de ningún encuentro real, y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No se abrió ningún documento, no se usó la red y no se llamó a
ningún modelo.

---

## 1. Qué falta exactamente para que el marco deje de ser provisional

### 1.1 Los cinco candidatos, y lo que le falta a cada uno — medido con el validador del repositorio

No es una lista escrita de memoria: cada candidato de `docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md` se empuja por
`curricular_program.declare_document` con exactamente lo que la recopilación publicada sabe de él, y **el rechazo que
devuelve es la lista**. Si los campos exigidos cambian, la respuesta cambia con ellos.

| | Candidato | Conocido de la página pública | **Falta** (medido) | ¿Puede suplirlo una máquina? |
|---|---|---|---|---|
| 1 | ACGME · *Internal Medicine Milestones (2.0)* | organización, título, URL, especialidad | `verified_on`, `verified_by`, `page_convention` | **no**, los tres |
| 2 | ACGME · *Supplemental Guide* | ídem | los mismos tres | **no** |
| 3 | Royal College · *EPA for Internal Medicine* | ídem | los mismos tres | **no** |
| 4 | Royal College · *EPA Guide: General Internal Medicine* | ídem | los mismos tres | **no** |
| 5 | SHM · *Core Competencies in Hospital Medicine* | ídem | los mismos tres | **no** |

- **5** candidatos declarados, **0** declarables hoy, **0** campos que una máquina pudiera suplir.
- La medición **reproduce** lo que §2 de la recopilación ya afirmaba en prosa («falta exactamente lo mismo en los
  cinco: quién lo verificó, cuándo, y la convención de páginas»). La prueba comprueba las dos cosas: el conjunto
  medido y la frase publicada.
- **Control**: suplidos esos tres campos, `declare_document` **acepta** la declaración — y la declaración aceptada
  **sigue** `NOT_VERIFIED` y sigue sin poder leer evidencia. El rechazo es de esos tres campos y de nada más, y
  levantarlo no verifica nada.

### 1.2 Hallazgo material: el validador no distingue una portada de una página web

`declare_document` sólo exige que `version` sea una cadena no vacía, y «implementación 1 de julio de 2021» copiado de
la página pública de ACGME lo es. La política del Royal College dice que **el código de versión y la fecha están en la
portada**, y la edición internacional de ACGME lleva otra fecha: ninguna de esas dos trampas la puede ver el
validador. Lo único que hoy separa una versión copiada de la web de una leída del documento son `verified_by` y
`verified_on`, que sí se exigen y que **nadie puede firmar sin tener el documento delante**.

Por eso la condición «la portada fue leída» **no se mide con el validador**, sino sobre un campo declarado
(`version_from_the_cover_page`, hoy `None` en los cinco). `TD-210`.

### 1.3 Las ocho condiciones, con quién puede satisfacerlas

| Condición | Quién | Cómo se mide | Hoy |
|---|---|---|---|
| **C1** se elige **un** documento oficial entre los candidatos | decisión docente / del programa | `candidates()` | **bloquea** |
| **C2** se lee la **portada**: organización, título y versión del documento mismo | persona con el documento | campo declarado (§1.2) | **bloquea** |
| **C3** se registra la **convención de páginas** | persona con el documento | `declare_document` | **bloquea** |
| **C4** la verificación va **firmada y fechada** | persona con el documento | `curricular_sources._document_state` | **bloquea** |
| **C5** al menos **una competencia localizada**, con su código, su etiqueta, su página y un comportamiento observable en las palabras del documento | persona con el documento | `declare_competency` | **bloquea** |
| **C6** la declaración lleva `VERIFIED` | **no es trabajo**: se sigue de las otras, y C4 la hace imposible de escribir sin firma y fecha | `curricular_program.may_read_evidence` | **bloquea** |
| **C7** los comportamientos **vinculan** o quedan como huecos declarados | **una máquina** | `curricular_behaviors.match` / `curricular_program.build` | **satisfecha** |
| **C8** una decisión docente **aprueba una lectura** (formativa; y, aparte, como instrumento) | decisión docente | `may_be_read_formatively` / `may_assess_competence` | **bloquea** |

**7 de 8 bloquean. De las siete, ninguna la puede cerrar una máquina**: cuatro necesitan a una persona con el
documento delante, dos son decisiones docentes y una es una declaración que sólo puede seguirse de las demás. La
única que una máquina podía cerrar —C7— **ya estaba cerrada y no necesitaba construir nada**: el camino de
vinculación existe desde FD-CT-18 y esta línea lo midió sobre el lado del registro.

**Control de que esas condiciones leen datos vivos y no están cableadas a «no»**: con un programa de reemplazo de la
propia prueba —que no es una declaración de Interna y nunca sale de la prueba— C4, C5, C6 y C8 **se invierten** y sólo
quedan bloqueando C2 y C3, que son las dos que exigen tener el documento.

---

## 2. La estructura, completada hasta donde llegan las fuentes ya verificadas

### 2.1 El lado del registro: 11 huecos, derivados y no escritos a mano

La propuesta de mapeo de `FD-IM-02` va **al revés** a propósito: parte de lo que el simulador sabe registrar para que
quien lea el documento oficial escriba enfrente la competencia. Esa tabla queda ahora **derivada y comprobable**: un
hueco por cada campo del registro que el **léxico compartido** (`curricular_behaviors.BEHAVIOR_LEXICON`, el mismo que
vincula Urgencia) puede vincular, cada uno validado contra un campo real de un paso de la traza.

| | Campo del registro | Conducta o contexto |
|---|---|---|
| 1 | `reasoning.problem_representation` | conducta |
| 2 | `reasoning.rationale` | conducta |
| 3 | `reasoning.preservation_goal` | conducta |
| 4 | `priority` | conducta |
| 5 | `expected_by_resident` | conducta |
| 6 | `action.orders` | conducta |
| 7 | `reassessment.resident` | conducta |
| 8 | `reassessment.timing` | conducta |
| 9 | `observed.changes` | **contexto, nunca conducta** |
| 10 | `observed.events` | **contexto, nunca conducta** |
| 11 | `available_information.visible_at_the_decision` | **contexto, nunca conducta** |

**8 de conducta y 3 de contexto.** Un hueco que sólo lee contexto puede llevar lo que el encuentro **puso delante**
del residente, nunca evidencia de su propia conducta, y los dos no son intercambiables.

Que la estructura está **derivada** se mide en las dos direcciones: añadir una entrada al léxico la cambia, y una
entrada del léxico que nombre algo que no es campo de un paso **falla en voz alta** en vez de convertirse en hueco.

### 2.2 Hallazgo material: la tabla publicada se queda corta en cuatro campos

La tabla de `FD-IM-02` §3 nombra **7** campos del registro; el léxico compartido vincula **11**. Faltan en la tabla, y
están en el registro:

- `reasoning.rationale` — la justificación del propio residente, registrada en cada decisión y mostrada como
  «Rationale» en la pantalla;
- `reasoning.preservation_goal` — la restricción que el residente declara aparte de la mejoría que busca;
- `observed.events` — contexto;
- `available_information.visible_at_the_decision` — contexto.

**Tres** de las cuatro entraron al léxico el **2026-12-21**, con el cierre de huecos de Urgencia, después de que la
tabla se escribiera: antes de ese cambio el léxico nombraba **8** campos y ahora nombra **11** (comprobado sobre el
commit anterior de `curricular_behaviors.py`). La cuarta, `observed.events`, ya estaba y la tabla la omitió igual.
**Rellenar la tabla tal como está publicada declararía de menos lo que este simulador ya sabe registrar.** No se corrige la tabla aquí: se mide la diferencia para que quien la rellene lo haga contra el registro
de hoy. `TD-211`.

### 2.3 El lado de la competencia: cero, y por qué

Las **tres** fuentes que este repositorio tiene verificadas (`competency_mapping.SOURCES`) son documentos de
**Medicina de Urgencia**: *Emergency Medicine Milestones* de ACGME, *Emergency Medicine EPA Guide* y *Pathway to
Competence: Emergency Medicine* del Royal College. Medido sobre esa tabla: **ninguna** es de Interna u Hospital
Medicine.

Por eso **esta línea declara 0 competencias** de la especialidad. Una competencia que sólo pudiera declararse citando
uno de los cinco candidatos no verificados **no se declara**: queda nombrada como hueco con su fuente pendiente.

### 2.4 La tabla de huecos — 14 filas, cada una con su fuente pendiente

| Hueco | Qué falta | Fuente pendiente | Quién puede cerrarlo |
|---|---|---|---|
| `THE_OFFICIAL_DOCUMENT` | el documento mismo, elegido y verificado | el documento oficial, no obtenido ni verificado | persona con el documento |
| `COMPETENCY_FOR::<campo>` × **11** | la competencia y el comportamiento observable, en las palabras del documento, que ese campo del registro llevaría — y en los tres de contexto, **nunca como conducta del residente** | el mismo | persona con el documento |
| `THE_TRAINING_LEVELS` | a qué nivel de formación pertenece cada competencia. Urgencia los toma del `year` del propio currículo; esta especialidad no tiene documento de donde tomarlos, así que **no declara ninguno** | el mismo | persona con el documento |
| `SHARED::reflection` | la reflexión posterior al encuentro es otra capa del intento, escrita después del cierre: no es una decisión del encuentro y el registro no la lleva | **no** este documento: una decisión sobre qué lleva el registro | decisión docente |

Cuál de los cinco candidatos es **el** documento **no se decide aquí**: elegir no es medir.

---

## 3. La barrera, medida en las dos direcciones

### 3.1 Lo que se comprueba

- El programa provisional **se rechaza** en la puerta del registro (`framework_for`), en la del constructor
  (`framework_of` → `curricular_sources.read`) y en la del almacén, donde una lectura se convierte en evidencia
  persistida junto al intento: allí el rechazo ocurre **antes** de la transacción que escribiría la fila.
- El programa de **Urgencia sí** lee, en los **tres** niveles que declara (1, 2 y 3), con criterios no vacíos.
- **Aislada la causa**: dos marcos idénticos hasta en los identificadores de sus criterios y en los campos que leen,
  distintos **sólo** en si alguien verificó el documento. El verificado lee; el otro se rechaza.

### 3.2 Hallazgo material: para el marco provisional hay **dos** barreras y cada una protege sola

Neutralizar la compuerta (`curricular_sources.may_read_evidence`) **no** abre la brecha: `curricular_view.interpret`
rechaza el mismo marco, porque `framework_of` siempre emite `may_read_evidence: False` y el lector de la capa de
lectura rechaza un `False` explícito.

La brecha se mide, entonces, sobre la **otra** forma: un marco que **nombra** un documento curricular y **no dice
nada** de su verificación —lo que era toda declaración antes de `FD-CURR-01`—. Ahí `curricular_view.interpret` **sí**
lo deja pasar (el residuo declarado de `TD-195`, medido y no supuesto) y la compuerta es lo único que lo rechaza. Con
la compuerta neutralizada, ese marco **lee un encuentro real y reporta evidencia en cada criterio**.

### 3.3 Comprobación de mutación: la prueba falla si alguien quita la barrera

No es una afirmación: se quitó, se corrió y se restauró.

| Mutación | Resultado |
|---|---|
| ninguna (candidato publicado) | **27 pasan** |
| `curricular_sources.may_read_evidence` devuelve siempre `True` | **7 fallan**, 20 pasan |
| la comprobación de `curricular_view.interpret` desactivada | **2 fallan**, 25 pasan |

La segunda mutación falla también `test_f4`, porque los bytes de `curricular_view.py` están dentro de la huella del
registro publicado del ejemplo: es exactamente la razón por la que `FD-CURR-06` no puso la compuerta ahí, ahora
medida desde el otro lado.

---

## 4. El costo de adaptabilidad, vuelto a medir

`curricular_registry.adaptability` ya respondía «una declaración». Se vuelve a medir sobre una **sonda**: una
**tercera** especialidad declarada por el mismo camino, en las dos direcciones.

| Sonda | Estado del documento | ¿Puede leer? | Resultado |
|---|---|---|---|
| sin verificación (lo honesto para un documento que nadie abrió) | `NOT_VERIFIED` | no | **rechazada** en la compuerta |
| con verificación **firmada y fechada** | `VERIFIED` | sí | **lee** 1 criterio de una traza real |

**Sigue costando una declaración**: la misma `declare_document` / `declare_competency` / `build`, el **mismo** léxico
(la sonda vincula 1 de 1 comportamiento por él), la misma capa de lectura y el mismo registro. **Ningún módulo del
simulador cambió** para la sonda, no hay segundo léxico, ni segunda capa de lectura, ni cambio del registro.

### 4.1 Lo que esta línea añadió, dicho sin adornos

Un módulo (`test_curricular_internal_medicine_analysis.py`, 551 líneas) que **no declara currículo**
*(renombrado en el merge del 2026-12-22: se publicó como `curricular_internal_medicine.py` y, al ser un módulo
raíz sin el prefijo `test_`, entró en el censo de módulos de la aplicación y movió un conteo que un registro
sellado fija —medido: 316 contra 317—. Es un arnés de medición que sólo lee, así que toma el prefijo que ya
usan los demás arneses y el registro sellado no se reescribe)* y un archivo de pruebas (440
líneas). **Cero** competencias, **cero** comportamientos, **cero** entradas de léxico, **cero** marcos. Más un cambio
aditivo de una clave en `curricular_registry.adaptability` (§4.2). La frase «una declaración y ningún módulo
cambiado» **sigue siendo cierta para añadir una especialidad**; lo que costó un módulo fue **medir qué le falta** a
una especialidad para dejar de ser provisional, que es otra cosa y conviene no confundirla.

### 4.2 Hallazgo material: los conteos de un programa provisional son conteos de una muestra

`adaptability()` ponía **11 / 33 / 29** (Urgencia) y **1 / 3 / 3** (Interna) uno al lado del otro. El segundo juego es
de una **muestra escrita para la prueba de adaptabilidad**, y lo decía sólo en una cadena de estado que hay que
decodificar. Ahora cada programa lleva, **donde están los números**, `counts_are_of`:
`COUNTS_OF_A_VERIFIED_OFFICIAL_DOCUMENT` o
`COUNTS_OF_A_SAMPLE_WRITTEN_FOR_THE_ADAPTABILITY_TEST_NOT_OF_A_CURRICULUM`. Es el **único** cambio de esta línea
fuera de archivos nuevos, es aditivo y no cambia ningún conteo.

---

## 5. Contradicción señalada, no resuelta

`docs/ROADMAP_INTEGRAL.md` dice **8** comportamientos de Urgencia sin vincular en §3.1 («Afinar la vinculación de los
8 comportamientos…») y **4** en §4 («los **4** huecos que quedan en Urgencia»). Medido hoy sobre la rama: **33
comportamientos, 29 vinculados, 4 huecos**; el cierre de huecos del 2026-12-21 movió el número y §3.1 quedó atrás.
Como son dos afirmaciones del mismo documento y una está desactualizada, **se señala y no se reescribe**: corregirla
es una línea, y pertenece a quien mantenga el roadmap. `TD-212`.

El encargo de esta línea también traía «25 vinculados, 8 huecos» como estado actual: en la cabeza de
`phase-2-amendment-5-common-mechanisms` es **29 / 4**.

---

## 6. Lo que no se hizo

- **No se abrió ni se leyó** ninguno de los cinco documentos candidatos; no se usó la red; no se descargó nada.
- **No se declaró** ninguna competencia, ningún comportamiento ni ninguna localización de Interna u Hospital
  Medicine, y no se escribió contenido curricular de la especialidad en el repositorio.
- **No se promovió** el programa: sigue provisional y sigue sin poder leer la evidencia de ningún encuentro real.
- **No se aprobó** ningún marco, ni para lectura formativa ni como instrumento de evaluación: los dos programas
  siguen `NOT_APPROVED_FOR_ASSESSMENT`.
- **No se generó** ningún caso ni se llamó a ningún modelo.
- **No se tocó** `clinical_core/`, el lector, los baselines, `validation/`, ningún registro sellado de
  `docs/revision/`, ninguna autoridad, ninguna instantánea, ninguna concesión, la puntuación ni ninguna pantalla.
- **No se cerró** el residuo de `TD-195` (la capa de lectura llamada directamente con un marco que no dice nada):
  cerrarlo exige un registro **sucesor**, que es una decisión docente y arquitectónica. Se midió y se declara.
- **No se rellenó** la tabla de mapeo publicada, y una prueba comprueba que nadie la rellenó sin verificar el
  documento.

---

## 7. Decisiones que esperan

| Id | Decisión | Quién |
|---|---|---|
| `IM2-D1` | **cuál** de los cinco candidatos es el documento oficial de la especialidad — o si son dos, uno de Interna y otro de Hospital Medicine, que son organizaciones y propósitos distintos | docente / programa |
| `IM2-D2` | **quién** abre ese documento y firma la verificación, y en qué fecha: C2 a C5 no avanzan sin esa persona | docente / programa |
| `IM2-D3` | si la tabla de mapeo publicada se amplía a los **11** campos del registro antes de la revisión humana, o se rellena como está y se amplía después (`TD-211`) | docente |
| `IM2-D4` | si se cierra el residuo de `TD-195` con un registro sucesor del ejemplo publicado, o se deja declarado | docente y de arquitectura |
| `IM2-D5` | aprobar una **lectura formativa** de un marco —y, como decisión **distinta** que no se sigue de la primera, aprobarlo como **instrumento de evaluación**— | docente |
