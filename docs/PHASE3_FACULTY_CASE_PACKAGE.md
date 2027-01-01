# Paquete de revisión docente · dos casos orientados a competencias

**Qué es.** Una página por caso para que puedas leerla de una vez y decidir. Son los dos casos cuya cadena entera
—competencia, comportamiento observable, oportunidad clínica, decisión del residente, respuesta fisiológica,
Management Trace y retroalimentación— ya quedó medida (`docs/PHASE3_COMPETENCY_E2E_CHAIN.md`, filas FD-E2E-01 a
FD-E2E-13). **No hay aquí ninguna pieza nueva de fisiología ni de currículo.**

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la
aplicación. No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no puntúa nada y no dice de
ninguna conducta que estuviera bien o mal. Donde cada página dice qué conservó el registro, es una lectura de lo
que ese registro puede sostener: no hay en ella ningún puntaje ni nivel.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce. Si una medición cambia, este
documento cambia con ella o una prueba falla en voz alta: `test_phase3_faculty_case_package.py` compara sus bytes
con los que genera `test_faculty_case_package.render_all()` y fija la huella de lo medido. El detalle técnico no
se intercala: está en el apéndice.

**Lo que el caso y el paciente dicen se cita tal como está guardado**, sin traducir, que es la misma regla que
sigue la pantalla del registro determinista.

---

## Edema pulmonar agudo hipertensivo

**1 · Presentación inicial.** A 58-year-old man arrives with rapidly worsening breathlessness. He remains upright and can speak only a few words at a time. Antecedente: hypertension. Motivo, en sus palabras: «I suddenly cannot catch my breath, especially if I lie back». Al llegar, la sala muestra presión sistólica 218 mmHg; presión diastólica 116 mmHg; frecuencia cardíaca 126 /min; saturación 81 %; frecuencia respiratoria 38 /min; trabajo respiratorio severo; relleno capilar 2 s; estado de consciencia alerta.

**2 · Competencia y comportamientos observables.** R1-04 · «Anticipate and check an intervention's effect», que el currículo sitúa en el año 1. 3 comportamientos, en las palabras del currículo:

- «States a testable expectation of an intervention.» — se vería en lo que dijo que esperaba de la intervención / las órdenes que dio.
- «Chooses the variables and the time of the reassessment.» — se vería en lo que dijo que reevaluaría / la lectura que el encuentro hizo de sus palabras de tiempo.
- «Compares what is observed with what was expected, and uses it for the next decision.» — se vería en lo que dijo que esperaba de la intervención.

**3 · Oportunidad clínica declarada.** The family already models nitroglycerin, non-invasive ventilation and a diuretic as definitive actions, and the encounter's own clock produces a visible response inside the encounter (oxygen saturation, respiratory rate, work of breathing). The curriculum's own opportunity sentence for R1-04 asks for exactly that: an intervention whose effect can be anticipated and checked at the bedside WITHIN the encounter.

Lo que este encuentro puede mostrar de la competencia: The expectation the resident states BEFORE the response, the variables and the time they choose to reassess, and the comparison they then make between the two.

La oportunidad está **propuesta y sin firmar**: quien figura como revisor es «NOBODY: a flow fixture of test_competency_case_candidates.py, not a faculty review». Leída así, la oportunidad **abre**. Leída contra la declaración que el caso del banco lleva de verdad —que declara C1, C14, C3, C4, F1, TD1 y nada para esta competencia—, **no abre**. Una firma docente. El encuentro, el registro y el código son los mismos en las dos lecturas.

**4 · Trayectorias alternativas.** 5 cursos, todos **jugados** sobre este mismo arribo, con las acciones que esta familia ya modela (ventilación no invasiva, nitroglicerina en infusión, diurético intravenoso).

