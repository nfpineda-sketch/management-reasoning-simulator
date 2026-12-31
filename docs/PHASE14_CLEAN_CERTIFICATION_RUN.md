# Fase 14 · La corrida limpia: los trece controles negativos pasan en las dos direcciones

**Rama**: `phase-14-clean-run`, desde `origin/phase-13-integration`.
**Qué es esto**: el expediente de la línea que hace **posible** una corrida de certificación de nivel 3 con la vista
previa y **0 fallas y 0 errores**. No es una certificación, no promueve ningún miembro del linaje, no escribe ningún
bloque `certification` y no cambia el estado de ninguna enmienda. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
**Qué NO es**: validación clínica, validación educativa, aprobación de un parámetro, despliegue a residentes ni
inicio del piloto. Nada de eso se tocó.

## 1 · El punto de partida, y la premisa que había que corregir

La medición publicada (`docs/PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.md`) dejó la conclusión en una frase: a la
octava enmienda le falta **una** cosa, una corrida de nivel 3 con la vista previa, sobre un candidato inmutable, con
0 fallas y 0 errores y el manifiesto cerrado. De las cuatro condiciones de la compuerta de linaje tres ya valen y
falla sólo `active_core_certified`, porque `PHASE2_AMENDMENT_8` es `CANDIDATE`.

Y dejó también una **cola larga** de fallas que esa corrida encontraría, con trece de ellas clasificadas como
`NEGATIVE_CONTROL`: pruebas que **pasan sin la vista previa** y **fallan con ella**.

La lectura de la que partía esta línea era que trece controles negativos rojos bajo la vista previa son *guardas
funcionando*. **Es falsa, y es el corazón de este trabajo.** Un control negativo existe para comprobar que algo **no**
ocurre cuando **no** debe. Si bajo la vista previa observa el linaje *de la vista previa* en vez del **real**, está
midiendo la cosa equivocada: se pone rojo porque la vista previa le contestó otra cosa, no porque la condición que
afirma haya dejado de ser cierta. Y la condición **sigue siendo cierta** con la vista previa puesta: el núcleo real
sigue sin estar certificado. Lo que hay que conseguir, entonces, no es que fallen con dignidad, sino que **pasen en
las dos direcciones**, leyendo el estado real.

El repositorio ya tenía la herramienta: la marca `real_core_lineage` que declara `conftest.py`, cuyo fixture autouse
reinstala la lectura real para la prueba marcada. Es la misma «adaptación declarada» que usaron las Enmiendas 3, 4 y
5. Lo que faltaba era aplicarla a los trece y **arreglar las cuatro que la marca sola no arregla**.

## 2 · Los cuatro residuales, por su causa

La medición previa ya los había clasificado y esta línea **no repitió ese diagnóstico**: tres son **cachés
compartidas** que sobreviven al cambio de lectura, y uno es el **ámbito de un fixture** que se construye antes de que
la marca se aplique. Arreglar una caché compartida es **invalidarla o parametrizarla**, nunca borrar la prueba.

### 2.1 · La caché, parametrizada por la lectura instalada

El plugin de la vista previa gana tres piezas, aditivas, sin quitar nada:

* `installed_reading()` y `lineage_reading_token()`: la identidad de la lectura de linaje que está instalada ahora
  mismo. El token mantiene viva la referencia en `_READINGS_ALIVE`, porque `id()` de un objeto recolectado se reusa y
  dos lecturas distintas podrían compartir clave;
* `lineage_sensitive_cache(maxsize)`: un reemplazo exacto de `functools.lru_cache` que **añade la lectura a la
  clave**. Dos lecturas distintas producen **dos entradas**, no una compartida. Conserva `cache_clear`, `cache_info`
  y `__wrapped__`, y se marca con `lineage_sensitive = True` para que sea auditable;
* `real_core_lineage_reading()`: un contextmanager que instala la lectura **real** y la restaura siempre, también si
  la prueba revienta. Sin vista previa es **inerte** —no hay `real` que instalar— y lo dice devolviendo `False`.

