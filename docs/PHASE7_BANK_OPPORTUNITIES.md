# Las ocho oportunidades declaradas, y la que no existe

**Decisión que lo autoriza:** punto 6 del mandato nocturno del 2026-12-29 — «Autorizo declarar oportunidades
educativas en versiones candidatas de casos existentes. (…) **Comprueba que estas oportunidades puedan aparecer y
desaparecer según el curso real del encuentro.**»

## 1. Las ocho clases, declaradas sobre cuatro casos candidatos

| clase | caso | ¿depende de deterioro? |
|---|---|:-:|
| reconocimiento de gravedad y estabilidad | `gi_bleed_57m` | no |
| priorización | `gi_bleed_57m` | sí |
| razonamiento causal | `asthma_49m` | sí |
| anticipación | `opioid_35m` | no |
| prevención del deterioro | `opioid_35m` | no |
| reevaluación | `acs_54m_inferior` | no |
| adaptación | `acs_54m_inferior` | sí |
| decisión de no intervenir | `acs_54m_inferior` | no |

**Cinco de las ocho no dependen de ningún deterioro**, que es lo que el punto 6 exige. Cada una lleva **tres**
alternativas de manejo y **tres** formas de evidencia —la estructura rechaza menos de dos—, y **ninguna se cierra
por una orden**: lo que la cierra es siempre una situación.

## 2. La dinámica es **real**, no declarativa

No basta con un campo `appears_when`. Se corrió el curso de 60 minutos de cada caso y se evaluó el predicado minuto
a minuto:

| oportunidad | presente | aparece | **desaparece** |
|---|---:|---|---|
| reconocimiento de gravedad | 12 / 61 | min 0 | **min 12** |
| decisión de no intervenir | 1 / 61 | min 0 | **min 1** |
| priorización, razonamiento causal, anticipación, reevaluación, adaptación | 61 / 61 | min 0 | — |

**Nadie cerró esas dos: las cerró el curso.** La presión del paciente sale de la banda ambigua en el minuto 12, y
la estabilidad que sostenía la decisión de no intervenir se pierde en el minuto 1. **Ninguna orden del residente
intervino en esta medición.**

Reevaluación y adaptación están disponibles **todo el encuentro** porque no dependen del estado del paciente: son
**relaciones entre pasos**.

## 3. Hallazgo: una oportunidad declarada puede **no existir** en el caso elegido

`preventing_deterioration` está **0 de 61 minutos** en `opioid_35m`. La causa, medida: **el paciente llega ya
deteriorado**, con SpO₂ de arribo **80,0**, y no sube de 90 en ningún minuto. **No hay nada que prevenir**: el
deterioro que la oportunidad pedía prevenir ya había ocurrido antes de que el residente llegara.

**No es un umbral mal puesto.** Bajarlo hasta que diera verde sería **fabricar la oportunidad**: el umbral de 90 es
justo lo que hace clínicamente distinta la prevención de la reanimación, y el caso simplemente no está de ese lado.
Existiría los 61 minutos en `gi_bleed_57m` y en `acs_54m_inferior`.

**Decisión que abre:** declarar esta oportunidad exige **elegir otro caso**, o una versión candidata del opioide que
llegue menos deteriorada. Es una **decisión de diseño de caso**, no un ajuste de parámetro.

## 4. Segundo hallazgo, de fisiología y no de currículo

**En los cuatro casos la SpO₂ no se mueve en 60 minutos** sin intervención: 97,0 en la hemorragia, 89,0 en el asma,
80,0 en el opioide, 96,0 en el ACS. **El deterioro de la oxigenación no progresa por sí solo**, de modo que
**ninguna oportunidad que dependa de verla caer puede aparecer durante el curso**.

## 5. Lo que esto NO hace

No registra ninguna oportunidad en el banco (son versiones candidatas), **ninguna pantalla las lee**, **ninguna
persona docente las ha revisado**, no mide ninguna conducta de ningún residente —mide cuándo la situación existe—,
no interpreta ninguna evidencia y no emite ningún juicio docente. Ningún estado es un puntaje.
