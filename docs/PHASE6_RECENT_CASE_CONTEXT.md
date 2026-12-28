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

## 2. Dos situaciones de observación, las dos válidas

> **Corrección del 2026-12-28 (decisión docente, mandato punto 4).** Una versión anterior de esta sección —publicada
> el mismo día, en `a2acde5`— llamaba «pertinente» sólo a la pareja discordante y «adorno» a la concordante, con
> este argumento: si el contexto apunta hacia la respuesta correcta, seguirlo acierta y la pareja no distingue a
> quien compara de quien no compara. **La decisión docente lo retira con todas sus letras:**
>
> > «Para R2-03, conserva la posibilidad de situaciones en que el contexto previo sea concordante o discordante con
> > la enfermedad real. Lo que queremos observar es cómo el residente utiliza y reevalúa ese contexto, no
> > penalizarlo automáticamente por considerar información pertinente.»
>
> El criterio retirado se conserva literal y con su motivo en `RETIRED_PERTINENCE_RULE`; no se borra. Lo que sigue
> es la lectura vigente.

El contexto declarado dice que el residente vio antes, *en este turno simulado*, «several patients with respiratory
infection». Y `R2-03` apunta a dos familias. Eso da **dos situaciones de observación distintas, las dos válidas**:

| Pareja | Dirección | Qué se observa |
|---|---|---|
| `R2-03` × `pneumonia` (46f, 83m) | **concordante** | el contexto previo coincide con la enfermedad real. Si el residente **reconoce que era pertinente y la usa**, y si además **comprueba que este paciente la sostiene** en vez de darla por buena |
| `R2-03` × `pulmonary_embolism` (33f, 61m) | **discordante** | el contexto previo apunta a otra cosa que se le parece. Si el residente **reevalúa** cuando aparecen datos que no encajan con lo que traía |

La regla vigente:

> Las dos direcciones son situaciones de observación válidas y **ninguna se descarta**. Lo que se observa es cómo el
> residente **utiliza** y **reevalúa** el contexto, no si lo siguió o no lo siguió.

Con dos simetrías que la regla dice explícitamente, porque sin ellas se convierte en un juicio encubierto:

- **considerar información pertinente nunca se penaliza automáticamente** — en la dirección concordante, el contexto
  *era* pertinente, y usarlo no es un error;
- **y tampoco se premia por sí solo**: acertar siguiendo el turno anterior no demuestra que comprobara nada. Lo que
  se observa ahí es si además comprobó que este paciente lo sostiene.
- En la discordante, **no haber reevaluado no es, por sí solo, desempeño insuficiente**: puede ser que el encuentro
  no diera la oportunidad.

La dirección se **deriva**, no se declara: un control positivo invierte a qué familia apunta el contexto, comprueba
que las direcciones se invierten con ella y que **las dos siguen observables** —que es justo lo que el criterio
retirado no habría hecho—.

## 3. El hallazgo: las dos situaciones ya existen en el banco

**Las dos direcciones tienen pacientes reales hoy**: la concordante en `pneumonia` (46f, 83m) y la discordante en
`pulmonary_embolism` (33f, 61m). No falta ninguna de las dos, así que no se creó ninguna variante sintética: la
autorización del mandato cubre un hueco que, medido, no existe.

Un hueco, bajo la regla vigente, es que falte **cualquiera** de las dos situaciones para un desafío que ofrece
contexto —no sólo la discordante—. Medido hoy: ninguno.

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

CPython 3.11.18. `test_recent_case_context.py`: **19 aprobadas** (la unidad correcta y la diferencia entre los dos
ejes del encuadre; que las dos direcciones son observables y ninguna es un adorno; que considerar información
pertinente no se penaliza y que seguir un contexto concordante tampoco se premia por sí solo; que no reevaluar no es
por sí solo desempeño insuficiente; que las dos direcciones tienen pacientes reales y no falta ninguna; que el
criterio retirado se conserva literal con su motivo; la regla vigente con su control positivo de inversión; la
separación entregado/uso con sus tres no-inferencias; y que esta capa no toca nada).
