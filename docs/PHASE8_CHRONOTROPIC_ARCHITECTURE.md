# Fase 8 · la arquitectura cronotrópica: ocho cantidades separadas, sin una sola magnitud nueva

**Estado: implementada y verificada experimentalmente en una capa de sólo desarrollo. NO es una Enmienda 8 del
linaje: `clinical_core/` no se tocó.** No valida fisiología, no elige parámetros, no amplía ninguna autoridad y no
cambia lo que ve el residente.

**Autorización:** punto 3 del mandato del 2026-12-29 — «Separa el estado fisiológico previo al encuentro, la
frecuencia intrínseca, la frecuencia observada, la compensación simpática, la reserva cronotrópica, el ritmo, la
conducción y la frecuencia de escape. Reutiliza los mecanismos comunes existentes. **No inventes valores basales
simplemente porque el caso sólo declara una frecuencia observada.** Desarrolla variantes experimentales, pruebas de
invariancia, análisis de sensibilidad y el itinerario de integración. **No alteres el candidato que se está
certificando.**»

**Rama:** `phase-8-chronotropic-architecture`. **Código:** `phase8_chronotropic/` (paquete de sólo desarrollo,
declarado en `test_shadow_core_isolation.DEVELOPMENT_ONLY_PACKAGES`). **Arneses:**
`test_phase8_chronotropic_architecture_analysis.py` (mide) y `test_phase8_chronotropic_architecture.py` (fija).

## 1. La premisa corregida: el canal existe, falta la entrada

`docs/PHASE7_ARRIVAL_HEART_RATE.md` concluyó que la compensación simpática «no tiene campo». La corrección de esa
misma noche (FD-RATE3-02, `docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` §2) lo midió y es **falso**: el impulso es
estado (`aux.sympathetic_drive`), llega a la frecuencia y varía entre pacientes.

Esta etapa parte de ahí. **De las ocho cantidades del punto 3, seis ya tienen sitio en el núcleo**, así que no se
construye una arquitectura paralela: se **cierra lo que falta y se conectan las entradas**.

| cantidad | dónde vive hoy | qué falta |
|---|---|---|
| estado previo al encuentro | `state.ARRIVAL_LAYERS['physiological_reference']` + `arrival_oxygen_debt` | que un caso declare algo: **0 de 8 campos** declarados en los pacientes medidos |
| frecuencia intrínseca | `Anchors.intrinsic_sinus_rate`, respaldo `derived.intrinsic_sinus_rate` | que el respaldo **diga** que no es un basal |
| frecuencia observada | `Anchors.hr` | nada: está declarada en todos |
| compensación simpática | `aux.sympathetic_drive` → `sympathetic_increment` → el pulso (`derived.py` ~2045) | su **entrada de llegada** |
| reserva cronotrópica | `Anchors.chronotropic_reserve_bpm` (Enmienda 4) | que un caso la declare: **ninguno** |
| ritmo | `state.RhythmState.code` | nada |
| conducción | `clinical_core/conduction.py` (Enmienda 6) | su propio itinerario, ya medido |
| frecuencia de escape | `RhythmState.rate_bpm`, referencia `collapse_architecture.AVB` | nada |

## 2. El defecto que esta etapa nombra: tres cantidades presentadas como una

1. **la parte informada** — `heart_rate_decomposition['arrival_sympathetic_bpm']`, una **resta** contra el basal con
   respaldo. Cuando el basal se lee de la observada vale `0.0`, que **no es una medición de la fisiología** sino la
   consecuencia aritmética del respaldo;
2. **el impulso fisiológico** — `aux.sympathetic_drive`, que sale de las entradas del estado;
3. **el incremento que llega a la frecuencia** — `sympathetic_increment`, topado por la reserva: la **única** de las
   tres que mueve el pulso.

Medido sobre los siete pacientes, (1) y (3) **discrepan en seis de los siete**, hasta **52,0 /min**:

| paciente | parte informada | impulso | incremento al pulso | discrepancia |
|---|---:|---:|---:|---:|
| `asthma_49m` | 52,0 | **0,0000** | 0,000 | **−52,000** |
| `pulmonary_embolism_61m` | 52,0 | 0,6315 | 15,643 | −36,357 |
| `acs_70f_left_main` | 32,0 | 0,1259 | 3,147 | −28,853 |
| `acs_54m_inferior` | 0,0 | 0,1556 | 3,887 | +3,887 |
| `opioid_35m` | 0,0 | 0,1333 | 3,332 | +3,332 |
| `bradycardia_avb3_78f` | 0,0 | — (escape) | — | −2,000 |
| `gi_bleed_57m` | 0,0 | 0,0000 | 0,000 | 0,000 |

