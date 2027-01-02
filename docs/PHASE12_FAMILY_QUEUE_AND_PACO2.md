# Fase 12 · la cola de las demás familias, y la PaCO₂ publicada donde el mecanismo ya la calcula

**Alcance.** Este documento cubre los dos entregables del apartado de familias clínicas del mandato del 2026-12-30:
la cola de las **once** familias restantes priorizada por los **seis** criterios que el mandato enumera, y la
publicación de la PaCO₂. No cubre la hemorragia digestiva, que es el encargo de otra línea, ni `candidate_lab/`.

**Lo que este ciclo NO hace.** No elige ninguna familia, no calibra ni aprueba ninguna magnitud clínica, no abre
ninguna enmienda del núcleo, no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no
cambia lo que ve el residente, no toca el lector, `clinical_core/`, `family_engine.py`, `clinical_cases.py`,
`validation/`, los baselines, las instantáneas, las concesiones ni ningún registro sellado, y no inicia el piloto.

**Dónde está la medición.** `test_phase12_families_analysis.py` (capa de **sólo lectura**, prefijo `test_` a
propósito para quedar fuera del censo de módulos raíz) y su arnés `test_phase12_families.py` (40 pruebas).
Huella de `measured()`: `741bfc41f7bc6cf3f50b0058462c709878e5bdc085bb99f32cc34f4171c8c933
>
> *[2026-12-31, `TD-1062` · POR QUÉ LA HUELLA SE MOVIÓ Y POR QUÉ LA ANOMALÍA DE ABAJO QUEDA EXPLICADA. La huella
> anterior era `64f3da88…`. Dos cosas, medidas y separadas:
>
> 1. **Un defecto de medición, reparado en la fuente.** El barrido de «quién podría leer la PaCO2» se saltaba las
>    copias del repositorio que un agente tiene abiertas con `".claude" in path.parts` sobre la ruta **absoluta**.
>    Cuando el árbol medido ES una de esas copias —que es donde corre un agente— esa condición es cierta para TODOS
>    los archivos, así que el barrido no miraba ninguno y devolvía **cero** importadores de las dos capas. Eso es
>    exactamente la anomalía que la nota de abajo registró sin explicación: `8e8d4d44…` es el valor que da el barrido
>    **vacío** y `64f3da88…` el que daba un árbol limpio. Ahora el filtro se mide relativo a la raíz del árbol y un
>    control exige que el barrido no se quede vacío, así que las dos clases de árbol dan el mismo número.
> 2. **Un importador más, y es de prueba.** Con el barrido arreglado, la única diferencia real frente a `64f3da88…` es
>    que `test_asthma_distress_candidate_analysis.py` —de la línea del candidato del asma, que esta página ya cita en
>    §6.2— importa ahora la capa que publica la PaCO2. Lo que este documento afirma **no cambia**: fuera del código de
>    prueba sigue habiendo **cero** lectores, en las dos capas, y por eso la PaCO2 no llega a ninguna pantalla.
>
> Ninguna de las seis cifras de ninguna familia se movió: las otras 16 claves de `measured()` son idénticas.]*
>
> *[2026-12-30, al integrar: la huella publicada al escribir este documento era `8e8d4d44aeac…`, que **no reproducia ni en su propia rama** --medido en un worktree limpio de `8169d389`, donde `fingerprint()` ya daba la de arriba: se midio, se siguio trabajando y no se actualizo--. La de arriba es la que el arbol mide. Que no tapa ninguna cifra esta medido aparte: las **17** claves de `measured()` son identicas byte a byte entre esa rama y el arbol integrado, asi que la integracion no movio ninguna de las seis cifras de ninguna familia.]*`.

> **2027-01-02 · Actualización del indicador dinámico.** Recomputación sobre A9:
> las cinco cifras de cabecera siguen siendo 19/12, 18, 29, 33 y 13.
> La huella anterior era `853419707187c63c1254dd9aac9c4c02c86938001154fea9a8e2429e550a95c9`.
> El censo actual sí encuentra un lector no de prueba de la vista respiratoria
> (`gi_acid_lactate/__init__.py`) y dos del sitio de laboratorio
> (el anterior y `laboratory_route/__init__.py`). Las afirmaciones de cero
> lectores de diciembre pertenecen a esa medición, no a la actualidad.
> Este censo de importaciones no demuestra por sí solo autoridad ordinaria.

