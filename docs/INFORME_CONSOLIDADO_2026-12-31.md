# Informe consolidado de cierre — 2026-12-31

**Responde al apartado 36 del Mandato Maestro Definitivo del 2026-12-31**, que pide un informe consolidado con siete
secciones A–G. **Rama:** `phase-14-informe-36`, desde `origin/phase-13-integration` (`499bdf25`). **Intérprete:**
`python3.11`.

**Qué es este documento.** Prosa escrita a mano, como `docs/PHASE14_VERIFICATION_BLOCKS.md`: **ningún módulo lo genera
y ninguna guarda lo compara byte a byte**, así que no está declarado en `test_derived_documents_analysis.GENERADOS`.
Si una cifra de aquí y una prueba no coinciden, **manda la prueba**.

**Qué NO es.** No certifica nada, no promueve ningún miembro del linaje, no valida fisiología ni educación, no aprueba
ninguna magnitud, no amplía ninguna autoridad, no registra ninguna revisión humana, no cambia lo que ve el residente,
no persiste nada y no inicia el piloto. No tocó `clinical_core/`, el lector, `family_parser.py`,
`active_order_context.py`, `family_engine.py`, `clinical_cases.py`, `cognitive_generator.py`, `validation/`, los
baselines, ningún `docs/revision/*.json` sellado ni `demo-estable`. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

---

## 0. Cómo leer las cifras de este informe

El mandato manda describir **el último estado realmente comprobado, no resultados esperados**. Por eso cada cifra de
este informe lleva una de tres procedencias, y nunca se mezclan:

| marca | qué significa |
|---|---|
| **[medido]** | lo ejecuté yo en este árbol, con el comando que aparece en §E.9 |
| **[leído]** | lo leí de un documento o de un registro sellado del repositorio, y **no** lo re-medí |
| `<<PENDIENTE: …>>` | depende de algo que está en vuelo: **no se estima**, se deja el hueco literal |

> *[cierre del 2026-12-31, tras la integración]* **Los dos huecos que este informe dejó literales están cerrados**, con lo medido y no con lo esperado: la corrida de certificación `53011626726` terminó con **11 fallas y 0 errores**, y la línea de sustitución efectiva entregó y quedó integrada en `3bd1df75`. Ninguna de las dos cosas mueve una sola cifra de las secciones B y E, y el informe lo dice en cada sitio donde antes estaba el hueco. La fila de arriba se conserva porque describe el mecanismo, no porque quede algo pendiente: a esta fecha **no queda ningún `<<PENDIENTE>>` sin cerrar** en el cuerpo del informe.

**Los dos huecos que este informe deja abiertos a propósito**, para que quien lo cierre sólo tenga que sustituirlos:

* `**completada el 2026-12-31, con 11 fallas y 0 errores** (la anterior tenía 23). Dos de los cuatro fragmentos del nivel 3 salieron verdes; las 11 se concentran en **tres** archivos: `test_trajectory_package.py` (7), `test_review_package.py` (3) y `test_phase3_grant_supersession.py` (1). Fragmento 0: 5978 pruebas, 8 fallas, 0 errores, 3 omitidas, **0 por configuración**; fragmento 1: 6016 pruebas, 3 fallas, 0 errores, 59 omitidas, **0 por configuración**. Es decir: la Enmienda 8 **NO está certificada técnicamente**, y lo que falta son esas 11. Una línea separada trabaja en ellas al cierre de este informe`
* `**entregada e integrada el 2026-12-31** (rama `phase-14-effective-substitution`, cabeza `25cfcf5b`, fusionada en `3bd1df75`). Medido sobre la página real con la configuración de desarrollo autorizada y `gi_bleed_57m`: el motor heredado sigue calculando la presión **38** veces, una por minuto simulado, desde una sola función (`family_engine.py::_surface`); con la capa puesta **ninguna de esas 38 escrituras aterriza** --114 rechazadas y registradas con su sitio de llamada, leído del intérprete-- y el mecanismo de sobrescritura `_reassertion` pasa de **1 disparo a 0**, porque ya no hay nada que reponer. La presión que ve el residente es **idéntica paso a paso** (87/54/65 · 85/52/63 · 85/52/63 · 89/55/66 · 103/63/76) y los cuatro minutos comprometidos son los mismos. El control negativo es **lo único que distingue sustituir de corregir**: con el dominio retenido el campo **no está**, en vez de aparecer con el valor heredado. El contrato de escritura quedó como una **sucesión declarada** (V1, gana el último que escribe → V2, un campo de un dominio transferido sólo acepta la escritura que pasa por la puerta), y fuera de la ventana V2 es V1 método por método, probado. **Pero la cifra de esta tabla no se mueve**: la capa exige `MRS_PHASE14_SUBSTITUTION`, apagada por omisión, y con ella apagada no se instala nada; y cuando la evidencia valga, valdrá para **4 filas, no 26** --sólo `sbp`, `dbp`, `map` y `arterial_pressure` declaran la sobrescritura como su motivo; las otras 22 no tienen autoridad de ninguna clase--. Encenderla **no es una decisión técnica reversible**: cambia qué gobierna al paciente`

El candidato de esa corrida **sí está medido**: `517360128bdbd276b5de207a78aff3805c1d8816` es el commit `51736012`
(«Cuatro registros sucesores, la carrera cerrada…»), **padre directo** de la cabeza de este informe `499bdf25`
**[medido]**. Lo que no se puede medir es su resultado, porque la corrida no ha terminado.

### 0.1 Una advertencia de numeración que afecta a toda la sección C

El repositorio cita apartados **por número y de al menos tres mandatos distintos**, y los números **chocan**. Medido:
`test_decision_reconciliation_analysis.py` declara en una constante que sus apartados 1, 2, 3, 8, 9 y 10 son los del
**mandato del 2026-12-29**; `docs/PHASE14_INFORME_ANTES_DESPUES.md` dice que su apartado 10 es el del mandato
«CIERRE DE DECISIONES PENDIENTES Y CONTINUIDAD NOCTURNA AUTÓNOMA»; y sólo un subconjunto de citas nombra el
**Mandato Maestro Definitivo del 2026-12-31** **[medido]**. La sección C usa **únicamente** las citas que el árbol ata
a este último mandato, y señala las contradicciones en vez de elegir en silencio.

---

## A. Resumen ejecutivo

**En una frase: el núcleo común va por su octava enmienda y sigue sin gobernar ni un solo observable de la sala del
residente, y la razón es estructural, no trabajo técnico pendiente.**

Lo que el árbol de hoy dice, medido:

1. **El núcleo común activo es `PHASE2_AMENDMENT_8`**, noveno miembro del linaje, digesto `ddb54618…`, estado
   **`CANDIDATE`** **[medido]**. El linaje tiene **9 miembros**: el cierre histórico, que la compuerta verifica por su
   propia condición (`historical_closure_verifies: true`), y ocho enmiendas, de las que **A1–A5 contestan `CERTIFIED`**
   y **A6, A7 y A8 contestan `CANDIDATE`** **[medido]**.
2. **La compuerta de linaje falla por una sola condición**: `core_lineage_verdict()` devuelve
   `failed == ["active_core_certified"]`, y las otras tres valen **[medido]**. Con todas las banderas puestas, la
   compuerta de autoridad falla también por una sola de sus **diez** condiciones: `phase2_digest` **[medido]**.
