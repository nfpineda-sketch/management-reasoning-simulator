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

Once competencias (los once desafíos del currículo), 33 comportamientos observables, **23 vinculados** a campos del
registro del encuentro y **10 huecos** (§5). Un nivel incluye los anteriores.

*Actualizado el 2026-12-28 (`TD-250` resuelta, decisión docente del mismo día):* la cobertura **bajó** de 29 a 23, y
bajó a propósito. Cada comportamiento declara ahora qué **pretende observar** —ejecución de una acción, priorización,
razonamiento causal, anticipación de consecuencias, reevaluación o adaptación— y, para los que exigen razonamiento,
`priority` y `action.orders` **no bastan**: una orden es evidencia de que la acción se indicó, no de que el residente
comprendiera su indicación, sus consecuencias o su relación con el problema clínico. Seis comportamientos cuya única
evidencia era un campo de ejecución o de prioridad pasaron a hueco, con la clase de observación que se quedó sin
evidencia y el campo que la llevaría. La regla se aplica a los 33 por igual y **no tiene ninguna excepción por
desafío**.

*Actualizado el 2026-12-21:* cuatro de los ocho huecos que este paquete enumeraba se cerraron contra campos del
registro que **ya existían** y que el léxico nunca leía (`reasoning.rationale`, `reasoning.preservation_goal` y el
modelo de trabajo); ninguna frase se amplió para lograrlo —cada frase **añadida** alcanza **exactamente un**
comportamiento de los 33, y una prueba lo mide frase por frase—. Los cuatro que quedan llevan ahora su **motivo declarado**.

| Nivel | Competencia | Comportamientos | Vinculados | Códigos de origen |
|---|---|---|---|---|
| 1 | R1-03 · Relate tachycardia to the patient's condition | 3 | 3 | PC4, MK2 · ME 2.2 |
| 1 | R1-04 · Anticipate and check an intervention's effect | 3 | 3 | PC1, PC6 · ME 4.1 |
| 1 | R1-05 · Revisit the first explanation | 3 | 3 | PC4, MK2, PC6 · ME 1.6, ME 2.4, ME 4.1 |
| 1 | R1-06 · Check whether the problem is fully addressed | 3 | **1** | PC6, PC4, MK2 · ME 2.4, ME 4.1 |
| 1 | R1-07 · Assess the patient beyond the handover | 3 | 2 | PC2, PC4, MK2 · ME 2.2, COM 2.3 |
| 2 | R2-01 · Distinguish pressure, flow, and perfusion | 3 | 3 | PC1, PC4, MK1, MK2 · ME 1.6 |
| 2 | R2-02 · Seek evidence that challenges the working explanation | 3 | 3 | PC3, PC4, MK2 · ME 1.6, ME 2.2 |
| 2 | R2-03 · Distinguish the current patient from recent cases | 3 | 2 | PC4, MK2 · ME 1.6, ME 2.2 |
| 2 | R2-04 · Recognize illness outside the usual pattern | 3 | 3 | PC1, PC4, MK2 · ME 1.6, ME 2.2 |
| 2 | R2-05 · Explain what remains after the first finding | 3 | 3 | PC4, PC6, MK2 · ME 2.4, ME 4.1 |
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

## 5. Los diez huecos que quedan, cada uno con su motivo declarado

Comportamientos que el currículo pide y que **ningún campo del registro alcanza hoy**. No son conducta ausente: son
donde el puente no llega, y son la entrada del análisis de mecanismos de la línea clínica.

Desde el 2026-12-21 cada hueco dice **de cuál de cuatro problemas distintos** se trata —no son grados de una misma
escala—, **de dónde** se leyó esa respuesta en este repositorio y **qué lo cerraría**. La tabla vive en
`curricular_behaviors.DECLARED_GAPS` y viaja con cada lectura; una prueba exige que cada hueco tenga su motivo y
que cada motivo nombre un comportamiento que de verdad no se vincula.

| Hueco | Comportamiento | Clase del problema |
|---|---|---|
| R1-06·b1 | Distinguishes an immediate response from resolution of the patient's needs. | la evidencia estaría en la **reflexión posterior** |
| R1-06·b2 | Checks remaining abnormalities and states what could recur. | la evidencia estaría en la **reflexión posterior** |
| R1-07·b1 | Separates the handover interpretation from the underlying observations. | el encuentro **sí** lo entrega y el registro **no tiene campo** para él |
| R2-03·b2 | Compares the current presentation with the simulated recent-case context. | el encuentro **sí** lo entrega y el registro **no tiene campo** para él |
| R1-05·b3 | Explains whether the discrepancy warrants changing priorities or treatment. | sus campos son **de otra clase de observación** |
| R1-07·b3 | Explains how the assessment changes or supports initial priorities. | sus campos son **de otra clase de observación** |
| R2-01·b2 | Proposes a mechanism and an action directed at it. | sus campos son **de otra clase de observación** |
| R2-01·b3 | Revisits the mechanism and the priority after the response to treatment. | sus campos son **de otra clase de observación** |
| R2-02·b3 | Relates conflicting evidence to the next management decision. | sus campos son **de otra clase de observación** |
| R2-05·b2 | Connects persisting abnormalities to additional management needs. | sus campos son **de otra clase de observación** |

