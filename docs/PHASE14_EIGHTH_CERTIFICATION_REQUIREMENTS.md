# Los requisitos de certificación de la Enmienda 8, leídos del código y medidos contra el árbol de hoy

**2026-12-31 · rama `phase-14-eighth-requirements`, desde `phase-13-integration` (`7acd9ec7`).**
**Esto es una MEDICIÓN. No promueve la séptima ni la octava, no cambia el estado de ningún miembro del linaje, no
edita ningún `docs/revision/PHASE2_AMENDMENT_*.json` y no despacha ninguna corrida.** Registro sellado:
`docs/revision/PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.json`. Arneses:
`test_eighth_certification_requirements_analysis.py`, `test_eighth_certification_requirements.py` y la sonda
`test_eighth_marker_probe.py`.

## 0. La respuesta, primero

**Falta UNA cosa: una corrida de nivel 3 con la vista previa, sobre un candidato inmutable, con 0 fallas y 0 errores y
el manifiesto cerrado; y luego escribir ese resultado en el bloque `certification` del registro.** Todo lo demás que
los dos precedentes completos exigieron **ya está medido y se cumple**.

**Con una corrección de partida**: la cola larga no es 17 sino **21**. La lectura de 17 es la de `d20bc296`; la corrida
completada más reciente, sobre el **padre** de la base de esta rama, da 21, y las cuatro de más **no son controles
negativos** —fallan también sin la vista previa—. Tres de ellas se cerraron aquí regenerando dos documentos generados;
la cuarta es un pin de otra línea (§3 y `TD-1905`).

De las cuatro condiciones de la compuerta de linaje, **tres ya valen** y falla **una**:

| condición de `core_lineage_verdict` | hoy |
| --- | --- |
| `historical_closure_verifies` | **sí** |
| `active_core_in_lineage` | **sí** (`PHASE2_AMENDMENT_8`, digesto `ddb54618…`) |
| `active_core_recomputes` | **sí** (por la definición de la propia etapa) |
| `active_core_certified` | **no** — `CANDIDATE` |

La razón que la compuerta da es exactamente ésa y ninguna otra: *«the live common core PHASE2_AMENDMENT_8 is not a
certified member of the core lineage: CANDIDATE (active_core_certified)»*.

**Lo que NO falta**, y conviene decirlo porque es lo que se suele suponer:

* **no falta una decisión clínica**: la octava no introduce ninguna magnitud y su único campo de perfil está `UNSET`;
* **no falta una validación clínica ni educativa**: el registro declara expresamente que no las reclama, y certificar
  no las da;
* **no falta certificar antes la sexta y la séptima**: el código **no lo exige** (medido; `TD-1900`);
* **no falta ninguna firma humana sobre la certificación técnica**: ninguna de las diez condiciones del linaje la pide,
  y las cuatro cosas que la quinta dejó escritas como «lo que certificar exigió» tampoco. Lo que sí es humano queda
  nombrado en §5, aparte y sin tomarlo.

## 1. Los requisitos, leídos del código

No de una lista escrita a mano: los arneses los **extraen por AST** de las funciones que los aplican, de modo que si
una de ellas cambia de condiciones, la lista cambia con ella.

### 1.1 Que el registro esté LIGADO a su entrada del linaje — `successor_status`, 4 condiciones

| condición (fuente literal) | la octava |
| --- | --- |
| `record.get("amendment") == entry.version_id` | **sí** |
| `_block(record, "amended").get("core_digest") == entry.digest` | **sí** |
| `closure.get("phase2_digest") == rs.PHASE2_DIGEST` | **sí** |
| `closure.get("head") == rs.PHASE2_CLOSURE_HEAD` | **sí** |

Las cuatro se cumplen. Un registro que certificara otra cosa, o nada, no certificaría nada aquí.

### 1.2 Que un `CERTIFIED` traiga su certificación — `_carries_its_evidence`, 6 piezas

