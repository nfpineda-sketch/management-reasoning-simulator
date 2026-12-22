# El currículo orienta, no coteja: medición en las dos direcciones (2026-12-22)

**Estado: medición. Ningún marco aprobado, ninguna oportunidad declarada, ningún parámetro elegido, nada
persistido.** Rama `phase-3-curriculum-generation`. Decisiones propuestas: `FD-CURR3-01` a `FD-CURR3-06`.
Arnés: `test_curricular_strategy_space_analysis.py`. Pruebas: `test_curricular_strategy_space.py` (**28**, verdes).

Encargo del 2026-12-22: *«El currículo debe orientar qué oportunidades clínicas buscamos generar y qué evidencia
esperamos capturar. No debe convertir cada encuentro en una lista rígida de conductas obligatorias»*, y debe
*«permitir diferentes estrategias de manejo clínicamente justificables»*. Con la instrucción expresa de que esté
**comprobado** que no degenera, **con controles en las dos direcciones**.

---

## 0 · La respuesta, en cuatro frases

**Dos manejos distintos y defendibles dan evidencia de la misma competencia, y los manejos son de verdad
distintos.** Sobre los cuatro caminos que las personas docentes propusieron como `REASONABLE` para la misma
llegada de una hemorragia digestiva, las tres competencias medidas leen **3 de 3** comportamientos `OBSERVED` en
los cuatro, con **4 secuencias de órdenes distintas** y **2 conjuntos distintos** de clases de orden.

**Y la lectura no es un sello.** Con el **mismo** manejo y el razonamiento no expresado, **dos** de los tres
comportamientos cambian de estado en cada competencia, y quitar **una sola** ranura mueve exactamente el
comportamiento que la lee. Sin esta segunda mitad, la igualdad de arriba no probaría nada.

**La degeneración por la acción no existe en el léxico, y se mide en su origen.** Los **11** campos que el léxico
puede nombrar son campos de un paso del registro; **ninguna** frase del léxico nombra un fármaco de los que el
motor modela, **ningún** vínculo apunta a una orden concreta y **ninguna** frase nombra una secuencia.

**Hay una degeneración, y es la contraria: atribución de más.** **Tres** comportamientos quedan `OBSERVED` con el
mismo manejo y **nada** expresado, por evidencia que viene sólo de `action.orders`. No es un cotejo: es leer como
conducta del residente lo que hizo el encuentro. `TD-250`.

---

## 1 · Qué podría degenerar, y por qué son dos cosas

| | cómo degeneraría | qué se mediría |
|---|---|---|
| **por la acción** | si la evidencia de una competencia dependiera de qué órdenes se escribieron, un manejo defendible distinto quedaría sin evidencia por haber elegido otra conducta igual de válida | que manejos distintos lean igual |
| **por la vacuidad** | si la lectura diera `OBSERVED` pase lo que pase, la igualdad anterior sería el mismo sello en todo | que el mismo manejo, sin razonamiento expresado, lea distinto |

Las dos hacen falta. Una sola de ellas se satisface con una capa inútil o con una capa rígida.

## 2 · De dónde salen los manejos (no se inventa ninguno)

Los **diez caminos A–J** que el repositorio ya declara para la misma llegada
(`test_gi_management_trace_paths.PATHS`, `FD-MTRACE-01` a `10`, ratificados como `GI_MANAGEMENT_TRACE_V1` con
`ACCEPT_WITH_LIMITATION` 10), con la categoría que las personas docentes propusieron:

| categoría | caminos | en la medición |
|---|---|---|
| `REASONABLE` | A, B, D, E | los cuatro que se comparan |
| `TEMPORIZING` | C, G | C entra sólo en el control del orden de las acciones |
| `INCOMPLETE` | F, J | no entran |
| `CLEARLY_NONBENEFICIAL` | H, I | no entran |

Una prueba comprueba que los textos de los caminos **no están copiados** en el arnés: se leen.

**El ancla real.** El encuentro de desarrollo ya publicado (`clinical_trace_example`, dos turnos) **es** el camino
`B`, turno por turno: la medición lo comprueba y nombra a `A` como lo que es, un **prefijo** de `B`, no un segundo
ancla.

## 3 · Qué es una sonda de lectura, y qué no es