| Curso | Qué se ordenó | Minutos | Qué se movió en la sala |
|---|---|---|---|
| **A** *(el curso medido)* | ventilación no invasiva, nitroglicerina en infusión, reevaluación | 10 | presión diastólica baja de 116 a 105 mmHg; frecuencia cardíaca baja de 126 a 111 /min; frecuencia respiratoria baja de 38 a 24 /min; presión sistólica baja de 218 a 187 mmHg; saturación sube de 81 a 99 %; trabajo respiratorio cambia de severo a levemente aumentado |
| **B** | reevaluación | 10 | estado de consciencia cambia de alerta a somnoliento; frecuencia respiratoria sube de 38 a 39 /min; saturación baja de 81 a 80 % |
| **C** | ventilación no invasiva, reevaluación | 10 | presión diastólica baja de 116 a 108 mmHg; frecuencia cardíaca baja de 126 a 111 /min; frecuencia respiratoria baja de 38 a 25 /min; presión sistólica baja de 218 a 194 mmHg; saturación sube de 81 a 99 %; trabajo respiratorio cambia de severo a levemente aumentado |
| **D** | nitroglicerina en infusión, reevaluación | 10 | presión diastólica baja de 116 a 113 mmHg; presión sistólica baja de 218 a 211 mmHg |
| **E** | diurético intravenoso, reevaluación | 10 | estado de consciencia cambia de alerta a somnoliento; frecuencia respiratoria sube de 38 a 39 /min; saturación baja de 81 a 80 % |

Sólo el curso A lleva las palabras del residente; los otros 4 se jugaron para la respuesta fisiológica y no llevan ninguna. No hay en este paquete ninguna trayectoria descrita y no jugada: no se construyeron cursos de varios turnos distintos del A, ni cursos con las acciones combinadas de otra forma, ni ninguno que llegue al control definitivo de la causa. Lo que no está en la tabla, no está construido.

**5 · Decisiones que el caso ofrece la oportunidad de observar.**

- Lo que el encuentro obliga a decidir: Commit to afterload reduction and non-invasive ventilation in hypertensive acute pulmonary oedema, state in advance what should change and by when, and then read the response against that statement rather than against the next vital sign.
- Lo que este encuentro puede mostrar de ello: The expectation the resident states BEFORE the response, the variables and the time they choose to reassess, and the comparison they then make between the two.

> Son decisiones que este caso ofrece la oportunidad de observar. No son respuestas que se esperen.
> No son criterios de aprobación, y aquí no se señala ninguna respuesta por encima de otra.
> Que una no aparezca en un encuentro no es desempeño insuficiente: puede ser que el caso no la ofreciera, o que el registro no la recogiera.

Qué hacer con esta sección —usarla, reescribirla o quitarla— es una decisión docente. Este paquete la presenta con sus avisos y no la convierte en instrumento.

**6 · Respuesta fisiológica.** La produce el motor de familias heredado, única autoridad en tiempo de ejecución.
- Del minuto 0 al 10: presión diastólica baja de 116 a 105 mmHg; frecuencia cardíaca baja de 126 a 111 /min; frecuencia respiratoria baja de 38 a 24 /min; presión sistólica baja de 218 a 187 mmHg; saturación sube de 81 a 99 %; trabajo respiratorio cambia de severo a levemente aumentado.
- Del minuto 10 al 20: presión diastólica baja de 105 a 104 mmHg; frecuencia cardíaca baja de 111 a 109 /min; presión media baja de 132 a 131 mmHg; frecuencia respiratoria baja de 24 a 22 /min; presión sistólica baja de 187 a 185 mmHg.

Que la respuesta venga de la decisión y no esté escrita se mide con el curso B: el mismo arribo, los mismos minutos y otra decisión dan 9 lecturas distintas (presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio).

**No es la fisiología del núcleo común.** A esta familia no se le hace esa pregunta: la vía de desarrollo del núcleo común sólo alcanza los dos casos de hemorragia digestiva.

**7 · Evidencia capturada.** Lo que el registro de ese encuentro conserva:

- R1-04·b1: el registro conserva palabras o acciones suyas donde esto se vería en lo que dijo que esperaba de la intervención (2 piezas).
  Por ejemplo, en sus palabras: «I expect the oxygen saturation to rise and the respiratory rate to fall inside ten minutes, with the work of breathing easing; if none of the three mo…»
- R1-04·b2: el registro conserva palabras o acciones suyas donde esto se vería en lo que dijo que reevaluaría (2 piezas).
  Por ejemplo, en sus palabras: «Oxygen saturation, respiratory rate and work of breathing at ten minutes»