| pieza | la octava hoy |
| --- | --- |
| `certified_core_digest` igual al digesto de la entrada | **no** (`null`) |
| `candidate_head` de 40 hex | **no** (`null`) |
| `full_suite.tests > 0` | **no** |
| `full_suite.failures == 0` | **no** |
| `full_suite.errors == 0` | **no** |
| `regressions.passed > 0` y `failed == 0` | **no** |

**0 de 6.** El bloque `certification` del registro está, con toda corrección, vacío: `status: CANDIDATE`,
`candidate_commit: null`, `certified_core_digest: null`, `run: null`.

**El predicado muerde, medido en las dos direcciones** (`test_d1`): con la certificación completa `successor_status`
contesta `CERTIFIED`; quitando o torciendo **cualquiera** de las piezas —sin el digesto, sin la cabeza, sin la suite,
sin las regresiones, con una falla, con un error, con cero pruebas, con una regresión fallada, con una cabeza corta,
con otro digesto— contesta `CERTIFIED_WITHOUT_EVIDENCE`. Las once respuestas se midieron con un registro sintético **en
memoria**; el del disco sigue diciendo `CANDIDATE` y no se tocó (`test_d2`).

### 1.3 Que la corrida esté COMPLETA — la expresión `informe["ok"]` del verificador

Nueve condiciones en el fragmento y siete en la conciliación, extraídas de
`.claude/skills/verificar-y-entregar/scripts/verificacion.py`:

* **fragmento**: `candidato_inmutable`, `not sin_terminar`, `fallas == 0`, `errores == 0`, `not faltan`,
  `not duplicadas`, `not inesperadas`, `omitidas_por_configuracion == 0`, `not caidas`;
* **conciliación**: `not problemas`, todos los fragmentos `ok`, `not faltan`, `not duplicadas`, `not inesperadas`,
  `fallas == 0`, `errores == 0`.

### 1.4 La forma que el precedente fija

Los dos únicos sucesores certificados con su corrida escrita —la **cuarta** (2026-12-20) y la **quinta**
(2026-12-22)— traen la misma forma: `candidate_head` de 40 hex, `full_suite` con 0 fallas y 0 errores y `valid: true`,
manifiesto cerrado, `regressions` 56/56 con 0 falladas y 10 retiradas, y **evidencia focalizada antes de la suite**.
La quinta además dejó escrito, en cuatro puntos, qué exigió certificar:

1. una corrida de nivel 3 sobre un candidato inmutable con 0 fallas y 0 errores y el manifiesto cerrado;
2. los guiones de regresión activos pasando;
3. el cierre histórico y las enmiendas anteriores recomputando desde el árbol vivo a través de esta etapa;
4. ninguna omisión por configuración.

Ninguno de los cuatro puntos menciona una revisión, una aprobación ni una firma (`test_c3`).

## 2. Qué cumple el árbol de hoy, punto por punto del precedente

| lo que la quinta dijo que certificar exigió | hoy |
| --- | --- |
| 1 · corrida inmutable, 0 fallas, 0 errores, manifiesto cerrado | **parcial**: inmutable **sí**, errores **0**, manifiesto **cerrado**, fallas **17** |
| 2 · las regresiones activas pasando | **sí**: 56/56, 0 falladas, 10 retiradas (medido hoy en este árbol) |
| 3 · el cierre y cada ancestro recomputando a través de esta etapa | **sí**: el cierre y **los siete** miembros anteriores |
| 4 · ninguna omisión por configuración | **sí**: 0 en los cuatro fragmentos de la última corrida |

La última corrida leída es la **52964842784** sobre el candidato `d20bc296`, con la vista previa
`PHASE2_AMENDMENT_8`, en `ubuntu-24.04` con CPython 3.11.18 (el entorno de referencia): **21 645 pruebas, 17 fallas,
0 errores, 67 omitidas**, manifiesto **cerrado** (21 370 esperadas = 21 370 vistas, 0 faltan, 0 duplicadas,
0 inesperadas), `candidato_inmutable` verdadero en los cuatro fragmentos, `omitidas_por_configuracion` **0** en los
cuatro, **0** obreros caídos y `problemas: []` en la conciliación.

