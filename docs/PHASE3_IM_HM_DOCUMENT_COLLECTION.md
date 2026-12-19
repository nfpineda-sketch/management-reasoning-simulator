# Interna / Hospital Medicine: documentos de referencia y propuesta de mapeo

**Fecha:** 2026-12-19 · **Decisiones:** FD-IM-01 a FD-IM-03 · **Estado:** `PROPOSED_NOT_VERIFIED`, en todo.

Qué es: la recopilación de los documentos oficiales candidatos y una **propuesta de mapeo para revisión humana**.

**Nada de este documento está verificado ni aprobado.** Lo que sigue se obtuvo de búsquedas web y de las páginas
públicas de las organizaciones: **nadie ha abierto todavía estos documentos para este proyecto**, y por eso no hay
una sola página, ni un solo código de competencia, declarado como localizado. El programa que el simulador declara
para esta especialidad sigue siendo `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` y **no puede leer la evidencia
de ningún encuentro real** hasta que esa verificación ocurra.

---

## 1. Los documentos candidatos

| # | Organización | Documento | Versión / fecha **según la fuente pública** | Enlace |
|---|---|---|---|---|
| 1 | ACGME | Internal Medicine Milestones (2.0) | implementación 1 de julio de 2021; **segunda revisión noviembre de 2020** (primera revisión julio de 2013) | `https://www.acgme.org/globalassets/pdfs/milestones/internalmedicinemilestones.pdf` |
| 2 | ACGME | Internal Medicine Supplemental Guide | noviembre de 2020; incluye el mapeo de 1.0 a 2.0 | `https://www.acgme.org/Portals/0/PDFs/Milestones/InternalMedicineSupplementalGuide.pdf` |
| 3 | Royal College of Physicians and Surgeons of Canada | Entrustable Professional Activities for Internal Medicine | archivo «v2»; portada: **2021**, © 2021 | `https://www.royalcollege.ca/content/dam/documents/ibd/internal-medicine/epa-guide-internal-medicine-v2-e.pdf` |
| 4 | Royal College of Physicians and Surgeons of Canada | EPA Guide: General Internal Medicine | **2019 versión 1.0**, revisión editorial de marzo de 2019 | `https://www.royalcollege.ca/content/dam/documents/ibd/general-internal-medicine/epa-guide-general-internal-medicine-e.pdf` |
| 5 | Society of Hospital Medicine | The Core Competencies in Hospital Medicine — 2017 Revision | *Journal of Hospital Medicine* **12(4) Suppl 1**, abril de 2017; DOI 10.12788/jhm.2726. Metodología: 12(4):283–287, DOI 10.12788/jhm.2715 | `https://cdn.mdedge.com/files/s3fs-public/jhm012040283.pdf` (metodología) |

**Notas que la propia búsqueda deja abiertas**, y que una persona debe resolver con el PDF delante:

- la **edición internacional** de ACGME (ACGME-I) lleva otra fecha (segunda revisión de marzo de 2023): no es la
  edición estadounidense, y confundirlas cambiaría la versión declarada;
- la política de versiones del Royal College dice que el **código de versión y la fecha están en la portada**: es
  ahí donde se confirma, no en el nombre del archivo;
- las *Core Competencies* de SHM **no son guías de práctica ni un estándar de atención** y su contenido pediátrico
  se publica aparte: así lo dice el propio documento, y debe acompañar a cualquier lectura que se construya con él;
- de ninguno de los cinco se ha confirmado la **convención de páginas**, que este repositorio exige registrar para
  cada fuente.

## 2. Qué falta para que uno de ellos sea una fuente

El flujo de seis etapas (`docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md` §7) exige, antes de nada:
organización, título, versión, URL, **quién** lo verificó y **cuándo**, la convención de páginas y la especialidad.
De la lista de arriba falta exactamente lo mismo en los cinco: **quién lo verificó, cuándo, y la convención de
páginas**. Sin eso, `declare_document` los rechaza, y está bien que lo haga.

## 3. Propuesta de mapeo, para revisión humana

Se propone al revés de como suele hacerse, y a propósito: **no** se parte de la competencia buscando dónde
observarla, sino de lo que este simulador **sabe registrar**, para que la persona que lea el documento oficial
escriba enfrente la competencia que corresponda. Así el mapeo no se puede inventar desde aquí.

| Lo que el simulador registra hoy | Comportamiento observable (texto del currículo de Urgencia, como referencia de forma) | Competencia IM/HM correspondiente | Localización en el documento |
|---|---|---|---|
| `reasoning.problem_representation` | «States the working model before acting» (forma) | *(a completar por quien verifique)* | *(página / sección)* |
| `priority` | «Names the management priority» | *(a completar)* | *(página / sección)* |
| `expected_by_resident` | «States what they expect of the action» | *(a completar)* | *(página / sección)* |
| `reassessment.resident` + `reassessment.timing` | «Specifies what will be reassessed and when» | *(a completar)* | *(página / sección)* |
| `action.orders` | «Obtains a focused assessment or intervention» | *(a completar)* | *(página / sección)* |
| `observed.changes` *(contexto, nunca conducta)* | «Compares the observed response with the explanation» | *(a completar)* | *(página / sección)* |

Las columnas de la derecha quedan **vacías a propósito**. Rellenarlas es la revisión humana.

### 3.1 Cómo se declara una vez verificado

```python
import curricular_program as cp
documento = cp.declare_document(
    organization="…", document="…", version="…(de la portada)…", url="…",
    verified_on="AAAA-MM-DD", verified_by="…quién…",
    specialty="internal_hospital_medicine", page_convention="…(1-based del PDF, etc.)…")
competencia = cp.declare_competency("CÓDIGO", "etiqueta del documento", "página/sección", [
    {"behavior": "…el comportamiento, en las palabras del documento…", "locator": "página/sección"}, …])
programa = cp.build(documento, [competencia])
```

El programa resultante trae, solo, sus comportamientos vinculados y sus **huecos de mecanismo**; y mientras su
estado de documento no sea `VERIFIED`, la capa de lectura seguirá negándose a leer un encuentro real con él.

## 4. Lo que no se hizo

- No se abrió ni se leyó ninguno de los cinco documentos: **no hay localización de competencias**.
- No se declaró ninguna versión como verificada ni ninguna competencia como mapeada.
- No se escribió ningún contenido curricular de Interna u Hospital Medicine en el repositorio: la muestra del
  programa provisional sigue siendo la de la prueba de adaptabilidad, rotulada como tal.
