# Paquete de revisión del marco curricular de Medicina de Urgencia

**Fecha:** 2026-12-19 · **Decisiones:** FD-EM-01 a FD-EM-03 · **Estado del marco:**
`NOT_APPROVED_FOR_ASSESSMENT` · **Módulo:** `curricular_registry.emergency_medicine()`.

Qué es: todo lo que hace falta para decidir sobre el marco de Urgencia, en un solo lugar. **Nada aquí está
aprobado**, y este documento no aprueba nada: registra lo que hay y separa las **dos** decisiones que no son la
misma.

---

## 1. Las dos aprobaciones, que son preguntas distintas

| | **Lectura formativa** | **Instrumento de evaluación de competencia** |
|---|---|---|
| Qué autoriza | que el marco se **lea** junto a un encuentro, como evidencia que una persona interpreta | que el marco **participe en decidir** que una competencia quedó o no demostrada |
| Qué sigue sin hacer | no puntúa, no fija nivel, no resuelve ninguna competencia | — |
| Cómo se concede | decisión docente | **otra** decisión docente, sobre otra pregunta |
| Hoy | **no concedida** | **no concedida** |

**La segunda no se sigue de la primera.** Está escrito así en el código (`APPROVAL_MEANING`) y una prueba lo
exige: aprobar la lectura formativa deja `may_assess_competence` en falso, y ninguna cantidad de aprobación
formativa lo vuelve verdadero. La rúbrica confirmada por una persona docente sigue siendo, hoy, el único
instrumento de evaluación del simulador, y este marco no la toca.

## 2. Las fuentes documentales

Las tres que **este repositorio ya verificó**, con su versión, su enlace, la fecha en que alguien las verificó y su
convención de páginas (`competency_mapping.SOURCES`, reutilizadas verbatim):

| Organización | Documento | Versión | Verificado | Convención |
|---|---|---|---|---|
| ACGME | Emergency Medicine Milestones | Worksheet 2.1; segunda revisión de febrero de 2021; vigente desde el 1 de julio de 2021 | 2026-09-13 | página 1-based del PDF, incluidas portada e introducción |
| Royal College of Physicians and Surgeons of Canada | Emergency Medicine EPA Guide | 2018 versión 1.1; revisión editorial del 1 de noviembre de 2018 | 2026-09-13 | página 1-based (edición de 59 páginas) |
| Royal College of Physicians and Surgeons of Canada | Pathway to Competence: Emergency Medicine | 2018 versión 1.0; vigente para residentes que ingresan desde el 1 de julio de 2018 | 2026-09-27 | página 1-based (edición de 61 páginas) |

De la EPA Guide se verificó además la **edición de 51 páginas** (2026-09-23): coinciden títulos de EPA, números de
milestone, códigos CanMEDS y el texto de los milestones; **difiere sólo la paginación**.

La **limitación permanente** que acompaña a toda lectura es la del propio repositorio, palabra por palabra:
evidencia revisada por docentes de un componente de razonamiento simulado; no establece un sesgo cognitivo, un
nivel ACGME, la entrustment de una EPA completa, ni desempeño de equipo o procedimental; **la etapa del marco de
origen no es el año de formación de la persona**.

## 3. Las competencias y sus comportamientos observables

Once competencias (los once desafíos del currículo), 33 comportamientos observables, **31 vinculados** a campos del
registro del encuentro y **2 huecos** (§5). Un nivel incluye los anteriores.