---

## 1 · Los seis criterios, y de dónde sale cada cifra

El mandato enumera seis. Ninguno se interpreta: cada uno se ata a una fuente del árbol y se mide.

| # | criterio del mandato | nombre interno | dirección | de dónde sale la cifra |
|---|---|---|---|---|
| C1 | número de pacientes cubiertos | `patients_covered` | más es mejor | variantes de la familia en `clinical_cases.FAMILIES` que `phase5_families.arrival` consigue anclar |
| C2 | mecanismos comunes nuevos requeridos | `new_common_mechanisms_required` | **ambigua** | observables con arribo declarado que el núcleo **no** reproduce exacto en todos sus casos anclables |
| C3 | intervenciones conectables | `connectable_interventions` | más es mejor | acciones del motor heredado que el mapeo del adaptador ya cubre |
| C4 | observables transferibles | `transferable_observables` | más es mejor | observables que el núcleo reproduce **exactamente** (0,000 de error) en **todos** los casos anclables |
| C5 | capacidad educativa | `educational_capacity` | más es mejor | cursos que la sala distingue de esperar, re-medidos con `phase5_families.sixth_census.gate_row` |
| C6 | dependencias heredadas retiradas | `legacy_dependencies_retired` | más es mejor | módulos raíz que `family_engine.py` importa y que **sólo** esa familia ejecuta, trazados con `sys.setprofile` |

**C2 es la única entrada que el mandato no fija.** «Mecanismos comunes nuevos requeridos» puede leerse como **coste**
(cuantos menos falten, antes se migra) o como **valor** (migrar lo que más fisiología común estrena). El criterio no
se elige: la cola se da en las **dos** lecturas, y la sensibilidad dice qué cambia. Esa es la diferencia material:
**bajo la lectura de valor, `trauma` —que no tiene adaptador— entra en la frontera.**

**C1 y C2/C4 salen de la misma comparación**, hecha una sola vez por familia: se construyen las anclas del caso desde
el banco, se corre el integrador del núcleo y se comparan los ocho observables con arribo declarado. C4 cuenta los que
salen exactos en **todos** los casos; C2, los que no. No hay tolerancia que elegir: un error de 0,000 es un error de
0,000.

---

## 2 · La tabla medida

| familia | adaptador | C1 pacientes | C2 mecanismos nuevos | C3 conectables | C4 observables | C5 educativa | C6 heredadas |
|---|---|---|---|---|---|---|---|
| `acs` | sí | **6** | 3 | 0 | 7 | 0 | **1** |
| `pulmonary_embolism` | sí | 2 | 2 | 1 | 7 | 1 | 1 |
| `pulmonary_edema` | sí | 2 | 3 | 0 | 6 | 2 | 0 |
| `asthma` | sí | 2 | 2 | 1 | 7 | **3** | 1 |
| `opioid` | sí | 2 | 2 | 1 | **8** | 2 | 1 |
| `hypoglycemia` | sí | 3 | 2 | 1 | 7 | 1 | 1 |
| `bradycardia` | sí | 3 | 6 | 0 | 7 | 2 | 1 |
| `anaphylaxis` | sí | 1 | **1** | **3** | 7 | **3** | 1 |
| `pneumonia` | sí | 2 | **1** | 2 | 7 | 2 | 0 |
| `trauma` | sí | 2 | **1** | **4** | 7 | **3** | 1 |
| `renal_colic` | **no** | 2 | 6 | 0 | 7 | 1 | 0 |

**Cabeza de cada criterio, por separado:** C1 `acs` (6) · C2 `anaphylaxis` y `pneumonia` (1, empatadas) · C3
`anaphylaxis` (3) · C4 `opioid` (8) · C5 `asthma`, `anaphylaxis` y `trauma` (3, empatadas) · C6 `acs` (1, **con ocho
familias empatadas**). **La cabeza no es la misma bajo ningún par de criterios**, así que la cola no puede darse como
un número único sin inventar pesos.

