# Los seis casos que no ejecutan, y las nueve dimensiones

**Decisión que lo autoriza:** punto 5 del mandato nocturno del 2026-12-29 — «**No te limites a sumar
adaptadores.** (…) El objetivo no es alcanzar artificialmente 31/31, sino conseguir familias fisiológicamente
defendibles que utilicen una arquitectura común.»

## 1. Los seis no son seis casos del mismo tipo: son **tres causas**

| causa | casos |
|---|---|
| **sin adaptador** (su familia no tiene ninguno) | `renal_colic_34m`, `obstructive_pyelonephritis_58f`, `trauma_limb_hemorrhage_27m`, `trauma_hemothorax_41m` |
| **fuera del adaptador** (su familia tiene uno y lista 1 de 2) | `pulmonary_edema_75f` |
| **la regla de llegada lo rechaza** | `anaphylaxis_63m_betablocked` |

**Sólo la primera se arregla con un adaptador.** El sexto es el caso clínicamente más complejo de su familia
—betabloqueado y en **fibrilación auricular**— y la regla certificada se niega con un motivo exacto: «only a sinus
arrival is anchored: the case declares rhythm 'AF'». **Su bloqueo es correcto**: anclarlo exige la arquitectura de
ritmo de la Enmienda 8, no un adaptador.

## 2. Las nueve dimensiones: cinco medidas, cuatro no, y por qué

| dimensión | ¿medida? | resultado |
|---|:-:|---|
| estado de llegada | sí | las 10 familias con representante declaran ritmo; la intrínseca varía |
| mecanismos específicos | sí | todas las familias medidas tienen escritores propios |
| **deterioro sin tratamiento** | sí | **ninguna familia se queda completamente quieta** en 60 minutos |
| **respuesta parcial y completa** | sí | **graduada en 6 familias**: FiO₂ 0,28 < 0,60 en `acs`, `asthma`, `gi_bleed`, `opioid`, `pulmonary_edema`, `pulmonary_embolism` |
| interacciones entre tratamientos | **no** | sólo el oxígeno está mapeado en casi todas: **no hay dos intervenciones que interactuar**, y mapear una segunda es una magnitud |
| complicaciones | **no** | **ninguna familia declara una complicación** como estado aparte |
| recuperación | **no** | exigiría una intervención curativa mapeada; **sólo GI tiene control de la fuente** |
| recaída | **no** | **sin recuperación no hay recaída que medir** |
| observables que llegan a la app | sí | **tres** (`sbp`, `dbp`, `map`) y **sólo en los dos casos de GI** |

Las cuatro ausencias son **estructurales, no pereza de medición**: tres de ellas dependen de mapear una segunda
intervención por familia, y la cuarta depende de la tercera.

## 3. La consecuencia para el punto 8 (retiro de capas)

**Ninguna familia es defendible en las nueve dimensiones**, y cuatro dimensiones **no existen en ninguna**. Mientras
eso siga así, el motor heredado **no puede retirarse** de ninguna familia: lo que el núcleo no representa, el
heredado tampoco lo deja de sostener.

## 4. Lo que esto NO hace

- **no añade ningún adaptador** — sumarlos era justo lo que el punto 5 dice que no basta;
- no ancla `anaphylaxis_63m_betablocked`;
- no declara ninguna complicación, recuperación ni recaída, que no existen todavía;
- no mapea ninguna intervención nueva: cada una es una magnitud;
- no edita `clinical_core/` ni concede autoridad.
