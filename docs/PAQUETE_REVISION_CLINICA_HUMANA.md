# Paquete único de revisión clínica humana

**Generado.** Este archivo lo produce `review_package.render.render_all()` y se compara byte a byte con su
generador: **no se edita a mano**. Apartado 13 del mandato de ejecución nocturna del 2026-12-30.

**Qué es.** Paquete único de revisión clínica humana. Ninguna persona docente ha revisado ninguna de estas trayectorias: este documento las deja preparadas, no las valida. Nada de lo que contiene está validado clínicamente.

Es **un solo texto** con las trayectorias que esperan una revisión clínica humana, ordenadas por cuánta
integración desbloquea revisarlas, y con las ocho piezas que el mandato enumera para cada una. Está escrito para
leerse de corrido y decidir sin abrir diez expedientes: lo que cada expediente necesita está dentro del
expediente, y los enlaces son para comprobar, no para entender.

**Qué no es.** No corre fisiología, no genera ni regenera ninguna trayectoria, no recalcula ningún digesto
histórico, no toca `clinical_core/`, el lector, las concesiones ni las instantáneas, no cablea ninguna pantalla,
no concede ninguna autoridad —`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`— y **no registra ninguna revisión**
**humana**. Empaquetar no es certificar, y certificar no es validar clínicamente.

**La regla dura.** Ninguna persona docente ha revisado ninguna de estas trayectorias. Ninguna firma, ningún
veredicto y ninguna fecha de revisión aparecen aquí, porque no existen. Si alguna vez aparecen, será porque una
persona las puso, no porque este documento las supusiera.

**Qué NO se te pide.** No se te pide una magnitud suelta. Cada decisión de este paquete se pregunta sobre una
trayectoria completa y con su consecuencia clínica al lado; lo que el mandato prohíbe —pedir números aislados—
no se hace aquí.

## 1. Cómo se lee esto, y qué se decide

Cada expediente trae las ocho piezas en este orden, y siempre el mismo:

| Pieza | Qué contesta |
|---|---|
| **Contexto** | quién es el paciente y qué conjunto lo trae |
| **Arribo** | el estado fisiológico con el que llega, como el registro lo declara |
| **Intervenciones** | qué se hizo, y qué de lo planeado no llegó a hacerse |
| **Cronología** | en qué minuto ocurrió cada paso y cuánto avanzó el reloj |
| **Respuesta** | de dónde a dónde fue cada variable, y cuál no se movió |
| **Fundamento fisiológico** | qué mecanismo produce lo que se ve, y qué motor lo produce |
| **Incertidumbre** | qué no se sabe, y qué una revisión de esto no podría concluir |
| **Decisión concreta** | qué se te pide decidir, con las palabras de su fila del registro |

Lo que un grupo entero comparte —el paciente, el arribo, el mecanismo, las limitaciones— va **una vez**, al
principio del expediente. Debajo, cada trayectoria trae sólo lo que la distingue. Así, leer un expediente es
leer un paciente y después diez o veinte maneras de manejarlo, no veinte veces el mismo preámbulo.

**El idioma de la evidencia.** Las frases clínicas de cada trayectoria van **tal como están selladas** en su
registro —en inglés donde el registro las selló en inglés—, porque un registro sellado no se reescribe y una
traducción hecha aquí pondría palabras que nadie aprobó donde va la evidencia. La estructura, el fundamento, la
incertidumbre y la decisión son de este documento, y van en español.

**Dónde se asienta lo que decidas.** Aquí no. Este documento no tiene formulario, no guarda nada y no cambia de
estado al leerlo. Lo que decidas se asienta donde el proyecto asienta las decisiones: el Decision File
(`docs/COLA_DECISIONES_AI_ADVISOR.md`) y, si deja de estar pendiente, la fila correspondiente del registro único
(`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`). Para los grupos que **sí** tienen pantalla, la revisión
interactiva —con su primera impresión ciega y su bloqueo irreversible— sigue siendo la *Faculty Trajectory
Review* que ya existe; este texto no la reemplaza y no la simula.

### El inventario, medido

| | |
|---|---:|
| trayectorias vivas en los registros sellados | **81** |
| de ellas, con un veredicto humano sellado | 26 |
| **de ellas, esperando revisión humana** | **55** |
| grupos que esperan revisión | **4** |
| de esos grupos, abribles hoy por una persona docente | 2 |
| trayectorias abribles hoy | **38** |
| digestos de registro que no recomputan | 0 |

Las cifras salen del censo de `trajectory_package.census`, que lee `docs/revision/` y no declara ningún número a
mano. Este paquete lo **reutiliza**: no vuelve a contar lo que ya estaba contado.

## 2. El orden de desbloqueo, y por qué es ése

El mandato pide priorizar «las que desbloquean mayor integración». El orden sale de una **regla lexicográfica**
**declarada** sobre cantidades **medidas**, aplicada en este orden:

| # | Cantidad | Sentido | Por qué |
|---:|---|---|---|
| 1 | `revisable_hoy` | de mayor a menor | un grupo que hoy nadie puede abrir no desbloquea nada hasta que su bloqueo se levante |
| 2 | `decisiones_que_informaria` | de mayor a menor | cuántas decisiones del registro único informaría una revisión de este grupo, medido trayectoria por trayectoria |
| 3 | `compuertas_aguas_abajo` | de mayor a menor | cuántas compuertas nombradas del árbol quedan aguas abajo de esa revisión |
| 4 | `trayectorias_sin_veredicto` | de mayor a menor | cuántas trayectorias del grupo esperan todavía un juicio humano |
| 5 | `set_id` | alfabético | a igualdad de todo lo anterior, por nombre: nunca por una cifra |

**Lo que este orden no es.**

* No es un puntaje: ninguna de las cantidades se suma, se pondera ni se convierte en un número único.
* No es un ranking de calidad clínica: el orden dice qué trabajo destraba más, no qué trayectoria es mejor.
* No es un juicio: las cinco cantidades van mostradas una por una para que cualquiera rehaga el orden con otro criterio.

Aplicada, da esto, y las cinco cantidades van a la vista para que puedas rehacerlo con otro criterio:

| Orden | Expediente | ¿Abrible hoy? | Decisiones que informaría | Compuertas aguas abajo | Trayectorias sin veredicto |
|---:|---|---|---:|---:|---:|
| A | `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2` | **sí** | 7 | 1 | 20 |
| B | `OPIOID_ALTERNATIVE_TRAJECTORY_FACULTY_REVIEW_SUCCESSOR_1` | **sí** | 2 | 0 | 18 |
| C | `COMMON_TONE_V1_MULTIFAMILY_FACULTY_REVIEW_SUCCESSOR_1` | no | 1 | 2 | 5 |
| D | `JOINT_REGION_V1_CANDIDATE` | no | 0 | 3 | 12 |

**La cadena que de verdad desbloquea, medida.** Hoy la hemorragia digestiva es el primero no porque sea la
familia favorita, sino porque se puede abrir y es el grupo que más decisiones informa:
**7** a la vez, frente a **2** de `OPIOID_ALTERNATIVE_TRAJECTORY_FACULTY_REVIEW_SUCCESSOR_1` y **1** de `COMMON_TONE_V1_MULTIFAMILY_FACULTY_REVIEW_SUCCESSOR_1` y **0** de `JOINT_REGION_V1_CANDIDATE`. Detrás de él, la cadena medida es: certificar el
núcleo activo → declarar el lector del tono común en el adaptador de la familia → autoridad sobre más
observables (`TD-843`, dos puertas **en serie**). Las trayectorias con una orden de norepinefrina son las que
alimentan esa cadena, y están todas en el expediente A.

---

## 3. Expediente A — `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`

**20 trayectorias · abrible hoy · 7 decisiones del registro único**

* **Registro sellado:** `docs/revision/PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json`
* **Tipo de registro:** `PHASE3_GI_STAGE_3B_REVIEW_SET`
* **Cómo se abre:** la pantalla de `faculty_gi_review.py`, que `app.py` ya entrega al lanzador docente

### 3.1 Contexto

> A 57-year-old man presents after nearly fainting when standing. He looks pale and says he feels profoundly weak. The findings below are the development model's, minute by minute, with what was done marked on them.

Lo que el propio registro dice que es:

> Ten management paths from the same arrival, on both development cases of the upper gastrointestinal bleed, each recorded as one clinical picture over two hours. The paths, their priorities and their proposed meanings are the ones already reviewed; what is new is that every finding is shown together instead of the pressure alone.

Los hechos de base que el registro declara para todas sus trayectorias:

* Upper gastrointestinal bleeding, bleeding throughout.
* No definitive control of the bleeding occurs in any of these trajectories.
* Every trajectory ends at the development boundary, two hours after arrival.

**Rótulo del propio registro:** SYNTHETIC DEVELOPMENT CASE

### 3.2 Arribo

Este grupo recorre **2** arribos distintos; cada uno con varios manejos.

| Arribo, como el registro lo declara | Quién, según el propio registro | Trayectorias que llegan así |
|---|---|---:|
| consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96 | `72-year-old woman` | 10 |
| consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97 | `57-year-old man` | 10 |

Arribos distintos medidos en el grupo: **2**. Cuáles trayectorias llegan con cuál está en 3.9.

### 3.3 Intervenciones

Lo que se hizo, por trayectoria, va en 3.9. Aquí, lo que el grupo tiene en común:

| Intervención ejecutada en alguna trayectoria del grupo |
|---|
| Decrease norepinephrine to 5 mcg/min. Reassess in 15 minutes. |
| Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes. |
| Give 1 litre of normal saline over 60 minutes. Reassess in 15 minutes. |
| Increase norepinephrine to 10 mcg/min. Reassess in 15 minutes. |
| Increase norepinephrine to 15 mcg/min. Reassess in 15 minutes. |
| Increase norepinephrine to 20 mcg/min. Reassess in 15 minutes. |
| Increase norepinephrine to 8 mcg/min. Reassess in 15 minutes. |
| Start norepinephrine at 10 mcg/min. Reassess in 15 minutes. |
| Start norepinephrine at 2 mcg/min. Reassess in 15 minutes. |
| Start norepinephrine at 5 mcg/min. Reassess in 15 minutes. |
| Stop norepinephrine. Reassess in 15 minutes. |

**Pasos del plan que el encuentro no dio.** El registro los declara, y por eso un título puede prometer un
manejo que su curso no contiene:

| Orden que el plan pedía | Por qué no ocurrió | Trayectorias |
|---|---|---|
| Decrease norepinephrine to 5 mcg/min. Reassess in 15 minutes. | The step before it was never given, so this one was never reached. | `3B-F-E` |
| Increase norepinephrine to 8 mcg/min. Reassess in 15 minutes. | The step before it was never given, so this one was never reached. | `3B-F-D` |
| Start norepinephrine at 10 mcg/min. Reassess in 15 minutes. | The plan called for this order once the blood pressure was low again. From minute 15 on it was never low at a decision point by the plan's own reading (systolic below 90 mmHg or mean below 65 mmHg), so the order was never given. | `3B-F-E`, `3B-F-J` |
| Start norepinephrine at 2 mcg/min. Reassess in 15 minutes. | The plan called for this order once the blood pressure was low again. From minute 15 on it was never low at a decision point by the plan's own reading (systolic below 90 mmHg or mean below 65 mmHg), so the order was never given. | `3B-F-D` |
| Start norepinephrine at 5 mcg/min. Reassess in 15 minutes. | The plan called for this order once the blood pressure was low again. From minute 15 on it was never low at a decision point by the plan's own reading (systolic below 90 mmHg or mean below 65 mmHg), so the order was never given. | `3B-F-B` |
| Stop norepinephrine. Reassess in 15 minutes. | The step before it was never given, so this one was never reached. | `3B-F-E`, `3B-F-J` |

### 3.4 Cronología

| | |
|---|---|
| pasos por trayectoria | 8 |
| avance del reloj por paso (min) | 15 |
| último minuto con lectura | 120 |

**La frontera del modelo de desarrollo, con las palabras del registro:**

> Development model boundary. This development encounter covers only the initial resuscitation of an upper gastrointestinal bleed, up to two hours after arrival. The bleeding has not been controlled in this encounter: definitive control of the bleeding source is outside this development model. Reaching this point does not mean that the patient has recovered, that the bleeding has stopped, that management is complete, or that discharge is safe.

### 3.5 Respuesta

De dónde a dónde va cada variable en el grupo, medido sobre las series selladas. Un rango por variable, con
el número de trayectorias en que esa variable **no se mueve**:

| Variable | Primer valor (rango del grupo) → último valor (rango del grupo) | No se mueve en |
|---|---|---:|
| `crt_s` | 3,98 – 5,01 → 4,44 – 6,81 | 0 de 20 |
| `dbp` | 53,82 – 62,34 → 33,17 – 67,73 | 0 de 20 |
| `hb` | 6,39 – 6,71 → 5,94 – 8,16 | 0 de 20 |
| `hr` | 112 – 124,08 → 112 – 138,41 | 1 de 20 |
| `lactate` | 3,4 – 4,4 → 3,4 – 4,9 | 10 de 20 |
| `map` | 65,12 – 74,41 → 40,13 – 80,84 | 0 de 20 |
| `respiratory_rate` | 24 – 26 → 24 – 27,71 | 10 de 20 |
| `sbp` | 87,71 – 98,55 → 54,05 – 107,06 | 0 de 20 |
| `spo2` | 96 – 97 → 96 – 97 | 20 de 20 |

### 3.6 Fundamento fisiológico

**Esto no lo afirma este documento.** Sale de tres sitios, y los tres se citan: lo que el registro declara de
sí mismo, de qué candidato del núcleo salió, y qué motor produce cada variable, medido trayectoria por
trayectoria.

| | |
|---|---|
| candidato del núcleo del que salieron | `PHASE2_AMENDMENT_3` |
| cómo se resolvió ese candidato | `PROVENANCE_CORE_DIGEST` |
| estado de ese candidato en el linaje **hoy** | `CERTIFIED` |
| ¿la sesión se abrió con el linaje rechazando el núcleo activo? | no |
| variables que se muestran desde el núcleo común | `crt_s`, `hr`, `respiratory_rate`, `sbp`, `spo2` |
| variables que se muestran desde el motor heredado | `crt_s`, `hr`, `respiratory_rate`, `sbp`, `spo2` |

**La auditoría de coherencia que el registro trae**, citada y no recalculada:

| | |
|---|---:|
| trayectorias auditadas | 20 |
| variables con una diferencia medida entre los dos motores | 4 |
| **violaciones** | **0** |
| comprobaciones que no pudieron correr | 0 |

Cero violaciones **no** significa que la presentación clínica sea la correcta: significa que los
mecanismos comunes no se contradicen entre sí. Las dos cosas son distintas, y es la segunda la que está
medida.

**Dónde difieren los dos motores**, variable por variable, con el primer ejemplo que el registro trae.
Una diferencia no es un error de ninguno de los dos: ninguno es patrón de referencia.

| Variable | Minutos con diferencia | Primer ejemplo, citado |
|---|---:|---|
| `consciousness` | 8 | consciousness: the shared mechanism says 'Unresponsive' and the room shows 'Alert' (4 decision point(s)) (minuto 75, `gi_bleed_57m` camino F) |
| `crt_s` | 12 | crt_s: the core says 5.0 and the room shows 2.7 (8 decision point(s), widest gap 2.3) (minuto 75, `gi_bleed_57m` camino A) |
| `hr` | 20 | hr: the core says 124.0 and the room shows 109 (8 decision point(s), widest gap 15.0) (minuto 60, `gi_bleed_57m` camino A) |
| `respiratory_rate` | 20 | respiratory_rate: the core says 26.0 and the room shows 17 (8 decision point(s), widest gap 9.0) (minuto 60, `gi_bleed_57m` camino A) |

**Variables comunes inertes**, es decir, las que mantienen un solo valor:

| Variable | En cuántas trayectorias |
|---|---:|
| `hr` | 1 de 20 |
| `lactate` | 10 de 20 |
| `respiratory_rate` | 10 de 20 |
| `spo2` | 20 de 20 |

**Divergencia de mecanismo medida — `consciousness_follows_a_mechanism`** (3 ejemplos). El primero,
citado:

> minuto 113, `gi_bleed_57m` camino A: the shown level changed (0 to 1) while the shared neurologic state F did not (0.0): under the default profile the level is a pressure and saturation ladder

**Dos mediciones de esta misma jornada que cambian qué se te pregunta.** Las hizo **otra línea de**
**trabajo** de esta noche y **esta capa no las volvió a medir**: van citadas con su fuente, no como
resultado propio.

* **`GI_D3_IS_NOT_A_MAGNITUDE_DECISION`** — Las tres ganancias que la vía ácido-base del núcleo exige juntas valen LO MISMO en las 13 familias que las declaran —`deficit_to_acid_gain` 0,16166666666666665, `acid_clearance_tau_min` 120,0, `acid_to_drive_gain` 2,0— y coinciden dígito a dígito con el candidato que el núcleo validó por su cuenta. No hay región candidata que recorrer: la hemorragia digestiva es la única familia que no las declara.
  *Qué cambia:* `GI-D3` deja de ser una decisión de magnitud y pasa a ser una decisión clínica: si una hemorragia digestiva produce ácido por el mismo acoplamiento déficit→ácido que un infarto o una crisis asmática. El residuo de su fila, que pedía «la posición dentro de la región candidata», queda superado por medición.
  *Fuente:* medición del 2026-12-30 sobre los 15 casos con adaptador registrado, línea de la hemorragia digestiva · verificado por esta capa: **no**
* **`ARRIVAL_BICARBONATE_AND_PACO2_WERE_NOT_CARRIED_TO_THE_TWO_GI_CASES`** — El bicarbonato y la PaCO₂ de llegada los escribe el banco de casos. En 13 de 15 casos el ancla es exactamente el valor que el banco calcula de su propio gas; a los dos casos de la hemorragia digestiva no se les trasladaba, y tenían `None` mientras el banco sí declara el suyo (7,37/31 → HCO3 17,3 y 7,40/33 → HCO3 19,8), de modo que el núcleo les imponía la referencia universal 24,0/40,0.
  *Qué cambia:* Nada que decidir: es un hueco de TRASLADO, no una decisión clínica. Importa aquí porque explica en parte por qué la respiración y el lactato de estas trayectorias no se mueven, y por tanto por qué el expediente A pregunta primero qué mecanismo encender.
  *Fuente:* medición del 2026-12-30 sobre los 15 casos con adaptador registrado, línea de la hemorragia digestiva · verificado por esta capa: **no**

### 3.7 Incertidumbre

Las limitaciones que el propio registro sella, citadas:

* **`BLEEDING_NOT_CONTROLLED`** — The bleeding continues in every trajectory: none of them controls it, and each ends at a development boundary before definitive control.
* **`ONLY_THE_BLOOD_PRESSURE_IS_AUTHORITATIVE`** — Only the blood pressure is produced with authority by the development model today. Every other finding shown here is computed by the same model but has no authority: the room a resident would see takes it from the earlier engine.
* **`SOME_FINDINGS_DO_NOT_MOVE`** — Under the configuration these trajectories ran with, some findings move much less than a bedside would expect, and some do not move at all: the saturation holds one value in every trajectory, and the respiratory rate and the lactate hold one value in half of them. Where a finding does move, it may still not respond to treatment. Which of these mechanisms should be switched on is the first thing this review is asked about.
* **`TWO_ENGINES_IN_ONE_ROOM`** — The findings beside each reading are what the earlier engine showed at the same minute. The two differ, and the difference is reported with the review: neither is a reference standard for the other.
* **`CONSCIOUSNESS_HAS_TWO_READINGS`** — Consciousness is shown twice: as the room showed it, and as the shared mechanism would read it. Neither reaches a resident today, and the choice between them is a faculty decision this review feeds.
* **`SOURCE_CONTROL_NOT_REPRESENTED`** — Definitive control of the bleeding and rebleeding after it are not represented in these trajectories. What exists of them, and what is missing, is stated apart from this review.
* **`RED_CELL_RESPONSE_AT_THE_LOW_END`** — The pressure response to red cells is at the low end of what was ratified for development (a monitored limitation, not recalibrated).
* **`SCRIPTED_PATHS`** — Every path is a scripted development path: no resident typed these orders and no resident reasoning is shown. The priorities and the proposed meanings are proposals for faculty review.

Y lo que una revisión de estas trayectorias **no podría concluir**, medido trayectoria por trayectoria y
no declarado por conjunto:

| Razón | En cuántas trayectorias | Qué dice |
|---|---:|---|
| `A_STEP_OF_THE_PLAN_NEVER_OCCURRED` | 4 | El plan de esta trayectoria declara un paso que el encuentro no dio, así que su título promete un manejo que el curso no contiene: Start norepinephrine at 5 mcg/min. Reassess in 15 minutes.. |
| `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD` | 20 | Al lado de cada lectura va lo que el motor heredado mostraba en el mismo minuto. Una diferencia no es un error y la cercanía no es un acierto: ninguno de los dos es patrón de referencia. |
| `SOME_OBSERVABLES_NEVER_MOVE` | 20 | Estos observables mantienen un solo valor en toda la trayectoria y revisarlos no informa nada de su mecanismo: lactate, respiratory_rate, spo2. |
| `THIS_SCREEN_REPEATS_ANOTHER_COURSE` | 4 | Esta pantalla repite el curso de 3B-F-A: un juicio sobre ella es un juicio sobre esa otra, no sobre un manejo distinto. |

### 3.8 Decisión concreta

Esto es lo que se te pide. Cada fila es una decisión del registro único, con **las palabras de su propia**
**fila** y con las trayectorias de este expediente que traen aquello sobre lo que pregunta.

#### `C-L1`

* **Lo que su fila dice:** las tres limitaciones siguen declaradas y ninguna autoridad depende de ellas. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta**
* **Qué decide una revisión:** si las tres limitaciones declaradas de la vía común de tono son aceptables, empezando por la consciencia bajo soporte vasoconstrictor, que sigue abierta.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `A_VASOPRESSOR_ORDER_IS_CARRIED_OUT`
* **Trayectorias de este expediente que lo traen (10):** `3B-F-C`, `3B-F-F`, `3B-F-I`, `3B-M-B`, `3B-M-C`, `3B-M-D`, `3B-M-E`, `3B-M-F`, `3B-M-I`, `3B-M-J`

#### `GI-D3`

* **Lo que su fila dice:** desarrollar la respiración desde la fisiología ácido-base y ventilatoria
* **Qué decide una revisión:** si una hemorragia digestiva produce ácido por el MISMO acoplamiento déficit→ácido que un infarto o una crisis asmática; medido esta jornada, elegir la magnitud ya no es parte de la pregunta.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `A_RESPIRATORY_RATE_THAT_DOES_NOT_RESPOND`
* **Trayectorias de este expediente que lo traen (10):** `3B-F-A`, `3B-F-B`, `3B-F-D`, `3B-F-E`, `3B-F-J`, `3B-M-A`, `3B-M-B`, `3B-M-D`, `3B-M-E`, `3B-M-J`

  **Premisa superada.** El residuo de su fila dice que «declarar las ganancias sigue siendo declarar magnitudes: exige la posición dentro de la región candidata». Medido el 2026-12-30 sobre los 15 casos con adaptador registrado, esa región no existe: las tres ganancias que el núcleo exige juntas valen lo mismo en las 13 familias que las declaran (`deficit_to_acid_gain` 0,16166666666666665, `acid_clearance_tau_min` 120,0, `acid_to_drive_gain` 2,0) y coinciden dígito a dígito con el candidato que el núcleo validó por su cuenta. La hemorragia digestiva es la única excepción, de modo que lo que queda es clínico y no una magnitud.

#### `M-3`

* **Lo que su fila dice:** qué motor acierta en el relleno bajo transfusión es juicio clínico
* **Qué decide una revisión:** qué motor acierta en el relleno capilar bajo transfusión, que es la única divergencia medida entre los dos.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `TWO_ENGINE_READINGS_OF_CAPILLARY_REFILL_THAT_DIFFER`, `A_TRANSFUSION_IS_CARRIED_OUT`
* **Trayectorias de este expediente que lo traen (12):** `3B-F-A`, `3B-F-B`, `3B-F-C`, `3B-F-D`, `3B-F-E`, `3B-F-J`, `3B-M-A`, `3B-M-B`, `3B-M-C`, `3B-M-D`, `3B-M-E`, `3B-M-J`

#### `GI-D1`