**C6 apenas discrimina:** ocho de las once retiran exactamente una dependencia exclusiva y tres no retiran ninguna.
`family_engine.py` importa 33 módulos raíz y **13** los ejecutan las doce familias: son genéricos y no los retira
nadie. Además la traza mide ejecución y no fisiología, lo que sobreestima en dos familias (`TD-830`).

---

## 3 · La cola

No se inventan pesos: se da la **frontera de Pareto** —las familias que ninguna otra gana o empata en los seis
criterios a la vez— y dentro de ella el orden es por en cuántos criterios cada familia está en la cabeza.

**Lectura de C2 como coste** (cuantos menos mecanismos falten, antes):

| orden | familia | encabeza en | por qué está |
|---|---|---|---|
| 1 | `trauma` | **4** de 6 | encabeza C3 y empata la cabeza de C2, C5 y C6 |
| 2 | `acs` | 2 | seis pacientes, el doble que ninguna otra |
| 3 | `opioid` | 2 | ocho observables exactos, el máximo del banco |
| 4 | `bradycardia` | 1 | tres pacientes y dos cursos |
| 5 | `hypoglycemia` | 1 | tres pacientes, una intervención conectable |

Fuera de la frontera, cada una con quién la domina: `anaphylaxis`, `asthma` y `pneumonia` (**sólo** `trauma` a cada
una), `pulmonary_edema` (`asthma`, `opioid`, `pneumonia`, `trauma`), `pulmonary_embolism` (`asthma`, `hypoglycemia`,
`opioid`, `trauma`), `renal_colic` (siete).

**Lectura de C2 como valor** (migrar lo que más fisiología común estrena): **`trauma`**, `acs`, `asthma`, `bradycardia`,
`opioid`, `hypoglycemia`. Las otras cinco quedan fuera.

*[2026-12-31, `TD-1102`: esta cola cambió de cabeza **porque la familia que la encabeza ya se integró**. La fila de
`trauma` pasó de «no» a «sí» en C1 y, con su adaptador registrado, sus mecanismos comunes faltantes bajaron de 5 a 1 y
sus intervenciones conectables subieron de 0 a 4; con eso domina a `anaphylaxis`, a `asthma` y a `pneumonia`, que
antes estaban en la frontera. La cola se diseñó para **no** excluir a una familia por no tener adaptador (§3.1), y esa
prohibición sigue comprobada; lo que no se declaró nunca es la simétrica: tampoco excluye a una familia por **sí**
tenerlo, así que la que acaba de integrarse puede encabezarla. Mientras eso no se decida, la cabeza de esta cola **no
es una recomendación de qué integrar a continuación**: las cifras de `trauma` son las de una familia ya integrada.
Nada se recalibró y ninguna otra fila se movió por este ciclo.]*

### 3.1 · La prohibición del mandato, comprobada y no prometida

> «La cola de familias **no debe excluir automáticamente** a una familia porque todavía no tenga adaptador.»

Hoy son **dos** las familias sin adaptador: `trauma` y `renal_colic`. La prohibición se comprueba en tres pasos:

1. **Las seis cifras de las dos están todas medidas.** Ninguna es `None`, ninguna fila se salta: C1, C2 y C4 salen de
   construir las anclas **desde el banco** y correr el integrador del núcleo sin pasar por ningún adaptador, que es lo
   que hace medible a una familia que no lo tiene.
2. **`trauma` llega a la frontera** bajo la lectura de valor de C2. Eso sólo puede ocurrir si no se la excluyó antes
   de comparar.
3. **Quien queda fuera, queda fuera por una familia nombrada** que la gana o la empata en los seis a la vez: a
   `trauma`, bajo la lectura de coste, la domina **`asthma` y nada más**.

### 3.2 · Lo que la cola NO dice

No dice que haya que migrar todo lo de una familia. El mandato avisa: «no traslades indiscriminadamente todas las
constantes específicas de una enfermedad al núcleo». La cifra C2 cuenta **qué falta**, no **qué se debe mover**:
cuáles de esos mecanismos son comunes y cuáles son de la enfermedad es la decisión que la cola deja abierta.

---

## 4 · La vigencia de lo que el mandato manda reutilizar

