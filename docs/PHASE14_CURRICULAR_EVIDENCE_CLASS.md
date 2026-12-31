# Fase 14 · Toda ruta de vinculación curricular respeta la clase de evidencia (`TD-842` resuelta)

**Fecha:** 2026-12-31 · **Decisión:** `FD-EVIDENCE-01 (2026-12-31)` · **Capa:** `CURRICULAR_EVIDENCE_CLASS_V1`

La contradicción era ésta: dos capas respondían distinto a la misma pregunta --«¿este comportamiento tiene evidencia en el registro?»-- sobre el **mismo** comportamiento. `curricular_behaviors.requirement_of` aplicaba la regla de las clases de observación y `curricular_registry` contaba por ella; `curricular_linkage.link()` contaba uno más, porque `R3-01·b2` le llegaba por una **segunda ruta** --una capacidad declarada-- que no pasaba por esa regla.

La persona docente la resolvió **a favor del criterio más riguroso**, y aceptó por escrito que la cobertura bajara: «Acepto que la cobertura curricular disminuya cuando elimina inferencias injustificadas.» Bajó. Esta página dice cuánto y de qué.

## 1 · La cobertura, ANTES y DESPUÉS

| medida | ANTES | DESPUÉS | delta |
|---|---|---|---|
| comportamientos vinculados | 30 | 29 | -1 |
| que alcanzan el registro | 30 | 29 | -1 |
| rutas por una capacidad declarada | 5 | 2 | -3 |
| huecos declarados | 3 | 4 |  |

**La cobertura bajó, y es el resultado esperado.** Es la única dirección en la que esta decisión puede mover el conteo: quita afirmaciones que el registro no sostiene y no añade ninguna.

## 2 · Qué cambia cada comportamiento, y por qué

De los **33**, cambian **3** y no cambian **30**.

| comportamiento | ANTES | DESPUÉS | causa |
|---|---|---|---|
| `R3-01·b2` | vinculado sí, alcanza el registro sí, capacidad `RECENT_CASE_CONTEXT` | vinculado no, alcanza el registro no, capacidad `None` | THE_CAPABILITY_MATCHER_ANSWERED_TO_A_VERB, THE_CAPABILITY_ROUTE_DID_NOT_PASS_THROUGH_REQUIREMENT_OF |
| `R1-03·b3` | vinculado sí, alcanza el registro sí, capacidad `RECENT_CASE_CONTEXT` | vinculado sí, alcanza el registro sí, capacidad `None` | THE_CAPABILITY_MATCHER_ANSWERED_TO_A_VERB |
| `R1-04·b3` | vinculado sí, alcanza el registro sí, capacidad `RECENT_CASE_CONTEXT` | vinculado sí, alcanza el registro sí, capacidad `None` | THE_CAPABILITY_MATCHER_ANSWERED_TO_A_VERB |

El motivo de cada uno, en las palabras que la medición deriva de su propia fila:

* **`R3-01·b2`** · «Compares that action with monitored reassessment using the actual response.» — el emparejador anterior le atribuía RECENT_CASE_CONTEXT porque su frase contiene el verbo con que empieza la frase de esa capacidad; su frase no nombra el material de ninguna capacidad; pretende observar CAUSAL_REASONING, REASSESSMENT y ningún campo de esa clase quedó ligado: lo que lleva (reassessment.resident, reassessment.timing, action.orders) es de otra clase, y una capacidad declarada es el material que el encuentro trajo, no evidencia de que la conducta ocurriera.
* **`R1-03·b3`** · «Compares the observed response, in rhythm and perfusion, with the explanation.» — el emparejador anterior le atribuía RECENT_CASE_CONTEXT porque su frase contiene el verbo con que empieza la frase de esa capacidad; su frase no nombra el material de ninguna capacidad.
* **`R1-04·b3`** · «Compares what is observed with what was expected, and uses it for the next decision.» — el emparejador anterior le atribuía RECENT_CASE_CONTEXT porque su frase contiene el verbo con que empieza la frase de esa capacidad; su frase no nombra el material de ninguna capacidad.

