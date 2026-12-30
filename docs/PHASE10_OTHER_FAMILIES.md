# Punto 6 del mandato del 2026-12-29 · las demás familias: qué es alcanzable, con qué criterio, y dos precedencias

**Encargo que lo autoriza:** punto 6 del mandato del 2026-12-29 — direcciones de desarrollo (no magnitudes) para
nueve mecanismos, con el método del propio punto: **medir y construir alternativas comparables, no elegir**.

**Rama:** `phase-10-other-families`, desde `6a2921db` (cabeza publicada de `clinical-encounter-v0.13`).

**Qué NO hace.** No elige, calibra ni propone ninguna magnitud. No abre ninguna enmienda del núcleo —y donde una
dirección la exigiría, lo dice—. No edita `clinical_core/`, el lector (`family_parser.py`,
`active_order_context.py`), `validation/`, los baselines, `clinical_cases.py`, las concesiones, las instantáneas,
`app.py`, `development_trajectory.py` ni ningún registro sellado de `docs/revision/`. **No toca las guardas de
aislamiento ni ensancha ninguna lista de excepciones.** No amplía ninguna autoridad:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No toca la puntuación, no alcanza ninguna pantalla, no usa IA ni
red, no persiste nada y no inicia el piloto. `demo-estable` intacta. **No resuelve la contradicción abierta de
`TD-660` / `TD-680`**: pide el punto del perfil por su constante (`runtime_shadow_families.COMMITTED`) y nombra los
rincones cuando corre rincones.

**Dónde vive.** `test_phase10_other_families_analysis.py` (la capa, sólo lectura) y `test_phase10_other_families.py`
(el arnés, 31 pruebas). Con prefijo `test_` **a propósito y por dos razones medidas**: el censo de módulos raíz
cuenta los `*.py` de la raíz que no empiezan por `test_`, así que **sigue en 370**; y la guarda de aislamiento salta
todo archivo cuyo nombre empieza por `test_`, así que **su superficie no cambia**. Ponerlo en un paquete habría
exigido ensanchar `DEVELOPMENT_ONLY_PACKAGES`, que el encargo prohíbe: **el camino se corta, no se declara**.

---

## 0. La respuesta, en seis frases

**No se intentaron los diez.** Se midió cuáles son alcanzables con una regla que se explica antes de aplicarla y que
**puede no elegir**, y la respuesta es **cuatro de diez**. El criterio ordena por **vía común compartida** y no por
coste, porque ya está medido que ordenar por coste pone primero lo que no tiene dónde aterrizar.

**La dirección elegida es la cadena de la conducción** —bradicardia separando ritmo, bloqueo estructural, efecto
farmacológico y escape—, y la cifra que la elige es una sola: es la única cuya entrada el banco declara **en un
mismo paciente** en 3 de 4 piezas, en los cuatro casos. Su enmienda de destino ya está abierta
(`PHASE2_AMENDMENT_6`), de modo que **no hay que abrir ninguna**.

**La primera precedencia del mandato resulta ser una degeneración estructural, y está medida sobre pacientes.** Con
el producto `reserva de extracción × entrega de llegada` fijo, mover la reserva de GI de 1,0 a 3,0 deja el déficit,
la deuda y la PAM **idénticos en los 61 minutos** y cambia **una etiqueta en un minuto**. Elegir la reserva sin
resolver la entrega de llegada no elige una fisiología: elige cómo se **llama** el minuto.

**La segunda precedencia era correcta y le faltaba un eslabón.** Las tres reglas de reserva vasodilatadora son
**indistinguibles en 14 de los 15 casos registrados** a los 60 minutos, y cuántos las distinguen lo decide el
**límite inferior de autorregulación**, que el propio candidato declara `WEAKLY_IDENTIFIED`. La cadena tiene tres
eslabones, no dos, y ninguno está elegido.

**Y las dos lecturas del potasio que el propio núcleo deja nombradas como irreconciliadas son la misma.** Medido
sobre una rejilla de 76 puntos con error por debajo de 1 × 10⁻¹²: son **una sola forma funcional** —una rampa lineal
por encima de un inicio— en dos puntos de un espacio de **dos** parámetros, y cada lectura explora el eje que la otra
deja quieto. Dicho en potasio, la discrepancia es «la conducción se detiene a **8,0** mmol/L» contra «a **9,9**,
**12,2** y **15,5**».

**Ninguna magnitud se elige, se calibra ni se propone en todo este expediente.**

---

## 1. La regla, dicha antes de aplicarla

Un criterio que se explica después del resultado no es un criterio. La regla es una **conjunción de cuatro
compuertas en orden de dependencia**, más dos descuentos de **alcance** (no de candidatura):