- R1-04·b3: el registro conserva palabras o acciones suyas donde esto se vería en lo que dijo que esperaba de la intervención (2 piezas).
  Por ejemplo, en sus palabras: «I expect the oxygen saturation to rise and the respiratory rate to fall inside ten minutes, with the work of breathing easing; if none of the three mo…»

Jugado el mismo curso con el residente en silencio, 0 de los comportamientos sigue conservando evidencia y 3 pasan a «el encuentro ofreció la ocasión y el registro no guarda nada ahí». Jugado el mismo curso sin que el residente escriba una palabra, el motor hace lo mismo y el registro conserva igualmente sus órdenes. Una ocasión ofrecida no demuestra desempeño, y lo que falta en el registro no es una falta de la persona.


## Hemorragia digestiva alta con hipoperfusión

**1 · Presentación inicial.** A 57-year-old man presents after nearly fainting when standing. He looks pale and says he feels profoundly weak. Antecedente: knee osteoarthritis. Motivo, en sus palabras: «I nearly passed out when I stood up and still feel very weak». Al llegar, la sala muestra presión sistólica 88 mmHg; presión diastólica 54 mmHg; frecuencia cardíaca 124 /min; saturación 97 %; frecuencia respiratoria 26 /min; trabajo respiratorio normal; relleno capilar 5 s; estado de consciencia alerta.

**2 · Competencia y comportamientos observables.** R2-01 · «Distinguish pressure, flow, and perfusion», que el currículo sitúa en el año 2. 3 comportamientos, en las palabras del currículo:

- «Integrates several circulatory observations rather than the pressure alone.» — se vería en cómo explicó el problema. Al lado, y nunca como la conducta: lo que la sala le mostraba al decidir.
- «Proposes a mechanism and an action directed at it.» — se vería en las órdenes que dio / cómo explicó el problema.
- «Revisits the mechanism and the priority after the response to treatment.» — se vería en la prioridad que enunció / cómo explicó el problema / lo que dijo que reevaluaría / la lectura que el encuentro hizo de sus palabras de tiempo.

**3 · Oportunidad clínica declarada.** Measured in this repository, not assumed: the preliminary reading of stage 3B found that in this family the pressure is a single source and the capillary refill is the common core's own signal, so several circulatory variables move differently before and after treatment. That is the curriculum's own opportunity sentence for R2-01: circulatory compromise that the pressure alone does not explain, observable in several variables before and after treatment.

Lo que este encuentro puede mostrar de la competencia: The resident's own integration of several circulatory observations rather than the pressure alone, the action they direct at the mechanism they name, and the priority they revisit after the response.

La oportunidad está **propuesta y sin firmar**: quien figura como revisor es «NOBODY: a flow fixture of test_competency_case_candidates.py, not a faculty review». Leída así, la oportunidad **abre**. Leída contra la declaración que el caso del banco lleva de verdad —que declara C1, C14, C3, C4, F1, TD1 y nada para esta competencia—, **no abre**. Una firma docente. El encuentro, el registro y el código son los mismos en las dos lecturas.

**4 · Trayectorias alternativas.** 6 cursos, todos **jugados** sobre este mismo arribo, con las acciones que esta familia ya modela (concentrado de hematíes, inhibidor de la bomba de protones, interconsulta). Los cursos usan además cristaloide, noradrenalina en infusión, que el motor heredado ejecuta en esta familia aunque no estén entre las acciones definitivas que declara; la vía de desarrollo que gobernaría el vasopresor está cerrada (sección 6).