**Dicho de otro modo: de las dieciséis condiciones que el verificador exige, esa corrida cumplió doce, y las cuatro
que no se siguen todas de un solo hecho —que hubo fallas—:** `not sin_terminar` y `fallas == 0` en el fragmento (un
archivo con fallas sale con código 1 y entra en `sin_terminar`), y `all(fragmentos ok)` y `fallas == 0` en la
conciliación. Las otras doce —`candidato_inmutable`, `errores == 0`, las tres del manifiesto,
`omitidas_por_configuracion == 0`, `not caidas` y `not problemas`— se cumplieron por su cuenta.

## 3. Las 17 fallas: todas bloquean, y ninguna se puede dejar fuera

Bloquean por dos sitios a la vez, y los dos están en el código: el verificador exige `cifras["fallas"] == 0` y el
predicado del linaje exige `full_suite.failures == 0`. **Deseleccionar una no es una salida**: el manifiesto exige que
toda prueba recolectada se vea (`not faltan`), así que una prueba deseleccionada se convierte en una prueba que falta y
la corrida tampoco pasa.

Las fallas se midieron aquí, en este árbol, **en las dos direcciones y un archivo por proceso**, que es como
`verificacion.ejecutar_archivo` corre el nivel 3.

**Y no son diecisiete, son veintiuna.** La lectura de 17 es la de `d20bc296`; la corrida **completada más reciente**
del momento de este informe, `52972980227` sobre `aeee4918` —que es el **padre** de `7acd9ec7`, la base de esta
rama—, da **21 669 pruebas y 21 fallas**, 0 errores y el manifiesto igual de cerrado (21 394 = 21 394). Las cuatro de
más están en tres archivos que la lectura de 17 no contenía, **fallan también sin la vista previa** y se comprobaron
**idénticas sobre un árbol limpio en `7acd9ec7`**: son previas y no de esta línea (`TD-1905`). Suman exacto,
**13 + 3 + 1 + 4**:

| clase | cuántas | sin vista previa | con vista previa |
| --- | --- | --- | --- |
| control negativo del linaje real | **13** | `PASSED` | `FAILED` |
| registro sellado anterior a su código generador | **3** | 2 `SKIPPED`, 1 `ERROR` | `FAILED` |
| la demostración y el desarrollo se separaron | **1** | `FAILED` | `FAILED` |
| documento **generado** anterior a su generador | **3** | `FAILED` | `FAILED` |
| pin contra un commit base que la medición movió | **1** | `FAILED` | `FAILED` |

**Tres de esas cuatro se cerraron aquí**, regenerando `docs/PHASE5_ROUTING_PRIORITY.md` y
`docs/PHASE3_INTEGRATION_COST.md` con su propia función, que es el remedio que las propias pruebas nombran
(«regenerar con `render_all()`, nunca a mano»): mecánico, idempotente y reversible, con los dos archivos en verde
(77 pruebas). **El pin no se tocó**: cambiar un pin es cambiar lo que una prueba afirma, y la línea que lo escribió es
la que sabe si 68 es el número nuevo o si falta un sitio.

## 4. La premisa que había que comprobar: «con vista previa nunca puede dar 0»

**Es falsa como afirmación sobre el mecanismo, y cierta hoy sólo por una razón que se puede nombrar.** El repositorio
tiene la adaptación declarada que el precedente usó: una prueba marcada `real_core_lineage` ve **siempre** el estado
real, así que pasa en las dos direcciones. La cuarta enmienda lo dice con todas las letras —«repaired the way
Amendment 3 repaired the same shape: declared adaptations of those two tests, not a loosened gate»— y la quinta lo
repite: «tests marked real_core_lineage read the real status».

Ninguno de los trece lleva la marca hoy. De los once archivos implicados, **una sola** prueba la lleva
(`test_authority_halted_by_candidate_lineage::test_a3`), y esa pasa con vista previa y sin ella.