3. **Mecanismos heredados efectivamente sustituidos: 0 de 26** **[medido]**, y **observables que el núcleo gobierna
   efectivamente en la sala del residente: 0 de 17** **[medido]**. Las dos cifras se verificaron contra el árbol de hoy
   y **no se actualizaron**, porque no hay evidencia de integración efectiva que las mueva. En el laboratorio docente
   la cifra es **9 de 17** **[medido]**, que es otro alcance y se llama distinto a propósito.
4. **`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`** **[medido]**, `COMMON_VIEW_READERS` sigue **vacío** y
   `UNROUTED_DOMAIN_READERS_REMAIN` sigue en `True` **[medido]**. **Lectores que consumen un resultado del núcleo por
   una vista: 0** **[medido]**.
5. **La certificación técnica de la octava enmienda necesita una sola cosa**: una corrida de nivel 3 con la vista
   previa, sobre un candidato inmutable, con 0 fallas y 0 errores y el manifiesto cerrado **[leído de
   `docs/PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.md`]**. Su resultado:
   `**completada el 2026-12-31, con 11 fallas y 0 errores** (la anterior tenía 23). Dos de los cuatro fragmentos del nivel 3 salieron verdes; las 11 se concentran en **tres** archivos: `test_trajectory_package.py` (7), `test_review_package.py` (3) y `test_phase3_grant_supersession.py` (1). Fragmento 0: 5978 pruebas, 8 fallas, 0 errores, 3 omitidas, **0 por configuración**; fragmento 1: 6016 pruebas, 3 fallas, 0 errores, 59 omitidas, **0 por configuración**. Es decir: la Enmienda 8 **NO está certificada técnicamente**, y lo que falta son esas 11. Una línea separada trabaja en ellas al cierre de este informe`
6. **La cifra de 0 de 26 no se moverá por construcción**, y eso es un hallazgo distinto de «falta certificar»: la
   autoridad **escribe encima** del refresco del motor heredado y no lo sustituye, los lectores heredados que un
   encuentro real ejecuta viven en módulos sellados, y el núcleo no tiene autoridad sobre ninguna de las 26 filas
   **[medido: `legacy_dependencies()` da 0 retirados y `AUTHORITY_DOMAIN == ('sbp','dbp','map')`]**. Moverla exige una
   **decisión docente** sobre si la autoridad sustituye al mecanismo. Esa es la línea abierta:
   `**entregada e integrada el 2026-12-31** (rama `phase-14-effective-substitution`, cabeza `25cfcf5b`, fusionada en `3bd1df75`). Medido sobre la página real con la configuración de desarrollo autorizada y `gi_bleed_57m`: el motor heredado sigue calculando la presión **38** veces, una por minuto simulado, desde una sola función (`family_engine.py::_surface`); con la capa puesta **ninguna de esas 38 escrituras aterriza** --114 rechazadas y registradas con su sitio de llamada, leído del intérprete-- y el mecanismo de sobrescritura `_reassertion` pasa de **1 disparo a 0**, porque ya no hay nada que reponer. La presión que ve el residente es **idéntica paso a paso** (87/54/65 · 85/52/63 · 85/52/63 · 89/55/66 · 103/63/76) y los cuatro minutos comprometidos son los mismos. El control negativo es **lo único que distingue sustituir de corregir**: con el dominio retenido el campo **no está**, en vez de aparecer con el valor heredado. El contrato de escritura quedó como una **sucesión declarada** (V1, gana el último que escribe → V2, un campo de un dominio transferido sólo acepta la escritura que pasa por la puerta), y fuera de la ventana V2 es V1 método por método, probado. **Pero la cifra de esta tabla no se mueve**: la capa exige `MRS_PHASE14_SUBSTITUTION`, apagada por omisión, y con ella apagada no se instala nada; y cuando la evidencia valga, valdrá para **4 filas, no 26** --sólo `sbp`, `dbp`, `map` y `arterial_pressure` declaran la sobrescritura como su motivo; las otras 22 no tienen autoridad de ninguna clase--. Encenderla **no es una decisión técnica reversible**: cambia qué gobierna al paciente`
7. **Nadie ha revisado nada de lo nuevo.** El registro sellado del opioide declara por sí mismo
   `NO_FACULTY_PERSON_HAS_REVIEWED_ANY_OF_THESE_TRAJECTORIES` para sus **18** trayectorias **[medido]**; las
   trayectorias de la vía del tono, los **cuatro** pacientes de bradicardia y la severidad de llegada de los dos casos
   de GI tampoco **[leído de sus expedientes]**.

**Lo que no es.** Nada de lo anterior es validación clínica, validación educativa, aprobación de una magnitud,
despliegue a residentes ni inicio del piloto, que sigue **pospuesto**.

---

## B. Comparación ANTES / DESPUÉS del estado de integración

El **ANTES** son las cifras **selladas** en `docs/PHASE14_FOTO_ANTES_GI.json`, medidas sobre la cabeza
`b5579ab0efee945fd262be5b2af304d7fa4e8e87` bajo la vista previa `PHASE2_AMENDMENT_8` **[leído del registro]**. El
**DESPUÉS** lo medí yo sobre `499bdf25` con **los mismos lectores**, llamando a
`test_phase12_gi_matrix_analysis.aggregate()` y `legacy_dependencies()` **[medido]**.

### B.1 Los indicadores del mandato