| Nivel | Competencia | Comportamientos | Vinculados | Códigos de origen |
|---|---|---|---|---|
| 1 | R1-03 · Relate tachycardia to the patient's condition | 3 | 3 | PC4, MK2 · ME 2.2 |
| 1 | R1-04 · Anticipate and check an intervention's effect | 3 | 3 | PC1, PC6 · ME 4.1 |
| 1 | R1-05 · Revisit the first explanation | 3 | 3 | PC4, MK2, PC6 · ME 1.6, ME 2.4, ME 4.1 |
| 1 | R1-06 · Check whether the problem is fully addressed | 3 | **1** | PC6, PC4, MK2 · ME 2.4, ME 4.1 |
| 1 | R1-07 · Assess the patient beyond the handover | 3 | 2 | PC2, PC4, MK2 · ME 2.2, COM 2.3 |
| 2 | R2-01 · Distinguish pressure, flow, and perfusion | 3 | 2 | PC1, PC4, MK1, MK2 · ME 1.6 |
| 2 | R2-02 · Seek evidence that challenges the working explanation | 3 | 3 | PC3, PC4, MK2 · ME 1.6, ME 2.2 |
| 2 | R2-03 · Distinguish the current patient from recent cases | 3 | 2 | PC4, MK2 · ME 1.6, ME 2.2 |
| 2 | R2-04 · Recognize illness outside the usual pattern | 3 | **1** | PC1, PC4, MK2 · ME 1.6, ME 2.2 |
| 2 | R2-05 · Explain what remains after the first finding | 3 | 2 | PC4, PC6, MK2 · ME 2.4, ME 4.1 |
| 3 | R3-01 · Choose the next action from the observed response | 3 | 3 | PC5, PC6, MK2 · ME 2.1, ME 3.3, ME 4.1 |

Cada comportamiento vinculado informa **qué frases** del propio currículo lo ligaron a qué campo del registro, de
modo que la vinculación se revisa leyendo, no confiando.

## 4. Casos disponibles

El simulador modela hoy **12 familias clínicas** y el manifiesto congelado del piloto registra **31 casos** con su
estado y sus limitaciones declaradas.

**Lo que no existe como tabla:** qué caso ofrece qué competencia. Eso **no** se decide de forma estática: lo decide,
por encuentro, la declaración de oportunidad congelada **con** ese encuentro (`observation_opportunities`, DF-1),
con su regla y su nota. Construir una tabla estática competencia × caso es una de las decisiones pendientes (§6),
y hasta que exista, la respuesta honesta a «¿qué casos sirven para esta competencia?» es: los que declaren la
oportunidad, caso por caso.

## 5. Los ocho huecos

Comportamientos que el currículo pide y que **ningún campo del registro alcanza hoy**. No son conducta ausente: son
donde el puente no llega, y son la entrada del análisis de mecanismos de la línea clínica.

| Hueco | Comportamiento |
|---|---|
| R1-06·b1 | Distinguishes an immediate response from resolution of the patient's needs. |
| R1-06·b2 | Checks remaining abnormalities and states what could recur. |
| R1-07·b1 | Separates the handover interpretation from the underlying observations. |
| R2-01·b1 | Integrates several circulatory observations rather than the pressure alone. |
| R2-03·b2 | Compares the current presentation with the simulated recent-case context. |
| R2-04·b2 | Keeps consequential alternatives in consideration using clinical evidence. |
| R2-04·b3 | Protects immediate patient needs while working through uncertainty. |
| R2-05·b1 | States what the first positive finding explains and what it leaves unresolved. |

Dos competencias quedan con **un solo** comportamiento vinculado (R1-06 y R2-04): si el marco se aprobara para
lectura formativa tal como está, su lectura sería estrecha en esas dos, y eso debe decirse al leerla.

## 6. Qué se te pide decidir

1. **Lectura formativa, sí o no**, y si sí: ¿se muestra en pantalla, a quién (residente, docencia o ambas) y en qué
   momento del ciclo del encuentro?
2. **Instrumento de evaluación: pregunta aparte.** Hoy la respuesta registrada es no.
3. **Los ocho huecos**: para cada uno, si se afina la vinculación con un campo existente del registro, si se
   declara que este simulador no puede observarlo, o si espera un mecanismo clínico de la línea 3B.
4. **La tabla competencia × caso**: si se construye como declaración estática revisable, o si se sigue decidiendo
   por encuentro con la declaración congelada.

## 7. Lo que este paquete no hace

- No aprueba nada y no puntúa nada.
- No modifica el mapeo de competencias, los objetivos, la rúbrica ni la puntuación.
- No muestra ninguna lectura curricular en pantalla: hoy la pantalla docente muestra el **registro**.
