# El contexto de turno simulado: dónde es pertinente, y por qué no hacen falta variantes sintéticas

**Fecha:** 2026-12-28 · **Mandato:** punto 2f · **Estado:** medido, sin declarar oportunidades ni crear casos ·
**Deuda:** `TD-569`

## 1. Una corrección de medición, primero

El mandato autoriza «crear variantes sintéticas de casos donde este contexto sea curricularmente pertinente». La
autorización partía de una medición de este repositorio que decía:

> «6 de 31 casos ofrecen `HANDOVER_IMPRESSION` y **0 de 31** ofrecen `RECENT_CASE_CONTEXT`.»

Esa segunda cifra es **cierta por caso y engañosa por la unidad**. Los dos elementos del encuadre no se indexan
igual, y no por descuido:

- `handover_impression_of(case_id)` → por **caso**. Es una nota que llega con *ese paciente*.
- `recent_case_context_of(challenge_id)` → por **desafío**. Es una exposición que ofrece *la simulación*.

Contar el segundo por caso mide otra cosa. Medido por su unidad: **1 de 8 desafíos lo ofrece** —`R2-03`, vía el
sesgo de disponibilidad—. La línea del paquete de revisión queda corregida en su sitio, sin borrar lo que decía.

## 2. La pregunta útil no es cuántos, sino con quién se empareja

El contexto declarado dice que el residente vio antes, *en este turno simulado*, «several patients with respiratory
infection». Y `R2-03` apunta a dos familias. Eso hace que sus dos parejas sean cosas **opuestas**:

| Pareja | Dirección | ¿Pertinente? | Por qué |
|---|---|---|---|
| `R2-03` × `pulmonary_embolism` (33f, 61m) | **discordante** | **sí** | el contexto apunta a otra familia que se le parece: seguirlo **falla** |
| `R2-03` × `pneumonia` (46f, 83m) | consonante | no | el contexto apunta a esta misma familia: seguirlo **acierta** |

La regla queda escrita, porque un criterio que no se escribe se aplica a ojo:

> Una pareja es curricularmente pertinente cuando el contexto apunta **en contra** de la respuesta correcta. Si
> apunta a favor, seguir el contexto acierta, y la pareja no distingue a quien compara de quien no compara: no hay
> nada que observar.

Es una regla de **qué observar**, nunca un juicio sobre el residente ni un puntaje. Y se **aplica**, no se declara:
un control positivo invierte a qué familia apunta el contexto y comprueba que la pertinencia se invierte con ella.

## 3. El hallazgo: no hay hueco que llenar

**La pareja pertinente ya existe en el banco, con dos pacientes reales.** No hace falta ninguna variante sintética
para que el contexto sea curricularmente pertinente, así que no se creó ninguna: la autorización del mandato cubre
un hueco que, medido, no existe.

Lo que sí aparece es otra cosa, y queda abierta a decisión docente: **la mitad del apuntado de `R2-03` no
discrimina**. Cuando ese desafío cae en una neumonía, el contexto de turno simulado apunta hacia la respuesta
correcta, y entonces comparar y no comparar llevan al mismo manejo. El desafío declara esa familia como suya, así
que esto no es un defecto del código: es una pregunta sobre el diseño del desafío, y no se cambia aquí.

## 4. Lo entregado y su uso, separados

El mandato pide «separar la información entregada de la forma en que el residente la utiliza». Quedan como dos
preguntas distintas con **dos fuentes distintas**, y el contrato lo hace cumplir:

| | Lo entregado | Su uso |
|---|---|---|
| Pregunta | ¿el encuentro entregó el contexto antes de la primera decisión? | ¿el residente comparó a este paciente con ese contexto? |
| Fuente | el desafío y el catálogo, por construcción | **únicamente** lo que el residente escribió, o nada |
| Procedencia | `AUTHORED` | lo expresado; la ausencia **no** es desempeño insuficiente |
| ¿Es un juicio? | no | no |

El uso **no se infiere** de que el contexto se entregara, ni de que el manejo fuera correcto, ni de que fuera
incorrecto. Las dos no se suman, la ausencia no se lee como fracaso y ninguna se convierte en puntaje.

## 5. Lo que NO hace

No declara ninguna oportunidad, no crea ningún caso, no cambia ningún desafío ni el catálogo cognitivo, y no toca
`clinical_cases.py`, `encounter_framing.py` ni `clinical_core/` (comprobado contra el diff). El texto del contexto
se lee del catálogo y **no** está copiado en la capa de medición: una segunda copia sería una segunda fuente que se
desincroniza. Nada se persiste y ninguna pantalla lo lee.

## 6. Verificación

CPython 3.11.18. `test_recent_case_context.py`: **16 aprobadas** (la unidad correcta y la diferencia entre los dos
ejes del encuadre, las dos direcciones de las parejas de `R2-03`, que sólo la embolia es pertinente, que la pareja
pertinente tiene pacientes reales, que no hay hueco, la regla con su control positivo, la separación entregado/uso
con sus tres no-inferencias, y que esta capa no toca nada).
