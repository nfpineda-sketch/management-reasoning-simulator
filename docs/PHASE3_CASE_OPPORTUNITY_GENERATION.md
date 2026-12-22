# De una competencia a un encuentro con oportunidades auténticas (2026-12-22)

**Estado: medición y plano. Ningún caso escrito, ningún caso añadido al banco, ninguna etapa de la máquina de
estados avanzada, ningún estado habilita el uso con residentes.** Rama `phase-3-curriculum-generation`. Decisiones
propuestas: `FD-CURR3-11` a `FD-CURR3-16`. Arnés: `test_case_opportunity_blueprint_analysis.py`. Pruebas:
`test_case_opportunity_blueprint.py` (**16**, verdes).

Encargo del 2026-12-22: *«Quiero que sea posible seleccionar una competencia y construir un encuentro que ofrezca
oportunidades auténticas para observarla»*, con dos prohibiciones literales: *«No diseñes casos cuya resolución
dependa de una única secuencia de respuestas predeterminadas»* y *«la fisiología debe responder coherentemente a
las decisiones, dentro de las capacidades y limitaciones explícitas del modelo»*.

---

## 0 · Qué añade esto a lo que ya existía

`curricular_program.propose` arma la especificación de una propuesta y se detiene; `case_specification` mide cuánto
falta para un caso ejecutable. Ninguno de los dos preguntaba lo que el encargo pregunta: **si el motor de verdad
soporta lo que el caso necesitaría**, y **si hay más de una trayectoria admisible**. El resultado es un **plano**,
no un caso.

## 1 · Las dos prohibiciones, en código

### 1.1 Ninguna secuencia única

Un contexto clínico que admita **menos de dos** intervenciones definitivas soportadas se **rechaza**
(`SingleSequenceRefused`): no se devuelve un plano peor, no se devuelve nada. Y no basta con que el material
exista: la respuesta tiene tres clases, que no son grados.

| clase | qué significa | hoy |
|---|---|---|
| `ALTERNATIVE_TRAJECTORIES_ALREADY_RUN_AND_REVIEWED_ON_THIS_FAMILY` | hay caminos de manejo distintos ya corridos y revisados: la pluralidad no es una suposición | **sólo** `gi_bleed` (los diez caminos A–J) |
| `THE_MATERIAL_FOR_ALTERNATIVES_EXISTS_AND_NONE_HAS_BEEN_RUN` | dos o más intervenciones definitivas soportadas, ninguna trayectoria corrida | las otras **11** familias |
| `FEWER_THAN_TWO_SUPPORTED_DEFINITIVE_INTERVENTIONS` | se rechaza | ninguna familia real |

Un plano sólo llega a `COMPLETE_BLUEPRINT_NOT_A_CASE` con la **primera**. Con la segunda queda `INCOMPLETE` y dice
por qué.

**La compuerta está demostrada, no declarada.** Ninguna de las doce familias tiene menos de dos intervenciones
definitivas soportadas, así que la excepción no se puede disparar con una familia: se dispara con un inventario de
prueba (`_refusal_probe`) —rechaza con cero y con una, no rechaza con dos—, y una prueba lo comprueba en las dos
direcciones.

### 1.2 Dentro de los límites explícitos del modelo

Toda intervención que un plano exija se comprueba contra lo que el motor soporta **de verdad**. Pedir `ecmo`
**rechaza** el plano (`UnsupportedMechanism`) y la nombra; pedir `blood` lo acepta. Pedir `naloxone` —que el motor
sí nombra pero que esta familia no declara definitiva— lo deja `INCOMPLETE` y lo dice: son dos cosas distintas y
se contestan distinto.

## 2 · Cómo se mide lo que el motor soporta

**Contra el motor heredado**, que es la única autoridad en tiempo de ejecución
(`COMMON_CORE_RUNTIME_AUTHORITY = False`), y no contra el núcleo común, que corre en sombra.