### 4.1 · `docs/PHASE4_FAMILY_PRIORITIES.md` · la cita sigue vigente, la cola no es comparable

**Vigente.** Las doce cifras de cursos distinguibles que ese documento publicó se re-midieron jugando encuentros
reales con `sixth_census.gate_row`, y **las doce coinciden**: `acs 0`, `anaphylaxis 3`, `asthma 3`, `bradycardia 2`,
`gi_bleed 2`, `hypoglycemia 1`, `opioid 2`, `pneumonia 2`, `pulmonary_edema 2`, `pulmonary_embolism 1`,
`renal_colic 1`, `trauma 3`. C5 las reutiliza tal cual.

**Desfasado.** Ese documento ordena **entre las familias con adaptador** y deja las demás fuera antes de comparar, que
es lo que el mandato prohíbe; y su lista de familias sin adaptador está desfasada en los dos sentidos —la tabla dice
tres, el resumen de `CLAUDE.md` dice seis, **hoy son dos**: `bradycardia` recibió el suyo el 2026-12-28—. El documento
**no se reescribe**: es el registro de su etapa, y su cola por vías comunes sigue siendo una lectura válida de otro
criterio (`TD-834`).

### 4.2 · `docs/PHASE5_SEVENTH_FAMILY.md` · la conclusión está vigente; el criterio está agotado y una premisa ya no se sostiene

**Vigente.** `seventh_census.the_seventh()` re-medido da `there_is_no_seventh = True`, `candidates_in_order = ()` y
los mismos rechazos: `asthma`, `bradycardia` y `trauma` por `NO_ESTRENA_NINGUN_MECANISMO_COMUN`.

**Hallazgo.** El criterio con que se eligió la sexta familia **está agotado y ya no puede ordenar nada**: de las doce
familias, **ninguna** estrena ninguno de los dos acoplamientos que siguen sin estrenar (`collapse` y
`preload_congestion`). Por eso la cola de este ciclo no puede usarlo y mide los seis criterios del mandato.

**Premisa que ya no se sostiene.** Ese documento funda en `pump_reserve = 0.5` que la congestión por precarga alcanza
a **un** paciente del banco. Medido hoy por tres caminos que no citan al documento:

| medición | resultado |
|---|---|
| menciones de `pump_reserve` en `clinical_cases.py` | **0** |
| casos anclables del banco medidos | **29** |
| de ésos, con reserva de bomba reducida (`< 1.0`) | **0** |
| `clinical_core.acs_reference.anchors().pump_reserve` | **0,5** — la referencia fija de la Fase 2, que no es un paciente |

El propio documento ya trae su corrección del 2026-12-29, y `test_concurrent_mechanisms_analysis.py` y `TD-623` siguen
repitiendo la premisa. **No cambia ninguna de las seis cifras de esta cola**: C2 la toca sólo a través de
`still_without_a_premiere`, y un acoplamiento que alcanza a cero pacientes sigue sin estrenarse igual que uno que
alcanza a uno — la conclusión «no hay séptima familia» se **refuerza**. Declarar que algún caso **debe** llevar una
reserva reducida es elegir una magnitud clínica, y queda como decisión docente (`TD-804`).

---

## 5 · La PaCO₂: dónde se calcula, y por qué no llegaba

> «Para la insuficiencia respiratoria, publica la PaCO₂ donde el mecanismo ya la calcula.»

**Dónde se calcula.** En `clinical_core.derived.respiration()`, que devuelve diez cantidades, entre ellas `paco2` y
`ph`, a partir de la ventilación y la carga ácida. Está calculada desde la Fase 7 y es reproducible.

**Por qué no llegaba a ninguna pantalla ni a ningún panel.** Tres cortes, todos medidos:

1. **`Derived.to_dict()` tiene 17 campos y ninguno es `paco2` ni `ph`.** La vista que una pantalla leería no la lleva,
   así que el panel del laboratorio del candidato —que copia esos 17 campos— tampoco. Meterla ahí **exigiría abrir una
   enmienda del linaje**, que este encargo no abre.
2. **`runtime_respiratory_view.py` lo importan 15 módulos y los 15 son `test_*`.** Ningún módulo de la aplicación lo
   lee: la capa que sabría presentarla no tiene lectores.