Con eso, `test_integration_state_report_analysis.report()` (1 función) y `test_phase12_gi_matrix_analysis`
(26 funciones memoizadas) dejan de compartir una respuesta entre las dos lecturas. Ninguna prueba se borró y ninguna
caché se eliminó: el trabajo caro se sigue reutilizando **dentro** de cada lectura.

### 2.2 · El fixture de ámbito de módulo

`test_candidate_lab.py::test_f4` dependía de un fixture `played` de **ámbito de módulo**, construido antes de que la
marca de la prueba se aplicara: la partida ya se había jugado bajo la lectura de la vista previa. Ahora el fixture
pide la lectura real explícitamente, con el mismo contextmanager, de modo que la sesión del laboratorio se juega
contra el estado real del linaje. La nota del propio `test_f4` que decía que la marca «NO lo arregla» quedó
actualizada: lo que no lo arregla es la marca **sola**.

## 3 · Que siguen mordiendo

Un control negativo que pasa en las dos direcciones no vale nada si pasa **siempre**. El control positivo de esta
línea instala una lectura falseada que contesta `CERTIFIED` y que, **a propósito, no tiene atributo `real`**: ni la
marca ni `real_core_lineage_reading()` pueden deshacerla. Con ella puesta, cada control negativo tiene que ponerse
**rojo**.

* los **12** invocables se ponen rojos, todos con `AssertionError`, y la lectura queda restaurada al terminar
  (comprobado aparte, para que el control positivo no contamine lo que viene después);
* el 13.º, `test_candidate_lab::test_f4`, no es invocable sin su arnés caro, así que su mordida se mide **en su
  mecanismo**: `runtime_shadow_families.RegionEnsemble.open('gi_bleed', 'gi_bleed_57m')` con la lectura real
  **refusa** —«the live common core PHASE2_AMENDMENT_8 is not a certified member of the core lineage: CANDIDATE
  (active_core_certified)»— y ofrece **0** testigos; con la condición falseada, `refused is None` y **3** testigos.

## 4 · `TD-1901`: el ancestro que recomputaba por otro nombre

`rebuilt_predecessors()` ofrecía **7 de 8** ancestros a una reconstrucción histórica declarada. El hueco era la
**primera** enmienda: la etapa viva la recomputa con `amendment_1_verifies`, no con `amendment_N_digest_now`, que es
el nombre que `rebuilds_of` deriva. La consecuencia era real: una concesión ligada a la primera enmienda no se podía
abrir en una reconstrucción histórica.

Se cerró aceptando la **segunda forma declarada**, y la vía nueva pide **más** que la primaria, no menos. Para contar,
una etapa tiene que traer las tres cosas a la vez: `digest_recomputes is True`, `reversal_proven is True`, y que el
digesto contra el que ese veredicto se midió sea **el de la entrada del linaje** —y para eso todas las etapas del
linaje tienen que declarar el mismo `AMENDMENT_N_DIGEST`, o la función devuelve `None` al primer desacuerdo—. Seis
controles negativos comprueban que refusa: sin el recomputo, sin la reversión probada, con algo que no es un mapeo,
con algo que revienta, con un valor verdadero que no es `True`, y con un digesto declarado que no es el del linaje.

Resultado medido: **8 de 8**, la primera por `amendment_N_verifies` y las otras siete por `amendment_N_digest_now`.
`clinical_core/` no se tocó.

## 5 · `TD-1903`: las precedencias, ejecutables

Lo que cada etapa **declara** que la sostiene (`stands_on`) contra lo que el linaje **fija** dejó de ser un párrafo y
pasó a ser una función: `standing_from_the_lineage`, `declared_standing`, `members_declaring_standing` y
`stands_on_problems`, por miembro. Medido: sólo la **séptima** tiene problemas —**5**: cuatro digestos equivocados
nombrando a la segunda, la tercera, la cuarta y la quinta, y la quinta sin declarar—; la **octava**, **0**. Las tres
primeras enmiendas no declaran precedencia porque son anteriores a la convención, y eso se mide, no se supone.

El desacuerdo de la séptima **no se corrigió en la fuente**: corregir un `stands_on` es cambiar lo que una etapa
declara de sí misma, y la etapa es de otra línea. Queda detectable y escrito (`TD-2001`).

