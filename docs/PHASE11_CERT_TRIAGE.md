# Triaje de la certificación técnica de la Enmienda 7 · las 124 fallas, por causa

**Fecha:** 2026-12-30 · **Rama:** `phase-11-cert-triage` · **Candidato:** `105ad5b31c732b45e7b5808fc6d9caa8115d872a`
**Corrida de certificación:** GitHub Actions `52653667866`, vista previa `PHASE2_AMENDMENT_7`, nivel 2, cuatro
fragmentos, `"faltan": 0` en los tres fragmentos con fallas.

Este documento **clasifica**. No repara nada, no relaja ninguna guarda, no excluye ningún nombre, no añade ninguna
excepción y no toca ninguna tolerancia. La Enmienda 7 sigue **`CANDIDATE`** y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
**`False`**. Clasificar no promueve.

Evidencia ejecutable: `test_phase11_cert_triage.py` (15 pruebas) sobre `test_phase11_cert_triage_analysis.py`. Las dos
capas llevan prefijo `test_` y **no mueven** el censo de módulos raíz, que sigue en 370.

---

## 1 · La respuesta, primero

| | pruebas |
|---|---|
| **Hay que repararlas para cerrar la certificación de la séptima** | **121** |
| **Rojas previas o ya declaradas, ajenas a la séptima: su reparación es una decisión aparte** | **3** |

Dicho sin adorno: una corrida con **0 fallas** necesita que se cierren las 124, porque una roja es una roja. Lo que
separa las dos filas es **de quién es la reparación**: las 121 se cierran por la ruta técnica del linaje activo; las 3
son rojas que ya estaban decididas como tales antes de este encargo —dos de ellas con prohibición expresa de tocarlas— y
no se cierran clasificando.

Y, más importante que el reparto: **ninguna de las 124 es un defecto de fisiología de la Enmienda 7.** La compuerta real
—fuera de toda vista y sin vista previa— devuelve `historical_closure_verifies: true`, `active_core_in_lineage: true`,
`active_core_recomputes: true` y una sola condición negada, `active_core_certified`, porque el estado del registro es
`CANDIDATE`. El árbol vivo recomputa **exactamente** el digesto que declara `docs/revision/PHASE2_AMENDMENT_7.json`
(`a6c97f4b…` sobre 154 fuentes). Las 124 dicen que **la corrida de certificación está roja**, no que el linaje lo esté.

**109 de las 124 son una sola causa.**

---

## 2 · Las siete causas

| | causa | clase | pruebas | ¿la cierra esta ruta? |
|---|---|---|---|---|
| **A** | La vista histórica compuesta no lleva las 15 declaraciones de la reparación en cascada | `TD-762` (ampliada) | **109** | sí |
| **B** | La reparación declarada de `TD-597` dejó atrás dos mediciones fijadas | regresión del candidato | **10** | sí |
| **C** | Tres sitios lectores nuevos sin clasificar en el censo del grafo de lectores | regresión del candidato | **1** | sí |
| **D** | La guarda de linaje de la quinta fija a la **sexta** como núcleo activo | regresión del candidato | **1** | sí |
| **E** | El número de línea fijado de la coordenada compartida | previa al candidato | **1** | decisión aparte |
| **F** | El rincón `CENTER_REFERENCE` del resolutor de puntos de perfil (`TD-660`/`TD-680`) | regresión del candidato, **declarada** | **1** | decisión aparte |
| **G** | `test_i6[acs]` (`TD-611`) | previa al candidato, **declarada** | **1** | decisión aparte |

Las tres clases del encargo que quedaron **vacías**, dichas con su razón:

- **ambiental: 0.** Las 124 se reproducen localmente, **idénticas**, en otra máquina y con otro reparto: CI las partió
  en cuatro fragmentos y la corrida local usó un solo proceso en orden alfabético.
- **de reproducibilidad u orden: 0.** Cada uno de los 28 archivos corrido **solo** da exactamente las mismas fallas que
  en la corrida agrupada; la unión de los 28 es el mismo conjunto de 124, byte a byte.
- **parada de autoridad declarada: 0 de las 124.** La parada existe y se puede medir, pero no cae aquí: las pruebas que
  **sí** se detienen por ella son las 37 de `test_mechanism_matrix.py` sin la vista previa, que se **saltan** con el
  mensaje del propio sistema, y la certificación corre con la vista previa justamente para neutralizarla.

---

