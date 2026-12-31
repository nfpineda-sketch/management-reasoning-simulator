# Fase 3 · Casos candidatos orientados a las competencias de decisión

**Fecha:** 2026-12-21 · **Rama:** `phase-3-competency-cases`, desde `3046e22`
(`phase-2-amendment-5-common-mechanisms`) · **Filas:** FD-CURR-07 a FD-CURR-13 · **Deuda:** `TD-198`

Continúa el ciclo de `phase-3-curriculum-cases-2` (FD-CURR-01 a 06, `docs/PHASE3_CURRICULAR_CASE_HARDENING.md`),
que midió las 132 combinaciones y halló que **ningún caso del banco declara una oportunidad para ninguna de las
once competencias de decisión**. Esa medición no se repite aquí y **no cambió**: en esta línea **no se añadió ningún caso al
banco**.

Esto **no aprueba ningún marco**, **no declara ninguna oportunidad**, **no genera ningún caso** y no cambia lo que
ve el residente. **Ninguna lectura curricular aparece en pantalla**, **el piloto con residentes sigue pospuesto** y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No se tocaron `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`.

## 1 · Qué es un candidato, y qué no es

Un **candidato** declara, para una competencia en un contexto clínico: la decisión clínica que el encuentro obliga
a tomar, qué parte de la competencia ese encuentro puede realmente mostrar, por qué la oportunidad es real contra
lo que el simulador ya modela, y un **encuentro de prueba** en la forma de eventos del propio encuentro, para que
la **lectura** pueda medirse de extremo a extremo.

Lo que un candidato **no** lleva, y nunca se junta en una sola cosa:

| Falta | Quién la resuelve | Medido en |
|---|---|---|
| La **firma docente** de la oportunidad | una persona docente, caso por caso | `observation_opportunities.verify_block` rechaza cada declaración propuesta, por eso y sólo por eso |
| La **autoría clínica** del caso | quien escribe el caso, o el paso de generación aparte | **12** campos del constructor real (`clinical_cases._case`) |
| La **revisión curricular** | una persona, con el documento delante | `case_pipeline.CURRICULAR_REVIEW_PASSED` |
| La **validación clínica** | una persona clínica, por la revisión del catálogo | `case_pipeline.CLINICALLY_VALIDATED` |
| Las **dos aprobaciones del marco** | dos decisiones docentes distintas | lectura formativa ≠ instrumento de evaluación; ninguna concedida |
| La **decisión del piloto** | una decisión docente pospuesta | `case_pipeline.PILOT_DECISION`, que no es un estado de la máquina |

Los comportamientos y la evidencia esperada **no se escriben** en el candidato: se derivan del programa declarado y
del léxico que el repositorio ya tiene (`curricular_registry`, `curricular_behaviors.BEHAVIOR_LEXICON`). Un
candidato no escribe currículo.

**Los encuentros de prueba son pruebas.** Sus turnos están autorados: ningún motor los produjo y ningún residente
los escribió. Existen para medir la **lectura** —que la oportunidad declarada se resuelve, que el registro lleva la
evidencia que la declaración nombra y que la capa curricular devuelve evidencia— y no son la fisiología del
candidato ni medicina validada. La única pieza no autorada de cada uno es la que importa: la copia congelada de la
declaración, que produce `evaluation_basis.freeze`, y las palabras de tiempo, que lee el lector congelado.

## 2 · El conjunto: seis, y por qué ésos

**6** candidatos, **6 de 11** competencias y **6 de 12** contextos clínicos, en los tres años de formación. Cada uno
es el **único** miembro que demuestra su propia pieza del flujo; si se quita, esa pieza deja de estar demostrada.

