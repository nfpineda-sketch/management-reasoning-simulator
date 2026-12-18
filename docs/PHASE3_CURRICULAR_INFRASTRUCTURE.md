# Infraestructura curricular transversal: arquitectura (FD-CT-14)

**Fecha:** 2026-12-18 · **Rama:** `phase-3-runtime-integration` · **Decisiones:** FD-CT-14 · **Deuda:** `TD-172`.

Qué autoriza este documento: nada. Ningún marco curricular queda aprobado, ningún documento oficial se convierte
en criterio de puntuación, y nada de esto evalúa. La evaluación sigue siendo la rúbrica que confirma una persona
docente.

---

## 1. Lo que ya existía, y se reutiliza sin copiarlo

El repositorio **ya tiene** infraestructura curricular verificada contra los documentos oficiales. Lo que faltaba
no era un currículo: era el **puente** entre ese currículo y el registro de un encuentro.

| Componente | Qué aporta | Se reutiliza |
|---|---|---|
| `competency_mapping.SOURCES` | los **documentos oficiales**: organización, documento, versión, URL, fecha de verificación y convención de páginas | tal cual, por referencia |
| `competency_mapping.CHALLENGE_MAPPINGS` | por desafío: códigos ACGME, vínculos del Royal College, **comportamientos observables** y la oportunidad que los permite | tal cual |
| `competency_mapping.ASSESSMENT_LIMITATION` | la limitación permanente que toda lectura debe llevar | **verbatim**, nunca reformulada |
| `curriculum.CHALLENGES` | los desafíos, su **año de formación** y sus `evidence_fields`: dónde puede estar la evidencia de cada uno | tal cual |
| `objectives.OBJECTIVES` | los objetivos, su alcance, su meta de observaciones y su limitación | tal cual |
| `rubric*`, `progress_store` | la evaluación aprobada: rúbrica confirmada por una persona docente | **no se toca** |

## 2. Lo único que se agrega: el puente y sus huecos

`curricular_sources.py` no contiene ninguna competencia, ningún comportamiento, ninguna meta ni ningún umbral. Una
prueba lo exige: ningún código ACGME ni vínculo del Royal College puede escribirse en ese archivo.

Contiene **dos** cosas:

1. **`EVIDENCE_FIELD_PATHS`** — de cada `evidence_field` del currículo a los campos del Management Trace que pueden
   llevar su evidencia:

   | `evidence_field` del currículo | campos del registro |
   |---|---|
   | `working_model` | `reasoning.problem_representation` |
   | `management_priority` | `priority` |
   | `expected_effect` | `expected_by_resident` |
   | `reassessment` | `reassessment.resident`, `reassessment.timing` |

2. **`KNOWN_GAPS`** — lo que el currículo pide y el registro **no** puede llevar, con el motivo. Hoy: `reflection`,
   porque la reflexión posterior es otra capa del intento, escrita después de cerrar el encuentro, y no es una
   decisión del encuentro.

Un `evidence_field` sin ruta declarada **no** se convierte en un criterio vacío (que informaría «sin evidencia» para
siempre, indistinguible de una ausencia real): se reporta como **hueco**, aparte de los criterios, en
`Framework.not_yet_readable` y en la lectura. **Un comportamiento que nada puede observar no es un comportamiento
ausente.**

### 2.1 Dos maneras de declarar un marco

* `framework_from_challenge("R1-03")` — construido **desde el currículo del propio repositorio**: sus criterios son
  los `evidence_fields` del desafío, y su `source` lleva los códigos, los comportamientos observables, el año de
  formación, las versiones de currículo y de mapeo y la limitación permanente, tomados de donde ya viven.
* `framework_from_declaration({...})` — un programa declara su marco como **datos** (un dict, o un JSON leído a
  uno): id, etiqueta, criterios (id, etiqueta, pregunta y los campos que lee) y, opcionalmente, especialidad,
  **nivel de formación**, **rotación** y el documento de origen. Una ruta que no es un campo del registro falla
  **al declararse**, no al leerse.

Ambas llevan `approval: NOT_APPROVED_FOR_ASSESSMENT`.

### 2.2 El mapa del terreno