| | compuerta | qué pregunta | de dónde sale la lección |
|---|---|---|---|
| **G1** | destino | ¿existe en el núcleo el mecanismo que recibiría la dirección? | una dirección sin destino exige una Enmienda: se **dice** y no se abre |
| **G2** | vía común compartida | ¿la alimentaría más de una familia, o es un motor de enfermedad? | el mandato prohíbe motores por enfermedad |
| **G3** | entrada | ¿algún caso del banco declara lo que la dirección lee? | `preload_congestion` y el colapso: un acoplamiento sin entrada no es una familia (`docs/PHASE5_SEVENTH_FAMILY.md`) |
| **G3b** | entrada **junta** | ¿los declara **un mismo** paciente? | «coincidencia por vacío»: contar como cumplida una comprobación sin nada que leer (`docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md` §1.2) |
| **G4** | aterrizaje | ¿el valor tiene dónde escribirse? | `TD-670` y el sitio del laboratorio: un censo barato con destino inexistente no es una oportunidad |
| **D1** | ya hecho | qué parte está publicada y se **cita** en vez de rehacerse | **7 de las 10** tienen módulo candidato: excluirlas dejaría la regla sin nada que medir |
| **D2** | precedencia | qué va antes | las dos frases del mandato, por eso §2 y §3 van delante de §4 |

**Por qué no por coste.** El encargo lo fija y el repositorio ya lo midió: la hemoglobina y el lactato son los dos
dominios más baratos del censo y un orden por coste los habría puesto primeros, «y se habrían estrellado» porque no
tenían dónde aterrizar (`docs/PHASE10_LEGACY_RETIREMENT_PLAN.md` §3).

**El control negativo de la regla** es el de la séptima familia: una regla que nunca elige no se distingue de una que
mide. Aquí se comprueba relajando **una compuerta por vez** y viendo que admite exactamente lo que debe y nada más
(§1.2), y que un nombre del núcleo que no exista se **dice** en vez de arrastrarse.

### 1.1 El censo: las diez direcciones por las compuertas

`o` cumplida · `x` no cumplida. «juntas» = piezas de la entrada que declara **un mismo** paciente, sobre el total de
piezas. «fam / adapt» = familias de las que habla / de ésas, con adaptador registrado.

| dirección del punto 6 | G1 | G2 | G3 | G4 | juntas | fam / adapt | veredicto |
|---|:-:|:-:|:-:|:-:|:-:|:-:|---|
| potasio y calcio por membrana, excitabilidad y conducción | o | **x** | o | o | 1/1 | 1 / 1 | `NO_ES_UNA_VIA_COMUN` |
| **bradicardia: ritmo, bloqueo, fármaco y escape** | o | o | o | o | **3/4** | 2 / 2 | **`ALCANZABLE` · elegida** |
| lactato: producción y aclaramiento | o | o | o | o | 1/2 | 2 / 2 | `ALCANZABLE` *(ya publicado)* |
| insuficiencia respiratoria: ventilación, oxigenación, mecánica y PaCO₂ | o | o | o | **x** | **3/3** | 5 / 5 | `SIN_DONDE_ATERRIZAR` |
| recuperación neurológica específica por causa | o | o | o | o | 2/2 | 3 / 3 | `ALCANZABLE` |
| vasopresores: llenado, tono, gasto y distribución | o | o | o | o | 1/2 | 4 / 4 | `ALCANZABLE` |
| congestión: una sola autoridad por canal | o | o | **x** | o | 0/1 | 2 / 2 | `SIN_ENTRADA_EN_EL_BANCO` |
| trauma: balance, drenaje y control de la fuente | o | **x** | o | o | 1/1 | 1 / **0** | `NO_ES_UNA_VIA_COMUN` |
| cólico renal infectado: control de la fuente y evolución | o | **x** | o | o | 1/1 | 1 / **0** | `NO_ES_UNA_VIA_COMUN` |
| colapso: mecanismos específicos y concurrentes | o | o | **x** | o | 0/2 | 3 / 3 | `SIN_ENTRADA_EN_EL_BANCO` |

Tres cosas que esta tabla dice y conviene no pasar por alto:

- **La dirección con la mejor entrada de las diez es la que la regla descarta.** La insuficiencia respiratoria
  declara sus **tres** piezas en un mismo paciente (las dos asmas), habla de **cinco** familias y las cinco tienen
  adaptador — y cae por el aterrizaje, porque `paco2_mm_hg` y `ph` **no están en el observable de ningún caso ni en
  el sitio de escritura del laboratorio**. Es exactamente la lección del plan de retiro, reproducida sin buscarla.
- **Trauma y cólico renal infectado tienen módulo candidato publicado y ninguna familia con adaptador registrado**:
  son las dos únicas familias del banco sin adaptador. El mecanismo existe y no hay paciente del banco que el núcleo
  común pueda llevar.