Los **30 restantes no se mueven**: su evidencia exigible y su capacidad son las mismas bajo los dos criterios. Que una regla más estricta mueva tres de treinta y tres, y no la tabla entera, es parte de la medición: la regla ya estaba aplicada en dos de las tres capas.

## 3 · Las dos causas, que no son la misma

La discrepancia tenía **dos** causas con sitios distintos, y separarlas importa porque una es un defecto de emparejamiento y la otra es la decisión docente.

### 3.1 · `THE_CAPABILITY_MATCHER_ANSWERED_TO_A_VERB`

`_capability_for` tomaba la primera palabra de la frase de la capacidad (`OPENS[RECENT_CASES].split(' the ')[0]` es «compares») y la buscaba como subcadena. La anterior respondía por una coincidencia de verbo: comparar no es comparar CON el contexto de casos recientes.

Atribuía una capacidad a **3** comportamientos cuyas frases no nombran el material de ninguna: `R3-01·b2`, `R1-03·b3`, `R1-04·b3`. Las rutas por capacidad pasan de **5** a **2**.

Lo reemplaza `encounter_framing.element_named_in`, con las palabras del propio currículo, que es el mismo mecanismo que `curricular_behaviors.classify` ya usaba para los huecos de encuadre. Una sola fuente, no dos.

### 3.2 · `THE_CAPABILITY_ROUTE_DID_NOT_PASS_THROUGH_REQUIREMENT_OF`

`linked` era `bool(evidence) or capability is not None`, y `reaches_the_record` cambiaba la evidencia exigida por los caminos de la capacidad.

Desliga exactamente **1**: `R3-01·b2`. Vinculados 30 → **29**; alcanzan el registro 30 → **29**.

Lo reemplaza `_required_evidence`, una sola definición para todas las rutas del módulo.

**Por qué una capacidad declarada no liga nada.** A declared capability is the material the encounter supplied, not evidence that the resident's conduct occurred. Its record paths are all context paths, which this repository separates from conduct before deciding anything.

## 4 · Las tres capas dan el mismo número

| capa | comportamientos |
|---|---|
| `curricular_registry.bound` | 29 |
| `curricular_behaviors.bound` | 29 |
| `curricular_linkage.linked` | 29 |
| `curricular_linkage.through_the_record` | 29 |
| `curricular_linkage.reaching_the_record` | 29 |

Las cinco cifras salen de **una sola** definición (`curricular_linkage._required_evidence`), de modo que no pueden volver a separarse sin que una prueba lo diga.

## 5 · Las tres inferencias prohibidas, con un control positivo cada una

La decisión nombra tres: «registrar una reevaluación no demuestra automáticamente comprensión, adaptación o equifinalidad». Cada una tiene un control construido con el material que **sí** la producía bajo la regla laxa, sobre comportamientos **reales** del currículo y leído por el lector de verdad. Un detector que nunca dispara no demuestra nada.

| inferencia | material | bajo la regla anterior | bajo esta decisión |
|---|---|---|---|
| `A_RECORDED_REASSESSMENT_DEMONSTRATES_COMPREHENSION` | `R2-01·b3`, reassessment_target | OBSERVED | **NOT_OBSERVED_DESPITE_AN_OPPORTUNITY** |
| `A_RECORDED_REASSESSMENT_DEMONSTRATES_ADAPTATION` | `R1-07·b3`, management_priority | OBSERVED | **NOT_OBSERVED_DESPITE_AN_OPPORTUNITY** |
| `A_RECORDED_REASSESSMENT_DEMONSTRATES_EQUIFINALITY` | `R2-01 (los tres a la vez)`, sólo la reevaluación: las sondas corren con `express=[SLOT_REASSESSMENT]`, con el mismo manejo | NOT_DEMONSTRATED | **NOT_DEMONSTRATED** |

Los tres disparan: `True`. Y **ninguno termina en un fracaso**: `True`.

