# El enlace hipoventilación → oxigenación: por qué la extremidad convectiva estaba muda

**Fecha:** 2026-12-28 · **Rama:** `clinical-encounter-v0.13` · **Arnés:** `test_hypoventilation_link_coverage.py`
(15 pruebas, sólo lectura) · **Estado:** medido, **nada elegido, nada encendido, nada aprobado**.

`docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md` §5 dejó la regla de composición de la carga cerebral **sin elegir** y
declaró, como primero de sus dos hallazgos materiales, que «la extremidad convectiva está muda en las diez corridas».
Decía **que** estaba muda. Este trabajo mide **por qué**, y la causa resulta ser una sola, aguas arriba, y ya
implementada en el núcleo.

---

## 1 · El mecanismo existe y ninguna familia lo declara

El enlace P2T-5 (`ventilated_oxygenation`, `hypoventilation_link_active`) está implementado, su **estructura está
decidida por docentes** (`SYMMETRIC_RELATIVE_ALVEOLAR_LINK`, `MINIMAL_RELATIVE_ALVEOLAR_GAS_LINK`,
`FULL_RELATIVE_ALVEOLAR_TRANSMISSION`) y es exacto en el arribo. Pero:

| medido sobre las diez corridas certificadas | resultado |
|---|---|
| corridas con el enlace declarado | **0 de 10** (`respiratory_quotient is None` en los diez perfiles) |
| corridas con el prerrequisito (mecánica respiratoria común) | **4**: `asthma_49m`, `asthma_24f`, `opioid_35m`, `opioid_67f` |
| corridas donde el drive hipoxémico bloquearía declararlo | **0** (`HYPOXEMIC_FEEDBACK_LOOP_DEFERRED` no es hoy un obstáculo) |

No falta un mecanismo. Falta **declararlo**, y las cuatro corridas que podrían hacerlo ya tienen el prerrequisito.

## 2 · Lo que cuesta que esté apagado

Una hora sin tratar, con el enlace apagado, en las dos familias que llevan la mecánica:

| corrida | el motor sí se mueve | la SpO₂ |
|---|---|---|
| `opioid_35m` | frecuencia respiratoria **6,00 → 4,57 /min** | **80,0 → 80,0** (exactamente quieta) |
| `opioid_67f` | frecuencia respiratoria **8,00 → 5,92 /min** | **84,0 → 84,0** |
| `asthma_49m` | eficiencia mecánica **0,418 → 0,378** | **89,0 → 89,0** |
| `asthma_24f` | eficiencia mecánica cayendo | **90,0 → 90,0** |

Una depresión respiratoria que lleva a un paciente a **4,6 respiraciones por minuto** y no mueve su saturación no es un
error de magnitud: es un canal sin conectar. Y, en las cuatro, el **lactato baja** (2,60 → 1,97), así que el único
laboratorio que se mueve dice que el paciente está mejorando.

## 3 · Lo que el enlace produce, con el único valor que el registro congelado autoriza

`clinical_core/oxygenation_link.py` dice textualmente: «R = 0.8 only as a `SYNTHETIC_PHYSIOLOGIC_REFERENCE` in probes;
**no clinical value is approved**». Con ese valor, y sólo como sonda:

| corrida | SpO₂ a los 60 min, enlace apagado | enlace declarado | diferencia |
|---|---|---|---|
| `asthma_49m` | 89,0 | **79,7** | −9,3 |
| `asthma_24f` | 90,0 | **80,9** | −9,1 |
| `opioid_67f` | 84,0 | **37,2** | −46,8 |
| `opioid_35m` | 80,0 | **25,2** | −54,8 |

**La dirección es correcta y monótona** (la saturación nunca sube sin oxígeno) y el arribo no se mueve en ninguna.
**La magnitud del opioide no es usable tal cual**, y se declara en lugar de corregirse: al minuto 60 ese paciente tiene
SpO₂ 25 %, **pulso presente**, **consciencia nivel 2**, **relleno capilar 2,13 s** y entrega relativa 0,305. Ningún
clínico aceptaría ese conjunto. Dónde parar es juicio clínico, y puede estar en `R`, en la fracción de transmisión, en
el ritmo de profundización del módulo del opioide (0,005 /min, sin piso) o en que **falte una frontera de paro por
hipoxemia**. Este trabajo no elige ninguna.

## 4 · La causa de la mudez convectiva, medida

| `opioid_35m` | disponibilidad cerebral mínima | extremidad convectiva máxima | minutos con convectiva > 0 |
|---|---|---|---|
| enlace **apagado** | 1,366 (muy por encima del límite 0,75) | **0,000** | 0 |
| enlace **declarado** | **0,517** (cruza el límite) | **0,932** | **13** |

La extremidad convectiva estaba muda **por falta de entrada, no por falta de mecanismo**. Dos detalles que son parte del
hallazgo y no ruido:

- **El asma compensa**: con el enlace declarado su disponibilidad sigue en 1,080, porque la vasodilatación hipóxica
  compensa mientras la presión aguante. Su extremidad convectiva sigue muda, y eso es fisiológicamente correcto.
- **El límite muerde en uno de los dos opioides**: `opioid_67f` se queda en 0,7533, a siete milésimas del corte 0,75, y
  su extremidad convectiva no llega a encenderse.

## 5 · La regla de composición pasa a ser decidible por evidencia

§5 no podía elegir la regla porque la extremidad convectiva valía cero en las diez: con una sola extremidad viva, las
tres reglas publicadas dan el mismo número. Con el enlace declarado hay **13 minutos con las dos extremidades no nulas**
en `opioid_35m`, y ahí las reglas **se separan en el nivel observable**:

| minuto | convectiva | difusiva | `WORST_OF_BOTH` | `BOTH_REQUIRED` |
|---|---|---|---|---|
| 30 | 0,000 | 0,955 | **3 · Sin respuesta** | **0 · Alerta** |
| 50 | 0,339 | 1,000 | **3 · Sin respuesta** | **1 · Somnoliento** |
| 60 | 0,932 | 1,000 | 3 | 3 |

La diferencia entre «Alerta» y «Sin respuesta» en el mismo minuto, con la misma fisiología, es exactamente la evidencia
que la decisión necesitaba. **`CHOSEN_COMPOSITION_RULE` sigue en `None`** y ningún corte del núcleo se movió.

---

## Lo que queda a decisión docente

1. **Declarar el enlace en las familias respiratorias**, y con qué `R` y qué fracción de transmisión. El valor 0,8 es
   una referencia de sonda, no una calibración.
2. **Dónde para la desaturación del opioide**, y si lo que falta es una frontera de paro por hipoxemia en lugar de un
   número más pequeño.
3. **La regla de composición de la carga cerebral**, ahora que hay minutos con las dos extremidades vivas.
4. **El lactato que baja mientras la entrega cae a 0,305**: hoy es sólo de perfusión e ignora el contenido de oxígeno.

## Límites

Sólo medición. **No se tocó `clinical_core/`**, el lector, los baselines, `validation/`, las concesiones, las
instantáneas ni ningún registro sellado. El enlace **no quedó declarado en ningún adaptador registrado** (medido al
final del arnés). Ninguna autoridad se amplió, `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, no hay fisiología
nueva, no hay parámetro elegido ni calibrado, **ninguna persona docente ha revisado estas trayectorias**, no hay
validación clínica, nada de esto llega a una pantalla y el piloto sigue pospuesto.