Medirlo exigía ponerles la marca, que este encargo tiene prohibido. Se midió **sin editarlos**, con la sonda
`test_eighth_marker_probe`, que sólo añade la marca a los identificadores que se le nombran, falla cerrado sin la
vista previa, hay que pedirla dos veces y no la carga `conftest.py`:

| invocación | pasan | fallan |
| --- | --- | --- |
| sin la vista previa | **13** | 0 |
| con la vista previa | 0 | **13** |
| con la vista previa **y la marca**, un archivo por proceso | **9** | **4** |
| con la vista previa **y la marca**, cada prueba sola en su proceso | **12** | **1** |

**La diferencia entre 9 y 12 no es la marca: es una caché de proceso.** Tres pruebas leen un valor que una prueba
**anterior del mismo archivo**, sin marcar, ya calculó bajo la vista previa:
`test_integration_state_report_analysis.report()` lleva `functools.lru_cache(maxsize=1)` y `test_a1` la llama primero;
`test_phase12_gi_matrix_analysis` tiene diez funciones memoizadas de la misma forma. La cuarta,
`test_candidate_lab::test_f4`, queda roja también sola, y su propio archivo ya declara por qué: el arnés `played` es un
fixture de ámbito de **módulo** y la sesión se construye antes de que la marca, de ámbito de función, pueda aplicarse.

**Conclusión medida**: marcar los trece **no basta**. Hace falta la marca *más* una adaptación declarada para los
cuatro residuales. Es reversible y técnica, está en archivos que este encargo deja fuera de alcance, y queda abierta
en `TD-1902` con su causa por residual.

## 5. Las decisiones humanas, nombradas y no tomadas

Cuatro de las diecisiete no las cierra ninguna corrida.

### 5.1 Tres registros sellados que envejecieron (`TD-1064`, `TD-1059`)

`test_phase3_tone_review_records::test_c3` y `::test_c3b` y `test_phase3_tone_titration::test_f1` comparan una
regeneración con un registro sellado, y el escenario de **ACS** ya no reproduce. **Una sola causa para las tres**, y la
midió otra línea: con `TD-597` el paciente de ACS ancla con su propio arribo en vez de con la referencia fija. La
magnitud del movimiento, medida aquí sobre la sonda de tono: al minuto 10 la ganancia de PAM pasa de **16,41 a
14,41 mmHg**, y al minuto 30 de **16,48 a 14,40**; la PAM sin soporte, de 77,71 a 77,36 y de 75,85 a 74,73.

**Y el propio contrato del repositorio dice por qué esto no es un defecto del árbol.** `historical_records.
same_generating_code` existe justamente para esto, y su docstring dice que sólo entonces puede compararse una
regeneración con el registro, «porque bajo otro código el registro almacenado es evidencia de lo que produjo el OTRO
código y una diferencia no es un defecto de ninguno de los dos». Medido: `same_generating_code` es **False** en los
dos registros, y difiere en cuatro partes cada uno. Entre ellas, el núcleo: los dos fijan
`clinical_core = 867bac09…`, que es el digesto de **`PHASE2_AMENDMENT_3`**, y el vivo es `ddb54618…`, el de la octava.

**Lo que lo cerraría**: sellar un registro **sucesor** de `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json` y de
`PHASE3_COMMON_TONE_PROBES.json`. El contrato lo permite y `docs/revision/` sólo crece. **No se hace aquí**: es un
conjunto que una persona docente ya revisó, así que sellar su sucesor cambia lo que esa revisión muestra, y eso es de
quien es dueño del registro. Los dos registros siguen intactos byte a byte y el índice no tiene problemas
(`test_g2`).

### 5.2 La demostración y el desarrollo se separaron (`TD-1065`)

`test_deployment_runbook::test_g1` avisa de que `app.py` ya no es byte a byte el de `demo-estable`. Es la única de las
diecisiete que falla **también sin** la vista previa. La cierra un despliegue o una decisión docente sobre qué cabeza
describe el runbook. Ninguna de las dos se toma aquí.

## 6. Lo que la medición encontró de paso