## 3 · El árbol base elegido, y lo que no se pudo medir en él

**Base: `498b9c7cb68dc107b5d0b1acacca2a4c5d850790`**, padre de `102a9e99` («Abrir la Enmienda 7»): la cabeza
**inmediatamente anterior** a la apertura de la séptima. Es la que separa «lo que rompió la enmienda» de «lo que ya
estaba roto». 127 commits la separan del candidato. Se midió en un worktree aparte, **sin `git stash`**.

**Limitación medida, no supuesta:** los 15 paquetes de etapa **no corren** en esa base. La relectura exponencial que la
reparación en cascada del candidato arregló los deja sin terminar: 200 s sin salida en cada uno, y
`test_clinical_core_lung_water_reference.py` no termina en 300 s en la base contra **6,6 s** en el candidato. Para esos
archivos la comparación con la base **no es posible**, y por eso la causa A se prueba con un control en el candidato y no
con una comparación de árboles.

Lo que **sí** se midió en la base, archivo por archivo:

| archivo | base `498b9c7c` | candidato |
|---|---|---|
| `test_clinical_core_blood_anchors.py` | 13 aprobadas | 1 falla |
| `test_clinical_core_lactate_slice.py` | 13 aprobadas | 1 falla |
| `test_clinical_core_shared_haemorrhage.py` | 30 aprobadas | 1 falla |
| `test_mechanism_matrix.py` | **1** falla (`test_g9`) | 9 fallas |
| `test_phase2_amendment_2_mutants.py` | 18 aprobadas | 1 falla |
| `test_phase2_amendment_2_physiology.py` | 66 aprobadas | 1 falla |
| `test_phase2_amendment_4_invariance.py` | 14 aprobadas | 2 fallas |
| `test_phase2_amendment_5_lineage.py` | 11 aprobadas | 1 falla |
| `test_phase2_amendment_5_unset_invariance.py` | 1 falla + 7 errores | 1 falla |
| `test_phase2_amendment_6_lineage.py` | 2 fallas (`test_d1`, `test_f2`) | 1 falla (`test_b3`) |
| `test_phase2_amendment_artifacts.py` | 27 aprobadas | 3 fallas |
| `test_phase2_amendment_lineage.py` | 22 aprobadas | 2 fallas |
| `test_phase3_dormant_guards.py` | 41 aprobadas | 1 falla |

---

## 4 · La reproducción, y el efecto de la vista previa

| corrida | total | fallas |
|---|---|---|
| CI `52653667866`, cuatro fragmentos | 2 971 en los **tres** con fallas (974 + 975 + 1 022); el cuarto, verde | **124** identificadores únicos |
| local, un proceso, 28 archivos, con vista previa | 1 147 | **124**, el mismo conjunto |
| local, archivo por archivo, 28 corridas | 1 147 | **124**, el mismo conjunto |
| local, un proceso, **sin** vista previa | 1 147 | **115** + 37 saltadas |

**El efecto de la vista previa, archivo por archivo:** en **27 de los 28** archivos no cambia nada —las mismas fallas con
ella y sin ella—. En **uno**, `test_mechanism_matrix.py`, es lo que hace que el archivo corra: sin ella sus 37 pruebas se
**saltan** porque la compuerta de linaje rechaza el núcleo activo. Las 9 fallas de ese archivo son, por tanto, rojas
reales de la corrida de certificación, que es la que lleva la vista previa.

Esto cierra la pregunta de si la vista previa es la causa: **no lo es en ningún archivo**, y donde interviene es para
**abrir** pruebas, nunca para taparlas.

---

## 5 · Causa A · la vista histórica compuesta no lleva las 15 declaraciones (109 pruebas)

La reparación en cascada del candidato aplica una edición declarada, mecánica y única
(`return _reverse(relative, text)[0]` → `return _reverse(relative, _live(relative))[0]`) a **21** módulos del núcleo, y
la Enmienda 7 los declara en `CORE_AT_AMENDMENT_6_MECHANISM` con su SHA **anterior** a la reparación. **15** de esos 21
son fuentes del cierre mismo.

La vista histórica tiene **dos puertas**, y ninguna de las dos lleva esas declaraciones:

1. **La puerta del recorrido.** El mapa de fuentes del congelamiento se construye con
   `(ROOT / "clinical_core").rglob("*.py")` y `read_bytes()`. El envoltorio de la séptima sólo **esconde** del recorrido
   los archivos propios de la última etapa y devuelve `PosixPath` llanos: los declarados se leen con sus **bytes vivos**.
   Medido: 0 archivos propios en el recorrido (esa mitad sí funciona) y **0** de los declarados leídos como los dejó la
   sexta.