| indicador | ANTES (`b5579ab0`) | DESPUÉS (`499bdf25`) | movimiento |
|---|---|---|---|
| observables gobernados · **sala del residente** | 0 / 17 | **0 / 17** | **ninguno** |
| observables gobernados · **laboratorio docente** | 9 / 17 | **9 / 17** | **ninguno** |
| pacientes sostenidos íntegramente por el núcleo | 0 | **0** | ninguno |
| intervenciones que alcanzan el mecanismo del núcleo | 4 / 6 | **4 / 6** | ninguno |
| mecanismos heredados retirados | 0 / 26 | **0 / 26** | **ninguno** |
| cantidades que el núcleo calcula y nada lee · sala | 39 / 42 | **39 / 42** | ninguno |
| cantidades que el núcleo calcula y nada lee · laboratorio | 28 / 42 | **28 / 42** | ninguno |
| lectores que consumen un resultado común por una vista | 0 | **0** | ninguno |
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` | **`False`** | ninguno |
| condición que falla en la **compuerta de autoridad** | `phase2_digest` | **`phase2_digest`** | ninguno |
| `problems()` de la matriz | — | **`[]`** | — |

**La única cifra que se movió en toda la foto**: los sitios lectores heredados de `work_of_breathing` pasan de **27** a
**28** **[medido]**. Un sitio lector más no es integración: es un archivo más que **lee el valor heredado**, es decir,
la dirección contraria.

### B.2 Lo que sí se movió, clasificado por lo que es y no por lo que parece

El mandato enumera lo que **no** cuenta como integración fisiológica. Cada avance de esta jornada va en la casilla que
le corresponde:

| avance | clase del mandato | cifra |
|---|---|---|
| seis dependencias **transitorias** retiradas | *retirar dependencias transitorias que no sustituyen fisiología* → **no es sustitución** | 0 cifras de paciente movidas sobre 1 417 hojas comparadas **[leído de `docs/PHASE14_RETIRO_TRANSITORIO.md` §6]** |
| los trece controles negativos pasando en las dos direcciones | *reparar el ejecutor* → **no es sustitución** | 13 `PASSED` sin vista previa y 13 `PASSED` con ella **[leído de `docs/PHASE14_CLEAN_CERTIFICATION_RUN.md` §9.1]** |
| cuatro registros sucesores sellados e indexados | *regenerar documentos* → **no es sustitución** | índice de **182** entradas, `index_problems() == []` **[medido]** |
| duodécima familia (`trauma`) registrada | *registrar adaptadores* → **no es sustitución** | 12 familias en el banco, **11** con adaptador, `live = False` en la nueva **[medido]** |
| terna ácido-base de GI resuelta por mandato | parámetro **provisional** declarado; el adaptador registrado **no** la declara | los tres valores reproducen dígito a dígito **[medido]** |
| severidad de llegada de los dos casos de GI (`D0`) | caracterización sobre una **copia de desarrollo no registrada** | nada ejecutable encendido **[leído de `docs/PHASE14_GI_ARRIVAL_SEVERITY.md` §10]** |
| norepinefrina conectada al laboratorio | *calcular cantidades que nadie lee* → **no es sustitución** mientras ningún adaptador registrado la lea | **0 de 11** adaptadores registrados declaran el lector del tono **[medido]** |

### B.3 El antes y el después que de verdad importa, y es de criterio

El informe anterior decía que para mover «0 de 26» bastaba con abrir la compuerta. **Eso era incompleto, y el árbol de
hoy lo desmiente**: `runtime_authority.AuthoritySite._reassertion` repone el valor comprometido **sobre** el refresco
del motor, de modo que un encuentro sin autoridad vuelve a ver el mecanismo heredado entero **[leído de
`legacy_dependencies().why`, que lo escribe literalmente]**. La cifra seguirá en 0 aunque el linaje se certifique y se
concedan filas. Lo que falta no es una medición ni una corrida:
`**entregada e integrada el 2026-12-31** (rama `phase-14-effective-substitution`, cabeza `25cfcf5b`, fusionada en `3bd1df75`). Medido sobre la página real con la configuración de desarrollo autorizada y `gi_bleed_57m`: el motor heredado sigue calculando la presión **38** veces, una por minuto simulado, desde una sola función (`family_engine.py::_surface`); con la capa puesta **ninguna de esas 38 escrituras aterriza** --114 rechazadas y registradas con su sitio de llamada, leído del intérprete-- y el mecanismo de sobrescritura `_reassertion` pasa de **1 disparo a 0**, porque ya no hay nada que reponer. La presión que ve el residente es **idéntica paso a paso** (87/54/65 · 85/52/63 · 85/52/63 · 89/55/66 · 103/63/76) y los cuatro minutos comprometidos son los mismos. El control negativo es **lo único que distingue sustituir de corregir**: con el dominio retenido el campo **no está**, en vez de aparecer con el valor heredado. El contrato de escritura quedó como una **sucesión declarada** (V1, gana el último que escribe → V2, un campo de un dominio transferido sólo acepta la escritura que pasa por la puerta), y fuera de la ventana V2 es V1 método por método, probado. **Pero la cifra de esta tabla no se mueve**: la capa exige `MRS_PHASE14_SUBSTITUTION`, apagada por omisión, y con ella apagada no se instala nada; y cuando la evidencia valga, valdrá para **4 filas, no 26** --sólo `sbp`, `dbp`, `map` y `arterial_pressure` declaran la sobrescritura como su motivo; las otras 22 no tienen autoridad de ninguna clase--. Encenderla **no es una decisión técnica reversible**: cambia qué gobierna al paciente`

---

## C. Estado de los 36 apartados del mandato

**Cómo está construida esta tabla.** Cada fila lleva **una** de las siete etiquetas exactas que el mandato fija y, al
lado, de dónde sale lo que el apartado pide. **No se inventa el contenido de ningún apartado**: de los 36, el árbol
sólo ata **26** a este mandato —25 por cita explícita y el 36 por el propio encargo— y **10 no tienen ninguna traza**
**[medido: recuento de citas `apartado N` y `(ap. N)` por número, archivo por archivo]**.

**Qué significa `NO INICIADO` en las filas sin traza**, dicho antes de leerlas: significa que **el árbol no contiene
ningún trabajo que cite ese número**, que es un hecho medible. **No** significa que el apartado esté incumplido: puede
estar satisfecho bajo otro nombre. Lo que no se hace es clasificarlo por una suposición.

| # | qué pide, según la fuente del árbol | etiqueta | evidencia |
|---|---|---|---|
| 1 | Prioridad estratégica: la autoridad debe **sustituir** al motor heredado, no escribir encima (con el ap. 3) | **EN EJECUCIÓN** | la decisión está tomada **[leído: reconciliación, clase 1]**; sustituido hoy: **0 de 26** **[medido]** |
| 2 | Reconciliar el estado antes de abrir líneas nuevas, clasificando cada decisión en seis clases | **COMPLETADO** | `docs/PHASE14_RECONCILIACION_MANDATO_MAESTRO.md` existe y clasifica. **Discrepancia señalada en §C.1** |
| 3 | Autorizar la sustitución progresiva del motor heredado | **EN EJECUCIÓN** | `**entregada e integrada el 2026-12-31** (rama `phase-14-effective-substitution`, cabeza `25cfcf5b`, fusionada en `3bd1df75`). Medido sobre la página real con la configuración de desarrollo autorizada y `gi_bleed_57m`: el motor heredado sigue calculando la presión **38** veces, una por minuto simulado, desde una sola función (`family_engine.py::_surface`); con la capa puesta **ninguna de esas 38 escrituras aterriza** --114 rechazadas y registradas con su sitio de llamada, leído del intérprete-- y el mecanismo de sobrescritura `_reassertion` pasa de **1 disparo a 0**, porque ya no hay nada que reponer. La presión que ve el residente es **idéntica paso a paso** (87/54/65 · 85/52/63 · 85/52/63 · 89/55/66 · 103/63/76) y los cuatro minutos comprometidos son los mismos. El control negativo es **lo único que distingue sustituir de corregir**: con el dominio retenido el campo **no está**, en vez de aparecer con el valor heredado. El contrato de escritura quedó como una **sucesión declarada** (V1, gana el último que escribe → V2, un campo de un dominio transferido sólo acepta la escritura que pasa por la puerta), y fuera de la ventana V2 es V1 método por método, probado. **Pero la cifra de esta tabla no se mueve**: la capa exige `MRS_PHASE14_SUBSTITUTION`, apagada por omisión, y con ella apagada no se instala nada; y cuando la evidencia valga, valdrá para **4 filas, no 26** --sólo `sbp`, `dbp`, `map` y `arterial_pressure` declaran la sobrescritura como su motivo; las otras 22 no tienen autoridad de ninguna clase--. Encenderla **no es una decisión técnica reversible**: cambia qué gobierna al paciente` |
| 4 | «Los trece controles negativos deben observar el estado que realmente…» | **COMPLETADO EXPERIMENTALMENTE** | 13 `PASSED` en las dos direcciones **[leído de `PHASE14_CLEAN_CERTIFICATION_RUN.md`; no lo re-medí]**. Lo que alimenta: `**completada el 2026-12-31, con 11 fallas y 0 errores** (la anterior tenía 23). Dos de los cuatro fragmentos del nivel 3 salieron verdes; las 11 se concentran en **tres** archivos: `test_trajectory_package.py` (7), `test_review_package.py` (3) y `test_phase3_grant_supersession.py` (1). Fragmento 0: 5978 pruebas, 8 fallas, 0 errores, 3 omitidas, **0 por configuración**; fragmento 1: 6016 pruebas, 3 fallas, 0 errores, 59 omitidas, **0 por configuración**. Es decir: la Enmienda 8 **NO está certificada técnicamente**, y lo que falta son esas 11. Una línea separada trabaja en ellas al cierre de este informe` |
| 5 | Resolver `TD-888`, `TD-1059`, `TD-1064` y sucesiones equivalentes **mediante registros sucesores reproducibles** | **COMPLETADO EXPERIMENTALMENTE** | 4 sucesores sellados, índice **182**, `index_problems() == []` **[medido]**. **Segunda lectura del mismo número en §C.1** |
| 6 | Caracterización **individual** del estado de llegada, con quince cantidades separadas | **COMPLETADO EXPERIMENTALMENTE** | `D0` caracterizada sobre copia de desarrollo; **ningún** número inventado y **nada** encendido **[leído de `PHASE14_GI_ARRIVAL_SEVERITY.md`]** |
| 7 | Separar frecuencia **basal**, **observada** y **compensada**; las tres intrínsecas inferidas | **COMPLETADO EXPERIMENTALMENTE** | las tres reproducen: 54,112452 · 64,667680 · 58,112545, procedencia `INFERRED_BY_FIT`, **ninguna elegida** **[medido]**. **Segunda lectura en §C.1** |
| 8 | — **sin traza en el árbol** bajo este mandato | **NO INICIADO** | 0 citas que lo aten al mandato del 2026-12-31 **[medido]** |
| 9 | Conservación de masa y volumen; transfundir **no** garantiza mejoría | **COMPLETADO EXPERIMENTALMENTE** | los siete términos ya existen en `clinical_core.state.BloodState`; «este tramo no deja deuda» **[leído de `PHASE14_GI_ACID_BASE_RESOLUTION.md` §§198–224]** |
| 10 | Balance dinámico de cristaloides; **ningún modelo actual queda aprobado** | **PARCIALMENTE COMPLETADO** | `C-D12`, `C-D15` y `C-D16` siguen siendo filas del registro único **[medido: 97 filas, 55 no cubiertas por la clase 1]** |
| 11 | Cinco desenlaces de hemostasia; sin relación universal presión↔pérdida | **PARCIALMENTE COMPLETADO** | la fila `definitive_source_control` de la matriz tiene **11** sitios lectores heredados y **0** retirados **[medido]** |
| 12 | Saturación ≠ contenido ≠ entrega; la reserva es compensación, no fracaso; **y el orden**: entrega antes que reserva | **COMPLETADO EXPERIMENTALMENTE** | el orden se respetó en la línea de `D0`, que no tocó la reserva de extracción **[leído de `PHASE14_GI_ARRIVAL_SEVERITY.md` §150]** |
| 13 | Declarar la terna ácido-base común, con sus tres valores dados | **COMPLETADO EXPERIMENTALMENTE** | 0,16166666666666665 · 120,0 · 2,0 reproducen desde `clinical_core.acid_base.VALIDATION_CANDIDATE` **[medido]**; la compuerta del laboratorio sigue **apagada** y el adaptador registrado de GI **no** la declara |
| 14 | Modelo común de producción y aclaramiento, con las siete cantidades separadas, comprobado a 60 · 120 · 240 min | **COMPLETADO EXPERIMENTALMENTE** | los tres horizontes se midieron **[leído de `PHASE14_GI_ACID_BASE_RESOLUTION.md` §3.1]** |
| 15 | Fuente de laboratorio común gobernada por el núcleo | **PARCIALMENTE COMPLETADO** | laboratorio **9 / 17**, sala **0 / 17**, lectores por una vista **0** **[medido]** |
| 16 | Presión, gasto, distribución y perfusión **separados** | **COMPLETADO EXPERIMENTALMENTE** | `C-D5`, `F-5` y `W4` resueltos por mandato **[leído: reconciliación, clase 1]**; nada promovido **[medido: `COMMON_VIEW_READERS` vacío]** |
| 17 | Transferencia del relleno capilar y clasificación de divergencias deliberadas | **PARCIALMENTE COMPLETADO** | la concesión existe como `GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2`, dominio `('crt',)`, estado `PREPARED_NOT_ACTIVE_PENDING_CERTIFICATION_ISOLATION_TRACEABILITY_AND_CLINICAL_APPROVAL` **[medido]** |
| 18 | La consciencia emerge de **ocho** mecanismos, no de una escalera de PAM | **PARCIALMENTE COMPLETADO** | la Enmienda 7 es `CANDIDATE` **[medido]**; recuperación y recaída **no están implementadas** y `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue sin mecanismo **[leído de `CLAUDE.md` y del registro de la enmienda]** |
| 19 | Integración respiratoria con trece cantidades separadas | **PARCIALMENTE COMPLETADO** | `work_of_breathing` resultó alcanzable **por otra vía** y pasó a la clase de **etiqueta heredada**; `respiratory_support` queda **no alcanzable** —1 de 4 ramas llega al núcleo, y con una orden de VNI el motor heredado lleva su FiO₂ a 0,60 mientras el núcleo se queda en 0,21— y sigue en la clase «el núcleo produce **otra** cantidad» **[leído de `PHASE14_GI_RESPIRATORY_FIELDS.md` §§5–6]** |
| 20 | Formulación de **membrana** como arquitectura preferente | **PARCIALMENTE COMPLETADO** | la Enmienda 6 cubre **sólo** el bloqueo AV estructural y es `CANDIDATE` **[medido]**; `conduction_block_rule` sigue **`UNSET`** y potasio, membrana, bloqueo farmacológico y calcio siguen enteros en la capa transitoria **[leído de `PHASE14_RETIRO_TRANSITORIO.md` §5]** |
| 21 | Capacidad de bomba **individualizada**; variante sintética si el banco no la ejercita | **NO INICIADO** | `C-D9` y `C-D10` dejan de estar pendientes por decisión **[leído: reconciliación]**, y no hay implementación en el árbol que las cite **[medido: 0 citas del apartado]** |
| 22 | Déficit declarado **por paciente**; hemotórax y colapso separados | **PARCIALMENTE COMPLETADO** | el trauma es la única familia con déficit de volumen de llegada escrito **[leído de `PHASE14_TRAUMA_FAMILY.md`]**; `C-D32`, `C-D33` y `C-D34` abiertas y el hemotórax **sin escritor** **[medido: siguen siendo filas del registro]** |
| 23 | Las **doce** familias siguen activas, con criterio de prioridad | **COMPLETADO** | 12 familias en el banco, **11** con adaptador registrado, 1 sin él (`renal_colic`), **2** vivas (`gi_bleed`, `opioid`) **[medido]** |
| 24 | Prohibición: no elegir un parámetro **sólo** porque reproduce al heredado | **COMPLETADO** | la deuda seleccionada en `D0` **no** es ninguno de los valores que reproducen al heredado, y la FC de llegada quedó declarada **no promovible por declaración** **[leído de `PHASE14_GI_ARRIVAL_SEVERITY.md` §§202, 275]** |
| 25 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 26 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 27 | Aprobar el marco de Medicina de Urgencia como marco de **lectura formativa experimental**, que no es aprobarlo como instrumento sumativo | **COMPLETADO EXPERIMENTALMENTE** | `approval_of(granted) == APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK`, con `may_assess_competence == False` y `may_be_used_with_residents == False`; **6** etapas en la escalera y **ninguna** concedida **[medido]**; **ninguna pantalla la ofrece** **[leído de `FD-CURR11-10`]** |
| 28 | Los **doce** observables del Management Trace; no atribuir información del modelo al residente; proteger la reflexión | **PARCIALMENTE COMPLETADO** | la lista de doce **no está en el repositorio** y no se inventa **[leído de `TD-2352`]**: el árbol declara **8** piezas, de las que **4** llegan a la lectura; las dos prohibiciones se midieron con **0** filas `MODEL_DERIVED` **[leído de `FD-CURR11-06` y `-09`]** |
| 29 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 30 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 31 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 32 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 33 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 34 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 35 | — **sin traza en el árbol** | **NO INICIADO** | 0 citas **[medido]** |
| 36 | **Este informe consolidado de cierre**, con sus siete secciones | **EN EJECUCIÓN** | el armazón medido está publicado con sus dos huecos marcados; cerrarlo exige los dos pendientes de §0 |

