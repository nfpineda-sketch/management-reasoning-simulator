# La discrepancia de frecuencia de llegada: ni defecto de mapeo, ni canal ausente

**Decisión que lo autoriza:** punto 2 del mandato nocturno del 2026-12-29 — «Investiga y resuelve las discrepancias
de frecuencia cardíaca de llegada.»

## 1. Qué se creía, y qué es

Se creía que `pulse_rate_bpm` no era transferible en seis casos porque el núcleo «arranca mal»: el asma declara
132 /min y el núcleo da 80,00 en el minuto 0.

Medido: el campo `intrinsic_sinus_rate` **existe** y vale 80,0 porque es el **punto medio de una banda candidata de
incertidumbre**. `clinical_core/arrival_severity.py` lo dice de sí mismo: «intrinsic HR is patient-specific:
60 / 80 / 100 per case, candidate uncertainty, **never identified**». Y la banda **se topa con la observada**
(`Band("intrinsic_sinus_rate", rest_low, min(rest_high, t["hr"]), min(rest_mid, t["hr"]), …)`).

| clase | casos |
|---|---|
| **topada por la observada** | `acs_54m_inferior`, `bradycardia_ccb_68m`, `opioid_35m`, `opioid_67f` |
| **en el punto medio (80)** | `acs_66f_nonst`, `asthma_24f`, `asthma_49m`, `pulmonary_embolism_33f`, `pulmonary_embolism_61m` |
| **sin intrínseca (escape)** | `bradycardia_avb3_78f` |

Huecos sin explicar: **52, 46, 52, 44 y 22 /min**.

## 2. Corrección a un diagnóstico anterior: el canal simpático **sí** existe

`docs/PHASE7_ARRIVAL_HEART_RATE.md` concluyó que la compensación simpática «no tiene campo». **Es falso.** El
núcleo deriva el pulso así (`clinical_core/derived.py` ~2045):

```python
# Sinus rate = intrinsic rate + chronotropic response to the common sympathetic drive,
pulse_rate = rhythm.rate_bpm + sympathetic_increment(sympathetic_drive(state, anchors, profile),
                                                     anchors.chronotropic_reserve_bpm)
```

Y el impulso **existe, está conectado y varía entre pacientes**:

| paciente | impulso simpático |
|---|---:|
| `pulmonary_embolism_61m` | **0,6315** |
| `bradycardia_ccb_68m` | 0,4000 |
| `acs_54m_inferior` | 0,1556 |
| `pulmonary_embolism_33f` | 0,0741 |
| **`asthma_49m` / `asthma_24f`** | **0,0000** |

## 3. El hallazgo que une dos líneas

**La causa última del salto del asma no es la banda: es que la obstrucción no genera impulso simpático.** Una
crisis asmática grave es taquicárdica por el distress y por los β-agonistas, y el núcleo no tiene **ninguno de los
dos** conectado al impulso.

El lector que lo conectaría se llama **`distress_to_sympathetic_gain`** — el **segundo** lector del distress
respiratorio, el mismo que `TD-606` deja abierto, con el `respiratory_distress` en **0 en los diez pacientes**.

**De modo que `TD-606` y la discrepancia de frecuencia del asma son el mismo problema, y no dos.**

## 4. Por qué no se «resuelve» tapándolo

Igualar la intrínseca a la observada **sería inventar un basal** —lo que el punto 5 del mandato prohíbe
expresamente— y además **destruiría la banda de incertidumbre que el núcleo declara a propósito**.

Y el veredicto de transferencia **no se funda en la magnitud** del salto (eso está prohibido desde el mandato de
las cuatro prioridades): la condición es **estructural**, la banda topada. Cuatro casos la cumplen; seis no, y su
bloqueo **es correcto**: transferir el pulso en un paciente cuyo basal el caso no declara mostraría al residente un
número que nadie identificó.

## 5. Recomendación fundamentada

Resolverlo de verdad exige **la entrada del canal**, no el canal: declarar el distress de llegada por caso y su
ganancia simpática, como **candidato reversible con testigos LOW/CENTER/HIGH, ninguno elegido**, igual que se hizo
con el tono vascular. Eso es la arquitectura de la **Enmienda 8**, que **no se abre sobre este linaje** mientras la
séptima esté pendiente de promoción, y que se está preparando en rama independiente.

## 6. Lo que esto NO hace

No toca ninguna banda, no elige ningún testigo, no iguala la intrínseca a la observada, no declara ninguna ganancia
del distress ni ninguna reserva cronotrópica, no abre la Enmienda 8 sobre este linaje y no transfiere ningún
observable.