- **El lactato es alcanzable hoy por una pieza de hoy.** Su único destino es el sitio de escritura del laboratorio
  publicado el 2026-12-29 (`in_the_laboratory_write_site: true`, observable **0**). Sin esa pieza, la dirección
  habría caído por G4 como la respiratoria. El tercer dominio que ese sitio nombra —el ácido-base— sigue sin valor
  que poner dentro (`TD-671`), y es justo el que bloquea la respiratoria.

### 1.2 Los controles, de uno en uno

| control | qué se relaja | qué admite | qué sigue fuera |
|---|---|---|---|
| negativo G2 | «es una vía común» | las tres direcciones de una sola familia: membrana, trauma y cólico renal | congestión, colapso y respiratoria, que fallan por **otra** compuerta |
| negativo G3 | «hay entrada en el banco» | congestión y colapso, y **nada más** | la respiratoria, que sigue sin aterrizaje |
| negativo G4 | «hay dónde aterrizar» | la respiratoria, y **nada más** | — |
| positivo | el detector de nombres obsoletos | `clinical_core.derived.oxygen_balance` resuelve; un nombre inventado y un módulo inventado **no** | — |

Cada relajación muerde donde debe y no más, que es lo que distingue una compuerta de un adorno.

---

## 2. Precedencia 1 · la entrega de llegada antes que la reserva de extracción de GI

> «Resuelve la entrega de llegada antes de fijar la reserva de extracción de GI.»

### 2.1 Por qué el orden es ése: sólo el producto llega al déficit

El déficit que el núcleo integra es `max(0, demanda − reserva × entrega)` y la entrega es
`arrival_delivery_ratio × delivery_rel`. De modo que lo único que llega al déficit —y por él a la deuda, al lactato y
a todo lo que cuelga de ellos— es el **producto**. El propio núcleo lo declara en dos sitios y clasifica la reserva
como `NON_IDENTIFIABLE_SEPARATELY`:

- `clinical_core/derived.py`: «Only reserve x arrival_delivery_ratio reaches D»;
- `clinical_core/blood_anchors.py`: «alone it moves only the ADEQUATE / COMPENSATED label».

**Medido sobre el paciente, no citado** (`gi_bleed_57m`, 61 minutos, el punto pedido por su constante):

| reserva | entrega de llegada que obliga | déficit | deuda | PAM | etiquetas | minutos reetiquetados |
|---:|---:|:-:|:-:|:-:|---|---:|
| 1,0 *(la que corre)* | 1,000000 | — | — | — | `ADEQUATE` · `CRITICAL` | — |
| 2,0 | 0,500000 | **idéntico** | **idéntico** | **idéntico** | `COMPENSATED` · `CRITICAL` | **1** |
| 2,5 | 0,400000 | **idéntico** | **idéntico** | **idéntico** | `COMPENSATED` · `CRITICAL` | **1** |
| 3,0 | 0,333333 | **idéntico** | **idéntico** | **idéntico** | `COMPENSATED` · `CRITICAL` | **1** |

«Idéntico» es a 1 × 10⁻¹² en el déficit y en la deuda y a 1 × 10⁻⁹ en la PAM, **en todos los minutos**.

**Control positivo**, sin el cual esto no distinguiría una degeneración estructural de una sonda que no hace nada:
con la **misma** entrega de llegada y la reserva en 2,0, el producto pasa a 2,0 y el déficit del minuto 60 cae de
**0,178141** a **0,0**. Los números sí se mueven cuando el producto se mueve.

**Lo único que la reserva decide por su cuenta es el nombre del minuto**, y es un minuto: el de la llegada. Con
reserva 1,0 el paciente llega `ADEQUATE`; con cualquier reserva por encima de 1 llega `COMPENSATED`, con el **mismo**
déficit (cero) y la misma presión. Dicho en los términos de la prohibición X1 del encargo: **una compensación
utilizada no es un deterioro, y aquí ni siquiera es un número distinto** — es la misma fisiología con otra palabra.

### 2.2 Las dos parametrizaciones «discrepantes» son el mismo producto

`test_core_cerebral_resolution` registró que el mismo caso tiene dos parametrizaciones declaradas del basal que
«difieren por un factor 2,5»: 0,85 en el candidato integrado de GI y 0,34 en el montaje del propio núcleo. **Medido:**
la banda del montaje se escribe **como razón / reserva** —`Band("arrival_delivery_ratio", 0.6/RESERVE, 1.0/RESERVE,
0.85/RESERVE, …)`, con la regla «as every GI package does»— y `RESERVE` vale 2,5, de modo que el punto medio es
0,34 y **0,34 × 2,5 = 0,85 exacto**.

No son dos valores en conflicto: son el mismo punto escrito en las dos mitades de un producto que no se puede
separar. La «discrepancia» era la degeneración, vista de lado.