**Reparto de las etiquetas, contado sobre la tabla y no a ojo** **[medido]**: COMPLETADO **3** · COMPLETADO
EXPERIMENTALMENTE **10** · CERTIFICADO TÉCNICAMENTE **0** · PARCIALMENTE COMPLETADO **9** · EN EJECUCIÓN **3** ·
NO INICIADO **11** · BLOQUEADO **0**. Suman **36**, y los números de apartado son 1 a 36 sin huecos ni repeticiones.
De los 11 `NO INICIADO`, **10** son los apartados sin traza y **1** es el 21, que tiene su decisión tomada y ninguna
implementación que la cite.

**Que `CERTIFICADO TÉCNICAMENTE` valga cero es el dato, no un descuido**: hoy ningún apartado de este mandato tiene
una certificación técnica escrita, porque la octava enmienda es `CANDIDATE` y su corrida está en vuelo.

**Que `BLOQUEADO` valga cero también se dice, con su matiz**: ninguna línea está detenida por falta de permiso. Lo que
hay son apartados que esperan una **decisión clínica o docente** —§F— y que el mandato clasifica como trabajo, no como
bloqueo.

### C.1 Contradicciones entre fuentes, señaladas y **no resueltas en silencio**

`CLAUDE.md` manda señalar una contradicción y pedir decisión. Hay tres, y las tres son de numeración o de recuento:

1. **El apartado 5 tiene dos lecturas, las dos citando «el mandato del 2026-12-31»** **[medido]**:
   `docs/PHASE14_SUCCESSOR_RECORDS.md` lo cita como «Autorizo resolver `TD-888`, `TD-1059`, `TD-1064`… mediante
   registros sucesores reproducibles», y `docs/PHASE14_NOREPINEPHRINE_MECHANISM.md` lo cita como «Autorizo completar la
   conexión de norepinefrina». La tabla usa la primera, porque es la que nombra al «mandato **maestro**». Bajo la
   segunda lectura el estado sería **PARCIALMENTE COMPLETADO**: la norepinefrina llega al mecanismo del núcleo **por la
   puerta ligada a las instantáneas y no por el adaptador registrado**, y **0 de 11** adaptadores registrados declaran
   el lector del tono **[medido]**. **Decisión pendiente: cuál de las dos es el apartado 5.**
2. **El apartado 7 tiene dos lecturas** **[medido]**: «separar basal, observada y compensada»
   (`docs/PHASE14_HEART_RATE_THREE_RATES.md`, `…_GI_ACID_BASE_RESOLUTION.md`) y «retira dependencias transitorias
   redundantes» (`docs/PHASE14_RETIRO_TRANSITORIO.md`, que cita el apartado **sin fecha**). Bajo la segunda, el estado
   sería **COMPLETADO EXPERIMENTALMENTE**: **6** retiradas, **1** medida retirable y **no** retirada, **0** cifras de
   paciente movidas sobre 1 417 hojas **[leído]**.
3. **La cifra «45 decisiones dejan de estar pendientes» no reproduce** **[medido]**. La tabla de la clase 1 de
   `docs/PHASE14_RECONCILIACION_MANDATO_MAESTRO.md` cita **63** identificadores distintos (con `C-D19`–`C-D21`,
   `C-D32`–`C-D34` y `TR-1`–`TR-5` expandidos); de ellos **42** son filas del registro único, que tiene **97** filas
   según `test_decision_register_analysis.filas()`, y **21** no son filas de ese registro (son entradas `TD-`, las
   cinco `GI-D`, `W4`, `FD-A8-01` y la limitación `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`). Por ninguna de las dos
   lecturas sale 45. **No se corrige aquí**: corregir una cifra publicada de otra línea es suyo. Queda dicho que, por
   la lectura que sí se puede medir, **55 de las 97 filas del registro único siguen sin estar cubiertas por la clase
   1** **[medido]**.

---

## D. Decisiones clínicas tomadas, con su fundamento y su estado

La columna «estado» usa el vocabulario del propio repositorio, no una escala nueva. **Ninguna de estas decisiones es
una validación clínica, y ninguna está aprobada para residentes.**

| decisión | fundamento | estado medido |
|---|---|---|
| **La autoridad debe SUSTITUIR al motor heredado, no corregir sus resultados** | el mandato lo declara por escrito: «un núcleo común que solamente corrige los resultados del motor heredado» **no** es el proyecto | **tomada, sin implementar**: 0 de 26 sustituidos **[medido]** |
| **`GI-D3` · la terna ácido-base común de la hemorragia digestiva** | los tres valores los fija el mandato y el árbol los reproduce desde `clinical_core.acid_base.VALIDATION_CANDIDATE` (0,16166666666666665 · 120,0 · 2,0) **[medido]** | `GI_D3_ACID_BASE_DEVELOPMENT_RESOLUTION_V1`, **`PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED`** **[leído]**; la compuerta del laboratorio **se conserva apagada** y el motivo es clínico, no un hueco |
| **`D0` · la severidad fisiológica de llegada de `gi_bleed_57m` y `gi_bleed_72f`** | caracterización individual que el apartado 6 ordena; cada valor es un nivel de la banda del propio caso, **superviviente único** de dos criterios independientes | **resuelta experimentalmente** sobre una **copia de desarrollo no registrada**; nada ejecutable encendido **[leído]** |
| **Las tres frecuencias intrínsecas inferidas** (54,112452 · 64,667680 · 58,112545 lpm) | las separa el apartado 7; su procedencia se conserva tal cual: **inferidas por ajuste, no mediciones independientes** **[medido]** | **provisionales, ninguna elegida**; el estímulo simpático **no se bajó** en ningún caso y los 58 lpm declarados siguen intactos en `clinical_cases.py` **[leído]** |
| **Abrir `PHASE2_AMENDMENT_8`** (cascada de entrega de oxígeno → lactato) | `FD-A8-01`; su campo `authorized` cita el mandato literalmente; **ninguna magnitud nueva** y **regla no elegida** | **`CANDIDATE`, no certificada** **[medido]** |
| **Registrar la duodécima familia (`trauma` con shock hemorrágico)** | la eligió la compuerta publicada de la secuencia única, no una preferencia: 3 manejos distinguibles frente a 1 de `renal_colic` | **registrada, `live = False`**; sus magnitudes viven fuera del digesto del núcleo **[medido]** |
| **El respaldo del escape NO se delegó al núcleo** | delegarlo habría movido la cifra de dos testigos, y **lo que mueve una cifra no es un retiro** | **declarado, no retirado**; reconciliar los dos respaldos queda en `TD-1852` **[leído]** |
| **La vía estructural de la bradicardia es retirable y NO se retira** | tres bloqueos comprobados: la enmienda es `CANDIDATE` **[medido]**, `conduction_block_rule` sigue `UNSET`, y **ninguna persona docente ha revisado a los cuatro pacientes completos** | **medición entregada, retiro no hecho** **[leído]** |
| **La cobertura curricular baja antes que admitir una inferencia injustificada** | decisión docente escrita: «Acepto que la cobertura curricular disminuya cuando elimina inferencias injustificadas» (`FD-EVIDENCE-01`) | **aplicada**: comportamientos vinculados 30 → **29** **[leído de `PHASE14_CURRICULAR_EVIDENCE_CLASS.md`]** |
| **La lectura formativa de Urgencia se ejerce, y no concede evaluación** | apartado 27; la concesión estaba firmada desde el 2026-12-29 y lo que faltaba era **ejercerla** | **`APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK`** con `may_assess_competence == False` y `may_be_used_with_residents == False` **[medido]** |
| **No se fabrican `FD-P9-02` a `FD-P9-09`** | el cuerpo de la concesión cita un rango de diez y la decisión real se asentó como documento de etapa; escribir ocho filas sería inventar ocho decisiones | **declarado, no fabricado** **[leído]** |

