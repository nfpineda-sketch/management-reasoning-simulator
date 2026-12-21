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