| Candidato | Competencia · año · contexto | La pieza que demuestra |
|---|---|---|
| `CC-R1-04-PULMONARY-EDEMA` | R1-04 · 1 · edema pulmonar | El camino entero una vez, con los tres comportamientos cayendo en **tres campos distintos** del registro: la expectativa declarada, las órdenes, y la reevaluación con su tiempo. |
| `CC-R2-01-GI-BLEED` | R2-01 · 2 · hemorragia digestiva | Un comportamiento ligado a la vez a una ruta de **evidencia** y a una de **contexto**: la integración propia del residente se reporta aparte de las observaciones que el encuentro le puso delante, y el contexto nunca cuenta como la conducta. |
| `CC-R1-06-HYPOGLYCEMIA` | R1-06 · 1 · hipoglucemia | Una competencia cuyos comportamientos **no** son todos observables: dos son huecos de reflexión declarados. La oportunidad se declara **sólo** para el componente observable y los dos huecos siguen no evaluables. Declarar no vuelve observable un hueco. |
| `CC-R3-01-BRADYCARDIA` | R3-01 · 3 · bradicardia | Que **una oportunidad nunca es una demostración**: la oportunidad se declara, el residente no expresa el beneficio y el daño esperados, y la lectura devuelve «no observado pese a la oportunidad». Único candidato del año 3. |
| `CC-R2-04-PULMONARY-EMBOLISM` | R2-04 · 2 · embolia pulmonar | Las **tres ligaduras nuevas** del léxico del 2026-12-21 (`expected_by_resident`, `reasoning.rationale`, `reasoning.preservation_goal`), que ningún caso había ejercitado. También declara un **`no`** razonado para una segunda competencia. |
| `CC-R2-03-ACS` | R2-03 · 2 · síndrome coronario | La **otra** clase de hueco, y el punto más agudo: el encuentro **sí** entrega el contexto de casos recientes que el comportamiento pide —`encounter_framing` lo mide— y el comportamiento **sigue** no evaluable, porque el registro no tiene campo para la comparación. Declarar más no lo cierra; un campo del registro sí. |

Las cinco competencias que **no** están en el conjunto se nombran con su razón, porque el conjunto es una elección
y no una muestra: `R1-03`, `R1-05`, `R1-07`, `R2-02` y `R2-05` leen los mismos cuatro espacios del registro, de la
misma manera, que alguno de los seis ya ejercita. La primera a escribir después es `R1-05`, porque su frase de
oportunidad —una observación posterior que desafía la primera explicación— es la que más familias pueden ofrecer.

## 3 · El flujo cierra, medido eslabón por eslabón

Cada eslabón pasa por el módulo que lo posee, y ninguno se vuelve a implementar aquí:

    comportamientos   curricular_registry / curricular_behaviors   (los del currículo, ligados o un hueco)
    declaración       observation_opportunities.verify_block        (el verificador del repositorio)
    congelado         evaluation_basis.freeze                      (lo que la copia DENTRO del encuentro)
    oportunidad       observation_opportunities.resolve            (la única compuerta, sobre la copia congelada)
    registro          clinical_trace.read                          (sin modelo, sin reloj, sin azar)
    lectura           curricular_behaviors.read                    (cuatro estados, ninguno un puntaje)

Medido el 2026-12-21 sobre `3046e22`:

| Medición | Valor |
|---|---|
| Candidatos · competencias · contextos | **6** · **6 de 11** · **6 de 12** |
| Niveles de formación cubiertos | 1, 2 y 3 |
| Comportamientos declarados · ofrecidos · fuera de la declaración | 18 · 15 · 3 |
| Rutas del registro que las declaraciones nombran | 8, todas campos reales de un paso |
| Turnos de prueba | 10 |
| Estados alcanzados (observado · no observado pese a la oportunidad · no evaluable · información insuficiente) | **12 · 1 · 5 · 3** |

> **2026-12-28 (`TD-556`).** La cifra era **14 · 1 · 3 · 3** y se repuntó a **13 · 1 · 5 · 2** porque un
> comportamiento del encuentro histórico cambió de estado. No es un conteo que se ajusta: en un encuentro que
> **no registró razonamiento ninguno**, `R2-04·b3` se lee `OBSERVED` porque lee `priority` y `action.orders`,
> que existen aunque el residente no haya expresado nada. Es la misma degeneración que `TD-250` midió el
> 2026-12-22 y cuya regla conjuntiva quedó **medida y no adoptada**, a la espera de decisión docente;
> adoptarla aquí sería elegirla en silencio. `test_k6c` deja el defecto medido y visible.