El núcleo informa esa diferencia como `mismatch_bpm` y **no la absorbe con un residuo**, que es lo correcto. Lo que
esta capa añade es que las tres dejen de llamarse igual.

**El caso que «coincide» es el que peor está:** `gi_bleed_57m` da cero en las tres porque su basal **es** la
observada. Y en el bloqueo AV completo la resta de 2 /min **no es compensación**: ahí manda la conducción, y
llamarla compensación es un error de categoría.

## 3. La procedencia del basal, medida: ningún caso lo declara

| clase | casos | basal |
|---|---|---|
| sonda sintética en el punto medio de la banda | `acs_70f_left_main`, `asthma_49m`, `pulmonary_embolism_61m` | 80,0 |
| sonda sintética **topada por la observada** | `acs_54m_inferior` (58), `opioid_35m` (68) | = observada |
| sin intrínseca: el respaldo lee la observada | `gi_bleed_57m` (124), `bradycardia_avb3_78f` (32) | = observada |

**Ninguno de los siete declara su basal como caso.** Los cinco valores que aparecen tienen procedencia
`synthetic_probe`, y la banda de la familia (`gi_reference.intrinsic_hr_band`) topa en `min(medio, hr)`: en una
llegada bradicárdica el tope **muerde siempre** y el basal **colapsa sobre la observada** — el mismo defecto del
punto 3, entrando por otra puerta. Comprobado también en `bradycardia_ccb_68m`: el testigo alto (100) queda en 38,0.

## 4. La solución: el valor se ejecuta, el estado se declara

`phase8_chronotropic/architecture.py`. La regla `baseline_rule` entra **`None`** (igual que `conduction_block_rule`):
sin regla **no hay lector** y el núcleo lee lo que lee hoy. Con la regla declarada:

* un **basal declarado** es un basal;
* **la conducción manda** cuando hay un bloqueo declarado, y el basal es el escape del propio paciente — leído de la
  Enmienda 6, no reimplementado;
* **no declarado es no declarado**: ni normal, ni patológico, ni igual a la observada.

Y un caso que sólo declara la observada **sigue corriendo**, con el mismo número, bajo un respaldo **con nombre**
(`OBSERVED_READ_AS_BASELINE_EXECUTION_FALLBACK`) y con `is_a_baseline_claim: False`. **Lo que cambia no es la cifra:
es lo que el modelo afirma de ella.** Es el mismo patrón que la frecuencia respiratoria ya usa
(`derived.intrinsic_respiratory_rate`), con la declaración separada del valor.

**Ninguna magnitud nueva.** Una prueba de AST lo comprueba sobre la fuente: el único nombre numérico de todo el
paquete es `MINUTES = 60`, que es cuánto dura la medición. Los tres testigos se **leen** de
`gi_reference.RESTING_HR` (60 / 80 / 100), que es la banda candidata que el propio núcleo declara y de la que dice
«candidate uncertainty, **never identified**».

## 5. La invariancia, medida sobre pacientes

Los dos pacientes de la familia migrada corren 60 minutos con el lector de esta capa **sustituyendo** al del núcleo:

| paciente | derivadas | estados | iguales | digesto |
|---|---:|---:|---|---|
| `gi_bleed_57m` | 61 | 61 | **sí, fila por fila** | **igual** |
| `gi_bleed_72f` | 61 | 61 | **sí, fila por fila** | **igual** |

El digesto **no** se mueve, y aquí eso es lo correcto: cubre el **perfil**, y el perfil no ganó ningún campo porque
esta etapa **no edita el núcleo**. (En las Enmiendas 6 y 7 sí se movía, y por eso aquellas lo **exigían**.)

Y la comparación mide algo: con un basal puesto, el curso **sí** cambia — 124 → 80 y 112 → 80 en el minuto 0.

## 6. El análisis de sensibilidad, y el hallazgo clínico

Tres testigos × tres rutas × dos pacientes, 61 minutos cada corrida. **Ningún testigo y ninguna ruta elegidos.**

