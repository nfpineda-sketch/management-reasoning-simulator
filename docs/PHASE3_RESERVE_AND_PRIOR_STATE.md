# Enmienda 5 · decisiones 6 y 8 — la reserva de extracción, la demanda metabólica y el estado previo al encuentro

**Estado: candidatos de desarrollo medidos. Ninguna magnitud elegida, ningún modelo adoptado, ninguna etapa aprobada,
ningún corte del núcleo movido.** 41 pruebas de Fase 3, 41 en verde con la vista previa de certificación.
No se editó `clinical_core/`, ni el lector, ni `runtime_shadow*.py`, ni ningún registro sellado.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

Encargo: mandato docente del 2026-12-21, puntos **6** (reserva de extracción y demanda metabólica variables) y **8**
(estado previo al encuentro), más la continuación de la línea **W4** y la verificación transversal en varias familias
y en los **dos** casos de hemorragia digestiva.

Módulos nuevos, todos **fuera** de `clinical_core/`:

| archivo | qué es |
|---|---|
| `test_core_prior_state_reach.py` | la auditoría del estado previo: quién lee cada campo, medido de dos formas |
| `test_core_extraction_reserve.py` | los candidatos de reserva (R0–R3) y de demanda (M0–M2), con sus regiones |
| `test_core_disease_stage.py` | las cuatro etapas de enfermedad, con la regla de no doble contabilidad atada |
| `test_core_cerebral_family_sweep.py` | los mecanismos cerebrales de FD-A5-04, llevados a las ocho familias |
| `test_phase3_prior_state_reach.py` | 20 pruebas: la auditoría y las etapas |
| `test_phase3_extraction_reserve.py` | 21 pruebas: reserva, demanda, barrido cerebral y W4 en el segundo caso |

---

## 0. Cómo se corren estas pruebas, y una cosa que hay que saber antes

La Enmienda 5 está **abierta** y la compuerta de linaje rechaza el núcleo activo (`CANDIDATE`), que es su estado
declarado y no un defecto. Para medir de verdad:

```
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \
    -p test_core_certification_preview test_phase3_prior_state_reach.py test_phase3_extraction_reserve.py
```

**Y un hallazgo de procedimiento que importa:** la vista previa **no** levanta un `skipif` evaluado al importar el
módulo. La vista previa parchea `runtime_shadow_evidence.successor_status` en una *fixture de sesión*, que corre
**después** de la colección; un `pytestmark = pytest.mark.skipif(not core_lineage_ok(), ...)` se evalúa al importar y
ya ha decidido saltar.

Medido: **22 módulos** `test_phase3_*.py` usan ese patrón, y con la vista previa activa dan **279 skipped** (y 15
pruebas sin la marca que sí corren). `test_phase3_cerebral_oxygen.py` solo da **20 skipped** con la vista previa
puesta, que es exactamente lo contrario de lo que la vista previa existe para hacer.

Los dos archivos nuevos ponen el salto en una **fixture autouse**, que se decide tarde: saltan sin la vista previa y
**se ejecutan** con ella (41 passed / 41 skipped según se ponga o no). Repararlo en los otros 22 es trabajo de otra
línea y no se tocó; aquí sólo queda medido y declarado, con una prueba (`test_a2`) que deja constancia de que en este
archivo la medición es real.

---

## 1. Decisión 8, primera mitad: qué mecanismos YA leen los campos previos

Medido de dos formas independientes, porque una sola miente: **estática** (qué funciones de la física del núcleo
nombran el campo, leído del AST de `clinical_core/` en el momento de la prueba) y **dinámica** (qué cantidades se
mueven de verdad al perturbar el campo, sobre las ocho familias comprometidas y minuto a minuto).

### 1.1 Los lectores directos, leídos del núcleo

| campo | funciones de la física que lo nombran (sin contar validación ni lectura por capas) |
|---|---|
| `arrival_delivery_ratio` | `derived.effective_delivery`, `systemic_consciousness.relative_delivery` |
| `metabolic_demand_baseline` | `derived.arrival_state`, `derived.arrival_tone_signal`, `derived.oxygen_demand`, `derived.respiration`, **`integration._oxygen_debt`**, `respiratory_mechanics.breakdown` |
| `arrival_oxygen_debt` | `derived.arrival_debt_drive`, `derived.arrival_state` |
| `arrival_lactate_excess` | `derived.arrival_state`, `derived.lactate_baseline` |
| `preload_fraction` | `derived.arrival_preload` |
| `reference_preload_fraction` | `derived.arrival_volume_deficit` — **y nada más** |

Las tres funciones que nombran los seis campos y **no** son mecanismos (`state.__post_init__`,
`state.declares_arrival_references`, `derived.arrival_layers`) están excluidas por nombre y declaradas como
excluidas: son la validación de dominio y la lectura por capas.

### 1.2 Qué se mueve de verdad, y qué no

