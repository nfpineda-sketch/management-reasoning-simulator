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

Once competencias (los once desafíos del currículo), 33 comportamientos observables, **29 vinculados** a campos del
registro del encuentro y **4 huecos** (§5). Un nivel incluye los anteriores.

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
| R2-04·b3 | Protects immediate patient needs while working through uncertainty. | sus campos son **de otra clase de observación** |
| R3-01·b2 | Compares that action with monitored reassessment using the actual response. | sus campos son **de otra clase de observación** |

**De diez a tres, sin una sola pregunta nueva (2026-12-28, tarde).** Por la mañana la cuarta clase dejó diez huecos;
la decisión docente de la tarde —«prioriza la vinculación con evidencia ya disponible… evita aumentar
innecesariamente el número de preguntas al residente»— cerró siete de ellos, y ninguno se cerró relajando la regla:

- **Cinco** se cerraron **nombrando en el léxico ranuras que el encuentro ya llenaba**. El formulario de la orden
  retenida pide `problem_representation` y `rationale` en **cada** decisión, y la página las muestra como *Working
  model* y *Rationale*; lo que faltaba era que el léxico de campos nombrara esas ranuras para estas frases. Una frase
  que pide que el residente **explique**, **relacione** o **conecte** se lee donde su justificación queda registrada;
  una que pide un **mecanismo** se lee en su representación del problema. Son `R1-05·b3`, `R1-07·b3`, `R2-01·b2`,
  `R2-01·b3`, `R2-02·b3` y `R2-05·b2` (seis frases, cinco huecos: `R2-01` aportaba dos).
- **Dos** —`R1-07·b1` y `R2-03·b2`— dejaron de ser «el registro no tiene campo» porque **ahora lo tiene**. Las
  casillas de encuadre quedaron cableadas en la página real del encuentro el mismo día (apagadas por omisión) y el
  lector `CT-4` lleva la respuesta a `framing_use`, **aparte** del material, que sigue en `context`. El léxico nombra
  la ranura de la **respuesta**, no la del material: lo que se lee es lo que esta persona dijo del traspaso o de los
  casos que vio antes, no lo que le entregaron. Su declaración de hueco **no se borró**: sigue escrita, marcada
  `CLOSED`, con qué la cerró (`curricular_behaviors.CLOSED_GAPS`).

**El que queda, y por qué cambió de signo.** `R2-04·b3` («Protects immediate patient needs while working through
uncertainty») **pasó** de observado a hueco, al revés que los otros siete. Por la mañana se justificaba dejarlo
observado con este argumento: añadir «uncertainty» al léxico movería el comportamiento, pero la palabra aparece en un
solo comportamiento de los 33, así que sería una excepción por desafío. La decisión docente del 2026-12-28 retira ese
argumento con todas sus letras: «la clasificación de un comportamiento debe depender de lo que pretende observar, no
de cuántos comportamientos comparten una palabra». Leída por lo que pide ver, la frase une dos observables con un
«mientras». La principal —que las necesidades inmediatas se atendieran— sí la muestra una orden con su prioridad. La
subordinada —que el residente estuviera trabajando **con** la incertidumbre— es un estado de su modelo de trabajo, y
ninguna orden lo muestra. Contarlo entero por su mitad fácil es lo que `TD-250` prohíbe, así que queda parcialmente
observable, con `priority` y `action.orders` como **corroborantes**.

Lo que lo cerraría **no** es añadir una pregunta: `R2-04·b1` ya pide al residente qué observaciones difieren de la
presentación esperada. Sería una decisión docente —que un modelo de trabajo sin resolver pueda inferirse de una
representación del problema que nombre lo que sigue abierto— o una ranura donde el residente diga qué **no** ha
resuelto. Ninguna de las dos se toma aquí.

**El cuarto hueco, y por qué los huecos suben (2026-12-30).** `R3-01·b2` («Compares that action with monitored
reassessment using the actual response») **pasó** de observado a hueco, por la tercera afirmación del mandato:
«registrar una decisión o una reevaluación no demuestra que el residente comprende sus consecuencias». La frase pide
que el residente **compare**; los dos únicos campos que lleva son las casillas de la reevaluación, que dicen **qué**
va a volver a mirar y **cuándo**, y no que haya comparado nada. Es el mismo argumento, palabra por palabra, con el
que la decisión del 2026-12-28 retiró `priority` y `action.orders`.

La regla ya no es una lista escrita a mano: es débil para razonamiento **todo** campo declarado para una clase que no
exige razonamiento (`curricular_behaviors.WEAK_FOR_REASONING`, derivado de `EVIDENCE_OF_THE_KIND`). Medido antes de
aplicarlo, derivar la regla da el mismo resultado —comportamiento por comportamiento— que añadir los dos campos a
mano, así que lo que cambió es el fundamento y no el criterio. **Los huecos suben de 3 a 4, y se dice así**: es la
única dirección en la que esta regla puede mover el conteo, y el mandato prohíbe inflar la cobertura para reducirlos.

Lo que **no** hace: no retira la evidencia de un comportamiento que pretende sólo reevaluación —la casilla de la
reevaluación sigue siendo la evidencia de su clase—. Lo que lo cerraría es evidencia en un campo de la clase que la
frase pretende (`reasoning.problem_representation`, `reasoning.rationale`), que el encuentro ya pide en cada
decisión: si este comportamiento debe leerse ahí es decisión docente y no se toma aquí.

**Precisión nueva: la cobertura por clase.** Que un comportamiento esté vinculado ya no significa que **todas** las
clases que su frase pretende tengan dónde leerse. `uncovered_kinds` lo dice en vez de taparlo: un comportamiento
puede estar observado por su justificación y seguir sin campo para su anticipación. Confundir las dos cosas es
exactamente lo que esta capa existe para no hacer.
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
   ejemplo publicado. (R1-07·b1 y R2-03·b2 **ya se leen** desde el 2026-12-28: su evidencia es la respuesta del
   residente, no el material. Lo que sigue pendiente es qué casos ofrecen cada elemento del encuadre: hoy 6 de 31
   ofrecen `HANDOVER_IMPRESSION`. *[Corrección del 2026-12-28: esta nota decía además «**0 de 31** ofrecen
   `RECENT_CASE_CONTEXT`». Es cierto por caso y **engañoso por la unidad**: ese elemento se indexa por
   **desafío**, no por caso (`encounter_framing.recent_case_context_of(challenge_id)`), y **1 de 8** desafíos lo
   ofrece —`R2-03`, vía el sesgo de disponibilidad—. `docs/PHASE6_RECENT_CASE_CONTEXT.md`]*)

## 7. Lo que este paquete no hace

- No aprueba nada y no puntúa nada.
- No modifica el mapeo de competencias, los objetivos, la rúbrica ni la puntuación.
- No muestra ninguna lectura curricular en pantalla: hoy la pantalla docente muestra el **registro**.