2. **La guarda de bytes.** `common_untouched` lee `(ROOT / relative).read_bytes()` y, bajo la vista de la segunda
   enmienda, declara **tocados** exactamente los **15** archivos de cierre de la reparación en cascada, con
   `reversal_proven`, `closure_digest_recomputes` y `closure_record_states_it` **los tres en `True`**. La causa es una
   lectura de bytes, no una reversión rota.

**Control positivo, exacto.** Sustituir en el mapa de fuentes los digestos que la propia enmienda declara devuelve el
digesto de congelamiento de la etapa de cierre a **`3afa71b2dfa0f47eb1a00e8987c79cd18b246788e366ac07fe58eacc21815a0e`**,
que es el valor sellado del paquete, carácter por carácter. **Control negativo:** un solo byte distinto en uno de los
archivos sustituidos, o ceros, dan digestos distintos entre sí y distintos del sellado. El control **muerde en las dos
direcciones** y no relaja nada: sustituye datos de entrada y deja la aserción intacta.

**Cómo se reparte la evidencia de las 109:**

- **90** pasan a **verde** con el control que devuelve a los 21 archivos declarados sus bytes de la sexta enmienda,
  verificados por SHA. Ese mismo control crea **14 rojas nuevas**, y son exactamente las pruebas que legítimamente leen
  el árbol vivo (el digesto enmendado, la reconstrucción del cierre, «ningún archivo ni constante histórica se
  reescribió»): tiene mordida en las dos direcciones.
- **9** quedan rojas bajo ese control porque falsear bytes rompe la prueba de reversión del propio paquete, y se prueban
  con el control que corrige **sólo el mapa de fuentes**: el digesto del predecesor vuelve al sellado, `upstream_pass`
  pasa a `true` y el veredicto de madurez pasa de `PHASE2_DECLARED_PROPERTIES_NOT_CLOSED - 6: ['upstream']` a
  `PHASE2_DECLARED_PROPERTIES_CLOSED`. Las tres del criterio 6 (`path6`, `path7`, `path8`) estaban **detenidas detrás de
  ese mismo criterio** y nunca llegaban al suyo.
- **10** el control **no las puede leer** y se atribuyen por el digesto del paquete y por el mensaje idéntico. **Está
  dicho: esas 10 no están probadas una por una.**

**Dos pruebas con un nombre y dos causas, dichas como pide el mandato.** Bajo el control que corrige sólo el mapa de
fuentes, `test_the_predecessor_record_reproduces_on_its_own_tree` **sigue roja**: tiene una causa **distinta** de la de
`test_the_predecessor_freeze_digest_still_holds`, aunque compartan paquete y familia. Es la segunda puerta
(`common_untouched`), medida aparte. No se da por cerrada por haber encontrado la primera.

**No se repara aquí.** `TD-762` ya declara que el remedio verdadero compone la puerta del **listado** a lo largo de la
cadena y arrastra las declaraciones de **toda** la cadena: toca `amendment_1.py`, `amendment_3.py`, `amendment_5.py`,
`amendment_6.py` y `amendment_7.py`, y es un encargo aparte. El parche de tres líneas a `_own_hidden` ya se escribió, se
midió y se revirtió porque **no movió ninguno de los tres digestos**.

---

## 6 · Causa B · la reparación de `TD-597` dejó atrás dos mediciones fijadas (10 pruebas)

`1e74fed44f63a1b8dac6e0477664f3fd2e2480d5` repara un defecto real y declarado: el adaptador de ACS declaraba **un** caso
y devolvía una referencia fija de la Fase 2 cuya presión sistólica, 104, es **exactamente** la de `acs_70f_left_main`, y
la coincidencia tapaba el defecto. Tras la reparación los **seis** casos anclan con su propio arribo.

**Bisección sobre árboles reales, no inferencia:**

| commit | `test_phase2_amendment_4_invariance.py` | `test_mechanism_matrix.py` |
|---|---|---|
| `498b9c7c` (base) | 14 aprobadas | 1 falla (`test_g9`) |
| `335f022d` | 14 aprobadas | 1 falla |
| `a9332d65` | 14 aprobadas | 1 falla |
| `085cfd78` | 14 aprobadas | 1 falla |
| **`1e74fed4`** | **2 fallas**, 17 aprobadas | **9 fallas** |
| candidato | 2 fallas | 9 fallas |

