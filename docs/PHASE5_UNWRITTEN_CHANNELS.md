# Los canales que el núcleo declara y nadie escribe

*2026-12-28 · `test_unwritten_channels_census.py` (15 pruebas, sólo lectura) · nada declarado, nada elegido*

`TD-521` midió que la ruta dura del paro no tiene escritor. `TD-533` y `TD-534`, que el canal neurológico `N` tampoco,
y que el propio núcleo lo declara. Quedaba la pregunta barata: **¿son dos casos, o es un patrón?**

Es un patrón, y el núcleo lo declara canal por canal en sus propias guardas. Pero al medirlo aparece algo que el
núcleo **ya no dice bien**.

## El censo

De los **doce** canales que el núcleo declara, **cuatro** llevan en su guarda la frase «no module writes … yet»:

| canal | qué es | declarado | **medido en las diez corridas** |
|---|---|---|---|
| **C6 `G`** | deterioro del intercambio gaseoso | «no module writes G yet» | **se escribe en 3 de 10** |
| **C7 `W`** | ventilación relativa a la necesidad (impulso, mecánica, fatiga) | «no module writes W yet» | vacío, confirmado |
| **C9 `N`** | nivel de depresión del sistema nervioso central | «no module writes N yet» | vacío, confirmado |
| **C12 `K`** | potasio | «no module writes K yet» | no se mueve, confirmado |

Y un quinto, **C5 `L`** (agua pulmonar), lo escriben **sólo** la congestión y el aclaramiento del propio núcleo, nunca
una enfermedad: «only the core's congestion and clearance write L yet». Los cuatro primeros son `PROVISIONAL` y «guard
only».

## El hallazgo material: la nota de `G` está desactualizada

La guarda de `G` dice que nadie lo escribe. **Medido, es falso.** Tres de las diez corridas lo escriben:

| corrida | `G` alcanza |
|---|---|
| `pulmonary_edema/pulmonary_edema_58m` | **0,266** |
| `pulmonary_embolism/pulmonary_embolism_61m` | **0,75** |
| `pulmonary_embolism/pulmonary_embolism_33f` | **0,75** |

**No se corrige aquí, y no se puede:** la nota vive en `clinical_core/integration.py`, que el digesto del núcleo
certificado cubre y que ningún paquete de la Fase 3 edita. Queda medida y declarada.

## Por qué esto refina `TD-533`, y no sólo lo amplía

`TD-533` midió que la consciencia sale de dos umbrales, uno de presión y otro de saturación, y que **cinco** corridas
se mueven por el de saturación. La lectura fácil sería «la saturación está haciendo de sustituto de un canal vacío».
Medido, **eso es cierto sólo en parte**: las tres corridas que escriben `G` son exactamente tres de esas cinco. Ahí
**sí hay mecanismo detrás** de la saturación.

Lo que falta en esas tres no es el mecanismo: es que el mecanismo llegue a la consciencia **por una vía que no sea un
umbral**. Los dos opioides, en cambio, suben por saturación **sin** escribir `G`: ahí el umbral sí está solo.

Así que la pregunta de `TD-533` se parte en dos, y conviene decidirlas por separado:

1. donde hay mecanismo (`G` escrito), **¿debe la consciencia leerlo en vez de leer el umbral?**
2. donde no lo hay (`W` y `N` vacíos), **¿debe alguien escribirlo, y con qué entrada?**

## Lo que esto NO es

No se eligió ni calibró ninguna magnitud, no se declaró ninguna enmienda, no se editó `clinical_core/` —comprobado por
el propio arnés—, no se tocó el lector, los baselines ni ningún registro sellado, no se amplió ninguna autoridad y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## A decisión clínica y docente

1. **Cuáles de los tres canales vacíos deben tener escritor** (`W`, ventilación; `N`, depresión del SNC; `K`,
   potasio), con qué entrada y con qué magnitud.
2. **Qué hacer con la nota de la guarda de `G`**, que dice lo contrario de lo que la corrida hace. Corregirla exige
   tocar `clinical_core/`, es decir, una enmienda y su certificación, por un comentario.
3. **Si la consciencia debe leer `G` donde `G` existe**, en vez de leer el umbral de saturación.