| Curso | Qué se ordenó | Minutos | Qué se movió en la sala |
|---|---|---|---|
| **A** *(el curso medido)* | cristaloide, concentrado de hematíes, reevaluación | 15 | relleno capilar baja de 5 a 3.9 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca baja de 124 a 117 /min; frecuencia respiratoria baja de 26 a 22 /min; presión sistólica sube de 88 a 100 mmHg |
| **B** | reevaluación | 15 | relleno capilar sube de 5 a 5.2 s; presión diastólica baja de 54 a 53 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica baja de 88 a 86 mmHg |
| **C** | cristaloide, reevaluación | 15 | relleno capilar baja de 5 a 4.7 s; presión diastólica sube de 54 a 56 mmHg; frecuencia cardíaca baja de 124 a 122 /min; frecuencia respiratoria baja de 26 a 25 /min; presión sistólica sube de 88 a 92 mmHg |
| **D** | concentrado de hematíes, reevaluación | 15 | relleno capilar baja de 5 a 4.5 s; presión diastólica sube de 54 a 57 mmHg; frecuencia cardíaca baja de 124 a 121 /min; frecuencia respiratoria baja de 26 a 24 /min; presión sistólica sube de 88 a 94 mmHg |
| **E** | inhibidor de la bomba de protones, reevaluación | 15 | relleno capilar sube de 5 a 5.1 s; presión diastólica baja de 54 a 53 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica baja de 88 a 86 mmHg |
| **F** | noradrenalina en infusión, reevaluación | 15 | relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg |

Sólo el curso A lleva las palabras del residente; los otros 5 se jugaron para la respuesta fisiológica y no llevan ninguna. No hay en este paquete ninguna trayectoria descrita y no jugada: no se construyeron cursos de varios turnos distintos del A, ni cursos con las acciones combinadas de otra forma, ni ninguno que llegue al control definitivo de la causa. Lo que no está en la tabla, no está construido.

**5 · Decisiones que el caso ofrece la oportunidad de observar.**

- Lo que el encuentro obliga a decidir: In a bleed where a vasopressor lifts the arterial pressure while the heart rate and the capillary refill do not follow, decide whether to keep raising the pressure or to treat the volume and the source.
- Lo que este encuentro puede mostrar de ello: The resident's own integration of several circulatory observations rather than the pressure alone, the action they direct at the mechanism they name, and the priority they revisit after the response.

> Son decisiones que este caso ofrece la oportunidad de observar. No son respuestas que se esperen.
> No son criterios de aprobación, y aquí no se señala ninguna respuesta por encima de otra.
> Que una no aparezca en un encuentro no es desempeño insuficiente: puede ser que el caso no la ofreciera, o que el registro no la recogiera.

Medido sobre los cursos de la sección 4: la situación que esa frase describe —la presión sube y ni la frecuencia cardíaca ni el relleno capilar la siguen— aparece en el curso F. Dónde aparece es una medición; qué hacer en ella no sale de este paquete.

Qué hacer con esta sección —usarla, reescribirla o quitarla— es una decisión docente. Este paquete la presenta con sus avisos y no la convierte en instrumento.

**6 · Respuesta fisiológica.** La produce el motor de familias heredado, única autoridad en tiempo de ejecución.
- Del minuto 0 al 15: relleno capilar baja de 5 a 3.9 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca baja de 124 a 117 /min; frecuencia respiratoria baja de 26 a 22 /min; presión sistólica sube de 88 a 100 mmHg.
- Del minuto 15 al 30: relleno capilar baja de 3.9 a 3.5 s; presión diastólica sube de 61 a 63 mmHg; frecuencia cardíaca baja de 117 a 115 /min; presión media sube de 74 a 77 mmHg; frecuencia respiratoria baja de 22 a 20 /min; presión sistólica sube de 100 a 105 mmHg.

Que la respuesta venga de la decisión y no esté escrita se mide con el curso B: el mismo arribo, los mismos minutos y otra decisión dan 6 lecturas distintas (relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica).

**No es la fisiología del núcleo común.** Las 10 condiciones que abrirían esa vía en este caso se cumplen con la configuración de desarrollo con que se mide la compuerta —lo que la decisión docente de FD-P3-203 ya autorizaba—, y esta página no la enciende. En el proceso ORDINARIO con que corre la aplicación se cumplen 6 de 10: la respuesta de la sección 6 es la del motor heredado y no la del núcleo común.

**7 · Evidencia capturada.** Lo que el registro de ese encuentro conserva:

- R2-01·b1: el registro conserva palabras o acciones suyas donde esto se vería en cómo explicó el problema (2 piezas); y 2 de lo que la sala le mostraba, al lado y nunca como su conducta.
  Por ejemplo, en sus palabras: «Haemorrhagic shock: I am integrating the pressure with the capillary refill and the heart rate in front of me, and together they say the flow is worse…»
