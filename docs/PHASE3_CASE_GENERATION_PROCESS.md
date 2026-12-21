# Proceso de generación de casos basado en competencias

**Fecha:** 2026-12-19 · **Decisiones:** FD-CASE-01 · **Módulos:** `curricular_program.propose` (la
especificación) y `case_pipeline` (el camino) · **Estado:** diseño implementado como **máquina de estados**; la
generación en sí **no está autorizada** y no se hizo.

---

## 1. El camino, y por qué es un camino y no una función

Un caso que permite observar una competencia no es un artefacto: son cuatro cosas que responden personas
distintas, y ninguna implica la siguiente.

| # | Estado | Qué afirma | Quién lo responde |
|---|---|---|---|
| 1 | `SPECIFIED_FROM_A_COMPETENCY` | qué debe poder observarse: competencia, nivel, contexto clínico, comportamientos, los campos del registro donde aparecerían **y la oportunidad de observación** (§1.1) | **nadie**: se deriva de forma determinista, sin modelo |
| 2 | `DRAFTED_BY_THE_SEPARATE_GENERATION_STEP` | que existe un borrador con narrativa, hallazgos y fisiología | el **paso aparte** de generación, que usa un modelo de lenguaje y **no está autorizado aquí** |
| 3 | `CURRICULAR_REVIEW_PASSED` | que el caso **sí** permite mostrar los comportamientos declarados y que **declara su propia oportunidad** | una persona docente |
| 4 | `CLINICALLY_VALIDATED` | que la medicina es correcta: hallazgos, curso y fisiología | una persona clínica, por la revisión del propio catálogo |
| 5 | `APPROVED_FOR_DEVELOPMENT_USE` | que el caso puede usarse **en desarrollo** | decisión docente, con las dos revisiones ya pasadas |

**Ningún estado habilita el uso con residentes.** Eso exige además la decisión del piloto, que sigue pospuesta:
`usable_with_residents()` devuelve falso en **todos** los estados, y una prueba lo exige.

## 1.1 El eslabón que faltaba: la oportunidad de observación (2026-12-21)

La cadena pedida es **competencia → comportamiento observable → oportunidad de observación → especificación**, y
el tercer eslabón no estaba: la especificación nombraba el **vocabulario** con el que un caso declara su
oportunidad y no decía nada de las oportunidades que **ya existen**.
`curricular_program.observation_requirements(programa, competencia, family=...)` lo cierra con tres cosas que ya
vivían en el repositorio, y viaja dentro de la especificación como `observation_opportunity`:

| Qué responde | De dónde sale |
|---|---|
| por qué **regla** un encuentro puede tener esa oportunidad: el encuentro generado para el desafío, la declaración congelada **con** el encuentro, o la transición | `observation_opportunities` (DF-1) |
| qué declara hoy **cada caso** de ese contexto clínico para esa competencia | `case_assessment_bank.CASES[...]["objectives"]` |
| qué parte del **encuadre entregado** nombra la propia oportunidad, y cuáles de esos casos lo entregan | `encounter_framing` (`docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md` §9) |

Lo que midió al correrlo sobre el programa de referencia: **ningún caso del banco declara hoy una oportunidad para
un desafío de decisión** —se dice, no se supone—, y para R1-07 **1 de los 6 casos** de la familia `acs` entrega la
impresión de entrega que su oportunidad nombra.

**No declara ninguna oportunidad.** Entrega la evidencia para decidirla; la declaración es una decisión docente,
caso por caso, y este paso no la toma. Una competencia que no es objetivo de este repositorio —el programa de la
prueba de adaptabilidad, por ejemplo— no rompe nada: lo dice (`None` en las tres respuestas) y sigue.

## 2. Los requisitos de cada paso, que son su evidencia

| Paso | Qué debe quedar registrado |
|---|---|
| borrador | el **origen** (`bank`, `composition` o `ai_proposal`, el vocabulario del propio catálogo) y su identificador |
| revisión curricular | quién revisó, la **decisión** (`approved` / `changes_requested` / `rejected`, las del catálogo), **exactamente** los comportamientos que la especificación pidió, y la **oportunidad declarada** con los tres campos que este repositorio exige: `rationale`, `observable_component`, `expected_evidence` |
| validación clínica | quién validó, la decisión y la configuración del catálogo revisada |
| aprobación | quién aprobó |

Una decisión que no es `approved` **deja el caso donde está**, con su motivo; no hay forma de saltarse un paso ni
de avanzar dos: el único estado disponible es el siguiente.

## 3. Requisitos de validación, explícitos