Una sola línea de corte, un solo commit, **diez** pruebas. Lo que cambió, medido en los dos árboles:

- el censo de casos sube de **10** a **15** (`test_h1` fija 10, `test_no_case_of_any_family_declares_a_reserve` fija 10);
- `acs_70f_left_main` **deriva distinto**: su digesto pasa de `59be7ffcbe2c9e2c` a `77c7cae87b6f2c55`, y
  `l3b_is_at_its_ceiling_in_every_minute` pasa de `True` a `False` con `l4_deficit_is_zero_in_every_minute` de `False` a
  `True`. Los otros **nueve** casos registrados **no se mueven**.

Es decir: **el único cambio de conducta de un paciente del banco entre la base y el candidato es `acs_70f_left_main`, y
es la consecuencia buscada de una reparación declarada**, no un defecto de fisiología. Lo que la reparación no hizo fue
actualizar las dos mediciones que fijaban el árbol anterior: `test_acs_core_integration.py` y `test_integration_levels.py`
sí se actualizaron en el mismo commit; `test_phase2_amendment_4_invariance.py` y `test_mechanism_matrix.py`, no.

**Sobre `TD-623`:** esa deuda declara las dos fallas de invariancia con estos mismos números y las llama **previas**. Las
dos lecturas son ciertas y el alcance difiere: `TD-623` midió contra su propia base de trabajo del 2026-12-29, que es
**posterior** a `1e74fed4`; contra la cabeza anterior a la apertura de la séptima son **regresiones del candidato**. No
se tocó `BEFORE`, que `TD-623` prohíbe actualizar.

---

## 7 · Causas C, D, E, F y G · una prueba cada una

**C · el censo del grafo de lectores** (`test_phase3_dormant_guards.py::test_the_reader_graph_is_reproduced_from_the_source`).
`audit["unclassified"]` devuelve tres sitios: `candidate_lab/bedside.py::<module>`, `perfusion_view/grant.py::<module>` y
`perfusion_view/wiring.py::<text>`. El censo pasa a 57 módulos (el pin, 57, se cumple), 8 sólo-texto (pin 7) y 127 filas
(pin 126). **Los lectores vivos siguen en 32**, que es la garantía por la que la prueba existe. `candidate_lab/` no
existe en la base y entra con `6e595f8c`. La clasificación correcta de esos tres sitios es una lectura de dos paquetes
que **otra rama** tiene en curso, así que aquí se declara y no se toca (`TD-800`). Precedente de la forma correcta:
`TD-512`.

> *[2026-12-30, rama `phase-11-reader-graph`, al cerrar `TD-800`: **esta atribución estaba corta y la medición la
> corrige**, sin cambiar ninguna cifra de arriba, que son correctas. (1) Las divergencias son **cuatro, de tres sucesos
> independientes**, y el 126 → 127 **no lo producen los tres sitios sin clasificar** —que no son filas: `reader_audit` los
> salta—, sino la **mudanza** del anclaje de llegada de `phase5_families/arrival.py` a `runtime_shadow_families.py` que
> hizo la reparación declarada de `TD-597` (`1e74fed4`), absorbida en silencio por un comodín. (2) El censo también
> divergía **en la otra dirección**: cuatro filas declaradas cuyas funciones ya no son sitios de la fuente. (3) La causa
> alcanza a **más de una prueba**: `test_phase3_site_isolation.py::test_k1` falla por lo mismo y no está entre las 124
> porque la corrida `52653667866` no incluyó ese archivo; y
> `test_phase3_gi_preauthority_review.py::test_the_reader_inventory_is_the_live_ast_scan_and_every_site_is_classified`
> está roja desde `fc4160eb` por una omisión de `TD-512` (`TD-822`). Lo que sí se confirma tal cual: **los lectores vivos
> siguen en 32** y el pin de 57 módulos se cumplía.]*

**D · el pin de etapa de la quinta** (`test_phase2_amendment_5_lineage.py::test_d1…`). Verde en la base, roja en el
candidato. Bajo su propia vista `amendment_5_tree`, con la séptima activa, la compuerta añade `active_core_recomputes` a
las condiciones negadas y la razón nombra a la **séptima**, mientras la prueba fija `"PHASE2_AMENDMENT_6"`. **La
promoción no la repara**: es la misma adaptación de pin que pidieron la cuarta y la sexta al abrirse una enmienda nueva, y
cómo se escribe —fijar el nombre, o leerlo del linaje— es una decisión de diseño que este encargo no toma (`TD-801`).