> **2026-12-31 (`TD-1050`).** La cifra pasa a **12 · 1 · 5 · 3**, y los dos párrafos de abajo se conservan tal cual
> porque son el registro de lo que se midió cada día. Lo que cambió, medido y no ajustado: **un** comportamiento,
> `R3-01·b2`, pasó de `OBSERVED` a `NOT_ASSESSABLE_IN_THIS_ENCOUNTER`. La causa es declarada y ajena a esta página:
> el 2026-12-30 la línea de currículo y Management Trace implementó la tercera afirmación del mandato —«registrar una
> decisión o una reevaluación no demuestra que el residente comprende sus consecuencias»— **derivando** el conjunto
> débil de las propias declaraciones del repositorio, en vez de añadir dos nombres a una lista escrita a mano, y midió
> su efecto: 30 vinculados y 3 huecos → 29 y 4, con `R3-01·b2` como el único comportamiento que se mueve y con la
> consecuencia material, declarada por esa línea, de que la equifinalidad de `R3-01` **deja de demostrarse entera**
> (2 de 3). Bajar aquí es otra vez el efecto buscado: lo que la lectura decía antes era que el registro mostraba
> comprensión donde sólo mostraba que algo quedó registrado. La suma de los cuatro estados no se movió (21), los
> cuatro siguen alcanzados y **ninguno es un puntaje**.

> **2026-12-29 (`FD-GREEN-31`, `FD-GREEN-34`).** La cifra pasa a **13 · 1 · 4 · 3**, y el párrafo de arriba se
> conserva tal cual porque es el registro de lo que se midió ese día. Lo que cambió, medido y no ajustado:
>
> - **El defecto que describe quedó CERRADO.** La decisión docente del 2026-12-28 sobre `TD-250` separó los campos
>   **exigidos** de los corroborantes (`observation_kinds`, `requirement_of`), así que `R2-04·b3` ya **no** se lee
>   `OBSERVED` en el encuentro sin razonamiento: se lee `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` **nombrando** la clase de
>   observación que pretende y por qué una orden no la sirve. El vínculo no se tocó. `test_k6c` ya no deja el
>   defecto visible: comprueba que está cerrado, **y que el otro lado sigue encendido** --el mismo campo de
>   razonamiento sí observa en la hemorragia digestiva--, porque un cierre que viniera de una lectura rota apagaría
>   los dos lados.
> - **Un comportamiento pasó de «no evaluable» a «información insuficiente»**, y es `R2-03·b2`. El trabajo del
>   encuadre (versión `CT-4` del registro) le dio al registro una ranura propia, `framing_use`, para el **uso** que
>   el residente hizo del material --el material sigue en `context`, y ninguna ruta las junta--. Así que ya no es
>   «no hay campo donde ponerlo» sino «el campo existe y el registro no lleva nada»: es **oportunidad no ofrecida**,
>   porque ningún llamador entrega todavía las respuestas de esas casillas, y **no** una omisión del residente.
> - **Las clases de hueco alcanzadas siguen siendo 2 de 3**, pero ya no son las mismas dos: `GAP_AUTHORED_FRAMING`
>   desapareció del conjunto porque el encuadre **cerró** sus dos huecos, y la clase que entró es la de los campos
>   de otra clase de observación. La clase sigue declarada y sus dos huecos retirados siguen diciendo qué los cerró.
>
> La suma de los cuatro estados no se movió (21), ninguno de los cuatro dejó de alcanzarse y **ninguno es un
> puntaje**.
| Reglas de oportunidad alcanzadas | `declared` y `transition_fallback` |
| Estados de oportunidad declarados | `yes` y `no` |
| Clases de hueco alcanzadas | 2 de 3 |
| Registros con un problema estructural, o con una afirmación del modelo | 0 y 0 |

Los **cuatro** estados se alcanzan, y cada uno viene de una situación real y no de un ejemplo construido para él:
«observado» de los cinco candidatos con evidencia; «no observado pese a la oportunidad» de la expectativa que
`CC-R3-01-BRADYCARDIA` deliberadamente no expresa; «no evaluable» de los tres huecos declarados; e «información
insuficiente» de leer la **misma** declaración contra un encuentro que **no registró razonamiento** —un encuentro
anterior a los espacios de razonamiento—, donde el registro dice que la falta es del runtime y nunca de la persona.

### La contraprueba, sobre un caso real del banco