Ninguno de los estados de la derecha es «fallido». `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` dice que el registro no lleva nada donde estaría; `INSUFFICIENT_INFORMATION` habla del runtime; `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` habla del encuentro. Ninguno habla de la persona.

* **`A_RECORDED_REASSESSMENT_DEMONSTRATES_COMPREHENSION`** — Registró la reevaluación y no expresó el problema. La regla laxa lo leía OBSERVADO desde `reassessment.resident`, que es decir que reevaluar demuestra comprender.
* **`A_RECORDED_REASSESSMENT_DEMONSTRATES_ADAPTATION`** — Expresó una prioridad y ninguna justificación. La regla laxa lo leía OBSERVADO desde `priority`, y su frase pretende observar ADAPTACIÓN, que ningún campo de un paso lleva.
* **`A_RECORDED_REASSESSMENT_DEMONSTRATES_EQUIFINALITY`** — Con sólo la reevaluación expresada, el criterio laxo deja DOS de los tres comportamientos «observados en todas las sondas», que es afirmar que dos manejos distintos sostienen la misma evidencia de competencia cuando lo único que sostienen es haber registrado una reevaluación. Bajo esta decisión quedan 0, y los tres en estados que no juzgan a nadie. El veredicto de la competencia no se mueve: ya era NOT_DEMONSTRATED, porque es conjuntivo sobre los tres.

**Dónde vive la afirmación de equifinalidad, medido.** No en el veredicto de la competencia, que es conjuntivo sobre sus comportamientos y por eso ya decía `NOT_DEMONSTRATED` bajo los dos criterios, sino en la afirmación por **comportamiento**: bajo la regla anterior **2 de 3** quedaban «observados en todas las sondas» desde una reevaluación registrada, y bajo ésta quedan **0**.

## 6 · Qué elimina cada caída

* **linked 30 -> 29 y reaching_the_record 30 -> 29** (`R3-01·b2`) — La inferencia de que un comportamiento que pretende observar razonamiento causal queda observado porque el encuentro declaró la capacidad cuyo material compararía. El material estaba; que la persona dijera algo de él, no.
* **through_a_capability 5 -> 2** (`R3-01·b2`, `R1-03·b3`, `R1-04·b3`) — La afirmación de que tres comportamientos necesitan el contexto de casos recientes. Ninguna de sus frases lo nombra: coincidían en el verbo «compares».

## 7 · Lo que esta resolución NO decide

* **La regla conjuntiva de `TD-250`** sigue medida y **sin adoptar**. El encargo la nombraba como «una ruta que pasa por una capacidad declarada»; medido, no lo es: es otro eje --si un vínculo con varios campos de la **misma** clase exige uno o todos-- y la degeneración que iba a cerrar («tres comportamientos `OBSERVED` por `action.orders` con nada expresado») ya está cerrada desde el 2026-12-28, con **0** filas sobre el árbol de hoy. Su alcance estructural son **10** de los 33. Adoptarla cambiaría conteos publicados por un criterio que esta decisión no nombra.
* **`framing_use.*.words` no está declarado como portador de `CAUSAL_REASONING`** en `curricular_behaviors.EVIDENCE_OF_THE_KIND`, y por eso los dos comportamientos del encuadre quedan vinculados y con su clase causal declarada como no cubierta. No se añadió: decidir que lo que una persona dijo del traspaso es razonamiento causal es una decisión docente, no una reparación.
* **No se añadió ninguna casilla donde el residente diga qué vio.** La deuda abierta en esa dirección (`TD-280`) sigue abierta y sigue siendo decisión docente.
* **Interna y Hospital Medicine siguen `PROVISIONAL`** y fuera de la evidencia de cualquier encuentro real.

---

**Lo que este documento no es.** Ni una aprobación de marco, ni una concesión de etapa, ni una lectura curricular de nadie, ni un puntaje, ni una validación clínica o educativa. Las seis etapas siguen `NOT_GRANTED` y la sexta explícitamente no concedida. No se añadió ninguna casilla ni pregunta al encuentro, las tres capturas siguen **apagadas por omisión** y lo que ve el residente **no cambia**.
