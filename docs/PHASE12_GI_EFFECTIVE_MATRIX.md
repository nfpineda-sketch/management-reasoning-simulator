# La matriz efectiva: los 17 campos del laboratorio y los nueve dominios de GI, por las ocho columnas del mandato

**No editar a mano.** Este documento lo **genera** `test_phase12_gi_matrix_analysis.render()` y una prueba (`test_phase12_gi_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado`) exige que el archivo sea exactamente su salida. Regenerarlo:

```
python3.11 -c "import pathlib, test_phase12_gi_matrix_analysis as m; pathlib.Path(m.DOCUMENT).write_text(m.render(), encoding='utf-8')"
```

**Encargo que lo autoriza:** primera prioridad del mandato del 2026-12-30 — «Construye la matriz efectiva de los 17 campos del laboratorio y los nueve dominios fisiológicos de GI. Para cada uno, documenta y verifica: quién lo calcula, quién tiene autoridad para escribirlo, quién lo lee, qué mecanismos lo modifican, qué órdenes llegan al mecanismo, qué ve el usuario, qué queda registrado, qué dependencias heredadas persisten.»

**Qué es.** Una **medición**, no fisiología y no migración. Cada celda sale de una lectura del código o de una corrida. **Ninguna decisión tomada**, ningún parámetro elegido, ninguna autoridad ampliada: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

**Qué NO es.** Las ocho columnas **no son** los ocho pasos del itinerario de la Fase 9: los ocho pasos de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §1 preguntan hasta dónde llegó un dominio en su itinerario de transferencia; las ocho columnas de este mandato preguntan quién calcula, quién escribe y quién lee cada cosa hoy. Comparten el número ocho y nada más.

---

## 0. Las cinco frases que esta medición cambia

