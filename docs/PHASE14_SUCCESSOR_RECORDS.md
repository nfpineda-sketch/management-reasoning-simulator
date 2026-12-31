# Los registros sucesores de la Fase 14, y el acoplamiento que los produce

**Encargo que lo autoriza:** mandato maestro del 2026-12-31, apartado 5 — «Autorizo resolver `TD-888`, `TD-1059`,
`TD-1064` y otras sucesiones equivalentes mediante registros sucesores reproducibles. Incluye los registros históricos
del tono, sus sondas y el sucesor pendiente del opioide. Conserva las representaciones originales **byte a byte**. Cada
sucesor debe declarar: código y candidato que lo producen · mecanismos o anclas que cambiaron · diferencias medidas ·
procedencia · relación con el predecesor · alcance de certificación. **No transfieras automáticamente una aprobación
clínica histórica a una representación cuyos resultados cambiaron.**»

**Rama:** `phase-14-successor-records`, desde `origin/phase-13-integration`. **Intérprete:** `python3.11`.

**Qué NO hace esta etapa.** No certifica nada, no promueve ninguna enmienda, no cambia el estado de ningún miembro del
linaje, no elige ni calibra ninguna magnitud, no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`), no cambia lo que ve el residente, no toca `clinical_core/`, el lector, `family_engine.py`,
`clinical_cases.py`, `validation/`, los baselines, las concesiones, las instantáneas ni `demo-estable` y su despliegue,
no llama a ninguna IA, no toca la red y no inicia el piloto. **Ningún registro sellado se reescribió:** `docs/revision/`
sólo creció.

---

## 1. Los cuatro registros sucesores

| sucesor | antecesor | diferencias medidas | ¿viajaba alguna aprobación? |
|---|---|---|---|
| `PHASE3_COMMON_TONE_PROBES_SUCCESSOR.json` · `COMMON_TONE_PROBES_V2` | `PHASE3_COMMON_TONE_PROBES.json` | **78**, las 78 mediciones, las 78 de ACS (`across_families` 1, `edge_case_matrix` 4, `family_probes` 73) | no: nadie revisó las sondas |
| `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET_SUCCESSOR.json` · `…FACULTY_REVIEW_SUCCESSOR_1` | `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json` | **233**: 217 mediciones y 16 de identidad de origen (4 escenarios × 4 campos) | **sí la había, y NO viaja** |
| `PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json` · `…FACULTY_REVIEW_SUCCESSOR_1` | `PHASE4_OPIOID_REVIEW_SET.json` | **1**: `summary.shadow_failures[0]` | no: el antecesor declara que nadie lo revisó |
| `PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR_2.json` · `FAMILY_CENSUS_FIGURE_MEASURED_V4` | `PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR.json` | **0 de medición**: sólo se movió el código generador | no: ninguno de los dos tuvo revisión |

Los cuatro declaran los **seis campos** que el mandato exige, escritos **una vez** en
`test_tone_successor_analysis.succession()` para que los tres primeros digan lo mismo y no haya tres redacciones del
mismo contrato.

### 1.1 La causa de los dos del tono es una sola, y es anterior a esta línea

`1e74fed4` (`TD-597`, 2026-12-29) hizo que el adaptador de ACS ancle el arribo **del propio paciente** en vez de una
referencia fija de la Fase 2. Los dos registros fijan `clinical_core` en `867bac09…` (la Enmienda 3) frente al núcleo
vivo `ddb54618…`, y difieren además en otras tres piezas cada uno. La guarda estaba haciendo su trabajo: reportaba un
registro envejecido, no un defecto.

### 1.2 La magnitud, corregida: `TD-888` publicaba una cifra incompleta

`TD-888` decía «sólo el minuto 3, 1 mmHg». Medido sobre el escenario de ACS del conjunto revisado:

| | antecesor | sucesor |
|---|---|---|
| minutos mostrados que difieren | — | **26 de 31** (el 3, el 5, el 6 y del 8 al 30) |
| última lectura (minuto 30) | 122/77, PAM 92 | **118/75, PAM 89** |
| ganancia de PAM al minuto 10 | 16,41 mmHg | **14,41 mmHg** |
| ganancia de PAM al minuto 30 | 16,48 mmHg | **14,40 mmHg** |

Un resultado que se mueve 3 mmHg en la última lectura no es un resultado al que una aprobación anterior pueda seguir.
Esta corrección es material y refuerza, no debilita, la decisión de no transferir la ratificación.

### 1.3 Lo que el sucesor del conjunto declara sobre la revisión humana

Al conjunto multiescenario **sí lo revisó una persona docente** el 2026-11-18 (`FD-TONE-RATIFY-01` a `-09`: `ACCEPT` 1,
`ACCEPT_WITH_LIMITATION` 3, `RECALIBRATE` 0, `REJECT` 1). Su `certification_scope` dice, y sus guardas lo exigen en las
dos direcciones:

- `the_human_review_does_not_travel: True` y `ratification_transferred: False`;
- `the_human_review_refers_to`: el registro anterior, por su identificador y su digesto de archivo, con la fecha y la
  referencia de la decisión. Es un **puntero**, y es el **único** sitio del registro donde las cifras de aquella
  ratificación aparecen: fuera de él no se nombran (comprobado);
- `no_human_review_of_this_representation: True` y `no_human_review_is_fabricated_here: True`;
- su `set_id` es el del sucesor, de modo que `faculty_tone_review.load_set()` lo **rechaza** y la pantalla docente no
  puede abrirlo como si fuera el conjunto revisado; el conjunto fijado sigue cargando sin un solo problema.

**Ninguno de los cuatro registros contiene un juicio, un veredicto ni una firma.** Se comprueba por **estructura** —las
claves de juicio y los valores que son exactamente una etiqueta de veredicto—, no por subcadena: los dos antecesores
contienen prosa legítima con las palabras «reviewer» y «acceptable» —un falsificador de la región, una limitación
declarada y un motivo de exclusión— que reproduce palabra por palabra, y buscar subcadenas la habría confundido con una
aprobación. El control positivo del recorrido va al lado.

### 1.4 El del opioide: el caso en que no había nada que transferir

El antecesor declara en `what_this_set_is_not.faculty_review` que **ninguna persona docente** revisó esas 18
trayectorias. El sucesor **copia esa declaración** en vez de reescribirla. La única diferencia es el mensaje con que la
compuerta de linaje se niega: nombra `PHASE2_AMENDMENT_8` donde el sellado nombra `PHASE2_AMENDMENT_5`. Las dieciocho
trayectorias son idénticas, la clasificación sigue siendo `MAPPING_GAP` y ninguna cantidad clínica se movió.

**Detalle que importa:** este sucesor se selló **sin** la vista previa de certificación, porque la condición que su
antecesor declara es la de la compuerta **negándose**. Por eso sus guardas viven en un archivo que **no** importa
`lineage_gate` —ponérselo las saltaría justo en la corrida que las ejercita— y escriben las **dos** ramas: reproducción
exacta en su condición, diferencia **acotada** en la otra. El campo `generated_under_the_certification_preview` es un
**hecho del sellado**: `False` aquí, `True` en los dos del tono.

---

## 2. `FD-A8-01` y las referencias incompletas

De las **35** etiquetas de decisión que los cuerpos de concesión citan junto a la ruta del Decision File, **tres** no
tenían fila. La causa **no** es que falte una autorización: las dos decisiones reales existen y están escritas —el
mandato del 2026-12-31 en el campo `authorized` del registro sellado de la octava enmienda; el punto 3 del mandato del
2026-12-29 en el encabezado de `docs/PHASE9_PERFUSION_GRANT.md`—. Lo que faltó fue asentarlas en el Decision File, que
dejó de recibir secciones el 2026-12-29 mientras el trabajo siguió.

La sección «FD-A8 y FD-P9» las asienta, diciendo de sí misma que **no certifica, no valida clínicamente, no aprueba
ninguna magnitud y no amplía ninguna autoridad**. `FD-P9-02` a `FD-P9-09` **no se escriben**: el cuerpo de la concesión
cita un rango de diez y la decisión real se asentó como documento de etapa; fabricar ocho filas intermedias para que el
rango cuadre sería inventar ocho decisiones que nadie tomó. Ningún cuerpo de concesión se tocó — editarlo es emitir una
versión.

---

## 3. `demo-estable`: el runbook describe la cabeza estable

La exigencia de que los cinco archivos citados fueran byte a byte los mismos en las dos ramas era un **proxy**: servía
para que las otras seis pruebas pudieran leer el árbol de desarrollo y afirmar cosas de la demostración. El proxy
caducó cuando `app.py` divergió, y el mandato resuelve la pregunta: la separación es deliberada.

Ahora las seis leen el archivo **del objeto de git de `b3c9c58a`**, que es lo que el runbook describe; antes, en cuanto
las ramas se separaban, afirmaban del árbol equivocado. `test_g1` comprueba que los cinco existen en esa cabeza, **qué
diverge hoy medido** (`app.py`, +102 / −4; los otros cuatro byte a byte) y que el runbook lo **dice**; `test_g1b`
comprueba que leer de esa cabeza **muerde**. El runbook gana la sección «0 bis» con la tabla medida. **No se tocó
`demo-estable`, su despliegue ni su seguimiento.**

---

## 4. La carrera de los censos (`TD-1904` → `TD-2250`), reproducida antes y medida después

El control positivo de `test_tree_syntax_sweep::test_b1` escribía un `.py` que **no compila** en la **raíz del
repositorio**, mientras el ejecutor reparte su cola entre **cuatro hilos sobre el mismo checkout** y **56** archivos
recorren el árbol. La nota de `TD-461` que suele citarse cubre las esperas **entre fragmentos**, no los cuatro hilos
**dentro** de uno.

| | medido |
|---|---|
| reproducción, como corre CI (`--particiones 4`) | **81 pruebas, 1 falla**: `test_shadow_core_isolation::test_the_development_only_packages_are_reachable_only_from_test_code`, `SyntaxError: '(' was never closed` |
| ventana | ~4 s sobre 1 514 archivos |
| tras la reparación, tres corridas | **83 pruebas, 0 fallas, 0 errores, 0 omisiones por configuración**, las tres |

La reparación es de tres piezas: el control positivo de la raíz escribe un módulo que **sí** compila (y comprueba que
el listado crece en exactamente uno y vuelve); el archivo **roto** se mide sobre un **espejo del alcance real** —un
enlace simbólico por archivo, con la misma ruta relativa, comprobado igual al listado real—; y una guarda de AST exige
que **ninguna** prueba escriba bytes que no compilan en la raíz, con su control positivo usando el texto del código
anterior.

---

## 5. El hallazgo de fondo: qué módulo arrastra qué registro (`TD-2256`)

De los **181** registros de `docs/revision/`, **74** declaran un código generador, con **121** claves distintas.
`clinical_core` arrastra **40**; `development_management_trace.py`, 18; seis módulos del Trace y del currículo, 13 cada
uno; `runtime_shadow_families.py` y `test_tone_pathway_analysis.py`, 11. Eso dice **de antemano** qué cambio envejece
qué.

La **comprobación barata** no existía y se construyó:
`python3.11 test_generating_code_coupling_analysis.py runtime_shadow_families.py` (o `--diff`) responde en menos de un
segundo y sin correr ninguna prueba. Importa sólo módulos de la biblioteca estándar —comprobado por AST, igual que que
no escribe nada— y **no sustituye la suite**: dice qué mirar antes de pagarla. Sus controles negativos están sobre
material sintético (una pieza movida, la clave del núcleo movida, una pieza quitada) y sobre material **real y ya
ocurrido** (la comprobación nombraba de antemano el registro que `TD-2255` tuvo que suceder).

Y la distinción de `TD-868`, medida **por estructura** y no por etiqueta: **3** guardas exigen reproducción —y
convierten su registro en un **indicador vivo**, que cada cambio del generador pone rojo aunque lo medido no se mueva—
frente a **18** que admiten envejecer y protegen el pin del índice y la diferencia acotada. Reclasificar cualquiera de
ellas toca el contrato de un registro sellado y es de quien lo posee: aquí se mide y se nombra, no se decide.

**El ejemplo vivo del propio hallazgo, declarado y no sellado:** la reparación de `TD-2250` cambió `tree_probe_race()`,
que vive dentro de `measured()`, de modo que el sucesor que **otra línea** acababa de sellar para los requisitos de la
octava envejeció en **50 campos** —todos en `blocking`, `long_tail` y `gate`, porque esta línea **cerró** cuatro de las
fallas que ese registro cuenta—. No se sella aquí su sucesor: es un indicador vivo del triaje de una corrida, su línea
sigue viva, y dos líneas sellando el sucesor del mismo antecesor producirían dos representaciones del mismo cambio.

---

## 6. El índice de registros históricos

| | |
|---|---|
| entradas | **175 → 181**, con **0 quitadas** y **0 comunes reescritas**, comparadas una por una contra el índice de `b78c0599` |
| de esas seis, de esta línea | 4 (los cuatro sucesores) |
| de otras líneas, cubiertas inevitablemente al recomputar | 2: `PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.json` (entró en `acf35b5a` sin mover la constante) y `…_SUCCESSOR_1.json` (de `9f8359c7`) |
| `legacy_entries_digest` | **sin mover**: las mismas 101 heredadas |
| `index_problems()` | `[]` |

**Defecto de esta misma línea, reparado antes de publicar y dicho en vez de corregido en silencio:** el primer intento
escribió en la **cabecera** del índice una clave `entries_digest` que el contrato no tiene —`hr.entries_digest` recibe
el índice **entero**, no su sección de registros, y llamarla con la sección devolvía el digesto de la cadena vacía—.
`index_problems()` no lo habría visto, porque no valida claves de cabecera que el contrato no declara. La clave se
quitó.

---

## 7. Lo implementado, lo efectivamente probado y lo pendiente

| | |
|---|---|
| **Implementado** | cuatro registros sucesores sellados e indexados; los constructores `test_tone_successor_analysis.py` y `test_opioid_successor_analysis.py`; el sucesor del censo de familias dentro de su propio módulo; la sección «FD-A8 y FD-P9» del Decision File; la sección «0 bis» del runbook; la reparación de la carrera de los censos; `test_generating_code_coupling_analysis.py` |
| **Efectivamente probado** | `test_phase14_tone_successor_records.py` 20 · `test_phase14_opioid_successor_record.py` 6 · `test_phase14_generating_code_coupling.py` 15 · `test_phase3_tone_review_records.py` 17 · `test_phase3_tone_titration.py` 50 · `test_phase4_opioid_consolidation.py` 28 · `test_family_census_figure_successor.py` 9 · `test_deployment_runbook.py` 21 · `test_phase3_grant_supersession.py`, `test_decision_register.py`, `test_decision_file_ids.py` 62 · `test_phase3_historical_record_versioning.py` 31 · `test_tree_syntax_sweep.py` 7 |
| **Pendiente, y de quién** | el sucesor de `PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS_SUCCESSOR_1.json`, de la línea que lo posee (§5); la reclasificación de las 3 guardas de indicador vivo, de quien posee cada registro; enchufar la comprobación barata a `run_regressions.py`, de quien integre (movería el conteo de 56) |
| **No hecho a propósito** | ninguna certificación, ninguna promoción, ninguna magnitud, ninguna autoridad, ninguna revisión humana fabricada, ningún registro sellado reescrito, ningún cuerpo de concesión editado, `demo-estable` intacta |

**La frase honesta:** los cuatro registros vuelven a reproducirse y las guardas que estaban rojas a propósito vuelven a
verde sin que ninguna se afloje — cada una que se tocó quedó **más estricta**, con su control positivo al lado. Lo que
esta etapa **no** puede cerrar, y no cierra, es la revisión humana de la representación nueva del tono: la anterior
sigue siendo la revisada, y la nueva **no** la hereda.