| campo | lo que mueve, medido | familias |
|---|---|---|
| **`reference_preload_fraction`** | **NADA. En las ocho.** | 8 / 8 ignorado |
| `arrival_lactate_excess` | **sólo** `lactate` y el exceso aclarable auxiliar | 8 / 8, idéntico |
| `arrival_oxygen_debt` | `D` (es su condición inicial: +40 exactos), impulso simpático, frecuencia cardíaca (+8,3 a +10,0 lpm), lactato. **No** la presión ni la entrega | 8 / 8 |
| `preload_fraction` | presión, gasto, entrega, relleno capilar y nivel de consciencia (PAM hasta ±7,1 mmHg) | **sólo los 2 casos GI**; `pulmonary_embolism` lo declara y **no mueve nada**; las otras cinco no lo declaran |
| `arrival_delivery_ratio` (−10 %) | deuda, carga ácida, simpático, frecuencia, frecuencia respiratoria | 4 de 8 (`acs`, los 2 GI, `pulmonary_embolism`); **absorbido entero** en `asthma`, `pulmonary_edema` y los 2 opioides |
| `metabolic_demand_baseline` (+20 %) | deuda (hasta +24 índice-minutos), acidez, simpático, frecuencias | las mismas 4; en las otras 4 mueve **sólo** el índice de demanda |

Tres cosas de esta tabla que no estaban dichas:

1. **`reference_preload_fraction` está declarado y ningún mecanismo lo lee.** No es un olvido del audit: el propio
   `test_clinical_core_migration_gate.py` ya lo clasifica `DIAGNOSTIC_ONLY`. Aquí queda medido en las ocho familias.
2. **`preload_fraction` entra por la curvatura, no por el arribo.** En el arribo no cambia nada, porque el arribo es
   la normalización (`output_rel` = 1 y la PAM escrita, con llenado 0,20, 0,35 o 0,60). Sólo cuenta cuando V se
   mueve. Por eso es material en las dos hemorragias y silencioso en la embolia, que declara el mismo campo.
3. **Con reserva 2,5, una caída del 10 % de la entrega de llegada es INVISIBLE en cuatro familias.** La extracción la
   absorbe entera: mientras `reserva × entrega ≥ demanda` no hay déficit y no se mueve nada. Es la interacción
   oferta – extracción – compensación que el mandato pide evaluar, medida.

---

## 2. La doble contabilidad, medida: reserva y entrega de llegada son UNA coordenada

### 2.1 Para la deuda: 0,0 exacto en las ocho familias

`effective_oxygen_deficit(demand, delivery, reserve) = max(0, demand − reserve × delivery)` y
`delivery = arrival_delivery_ratio × delivery_rel`, de modo que **sólo el producto** `reserva × arrival_delivery_ratio`
alcanza D. El núcleo lo dice en la ficha del parámetro; aquí se mide: duplicando la reserva y dividiendo la entrega de
llegada, la trayectoria de D es **idéntica, con diferencia máxima 0,0**, en las ocho familias.

| familia | reserva | entrega de llegada | producto | max\|ΔD\| | D final |
|---|---|---|---|---|---|
| `acs` | 2,5 → 5,0 | 0,34 → 0,17 | 0,85 | **0,0** | 49,232 |
| `gi_bleed_57m` | 2,5 → 5,0 | 0,34 → 0,17 | 0,85 | **0,0** | 70,877 |
| `gi_bleed_72f` | 2,5 → 5,0 | 0,34 → 0,17 | 0,85 | **0,0** | 59,810 |
| `pulmonary_embolism` | 2,5 → 5,0 | 0,34 → 0,17 | 0,85 | **0,0** | 53,283 |
| `asthma`, `pulmonary_edema`, `opioid_35m`, `opioid_67f` | 2,5 → 5,0 | 1,0 → 0,5 | 2,5 | **0,0** | 0,0 |

**Declarar «peor entrega de llegada» y «menos reserva» como dos agravantes es declarar el mismo agravante dos veces.**

### 2.2 Y el hallazgo material: el producto es neutro PARA D y para nada más

El mismo `arrival_delivery_ratio` es a la vez el factor del producto **y el índice de entrega** que todas las demás
lecturas usan. Re-anclarlo dividiéndolo por la reserva deja D intacta y vuelve **imposible** la extracción que ese
índice implica.

El perfil con el que las ocho familias corren de verdad (el candidato ácido-base) tiene `oxygen_extraction_reserve`
**2,5** y `arrival_delivery_ratio` **0,34** — la re-ancla de `acid_base.py:617`, `case_values["arrival_delivery_ratio"]
/= RESERVE`. Con la aritmética del propio núcleo (`derived.oxygen_balance(...).required_extraction`) y una diferencia
arterio-venosa basal de 25 puntos:

| familia | minuto | índice de entrega | extracción requerida | puntos de saturación | SvO₂ implícita | ¿posible? |
|---|---|---|---|---|---|---|
| `acs`, `gi_bleed_57m`, `gi_bleed_72f`, `pulmonary_embolism` | 0 | 0,3400 | **2,941 ×** | **73,53** | 22,5–23,5 % | aritméticamente sí, **clínicamente inverosímil** en 2 de 3 testigos |
| `gi_bleed_57m` | 60 | 0,2287 | **4,373 ×** | **109,32** | **−12,32 %** | **NO** |
| `pulmonary_embolism` | 60 | 0,2878 | 3,475 × | 86,87 | **−2,62 %** | **NO** |
| `gi_bleed_72f` | 60 | 0,2663 | 3,756 × | 93,89 | 2,11 % | aritméticamente sí |
| `asthma`, `pulmonary_edema`, `opioid_35m`, `opioid_67f` | 0 y 60 | 1,0 | 1,000 × | 25,0 | 55–64 % | sí |

Con el perfil GI-común del mismo caso (reserva **1,0**, entrega de llegada **0,85**) la misma trayectoria pide 29,4
puntos al arribo y 44,5 al minuto 120: plausible.

**El mismo caso, dos perfiles certificados, dos significados del índice de entrega.** Una reserva **no** se sube
dividiendo la entrega de llegada: el producto se conserva, el paciente no.

Dónde está el límite de saturación venosa compatible con la vida es una **decisión clínica**, así que va como región
con testigos (20 / 30 / 40 puntos) y **ninguno elegido** (`CHOSEN_VIABLE_VENOUS_WITNESS is None`); la auditoría la usa
para marcar «inverosímil», nunca para fallar.

### 2.3 El mapa de coordenadas, y las prohibiciones que de él salen

`DEFICIT_COORDINATE` dice, para cada déficit, qué coordenada lo lleva y qué **no** se debe declarar además:

| déficit | coordenada | lo que NO se declara además |
|---|---|---|
| déficit de oferta de oxígeno | `arrival_delivery_ratio × oxygen_extraction_reserve` (**el producto**) | los dos factores como dos agravantes |
| consecuencia acumulada | `arrival_oxygen_debt` | una «carga acumulada» aparte: la deuda de llegada YA es el valor inicial de D y YA mueve el simpático y la frecuencia |
| déficit de volumen | `preload_fraction` | bajar además la entrega de llegada «porque está hipovolémico»: reaparece sola en cuanto V se mueve |
| lactato ya presente | `arrival_lactate_excess` | leerlo como daño: **descompone** el lactato escrito, no lo agrava |
| nivel de demanda metabólica | `metabolic_demand_baseline` | representar demanda alta subiendo la deuda de llegada |
| estado neurológico manifiesto | `consciousness_level` del arribo | una «carga de consciencia previa» en la memoria F |

`no_double_counting(...)` falla cerrado ante un déficit que el mapa no conoce y ante dos déficits que reclaman la
misma coordenada.

---

## 3. Decisión 6: los candidatos de reserva y de demanda

### 3.1 Lo primero: la reserva **ya no es 1,0 en todas partes**

El informe anterior la midió en 1,0 sobre el perfil GI-común. El perfil ácido-base con el que las ocho familias corren
la tiene en **2,5**. Las dos cosas son ciertas a la vez porque sólo el producto llega a D, y por eso la decisión 6 se
reformula así: **una reserva variable sólo aporta algo donde el producto NO lo explica** — es decir, cuando cambia
**dentro** del encuentro, o cuando depende de un estado que la entrega de llegada no conoce.

### 3.2 La reserva, anclada a dos cocientes de extracción y no a un número suelto

`R = ER_crit / ER_normal`. Dos regiones, ninguna elegida:

| región | LOW | CENTER_REFERENCE | HIGH | clase |
|---|---|---|---|---|
| cociente de extracción normal en reposo | 0,22 | **0,25** | 0,28 | evidencia publicada |
| cociente de extracción crítico | 0,50 | **0,60** | 0,70 | evidencia publicada (rango ancho) |

De ahí: reserva central **2,400** y región \[1,786; 3,182\]. El **2,5 que el perfil vivo ya tiene** cae dentro
(0,70 / 0,28), y la esquina mínima sigue por encima de 1.

### 3.3 Los cuatro modelos de reserva, cada uno sobre una coordenada que el núcleo YA tiene