1. **En la configuración con que corre la aplicación, el residente no ve ni un número calculado por el núcleo común.** Medido sobre el encuentro, campo por campo: los 17 que ve vienen de `LEGACY_ENGINE`, `LEGACY_FAMILY_ENGINE`, y del núcleo común vienen **0**. En ese proceso la compuerta de autoridad tampoco concede, y lo que le falta es `approved_snapshot`, `authority_flag`, `environment`, `explicit_development_grant`. La cifra honesta de la sala es **0 / 17**. Con las diez banderas de la configuración de **desarrollo** puestas por un arnés, la compuerta **sí** concede desde que la octava enmienda quedó certificada, y nombraría `sbp`, `dbp`, `map`: 3 / 17 es el cómputo **hipotético** «si alguien pusiera las diez banderas», no integración efectiva —la aplicación no pone ninguna de las cuatro de desarrollo y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`—.
2. **El laboratorio docente sí lee nueve de los diecisiete** (9 / 17) —y 4 campos más del control de la fuente que el residente no ve, 21 declarados en total—, y es el **único** sitio de la aplicación donde un observable del núcleo se presenta. Los dos alcances **no coexisten en un proceso**: la compuerta del laboratorio rechaza un proceso que nombre una bandera de autoridad.
3. **El núcleo publica 42 cantidades por minuto para esta familia y la aplicación lee 14.** Las otras 28 son las que el mandato prohíbe contar como integración efectiva.
4. **No hay ninguna sustitución silenciosa entre los 17 campos**, y lo que lo impide **no es la pantalla sino el registro**: la marca de procedencia está en `off` por omisión en las dos vistas, y lo que nombra los dos motores es la tabla de comparación certificada. Con la sombra apagada —la configuración por omisión— no hay registro **porque no hay núcleo**: 0 minutos calculados.
5. **4 de las 6 órdenes probadas llegan al mecanismo del núcleo** y todas ellas mueven algo; la norepinefrina y la hemostasia endoscópica **no las representa el adaptador registrado**.

---

## 1. Los campos, contados aquí y no copiados del mandato

El mandato nombra **17** y **17** son los de `candidate_lab.bedside.FIELDS`, que es el denominador de lo que el residente ve. **No falta ninguno.** Pero desde P11-06 el laboratorio declara **21**: los 17 más **4** campos del **control de la fuente** (`candidate_lab.source_effect.SOURCE_FIELDS`).

| campo extra | unidades | canal del núcleo | clase |
|---|---|---|---|
| `source_shed_ml` | mL | `state:blood.shed_ml` | `COMMON_CORE_SHADOW` |
| `source_bleeding_fraction` | share | `state:disease.gi_haemorrhage.bleeding_fraction` | `COMMON_CORE_SHADOW` |
| `source_controlled_at` | min | `state:disease.gi_haemorrhage.controlled_at` | `COMMON_CORE_SHADOW` |
| `circulating_volume_ml` | mL | `state:V` | `COMMON_CORE_SHADOW` |

**Los cuatro vienen del núcleo y los cuatro son canales de estado**: ninguno viaja en la vista `Derived`. Y no entran en los 17 porque los cuatro son lecturas del laboratorio docente sobre canales de estado; ninguna pantalla del residente los dibuja, así que sumarlos al numerador y al denominador de «lo que el residente ve» mediría otra cosa.

**Y el control de la fuente tiene cinco desenlaces, de los que el laboratorio puede enseñar uno**: `SUCCESSFUL_HAEMOSTASIS` de 5. Los otros cuatro no tienen observable porque el módulo de enfermedad del núcleo certificado lleva **una** cuota que sólo baja una vez. Es un límite medido del mecanismo, no una omisión de la presentación.

---

## 2. Quién calcula el arribo · el patrón comprobado en la fuente

Otra línea halló que `clinical_cases.py` **no menciona `pump_reserve` ni una vez** y que el 0,5 que varios documentos atribuyen a un caso de ACS describe una **referencia fija de la Fase 2**, no al paciente. Aquí se comprueba el mismo patrón en la hemorragia digestiva, leyendo la **fuente** y no lo que un documento afirme. Da dos hallazgos materiales.

**P12-H3 · De las 34 anclas del arribo, sólo 10 distinguen a los dos pacientes de GI, y son las que el residente ya ve.** Las otras 23 valen lo mismo en los dos porque son el neutro declarado de `runtime_arrival_state.NEUTRAL` o están ausentes. `clinical_cases.py` menciona `pump_reserve` **0 veces**, y el perfil del adaptador **no recibe el caso** (`profile(self, point: 'str')`), así que todo lo que vive en el perfil es una referencia de la **familia** y no del paciente.

Por las siete capas del arribo (`runtime_arrival_state.LAYERS`, de la decisión D0):

| capa del arribo | qué significa | distinguen a los dos pacientes | en el neutro o ausentes |
|---|---|---|---|
| `1_basal_physiological_state` | what this patient is like when nothing is wrong | **ninguna** | `intrinsic_sinus_rate`, `intrinsic_respiratory_rate`, `metabolic_demand_baseline`, `reference_preload_fraction` |
| `2_blood_loss_and_volume_deficit` | how much blood is gone and how much of the circulating volume is missing | `hb` | `preload_fraction` |
| `3_oxygen_delivery_and_demand` | what reaches the tissues against what they are asking for | `spo2` | `arrival_delivery_ratio`, `fio2`, `metabolic_demand_baseline` |
| `4_accumulated_debt` | what the tissues are already owed when the patient arrives | **ninguna** | `arrival_oxygen_debt` |
| `5_lactate_production_and_clearance` | the lactate that is there and the part of it the arrival state explains | `lactate` | `arrival_lactate_excess`, `arrival_bicarbonate`, `arrival_paco2` |
| `6_compensatory_mechanisms_already_active` | what the patient is ALREADY doing about it at the moment of arrival | `hr`, `respiratory_rate`, `crt_s` | `pump_reserve`, `arrival_respiratory_distress` |
| `7_individual_patient_characteristics` | what makes this patient respond differently from another with the same insult | **ninguna** | `chronotropic_reserve_bpm`, `beta_blockade`, `arrival_mechanics_efficiency` |

La capa 7 es, en las palabras del propio repositorio, «lo que hace que este paciente responda distinto de otro con el mismo insulto», y **ninguno** de sus tres campos distingue a los dos pacientes. Lo mismo la capa 1, el estado basal, y la capa 4, la deuda acumulada. Los dos pacientes de GI se diferencian **sólo** en los números que el residente puede leer al llegar; todo lo que los haría responder distinto al mismo tratamiento está en el neutro de la familia. Y ninguno de los dos declara nada: `Anchors.declared` está vacío en los dos. Es la causa mecánica de la ausencia de severidad de llegada que la revisión preliminar de E4 ya había medido como **D0**, nombrada ahora en su fuente.

**P12-H4 · La familia de referencia no declara un mapeo de arribo certificado, y la ruta que sí usa descarta tres anclas que el caso declara.** `gi_bleed in CERTIFIED_ARRIVAL_MAPPINGS` es **False**: el único miembro es `acs`. El adaptador registrado construye sus anclas por `clinical_core.legacy_adapter.anchors_from_legacy(legacy_adapter.bank_case(case_id))`, no por `anchors_from_truth`, y las dos rutas **no dan lo mismo**:

| caso | ancla | ruta viva | ruta desde la verdad del caso |
|---|---|---|---|
| `gi_bleed_57m` | `intrinsic_sinus_rate` | None | 80.0 |
| `gi_bleed_57m` | `arrival_bicarbonate` | None | 17.3 |
| `gi_bleed_57m` | `arrival_paco2` | None | 31.0 |
| `gi_bleed_72f` | `intrinsic_sinus_rate` | None | 80.0 |
| `gi_bleed_72f` | `arrival_bicarbonate` | None | 19.8 |
| `gi_bleed_72f` | `arrival_paco2` | None | 33.0 |

El caso declara `abg_hco3` y `abg_paco2` —`gi_bleed_57m`: 17.3 y 31; `gi_bleed_72f`: 19.8 y 33— y la ruta viva los entrega como `None`. **No** se añadió `gi_bleed` a `CERTIFIED_ARRIVAL_MAPPINGS`: declarar un mapeo de arribo es una decisión metodológica, no un cableado, y este encargo mide.

**Y los dos hallazgos son independientes.** La negativa del gas no se levantaría entregando esas dos anclas: es una cuestión del **perfil**. Medido sobre el perfil comprometido de la familia, sus tres ganancias de ácido-base valen `None` (`deficit_to_acid_gain`, `acid_clearance_tau_min`, `acid_to_drive_gain`), así que la negativa no depende del arribo.

---

## 3. La matriz · los 17 campos que el residente ve

Columna por columna: **1** quién produce el número (los dos motores, sólo uno, ninguno) con la cantidad del núcleo entre comillas; **2** quién puede escribirlo hoy y si existe un sitio donde un valor del núcleo pueda aterrizar; **3** los sitios de lectura del árbol de módulos raíz y si el laboratorio lee una cantidad del núcleo para él; **4** el mecanismo del núcleo, en una línea; **5** cuántas de las órdenes que llegan al mecanismo mueven de verdad esta fila; **6** por qué camino lo ve el residente; **7** si la tabla de comparación certificada lo nombra; **8** cuántos sitios heredados lo leen y si el mecanismo heredado se retiró.

| fila | 1 quién lo calcula | 2 quién puede escribirlo | 3 quién lo lee | 4 qué mecanismo | 5 órdenes | 6 qué ve el usuario | 7 qué queda registrado | 8 deuda heredada |
|---|---|---|---|---|---|---|---|---|
| `sbp` | los dos (`sbp`) | autoridad GI (concedida) | 109 sitios · 56 módulos · lab sí | arterial pressure from the pump's output and the vascular tone | 3 de 4 mueven | en la instantánea | tabla certificada: `sbp` | 109 lectores · retirado: no |
| `dbp` | los dos (`dbp`) | autoridad GI (concedida) | 81 sitios · 44 módulos · lab sí | arterial pressure from the pump's output and the vascular tone | 3 de 4 mueven | en la instantánea | tabla certificada: `dbp` | 81 lectores · retirado: no |
| `map` | los dos (`map`) | autoridad GI (concedida) | 40 sitios · 19 módulos · lab sí | derived from the systolic and the diastolic | 3 de 4 mueven | en la instantánea | tabla certificada: `map` | 40 lectores · retirado: no |
| `hr` | los dos (`monitor_rate_bpm`) | heredado · hay sitio, no hay concesión | 44 sitios · 27 módulos · lab sí | the rhythm's rate with the sympathetic composition | 4 de 4 mueven | en la instantánea | tabla certificada: `hr` | 44 lectores · retirado: no |
| `spo2` | los dos (`spo2`) | heredado · hay sitio, no hay concesión | 55 sitios · 34 módulos · lab sí | gas exchange from the lung water, with the inspired fraction | 1 de 4 mueven | en la instantánea | tabla certificada: `spo2` | 55 lectores · retirado: no |
| `respiratory_support` | sólo el heredado (`setting:fio2`) | heredado · hay sitio, no hay concesión | 17 sitios · 11 módulos · lab sí | P14-01 | sin cantidad del núcleo | en la instantánea | **ningún registro de los dos motores** | 17 lectores · retirado: no |
| `respiratory_rate` | los dos (`respiratory_rate`) | heredado · hay sitio, no hay concesión | 32 sitios · 18 módulos · lab sí | the composed respiratory drive times the central availability | 4 de 4 mueven | en la instantánea | tabla certificada: `respiratory_rate` | 32 lectores · retirado: no |
| `work_of_breathing` | los dos (`label:work_of_breathing`) | heredado · hay sitio, no hay concesión | 28 sitios · 15 módulos · lab sí | P14-03 | sin cantidad del núcleo | en la instantánea | **ningún registro de los dos motores** | 28 lectores · retirado: no |
| `crt` | los dos (`crt_s`) | heredado · hay sitio, no hay concesión | 42 sitios · 24 módulos · lab sí | the arrival refill plus the output deficit | 3 de 4 mueven | en la instantánea | tabla certificada: `crt_s` | 42 lectores · retirado: no |
| `extremities` | los dos (`label:extremities`) | heredado · hay sitio, no hay concesión | 27 sitios · 14 módulos · lab sí | P13-03 | sin cantidad del núcleo | en el estado, no en la instantánea | **ningún registro de los dos motores** | 27 lectores · retirado: no |
| `mental_status` | los dos (`label:mental_status`) | heredado · hay sitio, no hay concesión | 67 sitios · 36 módulos · lab sí | P13-05 | 2 de 4 mueven | en la instantánea | tabla certificada: `consciousness_level` | 67 lectores · retirado: no |
| `peripheral_perfusion` | los dos (`label:peripheral_perfusion`) | heredado · hay sitio, no hay concesión | 10 sitios · 8 módulos · lab sí | the same number and the same pinned rule as the extremities, with … | sin cantidad del núcleo | en el estado, no en la instantánea | **ningún registro de los dos motores** | 10 lectores · retirado: no |
| `hemoglobin_g_dl` | los dos (`state:hb`) | heredado · **no hay sitio** | 7 sitios · 6 módulos · lab sí | the red cells left in the circulating volume, with dilution and … | 3 de 4 mueven | sólo si lo pide | tabla certificada: `hb_g_dl` | 7 lectores · retirado: no |
| `lactate_mmol_l` | los dos (`lactate`) | heredado · **no hay sitio** | 10 sitios · 8 módulos · lab sí | the oxygen debt and its clearance | 4 de 4 mueven | sólo si lo pide | tabla certificada: `lactate_mmol_l` | 10 lectores · retirado: no |
| `ph` | sólo el heredado (`gas:ph`) | heredado · **no hay sitio** | 13 sitios · 8 módulos · lab sí | the core computes this quantity whole … | sin cantidad del núcleo | sólo si lo pide | **ningún registro de los dos motores** | 13 lectores · retirado: no |
| `pco2_mm_hg` | sólo el heredado (`gas:paco2`) | heredado · **no hay sitio** | 9 sitios · 5 módulos · lab sí | the same refusal, from the same three undeclared gains | sin cantidad del núcleo | sólo si lo pide | **ningún registro de los dos motores** | 9 lectores · retirado: no |
| `bicarbonate_mmol_l` | sólo el heredado (`gas:bicarbonate`) | heredado · **no hay sitio** | 9 sitios · 5 módulos · lab sí | the same refusal | sin cantidad del núcleo | sólo si lo pide | **ningún registro de los dos motores** | 9 lectores · retirado: no |

## 4. La matriz · los nueve dominios fisiológicos de GI

Los nueve son los del punto 6 del mandato del 2026-12-29, en su orden literal, declarados y comprobados en `test_gi_domain_sequence_analysis.DOMAINS`. **No se renumeran y no se inventa la lista.** Las filas **no se suman entre sí**: un sitio que lee dos campos del mismo dominio se cuenta una vez por campo, y el control de la fuente y la recaída comparten `hemostasis_relief`.

| fila | 1 quién lo calcula | 2 quién puede escribirlo | 3 quién lo lee | 4 qué mecanismo | 5 órdenes | 6 qué ve el usuario | 7 qué queda registrado | 8 deuda heredada |
|---|---|---|---|---|---|---|---|---|
| `arterial_pressure` | los dos (`sbp`, `dbp`, `map`) | autoridad GI (concedida) | 115 sitios · 56 módulos · lab sí | clinical_core.derived.Derived.sbp / .dbp / .map | 3 de 4 mueven | en la instantánea | tabla certificada: `dbp`, `map`, `sbp` | 115 lectores · retirado: no |
| `perfusion_and_capillary_refill` | los dos (`crt_s`, `label:peripheral_perfusion`, `label:extremities`) | heredado · hay sitio, no hay concesión | 51 sitios · 27 módulos · lab sí | clinical_core.derived.Derived.crt_s | 3 de 4 mueven | en la instantánea · en el estado, no en la instantánea | tabla certificada: `crt_s` | 51 lectores · retirado: no |
| `heart_rate` | los dos (`monitor_rate_bpm`) | heredado · hay sitio, no hay concesión | 44 sitios · 27 módulos · lab sí | clinical_core.derived.Derived.pulse_rate_bpm / .monitor_rate_bpm | 4 de 4 mueven | en la instantánea | tabla certificada: `hr` | 44 lectores · retirado: no |
| `volume_and_haemoglobin` | los dos (`state:hb`) | heredado · **no hay sitio** | 7 sitios · 6 módulos · lab sí | clinical_core.derived.blood_haemoglobin(state.blood, anchors, … | 3 de 4 mueven | sólo si lo pide | tabla certificada: `hb_g_dl` | 7 lectores · retirado: no |
| `lactate` | los dos (`lactate`) | heredado · **no hay sitio** | 10 sitios · 8 módulos · lab sí | clinical_core.derived.Derived.lactate | 4 de 4 mueven | sólo si lo pide | tabla certificada: `lactate_mmol_l` | 10 lectores · retirado: no |
| `respiration_and_acid_base` | los dos (`respiratory_rate`, `gas:paco2`, `gas:ph`, `gas:bicarbonate`) | heredado · **no hay sitio** | 44 sitios · 22 módulos · lab sí | clinical_core.derived.Derived.respiratory_rate y … | 4 de 4 mueven | en la instantánea · sólo si lo pide | tabla certificada: `respiratory_rate` | 44 lectores · retirado: no |
| `consciousness` | los dos (`label:mental_status`) | heredado · hay sitio, no hay concesión | 67 sitios · 36 módulos · lab sí | clinical_core.derived.Derived.consciousness_level | 2 de 4 mueven | en la instantánea | tabla certificada: `consciousness_level` | 67 lectores · retirado: no |
| `definitive_source_control` | sólo el heredado | heredado · **no hay sitio** | 11 sitios · 5 módulos · lab no | ninguna cantidad de la vista `Derived` | sin cantidad del núcleo | **nunca** | **ningún registro de los dos motores** | 11 lectores · retirado: no |
| `deterioration_recovery_relapse` | sólo el heredado | heredado · **no hay sitio** | 5 sitios · 2 módulos · lab no | ninguna | sin cantidad del núcleo | **nunca** | **ningún registro de los dos motores** | 5 lectores · retirado: no |

---

## 5. Primer hallazgo · qué calcula el núcleo que la aplicación NO lee

El núcleo publica **42** cantidades por minuto para esta familia, en tres sitios distintos que no se suman a ciegas: **15** observables derivados (la vista `Derived`), **12** canales de estado escalares y **15** campos de los registros estructurados (la auxiliar, el libro de sangre y lo que cada módulo de enfermedad anota de sí mismo).

| alcance | lee | no lee | de | sólo cuando |
|---|---:|---:|---:|---|
| **la sala del residente** | **0** (la concesión nombra 3) | **42** | 42 | la autoridad viva comprometiera ese minuto — y **hoy la compuerta no se abre** |
| **el laboratorio docente** | 14 | 28 | 42 | las cinco condiciones de proceso de `candidate_lab.decide` se cumplen y la cuenta es docente |

**Las que nadie lee, una por una** (cota superior: la cuenta de lecturas es una cota inferior, porque un nombre construido en tiempo de ejecución no se ve):

* `D`
* `G`
* `L`
* `P`
* `T`
* `W`
* `aux.collapse_burden`
* `aux.lactate_excess_mmol_l`
* `aux.metabolic_acid_burden`
* `aux.oxygen_demand`
* `aux.sympathetic_drive`
* `blood.crystalloid_in_ml`
* `blood.crystalloid_out_ml`
* `blood.outside_hb`
* `blood.outside_v`
* `blood.refill_ml`
* `blood.shed_red_cells`
* `blood.transfused_ml`
* `blood.transfused_red_cells`
* `consciousness_level`
* `delivery_rel`
* `glucose`
* `k`
* `output_rel`
* `pressure_rel`
* `pulse_present`
* `pulse_rate_bpm`
* `rhythm`

**Y las que el laboratorio nombra por su grupo sin nombrarlas a ellas**, que por eso van en las dos listas y no se cuentan como leídas: `blood.crystalloid_in_ml`, `blood.crystalloid_out_ml`, `blood.outside_hb`, `blood.outside_v`, `blood.refill_ml`, `blood.shed_red_cells`, `blood.transfused_ml`, `blood.transfused_red_cells`, `disease.gi_haemorrhage`.

**Lo que el núcleo se niega a calcular para este perfil**, que no es lo mismo que no leerlo: `CoreInvariantError: the acid-base physiology is off in this profile (P2K-2 gains undeclared)`.

## 6. Segundo hallazgo · dónde se sustituye un valor del núcleo por el del heredado

**La definición que se mide**, y no una impresión: una celda es una sustitución **silenciosa** cuando la aplicación enseña, bajo el nombre clínico de una cantidad que el núcleo **sí** calcula para esta familia, el número del motor heredado, **y nada de lo que se ve ni de lo que queda registrado dice de qué motor viene**. Las tres piezas se miden por separado.

| veredicto | campos |
|---|---|
| `EL_NUMERO_ES_DEL_HEREDADO_Y_EL_REGISTRO_NOMBRA_LOS_DOS_MOTORES` | `crt`, `dbp`, `hemoglobin_g_dl`, `hr`, `lactate_mmol_l`, `map`, `mental_status`, `respiratory_rate`, `sbp`, `spo2` |
| `EL_NUMERO_ES_DEL_HEREDADO_Y_NADA_LO_DICE` | `extremities`, `peripheral_perfusion`, `work_of_breathing` |
| `NADA_QUE_SUSTITUIR_EL_NUCLEO_NO_PRODUCE_ESTA_CANTIDAD` | `respiratory_support` |
| `NADA_QUE_SUSTITUIR_EL_NUCLEO_SE_NIEGA_PARA_ESTE_PERFIL` | `bicarbonate_mmol_l`, `pco2_mm_hg`, `ph` |

**Sustituciones silenciosas halladas: 3.** `extremities`, `peripheral_perfusion`, `work_of_breathing`

**Pero lo que lo impide no es la pantalla.** `physiology_view.mark_mode` y `physiology_view.mode` están en `off` por omisión, así que la marca de procedencia no viaja a ninguna pantalla aunque 11 lectores estén enrutados. no es la pantalla: es el REGISTRO. La tabla de comparación certificada nombra la cantidad y la sombra escribe un registro de divergencia con el valor de los dos motores cada vez que no coinciden en un minuto comparado.

**Y el registro sólo cubre los puntos de decisión.** En la corrida medida el núcleo calculó **63** minutos y se compararon **3**: la tabla certificada se aplica en los PUNTOS DE DECISIÓN, no en cada minuto: entre dos decisiones los dos motores corren y su diferencia no queda escrita en ningún registro de divergencia.

**En la configuración por omisión no hay nada que sustituir.** Con el entorno limpio de toda bandera `MRS_`, `runtime_shadow.mode()` vale `off`, la sesión de sombra **no se abre** y el núcleo calcula **0** minutos: el residente ve el motor heredado entero y ninguna afirmación dice otra cosa. Es una afirmación **más fuerte** que «no hay sustitución»: es la ausencia del núcleo.

## 7. Las órdenes, medidas contra el mecanismo

Siete sondas —seis órdenes y la corrida sin ninguna, que es el control— sobre `gi_bleed_57m` y `gi_bleed_72f`, 60 minutos, la orden en el minuto 5, con el adaptador registrado (`gi_haemorrhage/P3-4`, declara mapear `fluid`, `blood`, `oxygen`, `ppi`) y su perfil comprometido. Se compara el estado final con la orden y sin ella.

| orden | ¿llega al mecanismo? | cantidades que mueve |
|---|:-:|---|
| `dos_unidades_de_sangre` | sí | `consciousness_level`, `crt_s`, `dbp`, `hb`, `lactate`, `map`, `monitor_rate_bpm`, `pulse_rate_bpm`, `respiratory_rate`, `sbp` |
| `hemostasia_endoscopica` | **no (hueco de mapeo)** | — |
| `inhibidor_de_bomba_de_protones` | sí | `crt_s`, `dbp`, `hb`, `lactate`, `map`, `monitor_rate_bpm`, `pulse_rate_bpm`, `respiratory_rate`, `sbp` |
| `norepinefrina_a_10_mcg_min` | **no (hueco de mapeo)** | — |
| `oxigeno_al_40_por_ciento` | sí | `lactate`, `monitor_rate_bpm`, `pulse_rate_bpm`, `respiratory_rate`, `spo2` |
| `un_litro_de_cristaloide` | sí | `consciousness_level`, `crt_s`, `dbp`, `hb`, `lactate`, `map`, `monitor_rate_bpm`, `pulse_rate_bpm`, `respiratory_rate`, `sbp` |

**El límite de esta cuenta:** «actúa sobre un mecanismo real» se mide aquí sobre el NÚCLEO. Las dos que no mapea sí actúan sobre el motor heredado, y la norepinefrina además sobre la autoridad viva por su propia concesión, que no pasa por el adaptador.

## 8. Las cifras de avance, sin optimizarlas

| indicador del mandato | cifra | qué cuenta y qué deja fuera |
|---|---|---|
| observables que el núcleo gobierna efectivamente · **sala** | **0 / 17** | medido sobre los motores que el encuentro mostró; en el proceso de la aplicación la compuerta de autoridad no concede y le falta `approved_snapshot`, `authority_flag`, `environment`, `explicit_development_grant` |
| · el mismo indicador **si alguien pusiera las diez banderas de desarrollo** | **3 / 17** hipotético | es el cómputo hipotético «si alguien pusiera las diez banderas». La aplicación no pone ninguna de las cuatro de desarrollo, el encuentro medido no mostró ni un número del núcleo común y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; con esas banderas a la compuerta le falta **ninguna: las diez se cumplen** |
| observables que el núcleo gobierna efectivamente · **laboratorio** | **9 / 17** | un proceso que cumple las cinco condiciones de `candidate_lab.decide` |
| pacientes sostenidos íntegramente por el núcleo | **0** | ninguno: en el mejor de los dos alcances quedan 8 de los 17 campos fuera del núcleo —cuatro etiquetas que no produce, tres celdas del gas que se niega a producir para este perfil y la palabra de la consciencia—, y la sala y el laboratorio no coexisten en un proceso |
| intervenciones que actúan sobre un mecanismo real | **4 de 6** | medido sobre el NÚCLEO; las dos que no mapea sí actúan sobre el motor heredado |
| lectores que consumen un resultado del núcleo por una vista | **0** | `COMMON_VIEW_READERS` está vacío en las tres vistas publicadas |
| mecanismos heredados retirados | **0 de 26** | donde hay autoridad, ésta escribe ENCIMA del refresco del motor y no lo sustituye |
| cantidades del núcleo que nada lee | **28 de 42** | en el alcance más favorable, el del laboratorio docente |

**El denominador se dice:** el denominador es lo que el residente ve, no lo que el núcleo calcula: contar sobre el núcleo daría un porcentaje más alto y mediría otra cosa.

## 9. Las contradicciones entre fuentes, señaladas y NO resueltas

La regla del proyecto es explícita: si dos fuentes se contradicen, se señala la contradicción y se pide decisión, sin elegir en silencio ni crear una tercera versión.

### P12-C1 · si el motor heredado produce una hemoglobina y un lactato para esta familia

* **Fuente A.** `development_trajectory.VARIABLES`: declara `legacy = None` para `lactate` y para `hb`, con el comentario «the key in the engine's observable, or None when the engine does not show it».
* **Fuente B.** `clinical_core.comparison.VARIABLES`: `lactate_mmol_l` y `hb_g_dl` tienen lector heredado y son comparables, y `family_engine::_diagnostic` se los entrega al residente cuando los pide.
* **Medido.** En la corrida de `gi_bleed_57m` la sombra escribió registros de divergencia para `hb_g_dl`, `lactate_mmol_l`, de modo que el valor heredado existe y la comparación lo lee.
* **Consecuencia.** Las dos comprobaciones de dos motores de `development_trajectory` —`check_one_source_for_each_variable` sobre `sbp/dbp/map` y `check_cross_engine_divergence` sobre `hr`, `respiratory_rate`, `spo2`, `crt_s` y `consciousness`— cubren 8 de las 12 variables de esa capa y dejan fuera el lactato y la hemoglobina, que son dos de las tres cantidades del laboratorio que el núcleo sí calcula.
* **La decisión que se pide.** ¿se amplía la tabla de `development_trajectory` a las doce variables que ella misma declara, usando el lector heredado que `clinical_core.comparison` ya tiene, o se declara expresamente que esa capa sólo mide las ocho de la presentación del panel? No se elige aquí.

### P12-C2 · si la correspondencia entre la palabra de la sala y el nivel entero del núcleo está declarada

* **Fuente A.** `candidate_lab.bedside`: «qué palabra corresponde a qué nivel es la decisión docente `C-D4`, que sigue abierta, y el repositorio no la declara»; el laboratorio enseña el nivel y no inventa la palabra.
* **Fuente B.** `clinical_core/` la declara en 3 sitios con la misma correspondencia: clinical_core/acs_reference.py::LEVEL_OF = {'Alert': 0, 'Drowsy': 1, 'Obtunded': 2, 'Unresponsive': 3}; clinical_core/comparison.py::LEVEL_OF = {'Alert': 0, 'Drowsy': 1, 'Obtunded': 2, 'Unresponsive': 3}; clinical_core/legacy_adapter.py::LEVEL_OF = {'Alert': 0, 'Drowsy': 1, 'Obtunded': 2, 'Unresponsive': 3}.
* **Medido.** Las tres tablas son idénticas y la de `comparison` es la que convierte la palabra heredada en nivel para compararla con `consciousness_level` del núcleo, de modo que la comparación certificada YA usa una correspondencia.
* **Consecuencia.** `C-D4` está abierta para la PRESENTACIÓN y cerrada de hecho para la COMPARACIÓN. Las dos afirmaciones conviven sin que ningún documento las ponga juntas.
* **La decisión que se pide.** ¿la correspondencia de `LEVEL_OF` es la respuesta a `C-D4` para la presentación, o es una convención de comparación que no autoriza a escribir la palabra? No se elige aquí.

## 10. Los límites de esta medición

* el censo de lectores recorre los **módulos raíz** de la aplicación sin prefijo `test_`, no los paquetes: `candidate_lab/`, `perfusion_view/` y `physiology_view/` **no entran** en esas cifras (369 módulos recorridos). Es la misma máquina publicada y no se cambió;
* el control de fidelidad del censo cuadra exactamente: el dominio de presión da 115 sitios y 412 lecturas tanto en una pasada como sumando sus tres campos;
* «qué ve el usuario» se mide sobre **un** encuentro por caso, con los laboratorios pedidos de verdad. Un camino de la página que ese encuentro no recorra no aparece;
* lo que el laboratorio lee de los canales se mide **por el nombre de la hoja** en sus fuentes: es una cota inferior de lo leído y, por tanto, una cota superior de lo no leído;
* esta capa **no mide** coherencia clínica, no juzga ninguna trayectoria y no sustituye ninguna revisión docente.

## 11. Lo que esta capa no hace

* no transfiere ninguna autoridad y no abre ninguna concesión.
* no toca ninguna bandera: COMMON_CORE_RUNTIME_AUTHORITY sigue en False.
* no elige ni calibra ningún parámetro y no escribe fisiología.
* no cambia lo que ve el residente y no cablea ninguna pantalla.
* no escribe en ningún almacén, no llama a ninguna IA y no toca la red.
* no edita clinical_core/, el lector, family_engine.py, active_order_context.py, clinical_cases.py, validation/, los baselines, las instantáneas, las concesiones ni ningún registro sellado.
* no resuelve ninguna contradicción clínica: las señala y pide decisión.
* no inicia el piloto.

**Estado:** `PROPOSED_EFFECTIVE_MATRIX_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_SCREEN_CHANGED_NO_PARAMETER_CHOSEN`.
