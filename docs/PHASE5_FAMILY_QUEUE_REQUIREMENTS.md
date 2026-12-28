# Qué haría falta para las tres familias que quedan en la cola

*2026-12-28 · `test_family_queue_requirements.py` (15 pruebas, sólo lectura) · nada registrado, nada mapeado*

El mandato pedía revisar la cola y determinar cómo seguir ampliándola **sin duplicar mecanismos fisiológicos**.
`TD-532` midió la primera mitad: de las seis familias que la tabla marca sin adaptador, **tres ya lo tienen escrito** y
sólo falta registrarlo. La cola real sin nada escrito son **tres**. Esto mide qué pediría cada una.

## El hallazgo

**La cola no son tres familias equivalentes: es una que traería mecanismos nuevos y dos que duplicarían los que ya
hay.**

| familia | casos | acciones definitivas que el banco declara | ¿su orden central ya está mapeada? | mecanismo común nuevo |
|---|---|---|---|---|
| **`trauma`** | 2 | `hemorrhage_control`, **`blood`**, `tranexamic_acid` / `chest_decompression`, **`blood`**, `consult` | **sí**, `blood` | **ninguno**: es pérdida de sangre, la vía que `gi_bleed` ya certifica |
| **`renal_colic`** | 2 | `antipyretic`, `opioid_analgesia`, `disposition` / `antibiotics`, **`fluid`**, `consult` | **sí**, `fluid` | **ninguno**: la pielonefritis obstructiva es la misma vía infecciosa que la sexta familia |
| **`bradycardia`** | 4 | `calcium`, `glucagon`, `atropine`, `transcutaneous_pacing`, `bronchodilator`, `consult` | **ninguna de las seis** | **tres** (abajo) |

La sombra mapea hoy **cinco** órdenes y sólo cinco: `blood`, `fluid`, `naloxone`, `oxygen`, `ppi`. Trauma y cólico
renal ya tienen la suya dentro; la bradicardia no tiene ninguna.

## Los tres mecanismos que pediría la bradicardia

Sus cuatro casos tienen **cuatro causas distintas**, y el banco las nombra:

| caso | causa | qué pediría |
|---|---|---|
| `bradycardia_avb3_78f` | `avb3` (bloqueo completo) | el **ritmo como máquina de estados**: es el único de los cuatro con `block: true` |
| `bradycardia_bb_54f` | `bb` (betabloqueador) | **reserva cronotrópica bajo bloqueo farmacológico** |
| `bradycardia_ccb_68m` | `ccb` (calcioantagonista) | la misma reserva, por otra vía |
| `bradycardia_hyperk_63m` | `hyperk` | el **potasio** |

## El cruce con `TD-535`, que es lo que hace esto decidible

El caso de hiperpotasemia **declara su potasio en el banco**: **7,6 mmol/L**. Y es el **único caso del banco** que trae
un valor de potasio —comprobado recorriendo las doce familias—.

`K` es **uno de los tres canales que el núcleo declara y nadie escribe** (`TD-535`). De modo que el único caso del
banco con un valor de potasio está en la única familia de la cola que necesitaría ese canal. No es una coincidencia
útil: es la medida del costo. Abrir la bradicardia **no es migrar una familia, es abrir un canal**.

## Lo que esto NO es

No se registró ninguna familia, no se escribió ningún adaptador, no se mapeó ninguna orden, no se eligió ningún
parámetro, no se tocó `clinical_core/`, el lector, los baselines ni ningún registro sellado, y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` —las tres cosas comprobadas por el propio arnés—.

## A decisión clínica y docente

1. **¿En qué orden se abre la cola?** Lo barato —trauma y cólico renal— **no trae mecanismo nuevo**, así que ampliaría
   la cobertura sin ampliar la fisiología. Lo caro —bradicardia— es lo único que la ampliaría.
2. **¿Se abre la bradicardia antes de que `K` tenga escritor, o después?** Es la misma pregunta de `TD-535` vista desde
   la cola, y la respuesta ordena las dos líneas.
3. Sigue pendiente lo de `TD-532`: registrar las tres familias **que ya tienen adaptador escrito** es más barato que
   cualquiera de las tres de esta cola, y nada de lo medido aquí lo cambia.
