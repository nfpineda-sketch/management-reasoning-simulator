# Interna y Hospital Medicine, separadas; la verificación de fuentes, preparada (2026-12-22)

**Estado: implementado y verificado. Ningún documento verificado, ningún currículo escrito, ninguna etapa
concedida.** Rama `phase-4-curriculum`. Decisiones propuestas: `FD-CURR4-01` a `FD-CURR4-07` y `FD-CURR4-15`. Arnés:
`test_curriculum_specialty_separation_analysis.py`. Pruebas: `test_curriculum_specialty_separation.py` (**21**,
verdes con la vista previa de certificación). Deuda: `TD-360` a `TD-362` y `TD-367`.

Encargo docente del 2026-12-22, literal:

> «**Autorizo continuar con el marco de Medicina de Urgencia** para desarrollo formativo, casos sintéticos y
> demostraciones docentes. **Esto no constituye aprobación como instrumento de evaluación sumativa.**»
>
> «Para **Medicina Interna y Hospital Medicine**: prioriza **ACGME Internal Medicine Milestones** y su
> **Supplemental Guide**. Utiliza las **Core Competencies de la Society of Hospital Medicine** como marco
> diferenciado. **Prepara la verificación formal de las fuentes.** Amplía el mapeo a los campos disponibles del
> Management Trace. **Mantén los marcos provisionales claramente identificados.**»

---

## 1 · La separación: `TD-252` cerrada

`TD-252` decía el problema con precisión: el programa se llamaba `internal_hospital_medicine`, cubría **dos**
especialidades y tenía **un solo** `document_state`, así que verificar uno de los cuatro documentos de Interna
habría marcado verificada también a Hospital Medicine, y el estado no podía decir cuál. Desde hoy son **dos
declaraciones**:

| programa | especialidad | documentos candidatos | estado del documento | puede leer evidencia |
|---|---|---|---|---|
| `INTERNAL_MEDICINE_ADAPTABILITY_TEST` | `internal_medicine` | **1 y 2** — ACGME *Internal Medicine Milestones (2.0)* y su *Supplemental Guide* | `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` | **no** |
| `HOSPITAL_MEDICINE_ADAPTABILITY_TEST` | `hospital_medicine` | **5** — Society of Hospital Medicine, *The Core Competencies in Hospital Medicine — 2017 Revision* | `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` | **no** |

La declaración combinada queda **superada** (`superseded_by`, `superseded_on: 2026-12-22`): sigue legible por
`curricular_registry.internal_hospital_medicine()`, está **fuera** de `programs()` y no se usa para decidir nada.
Los candidatos 3 y 4 (Royal College) siguen recopilados y atribuidos a Medicina Interna: el encargo **prioriza** los
de ACGME, y priorizar no es descartar.

**Que una verificación ya no se derrama, demostrado en las dos direcciones**
(`verifying_one_does_not_verify_the_other`): un sustituto verificado de Medicina Interna —de la propia medición,
que no se registra en ningún sitio— deja a Hospital Medicine en `PROVISIONAL` y sin leer evidencia, **y** el
sustituto sí cambia de estado. Sin la segunda mitad, «no se derramó» podría querer decir que ningún estado cambia
nunca.

**Qué diferencia a los dos marcos, y qué no.** Diferencia el **documento**, la clave de especialidad y el **alcance
que el propio documento declara de sí mismo**: la recopilación registra que las *Core Competencies* dicen de sí
mismas que no son guías de práctica ni un estándar de atención y que su contenido pediátrico se publica aparte, y
esa frase viaja **dentro** de la declaración de Hospital Medicine para que acompañe a cualquier lectura que algún
día se construya con ella. **No** las diferencian las tres frases de la muestra, que son **las mismas** en los dos
programas a propósito: son palabras de la prueba de adaptabilidad y de ningún documento oficial, y escribir frases
distintas para cada especialidad sería escribir currículo. Los conteos de los dos siguen marcados
`COUNTS_OF_A_SAMPLE`.