Una sonda es una secuencia de eventos `management_trace_v1` construida para medir **la capa de lectura**:

- el texto de cada turno es el del camino declarado, **literal**;
- las **órdenes las produce el lector real y congelado** (`family_parser.parse_family_actions`): una prueba
  compara clase por clase lo que lleva la sonda con lo que el lector lee de ese texto;
- las órdenes llevan `fate = None`: una sonda **no ejecuta nada**, y decir «ejecutada» sería afirmar algo que no
  ocurrió;
- **no lleva fisiología**: sin estado observable, el registro dice `UNKNOWN` en cada campo de estado, y los
  comportamientos que leen lo que produjo el encuentro quedan fuera de la equivalencia **por construcción** — y
  esa exclusión se mide, para que no sirva de escondite.

Una sonda **no es un encuentro**: no se persiste, no entra en ninguna revisión docente, no cuenta para ninguna
retención y ninguna pantalla la importa. El camino `H` (no tratar) **no** produce sonda: se rechaza, porque
convertir «no hay texto» en «no ordenó nada» sería inventar conducta.

## 4 · Dirección 1 · manejos distintos, misma evidencia

| competencia | comportamientos `OBSERVED` en los cuatro manejos | conjuntos de órdenes distintos | secuencias distintas |
|---|---|---|---|
| `R1-04` · anticipar y comprobar el efecto de una intervención | 3 / 3 | 2 | 4 |
| `R2-01` · distinguir presión, flujo y perfusión | 3 / 3 | 2 | 4 |
| `R3-01` · elegir la acción siguiente desde la respuesta observada | 3 / 3 | 2 | 4 |

Las secuencias de clases de orden de los cuatro manejos:

| manejo | secuencia leída por el lector real |
|---|---|
| `A` | fluid · blood · reassessment |
| `B` | fluid · blood · reassessment · **norepinephrine** · reassessment |
| `D` | … · norepinephrine · reassessment · **norepinephrine** · reassessment |
| `E` | … · norepinephrine · reassessment · norepinephrine · reassessment · **norepinephrine** · reassessment |

Y **leer igual no es leer lo mismo**: la evidencia concreta de cada manejo es suya, y la medición lo comprueba
comportamiento por comportamiento.

### 4.1 · Qué varía entre las sondas, y qué no — la frontera exacta de lo que esto sostiene

| campo | valores distintos entre los cuatro manejos |
|---|---|
| clases de orden (secuencia) | **4** |
| `management_priority` | **4** (la que cada paso del camino declara) |
| `problem_representation` | **1** |
| `expected_effect` | **1** |
| `reassessment_target` | **1** |

El modelo del problema y la expectativa son **los mismos a propósito**: si también variaran, no se podría decir si
la igualdad viene de las órdenes o de las palabras. Por eso la afirmación que esta medición sostiene es
exactamente **«la lectura no depende de qué órdenes se escribieron»**, y nada más amplio. **Que un residente que
exprese un modelo del problema distinto dé evidencia del mismo comportamiento es otra pregunta, y aquí no se
contesta.** La variación viaja **junto al veredicto** (`what_varies`), no en una nota al pie, y una prueba lo
comprueba.

**El orden de las acciones tampoco decide.** `B` da volumen y luego vasopresor; `C` da vasopresor primero y volumen
después. Mismo material, otro orden: los tres comportamientos de `R1-04` leen el mismo estado en los dos.

## 5 · Dirección 2 · la lectura no es un sello

Con el **mismo** manejo y el razonamiento **no expresado**:

| competencia | comportamientos que cambian de estado | con una sola ranura quitada |
|---|---|---|
| `R1-04` | `b2`, `b3` | sin `reassessment_target` cambia **sólo** `b2` |
| `R2-01` | `b1`, `b3` | — |
| `R3-01` | `b1`, `b3` | — |

Y el estado distinto **no se dice con palabras de juicio**: el detector no encuentra ninguna en el estado, en su
explicación ni en su significado.

## 6 · Los cuatro signos de una lista de cotejo, y el control positivo

| signo | en la lectura real | en el control positivo |
|---|---|---|
| un puntaje o un cociente sobre los comportamientos | **no** | sí |
| una orden, un fármaco o una secuencia exigidos | **no** | sí |
| un comportamiento declarado obligatorio | **no** | sí |
| una ausencia dicha como un fallo | **no** | sí |