### 2.3 Y la mitad que va primero no está declarada donde se ejecuta

| caso del adaptador registrado | entrega de llegada | `declared` | reserva de extracción |
|---|---:|---|---:|
| `gi_bleed_57m` | **1,0** (el neutro) | **vacío** | **1,0** (el neutro) |
| `gi_bleed_72f` | **1,0** (el neutro) | **vacío** | **1,0** (el neutro) |

El núcleo lee ese neutro como «arrival delivery read as adequate». De modo que la cantidad que el mandato manda
resolver primero **no está declarada por el caso en el sitio que de verdad corre**, y sólo existe declarada en la
configuración de estudio y en la referencia de ACS, las dos escritas como razón / reserva. `TD-752`.

### 2.4 Las tres alternativas transparentes, con lo que cada una obliga

Ninguna elegida. La prohibición X2 del encargo es la razón de que esto sea una tabla y no un número.

| reserva | qué es | clase de fundamento | entrega de llegada que obliga | números que mueve |
|---:|---|---|---:|---|
| **1,0** | la omisión neutra: no hay capacidad compensatoria modelada | decisión de modelado — el núcleo dice «not a physiological value» | 1,000000 | **ninguno** |
| **2,5** | la que declaran las otras **cinco** familias migradas y la referencia de ACS | inferencia — el núcleo dice «the value above 1 is TBD» | 0,400000 | **ninguno** |
| **3,0** | el extremo superior que la propia sonda del núcleo explora | decisión de modelado | 0,333333 | **ninguno** |

**Qué queda sin decidir después de elegir una:** la entrega de llegada misma. El producto fija una mitad **en
función** de la otra, no las dos.

**Cuál de las dos mitades tiene evidencia del caso, contado y no razonado.** `clinical_core/gi_reference.INVENTORY`
es la tabla que el núcleo publica de qué hecho de llegada restringe qué parámetro, con la línea exacta de la fuente.
Tiene **58 filas** y restringe **17 parámetros**:

| mitad del producto | filas que la anclan | cuáles |
|---|---:|---|
| **entrega de llegada** | **8** (cuatro por paciente) | relleno capilar, extremidades, perfusión periférica y hemoglobina, en los dos casos |
| **reserva de extracción** | **0** | — *(no está ni entre los 17 parámetros que la tabla restringe)* |

La reserva no tiene **ni una fila**, y el núcleo la declara `PROVISIONAL` con «the value above 1 is TBD». **Ésa es la
razón medida del orden que el mandato fija**, y no una preferencia: se resuelve primero la mitad que la evidencia del
caso puede anclar, y la otra queda determinada por el producto.

---

## 3. Precedencia 2 · la reserva vasodilatadora, estudiada

> «Estudia la reserva vasodilatadora antes de elegir definitivamente la regla de composición cerebral.»

### 3.1 En cuántos pacientes se pueden distinguir siquiera las tres reglas

El veredicto publicado (`RESERVE_RULE_VERDICT`) se midió sobre **dos** pacientes y un minuto. Llevado a los
**quince** casos de los adaptadores registrados, a dos horizontes y a los tres testigos del límite inferior de
autorregulación:

| límite inferior de autorregulación | a los 60 min | a los 120 min |
|---|---:|---:|
| `LOW` = 50 mmHg | **0 de 15** | 2 de 15 |
| `CENTER_REFERENCE` = 60 mmHg | 1 de 15 | 3 de 15 |
| `HIGH` = 70 mmHg | 4 de 15 | 6 de 15 |

La razón es estructural y no un defecto de las reglas: un paciente cuya PAM está en el plató de la autorregulación
tiene el flujo de presión en 1, y entonces las tres reglas devuelven **la misma** ganancia por construcción. La
comparación sólo existe por debajo del límite — y **cuántos pacientes caen por debajo lo decide el límite**, que el
propio candidato declara `WEAKLY_IDENTIFIED` («rango clásico; desplazado en el hipertenso crónico, que ninguna
familia declara»).

**Con el testigo bajo, a la hora con que se juzga una reanimación, no hay un solo paciente del banco que distinga
las tres reglas.** `TD-753`.

### 3.2 Sin desaturar a nadie: una sola lectura de cuarenta y cinco

La invariante que separa las reglas impone saturaciones que el paciente no tiene, para probar el sentido del
mecanismo. Preguntando por la disponibilidad cerebral del paciente **tal como está**, en tres minutos de cada una de
las quince corridas:

| | |
|---|---:|
| lecturas | **45** |
| lecturas en que las tres reglas difieren | **1** |

La única es `pulmonary_embolism_61m` en el minuto 120 —PAM 55,75, por debajo del límite— y ahí las tres respuestas
son:

| regla | disponibilidad cerebral |
|---|---:|
| `PRODUCT` | **1,105693** |
| `GRADED_SHARED_RESERVE` | 1,085191 |
| `EXHAUSTED_BELOW_LIMIT` | **0,816130** |

Separación **0,289563**, y dos de las tres ponen a un paciente hipoxémico e hipotenso **por encima de su propio
basal**. De modo que la regla es inobservable en 44 de 45 lecturas y, en la única en que manda, decide entre «le
llega más oxígeno al cerebro que estando sano» y «le llega un 18 % menos».

### 3.3 Lo que esto le hace a la prohibición X1

`GRADED_SHARED_RESERVE` escala la ganancia hipóxica por la reserva que la presión **no ha gastado**: es, por
construcción, una lectura en la que gastar una reserva compensatoria cuesta algo. X1 prohíbe afirmar que ese gasto
equivale automáticamente a deterioro, y la medición dice en qué sentido no lo es: **con la saturación del propio
paciente la ganancia cruda vale ≈ 1, así que las tres reglas coinciden y el gasto de reserva no cuesta nada por sí
mismo**. Sólo cuesta cuando hay **además** una hipoxemia, y entonces lo que cuesta es la hipoxemia leída bajo una
reserva ya gastada.

Es la misma forma que `F-1` cerró para la vía difusiva: **agrava y nunca inicia**. Aquí no se adopta ninguna regla;
se mide que la que parecía violar X1 no la viola por sí sola.

### 3.4 La cadena tiene tres eslabones, no dos

| # | qué | estado | elegido |
|---|---|---|---|
| 1 | el **límite inferior de autorregulación** | `WEAKLY_IDENTIFIED`; tres testigos 50 / 60 / 70 mmHg | **no** |
| 2 | la **regla de reserva vasodilatadora** | tres reglas con veredicto medido; ninguna monótona en los dos pacientes | **no** |
| 3 | la **regla de composición cerebral** | tres reglas; la extremidad convectiva sólo habla bajo una de las de reserva | **no** |

El eslabón 3 detrás del 2 ya estaba medido (`docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md`, 29 de 2700 puntos de
sonda). Lo que esta capa añade es el **eslabón 1 delante del 2**: la precedencia del mandato es correcta y le falta
un paso. **Ninguno de los tres está elegido, y elegir el segundo sin el primero sería elegir sobre un paciente.**

---

## 4. La dirección elegida: la cadena de la conducción

> **⚠ AVISO DEL 2026-12-30 (Fase 12).** El criterio de esta sección **no cambió**; cambió su **entrada**. Al declarar
> `paco2_mm_hg` en `laboratory_site.FIELDS` —cumpliendo el criterio de retiro que `TD-670` escribió para el tercer
> dominio de laboratorio—, la dirección `insuficiencia_respiratoria_cuatro` dejó de estar `SIN_DONDE_ATERRIZAR` y pasó
> a `ALCANZABLE`. Medido antes y después sobre el mismo árbol: las direcciones alcanzables pasan de **4 a 5** y el
> criterio elegiría **`insuficiencia_respiratoria_cuatro`** (3 de 3 rutas de su entrada en un mismo paciente) en vez de
> la cadena de la conducción (3 de 4). **El trabajo de la cadena de la conducción —Enmienda 6— no se deshace, no se
> recalcula y no se pone en duda**: lo que queda desfasado es la frase que dice cuál elegiría el criterio hoy. **No se
> re-eligió la dirección**: es decisión docente. Las tres mediciones del arnés (`test_b2`, `test_b3`, `test_b5`) se
> actualizaron con su anotación, conservando el control en los dos sentidos. Ver `TD-833` y
> `docs/PHASE12_FAMILY_QUEUE_AND_PACO2.md` §7.


### 4.1 Lo que el banco declara, y lo que no

| caso | causa | bloqueo estructural | localización | escape | objetivo | potasio | acciones definitivas |
|---|---|:-:|---|---:|---:|---:|---|
| `bradycardia_ccb_68m` | `ccb` | **no** | `infranodal` | 38 | 75 | — | calcio, glucagón, interconsulta |
| `bradycardia_avb3_78f` | `avb3` | **sí** | `infranodal` | 32 | 70 | — | atropina, marcapasos, interconsulta |
| `bradycardia_bb_54f` | `bb` | **no** | `infranodal` | 40 | 72 | — | glucagón, calcio, interconsulta |
| `bradycardia_hyperk_63m` | `hyperk` | **no** | `infranodal` | 38 | 72 | **7,6** | calcio, broncodilatador, interconsulta |

De las cuatro cosas que la dirección manda separar, el banco declara **tres en los cuatro pacientes** —la causa, el
bloqueo estructural y la **frecuencia de escape del propio paciente**— y la cuarta, el efecto farmacológico, **no la
declara ninguno**: la pone una capa.