**Qué costó separarlas:** una declaración más. Ningún módulo del simulador cambió, ninguno ramifica por
especialidad y la cadena de lectura sigue siendo una sola.

## 2 · La verificación formal de las fuentes, preparada y no hecha

Seis pasos, cada uno con **qué se comprueba**, **cómo se comprueba que es el documento oficial** y **quién puede
darlo**. Ninguno lo puede dar una máquina, y por eso esta línea para donde para.

| paso | qué | quién |
|---|---|---|
| `V1_THE_DOCUMENT_IS_CHOSEN` | cuál de los candidatos de esa especialidad es **el** documento del programa | decisión docente |
| `V2_THE_EDITION_IS_CONFIRMED` | organización, título y versión **leídos de la portada**, no del nombre del archivo | persona con el documento |
| `V3_THE_PAGE_CONVENTION_IS_READ` | la convención de páginas que este repositorio exige de toda fuente | persona con el documento |
| `V4_THE_VERIFICATION_IS_SIGNED_AND_DATED` | quién lo verificó y cuándo | persona con el documento |
| `V5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED` | una competencia con su código, su localización y un comportamiento observable en las palabras del documento | persona con el documento |
| `V6_THE_STATE_IS_DECLARED_VERIFIED` | la declaración se reconstruye con `document_state=VERIFIED` | persona con el documento |

**Lo que falta en los cinco candidatos, medido con el validador del repositorio** y no de memoria
(`curricular_program.declare_document`): `verified_on`, `verified_by` y `page_convention`. **Campos que una máquina
podría suministrar: cero.** Candidatos que podrían declararse hoy: **cero**.

**Las trampas van con cada candidato**, leídas del texto de la recopilación publicada y no escritas en el arnés: la
**edición internacional** de ACGME con otra fecha (candidatos 1 y 2), el **código de versión en la portada** del
Royal College (3 y 4), el **alcance que las Core Competencies declaran de sí mismas** (5), y la convención de
páginas, que falta en los cinco.

**`attest` es el único punto por el que una verificación podría entrar, y no entra.** Con una atestación incompleta
rechaza y nombra lo que falta; con una completa construye la declaración que **resultaría** —con la validación
real— y **no la registra**: `registered` es siempre `False`, y una prueba comprueba que el estado de los tres
programas no se mueve. **No se descargó nada, no se abrió ningún documento y no se tocó la red**, medido sobre el
AST del propio arnés: cero importaciones de red.

## 3 · El mapeo ampliado a los campos disponibles del Management Trace

La propuesta publicada (`docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md` §3) nombra **7** campos del registro; el léxico
compartido vincula **11**; el registro tiene **39**. El mapeo se amplía a los 39, y cada capa contiene a la
anterior (comprobado como inclusión estricta, no como tres números sueltos).

| | campos |
|---|---|
| en la propuesta publicada | **7** |
| que el léxico compartido vincula | **11** |
| disponibles en un paso del registro | **39** (`TD-506`, 2026-12-27: eran 32; la consolidación trajo las siete rutas del contexto clínico --`context`, `context.handover` con sus cuatro campos y `context.recent_cases`--) |
| con competencia rellenada | **0** |

**Los huecos van aparte y por clase** —no son celdas vacías del mapeo, y las tres no son grados de lo mismo—:

| clase | cuántos | qué es |
|---|---|---|
| `NO_PHRASE_OF_THE_SHARED_LEXICON_REACHES_THIS_FIELD` | **21** | el campo existe y ninguna frase del léxico lo nombra; un vínculo tendría que declararse |
| `THIS_FIELD_CARRIES_WHAT_THE_ENCOUNTER_PUT_IN_FRONT_OF_THE_RESIDENT_NOT_THEIR_CONDUCT` | **11** | puede acompañar como contexto y **nunca** es evidencia de la conducta de la persona |
| `THE_CURRICULUM_ASKS_FOR_EVIDENCE_THIS_RECORD_DOES_NOT_CARRY` | **1** | la reflexión posterior, leída de donde ya estaba declarada (`curricular_sources.KNOWN_GAPS`) y no reescrita |