| modelo | lee | medido al minuto 60 | clase de evidencia |
|---|---|---|---|
| **R0** `CONSTANT_NEUTRAL` | nada | = la reserva del perfil, en las 8 | la omisión |
| **R1** `DISTRIBUTIVE_LOSS` | `aux.vasodilatory_burden` | **= la base en las 8: el mecanismo no tiene entrada** | inferencia fisiológica (dirección sostenida, magnitud no identificada) |
| **R2** `DIFFUSION_FLOOR` | la ODC del núcleo y la PO₂ capilar crítica del candidato cerebral | 2,401 (`opioid_35m`), 2,477 (`opioid_67f`), 2,395 (`pulmonary_edema`), 2,482 (`pulmonary_embolism`); **sin efecto** en GI, ACS y asma | inferencia fisiológica |
| **R3** `DEBT_EXHAUSTION` | `state.D` | 2,151 (`acs`), 2,099 / 2,125 (GI), 2,140 (`pulmonary_embolism`); sin efecto donde no hay deuda | **decisión de modelado** (la forma exponencial y τ no son una medición) |

**R1 existe y ninguna familia puede ejercitarlo**: `vasodilatory_burden` vale 0 en las ocho. Con una carga declarada sí
muerde y en el sentido que la evidencia sostiene (2,4 → 2,12 / 1,77 / 1,42 según el testigo). Tener el mecanismo no es
tener la fisiología, y rellenar el hueco bajando otro número sería inventarlo.

**R2 es monótono y no es un mapa de SpO₂ a categoría**: con la PO₂ capilar crítica de 20 mmHg, que la ODC del núcleo
pone en saturación 31,98 %, la reserva alcanzable es 2,400 hasta SpO₂ 80 y baja a 2,255 (73,3), 2,032 (65), 1,442 (50)
y **1,000** (40). Es la interacción con el candidato cerebral: la misma reserva **no es la misma** en un desaturado.

Las tres composiciones (`WORST_OF_ALL`, `PRODUCT_OF_LOSSES`, `SINGLE_MODEL`) están declaradas y **ninguna elegida**:
una reserva es una **capacidad**, y dos limitaciones de la misma capacidad no se acumulan multiplicando sin decirlo.

### 3.4 Los tres modelos de demanda

| modelo | lee | factor medido al minuto 60 | clase |
|---|---|---|---|
| **M0** `BASELINE_ONLY` | nada | 1,0 (la omisión) | lo de hoy |
| **M1** `WORK_OF_BREATHING` | la frecuencia respiratoria derivada contra la intrínseca | 1,106 (`acs`), 1,108 (`pulmonary_embolism`), 1,032 / 1,029 (GI), 1,018 (`pulmonary_edema`), **1,000** (asma y opioides) | evidencia publicada en dirección y orden de magnitud |
| **M2** `SYMPATHETIC_WORK` | `aux.sympathetic_drive` | 1,121 (`pulmonary_embolism`), 1,090 (`acs`), 1,076 / 1,060 (GI), 1,019 / 1,016 (opioides), 1,003 (`pulmonary_edema`), 1,000 (asma) | inferencia fisiológica |

**La fiebre no se representa**: ≈ 10–13 % de VO₂ por grado, y el núcleo **no tiene temperatura**. `fever_factor()`
falla cerrado y no se sustituye por otro campo.

### 3.5 El lazo de realimentación, medido y no supuesto

M1 y M2 leen cantidades que el déficit produce, así que cierran un lazo: demanda ↑ → déficit ↑ → (acidez o simpático) ↑
→ demanda ↑. Medido como punto fijo sobre el mismo estado, en las ocho familias y los dos modelos: **converge siempre**
y **nunca llega al techo** de 2,0.

| peor caso | amplificación sobre la basal | razón de paso |
|---|---|---|
| `pulmonary_embolism` · M2 | **1,1762** | 0,12 |
| `pulmonary_embolism` · M1 | 1,1275 | 0,048 |
| `acs` · M2 | 1,1360 | 0,167 |
| `gi_bleed_57m` · M1 | 1,0604 | 0,069 |

**Y una diferencia entre familias que hay que decir:** `acute_deficit_to_sympathetic_gain` vale 1,0 en seis familias y
**0,0 en las dos de hemorragia**, que mueven el simpático por `sympathetic_per_pressure_deficit`. El lazo
demanda → déficit → simpático → demanda **existe en seis familias y en GI pasa por la presión**: no es el mismo lazo, y
el resultado de una familia no se traslada a otra.

### 3.6 La limitación material de M1

La frecuencia respiratoria **derivada** no es la escrita: el asma llega con 30 y el núcleo deriva **16,0** al minuto
60; el edema llega con 38 y deriva **17,4**. La frecuencia del candidato ácido-base responde sólo a la carga ácida, que
en esas dos familias es ~0. Resultado: **M1 lee «sin exceso» justo en las dos familias donde el trabajo respiratorio
pesa más.** Y en los dos casos de hemorragia el problema es el otro: no declaran `intrinsic_respiratory_rate`, así que
M1 cae a la frecuencia escrita del arribo (26 y 24) y sólo ve lo que la supera.

### 3.7 El agotamiento, que el mandato nombra por su nombre