## 6 · `TD-1904`: los archivos sintéticos en el checkout compartido

La corrida de nivel 3 reparte **cuatro** fragmentos de trabajo sobre el **mismo** checkout. Un arnés que escribe un
archivo sintético en el árbol produce fallas que **no se reproducen en local**, porque dependen de qué otro proceso
estaba recorriendo el árbol en ese instante.

El barrido AST de esta línea encontró **tres** arneses, no uno. Un *archivo sintético* es, con precisión, una ruta con
**escritura y borrado** o con **dos escrituras** en la misma función; una publicación idempotente del registro propio
de un módulo no lo es, y el control positivo comprueba que el barrido distingue las dos formas y no confunde la
tercera. Los tres se arreglaron **sin perder una sola afirmación**:

* `test_tree_syntax_sweep::test_b1` escribía un `.py` **roto** en la raíz. Ahora el control positivo va en dos partes:
  que el alcance por omisión **es** la raíz de verdad, comprobado por identidad y **sin escribir nada**, y que un
  `.py` roto en la raíz de un alcance con la **misma forma** se detecta con su línea y su mensaje mientras un archivo
  válido al lado no;
* `test_derived_documents_analysis.crecimiento_del_arbol` escribía en la raíz un **módulo raíz** nuevo, mientras ocho
  pruebas del árbol afirman que los módulos raíz de la aplicación son 370;
* `test_derived_documents::test_d1` y su control **tocaban y restauraban** tres documentos que muchas otras pruebas
  leen, entre ellos el propio registro de deuda técnica.

Los dos últimos miden ahora en una **copia del árbol por enlaces duros y en otro proceso**, donde la sonda nace y
muere. El costo bajó: el archivo pasa de ~42 s a ~38 s. Sobre el árbol de `phase-13-integration` el barrido señala
exactamente esas cuatro funciones; sobre éste, **cero**.

## 7 · Lo que la reparación rompió, y por qué eso es la prueba de que reparó

Tres pruebas de la línea de los requisitos afirmaban **la existencia** de lo que aquí se arregló. Las tres se
actualizaron para afirmar lo contrario, cada una más estricta que antes, y ninguna se borró, se desseleccionó ni se
saltó:

* `test_b4` afirmaba que la primera enmienda recomputa «por otro nombre y eso tiene consecuencia», con 7 de 8. Ahora
  afirma 8 de 8 y que la vía declarada es la que cuenta;
* `test_j1` afirmaba que un control positivo escribe un `.py` roto en la raíz mientras los censos la recorren. Ahora
  afirma que **la carrera está cerrada**: la sonda está en un árbol temporal, el control positivo no perdió nada, las
  dos condiciones **estructurales** siguen intactas —el verificador sigue corriendo varios archivos a la vez sobre el
  mismo checkout, el nivel 3 sigue pidiendo cuatro, y 57 censos siguen recorriendo el árbol— y el barrido del árbol
  entero no encuentra **ningún** arnés que escriba un archivo sintético;
* `test_i3` afirmaba que el registro sellado de esa línea «se regenera idéntico con el mismo código». **Estaba roja
  en la base** antes de que esta línea tocara nada, en dos cabezas distintas, porque el registro fija el digesto de
  `runtime_shadow.py` y otra línea lo movió al integrar. Se cerró como manda el contrato: con un **registro sucesor**
  (`PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS_SUCCESSOR_1.json`), que nombra al antecesor por el digesto que el índice
  fija y declara **derivadas** las piezas del código generador que se movieron. El antecesor no se tocó. Ver
  `TD-2004`.

## 8 · Lo que esta línea no hizo

No promovió ninguna enmienda. No editó ningún `docs/revision/PHASE2_AMENDMENT_*.json`. No escribió ningún bloque
`certification`. No marcó retrospectivamente la sexta ni la séptima como certificadas. No despachó la corrida de
certificación: **la despacha quien integra**, con la evidencia de la corrida real. No tocó `clinical_core/`, el
lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las instantáneas ni
`docs/PHASE14_FOTO_ANTES_GI.json`. No reescribió ningún registro sellado: `docs/revision/` creció en uno.
No hay ni un `skip`, ni un `xfail`, ni una deselección, ni una excepción nueva para que algo pase, y una prueba lo
comprueba por AST sobre los archivos tocados.

