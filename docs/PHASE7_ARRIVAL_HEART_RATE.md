# Las seis cantidades de la frecuencia cardíaca de llegada

> **CORRECCIÓN del 2026-12-29 (noche), FD-RATE3-02.** Este documento concluyó que la compensación
> simpática «no tiene campo». **Es falso.** El núcleo deriva el pulso como `rhythm.rate_bpm +
> sympathetic_increment(sympathetic_drive(...), anchors.chronotropic_reserve_bpm)`, y el impulso varía
> entre pacientes (embolia 0,6315; bradicardia por calcioantagonista 0,4000; ACS inferior 0,1556; **asma
> 0,0000**). Lo que falta no es el canal sino **su entrada**: el distress respiratorio, que vale 0 en los
> diez pacientes. Las demás cifras de este documento no cambian. Ver
> `docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md`.


**Decisión que lo autoriza:** punto 5 del mandato del 2026-12-29 (`TD-594`) — «**La frecuencia observada al ingreso
no debe convertirse automáticamente en el estado fisiológico basal.** Busca una solución común y prueba su
comportamiento en pacientes con mecanismos diferentes.»

## 1. El defecto, medido sobre siete pacientes con siete mecanismos

| paciente | mecanismo | observada | la lleva el ritmo | ritmo |
|---|---|---:|:-:|---|
| `gi_bleed_57m` | hemorragia | 124 | **sí** | sinusal |
| `acs_70f_left_main` | isquemia con taquicardia | 112 | **sí** | sinusal |
| `acs_54m_inferior` | isquemia con bradicardia inferior | 58 | **sí** | sinusal |
| `opioid_35m` | depresión farmacológica | 68 | **sí** | sinusal |
| `asthma_49m` | obstrucción | 132 | **sí** | sinusal |
| `pulmonary_embolism_61m` | embolia | 132 | **sí** | sinusal |
| `bradycardia_avb3_78f` | bloqueo de conducción | 32 | **no: lleva 30** | bloqueo AV completo |

**En seis de siete la frecuencia observada de llegada *es* el estado fisiológico basal del núcleo**, que es
exactamente lo que el punto 5 dice que no debe ocurrir.

El séptimo es la prueba de que **la separación ya es posible con lo que existe**: en el bloqueo AV el ritmo lleva
la frecuencia del escape (30) y no la observada (32), porque ahí el basal lo fija la conducción.

## 2. Las seis cantidades ya existen. Ninguna hay que inventarla

| cantidad | dónde vive hoy | estado | en cuántos |
|---|---|---|---:|
| frecuencia observada | el caso la declara (`hr`) | declarada | 7 |
| frecuencia intrínseca | `Anchors.intrinsic_sinus_rate` | derivada por regla | 5 |
| **compensación simpática** | **ningún campo: es la diferencia y se infiere** | **sin campo propio** | **0** |
| reserva cronotrópica | `Anchors.chronotropic_reserve_bpm` (Enmienda 4) | el campo existe, nadie lo declara | 0 |
| ritmo y conducción | `RhythmState.code` y `output_factor` | funciona (gasto a 0,50) | 1 |
| frecuencia de escape | `RhythmState.rate_bpm` del bloqueo (`AVB` = 30) | funciona | 1 |

**La compensación simpática es la única sin campo propio**, y es justamente la cantidad que separaría la observada
del basal.

## 3. La solución común, estructural y sin constantes

Separar el campo del basal del de la observada, **como ya lo están en el bloqueo AV**: el ritmo deja de copiar `hr`
y lleva el basal; la observada sigue siendo la del caso. El basal tiene entonces **tres** fuentes:

1. **declarado por el caso**, cuando el caso lo declara;
2. **la frecuencia del escape**, cuando la conducción manda — ya funciona;
3. **no declarado**, cuando el caso no lo dice: ni normal ni patológico, el mismo principio que el mandato fijó
   para el potasio.

Es común porque **no depende del diagnóstico**: depende de si el caso declara el basal y de si la conducción manda.
No inventa ninguna constante de compensación, ninguna reserva por omisión y ningún basal normal.

## 4. Por qué esta etapa mide y propone, en vez de editar

Que el ritmo deje de copiar `hr` es una edición de `clinical_core/`, o sea **una Enmienda 8**. Abrirla con la 7
todavía `CANDIDATE` **detendría otra vez la autoridad viva de presión de GI** y obligaría a una sexta re-ligación
de concesiones. Así que la decisión de abrirla es docente, y esta etapa deja la medición y la forma listas.

## 5. Lo que esto NO hace

- no edita `clinical_core/`: no abre la Enmienda 8 ni re-liga ninguna concesión;
- no elige ninguna constante de compensación simpática;
- no declara una reserva cronotrópica para ningún caso;
- no inventa un basal normal para un caso que no lo declara;
- no cambia la frecuencia que ve el residente, que sigue viniendo del motor heredado.
