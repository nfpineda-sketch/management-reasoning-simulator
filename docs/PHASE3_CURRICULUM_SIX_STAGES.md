# Las seis etapas del uso de un currículo, separadas por el código (2026-12-22)

**Estado: ninguna etapa concedida, para ningún programa.** Rama `phase-3-curriculum-generation`. Decisiones
propuestas: `FD-CURR3-07` a `FD-CURR3-10`. Arnés: `test_curriculum_stage_ladder_analysis.py`. Pruebas:
`test_curriculum_stage_ladder.py` (**15**, verdes).

Encargo del 2026-12-22: *«Mantén diferenciadas seis etapas … Ninguna se sigue de la anterior por construcción, y
ninguna está concedida. Que el código lo haga imposible, no sólo el documento.»*

---

## 1 · Las seis

| # | etapa | qué pregunta | quién la contesta | ya hecho por |
|---|---|---|---|---|
| 1 | vinculación técnica de competencias | ¿qué campo del registro puede llevar la evidencia de cada comportamiento? | quien construye el puente; es técnica | `curricular_behaviors.bindings_of`, `curricular_program.build` |
| 2 | declaración docente de oportunidades clínicas | ¿qué encuentro ofrece de verdad la oportunidad? | personas docentes, caso por caso | `observation_opportunities.resolve` |
| 3 | revisión curricular | ¿representa lo que el documento oficial pide? | quien responde del programa | paquete preparado, revisión **no hecha** |
| 4 | uso formativo | ¿puede leerse junto a un encuentro, como evidencia que una persona interpreta? | personas docentes | **nada**: hoy no se muestra ninguna lectura |
| 5 | validación educativa | ¿mejora el aprendizaje, medido con residentes? | quien conduce el estudio | **nada**: el piloto está pospuesto |
| 6 | instrumento de evaluación de competencia | ¿puede intervenir en decidir que una competencia se demostró? | la institución | **nada, y no está prevista** |

**No son seis grados de una misma cosa.** La 4 pregunta si una lectura puede *mostrarse*; la 6, si puede
*decidir*. Son preguntas distintas y las contesta gente distinta; por eso la 6 no se sigue de la 5 ni de las cinco
juntas, y así lo dice su propio campo `does_not_imply`.

## 2 · Las cuatro reglas que lo hacen imposible, y cómo se miden

| regla | qué dice | medición | control de la otra dirección |
|---|---|---|---|
| **1 · nada por omisión** | una escalera recién creada responde «no» a las seis | `Ladder()` → 0 concedidas, las seis en `NOT_GRANTED` | los programas existen (2), así que no es «no hay nada que medir» |
| **2 · hace falta una decisión que la nombre** | ni una bandera, ni un campo, ni un estado de documento | una decisión sin `decided_by`, sin su evidencia propia o con fecha mal formada se **rechaza** | con todo lo que exige, se construye |
| **3 · no se salta ninguna** | conceder N exige 1..N‑1 concedidas | los **5** saltos posibles se rechazan y el mensaje dice cuáles faltan | — |
| **4 · tener las anteriores no concede la siguiente** | con 1 a 5 concedidas, la 6 sigue cerrada | ninguna de las seis se abrió con sólo las anteriores | **todas** se abren con su propia decisión |

La regla 4 es la que un documento no puede garantizar, y es la que el encargo subraya. Se mide etapa por etapa, en
las dos mitades: sin su decisión ninguna se abre, **y** con su decisión todas se abren. Si la segunda mitad fallara,
la primera no diría nada sobre la implicación: diría que la escalera no funciona.

Además: una escalera es **inmutable** (conceder devuelve otra), conceder dos veces la misma etapa se rechaza, y una
decisión cuyo alcance nombra otro programa se rechaza.

## 3 · Hallazgo material · dónde la garantía todavía no llega

`curricular_registry.approval_of` lee el campo `approval` del **propio diccionario de programa**. Medido con un
diccionario falsificado (`document_state` verificado y `approval` puesto a mano en
`APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT`):

- en la **escalera**: las seis siguen en `NOT_GRANTED`, porque la escalera **no se lee del programa**;
- en el **registro**: `may_assess_competence(...)` devuelve `True`.

Veredicto medido: `LADDER_REFUSES_A_FORGED_DECLARATION_AND_THE_REGISTRY_FIELD_DOES_NOT`. Esa ruta es anterior a
este trabajo y se **nombra** en vez de repararse en silencio: mientras exista, «el código lo hace imposible» vale
donde se consulta la escalera y **no** donde se consulta ese campo. Reconciliarlos es una decisión docente
(`TD-251`).

## 4 · La correspondencia con los tres niveles que ya existían

Los tres niveles de `curricular_registry` cubren **dos** de las seis etapas:

| etapa | nivel del registro |
|---|---|
| 4 · uso formativo | `APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK` |
| 6 · instrumento de evaluación | `APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT` |
| 1, 2, 3, 5 | **ninguno** |

Por eso la escalera no es un renombre del registro: cuatro de las seis preguntas no tenían dónde vivir.

## 5 · El estado de hoy

Para los **dos** programas declarados (`EMERGENCY_MEDICINE_REFERENCE` e
`INTERNAL_HOSPITAL_MEDICINE_ADAPTABILITY_TEST`): **ninguna etapa concedida**, veredicto
`NO_STAGE_IS_GRANTED_FOR_ANY_DECLARED_PROGRAM`. Y el de Urgencia tiene su documento **verificado** y
`may_read_evidence = True`, así que la respuesta no viene de que falte el documento: viene de que **nadie ha
decidido nada**, que son dos cosas distintas.

**La etapa 2 no es sólo una decisión.** Necesita además que algún caso declare la oportunidad de alguna competencia
del programa, y hoy los dos vocabularios **no se encuentran en ningún código**
(`NO_CASE_OF_THE_BANK_DECLARES_AN_OPPORTUNITY_FOR_ANY_COMPETENCY_OF_THIS_PROGRAMME`, reutilizado de
`case_specification._declared_opportunities`). El banco **sí** declara oportunidades, con su propio vocabulario de
objetivos: no es un defecto de ningún caso.

## 6 · Lo que este módulo no hace

No concede ninguna etapa (`granted_by_this_module: []`), no firma nada, no aprueba ningún marco, no declara
ninguna oportunidad, no puntúa y no escribe nada: las escaleras viven en memoria y mueren con el proceso. Sin tocar
`clinical_core/`, el lector ni ningún registro sellado; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