**Dos de estas filas no son clínicas y van dichas como lo que son**: «la cobertura curricular baja…» y «la lectura
formativa de Urgencia se ejerce…» son decisiones **docentes y curriculares**. Se incluyen porque fueron decisiones
tomadas en esta etapa y porque leerlas como clínicas sería justo el error que el mandato prohíbe.

**Decisiones clínicas que NO se tomaron, y conviene que se lea aquí**: ninguna magnitud quedó aprobada, ningún testigo
quedó elegido, ninguna instantánea nueva se ratificó, ninguna regla de perfil se declaró —`conduction_block_rule` y
`arrival_impairment_provenance_rule` valen `None` por omisión en `CoreProfile`, es decir `UNSET` **[medido]**— y
ninguna familia pasó a autoridad.

---

## E. Estado técnico y disponibilidad

### E.1 El núcleo común y su linaje **[medido]**

| | |
|---|---|
| núcleo activo | `PHASE2_AMENDMENT_8`, digesto `ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b` |
| estado | **`CANDIDATE`** (`successor_status` lo confirma miembro a miembro) |
| miembros del linaje | **9** |
| contestan `CERTIFIED` | A1, A2, A3, A4, A5 (**5**) |
| contestan `CANDIDATE` | A6, A7, A8 (**3**) |
| el cierre histórico | `historical_closure_verifies: true`; su registro lleva un bloque `certification` de **otra forma**, así que `successor_status` no le aplica y contesta `RECORD_NOT_BOUND_TO_THE_LINEAGE` |
| digesto del cierre | `22b90a6f7f38929cc5c18aa2000579155b4d9109198e35e29ad3991e81d6ce6a` |

### E.2 Las dos compuertas **[medido]**

* `runtime_shadow_evidence.core_lineage_verdict()` → `ok: False`, `failed == ["active_core_certified"]`. Las otras
  tres condiciones (`historical_closure_verifies`, `active_core_in_lineage`, `active_core_recomputes`) valen.
* `runtime_authority.GATE_CONDITIONS` tiene **10** condiciones. Con todas las banderas puestas falla **una**,
  `phase2_digest`, y el motivo que la compuerta imprime es exactamente: *«the live common core PHASE2_AMENDMENT_8 is
  not a certified member of the core lineage: CANDIDATE (active_core_certified)»*.
* **Son dos nombres de la misma causa, y conviene no confundirlos**: la compuerta de linaje la llama
  `active_core_certified` y la de autoridad la llama `phase2_digest`. Las dos apuntan al mismo hecho —el núcleo activo
  es `CANDIDATE`— y en este informe se nombran por separado donde aparecen **[medido]**.
* `runtime_authority.AUTHORITY_DOMAIN == ('sbp', 'dbp', 'map')`.

### E.3 Concesiones vivas **[medido]**

| concesión | versión viva | estado | dominio | casos |
|---|---|---|---|---|
| presión de GI | `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14` | `ACTIVE_FOR_DEVELOPMENT_EXPERIMENT` | `sbp`, `dbp`, `map` | `gi_bleed_57m`, `gi_bleed_72f` |
| norepinefrina | `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12` | `ACTIVE_FOR_DEVELOPMENT_EXPERIMENT` | `sbp`, `dbp`, `map` | los mismos dos |
| relleno capilar | `GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2` | **`PREPARED_NOT_ACTIVE_…`** | `crt` | los mismos dos |

La V14 de presión nombra `PHASE2_AMENDMENT_8` y declara `lineage_rebind: LINEAGE_REBIND_ONLY`, con
`scope_unchanged: True` y `new_authority: False`: **re-ligar es nombrar el miembro activo, no ampliar el alcance**.
Doce versiones anteriores quedan en `SUPERSEDED_ON_THE_LIVE_POINT` y siguen legibles.

### E.4 Adaptadores y familias **[medido]**

| | |
|---|---|
| familias en el banco | **12** |
| con adaptador registrado | **11** (falta `renal_colic`) |
| adaptadores del corredor certificado (`runtime_shadow_families.ADAPTERS`) | **6**: `gi_bleed`, `acs`, `pulmonary_edema`, `pulmonary_embolism`, `asthma`, `opioid` |
| familias **vivas** (`LIVE_FAMILIES`) | **2**: `gi_bleed`, `opioid` |
| adaptadores que declaran el lector del soporte vasoconstrictor | **0** |
| adaptadores cuyo código menciona tono, norepinefrina o relleno capilar | **0 de 6** |

### E.5 Lo que ve el residente, y por qué no cambió **[medido]**