El hallazgo de FD-CURR-04 se mide donde muerde, con el caso `gi_bleed_57m` y **sin** ninguna declaración de prueba
de por medio: para `R2-01` la oportunidad sale por `transition_fallback`, con estado `not_reviewed` y **no
elegible**, porque ese caso declara sus propios códigos (`C1`, `C3`, `C4`, `C14`, `F1`, `TD1`) y nada para esta
competencia. **No es un defecto de ese caso**: declarar una oportunidad es una decisión docente, caso por caso, y
esta línea no toma ninguna.

## 4 · Hallazgo material: la mitad del tiempo de la reevaluación la lee el encuentro, no el residente

Tres pares (candidato, ruta) de los declarados **no llevan evidencia**, y uno solo es el diseñado:

1. `CC-R3-01-BRADYCARDIA` · `expected_by_resident` — **por diseño**: el residente no lo expresó, y eso es lo que la
   lectura reporta.
2. `CC-R1-06-HYPOGLYCEMIA` · `reassessment.timing` y 3. `CC-R3-01-BRADYCARDIA` · `reassessment.timing` — **un
   hallazgo**. Ese campo es la lectura que el **encuentro** hace de las palabras de tiempo, no lo que dijo el
   residente, y el lector congelado no convierte en palabra de tiempo ni un intervalo recurrente («cada treinta
   minutos durante seis horas») ni una condición («si la frecuencia vuelve a bajar de 40»). El comportamiento
   igualmente queda **observado**, porque la mitad del residente sí está —que es exactamente por qué las dos
   mitades son campos separados—, pero una declaración que nombre `reassessment.timing` como su evidencia esperada
   puede quedarse sin ella por una razón que no tiene nada que ver con la conducta.

**Qué se hizo con esto:** medirlo y declararlo. **Qué no:** tocar el lector, que está congelado y cuyo estado
aceptado es su segundo sucesor. Ampliar lo que el lector reconoce como palabra de tiempo exige una sucesión nueva y
una decisión docente, y esta línea no toma ninguna. Queda como `TD-198`.

## 5 · Lo que haría falta para usar un caso así con residentes

Las seis faltas de la §1, en ese orden, y ninguna se sigue de otra. Además, tres limitaciones de esta línea que se
declaran en lugar de dejarse descubrir:

- **los encuentros de prueba no son encuentros** (§1);
- **ninguna lectura de esta línea llega a una pantalla**: ningún módulo que la aplicación ejecuta importa estos dos
  archivos, y una prueba lo mide sobre el repositorio entero;
- **nada de esta línea se persiste**: `clinical_trace_store` escribe una representación y una interpretación junto
  a un **intento finalizado** de la base de cuentas, y un encuentro de prueba no es un intento; la evidencia se mide
  en memoria y no se toca ninguna fila de ningún encuentro;
- **los candidatos no están en el banco**: la declaración de un candidato se registra donde vive la de un candidato
  del catálogo sólo durante una medición, y se quita después.

## 6 · Lo que esta línea no hizo

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; **sin aprobar ningún
marco** —la lectura formativa y el instrumento de evaluación de competencia siguen siendo dos decisiones distintas
y ninguna está concedida—; **sin promover** Interna / Hospital Medicine, que sigue provisional y no puede leer la
evidencia de ningún encuentro real; sin generar ningún caso ni llamar a ningún modelo; sin puntaje, ranking ni
tabla de posiciones; sin cambiar la puntuación; sin iniciar el piloto; sin PR, merge ni despliegue.

## 7 · Dónde está

- `test_competency_case_candidates.py` — los seis candidatos y el camino determinista (declaración, congelado,
  registro, lectura, contraprueba, encuentro sin razonamiento y lo que falta).
- `test_phase3_competency_cases.py` — la demostración: 46 pruebas.

Ambos se llaman `test_*` a propósito: las dos guardas que cuentan los módulos raíz de la aplicación —el conteo del
registro sellado de `test_phase3_tone_review_records.py::test_c2` y el aislamiento de
`test_shadow_core_isolation.py`— excluyen ese prefijo, y un módulo que sólo tiene pruebas de desarrollo y no lo
importa ningún módulo del runtime pertenece a ese lado de la línea. Ninguno importa nada de `clinical_core`.