**Hallazgo que sale de ponerlas en la misma tabla:** la **localización del bloqueo** está declarada en los cuatro
casos con el mismo valor, incluidos los **tres** que declaran `block: False`. `bradycardia_support.location` la lee
igual, y de esa lectura depende si la atropina contribuye algo. Una localización declarada donde no hay bloqueo no
es una contradicción del motor, pero sí es una declaración que decide una conducta en casos que no declaran lo que
la declaración describe. `TD-750`, decisión `C-D20`. *(Que la atropina no mueva nada en el bloqueo AV completo ya
está medido por otra línea: `test_case_trajectories.av_block_contrast`. Aquí se cita y no se rehace.)*

### 4.2 Dos causas farmacológicas por un solo canal

El núcleo tiene `anchors.beta_blockade` y nada más, de modo que un bloqueante de canal de calcio se escribe como
«bloqueo beta 0,55». Lo que distingue hoy las dos causas farmacológicas de la familia **no es un mecanismo: es un
valor de testigo** — `bb` 0,60 y `ccb` 0,55 en el punto central, y ninguno elegido.

Y lo que las separa en clínica no tiene canal:

- el **glucagón** es acción definitiva declarada de `bb` y `ccb` y no existe en ninguno de los dos motores;
- el **calcio** es acción definitiva de **tres** de los cuatro casos —`ccb`, `bb` y `hyperk`— con **tres mecanismos
  distintos** (repleción competitiva, coadyuvante y estabilización de membrana), y la capa de membrana modela
  **uno**.

`TD-751`, decisión `C-D21`.

### 4.3 La alternativa comparable: las dos lecturas del potasio son **una** familia de dos parámetros

**El problema lo nombra el propio núcleo**, no esta capa. `clinical_core/conduction.py`, al explicar por qué la
membrana no se promueve junto al bloqueo estructural: «the two live readings of how hyperkalaemia impairs conduction
are still unreconciled». Y `phase6_mechanisms.membrane_excitability` publica la tabla de la discrepancia y declara
que corregirla «exige **elegir** la pendiente, el inicio o la referencia».

**Medido sobre una rejilla de 76 puntos (1,5 a 9,0 mmol/L, paso 0,1), con error máximo por debajo de 4 × 10⁻¹⁶:** las
dos lecturas son la **misma forma funcional**, `deterioro = pendiente × (K − inicio)`, con tope en la rampa y sin
tope en la membrana. Y hay tres cosas más que sólo se ven al escribirlas así:

| lectura | testigo | inicio (mmol/L) | pendiente (/mmol) | **la conducción se detiene a** |
|---|---|---:|---:|---:|
| rampa publicada | `LOW` | 5,0 | 0,400 | **7,5** |
| rampa publicada | `CENTER_REFERENCE` | 5,5 | 0,400 | **8,0** |
| rampa publicada | `HIGH` | 6,0 | 0,400 | **8,5** |
| membrana | `LOW` | 5,5 | 0,100 | **15,5** |
| membrana | `CENTER_REFERENCE` | 5,5 | 0,150 | **12,2** |
| membrana | `HIGH` | 5,5 | 0,225 | **9,9** |

1. **Los tres testigos de la rampa comparten pendiente (0,400 /mmol) y mueven sólo el inicio. Los tres de la
   membrana comparten inicio (5,5) y mueven sólo la pendiente.** Cada lectura explora **el eje que la otra deja
   quieto**, y por eso parecían dos mecanismos.
2. **Los «tres botones» son dos.** La membrana es `(pendiente_mV_por_mmol / brecha_de_referencia_mV) × (K − inicio)`:
   la pendiente y la brecha entran **sólo por su cociente**, de modo que no son dos parámetros identificables sino
   uno. Es la **misma degeneración estructural** que la precedencia 1, en otro mecanismo. `TD-754`.
3. **La pendiente tiene una lectura clínica exacta.** Dado el inicio, está en correspondencia uno a uno con «a qué
   potasio se detiene la conducción»: `pendiente = 1 / (potasio de bloqueo − inicio)`. Preguntar por los **dos
   potasios** no inventa ninguna magnitud y es discutible clínicamente; preguntar por mV por mmol no lo es. **Eso es
   lo contrario de precisión artificial: la misma ignorancia, dicha donde se puede discutir.**

Y con esa traducción, la discrepancia publicada deja de ser un matiz de modelado: una lectura dice que la conducción
se detiene a **8,0 mmol/L** y la otra, en su testigo más agresivo, a **9,9** — y en el más suave, a **15,5**, un
potasio incompatible con la vida.

### 4.4 La región, y por qué los tres testigos de la membrana quedan fuera

