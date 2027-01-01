# Fase 17 · La semántica del modo degradado, resuelta

**Rama:** `phase-17-degraded-semantics`. **Tramo de deuda:** `(3250, 3299)`.
**Qué la abre:** el **punto 7** del mandato de continuidad nocturna del 2027-01-01, que resuelve `TD-3004`.

La etapa anterior (`docs/PHASE16_DEGRADED_MODE.md`, `TD-2851`) **declaró** los estados degradados y dijo
expresamente que no decidía qué debía pasar en ellos: eso quedó como `TD-3004`, decisión docente pendiente. El
mandato la resuelve, literalmente:

> * `GOVERNING`: el núcleo continúa gobernando.
> * `STOPPED`: conserva el estado y pausa la evolución experimental afectada, indicando explícitamente el motivo.
> * `NO_CORE_VALUE`: declara el valor no disponible.
> * Prohíbo regresar silenciosamente al motor heredado.
> * Prohíbo congelar un valor y presentarlo como estabilidad clínica.
> * Distingue muerte, paro o deterioro fisiológico genuino de un fallo técnico del modelo.

Esta etapa **implementa** eso. No es un cambio de rótulos: cambia lo que ocurre con el dominio transferido.

## 1 · Lo que decía el código y lo que el mandato prohíbe

Las dos constantes nombraban, con precisión, las dos conductas prohibidas:

| antes | lo que el mandato dice de ella |
|---|---|
| `THE_AUTHORITY_STOPPED_AND_THE_LEGACY_ENGINE_GOVERNS_THE_DOMAIN_AGAIN` | «Prohíbo regresar silenciosamente al motor heredado» |
| `..._AND_THE_FIELD_IS_NOT_A_MEASUREMENT` | «Prohíbo congelar un valor y presentarlo como estabilidad clínica» |

La primera era la descripción fiel de lo medido; la segunda lo decía a medias —decía que no era una medición y
seguía entregando el número—. Hoy son:

| ahora | qué hace |
|---|---|
| `THE_AUTHORITY_STOPPED_THE_STATE_IS_PRESERVED_AND_THE_EXPERIMENTAL_EVOLUTION_OF_THE_DOMAIN_IS_PAUSED` | conserva y pausa |
| `THE_CORE_PRODUCED_NO_VALUE_FOR_THIS_MINUTE_AND_THE_VALUE_IS_DECLARED_UNAVAILABLE` | declara no disponible |

Y la vista de procedencia pasó de `..._IT_IS_THE_VALUE_THE_FIELD_CARRIED` a
`..._THE_VALUE_IS_DECLARED_UNAVAILABLE_A_TECHNICAL_FAILURE_OF_THE_MODEL_NOT_A_CLINICAL_FINDING`, que es la última
viñeta del punto 7 puesta donde alguien la lee.

## 2 · La pausa, que es el cambio de conducta

`_NoSubstitution` era inerte en los dos estados degradados: la capa desaparecía y el motor heredado volvía a
gobernar el dominio. Ahora, en `STOPPED`:

* al **abrir** el turno se lee el valor de los campos del dominio —sólo los presentes: crear una clave sería
  inventar un valor—;
* al **cerrar** se restituye ese valor, de modo que **lo que el motor heredado escribió dentro del turno no queda**;
* el informe del turno nombra `paused_fields` y `legacy_writes_undone`, una entrada por campo, con el valor al que
  se restituyó.

Los campos **no** salen de `Ownership.fields`, que en este estado viene vacío a propósito (`resolve` devuelve
`MODE_OFF` en cuanto el sitio está detenido), sino del `spec` del dominio que el sitio sigue nombrando. Por eso se
pausa exactamente el dominio transferido y nada más.

## 3 · El hallazgo: las dos cláusulas del punto 7 chocaban, y la medición lo mostró

La primera versión pausaba en **todo** `STOPPED`. Medido sobre el brazo del centinela del pulso —el único que la
página alcanza— el resultado fue:

| | presión que el residente lee al final |
|---|---|
| sin la pausa | **104/63/77** (el motor heredado siguió gobernando) |
| con la pausa en todo `STOPPED` | **88/54/65** durante los 45 minutos |

`88/54/65` es la **llegada del caso**. Conservarla 45 minutos es exactamente lo que la otra cláusula del mismo
punto 7 prohíbe: «congelar un valor y presentarlo como estabilidad clínica».

La causa no es la pausa: es **dónde** se aplicaba. En ese brazo el centinela detiene la autoridad **dentro del
primer turno**, así que no hay ningún minuto gobernado. Y la propia prueba de ese brazo ya lo medía, desde antes
del cambio: `assert arm["committed"] == []`.

Donde la autoridad nunca gobernó **no hay estado experimental que conservar**, y tampoco hay un «regreso» al motor
heredado que prohibir, porque el dominio nunca se transfirió. Las dos cláusulas se cumplen **separando los dos
casos**, que es lo que el mismo punto 7 pide al mandar distinguir:

| la autoridad | estado | qué pasa con el dominio |
|---|---|---|
| gobernó y se detuvo | `STOPPED` | su último estado **se conserva**; la evolución experimental queda **en pausa**, con el motivo dicho |
| se detuvo sin gobernar | `NEVER_GOVERNED` | **no se pausa nada**: el motor heredado lo calcula desde el primer minuto, y se **declara** |

Declarado no es silencioso, y no transferido no es devuelto. Ninguna magnitud se elige aquí: lo único que se decide
es **sobre qué estado** se aplica la pausa que el usuario resolvió.

## 4 · Fallo técnico y curso genuino, separados

El informe de cada turno trae `this_is`, con dos valores y ningún silencio:

* `THIS_IS_A_TECHNICAL_FAILURE_OF_THE_MODEL_NOT_A_CLINICAL_FINDING` en los tres estados degradados;
* `THIS_IS_THE_PATIENTS_OWN_PHYSIOLOGICAL_COURSE_PRODUCED_BY_AN_ENGINE` fuera de ellos.

Un dominio que no evoluciona porque la autoridad se detuvo **no** es un paciente que se estabilizó, y un valor que
nadie produjo **no** es una medición normal. Un deterioro genuino viene de un motor, con su procedencia, y no pasa
por estos estados.

## 5 · Lo que se midió

| | |
|---|---|
| estados con nombre | **7** (eran 6) |
| de ellos, degradados | **3** (eran 2) |
| brazo del centinela | `NO_CORE_VALUE` ×1, luego `NEVER_GOVERNED` **9 de 10** |
| pausa donde la autoridad gobernó | el dominio queda con **lo que ella gobernó**; 3 escrituras heredadas retiradas y nombradas |
| control: donde no gobernó | el dominio queda con **lo que el motor heredado escribió** |
| ruta de producción | sin bandera no se pausa, no se lee el almacén y no se toca un campo |

El control del tercer renglón es el que impide que esto sea «revertir siempre»: sin él la prueba no distinguiría
una pausa de una reversión incondicional, que es justo lo que el punto 7 separa.

## 6 · Límites, dichos y no escondidos

* La pausa de `STOPPED` **no es alcanzable por la página** hoy: la única detención posterior a un compromiso
  **termina el encuentro** (`TD-3002`). Se ejercita sobre el estado que deja el escritor real del ancla, con un
  motor heredado de prueba que escribe el dominio dentro del turno. **No es un encuentro** y no lo pretende.
* No se eligió ninguna magnitud, no se tocó `clinical_core/`, el lector, las concesiones ni las instantáneas, y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
* Nada de esto es validación clínica ni educativa: **ninguna persona docente ha revisado** esta semántica.
* Lo que el residente ve no cambia por esta etapa fuera del dominio transferido en el estado que la pausa cubre,
  que hoy la página no alcanza.
