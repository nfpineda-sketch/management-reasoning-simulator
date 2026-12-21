# Fase 3 · Mapa medido de la integración progresiva del núcleo común

**Fecha:** 2026-12-21 · **Rama:** `phase-3-progressive-integration`, desde el candidato publicado
`281098f1d172608918b964235fc427fc4d89aeec` de `phase-2-amendment-5-common-mechanisms`.

> **Qué es.** El inventario, **medido contra el código**, de qué capacidades del núcleo común están cableadas en el
> simulador, cuáles están dormidas y no activables, y qué condición exacta falta para cada paso siguiente. Cada
> cifra de este documento la recalcula `test_phase3_integration_map.py` en cada corrida: si una cambia, la prueba
> falla en vez de que el documento envejezca en silencio.
>
> **Qué no es.** No amplía ninguna autoridad, no cambia lo que ve el residente, no emite ninguna concesión, no
> toma ninguna decisión docente y no toca `clinical_core/`, el lector, los baselines ni ningún registro sellado.
> `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 0 · Lo nuevo de este ciclo, en una línea

`runtime_integration_map.py`, un módulo **puro** (sólo stdlib: no importa el núcleo, ni la capa de la Fase 3, ni la
aplicación, ni `os`) que clasifica las capacidades y nombra lo que falta; y `test_phase3_integration_map.py`
(**23 pruebas**: 7 de medición, 4 de pureza, 6 controles negativos, 4 de la regla de llegada por familia
y 2 del radio de alcance).

## 1 · El mapa por variable: 22 variables, 3 con autoridad

`runtime_authority.ownership()` reparte las 22 variables que la sombra declara comparables (`DOMAIN_OF`, 8 dominios).
Medido:

| Dueño declarado | Cuántas | Cuáles |
|---|---|---|
| `common_authority` | **2** | `sbp`, `dbp` |
| `derived_in_display_from_common` | **1** | `map` |
| `legacy_authority` | **15** | `V_ml_eq`, `crt_s`, `hr`, `rhythm`, `spo2`, `fio2`, `respiratory_rate`, `lactate_mmol_l`, `glucose_mg_dl`, `k_mmol_l`, `hb_g_dl`, `fluid_delivered_ml`, `blood_delivered_units`, `pulse_present`, `consciousness_level` |
| `comparison_only` | **4** | `D`, `delivery_rel`, `hemostasis_relief`, `transfusion_overload_units` |

La concesión viva nombra exactamente `sbp`, `dbp` y `map`. Las otras **19** corren en sombra: el núcleo las calcula
en vivo junto al motor y nadie las lee como autoridad.

**La regla que impide ampliar el dominio por declaración.** El mapa reporta una variable con autoridad **sólo** si
la concesión la nombra **y** la propiedad declarada dice que es del núcleo común. Las dos cosas, nunca una: una
concesión que nombrara `hr` mientras `ownership()` la sigue dando por heredada no es autoridad, es una
incoherencia, y el mapa la lee como sombra (control negativo `n2`).

## 2 · El mapa por capacidad: 8 capacidades, 4 dormidas y no activables

| Capacidad | Estado | Falta | Tipo |
|---|---|---|---|
| puente de la sombra en vivo | `WIRED_SHADOW_ONLY` | mecanismo de llegada y escritor propio por familia; además una decisión metodológica | ingeniería + **decisión** |
| autoridad de presión de GI | `DORMANT_NOT_ACTIVABLE` | **`lineage_certified`** | certificación |
| autoridad de norepinefrina de GI | `DORMANT_NOT_ACTIVABLE` | `lineage_certified`; la semántica de «continuar sin tasa» | certificación + **decisión** |
| consciencia común en el campo vivo | `DORMANT_NOT_ACTIVABLE` | 4 lectores de imagen sin enrutar; 3 del motor congelados; cuál lectura rige | ingeniería + **enmienda** + **decisión** |
| sitio de autoridad del par | `DORMANT_NOT_ACTIVABLE` | registro de concesiones del par vacío; aprobación docente del dominio en `NOT_GRANTED` | **decisión** (×2) |
| `runtime_arrival_state.py` (D0) | `BUILT_BUT_UNREAD` | declararlo en la capa; decidir cablearlo | ingeniería + **decisión** |
| `runtime_arrival_snapshot.py` (D0/D1) | `BUILT_BUT_UNREAD` | ídem | ingeniería + **decisión** |
| `runtime_compensatory_phenotype.py` (D1) | `BUILT_BUT_UNREAD` | ídem | ingeniería + **decisión** |

Cuentas: **17** condiciones pendientes en total — 8 de decisión docente, 2 de certificación, 1 de enmienda de la
Fase 2 y 6 de ingeniería. **7 de las 8** capacidades están bloqueadas por algo que esta línea no puede cerrar.

## 3 · La compuerta de diez condiciones, medida

Con la configuración de desarrollo publicada (`MRS_PHASE3_AUTHORITY=limited_common_authority`,
`MRS_PHASE3_AUTHORITY_ENVIRONMENT=development`, `MRS_PHASE3_SHADOW=shadow_compare`, el snapshot de presión
ratificado y, para la norepinefrina, el selector del tono) sobre `gi_bleed_57m`:

```
granted: False
OK  authority_flag          OK  no_pilot
OK  approved_snapshot       OK  no_unsupported_action
OK  family_and_case         NO  phase2_digest   <-- la única
OK  environment             OK  layer_version
OK  authority_domain        OK  explicit_development_grant
motivo: the live common core PHASE2_AMENDMENT_5 is not a certified member of the core lineage:
        CANDIDATE (active_core_certified)