Dos condiciones, las únicas que se pueden poner **sin inventar una cifra**, las dos de material ya publicado:

1. un potasio **normal** (4,2 mmol/L, el punto en que la vía del potasio no aporta nada) no deteriora la conducción:
   el inicio está por encima de 4,2;
2. el bloqueo completo es **alcanzable dentro del canal** que el núcleo declara (≤ 9,0 mmol/L), porque la nota
   publicada de la membrana dice que «un potasio de 9,0 sí puede producir bloqueo completo y paro».

| inicio (mmol/L) | 4,5 | 5,0 | 5,5 | 6,0 | 6,5 | 7,0 |
|---|---:|---:|---:|---:|---:|---:|
| **pendiente mínima** para llegar a bloqueo dentro del canal | 0,2222 | 0,2500 | **0,2857** | 0,3333 | 0,4000 | 0,5000 |

| | dentro | fuera |
|---|---:|---:|
| testigos publicados | **3** (los tres de la rampa) | **3** (los tres de la membrana) |

Los tres de la membrana quedan fuera **por la segunda condición y no por la primera**: su inicio es correcto —el
potasio normal se queda en cero en los tres— y su alcance no, porque el más agresivo necesita 9,94 mmol/L y el
canal termina en 9,0. La discrepancia publicada es **un punto fuera de una región, no dos mecanismos en conflicto**.

**Ningún punto elegido.** La región se publica para que una decisión docente pueda ponerse dentro de ella nombrando
dos potasios, y `C-D19` la formula así.

---

## 5. Las capas transitorias y los seis campos del punto 7