**Los seis de la cuarta clase (2026-12-28, `TD-250`).** No les falta un campo: **tienen** uno y es de otra clase. Los
seis son frases que piden una explicación —«Explains whether…», «Proposes a mechanism…», «Relates…», «Connects…»— y
estaban ligados a `priority` o a `action.orders`. Una orden es evidencia de que la acción se **indicó**; no demuestra
que el residente comprendiera su indicación, sus consecuencias o su relación con el problema clínico. Desde la
decisión docente del 2026-12-28 cada comportamiento declara qué **pretende observar** y, cuando eso es razonamiento,
la evidencia tiene que venir de un campo de razonamiento: `priority` y `action.orders` quedan como **corroborantes**,
se muestran al lado y nunca vuelven observado nada. Lo que cerraría cada uno está escrito con el hueco: evidencia en
`reasoning.problem_representation` o `reasoning.rationale`, sea porque el comportamiento se ligue también a uno de
ellos, sea porque el encuentro gane una casilla donde el residente lo exprese.

Un caso **no** cayó en esta clase y vale la pena decir por qué: `R2-04·b3` («Protects immediate patient needs while
working through uncertainty») sigue vinculado a `priority` y `action.orders`. Lo que esa frase pide observar es que
las necesidades inmediatas se protegieran, y eso una orden sí lo muestra; «while working through uncertainty» es la
circunstancia, no el objeto de la observación. Añadir «uncertainty» al léxico de la intención lo habría movido, pero
esa palabra aparece en **un solo** comportamiento de los 33: sería una excepción por desafío, que es justamente lo que
la decisión prohíbe. Queda declarado aquí en vez de resuelto en silencio.

**Los dos de R1-06.** El registro lleva lo que el residente dijo de la decisión que estaba tomando: sus seis
ranuras. Ninguna es una afirmación de que las necesidades del paciente quedaron, o no, resueltas, ni de qué podría
recurrir —eso es un tiempo posterior a la decisión—. Las preguntas de debriefing de R1-06 piden exactamente esas
dos cosas **después** de cerrar el encuentro, y la reflexión posterior **nunca** se lee como conducta
(`competency_mapping.objective_evidence_is_eligible`). Vincular R1-06·b2 a la reevaluación que el residente ya
nombra lo volvería indistinguible del tercer comportamiento del mismo desafío: esa es la lectura gruesa que esta
capa existe para reemplazar.

**Los dos del encuadre entregado.** Aquí el material **existe** y lo que falta es el cableado hasta el registro:

* la **impresión de entrega** la traen seis casos catalogados, añadida a la presentación que el residente lee
  (`encounter_framing`, §5.1);
* el **contexto de casos recientes** es una frase de un turno explícitamente simulado, antepuesta a la presentación
  de un encuentro generado para R2-03.

Ninguno de los dos llega al registro: ni como campo de un paso, ni rellenando el `arrival` que el propio registro
reserva y que **nadie llena** (`clinical_trace.read(arrival=...)`). Y un criterio sólo puede nombrar campos de un
paso, así que no hay ruta de lectura. Cerrarlos exige una **versión nueva del registro**
(`clinical_trace.VERSION`, hoy `CT-1`) y un **registro sucesor** del ejemplo publicado: decisión docente y
arquitectónica, que este paquete no toma. §6.5.

### 5.1 Qué encuadre entrega cada caso, medido

`encounter_framing.survey()` recorre el banco congelado y dice, caso por caso, qué encuadre entrega: es el
inventario que la clase A de DF-25 pedía («declarar R1-07 por caso en los 6 casos con impresión de entrega
redactada»), producido como **evidencia** y no como afirmación. Declarar la oportunidad sigue siendo la decisión
docente, y este módulo no la toma.

Una competencia queda con **un solo** comportamiento vinculado (R1-06): si el marco se aprobara para lectura
formativa tal como está, su lectura sería estrecha en esa una, y eso debe decirse al leerla.

## 6. Qué se te pide decidir

1. **Lectura formativa, sí o no**, y si sí: ¿se muestra en pantalla, a quién (residente, docencia o ambas) y en qué
   momento del ciclo del encuentro?
2. **Instrumento de evaluación: pregunta aparte.** Hoy la respuesta registrada es no.
3. **Los cuatro huecos que quedan** (los otros cuatro se cerraron el 2026-12-21 contra campos que ya existían):
   para cada uno, si se afina la vinculación con un campo existente del registro, si se declara que este simulador
   no puede observarlo, o si espera un mecanismo clínico de la línea 3B.
4. **La tabla competencia × caso**: si se construye como declaración estática revisable, o si se sigue decidiendo
   por encuentro con la declaración congelada. El inventario del encuadre entregado (§5.1) es la evidencia con la
   que decidirlo para R1-07 y R2-03; ningún caso del banco declara hoy una oportunidad de desafío R.
5. **El encuadre entregado en el registro**: si la impresión de entrega y el contexto de casos recientes pasan a
   ser campos del registro del encuentro. Eso es una **versión nueva** del registro y un **registro sucesor** del
   ejemplo publicado; mientras no se decida, R1-07·b1 y R2-03·b2 seguirán sin poder leerse.

## 7. Lo que este paquete no hace

- No aprueba nada y no puntúa nada.
- No modifica el mapeo de competencias, los objetivos, la rúbrica ni la puntuación.
- No muestra ninguna lectura curricular en pantalla: hoy la pantalla docente muestra el **registro**.