- R2-01·b2: el registro conserva palabras o acciones suyas donde esto se vería en cómo explicó el problema (2 piezas).
  Por ejemplo, en sus palabras: «Haemorrhagic shock: I am integrating the pressure with the capillary refill and the heart rate in front of me, and together they say the flow is worse…»
- R2-01·b3: el registro conserva palabras o acciones suyas donde esto se vería en cómo explicó el problema (2 piezas).
  Por ejemplo, en sus palabras: «Haemorrhagic shock: I am integrating the pressure with the capillary refill and the heart rate in front of me, and together they say the flow is worse…»

Jugado el mismo curso con el residente en silencio, 0 de los comportamientos sigue conservando evidencia y 3 pasan a «el encuentro ofreció la ocasión y el registro no guarda nada ahí». Jugado el mismo curso sin que el residente escriba una palabra, el motor hace lo mismo y el registro conserva igualmente sus órdenes. Una ocasión ofrecida no demuestra desempeño, y lo que falta en el registro no es una falta de la persona.


## Qué les falta a los dos casos para usarse con residentes

Nombrado y medido, no supuesto. Son las mismas para los dos, porque ninguna de las seis es de un caso en particular, y ninguna se sigue de otra:

- La firma docente de la oportunidad, caso por caso. Es lo único que separa las dos lecturas de la sección 3 (`TD-207`).
- La autoría clínica del caso: el relato, la historia, la exploración, las constantes del arribo y las investigaciones son contenido clínico que nada determinista produce.
- La revisión curricular, hecha por una persona con el documento oficial delante.
- La validación clínica, por la revisión del catálogo.
- Las **dos** aprobaciones del marco, que son dos preguntas distintas y la segunda no se sigue de la primera: que el marco pueda leerse junto a un encuentro, y que pueda tomar parte en decidir que una competencia quedó demostrada. Hoy no está concedida ninguna de las dos.
- La decisión del piloto con residentes, que no es un estado de ninguna máquina de este repositorio.

Y, sobre la sección 6 de cada página: la respuesta fisiológica es la del motor heredado, no la del núcleo común (`TD-206`).


---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer las dos páginas de arriba.

- **De dónde sale cada sección.** La competencia y sus comportamientos, de `curricular_registry` y
  `curricular_behaviors`; la oportunidad, de `evaluation_basis.freeze` y `observation_opportunities.resolve`; la
  decisión del residente, del lector congelado, `order_pipeline` y el libro de órdenes; la respuesta fisiológica,
  de `family_engine` a través de `pilot_acceptance.Encounter`; el registro, de `clinical_trace.read` sin perfil; la
  evidencia, de `curricular_behaviors.read`. Ninguno se reimplementa en este paquete.
- **Las trayectorias.** Se juegan con `test_faculty_case_package.COURSES`, con la semilla fija 1234. Las clases
  de orden de los cinco cursos son las que la familia declara en `engine.definitive_actions`, más la reevaluación.
- **Lo que el paquete NO lee del caso.** `faculty.diagnosis`, `faculty.management_focus`, `faculty.discriminating_findings`. Son campos autorados del propio caso; ponerlos al lado de
  «las decisiones que el caso ofrece observar» es la confusión que este paquete existe para no cometer.
- **Dónde está cada afirmación medida.** `docs/PHASE3_COMPETENCY_E2E_CHAIN.md` §3 (la cadena, eslabón por eslabón),
  §4 (los catorce controles negativos) y §5 (los tres hallazgos materiales).
- **Deuda abierta que este paquete nombra.** `TD-204` (la lectura del tiempo), `TD-205` (los textos en español sin
  aprobar), `TD-206` (la fisiología del núcleo común), `TD-207` (la firma docente de la oportunidad).
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `E2E-R1-04-PULMONARY-EDEMA` → `968408ea9b3af33b552cfb23435baef9b9d304d5446059628cf18141a2a88328`
  - `E2E-R2-01-GI-BLEED` → `0ff0fdd63132166244db17f205218a734b74a56665edfde3e670a3b59d29ec85`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin aprobar ningún
marco; sin declarar ninguna oportunidad; sin firmar nada; sin generar casos ni añadirlos al banco; sin IA; sin
puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