3. **El sitio de escritura del laboratorio declaraba dos dominios y no el tercero.** `laboratory_site.FIELDS` tenía
   `hemoglobin_g_dl` y `lactate_mmol_l`; el dominio «respiración y equilibrio ácido-base» figuraba como el que **no
   tenía dónde aterrizar** (`TD-670`, `TD-671`).

**Qué dice el motor heredado.** Las familias que trata como insuficiencia respiratoria son exactamente dos, y la
condición se lee por árbol sintáctico, no se cita: `respiratory_failure = state["engine_family"] in {"asthma",
"opioid"}` en `family_engine::_diagnostic`, que publica `paco2_mm_hg = round(pco2)` — **cero decimales, mmHg**.

---

## 6 · Lo que se publicó, y la medición antes y después

Publicar **no exigió elegir ninguna magnitud**. El criterio de retiro que `TD-670` escribió para el tercer dominio era
explícito —«que el núcleo produzca un valor ácido-base que un adaptador registrado pueda leer; entonces el campo se
declara en `laboratory_site.FIELDS` con su unidad leída del laboratorio heredado»— y quedó cumplido: la unidad
(`mmHg`) y los cero decimales se **leen** de `family_engine::_diagnostic`, no se eligen.

**La medición, sobre el mismo árbol, quitando y poniendo el campo en una copia de `FIELDS`:**

| | antes | después |
|---|---|---|
| campos del sitio del laboratorio | 2 | **3** |
| `paco2_mm_hg` tiene destino | no | **sí** |
| dirección `insuficiencia_respiratoria_cuatro` | `SIN_DONDE_ATERRIZAR` | **`ALCANZABLE`** |
| casos del banco en que el núcleo produce un valor | 22 | 22 (**sin cambio**) |
| casos cuyo arribo publicado es el del paciente autorizado | 18 | 18 (**sin cambio**) |
| **lectores de la aplicación que lo consumen** | **0** | **0** |

### 6.1 · La compuerta de fidelidad: publica, y falla cerrado

El mandato pone dos límites —no contar como integración efectiva lo que la aplicación no lee, y no sustituir en
silencio un valor del núcleo por el del motor heredado—. `runtime_respiratory_view.acid_base_publication` los respeta:
compara el valor con el gas que el caso **declara** y clasifica el arribo en cuatro clases. Sobre los 31 casos del
banco: **19 publicables, 12 rechazados**, y todo valor aceptado **declara que no es el valor del paciente**
(`is_the_patients_value = False`).

| clase | casos | ejemplo |
|---|---|---|
| es el arribo autorizado (error 0,000 mmHg) | **18** | los seis de ACS, los dos de opioide, tres de bradicardia… |
| por debajo del dígito que la pantalla muestra | 1 | `pneumonia_46f` (+0,41) |
| **no es el paciente autorizado** → **rechazado** | 3 | `asthma_24f`, `asthma_49m`, `pneumonia_83m` |
| el núcleo no produce valor → rechazado | 9 | `gi_bleed` ×2, `renal_colic` ×2, `trauma` ×2, … |

### 6.2 · El hallazgo material: la familia que el motor llama respiratoria es la que falla

De las dos familias que el motor heredado trata como insuficiencia respiratoria, **el opioide sale exacto en sus dos
casos** y **el asma es el paciente contrario**: el banco declara `asthma_24f` hipocápnica (31 mmHg) y el núcleo la
publica hipercápnica (48,69). El signo clínico está invertido.

La causa está medida y es **anterior** a esta publicación: el perfil del asma lleva la mecánica respiratoria encendida
con `distress_to_respiratory_drive_gain = None`, así que el núcleo no traduce el distrés en pulsión respiratoria y
expresa 21,6 /min donde el caso declara 34. `pneumonia` sí declara esa ganancia (1,5) y su error cae a ±1 mmHg.
Declararla para el asma **es elegir una magnitud clínica**, y no se elige: queda en `TD-831`, y la compuerta rechaza
esos dos casos en vez de taparlos.

### 6.3 · Lo que la publicación todavía NO es