**Curricular** — responde: ¿este caso deja mostrar *estos* comportamientos?
1. Los comportamientos confirmados son **exactamente** los de la especificación (ni menos, ni otros).
2. El caso declara su oportunidad con los tres campos, de modo que
   `observation_opportunities.resolve` pueda decidir por encuentro, como ya lo hace.
3. Los comportamientos que la especificación marcó como **no observables todavía** siguen marcados: una revisión
   no los convierte en observables.

**Clínica** — responde: ¿la medicina es correcta?
1. Pasa por la revisión del catálogo que este repositorio ya tiene, con su decisión y su nota.
2. La configuración revisada queda identificada, para que la validación esté atada a lo que se validó.
3. **Va antes** de cualquier uso, incluso de desarrollo: un caso curricularmente adecuado y clínicamente no
   validado no avanza.

## 4. Lo que falta para que el paso 2 exista

- **Autorización** del paso de generación (usa un modelo de lenguaje; hoy no está autorizado).
- Qué entra en el prompt de ese paso: la especificación es determinista y ya lo acota —competencia, nivel,
  contexto, comportamientos y campos del registro—, pero **qué más** puede ver el modelo, y qué nunca, es una
  decisión.
- Dónde se guarda el borrador y bajo qué contrato de versionado.
- Si el borrador puede partir de una **composición** del catálogo en lugar de un modelo: el vocabulario del
  catálogo ya admite ese origen, y esa vía no usa IA.

## 4.1 Lo que sí es verificable hoy, medido

La especificación es una **función determinista** de sus entradas: dos llamadas con la misma competencia, el mismo
nivel y el mismo contexto dan los mismos bytes, y una prueba lo compara. No lleva narrativa, ni hallazgos, ni
fisiología: nombra los casos que ya existen y **no copia ninguno** (una prueba compara cada presentación y cada
hallazgo de la familia contra la especificación). Un hueco declarado viaja hasta ella con su motivo, su clase y qué
lo cerraría, y la revisión curricular confirma **exactamente** los comportamientos que pidió: un hueco colado entre
los confirmados **no pasa la compuerta**.

`test_case_specification_flow.py`, cinco pruebas: la cadena entera y su determinismo; que el eslabón nuevo informa
y no declara; que un hueco llega con su motivo y no se convierte en observable; que la especificación se detiene
antes del caso y antes del residente; y que nada de la cadena puntúa.

## 5. Lo que este diseño no hace

- No genera, no revisa, no valida y no aprueba: registra qué paso ocurrió, con quién y cuándo, y se niega a
  saltarse uno.
- No toca la fisiología, el catálogo de casos, la puntuación ni ninguna autoridad.
- No habilita ningún caso para residentes.

---

## 6. Cuándo una especificación está COMPLETA (2026-12-21)

El camino tenía estados y no tenía una respuesta a la pregunta más simple: **¿esta especificación está
terminada?** `case_pipeline.start` exigía el esquema y al menos un comportamiento, así que un diccionario con esas
dos claves —sin competencia, sin documento, sin nivel y sin oportunidad— entraba al oleoducto y viajaba hasta el
último estado. La revisión curricular habría tenido que confirmar comportamientos sin ver qué competencia, de qué
documento, a qué nivel: una revisión que no ve lo que revisa no es una revisión.

`case_specification.completeness` lo define, y lo define **por quién consume cada campo**, no por gusto:

| Campo exigido | Qué paso posterior lo consume |
|---|---|
| `competency` | la revisión curricular, que responde si el caso deja mostrar **esa** competencia |
| `document` | la revisión curricular, que no puede confirmar una competencia cuyo documento nadie verificó |
| `training_level` | la revisión curricular: el mismo comportamiento se lee distinto en niveles distintos |
| `clinical_context` | la validación clínica, que valida la medicina de esa familia |
| `behaviors_to_observe` | `case_pipeline.advance(CURRICULAR_REVIEWED)`, que confirma **exactamente** éstos |
| `behaviors_that_cannot_be_observed_yet` | la revisión curricular, para que un hueco no se confirme como observable |
| `observation_opportunity` | la revisión curricular, que comprueba que el caso declara su propia oportunidad |
| `the_case_must_declare` | `case_pipeline.advance(CURRICULAR_REVIEWED)`, que rechaza una declaración sin los tres campos |

Un campo **presente y vacío** se distingue de un campo **ausente**, y los dos faltan. La lista de
`when_yes` tiene que ser la de `observation_opportunities`: una reescritura no pasaría la compuerta después, así
que no completa la especificación ahora.