| | |
|---|---|
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` |
| `perfusion_view.COMMON_VIEW_READERS` | `frozenset()` (vacío) |
| `observable_view.COMMON_VIEW_READERS` | `frozenset()` (vacío) |
| `perfusion_view.UNROUTED_DOMAIN_READERS_REMAIN` | `True` |
| `physiology_view.mode` y `.mark_mode` | **`off`** los dos, por omisión |
| observables gobernados en la sala | **0 / 17** |

**Disponibilidad**: `demo-estable` sigue en **`b3c9c58a224be7a0a80e061119909103f21ce20f`** **[medido]** y este informe
no la tocó. La separación entre esa cabeza y el árbol de desarrollo es **deliberada** (`TD-1065`, resuelto por el
mandato), y el runbook describe la cabeza estable, no el árbol de desarrollo **[leído de `PHASE14_SUCCESSOR_RECORDS.md`
§3]**.

### E.6 Verificación de esta publicación **[medido]**

| comprobación | resultado |
|---|---|
| `python3.11 run_regressions.py` | **56/56** activas, 10 retiradas, salida 0, **0** líneas `FAIL` |
| `test_phase3_dormant_guards.py` con la vista previa `PHASE2_AMENDMENT_8` | **42 passed** |
| `test_physiology_provenance.reader_census()['application_root_modules']` | **370** |
| `test_gi_preauthority_review.census_problems('.')` | `[]` |
| `historical_records.index_problems()` | `[]` |
| entradas del índice de registros históricos | **182** |
| `test_phase12_gi_matrix_analysis.problems()` | `[]` |
| `test_derived_documents_analysis.descubrimiento_vs_mapa('.')` | `faltan == ()`, `sobran == ()`; **19** documentos generados |
| selector de bloques con el diff de este informe | pide **sólo** `regresiones`; `documentos_afectados()` devuelve `()` |

Por eso **no se regeneró ningún documento derivado**: el selector mide que este diff no toca ninguno.

### E.7 Deuda técnica, con su reparto medido **[medido]**

| | |
|---|---|
| encabezados de entrada en `docs/REGISTRO_DEUDA_TECNICA.md` | **718** |
| identificadores `TD-` distintos | **688** |
| encabezados que dicen `ABIERTA` | **138** |
| encabezados que dicen `CERRADA` | **77** |
| `SUPERADA` · `RESUELTA` · `VIGENTE` | 3 · 3 · 2 |
| **sin marca de estado en el encabezado** | **495** |

**El hallazgo que esta cuenta deja, y que no se arregla midiendo mejor:** el estado de la deuda **no es legible por una
máquina** en 495 de 718 encabezados, de modo que cualquier cifra de «deudas abiertas» que se publique será una cota, no
un recuento. La lectura estricta del propio arnés del repositorio
(`test_decision_register_analysis.deuda_del_repositorio()`) da **688 entradas** y **52 cerradas**, porque exige la
forma «— **CERRADA» en el encabezado.

### E.8 La certificación técnica

De las seis piezas que `_carries_its_evidence` exige para que un `CERTIFIED` traiga su certificación, la octava cumple
**0**, con toda corrección: su bloque `certification` está vacío (`status: CANDIDATE`, `candidate_commit: null`,
`certified_core_digest: null`, `run: null`) **[leído de `PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.md` §1.2]**. Lo que
falta es **una** corrida limpia, y su resultado es:
`**completada el 2026-12-31, con 11 fallas y 0 errores** (la anterior tenía 23). Dos de los cuatro fragmentos del nivel 3 salieron verdes; las 11 se concentran en **tres** archivos: `test_trajectory_package.py` (7), `test_review_package.py` (3) y `test_phase3_grant_supersession.py` (1). Fragmento 0: 5978 pruebas, 8 fallas, 0 errores, 3 omitidas, **0 por configuración**; fragmento 1: 6016 pruebas, 3 fallas, 0 errores, 59 omitidas, **0 por configuración**. Es decir: la Enmienda 8 **NO está certificada técnicamente**, y lo que falta son esas 11. Una línea separada trabaja en ellas al cierre de este informe`

**Lo que NO falta**, y conviene decirlo porque se suele suponer: no falta una decisión clínica (la octava no introduce
ninguna magnitud), no falta certificar antes la sexta ni la séptima (el código no lo exige, `TD-1900`), y no falta
ninguna firma humana sobre la certificación **técnica** **[leído del mismo expediente]**.

### E.9 Cómo reproducir las mediciones de este informe

```bash
python3.11 run_regressions.py
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_8 python3.11 -m pytest -q -p no:cacheprovider \
  -p test_core_certification_preview test_phase3_dormant_guards.py
PYTHONPATH=$PWD python3.11 -c "
import test_physiology_provenance as p, test_gi_preauthority_review as g, historical_records as h
print(p.reader_census()['application_root_modules'], g.census_problems('.'), h.index_problems(),
      len(h.load_index()['records']))"
PYTHONPATH=$PWD python3.11 -c "
import runtime_shadow_evidence as rse, runtime_shadow as rs, runtime_authority as ra
print(rse.core_lineage_verdict()); print(rs.COMMON_CORE_RUNTIME_AUTHORITY, ra.AUTHORITY_DOMAIN)
print([(m.version_id, rse.successor_status(m)) for m in rs.CORE_LINEAGE])"
PYTHONPATH=$PWD python3.11 -c "
import test_phase12_gi_matrix_analysis as m
print(m.aggregate()); print(sum(1 for v in m.legacy_dependencies().values()
                                if v['the_legacy_mechanism_was_retired']), m.problems())"
PYTHONPATH=$PWD python3.11 -c "
import test_remaining_families_analysis as t, runtime_shadow_families as fam
print(t.families_without_an_adapter()['bank_families'], len(fam.REGISTERED_ADAPTERS), len(fam.ADAPTERS))"
PYTHONPATH=$PWD python3.11 -c "
import test_verification_blocks_analysis as v
print(v.bloques_para(['docs/INFORME_CONSOLIDADO_2026-12-31.md'],
                     nuevas=('docs/INFORME_CONSOLIDADO_2026-12-31.md',)))"
