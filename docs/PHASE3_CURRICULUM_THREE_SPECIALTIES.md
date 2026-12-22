# Tres especialidades, un motor y un sistema de observación (2026-12-22)

**Estado: medición. Ningún documento verificado, nada promovido a no-provisional, ningún programa separado, ningún
currículo escrito.** Rama `phase-3-curriculum-generation`. Decisiones propuestas: `FD-CURR3-17` a `FD-CURR3-19`.
Arnés: `test_curriculum_specialty_scaling_analysis.py`. Pruebas: `test_curriculum_specialty_scaling.py` (**7**,
verdes).

Encargo del 2026-12-22: seguir con **Medicina de Urgencia, Medicina Interna y Hospital Medicine**, y *«continúa
preparando el marco para incorporar otras especialidades sin duplicar el motor fisiológico ni el sistema de
observación del razonamiento»*.

---

## 1 · Hallazgo material · son tres especialidades y hay dos declaraciones

El repositorio declara dos programas, y el segundo se llama `internal_hospital_medicine`: **Medicina Interna y
Hospital Medicine viajan juntas en una sola declaración**. Los cinco documentos candidatos que la recopilación
publicada reúne (`docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md`) **no son de la misma especialidad**:

| especialidad | documentos candidatos |
|---|---|
| Medicina Interna | **4** — ACGME *Internal Medicine Milestones (2.0)* y su *Supplemental Guide*; Royal College *EPA for Internal Medicine* y *EPA Guide: General Internal Medicine* |
| Hospital Medicine | **1** — Society of Hospital Medicine, *The Core Competencies in Hospital Medicine — 2017 Revision* |

La atribución se mide por la **organización y el título que la recopilación ya registra**, sin abrir ningún
documento: los cinco siguen con `nobody_opened_it` y ninguno verificado.

**La consecuencia.** Verificar uno de los cuatro de Interna **no** verifica Hospital Medicine, y al revés. Mientras
las dos compartan una declaración, su `document_state` es **uno solo para las dos** y no puede decir cuál quedó
verificada.

**Por qué no se separan aquí.** Separarlas crearía un programa nuevo y, con la regla de este repositorio, exigiría
al menos una competencia por programa; escribirla sería escribir currículo. Es una **decisión docente** (`TD-252`).

## 2 · Estado de las tres, hoy

| especialidad | programa propio | documento | puede leer evidencia | competencias | etapas concedidas |
|---|---|---|---|---|---|
| Medicina de Urgencia | **sí** | `VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT` | **sí** | 11 | **ninguna** |
| Medicina Interna | no (comparte) | `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` | no | 1 (muestra) | **ninguna** |
| Hospital Medicine | no (comparte) | el mismo | no | la misma muestra | **ninguna** |

## 3 · Un motor y un sistema de observación, medido sobre los archivos

La cadena entera que participa en leer la evidencia de un encuentro desde un marco —**10** módulos en cinco
capas— es la misma para cualquier especialidad:

| capa | módulos |
|---|---|
| motor fisiológico | `family_engine.py` |
| observación del razonamiento | `clinical_trace.py`, `reasoning_provenance.py` |
| puente curricular | `curricular_view.py`, `curricular_behaviors.py`, `curricular_sources.py`, `curricular_program.py`, `curricular_registry.py` |
| oportunidad | `observation_opportunities.py` |
| persistencia | `clinical_trace_store.py` |

Veredicto medido: `ONE_ENGINE_AND_ONE_OBSERVATION_SYSTEM_FOR_EVERY_SPECIALTY`.

**La distinción que la medición hace, y que importa.** *Nombrar* una especialidad no es duplicar: una declaración
tiene que nombrarla. Lo que sería duplicación es **ramificar** por ella —una condición que haga que el motor o el
puente se comporten distinto según la especialidad—. Se miden las dos cosas por separado: **2** módulos nombran una
especialidad (`curricular_registry.py`, que declara los programas, y `curricular_view.py`, que lleva **dos marcos
de ejemplo**) y **0** ramifican. Confundirlas haría que una declaración de ejemplo pareciera una rama.

## 4 · Qué cuesta una especialidad, con el control en las dos direcciones

Se **reutiliza** la sonda ya publicada (`third_specialty_probe`, `FD-IM2`), que declara una tercera especialidad
por el mismo camino:

| | resultado |
|---|---|
| líneas de declaración | **1** |
| módulos cambiados | **0** |
| sin verificación | `may_read_evidence = False`, y la capa de lectura **rechaza** leer un encuentro real |
| con verificación firmada y fechada | `may_read_evidence = True`, y los criterios se leen |

Sin las dos mitades, «cuesta una declaración» no querría decir nada: diría que la declaración no sirve de nada o
que no protege de nada.

## 5 · Lo que no se hizo

No se verificó ningún documento, no se abrió ninguno, no se promovió nada a no-provisional, no se separaron los
programas, no se escribió currículo de ninguna especialidad, no se tocó la red y no se llamó a ningún modelo.