**Los dos estados, y lo que alcanza.** `INCOMPLETE_SPECIFICATION` no inicia un oleoducto y la negativa **nombra los
campos**. `COMPLETE_SPECIFICATION_NOT_A_CASE` alcanza exactamente `SPECIFIED_FROM_A_COMPETENCY`, el **primero** del
oleoducto y ni un paso más. `usable_with_residents` sigue siendo falso en los cinco estados y en el propio informe
de completitud, y una prueba lo mide en todos.

## 7. Qué falta de verdad para escribir un caso ejecutable, medido

`case_specification.executable_case_gap` no responde en abstracto: lee la **firma real** del constructor con el que
están hechos los 31 casos del banco (`clinical_cases._case`) por introspección, de modo que el informe no puede
quedar desfasado del código —un argumento nuevo aparece aquí solo—. Son **15 argumentos obligatorios**, en tres
clases que no son grados de una escala:

| Clase | Cuántos | Cuáles |
|---|---|---|
| `SUPPLIED_BY_THE_SPECIFICATION` | **1** | `family` |
| `CONSTRAINED_BY_THE_SPECIFICATION_BUT_NOT_SUPPLIED` | **2** | `identifier` (la convención de nombres de la familia) y `actions` (el conjunto `definitive_actions_modelled`, leído de los propios casos) |
| `NEEDS_CLINICAL_AUTHORSHIP_THE_SPECIFICATION_CANNOT_DERIVE` | **12** | `age`, `sex`, `comorbidities`, `presentation`, `history`, `examination`, `observable`, `investigations`, `diagnosis`, `findings`, `focus`, `questions` |

Cada uno dice **dónde viviría su valor**, con módulo y ruta —`clinical_cases.<caso>['patient']['age_years']`,
`clinical_cases.<caso>['faculty']['discriminating_findings']`, `clinical_cases._observable(...)`—, y una prueba
resuelve cada una de esas rutas contra un caso real del banco: **ningún nombre de campo está inventado**.

**Y la fisiología, dicha así.** Para las **doce** familias que `clinical_cases.FAMILIES` declara, la fisiología
existe: `family_engine` ya la corre, y un caso nuevo de una de ellas **no necesita fisiología nueva**, sólo el
contenido clínico de arriba. Para cualquier otra, el informe dice que **la fisiología no existe en este simulador**
y que el caso no se puede escribir hasta que `family_engine` la modele, que es trabajo de fisiología y otra
autorización. El propio puente rechaza antes un contexto fuera de las doce.

## 8. Qué del catálogo existente puede satisfacer una especificación

`case_specification.catalogue_satisfaction` lo mide caso por caso y no mezcla dos cosas distintas: si el caso
**declara** la oportunidad que esa competencia necesita (`case_assessment_bank`, que es lo que
`observation_opportunities.resolve` lee) y si **entrega** el encuadre que la propia frase de la oportunidad nombra
(`encounter_framing`). Medido sobre R1-07 en la familia `acs`: de los **6** casos, **0** declaran la oportunidad y
**1** (`acs_54m_inferior`) entrega la impresión de entrega. Veredicto
`NO_EXISTING_CASE_SATISFIES_IT_TODAY`: entregar el encuadre es **evidencia para una decisión docente**, no una
declaración, y el informe lo dice en el motivo de ese caso.

## 9. El puente completo, determinista y con digesto

`case_specification.bridge(programa, competencia, training_level=…, family=…)` entrega en una llamada la
especificación, su **digesto** (`sha256` sobre sus bytes canónicos), su completitud, el hueco hasta un caso
ejecutable y la satisfacción del catálogo. **Sin IA, sin azar y sin reloj**: dos corridas dan los mismos bytes y el
mismo digesto, y cambiar el nivel de formación cambia el digesto. Lo de «sin IA» se **mide** en un proceso aparte
—qué módulos carga de verdad una corrida—, no se afirma; `random` sí queda cargado porque `curriculum.py` lo
importa al nivel del módulo, así que lo que sostiene el determinismo es la igualdad de bytes y una comprobación
estática de lo que estos dos módulos importan, no la ausencia del módulo.

**Lo que nada de esto hace:** no escribe un caso, no declara una oportunidad, no aprueba un marco, no puntúa y no
llega a ningún residente. `usable_with_residents` es falso en todo estado, por código y no sólo por prosa.

### Verificación

`test_case_specification_completeness.py`, seis pruebas: la completitud y quién consume cada campo; que la
incompleta no inicia un oleoducto y que ningún estado habilita el uso con residentes; el determinismo, el digesto y
lo que la corrida carga; el hueco medido contra la firma real y cada ruta resuelta contra un caso del banco; qué
puede satisfacer el catálogo, caso por caso; y que nada puntúa, nada escribe un caso y una familia no modelada se
declara como tal.
