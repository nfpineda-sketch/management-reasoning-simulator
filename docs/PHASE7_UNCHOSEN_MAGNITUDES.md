# Lo que nadie ha elegido: el inventario que bloquea el retiro del motor heredado

*2026-12-29. Puntos 2 y 8 del mandato nocturno: «Identifica qué condiciones faltan para reemplazar progresivamente
el motor heredado» y «Cada mecanismo debe tener un itinerario […] y retiro de su implementación transitoria».*

**Esta capa sólo lee.** No elige ninguna magnitud, no decide ninguna regla, no diseña ningún mapeo, no declara nada
en ningún perfil y no amplía ninguna autoridad.

## 1. Por qué este inventario

Toda la jornada ha aparecido el **mismo patrón tres veces**: cada vez que se intenta mover un observable al núcleo,
lo que falta **no es un adaptador ni un mecanismo** —esos existen y están probados— sino **una magnitud que nadie
ha elegido**.

- La discrepancia de frecuencia cardíaca de llegada: el canal simpático existe, le falta la **entrada** (`TD-606`).
- La respiración de la hemorragia digestiva: no le faltan dos anclajes del caso, le faltan **tres ganancias del
  perfil de la familia** (`TD-613`).
- La reserva cronotrópica: **ningún caso del banco la declara**.

Son el mismo problema. Este documento lo cuenta de una vez, para que la decisión se tome sobre una lista y no
sobre un hallazgo suelto.

## 2. Lo medido

# Lo que nadie ha elegido, y qué bloquea cada cosa

| familia | campos del perfil | apagados |
|---|---:|---:|
| `acs` | 78 | **21** |
| `asthma` | 78 | **18** |
| `gi_bleed` | 78 | **25** |
| `opioid` | 78 | **21** |
| `pulmonary_edema` | 78 | **18** |
| `pulmonary_embolism` | 78 | **18** |

**Apagados en las seis familias: 18.**

| clase | cuántos | cuáles |
|---|---:|---|
| **MAGNITUDE** | 12 | `cerebral_glucose_gain`, `collapse_burden_limit`, `collapse_output_threshold`, `collapse_repayment_tau_min`, `distress_to_respiratory_drive_gain`, `distress_to_sympathetic_gain`, `hypoventilation_oxygenation_transmission_fraction`, `hypoxaemic_to_drive_gain`, `respiratory_quotient`, `systemic_stress_to_sympathetic_gain`, `vasoconstrictor_support_to_tone_gain`, `vasodilatory_burden_to_tone_gain` |
| **RULE** | 4 | `amendment_2`, `arrival_impairment_provenance_rule`, `conduction_block_rule`, `reversible_load_rule` |
| **MAPPING** | 2 | `cerebral_glucose_mapping`, `hypoxaemic_drive_mapping` |
| **UNCLASSIFIED** | 0 | — |


## 3. Las tres clases no son lo mismo

Separarlas es lo que hace la lista accionable:

- **`MAGNITUDE` (12)** — un número que hay que elegir: una ganancia, una constante de tiempo, un umbral. Elegirlo
  es decisión **clínica** y exige fundamento. **Copiarlo de otra familia no es elegirlo**, y esta jornada ya midió
  por qué: las ganancias de la hemorragia digestiva copiadas del opioide *derivan*, pero son de otra fisiología de
  llegada; la sonda enseña qué saldría, no qué debe salir.
- **`RULE` (4)** — qué caso o familia **declara** algo. No hay número que elegir: hay que decidir a quién se le
  aplica. Decisión **docente**.
- **`MAPPING` (2)** — una estructura que dice qué entra en qué. Ni número ni asignación: **diseño**.

## 4. El hallazgo del punto 8, dicho con claridad

El punto 8 pide **no mantener dos implementaciones activas** del mismo mecanismo. Medido, **aquí pasa lo
contrario**:

| etapa | campos | familias que declaran alguno | implementaciones activas |
|---|---|---|---:|
| Enmienda 2 | `amendment_2` | ninguna | **0** |
| Enmienda 5 | `cerebral_glucose_mapping`, `cerebral_glucose_gain`, `reversible_load_rule` | ninguna | **0** |
| Enmienda 6 | `conduction_block_rule` | ninguna | **0** |
| Enmienda 7 | `arrival_impairment_provenance_rule` | ninguna | **0** |

Hay mecanismos abiertos, probados, y certificados o candidatos, que **ninguna familia declara**. Un mecanismo que
nadie usa **no tiene itinerario de retiro: tiene un itinerario de estreno que no ha empezado.** Esa es la
diferencia entre lo que el punto 8 teme —duplicación— y lo que de verdad hay: **inexistencia de uso**.

## 5. La condición que el punto 2 pide identificar

> Ninguna familia puede sostenerse íntegramente en el núcleo mientras los mecanismos que el núcleo **ya tiene** no
> estén declarados en su perfil; y declararlos exige **elegir magnitudes, decidir reglas y diseñar mapeos**, que es
> trabajo clínico y docente, **no trabajo de adaptador**.

Dicho al revés, que es como importa: **seguir escribiendo adaptadores no acerca el retiro del motor heredado ni un
paso.** Lo que lo acerca son doce decisiones clínicas, cuatro docentes y dos de diseño.

## 6. Lo que esta línea NO hizo

- No eligió ninguna magnitud, no decidió ninguna regla y no diseñó ningún mapeo.
- No declaró nada en ningún perfil: sólo lee lo que los adaptadores ya declaran.
- No tocó `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro sellado.
- No amplió ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- **No afirma que un campo apagado sea un defecto**: apagado por omisión es una decisión declarada.