`catalogue()` responde, para los once desafíos del currículo: qué se puede leer hoy, qué queda como hueco y cuántos
comportamientos observables tiene declarados. Es un mapa, no una evaluación. Hoy: los once desafíos tienen al menos
un campo legible, y los once declaran el mismo hueco (`reflection`).

## 3. Lo que esta arquitectura permite, capacidad por capacidad

| Capacidad futura pedida | Qué existe | Qué permite ya la arquitectura | Qué falta (decisión docente) |
|---|---|---|---|
| Incorporar **documentos oficiales** de competencias de distintas especialidades | `competency_mapping.SOURCES` con organización, documento, versión, URL, verificación y convención de páginas | un marco declarado lleva su documento de origen y su versión en `source`; una especialidad nueva es una declaración nueva | **quién verifica** cada documento nuevo y lo registra en `SOURCES`; ninguna especialidad fuera de Urgencia está verificada hoy |
| Definir objetivos por **nivel de formación y rotación** | `curriculum.CHALLENGES[...]["year"]`, `objectives.OBJECTIVES` | `training_stage` y `rotation` se declaran y viajan en `source` de cada marco | la **rotación** no existe como entidad del repositorio: hoy es un campo declarado, no un catálogo |
| Traducir competencias a **comportamientos observables** | `CHALLENGE_MAPPINGS[...]["observable_behaviors"]`, ya redactados y referenciados | viajan con el marco y se muestran con la lectura | la **liga comportamiento → campo del registro** es hoy por `evidence_field`, no por comportamiento individual: afinarla es una decisión |
| Identificar los **mecanismos clínicos** necesarios para observar esos comportamientos | `CHALLENGE_MAPPINGS[...]["opportunity"]`, `observation_opportunities.py`, `docs/tdfc/MATRIZ_OPORTUNIDADES.md` | los huecos (`not_yet_readable`) son exactamente la entrada de ese análisis: dicen qué no se puede observar y por qué | conectar los huecos con la matriz de oportunidades y con la fisiología disponible, caso por caso |
| **Generar propuestas de casos** alineados con esos objetivos | `encounter_generator.py`, `cognitive_generator.py`, `challenge_targeting.py`, `generated_case*` | nada de esta capa lo impide: un marco dice qué debería poder observarse | está **fuera** de este ciclo y usa IA: requiere autorización aparte, y el motor de casos generados sigue sin integrar |
| **Validar clínicamente** los casos antes de habilitarlos | `catalog_reviews.py`, `case_assessment*`, los paquetes de revisión docente de la Fase 3 | la validación es anterior e independiente de esta capa | el flujo de validación por especialidad, y quién firma |
| **Interpretar** el Management Trace según el marco seleccionado | `curricular_view.interpret` | **hecho**: dos marcos de ejemplo y los once del propio currículo leen el mismo registro sin modificarlo | **qué marcos se aprueban** y **si la lectura se muestra en pantalla**: hoy no se muestra ninguna |

## 4. Lo que esta capa nunca hace

* No puntúa, no pondera, no suma, no ordena y no dice que un criterio se cumplió.
* No lee una ausencia como un fracaso: distingue «no lo expresó», «el runtime no lo registró» y «el encuentro lo
  registró y está vacío».
* No escribe el registro: los valores se copian en profundidad y el registro se niega a ser leído si está editado.
* No convierte un documento curricular en un criterio de puntuación: un marco construido aquí es
  `NOT_APPROVED_FOR_ASSESSMENT` hasta que una decisión docente diga otra cosa.
* **No se muestra en ninguna pantalla todavía.** La pantalla docente muestra el **registro**, no una lectura
  curricular: mostrar una lectura exige antes aprobar un marco.

## 5. Verificación

`test_curricular_sources.py`, seis pruebas: el marco lleva los documentos del propio repositorio y no una copia;
el hueco se reporta aparte y nunca como criterio; el marco del desafío lee un registro y no juzga nada; un programa
declara un marco como datos y una ruta inexistente falla al declararse; **este módulo no guarda currículo propio**
(chequeo estático de códigos y vínculos); y una lectura construida así sigue sin poder escribir el registro.