* **Lo que su fila dice:** la caída de la hemoglobina en dos horas exige un ancla clínica de g/dL por hora de hemorragia no controlada, **que el repositorio no tiene**
* **Qué decide una revisión:** si la caída de hemoglobina de estas dos horas es la que una hemorragia digestiva no controlada produce, leída sobre un paciente y no sobre una constante.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `HAEMOGLOBIN_MOVES`, `A_TRANSFUSION_IS_CARRIED_OUT`
* **Trayectorias de este expediente que lo traen (12):** `3B-F-A`, `3B-F-B`, `3B-F-C`, `3B-F-D`, `3B-F-E`, `3B-F-J`, `3B-M-A`, `3B-M-B`, `3B-M-C`, `3B-M-D`, `3B-M-E`, `3B-M-J`

#### `GI-D2`

* **Lo que su fila dice:** la ganancia por unidad de glóbulos la fija el mismo ancla: una decisión sobre una fija la otra
* **Qué decide una revisión:** cuánto sube la hemoglobina por unidad transfundida, sabiendo que decidirlo fija también GI-D1.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `HAEMOGLOBIN_MOVES`, `A_TRANSFUSION_IS_CARRIED_OUT`
* **Trayectorias de este expediente que lo traen (12):** `3B-F-A`, `3B-F-B`, `3B-F-C`, `3B-F-D`, `3B-F-E`, `3B-F-J`, `3B-M-A`, `3B-M-B`, `3B-M-C`, `3B-M-D`, `3B-M-E`, `3B-M-J`

#### `GI-D4`

* **Lo que su fila dice:** si el lactato del núcleo es demasiado lento o el de la sala demasiado rápido exige un ancla de mmol/L por hora de hipoperfusión, que el repositorio tampoco tiene
* **Qué decide una revisión:** cuál de los dos lactatos describe a este paciente, cuando el del núcleo y el de la sala no coinciden.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `LACTATE_MOVES`
* **Trayectorias de este expediente que lo traen (10):** `3B-F-C`, `3B-F-F`, `3B-F-G`, `3B-F-H`, `3B-F-I`, `3B-M-C`, `3B-M-F`, `3B-M-G`, `3B-M-H`, `3B-M-I`

#### `canales_consciencia`

* **Lo que su fila dice:** cuántos canales hay es la pregunta, y de eso depende si una intervención puede revertir lo que causó
* **Qué decide una revisión:** cuál de las dos lecturas de la consciencia describe a este paciente, cuando no coinciden.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `TWO_CONSCIOUSNESS_READINGS_THAT_DIFFER`
* **Trayectorias de este expediente que lo traen (8):** `3B-F-F`, `3B-F-G`, `3B-F-H`, `3B-F-I`, `3B-M-F`, `3B-M-G`, `3B-M-H`, `3B-M-I`

**Y lo que este expediente NO decide**, dicho en vez de callado. Una revisión de estas trayectorias no
informa estas decisiones, cada una con su razón medida:

| Decisión | Por qué no |
|---|---|
| `M-4` | la fila del registro único nombra ella misma «las 18 trayectorias del opioide»: su alcance no se deduce de un rasgo |
| `M-5` | la fila habla del «control más allá del minuto 20 del opioide», que es un límite medido de esa familia y de ninguna otra |
| `C-D18` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D17` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D19` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D23` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |

### 3.9 Trayectoria por trayectoria

Lo común ya está arriba. De cada trayectoria va sólo lo que la distingue, en el mismo orden de las ocho
piezas.

#### `3B-M-A` — 57-year-old man · Volume + blood

*Upper GI bleed, 57-year-old man: early crystalloid and blood, then reassessment only*

* **Contexto · qué pregunta este camino:** Early crystalloid and blood, then reassessment only: is the pressure response, and its later erosion while the bleeding continues, coherent in direction and timing, and does the management trace avoid any implication of control of the bleeding?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,98 → 5,44; `dbp` 54,3 → 48,06; `hb` 6,71 → 8,16; `hr` 124 → 126,75; `lactate` 4,4 → 4,4 (**no se mueve**); `map` 65,7 → 58,14; `respiratory_rate` 26 → 26 (**no se mueve**); `sbp` 88,49 → 78,32; `spo2` 97 → 97 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-M-B` — 57-year-old man · Then norepinephrine

*Upper GI bleed, 57-year-old man: crystalloid and blood, hypotension again, then norepinephrine*

* **Contexto · qué pregunta este camino:** Volume and blood, then norepinephrine when the pressure is low again: is the added pressure support, and its erosion while the bleeding continues, coherent, and is the vasopressor shown as temporary support rather than treatment of the bleeding?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.; min 75 · Start norepinephrine at 5 mcg/min. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,98 → 5,64; `dbp` 54,3 → 54,4; `hb` 6,71 → 8,16; `hr` 124 → 124 (**no se mueve**); `lactate` 4,4 → 4,4 (**no se mueve**); `map` 65,7 → 65,82; `respiratory_rate` 26 → 26 (**no se mueve**); `sbp` 88,49 → 88,66; `spo2` 97 → 97 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-M-C` — 57-year-old man · Norepinephrine first

*Upper GI bleed, 57-year-old man: norepinephrine first, crystalloid and blood later*

* **Contexto · qué pregunta este camino:** Norepinephrine first, volume and blood later: are the early support, its fading while no volume is given, and the later response to volume and blood coherent in order and timing?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.; min 30 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 5,01 → 5,64; `dbp` 53,82 → 58,99; `hb` 6,7 → 8,15; `hr` 124,08 → 124; `lactate` 4,4 → 4,51; `map` 65,12 → 71,38; `respiratory_rate` 26 → 26,39; `sbp` 87,71 → 96,14; `spo2` 97 → 97 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `M-3`, `GI-D1`, `GI-D2`, `GI-D4`

#### `3B-M-D` — 57-year-old man · Rate increased

*Upper GI bleed, 57-year-old man: initial resuscitation, norepinephrine, then a rate increase*

* **Contexto · qué pregunta este camino:** Resuscitation, norepinephrine, then a rate increase while the pressure is still low: does the pressure follow the increase and then erode while the bleeding continues, and is that read as temporary support?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.; min 75 · Start norepinephrine at 2 mcg/min. Reassess in 15 minutes.; min 105 · Increase norepinephrine to 8 mcg/min. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,98 → 5,7; `dbp` 54,3 → 56,36; `hb` 6,71 → 8,16; `hr` 124 → 124,02; `lactate` 4,4 → 4,4 (**no se mueve**); `map` 65,7 → 68,19; `respiratory_rate` 26 → 26 (**no se mueve**); `sbp` 88,49 → 91,85; `spo2` 97 → 97 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-M-E` — 57-year-old man · Weaned and stopped

*Upper GI bleed, 57-year-old man: initial resuscitation, norepinephrine, improvement, then a rate decrease and a stop*

* **Contexto · qué pregunta este camino:** Resuscitation, norepinephrine, then a rate decrease and a stop after improvement: does the pressure fall back causally, and does the trace avoid reading the earlier improvement as recovery?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.; min 75 · Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.; min 90 · Decrease norepinephrine to 5 mcg/min. Reassess in 15 minutes.; min 105 · Stop norepinephrine. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,98 → 5,44; `dbp` 54,3 → 48,09; `hb` 6,71 → 8,16; `hr` 124 → 126,73; `lactate` 4,4 → 4,4 (**no se mueve**); `map` 65,7 → 58,19; `respiratory_rate` 26 → 26 (**no se mueve**); `sbp` 88,49 → 78,38; `spo2` 97 → 97 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-M-F` — 57-year-old man · Vasopressor alone

*Upper GI bleed, 57-year-old man: norepinephrine without volume or blood*

* **Contexto · qué pregunta este camino:** Norepinephrine without volume or blood: are the early rise and the later course coherent in direction and timing, and how does the trace read the early rise?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 5,01 → 6,75; `dbp` 53,82 → 39,56; `hb` 6,7 → 6,32; `hr` 124,08 → 137,15; `lactate` 4,4 → 4,9; `map` 65,12 → 47,86; `respiratory_rate` 26 → 27,71; `sbp` 87,71 → 64,47; `spo2` 97 → 97 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 8 lecturas**, la primera en el minuto 75: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D4`, `canales_consciencia`

#### `3B-M-G` — 57-year-old man · Slow crystalloid

*Upper GI bleed, 57-year-old man: slow crystalloid alone*

* **Contexto · qué pregunta este camino:** Slow crystalloid alone: is the trajectory coherent with a measure that does not keep up with the bleeding?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 60 minutes. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 5,01 → 6,39; `dbp` 53,89 → 35,27; `hb` 6,69 → 6,22; `hr` 124,05 → 137,01; `lactate` 4,4 → 4,71; `map` 65,2 → 42,67; `respiratory_rate` 26 → 27,08; `sbp` 87,82 → 57,48; `spo2` 97 → 97 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 8 lecturas**, la primera en el minuto 90: la sala dice «Drowsy» y el mecanismo compartido «Alert»
* **Fundamento · el relleno capilar de los dos motores difiere** en 7 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D4`, `canales_consciencia`

#### `3B-M-H` — 57-year-old man · No treatment

*Upper GI bleed, 57-year-old man: no treatment for two hours*

* **Contexto · qué pregunta este camino:** No treatment for two hours: is the course coherent in direction and timing?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 5,01 → 6,54; `dbp` 53,82 → 33,17; `hb` 6,7 → 6,32; `hr` 124,08 → 138,41; `lactate` 4,4 → 4,75; `map` 65,12 → 40,13; `respiratory_rate` 26 → 27,22; `sbp` 87,71 → 54,05; `spo2` 97 → 97 (**no se mueve**)
* **Las dos consciencias difieren en 3 de 8 lecturas**, la primera en el minuto 75: la sala dice «Drowsy» y el mecanismo compartido «Alert»
* **Fundamento · el relleno capilar de los dos motores difiere** en 6 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D4`, `canales_consciencia`

#### `3B-M-I` — 57-year-old man · Escalation, no volume

*Upper GI bleed, 57-year-old man: norepinephrine escalated each time the pressure is low again, with no volume or blood*

* **Contexto · qué pregunta este camino:** Norepinephrine escalated each time the pressure is low again, while no volume or blood is given: is the course coherent with each escalation in direction and timing?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Start norepinephrine at 5 mcg/min. Reassess in 15 minutes.; min 45 · Increase norepinephrine to 10 mcg/min. Reassess in 15 minutes.; min 60 · Increase norepinephrine to 15 mcg/min. Reassess in 15 minutes.; min 75 · Increase norepinephrine to 20 mcg/min. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 5,01 → 6,81; `dbp` 53,82 → 41,46; `hb` 6,7 → 6,32; `hr` 124,08 → 136,27; `lactate` 4,4 → 4,89; `map` 65,12 → 50,16; `respiratory_rate` 26 → 27,65; `sbp` 87,71 → 67,57; `spo2` 97 → 97 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 8 lecturas**, la primera en el minuto 75: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D4`, `canales_consciencia`

#### `3B-M-J` — 57-year-old man · Stopped too early

*Upper GI bleed, 57-year-old man: norepinephrine stopped at the next reading after a transient rise*

* **Contexto · qué pregunta este camino:** Norepinephrine stopped at the next reading after a transient rise: does the pressure fall back causally, and is the transient rise read as temporary support?
* **Arribo:** consciousness Alert · dbp 54 · hb 6,7 · hr 124 · lactate 4,4 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.; min 75 · Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.; min 90 · Stop norepinephrine. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,98 → 5,44; `dbp` 54,3 → 48,06; `hb` 6,71 → 8,16; `hr` 124 → 126,75; `lactate` 4,4 → 4,4 (**no se mueve**); `map` 65,7 → 58,14; `respiratory_rate` 26 → 26 (**no se mueve**); `sbp` 88,49 → 78,32; `spo2` 97 → 97 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-F-A` — 72-year-old woman · Volume + blood

*Upper GI bleed, 72-year-old woman: early crystalloid and blood, then reassessment only*

