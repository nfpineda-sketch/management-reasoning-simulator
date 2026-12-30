# Fase 13 · Las tres piezas llegan a una sesión real del laboratorio

**Estado:** implementado, ejecutado y medido **sobre una sesión real**, no sobre diccionarios de arnés. Nada
certificado, nada validado clínicamente, ninguna autoridad ampliada. Arnés `test_candidate_lab_witness_reach.py`
(11 pruebas).

## 1. Qué estaba roto, y por qué sólo se ve al abrir la sesión

Las etiquetas de perfusión (P13-03) y la palabra del estado mental (P13-05) estaban probadas y el panel las
mostraba. En una **sesión real del laboratorio** devolvían **cero lecturas**. Dos defectos, los dos medidos:

1. **Los dos lectores no existían en la sesión de sombra.** `candidate_lab.session` los pide **por atributo**
   (`perfusion_labels_witness`, `consciousness_word_witness`), igual que pide `minutes`, `state_channels` y
   `acid_base_witness`, para no importar la capa y no mover la guarda de aislamiento. Esos dos atributos no estaban:
   la sesión caía a `{}` y la celda decía «no viajaron», que es lo correcto ante un hueco —pero el hueco era de la
   plomería, no del modelo—.
2. **`crt_s` y `consciousness_level` son DERIVADOS, no canales de estado.** La primera versión de los lectores los
   buscaba en `state_channels_from_runner`, que publica el estado crudo (`V`, `T`, `hb`, `blood`, `aux`, `disease`,
   …). Ahí esas dos claves **no están**, así que el lector devolvía cero con el dato viajando perfectamente. Hay una
   prueba que fija las dos mitades de esto para que no vuelva.

Esto es exactamente lo que el mandato prohíbe contar: *«No contabilices como integrado aquello que existe
únicamente como cálculo, candidato, destino de escritura, prueba o documento.»* Las dos piezas existían como prueba
y como documento. Ahora llegan.

Una tercera discrepancia, menor y también medida: el consumidor lee la clave **`by_minute`** y los lectores nuevos
publicaban `readings` (que es la convención del lector del gas). Se alineó la capa al consumidor, no al revés.

## 2. El panel de una sesión real, ANTES y DESPUÉS

Caso `gi_bleed_57m`, minuto 0, misma sesión, sólo cambian las banderas:

| | sin banderas | con las tres |
|---|---:|---:|
| **campos gobernados** | **9** | **12** |
| campos gobernados contando las etiquetas de regla fijada | 9 | **15** |
| `COMMON_CORE_SHADOW` (el núcleo lo produce entero) | 9 | 9 |
| `COMMON_CORE_SHADOW_UNDER_AN_OPEN_FACULTY_DECISION` (el gas, `GI-D3`) | 0 | 3 |
| `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` (relleno ×2, palabra ×1) | 0 | 3 |
| `NOT_PRODUCED_BY_THE_CORE` | **4** | **2** |
| `CORE_PRODUCES_ANOTHER_QUANTITY` | 1 | 0 |

El denominador **no se movió**: 17 campos en los dos lados. Los dos que siguen sin ruta son
`respiratory_support` y `work_of_breathing`.

Las dos cifras se informan **separadas** a propósito: `governed_now` cuenta sólo lo que el núcleo produce entero, y
`governed_now_including_pinned_labels` suma los tres campos cuyo **número** es del núcleo y cuya **palabra** es la
regla del motor heredado, copiada y fijada contra su fuente por AST. Mezclarlas sería contar una regla prestada como
si fuera física migrada.

## 3. Lo que estos dos lectores declaran no ser, dentro del propio dato

> *These are the LEGACY engine's label rules applied to the COMMON CORE's numbers. The number is the core's; the
> word that names it is the rule the legacy engine already had, copied and pinned to its source. Neither is a
> patient's live observable, neither is certified, neither is clinically validated and no resident sees them.*

Viaja en cada lectura, y hay una prueba que lo exige: ningún consumidor puede leer estos valores como el observable
vivo de un paciente sin leer esto primero.

## 4. Las tres banderas, cada una sola

`MRS_CANDIDATE_LAB_ACID_BASE`, `MRS_CANDIDATE_LAB_PERFUSION_LABELS` y `MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD` están
**apagadas por omisión** y encienden **sólo lo suyo**: con una puesta, las otras dos lecturas siguen vacías, y hay
una prueba por cada una. Una persona docente puede mirar el gas sin las etiquetas, o la palabra sin el gas, porque
lo que queda abierto en cada caso es distinto.

## 5. Qué no se tocó

`clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las
instantáneas, las concesiones, ningún registro sellado, `app.py`, `demo-estable`. Ningún adaptador registrado
cambió, ninguna constante se eligió, ninguna autoridad se amplió (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`)
y **lo que ve un residente no cambió en nada**: el laboratorio es un entorno docente de desarrollo que falla cerrado
fuera de su configuración publicada.