Una reserva que se gasta **dentro** del encuentro sí cambia lo que D integra, porque el producto deja de ser constante.
Reintegrando D con la aritmética del propio núcleo (`effective_oxygen_deficit`, `debt_per_delivery_deficit`,
`debt_clearance_tau_min`, la lectura al principio del minuto y la retirada del repago de `_no_repayment_across`), y
comprobando primero que con la reserva constante **reproduce la D del núcleo exactamente (0,0)**:

| testigo de τ | reserva al empezar | reserva al acabar | deuda extra en 120 min |
|---|---|---|---|
| LOW (240 índice-minutos) | 1,849 | 1,639 | **+18,16** |
| CENTER_REFERENCE (120) | 1,515 | 1,268 | **+28,52** |
| HIGH (60) | 1,189 | 1,044 | **+36,97** |

sobre una D constante de **170,877**, en los **dos** casos de hemorragia en la etapa E2.

**Resultado negativo, dicho:** el agotamiento **no adelanta** el minuto en que la compensación deja de alcanzar en la
hemorragia (0 minutos de adelanto): estos pacientes ya están en déficit desde el minuto 0 o el 1, y la constante de
agotamiento llega tarde a esa frontera. Lo que el agotamiento cambia es **cuánta** deuda se acumula, no **cuándo**
empieza.

**Límite declarado:** la reintegración es **abierta**. Los estados se calcularon con la reserva constante, así que el
simpático, el tono y la presión no responden a la deuda recalculada. Es una cota de primer orden, no una simulación
cerrada.

---

## 4. Decisión 8, segunda mitad: pacientes que empiezan en distintas etapas

Cuatro etapas, **ninguna elegida** (`CHOSEN_STAGE is None`). Cada una declara cada déficit en **una** coordenada y pasa
`no_double_counting`. El campo de oferta es **el producto**, y la parte gastada de la reserva **reparte** el producto
entre sus dos factores sin cambiarlo.

| etapa | producto de oferta | reserva gastada | reserva efectiva | entrega de llegada | deuda de llegada | llenado | lactato aclarable |
|---|---|---|---|---|---|---|---|
| **E0** `AS_AUTHORED` | — (lo del caso) | 0 % | 2,5 (del caso) | 0,34 | 20 | 0,35 / 0,45 | del caso |
| **E1** `EARLY_COMPENSATED` | 1,00 | 0 % | 2,400 | 0,4167 | **0** | 0,55 | 25 % |
| **E2** `COMPENSATING` | 0,85 | 0 % | 2,400 | 0,3542 | **120** | 0,35 | 60 % |
| **E3** `RESERVE_SPENT` | **0,85** | **75 %** | **1,350** | **0,6296** | **300** | 0,30 | 75 % |

Consecuencias medidas (120 minutos, los dos casos):

| etapa | D al arribo | D al final | lactato al final (57m) | PAM al final (57m) |
|---|---|---|---|---|
| E1 | 0 | 17,37 | 4,01 | 47,0 |
| E0 | 20 | 70,88 / 59,81 | 4,11 | 23,8 |
| E2 | 120 | 170,88 | 8,81 | 23,8 |
| E3 | 300 | 359,18 | 16,14 | 13,2 |

### 4.1 La medición que sostiene la regla: gastar la reserva sola no cambia NADA de lo que D integra

Aislado —producto, deuda, llenado y lactato fijos, y **sólo** la parte gastada movida—, en los dos casos y en las tres
etapas:

| | reserva intacta | reserva gastada 75 % |
|---|---|---|
| reserva | 2,400 | **1,350** |
| entrega de llegada | 0,3542 | **0,6296** |
| entrega crítica | 0,4167 | **0,7407** |
| **max\|ΔD\|** | **0,0** | **0,0** |
| D final (E2) | 170,876668 | 170,876668 |

**Un «estado previo con la reserva gastada» no es un paciente distinto para la dinámica del núcleo de hoy.** Lo único
que mueve es la **frontera de compensación**, que es una lectura. Declararlo además como peor oferta sería contar el
mismo déficit dos veces, y por eso el campo de la etapa es el producto.

### 4.2 Un hallazgo que la etapa destapa: la entrega relativa al arribo **borra al paciente**

`delivery_rel` es un cociente contra el arribo, así que la hemoglobina y la saturación **se cancelan**:

| | `gi_bleed_57m` | `gi_bleed_72f` | max\|Δ entrega\| |
|---|---|---|---|
| hemoglobina de llegada | 6,7 | 6,4 | — |
| SpO₂ de llegada | 97 | 96 | — |
| llenado escrito (E0) | 0,35 | 0,45 | **0,2141** |
| mismo llenado (E2) | 0,35 | 0,35 | **0,0 — idénticos** |

**Lo único del estado previo que separa las trayectorias de entrega de los dos pacientes es `preload_fraction`.** Su
hemoglobina y su saturación no alcanzan esa coordenada. Es la misma normalización que FD-A5-04 encontró, medida ahora
sobre el **segundo** caso, que su §13 declaró no recorrido.