| qué | cómo se mide | hoy |
|---|---|---|
| clases de orden que el motor nombra | introspección de `family_engine.py`: `kind == "..."`, `kind in {...}` y las claves de `_MEDICINES` | **63** |
| de ellas, intervenciones del residente | se restan las que no lo son (aclaración, examen, diagnóstico, revisión de resultado, reevaluación y un marcador interno) | **57** |
| con curso temporal modelado | `family_engine._TIMED_FIELD` | **4**: `anticoagulation`, `blood`, `dextrose`, `fluid` |
| definitivas de un contexto | `clinical_cases.FAMILIES[...]['variants'][*]['engine']['definitive_actions']` | p. ej. `gi_bleed`: `blood`, `consult`, `ppi` |
| mecanismos del núcleo común | `test_mechanism_matrix_analysis.declared_mechanisms()` | **29** (17 acoplamientos + 2 coordenadas reversibles + 10 auxiliares con procedencia) |

El inventario del núcleo viaja **como sombra y sin autoridad**, y se dice: su activación y su contribución causal
por familia ya están publicadas en `docs/PHASE3_MECHANISM_MATRIX.md` y **no** se recalculan aquí.

## 3 · Los nueve factores del encargo, con su fuente

| factor | de dónde sale |
|---|---|
| nivel formativo | el año que el currículo asigna a esa competencia |
| complejidad de la presentación | medida sobre los casos del contexto: preguntas de anamnesis respondidas, estudios, comorbilidades, hallazgos discriminantes |
| mecanismos fisiológicos disponibles | el motor heredado (autoridad) + el inventario de sombra, separados |
| intervenciones soportadas | §2, en el contexto y en todo el motor |
| incertidumbre diagnóstica | diagnósticos distintos del contexto, cuánto retiene la anamnesis hasta que se pregunta, si el contexto modela recurrencia |
| decisiones de manejo relevantes | las definitivas que el motor soporta en ese contexto |
| consecuencias temporales | las intervenciones con curso temporal modelado |
| necesidades de reevaluación | el **mínimo de turnos** que el encuentro debe permitir |
| trayectorias alternativas | §1.1 |

**El mínimo de turnos.** Un comportamiento cuya evidencia está en lo que el encuentro produjo (`observed.*`,
`state_after`) o en la reevaluación que el residente nombró (`reassessment.*`) **no puede observarse en un
encuentro de un solo turno**. Para `R1-04` en `gi_bleed` el mínimo es **2**. Es una exigencia sobre el **encuentro**,
nunca sobre la persona.

## 4 · Qué es una oportunidad auténtica, hecho comprobable

El puente con la primera mitad del encargo: **una oportunidad auténtica es la que varios manejos defendibles
distintos pueden aprovechar.** Para `R1-04` en `gi_bleed`, los cuatro caminos `REASONABLE` dan evidencia de los
**3 de 3** comportamientos, con secuencias de órdenes distintas
(`SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS`). En una familia sin trayectorias declaradas **no se mide**,
y se dice por qué en vez de suponerlo.

## 5 · La cobertura: 11 competencias × 12 contextos

| | |
|---|---|
| planos construidos | **132** |
| `COMPLETE_BLUEPRINT_NOT_A_CASE` | **11** (las 11 competencias en `gi_bleed`) |
| `INCOMPLETE_BLUEPRINT` | **121** |
| con trayectorias alternativas demostradas | **11** |
| rechazados por secuencia única | **0** |

Los 121 incompletos lo están por **una sola** razón, la misma en todos: *ninguna trayectoria alternativa se ha
corrido ni revisado sobre esa familia*. No es un defecto de los contextos: es trabajo que la etapa 3B sólo ha hecho
en la hemorragia digestiva. Y es, medido, **la palanca más barata** para ampliar el catálogo de oportunidades.

Determinista: dos corridas dan los mismos bytes, y una prueba lo compara. Cero llamadas a modelo, sin aleatoriedad
y sin reloj.

## 6 · Dónde se detiene

Antes de **escribir el caso**: la narrativa, los hallazgos y la fisiología son el paso aparte que usa un modelo de
lenguaje y **no está autorizado**. La validación clínica va antes de que cualquier caso llegue a un residente.
`pipeline_state` es `None` en todos los planos: la máquina de estados de `case_pipeline` **no se avanza**, y
`usable_with_residents` es `False` en todos.

## 7 · Lo que no se tocó

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin declarar ninguna
oportunidad; sin generar casos ni añadirlos al banco; sin IA; sin iniciar el piloto.