El control positivo (`a_checklist_reading`) es la **misma** lectura convertida a mano en lo que el encargo prohíbe.
Los cuatro signos disparan en él y **ninguno** en la lectura real: un detector que nunca dispara no demuestra nada.

**Dónde se busca un veredicto, y dónde no.** Se declara: en `state`, `why`, `meaning` y `verdict`. Se excluyen
`what_this_is_not`, `what_it_means`, `approval` y las demás negaciones, **porque la capa dice con todas sus letras
que no puntúa**, y un detector que buscara la palabra en todo el texto dispararía justo en la frase que la niega.
Se dice cuáles se excluyen y por qué, en vez de adivinarlo.

## 7 · Hallazgo material · la degeneración contraria

Tres comportamientos quedan `OBSERVED` con **nada** expresado, y los tres por evidencia de `action.orders`:

| comportamiento | clase del problema |
|---|---|
| `R1-04·b1` «States a testable expectation of an intervention» | el vínculo nombra **también** `expected_by_resident`, y el libro de órdenes **solo** lo satisface |
| `R3-01·b2` «Compares that action with monitored reassessment using the actual response» | igual |
| `R2-01·b2` «Proposes a mechanism and an action directed at it» | el vínculo nombra **sólo** el libro de órdenes |

Son **dos** problemas distintos, no uno: `curricular_behaviors.classify` da `OBSERVED` con evidencia en
**cualquiera** de los campos vinculados; donde uno de ellos es el libro de órdenes, haber ordenado algo basta.

**La alternativa está medida y no adoptada.** Con la regla **conjuntiva** —evidencia en todos los campos
vinculados— cambiaría `R1-04·b1`. No se adopta aquí: cambiarla movería los conteos publicados de comportamientos
vinculados y de huecos. Es una **decisión docente** (`TD-250`).

## 8 · Las seis dimensiones del encargo, y la que no tiene campo

| dimensión | campo del registro |
|---|---|
| la información disponible en cada momento | `available_information.visible_at_the_decision`, `.results_pending`, `.static_results_reported` |
| las hipótesis del residente | `reasoning.problem_representation` |
| las prioridades clínicas | `priority` |
| la evolución fisiológica | `observed.changes`, `observed.events`, `state_after` |
| la incertidumbre | `available_information.inconsistencies`, `.results_pending` |
| **la adaptación ante nueva información** | **ninguno** |

La sexta no tiene campo y **no por descuido**: es una relación **entre** pasos, y un criterio de esta capa sólo
puede nombrar campos de **un** paso. Se mide aparte, como serie y como evidencia: `adaptation_series` recorre
hipótesis → decisión → expectativa → respuesta → reevaluación → nueva decisión de un paso al siguiente, con cinco
estados (`NOT_EXPRESSED_IN_EITHER`, `EXPRESSED_ONLY_BEFORE`, `EXPRESSED_ONLY_AFTER`, `RESTATED_UNCHANGED`,
`RESTATED_DIFFERENTLY`) que **no son grados**. Sobre el encuentro real: una transición, hipótesis
`RESTATED_UNCHANGED`, con lo que el encuentro mostró en medio (sistólica 88 → 94, frecuencia 124 → 117, relleno
5 → 3,9 s). **Que una hipótesis no cambie no es rigidez, y que cambie no es buen razonamiento: lo lee una persona.**

## 9 · Lo que esta medición **no** dice

- **No dice que los cuatro manejos sean igual de buenos.** Que den evidencia de la misma competencia dice que la
  capa observa el razonamiento y **no** la calidad clínica. Quien juzgue necesita el cuadro clínico al lado, y eso
  es lo que la revisión docente de trayectorias ya hace.
- **No aprueba ningún marco** ni declara ninguna oportunidad.
- **No mide un encuentro real más que el ancla**: las sondas no lo son, y lo dicen en cada resultado.
- **No cierra el hallazgo de la §7**: lo nombra y mide la alternativa.

## 10 · Lo que no se tocó

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); sin IA; sin puntaje, ranking ni tabla de posiciones; sin
cambiar lo que ve el residente; sin persistir nada; sin iniciar el piloto.