**No es integración efectiva**, y el mandato prohíbe contarla como tal. Falta, medido:

1. **Ningún lector de la aplicación lo consume** (`COMMON_VIEW_READERS` vacío; los 15 importadores son `test_*`).
2. **Ningún escritor registrado lo escribe**: ninguna concesión nombra un dominio de laboratorio —`AUTHORITY_DOMAIN`
   es la tripleta de la presión— y `authority_problems()` nunca queda vacía (cinco bloqueos, `TD-652`).
3. **`family_engine::_diagnostic` recalcula el gas a pedido**, así que la pantalla seguiría mostrando el del motor.
4. **Cambiar lo que ve el residente sigue sin autorización docente.**

Y **no necesita**: ninguna magnitud nueva, ninguna enmienda del linaje, ninguna ganancia que un perfil no declare, y
ningún cambio en `clinical_core/` (que no se tocó).

---

## 7 · Efecto colateral declarado

Darle destino al campo **deja desfasada la elección publicada** en `docs/PHASE10_OTHER_FAMILIES.md` §4: con cinco
direcciones alcanzables en vez de cuatro, el criterio elegiría `insuficiencia_respiratoria_cuatro` (3 de 3 rutas de su
entrada en un mismo paciente) en vez de `bradicardia_ritmo_bloqueo_farmaco_escape` (3 de 4). **El trabajo de la cadena
de la conducción —Enmienda 6— no se deshace ni se pone en duda**; lo que queda desfasado es la frase que dice cuál
elegiría el criterio hoy. **No se re-eligió la dirección**: es decisión docente (`TD-833`).

---

## 8 · Estado, sin mezclar las categorías

| categoría | qué cae aquí |
|---|---|
| **implementado** | la capa de medición y su arnés; el campo `paco2_mm_hg` del sitio del laboratorio; la compuerta de fidelidad de `runtime_respiratory_view` |
| **ejecutado experimentalmente** | las seis cifras de las once familias; el censo de PaCO₂ de los 31 casos; la traza de dependencias heredadas; el antes/después |
| **integrado efectivamente** | **nada** · ningún lector de la aplicación consume la PaCO₂ del núcleo |
| **certificado técnicamente** | **nada de este ciclo** · el linaje activo sigue en `CANDIDATE` |
| **validado clínicamente** | **nada** |
| **validado educativamente** | **nada** · ninguna persona docente revisó esta cola |
| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |

---

## 9 · Decisiones pendientes

1. **Qué cola ordena el trabajo** y, dentro de ella, **cómo se lee C2** —coste o valor—: es la única entrada no medida,
   y cambia si `trauma` entra o no en la frontera (`TD-834`).
2. **Qué mecanismos de una familia son comunes y cuáles de la enfermedad**: la cifra C2 cuenta qué falta, no qué se
   debe mover.
3. **La ganancia de distrés a pulsión respiratoria del asma**, o que el mapeo certificado declare que no cubre su
   PaCO₂ de llegada (`TD-831`).
4. **Si la siguiente dirección sigue siendo la cadena de la conducción** o pasa a ser la insuficiencia respiratoria
   (`TD-833`).
5. **Si algún caso del banco debe declarar una severidad de llegada** —reserva de bomba incluida— (`TD-804`).
6. **Si la PaCO₂ debe llegar a una pantalla**: hoy no la lee nadie, y llevarla al derivado exigiría una enmienda del
   linaje.
7. **La clasificación de los 33 módulos raíz** del motor en fisiología de la enfermedad, mecanismo común y
   presentación, que es lo que haría de C6 una cifra de fisiología y no de ejecución (`TD-830`).

*[2026-12-31, al integrar la familia del trauma: la huella pasa de `53a1ddb3…` a `85341970…` porque
`measured()` cubre la tabla de los seis criterios y la fila de esa familia cambió al registrarse su adaptador.
**Las cinco cifras de cabecera se comprobaron una a una y las cinco siguen coincidiendo**: la divergencia está en un
bloque que este documento no muestra. Se edita a mano porque este análisis **no tiene escritor**, que es justamente lo
que `TD-901` dejó dicho que seguiría pasando; la medición no se tocó, sólo se pone al día la huella que la nombra.]*