**E · el número de línea fijado** (`test_mechanism_matrix.py::test_g9`). `clinical_core/derived.py:1400` contra la línea
**1431** de hoy. Falla igual en `498b9c7c`, `a9332d65`, `085cfd78`, `1e74fed4` y en el candidato: **previa**. La garantía
que importa sigue en pie —una sola definición y 16 llamadores—; lo que se desfasó es la coordenada textual (`TD-802`).

**F · el rincón `CENTER_REFERENCE`** (`test_phase2_amendment_6_lineage.py::test_b3…`). `ValueError: 'CENTER_REFERENCE' no
es un punto de perfil declarado`. Es la contradicción `TD-660`/`TD-680` ya declarada: la prueba pide el punto por
`rsf.COMMITTED` y el resolutor falla cerrado. **El encargo prohíbe resolverla** y no se tocó. Medido: **verde en la
base**, porque el «falla cerrado» del resolutor entró con el candidato (`cca6c42b`, «El resolutor de puntos de perfil
falla cerrado, y dos fallas previas con nombre»). O sea: el rincón no cambió, cambió qué hace el resolutor ante él. Es
una regresión del candidato por la medición, y una roja **declarada** por la decisión: las dos cosas a la vez, y por eso
va con las tres y no con las 121.

**G · `test_i6[acs]`** (`test_phase2_amendment_5_unset_invariance.py`). **Roja también en la base**, con otro mensaje: ahí
es un error de reversión de `decision_pack.py` y en el candidato un `CoreInvariantError` del arribo. No está verde en
ninguna de las dos cabezas; `TD-611` la declara y el encargo la lista como ajena.

---

## 8 · Qué no se reparó, y por qué

**Nada.** Las cuatro reparaciones candidatas caen, todas, fuera de lo que este encargo autoriza:

- **A** toca cinco módulos de etapa de `clinical_core/` y `TD-762` ya la declara como encargo aparte.
- **B, D y E** se repararían ajustando una medición fijada o una aserción. Hacerlo **sin** la decisión de diseño que les
  corresponde es exactamente «modificar una garantía para obtener verde», y el encargo lo prohíbe. Para **B** hay además
  una prohibición expresa: `TD-623` dice que `BEFORE` no se actualiza a los valores de hoy.
- **C** pide clasificar tres sitios lectores de dos paquetes que otra rama tiene en curso; clasificarlos a mano aquí
  sería afirmar qué leen esos módulos sin haberlos leído con su autor.

Lo medido queda ejecutable en `test_phase11_cert_triage.py`, con su control positivo y su control negativo, para que la
reparación que venga pueda medirse **antes y después** contra el mismo instrumento.

---

## 9 · Verificación de este cambio

| comprobación | resultado |
|---|---|
| `python3.11 -m pytest test_phase11_cert_triage.py` | **15 aprobadas** |
| `python3.11 run_regressions.py` | **56/56** activas; 10 retiradas, conservadas y no corridas |
| Censo de módulos raíz (`test_physiology_provenance.reader_census`) | **370**, sin mover |
| Colección completa (`pytest --collect-only -q`), control preventivo de sintaxis | **20 097** pruebas, 0 errores de colección |
| `test_verification_blocks_analysis.bloques_para` sobre el diff | sólo `regresiones` («siempre antes de publicar»): el diff son dos documentos y dos módulos con prefijo `test_` |

El diff **no toca**: `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `validation/`, los
baselines, `clinical_cases.py`, las instantáneas, las concesiones ni ningún registro sellado de `docs/revision/`.
Tampoco toca `CLAUDE.md`, las guardas de aislamiento ni la contradicción `TD-660`/`TD-680`.

**Deudas abiertas por este triaje:** `TD-800` (los tres sitios lectores sin clasificar), `TD-801` (el pin de etapa de la
quinta), `TD-802` (el número de línea fijado, previo) y `TD-803` (las dos mediciones que dejó atrás la reparación de
`TD-597`). *[2026-12-30: `TD-800`, `TD-801` y `TD-802` **cerradas**; al cerrar `TD-800` se abrió `TD-822`, la comparación
del inventario de lectores contra el registro almacenado, roja desde `fc4160eb` y fuera de las 124.]*