```

---

## F. Revisión humana priorizada

Lo que sigue **no lo puede dar ninguna corrida ni ninguna medición**. Va en orden, y el criterio del orden está dicho
en cada fila: primero lo que desbloquea a más cosas aguas abajo.

| # | qué necesita una persona | por qué va aquí | qué desbloquea |
|---|---|---|---|
| 1 | **Decidir si la autoridad SUSTITUYE al mecanismo heredado o sigue escribiendo encima** (apartado 3) | es el único punto que mueve «0 de 26», y está medido que ninguna certificación lo moverá **[medido]** | el primer hito entero de la integración; hoy ninguna de las 26 filas puede cambiar sin esto |
| 2 | **`GI-D3`: si la hemorragia digestiva declara la terna ácido-base en su adaptador registrado** | la constante **ya está elegida y declarada**; lo que retiene la compuerta es **clínico** y está medido: encenderla publicaría un gas que, en el horizonte del encuentro, hace mejorar a un paciente que se desangra | **exactamente tres** observables de GI —ni uno más—; el techo **sin elegir una magnitud clínica** está medido en 12 de 17, y esos tres quedan **por encima** de él **[leído]** |
| 3 | **La bradicardia: si los cuatro pacientes declaran reserva cronotrópica o bloqueo farmacológico** | es la más antigua de las previas, y **ninguna persona docente ha revisado a los cuatro pacientes completos** **[leído]** | el paso 4 del plan de retiro de la capa transitoria, hoy medido como retirable y **no** retirado |
| 4 | **Las 18 trayectorias del opioide** | el registro sellado declara de sí mismo `NO_FACULTY_PERSON_HAS_REVIEWED_ANY_OF_THESE_TRAJECTORIES` **[medido]**, y el paquete **no está cableado** a ninguna pantalla | la consolidación de la familia que ya está viva en la sombra |
| 5 | **La representación nueva del tono** (`…FACULTY_REVIEW_SUCCESSOR_1`) | la revisión del 2026-11-18 **no viaja** al sucesor, y su propio registro lo exige en las dos direcciones; el resultado se movió 3 mmHg en la última lectura **[leído]** | la vía común de tono; hoy la anterior es la única revisada |
| 6 | **La severidad de llegada de los dos casos de GI (`D0`)** y la FC de llegada (`C-D1`) | elegir la llegada de un paciente concreto es una decisión clínica sobre un caso, no una medición | la vía ácido-base en la dirección clínicamente esperada, y con ella `TD-2151` |
| 7 | **`C-D32`, `C-D33`, `C-D34`** del trauma | tres testigos y ~95 mmHg de separación en la curva de precarga; el agua pulmonar del hemotórax **sin escritor** **[leído]** | la duodécima familia más allá de estar registrada |
| 8 | **Cuál de las dos lecturas es el apartado 5, y cuál el 7** (§C.1) | dos documentos citan el mismo número del mismo mandato con dos textos distintos **[medido]** | que este informe y los siguientes puedan clasificar sin elegir en silencio |
| 9 | **La política institucional de retención de datos (`R-1`) y el relleno retroactivo (`R-2`)** | siguen **diferidas por indicación expresa**, y diferida no es cancelada | cablear la lectura curricular y el registro determinista a una pantalla |
| 10 | **Iniciar el piloto con residentes (`P-1`)** | sigue **pospuesto, no cancelado**; `pilot-residents-v1` no es utilizable con residentes hasta resolver `TD-168` | todo lo que dependa de evidencia real de residentes |

**Lo que esta lista NO dice**: no dice que estas revisiones estén programadas, ni que alguien las haya aceptado, ni
que exista un calendario. **No ha ocurrido ninguna revisión humana de nada de lo nuevo.**

---

## G. Cinco próximos objetivos

Cada uno lleva **la condición que lo abre** y **la cifra que diría que se cumplió**, para que no se pueda dar por hecho
sin medirlo.

### 1 · Cerrar la certificación técnica de la octava enmienda

**Condición**: una corrida de nivel 3 con la vista previa, sobre un candidato inmutable, 0 fallas, 0 errores y el
manifiesto cerrado; y escribir ese resultado en el bloque `certification` del registro.
**La cifra que lo cerraría**: `core_lineage_verdict()['failed'] == []` y `successor_status(A8) == "CERTIFIED"`.
**Lo que NO cierra**: ninguna validación clínica ni educativa, y ninguna autoridad nueva. Certificar no las da.

### 2 · Ejecutar la sustitución efectiva, no la escritura encima

**Condición**: `**entregada e integrada el 2026-12-31** (rama `phase-14-effective-substitution`, cabeza `25cfcf5b`, fusionada en `3bd1df75`). Medido sobre la página real con la configuración de desarrollo autorizada y `gi_bleed_57m`: el motor heredado sigue calculando la presión **38** veces, una por minuto simulado, desde una sola función (`family_engine.py::_surface`); con la capa puesta **ninguna de esas 38 escrituras aterriza** --114 rechazadas y registradas con su sitio de llamada, leído del intérprete-- y el mecanismo de sobrescritura `_reassertion` pasa de **1 disparo a 0**, porque ya no hay nada que reponer. La presión que ve el residente es **idéntica paso a paso** (87/54/65 · 85/52/63 · 85/52/63 · 89/55/66 · 103/63/76) y los cuatro minutos comprometidos son los mismos. El control negativo es **lo único que distingue sustituir de corregir**: con el dominio retenido el campo **no está**, en vez de aparecer con el valor heredado. El contrato de escritura quedó como una **sucesión declarada** (V1, gana el último que escribe → V2, un campo de un dominio transferido sólo acepta la escritura que pasa por la puerta), y fuera de la ventana V2 es V1 método por método, probado. **Pero la cifra de esta tabla no se mueve**: la capa exige `MRS_PHASE14_SUBSTITUTION`, apagada por omisión, y con ella apagada no se instala nada; y cuando la evidencia valga, valdrá para **4 filas, no 26** --sólo `sbp`, `dbp`, `map` y `arterial_pressure` declaran la sobrescritura como su motivo; las otras 22 no tienen autoridad de ninguna clase--. Encenderla **no es una decisión técnica reversible**: cambia qué gobierna al paciente`
**La cifra que lo mediría**: que `legacy_dependencies()` deje de devolver `the_legacy_mechanism_was_retired: False` en
las 26 filas, con la prueba que corresponde a un retiro —**que una cifra de paciente se mueva porque el núcleo la
produce**, no que una prueba pase—.
**El riesgo nombrado**: dos de las tres razones por las que hoy no se mueve son **módulos sellados** y el `_reassertion`
de la autoridad. Ninguna se arregla midiendo mejor.

### 3 · Llevar el primer observable de GI a la sala, y mover los tres del ácido-base

**Son dos cifras distintas y este informe no las mezcla.**
**Condición de la primera**: la certificación del objetivo 1, que es lo único que hoy cierra la compuerta. El dominio
de la concesión viva ya nombra `sbp`, `dbp` y `map` **[medido]**, así que la sala pasaría de **0 / 17** a **3 / 17**
sin elegir ninguna magnitud nueva, y sólo en los minutos que la autoridad comprometiera.
**Condición de la segunda**: la decisión 2 de §F, que es clínica. Mueve **tres** campos más —`ph`, `pco2_mm_hg` y
`bicarbonate_mmol_l`, hoy en la clase «el núcleo **se niega** para este perfil»— y exige que los declare el adaptador
**registrado**, no la copia del laboratorio.
**La prohibición que sigue en pie**: copiar el número de otra familia es elegir una magnitud para ésta, y eso es una
decisión clínica, no una casilla.

### 4 · Conseguir la primera revisión humana de una trayectoria nueva

**Condición**: elegir **una** de las cinco primeras filas de §F y recorrerla en la *Faculty Trajectory Review*.
**La cifra que lo mediría**: que un registro de revisión pase de **0** trayectorias revisadas a ≥ 1, con la evidencia
humana **separada** del análisis del modelo.
**Por qué es un objetivo y no un trámite**: hoy **ninguna** persona docente ha visto ninguna de las representaciones
nuevas, y sin eso ninguna promoción clínica puede apoyarse en nada.

### 5 · Reconciliar la numeración del mandato y el recuento de decisiones

**Condición**: la decisión 8 de §F.
**La cifra que lo mediría**: que la cifra publicada de decisiones que dejan de estar pendientes **reproduzca** contra
`test_decision_register_analysis.filas()` —hoy no lo hace por ninguna de las dos lecturas medibles— y que ningún
número de apartado tenga dos textos.
**Lo que este objetivo evita**: que un informe futuro vuelva a presentar como pendiente algo ya resuelto, o al revés,
que es exactamente lo que el apartado 2 prohíbe.

---

## Lo que este informe no dice

* **No dice que la Enmienda 8 esté certificada.** Es `CANDIDATE` **[medido]**, y mientras lo sea la compuerta no abre.
* **No dice que ningún observable haya llegado a la sala.** Sigue en **0 / 17** y la razón es estructural **[medido]**.
* **No cuenta las pruebas reparadas, los adaptadores registrados, los documentos regenerados ni los retiros
  transitorios como fisiología integrada.** El mandato lo prohíbe y §B.2 los clasifica por lo que son.
* **No registra ninguna revisión humana.** Ninguna ha ocurrido.
* **No aprueba ninguna magnitud ni elige ningún testigo.** Las que hay son provisionales, con su procedencia y su
  incertidumbre declaradas.
* **No resuelve las tres contradicciones de §C.1**: las señala y pide decisión.

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El piloto con residentes sigue **pospuesto**. `demo-estable` intacta
en `b3c9c58a` **[medido]**.