**Ruta 1, `REPORTED_NOT_CONDUCTED`** (lo que el núcleo hace hoy con los pacientes que traen una intrínseca): la
frecuencia queda **exactamente** en el basal — 60 / 80 / 100 contra los 124 observados. La llegada se pierde entera.

**Ruta 2, `CONDUCTED_AS_AN_ARRIVAL_DRIVE_AND_DECAYING_WITH_THE_CORE_OWN_TAU`**: la compensación se conduce como el
impulso que el núcleo ya sabe calcular (`arrival_sympathetic_drive`, a la respuesta cronotrópica **ya ADOPTADA** de
25 /min por unidad), **sin ninguna constante nueva**.

| paciente | testigo | compensación | minuto 0 | residuo | minuto 60 |
|---|---|---:|---:|---:|---:|
| `gi_bleed_57m` (124) | LOW 60 | 64,0 | 118,120 | −5,880 | 61,172 |
| | CENTER 80 | 44,0 | 121,102 | −2,898 | **80,806** |
| | HIGH 100 | 24,0 | 123,213 | −0,787 | 100,440 |
| `gi_bleed_72f` (112) | LOW 60 | 52,0 | 108,724 | −3,276 | 60,952 |
| | CENTER 80 | 32,0 | 110,842 | −1,158 | **80,586** |
| | HIGH 100 | 12,0 | 111,899 | −0,101 | 100,220 |

El residuo del minuto 0 es **la saturación de la tanh que ya existe**, y **se achica al subir el testigo**, porque un
incremento menor satura menos. Con la regla de ±5 /min, **cinco de las seis** combinaciones la cumplen y sólo
`gi_bleed_57m` × LOW se pasa (−5,88). Es un número comparable, por otra ruta, al de la encuesta de severidad de
llegada, donde **1 de 42** combinaciones la cumplía.

**EL HALLAZGO CLÍNICO, y es el que decide el itinerario.** Con la constante de tiempo que el núcleo **ya declara**
(`sympathetic_decay_tau_min = 15`), la taquicardia de una hemorragia **no tratada** —las corridas no llevan ninguna
intervención— se resuelve sola: 124 → **80,806** /min al minuto 60. **Eso es clínicamente falso.** De modo que la
compensación de llegada **no se puede inyectar en la llegada**: necesita una **causa que la sostenga**.

**Ruta 3, `CONDUCTED_AND_HELD_PERMANENTLY_WITHOUT_A_SUSTAINING_CAUSE`**: la sostiene sin causa (121,102 planos los 61
minutos). No necesita ninguna constante, pero **afirma permanencia sin mecanismo**, que es exactamente el defecto que
la Enmienda 7 midió en el piso de consciencia de llegada. Por eso **no se recomienda**.

**Y la compensación conducida no contamina la presión:** no es un cero de este perfil, es estructural —
`pressure_tone.FORBIDDEN` nombra `sympathetic_drive`, `rate_bpm` e `intrinsic_sinus_rate` entre lo que el dominio de
la presión **no puede leer**—, y la medición lo confirma en las doce corridas conducidas.

## 7. Lo que de verdad falta son las entradas, no los canales

De las ocho entradas declaradas del impulso común, **dos están UNSET en los siete perfiles medidos**:
`distress_to_sympathetic_gain` y `systemic_stress_to_sympathetic_gain`. Y los estímulos de llegada que las
alimentarían valen **0**. El asma tiene la ganancia del déficit agudo **viva** y el impulso en **0,0000**: el canal
no es el problema.

**Esta etapa no elige ninguna ganancia ni ningún testigo de ganancia.** El candidato de la ganancia del distress, sus
tres testigos y su fundamento bibliográfico **declarado débil** están en `docs/PHASE7_DISTRESS_GAIN.md`, con el
hallazgo que **prohíbe** derivar esa ganancia de la obstrucción
(`ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION`).

## 8. La inserción candidata: declarada, probada ida y vuelta, **no aplicada**

`phase8_chronotropic/insertion.py` declara el texto exacto que la Enmienda 8 insertaría en
`clinical_core/derived.py` (el campo `chronotropic_baseline_rule` y su entrada `PROVISIONAL`), comprueba que cada
ancla aparece **una sola vez**, aplica la inserción en memoria, la revierte y exige que vuelva al archivo vivo **byte
a byte** contra su SHA. Verificado: ida y vuelta **sí**, aplicada en disco **no**, archivo nuevo
(`clinical_core/chronotropic_architecture.py`) **no existe**.