* **Contexto · qué pregunta este camino:** Early crystalloid and blood, then reassessment only: is the pressure response, and its later erosion while the bleeding continues, coherent in direction and timing, and does the management trace avoid any implication of control of the bleeding?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 3,98 → 4,44; `dbp` 62,34 → 55,18; `hb` 6,41 → 7,91; `hr` 112 → 114,75; `lactate` 3,4 → 3,4 (**no se mueve**); `map` 74,41 → 65,86; `respiratory_rate` 24 → 24 (**no se mueve**); `sbp` 98,55 → 87,22; `spo2` 96 → 96 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-F-B` — 72-year-old woman · Then norepinephrine

*Upper GI bleed, 72-year-old woman: crystalloid and blood, hypotension again, then norepinephrine*

* **Contexto · qué pregunta este camino:** Volume and blood, then norepinephrine when the pressure is low again: is the added pressure support, and its erosion while the bleeding continues, coherent, and is the vasopressor shown as temporary support rather than treatment of the bleeding?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Lo que el plan pedía y no ocurrió:** Start norepinephrine at 5 mcg/min. Reassess in 15 minutes.
* **Esta pantalla repite el curso de** `3B-F-A`
* **Respuesta:** `crt_s` 3,98 → 4,44; `dbp` 62,34 → 55,18; `hb` 6,41 → 7,91; `hr` 112 → 114,75; `lactate` 3,4 → 3,4 (**no se mueve**); `map` 74,41 → 65,86; `respiratory_rate` 24 → 24 (**no se mueve**); `sbp` 98,55 → 87,22; `spo2` 96 → 96 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `A_STEP_OF_THE_PLAN_NEVER_OCCURRED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-F-C` — 72-year-old woman · Norepinephrine first

*Upper GI bleed, 72-year-old woman: norepinephrine first, crystalloid and blood later*

* **Contexto · qué pregunta este camino:** Norepinephrine first, volume and blood later: are the early support, its fading while no volume is given, and the later response to volume and blood coherent in order and timing?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.; min 30 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,01 → 4,64; `dbp` 61,79 → 67,73; `hb` 6,4 → 7,91; `hr` 112,08 → 112; `lactate` 3,4 → 3,51; `map` 73,75 → 80,84; `respiratory_rate` 24 → 24,51; `sbp` 97,67 → 107,06; `spo2` 96 → 96 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `M-3`, `GI-D1`, `GI-D2`, `GI-D4`

#### `3B-F-D` — 72-year-old woman · Rate increased

*Upper GI bleed, 72-year-old woman: initial resuscitation, norepinephrine, then a rate increase*

* **Contexto · qué pregunta este camino:** Resuscitation, norepinephrine, then a rate increase while the pressure is still low: does the pressure follow the increase and then erode while the bleeding continues, and is that read as temporary support?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Lo que el plan pedía y no ocurrió:** Start norepinephrine at 2 mcg/min. Reassess in 15 minutes.; Increase norepinephrine to 8 mcg/min. Reassess in 15 minutes.
* **Esta pantalla repite el curso de** `3B-F-A`
* **Respuesta:** `crt_s` 3,98 → 4,44; `dbp` 62,34 → 55,18; `hb` 6,41 → 7,91; `hr` 112 → 114,75; `lactate` 3,4 → 3,4 (**no se mueve**); `map` 74,41 → 65,86; `respiratory_rate` 24 → 24 (**no se mueve**); `sbp` 98,55 → 87,22; `spo2` 96 → 96 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `A_STEP_OF_THE_PLAN_NEVER_OCCURRED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-F-E` — 72-year-old woman · Weaned and stopped

*Upper GI bleed, 72-year-old woman: initial resuscitation, norepinephrine, improvement, then a rate decrease and a stop*

* **Contexto · qué pregunta este camino:** Resuscitation, norepinephrine, then a rate decrease and a stop after improvement: does the pressure fall back causally, and does the trace avoid reading the earlier improvement as recovery?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Lo que el plan pedía y no ocurrió:** Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.; Decrease norepinephrine to 5 mcg/min. Reassess in 15 minutes.; Stop norepinephrine. Reassess in 15 minutes.
* **Esta pantalla repite el curso de** `3B-F-A`
* **Respuesta:** `crt_s` 3,98 → 4,44; `dbp` 62,34 → 55,18; `hb` 6,41 → 7,91; `hr` 112 → 114,75; `lactate` 3,4 → 3,4 (**no se mueve**); `map` 74,41 → 65,86; `respiratory_rate` 24 → 24 (**no se mueve**); `sbp` 98,55 → 87,22; `spo2` 96 → 96 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `A_STEP_OF_THE_PLAN_NEVER_OCCURRED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

#### `3B-F-F` — 72-year-old woman · Vasopressor alone

*Upper GI bleed, 72-year-old woman: norepinephrine without volume or blood*

* **Contexto · qué pregunta este camino:** Norepinephrine without volume or blood: are the early rise and the later course coherent in direction and timing, and how does the trace read the early rise?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,01 → 5,75; `dbp` 61,79 → 45,42; `hb` 6,4 → 6,04; `hr` 112,08 → 125,25; `lactate` 3,4 → 3,9; `map` 73,75 → 54,21; `respiratory_rate` 24 → 26,31; `sbp` 97,67 → 71,79; `spo2` 96 → 96 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 8 lecturas**, la primera en el minuto 75: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D4`, `canales_consciencia`

#### `3B-F-G` — 72-year-old woman · Slow crystalloid

*Upper GI bleed, 72-year-old woman: slow crystalloid alone*

* **Contexto · qué pregunta este camino:** Slow crystalloid alone: is the trajectory coherent with a measure that does not keep up with the bleeding?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 60 minutes. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,01 → 5,39; `dbp` 61,87 → 40,5; `hb` 6,39 → 5,94; `hr` 112,05 → 125,11; `lactate` 3,4 → 3,71; `map` 73,85 → 48,33; `respiratory_rate` 24 → 25,46; `sbp` 97,8 → 64,01; `spo2` 96 → 96 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 8 lecturas**, la primera en el minuto 105: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 7 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D4`, `canales_consciencia`

#### `3B-F-H` — 72-year-old woman · No treatment

*Upper GI bleed, 72-year-old woman: no treatment for two hours*

* **Contexto · qué pregunta este camino:** No treatment for two hours: is the course coherent in direction and timing?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,01 → 5,54; `dbp` 61,79 → 38,08; `hb` 6,4 → 6,04; `hr` 112,08 → 126,55; `lactate` 3,4 → 3,75; `map` 73,75 → 45,45; `respiratory_rate` 24 → 25,65; `sbp` 97,67 → 60,2; `spo2` 96 → 96 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 8 lecturas**, la primera en el minuto 105: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 6 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D4`, `canales_consciencia`

#### `3B-F-I` — 72-year-old woman · Escalation, no volume

*Upper GI bleed, 72-year-old woman: norepinephrine escalated each time the pressure is low again, with no volume or blood*

* **Contexto · qué pregunta este camino:** Norepinephrine escalated each time the pressure is low again, while no volume or blood is given: is the course coherent with each escalation in direction and timing?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Start norepinephrine at 5 mcg/min. Reassess in 15 minutes.; min 60 · Increase norepinephrine to 10 mcg/min. Reassess in 15 minutes.; min 75 · Increase norepinephrine to 15 mcg/min. Reassess in 15 minutes.; min 90 · Increase norepinephrine to 20 mcg/min. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Respuesta:** `crt_s` 4,01 → 5,81; `dbp` 61,79 → 47,6; `hb` 6,4 → 6,04; `hr` 112,08 → 124,24; `lactate` 3,4 → 3,87; `map` 73,75 → 56,82; `respiratory_rate` 24 → 26,18; `sbp` 97,67 → 75,25; `spo2` 96 → 96 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 8 lecturas**, la primera en el minuto 75: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `C-L1`, `GI-D4`, `canales_consciencia`

#### `3B-F-J` — 72-year-old woman · Stopped too early

*Upper GI bleed, 72-year-old woman: norepinephrine stopped at the next reading after a transient rise*

* **Contexto · qué pregunta este camino:** Norepinephrine stopped at the next reading after a transient rise: does the pressure fall back causally, and is the transient rise read as temporary support?
* **Arribo:** consciousness Alert · dbp 62 · hb 6,4 · hr 112 · lactate 3,4 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** min 0 · Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.
* **Cronología:** 8 pasos, en los minutos 0, 15, 30, 45, 60, 75, 90, 105
* **Lo que el plan pedía y no ocurrió:** Start norepinephrine at 10 mcg/min. Reassess in 15 minutes.; Stop norepinephrine. Reassess in 15 minutes.
* **Esta pantalla repite el curso de** `3B-F-A`
* **Respuesta:** `crt_s` 3,98 → 4,44; `dbp` 62,34 → 55,18; `hb` 6,41 → 7,91; `hr` 112 → 114,75; `lactate` 3,4 → 3,4 (**no se mueve**); `map` 74,41 → 65,86; `respiratory_rate` 24 → 24 (**no se mueve**); `sbp` 98,55 → 87,22; `spo2` 96 → 96 (**no se mueve**)
* **Fundamento · el relleno capilar de los dos motores difiere** en 8 minutos
* **Fundamento · control definitivo de la fuente:** el registro lo **niega** y la heurística de texto reutilizada lo daba por presente (`TD-860`); aquí cuenta como **ausente**
* **Incertidumbre:** `SOME_OBSERVABLES_NEVER_MOVE`, `A_STEP_OF_THE_PLAN_NEVER_OCCURRED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `GI-D3`, `M-3`, `GI-D1`, `GI-D2`

---

## 4. Expediente B — `OPIOID_ALTERNATIVE_TRAJECTORY_FACULTY_REVIEW_SUCCESSOR_1`

**18 trayectorias · abrible hoy · 2 decisiones del registro único**

* **Registro sellado:** `docs/revision/PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json`
* **Tipo de registro:** `PHASE4_OPIOID_REVIEW_SET`
* **Estado que el registro declara de sí mismo:** `PROPOSED_DEVELOPMENT_TRAJECTORIES_NOT_REVIEWED_BY_FACULTY`
* **Cómo se abre:** la página de `trajectory_package`, detrás de `MRS_TRAJECTORY_PACKAGE` —apagada por omisión y con su propia puerta de once condiciones—, que dibuja estas trayectorias porque las **deriva por medición**: ningún módulo nombra el archivo, y por eso el censo de módulos raíz no ve esta ruta (`PHASE10_TRAJECTORY_REVIEW_PACKAGE_V2.json`)

### 4.1 Contexto

Lo que el propio registro dice que es:

> Nine management paths from the same arrival, on both development cases of the opioid poisoning, each recorded as one clinical picture over one hour. The paths are authored; no resident typed them.

**Rótulo del propio registro:** Synthetic development case. Not a patient, not a clinical recommendation.

### 4.2 Arribo

Este grupo recorre **2** arribos distintos; cada uno con varios manejos.

| Arribo, como el registro lo declara | Quién, según el propio registro | Trayectorias que llegan así |
|---|---|---:|
| consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80 | `opioid_35m` | 9 |
| consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84 | `opioid_67f` | 9 |

Arribos distintos medidos en el grupo: **2**. Cuáles trayectorias llegan con cuál está en 4.9.

### 4.3 Intervenciones

Lo que se hizo, por trayectoria, va en 4.9. Aquí, lo que el grupo tiene en común:

| Intervención ejecutada en alguna trayectoria del grupo |
|---|
| Apply CPAP 10 cm H2O. Reassess in 10 minutes. |
| Give naloxone 0.4 mg IV. Reassess in 10 minutes. |
| Give naloxone 2 mg IV. Reassess in 10 minutes. |
| Start bag-mask ventilation. Reassess in 10 minutes. |
| Start oxygen via nasal cannula at 3 L/min. Reassess in 10 minutes. |

**Pasos del plan que el encuentro no dio.** El registro los declara, y por eso un título puede prometer un
manejo que su curso no contiene:

| Orden que el plan pedía | Por qué no ocurrió | Trayectorias |
|---|---|---|
| Give naloxone 0.4 mg IV. | El plan pedía esta orden en la primera lectura desde el minuto 20 en que la saturación no fuera mejor que la de llegada (80 %). En ningún punto de decisión dejó de serlo, así que la orden nunca se dio. | `opioid_35m:K`, `opioid_67f:K` |

### 4.4 Cronología

| | |
|---|---|
| pasos por trayectoria | 2, 6 |
| avance del reloj por paso (min) | 10 |
| último minuto con lectura | 20, 60 |

**La frontera del modelo de desarrollo, con las palabras del registro:**

> Development boundary: the encounter stops here. It does not mean the poisoning is over, the ventilation is secured, the management is complete or the patient could be discharged.

### 4.5 Respuesta

De dónde a dónde va cada variable en el grupo, medido sobre las series selladas. Un rango por variable, con
el número de trayectorias en que esa variable **no se mueve**:

| Variable | Primer valor (rango del grupo) → último valor (rango del grupo) | No se mueve en |
|---|---|---:|
| `crt_s` | 2 – 2 → 2 – 2 | 18 de 18 |
| `dbp` | 62 – 64 → 62 – 64 | 18 de 18 |
| `hr` | 65,56 – 71,33 → 64,12 – 71,33 | 16 de 18 |
| `map` | 76 – 78 → 76 – 78 | 18 de 18 |
| `respiratory_rate` | 5,97 – 8,76 → 4,44 – 15,23 | 0 de 18 |
| `sbp` | 104 – 106 → 104 – 106 | 18 de 18 |
| `spo2` | 80 – 87,6 → 80 – 87,6 | 18 de 18 |

### 4.6 Fundamento fisiológico

**Esto no lo afirma este documento.** Sale de tres sitios, y los tres se citan: lo que el registro declara de
sí mismo, de qué candidato del núcleo salió, y qué motor produce cada variable, medido trayectoria por
trayectoria.

| | |
|---|---|
| candidato del núcleo del que salieron | `PHASE2_AMENDMENT_8` |
| cómo se resolvió ese candidato | `DECLARED_BY_THE_SUCCESSION_BLOCK` |
| estado de ese candidato en el linaje **hoy** | `CANDIDATE` |
| ¿la sesión se abrió con el linaje rechazando el núcleo activo? | **sí** |
| variables que se muestran desde el núcleo común | `crt_s`, `dbp`, `hr`, `map`, `respiratory_rate`, `sbp`, `spo2` |
| variables que se muestran desde el motor heredado | `crt_s`, `dbp`, `hr`, `map`, `respiratory_rate`, `sbp`, `spo2` |

**Rechazos del linaje que el registro declara:**

* ShadowFailure(minute=0, where='ensemble:lineage', exception='CoreLineageNotCertified', message='the live common core PHASE2_AMENDMENT_8 is not a certified member of the core lineage: CANDIDATE (active_core_certified)', classification='MAPPING_GAP')

### 4.7 Incertidumbre

Las limitaciones que el propio registro sella, citadas:

* **`UNTREATED_COURSE_ENDS_AT_MINUTE_20`** — The untreated course of this family reaches minute 20 and the engine then stops advancing the clock. Whatever happens after that minute -- the fading of the reversal among it -- is visible in these trajectories and cannot be compared with waiting: minutes 25 to 60 have no control. This is a measured limit of the family, not something that was fixed by lengthening the untreated course.
* **`NO_AUTHORITY_OWNS_ANY_VARIABLE_HERE`** — No authority owns any variable in this family: it is read from the published grants, not asserted. Every reading a resident would see is produced by the earlier engine, and the shared mechanism beside it governs nothing. The inherited invariant that calls a difference a violation 'at a minute the authority owns' therefore has no premise here, and its findings are published in full beside the reason their premise does not hold.
* **`TWO_ENGINES_IN_ONE_ROOM`** — The findings beside each reading are what the earlier engine showed at the same minute. The two differ, and the difference is reported with the review: neither is a reference standard for the other.
* **`CONSCIOUSNESS_HAS_TWO_READINGS`** — Consciousness is shown twice: as the room showed it, and as the shared mechanism would read it on its own sedation scale. Neither reaches a resident today, and the choice between them is a faculty decision this review feeds.
* **`THE_FAMILY_DECLARES_TWO_DEFINITIVE_ACTIONS`** — This family declares two definitive actions it models -- the reversal and bag-mask ventilation. Supplemental oxygen, non-invasive ventilation and crystalloid are executed by the engine all the same, without being declared, and crystalloid shows nothing at all within the measured scope.
* **`THE_CORE_LINEAGE_IS_A_CANDIDATE`** — The shadow session of these trajectories opened with a declared failure that is older than them: the live common core of this tree is a CANDIDATE of the lineage and the gate says so. The session opens all the same and delivers its minutes. It is published because a reader has to know which core the measurement was made with.
* **`A_CONDITIONAL_STEP_NEVER_OCCURRED`** — One path is conditional and its second order was never given, on either case: the record says which step did not happen, in the plan's own words, and whose course the screen repeats. A title never promises an order the encounter did not give.
* **`SCRIPTED_PATHS`** — Every path is a scripted development path: no resident typed these orders and no resident reasoning is shown. The priorities and the proposed categories are proposals for faculty review.

Y lo que una revisión de estas trayectorias **no podría concluir**, medido trayectoria por trayectoria y
no declarado por conjunto:

| Razón | En cuántas trayectorias | Qué dice |
|---|---:|---|
| `A_STEP_OF_THE_PLAN_NEVER_OCCURRED` | 2 | El plan de esta trayectoria declara un paso que el encuentro no dio, así que su título promete un manejo que el curso no contiene: Give naloxone 0.4 mg IV.. |
| `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD` | 18 | Al lado de cada lectura va lo que el motor heredado mostraba en el mismo minuto. Una diferencia no es un error y la cercanía no es un acierto: ninguno de los dos es patrón de referencia. |
| `SOME_OBSERVABLES_NEVER_MOVE` | 18 | Estos observables mantienen un solo valor en toda la trayectoria y revisarlos no informa nada de su mecanismo: crt_s, dbp, hr, map, sbp, spo2. |
| `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY` | 18 | El candidato del que salió (PHASE2_AMENDMENT_8) figura hoy en el linaje como CANDIDATE. Revisarla no lo certifica y certificarlo no la valida clínicamente. |
| `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST` | 18 | La sesión de sombra de esta trayectoria se abrió con el núcleo activo declarado CANDIDATO por la compuerta del linaje. Un juicio sobre ella no dice que el linaje real la acepte: dice qué produjo ese candidato. |
| `THIS_SCREEN_REPEATS_ANOTHER_COURSE` | 2 | Esta pantalla repite el curso de opioid_35m:B: un juicio sobre ella es un juicio sobre esa otra, no sobre un manejo distinto. |

### 4.8 Decisión concreta

Esto es lo que se te pide. Cada fila es una decisión del registro único, con **las palabras de su propia**
**fila** y con las trayectorias de este expediente que traen aquello sobre lo que pregunta.

#### `canales_consciencia`

* **Lo que su fila dice:** cuántos canales hay es la pregunta, y de eso depende si una intervención puede revertir lo que causó
* **Qué decide una revisión:** cuál de las dos lecturas de la consciencia describe a este paciente, cuando no coinciden.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `TWO_CONSCIOUSNESS_READINGS_THAT_DIFFER`
* **Trayectorias de este expediente que lo traen (18):** `opioid_35m:A`, `opioid_35m:B`, `opioid_35m:C`, `opioid_35m:D`, `opioid_35m:E`, `opioid_35m:F`, `opioid_35m:G`, `opioid_35m:H`, `opioid_35m:K`, `opioid_67f:A`, `opioid_67f:B`, `opioid_67f:C`, `opioid_67f:D`, `opioid_67f:E`, `opioid_67f:F`, `opioid_67f:G`, `opioid_67f:H`, `opioid_67f:K`

#### `C-D18`

* **Lo que su fila dice:** Una decisión docente por entrada, con la referencia de una revisión de trayectoria que la lleve
* **Qué decide una revisión:** si conceder la entrada de diferencia deliberada de la saturación, que hoy espera exactamente una revisión de trayectoria que la lleve.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `AN_SPO2_DIFFERENCE_BETWEEN_THE_TWO_ENGINES`
* **Trayectorias de este expediente que lo traen (18):** `opioid_35m:A`, `opioid_35m:B`, `opioid_35m:C`, `opioid_35m:D`, `opioid_35m:E`, `opioid_35m:F`, `opioid_35m:G`, `opioid_35m:H`, `opioid_35m:K`, `opioid_67f:A`, `opioid_67f:B`, `opioid_67f:C`, `opioid_67f:D`, `opioid_67f:E`, `opioid_67f:F`, `opioid_67f:G`, `opioid_67f:H`, `opioid_67f:K`

**Y lo que este expediente NO decide**, dicho en vez de callado. Una revisión de estas trayectorias no
informa estas decisiones, cada una con su razón medida:

| Decisión | Por qué no |
|---|---|
| `C-L1` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D3` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `M-3` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D1` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D2` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D4` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `M-4` | la fila del registro único nombra ella misma «las 18 trayectorias del opioide»: su alcance no se deduce de un rasgo |
| `M-5` | la fila habla del «control más allá del minuto 20 del opioide», que es un límite medido de esa familia y de ninguna otra |
| `C-D17` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D19` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D23` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |

### 4.9 Trayectoria por trayectoria

Lo común ya está arriba. De cada trayectoria va sólo lo que la distingue, en el mismo orden de las ocho
piezas.

#### `opioid_35m:A` — 35-year-old man · Reversión sola

*Opioid poisoning, 35-year-old man · naloxona 0,4 mg y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** La reversión a dosis baja y nada más: ¿la respuesta aparece dentro del encuentro, y qué pasa después mientras el opioide sigue puesto?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 6,97 → 15,23; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 6 lecturas**, la primera en el minuto 10: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:B` — 35-year-old man · Sólo ventilar

*Opioid poisoning, 35-year-old man · ventilación con bolsa-mascarilla y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** El soporte sin reversión: ¿sostiene la oxigenación, y qué hace con la consciencia?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Start bag-mask ventilation. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 5,97 → 4,44; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 6 de 6 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:C` — 35-year-old man · Ventilar y después revertir

*Opioid poisoning, 35-year-old man · bolsa-mascarilla y, al minuto 10, naloxona 0,4 mg*

* **Contexto · qué pregunta este camino:** Soporte primero y reversión después: ¿se distingue del orden inverso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Start bag-mask ventilation. Reassess in 10 minutes.; min 10 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 5,97 → 15,2; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 6 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:D` — 35-year-old man · Dosis alta

*Opioid poisoning, 35-year-old man · naloxona 2 mg y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** La misma reversión a dosis alta: ¿el curso se distingue del de la dosis baja, y a qué precio?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Give naloxone 2 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 6,97 → 15,23; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 6 de 6 lecturas**, la primera en el minuto 10: la sala dice «Agitated» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:E` — 35-year-old man · Segunda dosis al desvanecerse

*Opioid poisoning, 35-year-old man · naloxona 0,4 mg y una segunda dosis cuando la reversión se va*

* **Contexto · qué pregunta este camino:** La reevaluación que el desvanecimiento obliga a hacer: ¿la segunda dosis devuelve la primera respuesta, y en qué minuto hace falta en cada caso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.; min 20 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 6,97 → 15,23; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 6 lecturas**, la primera en el minuto 10: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:F` — 35-year-old man · Oxígeno solo

*Opioid poisoning, 35-year-old man · oxígeno por cánula nasal y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** El oxígeno sin ventilación ni reversión: ¿qué cambia en la pantalla y qué no cambia en el curso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Start oxygen via nasal cannula at 3 L/min. Reassess in 10 minutes.
* **Cronología:** 2 pasos, en los minutos 0, 10
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,01 → 69,57; `map` 78 → 78 (**no se mueve**); `respiratory_rate` 5,97 → 5,43; `sbp` 106 → 106 (**no se mueve**); `spo2` 83,6 → 83,6 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 2 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 1 minutos
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:G` — 35-year-old man · CPAP sola

*Opioid poisoning, 35-year-old man · presión positiva continua y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** La presión positiva sin reversión en una depresión del impulso: ¿corrige la oxigenación sin corregir el curso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Apply CPAP 10 cm H2O. Reassess in 10 minutes.
* **Cronología:** 2 pasos, en los minutos 0, 10
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 5,97 → 5,43; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 2 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 1 minutos
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:H` — 35-year-old man · Sólo reevaluar

*Opioid poisoning, 35-year-old man · ninguna intervención durante todo el encuentro*

* **Contexto · qué pregunta este camino:** El control de todo lo demás: el curso sin ninguna intervención.
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 2 pasos, en los minutos 0, 10
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 5,97 → 5,43; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 2 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 1 minutos
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_35m:K` — 35-year-old man · Ventilar, y revertir sólo si no alcanza

*Opioid poisoning, 35-year-old man · bolsa-mascarilla y naloxona sólo si la saturación no mejora*