El mapeo **se niega a escribirse sobre un programa verificado**: es la propuesta de una especialidad provisional, y
Urgencia no la necesita porque su puente ya está declarado. Los conteos publicados de Urgencia (**11**
competencias, **33** comportamientos, **29** vinculados, **4** huecos) **no se tocaron**: `EVIDENCE_FIELD_PATHS` es
el mismo de ayer.

## 4 · El marco de Urgencia en uso formativo, escrito como lo que es

La decisión de hoy se registra en `curricular_registry.FACULTY_USE_DECISIONS` con sus palabras literales, y lo que
concede es un **alcance de uso**, no una de las seis etapas:

* `use_scope_of(emergency_medicine()) == AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS`;
* `may_be_used_for_synthetic_cases` → **sí** (y exige además documento verificado, por lo que los dos provisionales
  quedan fuera);
* `may_be_read_formatively` → **no**; `may_assess_competence` → **no**; `may_be_used_with_residents` → **no**.

**Por qué no es la etapa 4.** La etapa 4 de la escalera pregunta si una lectura curricular puede **mostrarse junto a
un encuentro** como evidencia que una persona interpreta; la decisión de hoy autoriza **trabajo de desarrollo** con
el marco —derivar casos sintéticos y demostrarlos a personas docentes— y su público excluye a los residentes.
Además, conceder la 4 exigiría la 2 (declaración docente de oportunidades: hoy **ningún** caso del banco declara
una oportunidad para ninguna competencia de este programa) y la 3 (revisión curricular: el paquete está preparado y
**nadie la ha hecho**). Las seis siguen `NOT_GRANTED` y **la sexta queda explícitamente no concedida**, en las
palabras de la propia decisión: *«Esto no constituye aprobación como instrumento de evaluación sumativa.»* Si las
personas docentes quieren que este alcance **sea** la etapa 4, es una decisión suya y está en el registro
consolidado de pendientes.

## 5 · `TD-251` reconciliado: una sola respuesta a «¿puede evaluar competencia?»

`curricular_registry.approval_of` leía el campo `approval` del **propio diccionario de programa**: un diccionario
falsificado devolvía `may_assess_competence = True` mientras la escalera de seis etapas dejaba las seis en
`NOT_GRANTED`. Desde hoy una aprobación se honra **sólo con la decisión que la concede**, con los mismos cinco
campos que la escalera exige de una (`decision_id`, `decided_on`, `decided_by`, `scope`, `grants`) y la evidencia
que su nivel pide; además la decisión tiene que nombrar **ese** programa, y un campo `approval` que **no coincida**
con lo que su decisión concede no concede nada.

Medido: con el mismo diccionario falsificado, **las dos rutas responden `NOT_APPROVED_FOR_ASSESSMENT`**
(`finding: BOTH_ROUTES_AGREE`). Y el control en la otra dirección, sin el cual «coinciden» podría querer decir que
el registro no concede nunca nada: con la decisión **completa** el registro sí la honra, y la escalera sigue
exigiendo la suya. La correspondencia de vocabularios también se **mide**: la evidencia que el registro exige de
cada nivel es la de su etapa menos los campos que allí ya son campos de la decisión, y una prueba lo comprueba en
vez de confiar en el comentario.

## 6 · Lo que esta línea no hizo

Sin verificar ningún documento, sin promover ningún estado, sin escribir currículo de ninguna especialidad, sin
declarar ninguna competencia ni ninguna oportunidad, sin aprobar ningún marco, **sin conceder ninguna etapa de las
seis y sin ningún instrumento de evaluación sumativa**; sin descargar nada, sin abrir ningún documento, sin tocar
la red, sin usar datos sensibles y sin gasto; sin IA; sin tocar `clinical_core/`, el lector, `validation/`, los
baselines ni ningún registro sellado de `docs/revision/`; sin cambiar los conteos publicados de Urgencia; sin
pantalla, sin persistencia, sin puntaje; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