**Por qué no se aplica, medido y no supuesto.** Abrir la Enmienda 8 cambia el digesto del árbol vivo, y las dos
concesiones de la autoridad viva llevan la versión del núcleo **como literales**:

| pieza | hoy | nombra | exigiría |
|---|---|---|---|
| concesión de presión | `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11` | `PHASE2_AMENDMENT_7` | **V12** |
| concesión de norepinefrina | `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V9` | `PHASE2_AMENDMENT_7` | **V10** |
| par presión + consciencia | quinta re-ligación | — | **sexta** |

El encargo de esta etapa prohíbe tocar las concesiones, así que **abrirla es una decisión docente** y aquí queda la
medición y la forma listas. El candidato que se está certificando sigue **intacto**: el digesto del árbol vivo es el
de la séptima, su registro sigue `CANDIDATE` con `certified_core_digest: null`, y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` — las tres cosas comprobadas por prueba.

## 9. El itinerario de integración (punto 8 del mandato del 2026-12-22)

Cinco etapas, en orden, y **tener las anteriores no concede la siguiente**:
`IMPLEMENTED_IN_THE_LAYER` → `VERIFIED_ON_PATIENTS` → `CERTIFIED` → `IN_EFFECTIVE_USE` → `TRANSITIONAL_LAYER_RETIRED`.

| mecanismo | etapa hoy | condición siguiente | quién decide | qué se retira |
|---|---|---|---|---|
| separación del basal | `VERIFIED_ON_PATIENTS` | abrir la Enmienda 8 con la sexta re-ligación | docente | `architecture.py` entero |
| entrada de la compensación | `IMPLEMENTED_IN_THE_LAYER` | declarar el **distress de llegada por caso** | clínica + docente | nada: el canal es del núcleo |
| declaración de la reserva | `IMPLEMENTED_IN_THE_LAYER` | que un caso declare la reserva de su paciente | clínica | nada: ya vive en el núcleo |
| ritmo, conducción y escape | `CERTIFIED` (Enmienda 6) | su itinerario propio, que esta etapa no adelanta | docente | la pieza estructural de `phase6_mechanisms/bradycardia.py` |

**Ninguno llega al uso efectivo**, y este itinerario no concede autoridad en tiempo de ejecución, validación clínica,
aprobación de magnitudes, cambio de lo que ve el residente ni inicio del piloto.

## 10. Decisiones pendientes, con recomendación

1. **¿Se abre la Enmienda 8?** *Recomendación:* sí, pero **después** de que la séptima deje de estar `CANDIDATE`,
   para no encadenar una tercera etapa candidata ni una sexta re-ligación sobre un linaje en movimiento. La inserción
   ya está medida y su reversión probada.
2. **¿Qué sostiene la compensación de llegada?** *Recomendación:* la **entrada** —el distress de llegada por caso—,
   nunca una inyección en el minuto 0: la ruta 2 lo desmiente en 60 minutos y la ruta 3 afirma permanencia sin
   mecanismo. Es una decisión **clínica**, y lo que la validaría es una revisión docente de trayectorias de
   frecuencia, nunca una magnitud suelta.
3. **¿Se declara un basal para los casos que no lo tienen?** *Recomendación:* **no**. La banda es una incertidumbre
   declarada a propósito, el propio núcleo dice que **nunca fue identificada**, y taparla igualándola a la observada
   es lo que el punto 3 prohíbe. Lo que sí corresponde es que el respaldo **diga** que no es un basal, que es lo que
   esta etapa implementa.
4. **¿Se declara una reserva cronotrópica?** *Recomendación:* es una cantidad **por paciente**, no una constante
   común; no se declara por familia ni por edad (la Enmienda 4 lo prohíbe expresamente).

## 11. Lo que esta etapa NO afirma

Ninguna validación clínica. Ninguna validación educativa. Ninguna certificación técnica. Ninguna magnitud aprobada.
Ninguna regla, testigo ni ruta elegidos. Ninguna autoridad nueva: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
No se tocaron `clinical_core/`, el lector, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las
instantáneas, ningún registro sellado ni la rama `demo-estable`. El piloto con residentes sigue **pospuesto**.