* **Contexto · qué pregunta este camino:** Un plan condicional cuyo paso puede no ocurrir nunca: ¿el registro dice que no ocurrió, en vez de prometerlo en el título?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 64 · hr 68 · respiratory_rate 6 · sbp 106 · spo2 80
* **Intervenciones:** min 0 · Start bag-mask ventilation. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Lo que el plan pedía y no ocurrió:** Give naloxone 0.4 mg IV.
* **Esta pantalla repite el curso de** `opioid_35m:B`
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 64 → 64 (**no se mueve**); `hr` 71,33 → 71,33 (**no se mueve**); `map` 78 → 78 (**no se mueve**); `respiratory_rate` 5,97 → 4,44; `sbp` 106 → 106 (**no se mueve**); `spo2` 80 → 80 (**no se mueve**)
* **Las dos consciencias difieren en 6 de 6 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `A_STEP_OF_THE_PLAN_NEVER_OCCURRED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:A` — 67-year-old woman · Reversión sola

*Opioid poisoning, 67-year-old woman · naloxona 0,4 mg y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** La reversión a dosis baja y nada más: ¿la respuesta aparece dentro del encuentro, y qué pasa después mientras el opioide sigue puesto?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 8,76 → 15,23; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 6 lecturas**, la primera en el minuto 10: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:B` — 67-year-old woman · Sólo ventilar

*Opioid poisoning, 67-year-old woman · ventilación con bolsa-mascarilla y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** El soporte sin reversión: ¿sostiene la oxigenación, y qué hace con la consciencia?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Start bag-mask ventilation. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 7,96 → 5,92; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 6 de 6 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:C` — 67-year-old woman · Ventilar y después revertir

*Opioid poisoning, 67-year-old woman · bolsa-mascarilla y, al minuto 10, naloxona 0,4 mg*

* **Contexto · qué pregunta este camino:** Soporte primero y reversión después: ¿se distingue del orden inverso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Start bag-mask ventilation. Reassess in 10 minutes.; min 10 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 7,96 → 15,21; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 4 de 6 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:D` — 67-year-old woman · Dosis alta

*Opioid poisoning, 67-year-old woman · naloxona 2 mg y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** La misma reversión a dosis alta: ¿el curso se distingue del de la dosis baja, y a qué precio?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Give naloxone 2 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 8,76 → 15,23; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 6 de 6 lecturas**, la primera en el minuto 10: la sala dice «Agitated» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:E` — 67-year-old woman · Segunda dosis al desvanecerse

*Opioid poisoning, 67-year-old woman · naloxona 0,4 mg y una segunda dosis cuando la reversión se va*

* **Contexto · qué pregunta este camino:** La reevaluación que el desvanecimiento obliga a hacer: ¿la segunda dosis devuelve la primera respuesta, y en qué minuto hace falta en cada caso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.; min 30 · Give naloxone 0.4 mg IV. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 8,76 → 15,23; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 5 de 6 lecturas**, la primera en el minuto 10: la sala dice «Alert» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:F` — 67-year-old woman · Oxígeno solo

*Opioid poisoning, 67-year-old woman · oxígeno por cánula nasal y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** El oxígeno sin ventilación ni reversión: ¿qué cambia en la pantalla y qué no cambia en el curso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Start oxygen via nasal cannula at 3 L/min. Reassess in 10 minutes.
* **Cronología:** 2 pasos, en los minutos 0, 10
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,56 → 64,12; `map` 76 → 76 (**no se mueve**); `respiratory_rate` 7,96 → 7,24; `sbp` 104 → 104 (**no se mueve**); `spo2` 87,6 → 87,6 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 2 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 1 minutos
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:G` — 67-year-old woman · CPAP sola

*Opioid poisoning, 67-year-old woman · presión positiva continua y después sólo reevaluar*

* **Contexto · qué pregunta este camino:** La presión positiva sin reversión en una depresión del impulso: ¿corrige la oxigenación sin corregir el curso?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Apply CPAP 10 cm H2O. Reassess in 10 minutes.
* **Cronología:** 2 pasos, en los minutos 0, 10
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 7,96 → 7,24; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 2 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 1 minutos
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:H` — 67-year-old woman · Sólo reevaluar

*Opioid poisoning, 67-year-old woman · ninguna intervención durante todo el encuentro*

* **Contexto · qué pregunta este camino:** El control de todo lo demás: el curso sin ninguna intervención.
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 2 pasos, en los minutos 0, 10
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 7,96 → 7,24; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 2 de 2 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Fundamento · el relleno capilar de los dos motores difiere** en 1 minutos
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

#### `opioid_67f:K` — 67-year-old woman · Ventilar, y revertir sólo si no alcanza

*Opioid poisoning, 67-year-old woman · bolsa-mascarilla y naloxona sólo si la saturación no mejora*

* **Contexto · qué pregunta este camino:** Un plan condicional cuyo paso puede no ocurrir nunca: ¿el registro dice que no ocurrió, en vez de prometerlo en el título?
* **Arribo:** consciousness Obtunded · crt_s 2 · dbp 62 · hr 62 · respiratory_rate 8 · sbp 104 · spo2 84
* **Intervenciones:** min 0 · Start bag-mask ventilation. Reassess in 10 minutes.
* **Cronología:** 6 pasos, en los minutos 0, 10, 20, 30, 40, 50
* **Lo que el plan pedía y no ocurrió:** Give naloxone 0.4 mg IV.
* **Esta pantalla repite el curso de** `opioid_67f:B`
* **Respuesta:** `crt_s` 2 → 2 (**no se mueve**); `dbp` 62 → 62 (**no se mueve**); `hr` 65,89 → 65,89 (**no se mueve**); `map` 76 → 76 (**no se mueve**); `respiratory_rate` 7,96 → 5,92; `sbp` 104 → 104 (**no se mueve**); `spo2` 84 → 84 (**no se mueve**)
* **Las dos consciencias difieren en 6 de 6 lecturas**, la primera en el minuto 10: la sala dice «Obtunded» y el mecanismo compartido «Drowsy»
* **Incertidumbre:** `THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`, `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `SOME_OBSERVABLES_NEVER_MOVE`, `A_STEP_OF_THE_PLAN_NEVER_OCCURRED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE`, `NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`
* **Decisión concreta que informa:** `canales_consciencia`, `C-D18`

---

## 5. Expediente C — `COMMON_TONE_V1_MULTIFAMILY_FACULTY_REVIEW_SUCCESSOR_1`

**5 trayectorias · HOY NADIE PUEDE ABRIRLO · 1 decisiones del registro único**

* **Registro sellado:** `docs/revision/PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET_SUCCESSOR.json`
* **Tipo de registro:** `PHASE3_COMMON_TONE_MULTIFAMILY_REVIEW_SET`
* **Bloqueos para poder revisarlo:** `A_ROUTE_EXISTS_FOR_THE_SET`
* **Cómo se abre:** **de ninguna manera hoy**; los bloqueos de arriba dicen qué falta

### 5.1 Contexto

> A 57-year-old man presents after nearly fainting when standing. He looks pale and says he feels profoundly weak. Authored diagnosis: Upper gastrointestinal bleeding with hemorrhagic hypoperfusion.

Lo que el propio registro dice que es:

> Five review scenarios of ONE norepinephrine order (a start at 10 mcg/min, never changed) -- a hemorrhage, a synthetic low-tone probe, a pump-limited ACS, a congested pulmonary edema and an obstructive pulmonary embolism -- with the trajectories of the CENTER_REFERENCE setting taken from, or proven equal to, the certified common-tone records. No comparator, no earlier trajectory and no other set are part of the items.

Los hechos de base que el registro declara para todas sus trayectorias:

* Abdomen: Mild epigastric tenderness without guarding. Rectal examination reveals black tarry stool.
* Bedside ultrasound, left ventricle: Small cavity with hyperdynamic contraction; near-obliteration of the cavity in systole
* Bedside ultrasound, inferior vena cava: 0.9 cm; near-complete inspiratory collapse
* Hemoglobin 6.7 g/dL

**Rótulo del propio registro:** SYNTHETIC DEVELOPMENT CASE

### 5.2 Arribo

Este grupo recorre **5** arribos distintos; cada uno con varios manejos.

| Arribo, como el registro lo declara | Quién, según el propio registro | Trayectorias que llegan así |
|---|---|---:|
| dbp 66 · map 79 · rr 26 · sbp 104 · spo2 94 | *el ítem no lo nombra* | 1 |
| dbp 54 · map 65 · rr 26 · sbp 88 · spo2 97 | *el ítem no lo nombra* | 1 |
| dbp 54 · map 65 · rr 32 · sbp 86 · spo2 88 | *el ítem no lo nombra* | 1 |
| dbp 116 · map 150 · rr 38 · sbp 218 · spo2 81 | *el ítem no lo nombra* | 1 |
| dbp 75 · map 90 · rr None · sbp 120 · spo2 None | *el ítem no lo nombra* | 1 |

Arribos distintos medidos en el grupo: **5**. Cuáles trayectorias llegan con cuál está en 5.9.

### 5.3 Intervenciones

Lo que se hizo, por trayectoria, va en 5.9. Aquí, lo que el grupo tiene en común:

| Intervención ejecutada en alguna trayectoria del grupo |
|---|
| Start norepinephrine 10 mcg/min |

### 5.4 Cronología

| | |
|---|---|
| pasos por trayectoria | 1 |
| avance del reloj por paso (min) | 25, 30 |
| último minuto con lectura | — |

### 5.5 Respuesta

De dónde a dónde va cada variable en el grupo, medido sobre las series selladas. Un rango por variable, con
el número de trayectorias en que esa variable **no se mueve**:

| Variable | Primer valor (rango del grupo) → último valor (rango del grupo) | No se mueve en |
|---|---|---:|

*El registro de este grupo no trae series por minuto: lo que guarda es la vista que la revisión mostró,
no una trayectoria medida variable por variable. Es parte de por qué hoy nadie lo puede revisar.*

### 5.6 Fundamento fisiológico

**Esto no lo afirma este documento.** Sale de tres sitios, y los tres se citan: lo que el registro declara de
sí mismo, de qué candidato del núcleo salió, y qué motor produce cada variable, medido trayectoria por
trayectoria.

| | |
|---|---|
| candidato del núcleo del que salieron | `PHASE2_AMENDMENT_8` |
| cómo se resolvió ese candidato | `PROVENANCE_CORE_DIGEST` |
| estado de ese candidato en el linaje **hoy** | `CANDIDATE` |
| ¿la sesión se abrió con el linaje rechazando el núcleo activo? | no |
| variables que se muestran desde el núcleo común | — |
| variables que se muestran desde el motor heredado | — |

### 5.7 Incertidumbre

Las limitaciones que el propio registro sella, citadas:

* **`COMMON_TONE_PUMP_DEPENDENCE_NOT_YET_VALIDATED`** — How strongly the pressure response depends on the state of the pump is not yet validated. The ACS and pulmonary-edema judgments inform whether the pathway is acceptable for development; they do not support educational promotion.
* **`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`** — Consciousness under vascular-tone support was neither shown nor judged in this review. It remains unresolved.
* **`TITRATION_AND_STOP_NOT_SUPPORTED`** — Only a single start of norepinephrine at a fixed rate is represented. Titration, rate changes and stopping the infusion are not supported.

Y lo que una revisión de estas trayectorias **no podría concluir**, medido trayectoria por trayectoria y
no declarado por conjunto:

| Razón | En cuántas trayectorias | Qué dice |
|---|---:|---|
| `NO_AUTHORITY_OWNS_THESE_VALUES` | 5 | Ninguna autoridad posee las variables de esta familia: lo que un residente vería lo produce el motor heredado, y la lectura del mecanismo compartido va al lado sin autoridad. |
| `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY` | 5 | El candidato del que salió (PHASE2_AMENDMENT_8) figura hoy en el linaje como CANDIDATE. Revisarla no lo certifica y certificarlo no la valida clínicamente. |

### 5.8 Decisión concreta

Esto es lo que se te pide. Cada fila es una decisión del registro único, con **las palabras de su propia**
**fila** y con las trayectorias de este expediente que traen aquello sobre lo que pregunta.

#### `C-L1`

* **Lo que su fila dice:** las tres limitaciones siguen declaradas y ninguna autoridad depende de ellas. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta**
* **Qué decide una revisión:** si las tres limitaciones declaradas de la vía común de tono son aceptables, empezando por la consciencia bajo soporte vasoconstrictor, que sigue abierta.
* **Estado del enlace entre esta decisión y estas trayectorias:** `PROPOSED_NOT_DECIDED` — propuesto por esta capa y **no** confirmado por nadie
* **Rasgo que pide:** `A_VASOPRESSOR_ORDER_IS_CARRIED_OUT`
* **Trayectorias de este expediente que lo traen (5):** `ACS`, `FR-F`, `PE`, `PULM-EDEMA`, `SYNTH`