El inventario de las **diez** capas que ya existen está en `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §7 y **no se repite**.
Esta capa es la undécima y declara los seis campos **donde vive** (`TRANSITIONAL_LAYER`), para que no haya que
deducirlos de un documento:

| campo | qué declara |
|---|---|
| **mecanismo de destino** | **ninguno propio: no implementa fisiología.** Lo que mide aterriza en mecanismos que ya existen (`PHASE2_AMENDMENT_6`, el candidato cerebral, el producto del propio núcleo). La familia de dos parámetros es un **comparador**, no un escritor |
| **dependencias** | lee `clinical_core` (derived, integration, state, conduction, acs_reference, blood_anchors, systemic_consciousness), los adaptadores registrados, `clinical_cases`, `laboratory_site`, `phase5_families.bradycardia`, `phase6_mechanisms.{bradycardia, membrane_excitability}`, `test_core_cerebral_oxygen`, `test_mechanism_matrix_analysis`. **No escribe en ninguno** |
| **criterios de aceptación** | cinco, y los cinco probados: toda cifra sale del núcleo o del banco y lleva su clase de fundamento; ninguna magnitud elegida; los controles negativos muerden de uno en uno con su control positivo; el censo de módulos raíz sigue en 370 y la guarda de aislamiento no cambia de superficie; la capa no escribe estado, comprobado por árbol sintáctico |
| **estado de certificación** | **ninguno: no es un candidato.** Corre sobre `PHASE2_AMENDMENT_7`, que está en `CANDIDATE`, así que sus mediciones del núcleo exigen la vista previa y **sin ella quedan saltadas**, nunca verdes por omisión |
| **itinerario de integración** | no se integra: es una medición. Lo que de aquí puede integrarse entraría por **otra** capa — la región de la conducción por `phase6_mechanisms.membrane_excitability`, la entrega de llegada por el adaptador registrado — y las dos exigen una decisión docente |
| **plan verificable de retiro** | se retira cuando las tres preguntas que mide tengan respuesta y la medición ya no distinga nada, **y es comprobable**: (a) `the_two_readings_are_one_family` dejará de tener dos filas que comparar cuando una decisión elija el punto; (b) `supply_product_degeneracy` dejará de medir nada cuando el adaptador registrado declare la entrega de llegada, porque `declared` dejará de estar vacío; (c) `vasodilatory_reserve_study` se retira cuando `CHOSEN_RESERVE_RULE` deje de ser `None` |

---

## 6. Lo que esto abre, y lo que no

**Cinco decisiones clínicas nuevas**, agrupadas y con su consecuencia clínica en
`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`: `C-D19` (el punto de la conducción por potasio, dicho en dos
potasios y no en mV por mmol), `C-D20` (la localización del bloqueo declarada donde no hay bloqueo), `C-D21` (dos
causas farmacológicas por un canal, el glucagón sin canal y el calcio con tres mecanismos), `C-D22` (cuál mitad del
producto de GI se resuelve primero) y `C-D23` (el límite inferior de autorregulación, que está delante de la regla de
reserva). **Ninguna pide una magnitud aislada:** las cinco piden una posición dentro de una región, una
representación o la forma de la pregunta.

**Cinco deudas nuevas:** `TD-750` a `TD-754`.

**Lo que esto NO abre.** Ninguna enmienda del núcleo. Las dos direcciones que la exigirían están **dichas y no
abiertas**: la congestión por precarga necesitaría que un caso del banco declarara una reserva de bomba reducida, y
el colapso necesitaría que un perfil declarara sus dos magnitudes a la vez — las dos son decisiones clínicas ya
registradas y este expediente no toca ninguna.

**Y una dirección queda señalada como la siguiente, sin adelantarla:** la insuficiencia respiratoria es la que mejor
declara su entrada de las diez y lo único que la frena es `GI-D5` / `TD-671` — que el ácido-base no exista en
ninguno de los dos motores y no tenga dónde escribirse. **Resolver eso la vuelve alcanzable sin tocar ninguna otra
cosa**, y es la única de las diez de la que se puede decir eso.

---

## 7. Verificación

| qué | resultado |
|---|---|
| `test_phase10_other_families.py` | **32 pruebas, verdes** con la vista previa de certificación (2,65 s); **9 verdes y 23 saltadas** sin ella — el linaje activo está en `CANDIDATE` y **ninguna medición del núcleo queda verde por omisión** |
| `python3.11 run_regressions.py` | **56/56 activas**; 10 retiradas, conservadas y no corridas |
| censo de módulos raíz | **370**, sin mover, medido con la herramienta del proyecto (`test_physiology_provenance.reader_census`) y **no** con `ls *.py \| wc -l` |
| bloques obligatorios (`test_verification_blocks_analysis.bloques_para`) | sólo **regresiones**: el diff toca únicamente dos módulos `test_*` de la raíz y tres documentos |
| guardas de aislamiento y de transitoriedad | `test_shadow_core_isolation.py`, `test_phase6_transition.py` y `test_physiology_provenance.py`: **27 verdes** (43,5 s). **Su superficie no cambió**: no se añadió ningún paquete ni se ensanchó ninguna lista de excepciones |
| guardas de los registros | los cinco bloques nuevos llevan los **seis campos en su orden** y las cinco deudas citadas **existen** en el registro de deuda (389 entradas) |

**Controles negativos, de uno en uno, cada uno con su control positivo:** G2, G3 y G4 relajadas por separado (§1.2);
el control positivo del detector de escrituras de estado; el del detector de nombres obsoletos del núcleo; el de la
familia de dos parámetros, que comprueba que un parámetro equivocado **no** coincide; y el control positivo de la
degeneración del producto (§2.1), sin el cual «idéntico en los 61 minutos» no distinguiría una degeneración
estructural de una sonda que no hace nada.

### Rojas, clasificadas contra un árbol del commit base en un `git worktree` aparte (sin `git stash`)

Comparadas rama contra base `6a2921db`, el conjunto de fallas es **byte a byte idéntico** y **ninguna se relajó**:

| rojas | dónde | estado |
|---|---|---|
| **3** nombradas en el encargo | `test_i6…[acs]` (`TD-611`), `test_l5_the_live_development_gi_authority_does_not_open_on_this_branch` (`TD-614`), `test_a1` de `test_decision_file_ids.py` (`TD-646`, trabajo ajeno) | idénticas en los dos árboles |
| **11** no nombradas | `test_physiology_decisions.py` | **preexistentes**: el conjunto de `FAILED` sale idéntico con `diff` en los dos árboles |
| **2** no nombradas | `test_decision_register.py::test_a1` y `::test_b1` | **preexistentes**, y lo que es más importante, **mis añadidos no las empeoran**: la misma lista de 19 deudas citadas sin entrada y las mismas cinco claves `TR-*` en los dos árboles |

El árbol base se creó con `git worktree add --detach` y se retiró al terminar. **No se usó `git stash` en ningún
momento**, por la razón que el entorno declara: la pila es compartida con las demás líneas de trabajo.

### Entrega

| | |
|---|---|
| rama | `phase-10-other-families`, desde `6a2921dbda81c192f9e84af925008ae3898423d3` |
| commits | tres, incrementales, con los pies exactos del encargo y **sin** nombre ni versión de modelo |
| `git rev-parse HEAD` **antes** del push | `1f9e285a0c0b8935ed4f44ddb18aaab0c5b4e309`; `origin/phase-10-other-families` **no existía** |
| **después** del push | los dos en `1f9e285a0c0b8935ed4f44ddb18aaab0c5b4e309` — **coinciden** |
| diff contra la base | 5 archivos, 2 106 líneas, **todas añadidas**; **0** archivos tocados en `clinical_core/`, el lector, `validation/`, `clinical_cases.py`, `app.py`, `development_trajectory.py`, `docs/revision/`, las concesiones y las instantáneas |
| sin | PR, merge, release ni despliegue |