## 9 · Lo medido, con sus cifras

Todo con `python3.11`, nunca con `-I`, y con `-rs` para que un **saltado** no se lea como un pasado.

### 9.1 · El objetivo central

| | sin vista previa | con vista previa |
|---|---|---|
| los 13 controles negativos, **un archivo por proceso** | **13 PASSED** | **13 PASSED** |

Antes de esta línea, y sobre el mismo árbol: **13 PASSED** sin la vista previa y **13 FAILED** con ella, que es
exactamente lo que la medición publicada decía.

### 9.2 · El arnés de la línea

`test_clean_certification_run.py`: **35 passed** sin la vista previa (166 s) y **35 passed** con ella (165 s).
Mide, entre otras cosas, que los trece llevan la marca, que la lista es idéntica a la cola larga publicada, que **no
hay ni un `skip` ni un `xfail`** nuevo en los archivos tocados (por AST), que el control positivo pone rojos a los
doce invocables y muerde en el mecanismo del decimotercero, que dos lecturas producen dos entradas de caché, que los
ancestros son 8 de 8 y la vía refusa en seis controles, que el barrido no encuentra archivos sintéticos, y que la
compuerta sigue cerrada con `failed == ["active_core_certified"]` y `COMMON_CORE_RUNTIME_AUTHORITY is False`.

### 9.3 · Los arneses tocados, un archivo por proceso

`test_runtime_shadow_evidence.py` 54 · `test_tree_syntax_sweep.py` 5 · `test_derived_documents.py` 46 ·
`test_eighth_certification_requirements.py` 37 · `test_decision_file_ids.py` 39 · `test_verification_blocks.py` 87 ·
`test_decision_register.py` 11 · `test_integration_cost.py` 46 · `test_phase3_historical_record_versioning.py` 31 ·
`test_phase12_gi_matrix.py` 54 · `test_integration_state_report.py` 8 · `test_candidate_lab.py` 70 ·
`test_integration_levels.py` 13 · `test_candidate_failure_classification.py` 4 ·
`test_authority_halted_by_candidate_lineage.py` 6 · `test_authority_transfer_itinerary.py` 8 ·
`test_arrival_heart_rate_decomposition.py` 8. **Todos verdes, 0 fallas y 0 errores.**

### 9.4 · El bloque obligatorio antes de publicar

* `python3.11 run_regressions.py` → **56/56** activas, 10 retiradas;
* `test_phase3_dormant_guards.py` **con** la vista previa → **42 passed**;
* los tres censos → **370 `[]` `[]`**;
* `censo_y_grafo` → **46 passed**; `aislamiento` → **9 passed, 5 skipped**, los cinco **declarados** y con su razón
  escrita: la compuerta refusa el núcleo activo porque es `CANDIDATE`, que es el estado declarado de una enmienda en
  certificación y no un defecto; con la vista previa corren.

### 9.5 · Tres rojos previos más, que ninguna de las dos lecturas de la cola larga traía

Medidos en un worktree limpio de `origin/phase-13-integration`, **antes** de que esta línea tocara nada, y reparados
aquí:

1. `test_eighth_certification_requirements::test_i3` — el registro sellado fija el digesto de `runtime_shadow.py`, que
   otra línea movió al integrar (`TD-2004`);
2. `test_phase3_historical_record_versioning::test_v9` — el pin del índice describía **175** entradas y la base trae
   **176**;
3. `test_derived_documents::test_a1` — la resolución de `TD-1905` añadió una guarda byte a byte sin registrarla en el
   mapa, y el censo se descubre solo para que eso se note.

Las tres se parecen y la lección es una: una medición publicada contra su propia cabeza **envejece al integrar**, y
el rojo que produce no dice «esto se midió en otra rama» sino «el contenido no reproduce». Con esto, la cola larga
real de este árbol no es 17 ni 21: era **24**, y las clases nuevas no son controles negativos sino artefactos de
medición.