### 4.3 Las etapas en las OCHO familias, y la limitación de su escala

`across_families(...)` aplica a cada familia **sólo** lo que su caso puede llevar: el producto de oferta y la deuda de
llegada siempre, el lactato aclarable como fracción del escrito, y el llenado **únicamente** donde el caso lo declara.
Las cinco familias que no declaran `preload_fraction` (`acs`, `asthma`, `pulmonary_edema` y los dos opioides) **no lo
reciben**: la etapa no lo inventa y lo dice.

Lactato al final de las dos horas, por familia y etapa:

| familia | E0 | E2 | E3 |
|---|---|---|---|
| `gi_bleed_57m` | 4,11 | 8,81 | **16,14** |
| `gi_bleed_72f` | 3,55 | 8,19 | **15,62** |
| `pulmonary_embolism` | 3,08 | 5,53 | 8,43 |
| `acs` | 2,42 | 4,44 | 7,50 |
| `pulmonary_edema` | 1,66 | 4,18 | 7,27 |
| `asthma` | 1,59 | 4,04 | 7,15 |
| `opioid_35m` | 1,97 | 3,43 | 5,37 |
| `opioid_67f` | 1,73 | 3,13 | 5,09 |

**Limitación medida, que hay que leer con la tabla:** el producto de oferta de las cuatro etapas está en la escala de la
hemorragia, cuyo producto escrito es 0,85. Cuatro familias —asma, edema y los dos opioides— llegan con producto **2,5**
y deuda final **0**, así que incluso E1, la etapa «temprana», les baja la oferta a 1,0 y les produce un déficit que su
caso escrito no tiene. **Eso no es un paciente temprano: es otro paciente.** La tabla sirve para ver que las etapas
separan a las ocho en la coordenada de deuda, no para decir que E1 es «temprano» en todas. Una escala de oferta **por
familia** es una decisión clínica y no está tomada.

### 4.4 El núcleo impide que una etapa de desarrollo se disfrace de dato del caso

`state.DECLARED_SOURCES` admite tres fuentes y ninguna dice «etapa». Una etapa declara sus campos como
`synthetic_probe`, que es la etiqueta honesta; el intento de usar `disease_stage_witness` lo rechaza el propio núcleo.

---

## 5. Transversal: los mecanismos cerebrales de FD-A5-04 en las OCHO familias

FD-A5-04 se midió sobre dos pacientes (el arribo neutro y `gi_bleed_57m`) y su §13 lo dice. Llevado al perfil con el
que las ocho familias corren de verdad, al minuto 60:

### 5.1 La variante de extremo capilar **NO generaliza**

| familia | extremo capilar · `WORST_OF_BOTH` | nivel observable | convectiva sola | extracción pedida (pt) | SvO₂ implícita |
|---|---|---|---|---|---|
| `acs` | **1,000** | **3** | 0,000 | 82,76 | 11,24 % |
| `gi_bleed_57m` | **1,000** | **3** | 0,070 | **109,32** | **−12,32 %** |
| `gi_bleed_72f` | **1,000** | **3** | 0,000 | 93,89 | 2,11 % |
| `pulmonary_embolism` | **1,000** | **3** | 0,000 | 86,87 | **−2,62 %** |
| `pulmonary_edema` | 0,062 | 0 | 0,000 | 25,42 | 54,25 % |
| `asthma`, `opioid_35m`, `opioid_67f` | 0,000 | 0 | 0,000 | 25,00 | 55–64 % |

**Cuatro familias con pacientes alerta leerían categoría 3 (coma).** La causa está medida en la §2.2 y **no es la
variante**: el re-anclaje vuelve imposible la extracción que el índice de entrega implica, y la variante lee
exactamente esa extracción. Sobre el perfil GI-común, donde el índice significa lo que dice significar, la misma
variante se comportaba bien.

**Consecuencia para la decisión 3 del mandato (cuál variante difusiva):** la variante de extremo capilar **no se puede
evaluar** hasta que el índice de entrega tenga un solo significado. Eso es la decisión 6 y la decisión 8 a la vez, no
una decisión sobre la variante.

### 5.1b Y en su propio perfil, la rampa difusiva pide una extracción que la RESERVA del núcleo prohíbe

La convergencia entre la decisión 3 (qué variante difusiva) y la decisión 6 (la reserva). El techo que el propio
núcleo declara es `extracción normal × reserva`; con la reserva neutra de **1,0** —la del perfil GI-común, que es donde
FD-A5-04 midió la variante— la extracción máxima **es** la normal, 25,0 puntos. Sobre la trayectoria real (rescate
tardío al minuto 120):

| minuto | extracción implícita (pt) | techo declarado (pt) | por encima |
|---|---|---|---|
| 0 | **29,41** | 25,0 | **+4,41** |
| 60 | 35,75 (57m) | 25,0 | +10,75 |
| 120 | **44,52** (57m) / **38,11** (72f) | 25,0 | **+19,52 / +13,11** |
| 180 (tras el rescate) | 17,94 (57m) | 25,0 | — |