* **`TD-1900`** — el registro de la octava dice que no puede certificarse antes que la séptima; **el código no lo
  exige**. Con la certificación completa, `successor_status` contesta `CERTIFIED` con la sexta y la séptima
  `CANDIDATE`, y las cuatro condiciones de la compuerta valdrían. Certificar en orden es entonces una **decisión**, no
  una consecuencia.
* **`TD-1901`** — la **primera** enmienda recomputa a través de la octava, pero por `amendment_1_verifies()` y no por
  la convención `amendment_1_digest_now`. `rebuilt_predecessors()` ofrecería **7 de 8** ancestros y dejaría fuera
  `PHASE2_AMENDMENT_1`, así que una reconstrucción histórica declarada de una concesión ligada a la primera no podría
  abrirse. Hoy ninguna concesión viva se liga a ella.
* **`TD-1903`** — el `stands_on` de la **séptima** está corrido un lugar (cuatro de cinco entradas nombran el digesto
  de otro miembro) y omite a la quinta. Es declarativo: su reconstrucción recomputa bien. La octava **no** lo hereda:
  sus siete entradas coinciden con el linaje.
* **`TD-1904`** — una carrera que puede poner roja una certificación **sin que haya un defecto**. Se halló verificando
  esta misma línea: `test_shadow_core_isolation` quedó roja con un `SyntaxError` sobre un texto que no está en ningún
  archivo del árbol, mientras `test_tree_syntax_sweep.py` corría en otro proceso; sola, pasa. La causa es estática y se
  mide por AST: el control positivo de ese barrido escribe un `.py` que a propósito **no compila** en la **raíz** del
  repositorio, el verificador corre **cuatro** archivos a la vez sobre el **mismo** checkout, y **56** archivos de
  prueba recorren el árbol. La ventana es corta —se retira en un `finally`— pero existe, y en una certificación cuesta
  una ronda entera averiguarlo.

## 7. La evidencia que la corrida certificadora necesitaría, construida y no lanzada

Lo que **ya está medido** y puede copiarse al bloque `certification` cuando llegue la corrida:

* `certified_core_digest` = `ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b`, de la entrada del
  linaje;
* `regressions` = `{"active": 56, "passed": 56, "failed": 0, "retired": 10}`, corrido hoy en este árbol;
* el cierre y los siete ancestros recomputando, de la propia etapa viva;
* el **manifiesto completo** de esta rama, recolectado con la misma función del verificador: **21 430 pruebas
  en 820 archivos**, digesto `8f8b6b63…` (820 y no 822 porque la sonda y el arnés de análisis no declaran
  ninguna prueba, y el manifiesto cuenta los archivos que aportan identificadores).

Lo que **sólo una corrida puede dar**: `candidate_head` (el SHA de 40 hex del candidato inmutable),
`full_suite.tests`, `full_suite.failures` (tiene que ser 0; hoy la corrida leída da 17), `full_suite.errors` (ya 0),
`candidate_unchanged` y `valid`. Y, por el precedente de las dos enmiendas certificadas, la **evidencia focalizada
antes de la suite**: los archivos que la etapa toca, con la vista previa, con su propio manifiesto cerrado.

**Las corridas no se despachan aquí.**

## 8. Lo que esta línea no hizo

No promovió la séptima ni la octava. No cambió el estado de ningún miembro del linaje. No editó ningún
`docs/revision/PHASE2_AMENDMENT_*.json`. No tocó `clinical_core/`, el lector, `family_engine.py`,
`clinical_cases.py`, `validation/`, los baselines, las concesiones, las instantáneas, `runtime_authority.py`,
`perfusion_view/grant.py` ni `docs/PHASE14_FOTO_ANTES_GI.json`. No reescribió ningún registro sellado: el único que
añadió es nuevo y está indexado. No despachó ninguna corrida de CI. No tocó ninguno de los trece controles negativos.
No aflojó ninguna guarda: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y la compuerta sigue rechazando el núcleo
activo, que es exactamente su trabajo.