```

**Nueve de diez se cumplen; la décima es el linaje.** Idéntico para la concesión de presión (**V8**) y la de
norepinefrina (**V6**). Es la compuerta funcionando, no un defecto: mientras la Enmienda 5 sea `CANDIDATE`, una
corrida ordinaria de desarrollo no abre nada. La vista previa de certificación (`MRS_CORE_CERTIFICATION_PREVIEW`
más su plugin de pytest, que **ningún** módulo del tiempo de ejecución lee) es lo único que la lee `CERTIFIED`, y
una corrida previsualizada lo declara en su propia cabecera.

Linaje medido: 6 miembros (`PHASE2_CLOSURE`, `_AMENDMENT_1` a `_AMENDMENT_5`); núcleo activo `PHASE2_AMENDMENT_5`,
digesto `af804c5ed055…`. Registros de concesiones: **8** versiones de presión (viva la V8, 7 superadas) y **6** de
norepinefrina (viva la V6, 5 superadas), cada superada reemplazada por una registrada.

## 4 · La regla de llegada de la sombra en vivo (hallazgo medido)

Los documentos dicen que la sombra en vivo es sólo de GI «y del opioide». Medido del código, el motivo es más
preciso y más útil: **hay exactamente dos mecanismos** por los que la llegada de una familia puede ser honesta en
un encuentro vivo, y cada familia viva usa **uno distinto**.

| Familia | Mecanismo de llegada | Mapea más que oxígeno | Elegible | Declarada viva |
|---|---|---|---|---|
| `gi_bleed` | `ARRIVAL_DERIVED_FROM_THE_LIVE_STATE` (`anchors` lee `state`) | sí (`fluid`, `blood`, `ppi`) | **sí** | sí |
| `opioid` | `ARRIVAL_IDENTITY_REFUSES_ANOTHER_PATIENT` (`arrival_identity` sobrescrito) | sí (`naloxone`) | **sí** | sí |
| `acs` | **ninguno** | no (sólo `oxygen`) | no | no |
| `pulmonary_edema` | **ninguno** | no | no | no |
| `pulmonary_embolism` | **ninguno** | no | no | no |
| `asthma` | **ninguno** | no | no | no |

A las cuatro familias que no corren en vivo les faltan **las dos mitades a la vez**, no una: su `anchors()` ignora
el estado del encuentro (comprobado por AST: ningún uso de `state` en el cuerpo) **y** su adaptador sólo mapea
oxígeno. Por eso ampliar la sombra en vivo no es un cambio de cableado.

El control negativo es `declared_but_not_eligible`, que tiene que estar **vacía siempre**: una familia metida en
`LIVE_FAMILIES` sin uno de los dos mecanismos correría la trayectoria de un paciente de referencia y la rotularía
como la de este paciente. Hoy la lista de elegibles y `LIVE_FAMILIES` coinciden exactamente, **6 de 6**.

## 5 · Lo que está dormido, y por qué no se puede activar

Cada mecanismo es una **constante de código**, no una bandera: ninguna variable de entorno, ningún Secret, ningún
archivo y ningún valor de `COMMON_CORE_RUNTIME_AUTHORITY` llega hasta ellas.

| Qué | El mecanismo exacto | Medido |
|---|---|---|
| sitio de autoridad del par | `GRANT_REGISTRY` vacío y `FACULTY_APPROVAL[GI_PAIR_AUTHORITY] = NOT_GRANTED`, dos de las **9** condiciones de armado | `{}` y `NOT_GRANTED` |
| consciencia común en el campo vivo | `UNROUTED_CONSEQUENTIAL` no vacía bloquea todo mapeo (`mapping_problems`) | **7** lectores: 4 de imagen y 3 del motor, de los cuales **3** congelados por el cierre de la Fase 2 |
| vista común para cualquier lector | `COMMON_VIEW_READERS` vacío: cada lector enrutado recibe la palabra heredada | **5** enrutados, **0** con vista común |
| autoridad fuera de presión | `AUTHORITY_DOMAIN` es la tupla exacta `("sbp","dbp","map")` y la compuerta la exige | condición `authority_domain` |
| los tres módulos de la Enmienda 5 | ningún ejecutable registrado los importa (comprobado por AST sobre toda la raíz) | **0** lectores no de pruebas |

## 5 bis · El radio de alcance de una promoción

Una promoción no es gratis: hace que **todo** módulo que lea la clave del observable empiece a leer un valor
derivado del núcleo común. Medido el 2026-12-21 sobre los módulos de la raíz que no son de pruebas — número de
módulos con al menos un uso sintáctico de la clave, y número de usos:

| Variable | Clave del observable | Módulos | Sitios |
|---|---|---|---|
| `sbp` | `sbp` | 84 | 379 |
| `spo2` | `spo2` | 61 | 285 |
| `dbp` | `dbp` | 71 | 279 |
| `consciousness_level` | `mental_status` | 58 | 206 |
| `respiratory_rate` | `respiratory_rate` | 41 | 197 |
| `crt_s` | `crt` | 48 | 194 |
| `hr` | `hr` | 57 | 172 |
| `rhythm` | `rhythm` | 43 | 128 |
| `pulse_present` | `pulse_present` | 36 | 117 |
| `glucose_mg_dl` | `glucose_mg_dl` | 17 | 54 |

Dos avisos, y van en la lectura, no en una nota al pie:

- **No es la métrica del inventario P3-210** (54 módulos, 119 sitios, **32** lectores ejecutables de
  `mental_status`). Aquél clasificaba cada sitio por función y contaba a mano los lectores ejecutables; éste cuenta
  usos sintácticos de la clave. Sirve para una sola cosa: el **orden de magnitud** del radio de una promoción.
- Los conteos **no se fijan** en la prueba. Cinco líneas trabajan en paralelo sobre la raíz y un conteo exacto
  sería una prueba frágil sin ser más segura. Lo que la prueba fija es que cada variable visible tiene clave
  declarada, que su radio se pudo medir, y que **ninguno es cero**: un radio de cero sería una medición rota, no
  una promoción inocua (control negativo `x2`: lo no medido se reporta `unknown`, nunca cero).

`map` no aparece porque la pantalla la deriva de `sbp` y `dbp`, no la lee del observable.

## 6 · Inventario de lo que requiere decisión docente

**No se toma ninguna.** Cada fila dice qué habilita y qué cuesta. Los identificadores `FD-INTEG-*` son
**propuestas de fila** para el Decision File, no filas registradas.

| # | Decisión | Qué habilita | Qué cuesta |
|---|---|---|---|
| `FD-INTEG-01` | Promover la Enmienda 5 de `CANDIDATE` a `CERTIFIED` tras su certificación integral | Es la **única** condición que falta para que la autoridad de presión de GI vuelva a abrirse con la V8, y la primera de dos para la de norepinefrina con la V6 | Una corrida de certificación en verde y la promoción del registro; ninguna decisión clínica nueva |
| `FD-INTEG-02` | Aceptar «Continue norepinephrine» sin tasa como **no-op**, o mantenerlo como falla cerrada | Cierra la segunda limitación de la autoridad viva de norepinefrina | Decidir si una orden que no repite la tasa es continuar o es una orden incompleta; hoy falla cerrado, que es lo conservador |
| `FD-INTEG-03` | Cuál de las **tres** lecturas de consciencia rige (`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`) | Precondición de toda autoridad de consciencia; también de la coherencia del cuadro de 3B | Juicio clínico; mientras no se tome, el estado mental visible sigue siendo el del motor heredado, desacoplado de la presión de la autoridad |
| `FD-INTEG-04` | Enrutar los **4** lectores consecuentes de imagen y apariencia | Vacía 4 de los 7 bloqueadores del mapeo al campo vivo | Ingeniería, más la decisión de que la apariencia del paciente pueda depender del núcleo común (una edición de imagen puede ser una llamada pagada) |
| `FD-INTEG-05` | Abrir el procedimiento de enmienda del congelamiento de la Fase 2 para los **3** lectores del motor | Vacía los 3 bloqueadores restantes; sin esto el mapeo al campo vivo nunca es posible | Mueve digestos de un cierre registrado: es el procedimiento completo de enmienda, no una edición |
| `FD-INTEG-06` | Registrar una concesión del par presión + consciencia y conceder su dominio | Arma el sitio del par, que está **construido y probado** desde P3-224 | Dos actos docentes; presupone `FD-INTEG-03` |
| `FD-INTEG-07` | Un mapeo de llegada certificado para una familia no viva (y su escritor de tratamiento propio) | Amplía la sombra en vivo más allá de GI y el opioide | Decisión metodológica por familia, más el escritor del tratamiento que define su manejo; las cuatro necesitan ambas cosas |
| `FD-INTEG-08` | Cablear alguno de los tres módulos de la Enmienda 5 (D0/D1) a la autoridad viva | Es lo que movería las cuatro variables hoy inertes (FC, FR, lactato, relleno) | Antes hay que declarar el módulo en `LAYER_SOURCES` (`TD-191`), y cambia lo que el simulador calcula |

Lo que **no** está en esta lista, y sigue como estaba: ampliar la autoridad clínica, iniciar el piloto con
residentes, desplegar para residentes, y alterar registros certificados.

## 7 · Deuda declarada

| Id | Qué |
|---|---|
| **`TD-190`** | La guarda textual R13 (`test_runtime_shadow_plumbing.py::test_r13`) marca como lector de la sombra a `corrections_registry.py`, porque una entrada de corrección **nombra** `runtime_shadow_evidence` en `affects.modules` y en tres identificadores de prueba. No es una brecha de aislamiento (el registro no importa nada), es una imprecisión de la guarda, y hace que R13 esté **en rojo en el candidato publicado**. Preexistente: introducida por `344be56`, presente ya en `966d50a` y en `281098f`. No se repara aquí: `corrections_registry.py` es fuente de verdad de otra línea. |
| **`TD-191`** | Los tres módulos de lectura de la Enmienda 5 (`runtime_arrival_state.py`, `runtime_arrival_snapshot.py`, `runtime_compensatory_phenotype.py`) están **fuera** de `LAYER_SOURCES`, así que el digesto de la capa —que es la identidad del código que produjo cada artefacto— **no los cubre**. Hoy es inocuo porque ningún ejecutable los lee; el día que la autoridad lea uno, el artefacto no lo fijaría. Declararlos es un requisito previo de `FD-INTEG-08`. |

Ninguno de los dos está transcrito todavía a `docs/REGISTRO_DEUDA_TECNICA.md`: cinco líneas trabajan en paralelo
sobre ese archivo y la transcripción se deja a quien consolide.

## 8 · Límites de esta medición

- El escaneo de `anchors` es **sintáctico** (¿usa el cuerpo el parámetro `state`?). Es decisivo aquí porque los
  cuatro adaptadores no vivos no lo mencionan, pero no vería un acceso dinámico.
- «Mapea más que oxígeno» es un **indicador medible** de que falta el escritor del tratamiento propio de la
  familia, no un juicio clínico sobre cuál es ese tratamiento.
- El mapa clasifica lo que las declaraciones dicen. No vuelve a ejecutar fisiología, no valida magnitudes y no
  afirma nada clínico: **0 magnitudes aprobadas**, como antes.
- Las cifras son de una corrida en un proceso, con las banderas de desarrollo en el entorno de la prueba. Lo que
  la página hace con las banderas apagadas no cambia, y ninguna prueba de este ciclo lo tocó.