Pasa el techo **ya en el minuto 0**, y vuelve por debajo tras el rescate: la lectura no está rota, está midiendo otra
cosa. Concretamente, está representando la **capacidad compensatoria** que la capa L4 ya representa y que la reserva
neutra de 1 declara inexistente.

**Componer la rampa difusiva de extremo capilar y la reserva de extracción sin decidir cuál manda contaría la
compensación dos veces.** Es la misma clase de error que la §2: dos coordenadas para un solo mecanismo. Y los dos casos
GI tampoco dan lo mismo aquí (44,52 contra 38,11), porque sobre este perfil conservan sus llenados escritos.

### 5.2 La variante arterial tiene el defecto contrario, y los dos casos GI no se parecen

| familia | arterial · `WORST_OF_BOTH` | nivel |
|---|---|---|
| `pulmonary_edema` | 0,4575 | **1** |
| `opioid_35m` | 0,4485 | **1** |
| `opioid_67f` | 0,3227 | **1** |
| `pulmonary_embolism` | 0,3136 | **1** |
| `asthma` | 0,0986 | 0 |
| **`gi_bleed_57m`** | **0,0700** | 0 |
| **`gi_bleed_72f`** | **0,0000** | 0 |
| `acs` | 0,0000 | 0 |

Carga al opioide y al edema y **no ve a la hemorragia**, que es su defecto conocido. Y los dos casos GI **no dan lo
mismo**: 0,070 en el varón y 0,000 en la mujer, porque su saturación no cae. La regla de hoy, `CONVECTIVE_ONLY`, no
sube de categoría en ninguna de las ocho.

---

## 6. W4: la línea de llenado, tono, gasto, presión y distribución, en el SEGUNDO caso

W4 cerró sobre `gi_bleed_57m`. Recorrido `gi_bleed_72f` con lo ya certificado y **sin ajustar ningún parámetro**:

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| pérdida **relativa** (vacío / medio / lleno) | 30,92 / 27,14 / **23,36** | 28,40 / 24,62 / **22,28** |
| ¿la lectura relativa reordena? | **sí** | **sí** |
| pérdida **absoluta** (vacío / medio / lleno) | 14,27 / 16,67 / 15,77 | 16,48 / 16,23 / 15,58 |
| ¿«el tanque vacío pierde menos» en absoluto? | **sí** | **NO** |
| costo de deuda del núcleo (vacío / medio / lleno) | 11,31 / 14,91 / 16,35 | 14,11 / 15,98 / 16,91 |
| ¿la deuda del núcleo está invertida? | sí | sí |
| ¿el cortocircuito por llenado solo reordena? | **no** | **no** |

**La conclusión de W4 aguanta en los dos casos; una de sus dos premisas es de uno solo.** «La lectura absoluta dice que
el tanque vacío pierde menos» es cierta en el varón y **falsa** en la mujer, donde la pérdida absoluta ya está
ordenada. No se ajustó nada para corregirlo: se mide y se dice.

### 6.1 Lo que la demanda variable aporta a W4

La línea de W4 pide entrega **y demanda** tisular, y con la demanda fija la privación regional se mide contra 1. Con M2
al testigo central, la privación regional integrada del curso con vasopresor sube:

| caso | demanda fija | demanda variable (M2) | razón |
|---|---|---|---|
| `gi_bleed_57m` | 74,91 | 96,92 | **1,294** |
| `gi_bleed_72f` | 63,26 | 75,74 | **1,197** |

Es la conexión entre la decisión 6 y W4, medida. Y es un aumento del orden del factor de demanda, no un salto: **la
demanda no sustituye a la distribución**, la completa. Los dos casos tampoco dan lo mismo aquí.

---

## 7. Lo que esto NO hace

Ninguna magnitud elegida ni calibrada: `CHOSEN_RESERVE_MODEL`, `CHOSEN_DEMAND_MODEL`, `CHOSEN_COMPOSITION`,
`CHOSEN_WITNESS`, `CHOSEN_STAGE`, `CHOSEN_VARIANT`, `CHOSEN_RULE` y `CHOSEN_VIABLE_VENOUS_WITNESS` son todos `None`.
Ningún corte del núcleo movido. Ninguna autoridad ampliada. No se editó `clinical_core/`, ni el lector, ni
`runtime_shadow*.py`, ni nada bajo `docs/revision/`, ni `test_core_cerebral_oxygen.py`, ni
`test_phase3_cerebral_oxygen.py`. La omisión de los dos candidatos es exactamente la de hoy, y una prueba comprueba que
las ocho familias dan trayectorias idénticas con el candidato importado y ejercitado. Nada de esto escribe el
`consciousness_level` de nadie, ni la deuda de nadie, ni aparece en ninguna pantalla. Sin validación clínica y sin
despliegue a residentes.

