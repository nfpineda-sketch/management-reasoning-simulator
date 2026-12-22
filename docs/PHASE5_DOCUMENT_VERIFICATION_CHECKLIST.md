# Verificación documental humana: qué PDF, qué versión, qué página y qué competencia (2026-12-22)

**Estado: preparada y no hecha.** Ningún documento se abrió, nada se descargó, ningún estado se promovió y ninguna
competencia se localizó. Documento **generado** por `test_curricular_chain_analysis.render_all()`; una prueba
compara sus bytes. Decisiones propuestas: `FD-CURR5-05` a `FD-CURR5-08`.

El encargo docente del 2026-12-22 pide «exactamente qué PDF, versión, página y competencia necesitamos comprobar».
Esto es esa lista. Cada celda vacía la tiene que llenar una persona con el documento delante: **campos que una
máquina puede suministrar: 0**; **candidatos declarables hoy: 0**.

---

## 1 · Por qué «la página» son dos respuestas

La convención de páginas que usa esa fuente, y después la página bajo esa convención. No es una sutileza: en la fuente de Urgencia que este repositorio ya verificó, el **mismo** elemento del hito es la página **7** del PDF y la página **1** de la hoja impresa — así lo escribe su propia localización, «PC1 level 3; printed worksheet page 1», con la convención «1-based PDF page, including cover and introduction». Una lista que pidiera «la página» recogería una de las dos y no diría cuál.

## 2 · Un ejemplo resuelto: una fuente que alguien sí verificó

No hay que imaginarlo. `emergencymedicinemilestones.pdf` es una fuente de este repositorio, verificada el 2026-09-13, y trae cada celda que esta lista pide:

| columna | valor |
|---|---|
| PDF | `emergencymedicinemilestones.pdf` |
| Versión (de la portada) | Worksheet 2.1; second revision February 2021; effective July 1, 2021 |
| Convención de páginas | 1-based PDF page, including cover and introduction |
| Página bajo esa convención | 7 |
| Localización como la escribe el repositorio | PC1 level 3; printed worksheet page 1 |
| Competencia | PC1 — Urgent stabilization |
| Comportamiento, en las palabras del documento | Reassesses the patient's status after implementing a stabilizing intervention. |
| Nivel que el documento describe | 3 |
| Alcance | One element of the milestone, where its level describes it; no level is assigned |
| Firma | 2026-09-13 · competency_mapping.SOURCES (this repository's own source table) |

## 3 · Los cinco candidatos, uno por uno

### Candidato 1 · ACGME — Internal Medicine Milestones (2.0)

| columna | lo que hay que comprobar | lo que hay hoy |
|---|---|---|
| **PDF** | `internalmedicinemilestones.pdf` | https://www.acgme.org/globalassets/pdfs/milestones/internalmedicinemilestones.pdf |
| **Versión** | de la **portada**, no del nombre del archivo | implementación 1 de julio de 2021; segunda revisión noviembre de 2020 (primera revisión julio de 2013) |
| **Página** | la convención de páginas, y después la página bajo ella | — sin leer — |
| **Competencia** | la que nombre «reasoning.problem_representation», con su código, su página y un comportamiento observable en las palabras del documento | — sin localizar — |
| **Firma** | quién la verificó y cuándo | — sin firmar — |

Especialidad: `internal_medicine`. Estado: `AWAITING_A_PERSON_WITH_THE_DOCUMENT`. Campos que faltan: `version`, `verified_on`, `verified_by`, `page_convention`.

**Trampas que la recopilación dejó abiertas para este candidato:**

- la **edición internacional** de ACGME (ACGME-I) lleva otra fecha (segunda revisión de marzo de 2023): no es la edición estadounidense, y confundirlas cambiaría la versión declarada
- de ninguno de los cinco se ha confirmado la **convención de páginas**, que este repositorio exige registrar para cada fuente.

### Candidato 2 · ACGME — Internal Medicine Supplemental Guide

| columna | lo que hay que comprobar | lo que hay hoy |
|---|---|---|
| **PDF** | `InternalMedicineSupplementalGuide.pdf` | https://www.acgme.org/Portals/0/PDFs/Milestones/InternalMedicineSupplementalGuide.pdf |
| **Versión** | de la **portada**, no del nombre del archivo | noviembre de 2020; incluye el mapeo de 1.0 a 2.0 |
| **Página** | la convención de páginas, y después la página bajo ella | — sin leer — |
| **Competencia** | la que nombre «reasoning.problem_representation», con su código, su página y un comportamiento observable en las palabras del documento | — sin localizar — |
| **Firma** | quién la verificó y cuándo | — sin firmar — |

Especialidad: `internal_medicine`. Estado: `AWAITING_A_PERSON_WITH_THE_DOCUMENT`. Campos que faltan: `version`, `verified_on`, `verified_by`, `page_convention`.

**Trampas que la recopilación dejó abiertas para este candidato:**

- la **edición internacional** de ACGME (ACGME-I) lleva otra fecha (segunda revisión de marzo de 2023): no es la edición estadounidense, y confundirlas cambiaría la versión declarada
- de ninguno de los cinco se ha confirmado la **convención de páginas**, que este repositorio exige registrar para cada fuente.

### Candidato 3 · Royal College of Physicians and Surgeons of Canada — Entrustable Professional Activities for Internal Medicine

| columna | lo que hay que comprobar | lo que hay hoy |
|---|---|---|
| **PDF** | `epa-guide-internal-medicine-v2-e.pdf` | https://www.royalcollege.ca/content/dam/documents/ibd/internal-medicine/epa-guide-internal-medicine-v2-e.pdf |
| **Versión** | de la **portada**, no del nombre del archivo | archivo «v2»; portada: 2021, © 2021 |
| **Página** | la convención de páginas, y después la página bajo ella | — sin leer — |
| **Competencia** | la que nombre «reasoning.problem_representation», con su código, su página y un comportamiento observable en las palabras del documento | — sin localizar — |
| **Firma** | quién la verificó y cuándo | — sin firmar — |

Especialidad: `internal_medicine`. Estado: `AWAITING_A_PERSON_WITH_THE_DOCUMENT`. Campos que faltan: `version`, `verified_on`, `verified_by`, `page_convention`.

**Trampas que la recopilación dejó abiertas para este candidato:**

- la política de versiones del Royal College dice que el **código de versión y la fecha están en la portada**: es ahí donde se confirma, no en el nombre del archivo
- de ninguno de los cinco se ha confirmado la **convención de páginas**, que este repositorio exige registrar para cada fuente.

### Candidato 4 · Royal College of Physicians and Surgeons of Canada — EPA Guide: General Internal Medicine

| columna | lo que hay que comprobar | lo que hay hoy |
|---|---|---|
| **PDF** | `epa-guide-general-internal-medicine-e.pdf` | https://www.royalcollege.ca/content/dam/documents/ibd/general-internal-medicine/epa-guide-general-internal-medicine-e.pdf |
| **Versión** | de la **portada**, no del nombre del archivo | 2019 versión 1.0, revisión editorial de marzo de 2019 |
| **Página** | la convención de páginas, y después la página bajo ella | — sin leer — |
| **Competencia** | la que nombre «reasoning.problem_representation», con su código, su página y un comportamiento observable en las palabras del documento | — sin localizar — |
| **Firma** | quién la verificó y cuándo | — sin firmar — |

Especialidad: `internal_medicine`. Estado: `AWAITING_A_PERSON_WITH_THE_DOCUMENT`. Campos que faltan: `version`, `verified_on`, `verified_by`, `page_convention`.

**Trampas que la recopilación dejó abiertas para este candidato:**

- la política de versiones del Royal College dice que el **código de versión y la fecha están en la portada**: es ahí donde se confirma, no en el nombre del archivo
- de ninguno de los cinco se ha confirmado la **convención de páginas**, que este repositorio exige registrar para cada fuente.

### Candidato 5 · Society of Hospital Medicine — The Core Competencies in Hospital Medicine — 2017 Revision

| columna | lo que hay que comprobar | lo que hay hoy |
|---|---|---|
| **PDF** | `jhm012040283.pdf (metodología)` | https://cdn.mdedge.com/files/s3fs-public/jhm012040283.pdf (metodología) |
| **Versión** | de la **portada**, no del nombre del archivo | Journal of Hospital Medicine 12(4) Suppl 1, abril de 2017; DOI 10.12788/jhm.2726. Metodología: 12(4):283–287, DOI 10.12788/jhm.2715 |
| **Página** | la convención de páginas, y después la página bajo ella | — sin leer — |
| **Competencia** | la que nombre «reasoning.problem_representation», con su código, su página y un comportamiento observable en las palabras del documento | — sin localizar — |
| **Firma** | quién la verificó y cuándo | — sin firmar — |

Especialidad: `hospital_medicine`. Estado: `AWAITING_A_PERSON_WITH_THE_DOCUMENT`. Campos que faltan: `version`, `verified_on`, `verified_by`, `page_convention`.

**Trampas que la recopilación dejó abiertas para este candidato:**

- las *Core Competencies* de SHM **no son guías de práctica ni un estándar de atención** y su contenido pediátrico se publica aparte: así lo dice el propio documento, y debe acompañar a cualquier lectura que se construya con él
- de ninguno de los cinco se ha confirmado la **convención de páginas**, que este repositorio exige registrar para cada fuente.

## 4 · Los seis pasos, y quién puede dar cada uno

| paso | qué | quién |
|---|---|---|
| `V1_THE_DOCUMENT_IS_CHOSEN` | Se elige cuál de los candidatos de esta especialidad es EL documento oficial del programa. | ONLY_A_FACULTY_OR_PROGRAMME_DECISION_CAN_DO_IT |
| `V2_THE_EDITION_IS_CONFIRMED` | Se confirma la EDICIÓN: organización, título y versión, leídos del documento y no del nombre del archivo. | ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT |
| `V3_THE_PAGE_CONVENTION_IS_READ` | Se registra la convención de páginas que este repositorio exige de toda fuente. | ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT |
| `V4_THE_VERIFICATION_IS_SIGNED_AND_DATED` | Quién verificó el documento y cuándo. | ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT |
| `V5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED` | Una competencia con su código, su etiqueta, su localización en el documento y al menos un comportamiento observable en las palabras del documento. | ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT |
| `V6_THE_STATE_IS_DECLARED_VERIFIED` | La declaración se vuelve a construir con `document_state=VERIFIED`, ya con todo lo anterior dentro. | ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT |

## 5 · Lo que la declaración exige, leído del validador

Documento: `organization`, `document`, `version`, `url`, `verified_on`, `verified_by`, `specialty`, `page_convention`.

Competencia: `code`, `label`, `locator`, `behaviors[*].behavior`, `behaviors[*].locator`.

## 6 · Lo que esta lista no es

Una verificación. Las cinco filas están **esperando a una persona con el documento**: no se abrió ningún PDF, no se descargó nada, no se promovió ningún estado y no se localizó ninguna competencia. Mientras eso siga así, los dos marcos provisionales **no pueden leer la evidencia de ningún encuentro real**, y lo rechazan el registro y la capa de lectura, no este documento.

## Apéndice · cómo se reproduce

Arnés `test_curricular_chain_analysis.py`; pruebas `test_curricular_chain.py`. Paquete `curricular_chain`
(`verification.worksheet()`). Llamadas de modelo: **0**. Llamadas de red: **0**. Gasto: **0**.

Los campos exigidos salen del validador (`curricular_program.DOCUMENT_FIELDS`) y no de esta lista; las trampas, del
texto de la recopilación publicada; el ejemplo resuelto, de `competency_mapping`. Si el validador cambia, esta
lista cambia con él y la prueba de bytes lo dice.