**Y lo que este expediente NO decide**, dicho en vez de callado. Una revisión de estas trayectorias no
informa estas decisiones, cada una con su razón medida:

| Decisión | Por qué no |
|---|---|
| `GI-D3` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `M-3` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D1` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D2` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D4` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `M-4` | la fila del registro único nombra ella misma «las 18 trayectorias del opioide»: su alcance no se deduce de un rasgo |
| `M-5` | la fila habla del «control más allá del minuto 20 del opioide», que es un límite medido de esa familia y de ninguna otra |
| `canales_consciencia` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D18` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D17` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D19` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D23` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |

### 5.9 Trayectoria por trayectoria

Lo común ya está arriba. De cada trayectoria va sólo lo que la distingue, en el mismo orden de las ocho
piezas.

#### `FR-F` — GI hemorrhage

*57-year-old man with an upper gastrointestinal bleed: norepinephrine during ongoing hemorrhage*

* **Contexto · qué pregunta este camino:** Does norepinephrine produce a pressure response with an appropriate direction, timing, and magnitude in this patient with ongoing hemorrhage, without implying that vasopressor support corrects the underlying volume loss?
* **Arribo:** dbp 54 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** min 2 · Start norepinephrine 10 mcg/min
* **Cronología:** 1 pasos, en los minutos 2
* **Incertidumbre:** `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** `C-L1`

#### `SYNTH` — Low-tone probe

*SYNTHETIC DEVELOPMENT PHYSIOLOGY PROBE: loss of vascular tone, then norepinephrine*

* **Contexto · qué pregunta este camino:** Does vascular-tone support move pressure toward a more plausible state without creating flow or volume?
* **Arribo:** dbp 75 · map 90 · rr None · sbp 120 · spo2 None
* **Intervenciones:** min 10 · Start norepinephrine 10 mcg/min
* **Cronología:** 1 pasos, en los minutos 10
* **Incertidumbre:** `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** `C-L1`

#### `ACS` — ACS

*70-year-old woman with a left main acute coronary syndrome: norepinephrine with limited forward flow*

* **Contexto · qué pregunta este camino:** Does the pressure response to norepinephrine remain clinically defensible in a patient whose forward flow is limited, without implying that vasoconstriction corrects pump failure?
* **Arribo:** dbp 66 · map 79 · rr 26 · sbp 104 · spo2 94
* **Intervenciones:** min 5 · Start norepinephrine 10 mcg/min
* **Cronología:** 1 pasos, en los minutos 5
* **Incertidumbre:** `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** `C-L1`

#### `PULM-EDEMA` — Pulm. edema

*58-year-old man with hypertensive pulmonary edema: norepinephrine in a congested, pump-limited patient*

* **Contexto · qué pregunta este camino:** Does norepinephrine produce a pressure response that is directionally plausible without overstating benefit in a congested, pump-limited patient?
* **Arribo:** dbp 116 · map 150 · rr 38 · sbp 218 · spo2 81
* **Intervenciones:** min 5 · Start norepinephrine 10 mcg/min
* **Cronología:** 1 pasos, en los minutos 5
* **Incertidumbre:** `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** `C-L1`

#### `PE` — Pulm. embolism

*61-year-old man with a high-risk pulmonary embolism: norepinephrine in an obstructive low-flow state*

* **Contexto · qué pregunta este camino:** Does norepinephrine produce a plausible pressure response in an obstructive low-flow state without implying correction of the underlying obstruction?
* **Arribo:** dbp 54 · map 65 · rr 32 · sbp 86 · spo2 88
* **Intervenciones:** min 5 · Start norepinephrine 10 mcg/min
* **Cronología:** 1 pasos, en los minutos 5
* **Incertidumbre:** `THE_CANDIDATE_IS_NOT_A_CERTIFIED_MEMBER_TODAY`, `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** `C-L1`

---

## 6. Expediente D — `JOINT_REGION_V1_CANDIDATE`

**12 trayectorias · HOY NADIE PUEDE ABRIRLO · 0 decisiones del registro único**

* **Registro sellado:** `docs/revision/PHASE3_JOINT_REGION_V1_CANDIDATE_REVIEW_SET.json`
* **Tipo de registro:** `JOINT_REGION_V1_CANDIDATE_REVIEW_SET`
* **Bloqueos para poder revisarlo:** `A_ROUTE_EXISTS_FOR_THE_SET`, `THE_SET_DECLARES_ITS_PROVENANCE`, `THE_SET_DECLARES_ITS_CORE_CANDIDATE`
* **Cómo se abre:** **de ninguna manera hoy**; los bloqueos de arriba dicen qué falta

### 6.1 Contexto

> A 57-year-old man presents after nearly fainting when standing. He looks pale and says he feels profoundly weak.

Lo que el propio registro dice que es:

> Per set and scenario, the view the faculty trajectory review showed before its first pass was locked, with the pressure of one candidate configuration of the joint development region. It carries no parameter, no witness name, no legacy PRESSURE, no legacy comparator and no earlier trajectory. Heart rate and capillary refill ARE the legacy engine's own values, shown as context exactly as the earlier review showed them.

### 6.2 Arribo

Este grupo recorre **2** arribos distintos; cada uno con varios manejos.

| Arribo, como el registro lo declara | Quién, según el propio registro | Trayectorias que llegan así |
|---|---|---:|
| crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97 | *el ítem no lo nombra* | 6 |
| crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96 | *el ítem no lo nombra* | 6 |

Arribos distintos medidos en el grupo: **2**. Cuáles trayectorias llegan con cuál está en 6.9.

### 6.3 Intervenciones

Lo que se hizo, por trayectoria, va en 6.9. Aquí, lo que el grupo tiene en común:

*Ninguna trayectoria de este grupo trae un paso marcado como intervención en su registro sellado.*

### 6.4 Cronología

| | |
|---|---|
| pasos por trayectoria | 3, 4, 6 |
| avance del reloj por paso (min) | 0, 5, 10, 20, 30, 60 |
| último minuto con lectura | — |

### 6.5 Respuesta

De dónde a dónde va cada variable en el grupo, medido sobre las series selladas. Un rango por variable, con
el número de trayectorias en que esa variable **no se mueve**:

| Variable | Primer valor (rango del grupo) → último valor (rango del grupo) | No se mueve en |
|---|---|---:|

*El registro de este grupo no trae series por minuto: lo que guarda es la vista que la revisión mostró,
no una trayectoria medida variable por variable. Es parte de por qué hoy nadie lo puede revisar.*

### 6.6 Fundamento fisiológico

**Esto no lo afirma este documento.** Sale de tres sitios, y los tres se citan: lo que el registro declara de
sí mismo, de qué candidato del núcleo salió, y qué motor produce cada variable, medido trayectoria por
trayectoria.

| | |
|---|---|
| candidato del núcleo del que salieron | **no declarado** |
| cómo se resolvió ese candidato | `NOT_DECLARED` |
| estado de ese candidato en el linaje **hoy** | `—` |
| ¿la sesión se abrió con el linaje rechazando el núcleo activo? | no |
| variables que se muestran desde el núcleo común | — |
| variables que se muestran desde el motor heredado | — |

### 6.7 Incertidumbre

Y lo que una revisión de estas trayectorias **no podría concluir**, medido trayectoria por trayectoria y
no declarado por conjunto:

| Razón | En cuántas trayectorias | Qué dice |
|---|---:|---|
| `NO_AUTHORITY_OWNS_THESE_VALUES` | 12 | Ninguna autoridad posee las variables de esta familia: lo que un residente vería lo produce el motor heredado, y la lectura del mecanismo compartido va al lado sin autoridad. |

### 6.8 Decisión concreta

Esto es lo que se te pide. Cada fila es una decisión del registro único, con **las palabras de su propia**
**fila** y con las trayectorias de este expediente que traen aquello sobre lo que pregunta.

**Ninguna.** Con lo que hoy traen estas trayectorias, revisarlas no informaría ninguna decisión del
registro único. No es que la revisión sobre o que las trayectorias no valgan: es que lo que falta está
aguas arriba, y está en los bloqueos de la cabecera de este expediente.

**Y lo que este expediente NO decide**, dicho en vez de callado. Una revisión de estas trayectorias no
informa estas decisiones, cada una con su razón medida:

| Decisión | Por qué no |
|---|---|
| `C-L1` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D3` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `M-3` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D1` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D2` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `GI-D4` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `M-4` | la fila del registro único nombra ella misma «las 18 trayectorias del opioide»: su alcance no se deduce de un rasgo |
| `M-5` | la fila habla del «control más allá del minuto 20 del opioide», que es un límite medido de esa familia y de ninguna otra |
| `canales_consciencia` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D18` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D17` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D19` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |
| `C-D23` | ninguna trayectoria de este grupo trae los rasgos que la fila pide |

### 6.9 Trayectoria por trayectoria

Lo común ya está arriba. De cada trayectoria va sólo lo que la distingue, en el mismo orden de las ocho
piezas.

#### `CONJUNTO-1/FR-B` — 57-year-old man, early treatment

* **Contexto · qué pregunta este camino:** Does early volume and blood replacement produce a pressure response that begins at an appropriate time and has a plausible size?
* **Arribo:** crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 4 pasos, en los minutos 0, 0, 5, 10
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-1/FR-C` — 57-year-old man, delayed treatment

* **Contexto · qué pregunta este camino:** After two hours without treatment, is the deterioration and then the response to the same treatment plausible, and does a resident risk being misled by the trajectory?
* **Arribo:** crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 6 pasos, en los minutos 0, 60, 120, 120, 125, 130
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-1/FR-E` — 72-year-old woman, delayed treatment and recovery

* **Contexto · qué pregunta este camino:** Is the recovery after delayed treatment coherent in direction, timing and magnitude?
* **Arribo:** crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 6 pasos, en los minutos 0, 60, 120, 120, 125, 130
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-1/FR-G` — 72-year-old woman, long infusion

* **Contexto · qué pregunta este camino:** A single order that spans a long interval: is the pressure trajectory across the whole infusion plausible, and is the response timed with the volume given?
* **Arribo:** crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 3 pasos, en los minutos 0, 0, 60
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-2/FR-B` — 57-year-old man, early treatment

* **Contexto · qué pregunta este camino:** Does early volume and blood replacement produce a pressure response that begins at an appropriate time and has a plausible size?
* **Arribo:** crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 4 pasos, en los minutos 0, 0, 5, 10
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-2/FR-C` — 57-year-old man, delayed treatment

* **Contexto · qué pregunta este camino:** After two hours without treatment, is the deterioration and then the response to the same treatment plausible, and does a resident risk being misled by the trajectory?
* **Arribo:** crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 6 pasos, en los minutos 0, 60, 120, 120, 125, 130
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-2/FR-E` — 72-year-old woman, delayed treatment and recovery

* **Contexto · qué pregunta este camino:** Is the recovery after delayed treatment coherent in direction, timing and magnitude?
* **Arribo:** crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 6 pasos, en los minutos 0, 60, 120, 120, 125, 130
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-2/FR-G` — 72-year-old woman, long infusion

* **Contexto · qué pregunta este camino:** A single order that spans a long interval: is the pressure trajectory across the whole infusion plausible, and is the response timed with the volume given?
* **Arribo:** crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 3 pasos, en los minutos 0, 0, 60
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-3/FR-B` — 57-year-old man, early treatment

* **Contexto · qué pregunta este camino:** Does early volume and blood replacement produce a pressure response that begins at an appropriate time and has a plausible size?
* **Arribo:** crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 4 pasos, en los minutos 0, 0, 5, 10
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-3/FR-C` — 57-year-old man, delayed treatment

* **Contexto · qué pregunta este camino:** After two hours without treatment, is the deterioration and then the response to the same treatment plausible, and does a resident risk being misled by the trajectory?
* **Arribo:** crt 5 · dbp 54 · hr 124 · map 65 · rr 26 · sbp 88 · spo2 97
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 6 pasos, en los minutos 0, 60, 120, 120, 125, 130
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-3/FR-E` — 72-year-old woman, delayed treatment and recovery

* **Contexto · qué pregunta este camino:** Is the recovery after delayed treatment coherent in direction, timing and magnitude?
* **Arribo:** crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 6 pasos, en los minutos 0, 60, 120, 120, 125, 130
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

#### `CONJUNTO-3/FR-G` — 72-year-old woman, long infusion