**Regiones nuevas declaradas, todas con testigos y ninguna elegida:** cociente de extracción normal (0,22 / 0,25 /
0,28), cociente de extracción crítico (0,50 / 0,60 / 0,70), pérdida distributiva de la reserva (0,20 / 0,45 / 0,70),
constante de agotamiento en índice-minutos (240 / 120 / 60), coeficiente de trabajo respiratorio (0,10 / 0,20 / 0,30),
coeficiente de trabajo simpático (0,05 / 0,12 / 0,20), saturación venosa viable (20 / 30 / 40 puntos) y las cuatro
etapas de enfermedad.

---

## 8. Lo que queda para validación clínica

Agrupado, porque son decisiones y no parámetros:

**Bloque A — el significado del índice de entrega (bloquea casi todo lo demás).**
1. El re-anclaje `arrival_delivery_ratio /= reserve` conserva D y vuelve imposible la extracción implícita. ¿Cuál de
   las dos lecturas es la fisiológica, y qué se hace con la otra?
2. ¿Dónde está la saturación venosa mínima compatible con un paciente despierto (20 / 30 / 40 puntos)? De ella depende
   si los arribos de cuatro familias son representables.
3. Mientras eso no se resuelva, la **variante difusiva de extremo capilar no es evaluable**.
4. Y, aparte del re-anclaje: la rampa difusiva de extremo capilar y la reserva de extracción representan **la misma
   compensación** (§5.1b). ¿Cuál de las dos manda, o se compone cómo? Sin esa decisión, declarar las dos es contar la
   compensación dos veces.

**Bloque B — la reserva de extracción.**
5. ¿Los dos cocientes de extracción (normal 0,25 y crítico 0,60) son los que el simulador adopta, y con qué anchura?
6. ¿Entra R1 (pérdida distributiva), sabiendo que **ninguna familia declara carga vasodilatadora** y que habría que
   declararla en alguna para que el mecanismo tenga entrada?
7. ¿Entra R3 (agotamiento), sabiendo que su forma es una **decisión de modelado** y que en la hemorragia no adelanta la
   frontera, sólo profundiza la deuda (+18 a +37 índice-minutos en dos horas)?
8. ¿Cómo se componen varias limitaciones de la misma capacidad (`WORST_OF_ALL` / `PRODUCT_OF_LOSSES`)?

**Bloque C — la demanda metabólica.**
9. ¿Entra M1 (trabajo respiratorio), sabiendo que la frecuencia **derivada** vuelve a la intrínseca en asma y edema, y
   que los dos casos GI no declaran frecuencia intrínseca?
10. ¿Entra M2 (trabajo simpático), sabiendo que en GI el impulso simpático **no** responde al déficit de oxígeno sino a
   la presión, de modo que el lazo no es el mismo que en las otras seis familias?
11. ¿Se le da temperatura al núcleo, o la fiebre sigue sin representarse?

**Bloque D — el estado previo al encuentro.**
12. ¿`reference_preload_fraction` debe llegar a algún mecanismo, o se queda como campo diagnóstico declarado?
13. ¿Las cuatro etapas son las etapas, y con qué deuda de llegada cada una? Hoy son testigos (0 / 20 / 120 / 300
    índice-minutos) y ninguna está elegida. ¿Y la escala de oferta es por familia o común (§4.3)?
14. ¿Qué se hace con el hecho de que los dos pacientes de hemorragia sólo se distingan por `preload_fraction` en la
    coordenada de entrega? Es la misma decisión 1 de FD-A5-04 (arribo contra basal), medida en el segundo caso.

---

## 9. Lo que NO se midió

- **Una escala de oferta por familia** (§4.3): las etapas corren en las ocho familias, pero su producto de oferta está
  en la escala de la hemorragia, y en las cuatro familias que llegan con producto 2,5 incluso E1 les baja la oferta.
  Medido y declarado, no resuelto.
- **El lazo cerrado del agotamiento**: la reintegración de D es abierta (§3.7).
- **R2 sobre trayectorias de desaturación reales**: la monotonía de la reserva difusiva se midió sobre la sonda de
  saturación del modelo, no recorriendo una familia que desature progresivamente.
- **La PIC, la autorregulación individual y el desplazamiento del límite en el hipertenso crónico**: ninguna familia
  declara hipertensión crónica; sigue igual que en FD-A5-04.
- **La hipercapnia sobre el flujo cerebral**: existe como señal en P2L-2 y aquí no se tocó.
- **Las 17 pruebas de linaje y evidencia histórica de la Enmienda 5**: son de otra línea y no se tocaron. Este trabajo
  no añade ni quita nada a esa certificación, porque no edita `clinical_core/` ni ningún registro sellado.
- **El patrón de `skipif` de los nueve módulos de la Fase 3** (§0): medido y declarado, no reparado.