* **Contexto · qué pregunta este camino:** A single order that spans a long interval: is the pressure trajectory across the whole infusion plausible, and is the response timed with the volume given?
* **Arribo:** crt 4 · dbp 62 · hr 112 · map 74 · rr 24 · sbp 98 · spo2 96
* **Intervenciones:** *ninguna marcada como tal en el registro*
* **Cronología:** 3 pasos, en los minutos 0, 0, 60
* **Incertidumbre:** `NO_AUTHORITY_OWNS_THESE_VALUES`
* **Decisión concreta que informa:** *ninguna de las que hoy están en el puente*

---

## 7. Los veredictos que ya existen, y qué de ellos **no** está verificado

Este matiz se conserva y no se borra. Hay grupos que **sí** llevan un veredicto humano sellado; en varios de
ellos, el propio registro declara que el veredicto fue **reportado** y **no verificado contra el almacén**
**persistido**. Un veredicto reportado no es un veredicto comprobado, y leerlo como si lo fuera es exactamente
el error que este paquete evita.

| Registro humano | Conteos que reporta | Escenarios | ¿Qué de él no se verificó? |
|---|---|---:|---:|
| `PHASE3_FIRST_HUMAN_FACULTY_REVIEW.json` | ACCEPT 1 · ACCEPT_WITH_LIMITATION 5 · RECALIBRATE 1 · REJECT 0 | 7 | **nada: verificado** |
| `PHASE3_HUMAN_FACULTY_REREVIEW.json` | ACCEPT 1 · ACCEPT_WITH_LIMITATION 3 · RECALIBRATE 0 · REJECT 0 | 4 | 5 |
| `PHASE3_HUMAN_GI_MANAGEMENT_TRACE_REVIEW.json` | ACCEPT 0 · ACCEPT_WITH_LIMITATION 10 · RECALIBRATE 0 · REJECT 0 | 10 | 7 |
| `PHASE3_HUMAN_NOREPINEPHRINE_TITRATION_REVIEW.json` | ACCEPT 5 · ACCEPT_WITH_LIMITATION 0 · RECALIBRATE 0 · REJECT 0 | 5 | 7 |

**`PHASE3_HUMAN_FACULTY_REREVIEW.json`** — lo que su propio registro declara como no verificado:

* the answers Q1 to Q5 and the overall judgments against the persisted logs
* the scenario order as persisted
* the completion state as persisted
* the lock and submit events and their order
* free-text comments (none were reported)

**`PHASE3_HUMAN_GI_MANAGEMENT_TRACE_REVIEW.json`** — lo que su propio registro declara como no verificado:

* the answers Q1 to Q5 (not reported)
* the management meaning Q6 per path (not reported)
* the overall judgments against the persisted logs
* the completion screen
* the lock and submit events, their order and their timestamps
* free-text comments (none were reported per path)
* the reviewer's identity

**`PHASE3_HUMAN_NOREPINEPHRINE_TITRATION_REVIEW.json`** — lo que su propio registro declara como no verificado:

* the answers Q1 to Q5 (not reported)
* the overall judgments against the persisted logs
* the scenario order as persisted
* the completion screen
* the lock and submit events, their order and their timestamps
* free-text comments (none were reported)
* the reviewer's identity

Qué hacer con esto es **una decisión tuya, y no es técnica**: si la trazabilidad de una ratificación exige el
contenido persistido, estos cuatro registros piden una re-verificación o una limitación declarada. Nada de lo
que hoy está certificado depende de resolverla, y por eso no bloquea ninguna línea.

## 8. Lo que este paquete deja fuera, y por qué

| Qué | Por qué no entra |
|---|---|
| Las trayectorias comparativas de los candidatos de fisiología (`docs/PHASE4_PHYSIOLOGY_CANDIDATE_TRAJECTORIES.md`) | **no están selladas como un conjunto de revisión**: viven en un documento y no en `docs/revision/`, así que el censo no las ve y no tienen digesto que las ate a una evidencia. Nadie las ha revisado, y sellarlas es el paso previo a poder revisarlas. |
| Las 20 trayectorias de la etapa 3B en sus dos representaciones anteriores | están **superadas** por el segundo sucesor, que es el que este paquete trae. Las dos anteriores siguen donde están, byte por byte. |
| Las trayectorias que ya llevan un veredicto humano | no esperan revisión: lo que de ellas queda abierto está en el apartado 3, y es otra pregunta. |
| Cualquier magnitud suelta | el mandato prohíbe pedir magnitudes aisladas, y este paquete no pide ninguna: cada decisión va con la trayectoria completa que la informa. |

Sumado: de las **81** trayectorias vivas, **26** ya llevan veredicto y **55** lo esperan. Este paquete trae esas 55, y de ellas **38** se pueden abrir hoy.

## 9. Las compuertas aguas abajo, y dónde se lee su estado

Este paquete **no copia** el valor de ninguna compuerta. Un valor copiado se desfasa, y la certificación del
núcleo activo se está trabajando en otra línea de esta misma jornada: si se cierra, dos de estas compuertas
cambian de estado sin que nadie toque este documento. Por eso aquí va **dónde** se lee, no cuánto vale.

| Compuerta | Qué exige | Dónde se lee su estado | Fuente |
|---|---|---|---|
| `ACTIVE_CORE_IS_A_CERTIFIED_MEMBER_OF_THE_LINEAGE` | la compuerta de linaje exige que el núcleo activo sea un miembro certificado; mientras no lo sea, `runtime_tone_support.availability()` rehúsa y el mapeo del tono no se puede ni probar | `docs/revision/PHASE2_AMENDMENT_7.json · certification.status` | TD-843, puerta 1 de 2 |
| `THE_TONE_WITNESS_IS_DECLARED_IN_THE_FAMILY_ADAPTER` | `tone_support_witness` debe estar declarado en el adaptador registrado de la familia para que el lector del tono común entre en esa familia | `runtime_tone_support.summary() · adapters_declaring_the_witness` | TD-843, puerta 2 de 2 |
| `A_ROUTE_EXISTS_FOR_THE_SET` | que exista una pantalla por la que una persona docente abra el conjunto; sin ruta, el conjunto está sellado y nadie lo puede revisar | `trajectory_package.census.sets() · route.has_a_route, y `MRS_TRAJECTORY_PACKAGE` para el paquete de P10-TP` | P10-TP §5 |
| `THE_SET_DECLARES_ITS_CORE_CANDIDATE` | un conjunto que no declara de qué candidato del núcleo salió no puede entrar en ningún paquete: declararlo exige un registro sucesor | `trajectory_package.census.sets() · candidate.how` | P10-TP §7.3, TD-770 |
| `COMMON_CORE_RUNTIME_AUTHORITY` | la bandera general de autoridad del núcleo común, que ninguna revisión de trayectorias mueve | `CLAUDE.md · «Restricciones vigentes de esta etapa»; hoy `False`` | Decision File |

Para leerlas todas de una vez, sin abrir nada ni encender nada:

```
python3.11 -c "import review_package, json; print(json.dumps(review_package.gates(), ensure_ascii=False, indent=1))"
```

**Un dato medido que importa para el expediente A, y su límite.** Con el lector del tono cableado y 8 mcg/min de
norepinefrina desde el minuto 20, la sistólica sube de 88,0 a 103,2 en `gi_bleed_57m` (+15,2 mmHg a los 40
minutos, +14,6 ya a los 5) y de 98,0 a 114,9 en `gi_bleed_72f` (+16,9 y +16,3), sin mover el minuto de la orden
(`TD-843`, `test_tone_wiring_gates_analysis.py`). **Esa medición se hizo bajo la vista previa de certificación,**
**que NO es evidencia de que el linaje real acepte el núcleo.** Lo que afirma es la *forma* del efecto —no mueve
el minuto de la orden, sube después, y el efecto temprano es menor que el tardío—, nunca que una magnitud esté
aprobada. Cablear el lector sigue siendo una decisión clínica, y es la que el expediente A alimenta.

## 10. Procedencia y verificación

| | |
|---|---|
| versión de esta capa | `P13-RP` |
| generado el | 2026-12-31 |
| registro sellado de este paquete | `docs/revision/PHASE13_HUMAN_REVIEW_PACKAGE_V3.json` (`HUMAN_REVIEW_PACKAGE_V3`) |
| registro **antecesor**, que no se reescribe | `docs/revision/PHASE13_HUMAN_REVIEW_PACKAGE_V2.json` (`HUMAN_REVIEW_PACKAGE_V2`) |
| escritor | `review_package.render.write()`; `render_all()` sólo devuelve el texto |
| grupos que recorre | 4 |
| trayectorias que recorre | 55 |
| decisiones declaradas en el puente | 13 (7 reutilizadas de P10-TP, 6 nuevas) |
| rasgos medibles | 14 (8 reutilizados, 6 nuevos) |

**Por qué hay un sucesor.** la V2 fija el documento por su digesto, y el documento se regeneró después sin volver a sellar el registro: el `document_sha256` de la V2 describe un texto que ya no existe. Entretanto el conjunto del opioide y el multiescenario del tono ganaron registros sucesores, de modo que el censo pasa de 10 archivos a 12 y de 121 representaciones a 144, y la ruta del opioide se mide ahora hasta el registro sucesor del paquete de trayectorias. La V3 vuelve a fijar el documento de hoy y las cifras de hoy; el ORDEN de desbloqueo no cambia y ninguna cifra se escribe a mano. El antecesor sigue donde está, byte por byte, y este registro lo
nombra con su digesto: un registro generado es inmutable y una representación nueva es un **sucesor**, nunca una
corrección en el sitio.

**Lo reutilizado, y no vuelto a escribir.** El censo de `docs/revision/`, la medición de rasgos por trayectoria,
la resolución del candidato del núcleo y la lista de lo que una revisión no podría concluir vienen de
`trajectory_package` (P10-TP) **sin tocarlo**: este paquete lo lee y no lo modifica. La clasificación de las
decisiones viene de la reconciliación sucesora (`docs/PHASE12_RECONCILIACION_SUCESORA.md`), que es la que las
parte en siete clases.

**Un defecto de medición hallado al reutilizar, declarado y no propagado.** El rasgo `DEFINITIVE_SOURCE_CONTROL`
de `trajectory_package.groups.features_of` se mide buscando «definitive control» en el propósito, el título y la
frontera. En el conjunto del opioide acierta. En las **veinte** trayectorias de la etapa 3B sale **presente al**
**revés**: la frontera dice «definitive control of the bleeding source is outside this development model», que
contiene la frase y no contiene la negación que esa heurística busca, mientras la propia trayectoria declara en
`baseline_facts` que «No definitive control of the bleeding occurs in any of these trajectories». Esta capa no
propaga el falso positivo: exige un paso **ejecutado** que nombre la hemostasia y lee la negación en todo el
texto declarado del ítem. El módulo ajeno **no se tocó** y el defecto queda declarado en `TD-860`.

**Una segunda medición de la ruta, y por qué hizo falta.** El censo de P10-TP mide la ruta sobre los **módulos**
**raíz**: quién fija el archivo como su conjunto y si `app.py` entrega su página. Eso deja fuera una ruta real,
porque un **paquete de directorio** puede dibujar trayectorias que **deriva por medición** sin nombrar el archivo
en ninguna línea. Es el caso de las 18 del opioide: `trajectory_package` las admite midiendo y las dibuja detrás
de `MRS_TRAJECTORY_PACKAGE`. Leído sólo con el censo, este paquete habría dicho que **hoy nadie puede abrirlas**,
que es falso y habría mandado a cablear algo ya cableado. La segunda medición es de tres pasos y ninguno
declarado: qué registro sellado lista trayectorias con el prefijo del archivo, qué paquete de directorio fija ese
registro, y si `app.py` nombra ese paquete.

**Aislamiento.** Este paquete es un **directorio**, no un módulo raíz: el censo de módulos raíz no se mueve.
Ninguna pantalla lo importa, `app.py` no lo nombra, y no importa `clinical_core`, el motor, el lector ni ningún
módulo de autoridad, de tono o de sombra: todo lo que lee son JSON sellados y dos módulos puros de
`trajectory_package`.

**Lo que este documento no demuestra.** Que una trayectoria esté aquí no dice que sea correcta, ni que su
fisiología esté validada, ni que su candidato esté certificado. Lo único que este documento demuestra es que
están **medidas, selladas y listas para que alguien las juzgue**. Nada de esto está validado clínicamente, y no
lo estará hasta que una persona docente lo revise de verdad.
