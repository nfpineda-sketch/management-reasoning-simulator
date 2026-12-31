"""The language the four documents are written in, kept in one table.

Faculty decision of 2026-09-23: the documents follow the language the reader
chose. English is the default and its path is unchanged -- ``t`` returns the
source string untouched -- so this cannot alter an English document.

**What is translated is the document's own words**: its section titles, its
labels, its captions, its notices. Three things stay as they are:

  * **the resident's own words**, quoted verbatim, in whichever language they
    wrote them. Splicing a translation into somebody's quoted sentence would
    be putting words in their mouth;
  * **the model's prose**, which is generated in English by contract. A Spanish
    document therefore carries Spanish chrome and English reasoning, and says
    so on the page rather than leaving it to be noticed;
  * **the clinical identifiers** -- doses, units, drug names, times, event
    identifiers -- which are the same in both languages by design, so that a
    change of language cannot alter physiology, timing or assessment.

A missing translation falls back to English, which is the safe failure. It is
also the silent one, so ``test_the_documents_speak_the_readers_language``
walks the renderers and fails when any visible string is missing from this
table. That test is what keeps the table honest: editing an English sentence
breaks it until the Spanish is updated too.
"""

from language import DEFAULT, LANGUAGES          # noqa: F401  (re-export)


def t(text, language=None):
    """The document's own words in the reader's language."""
    if not text or language in (None, "en"):
        return text
    table = TABLES.get(language)
    if not table:
        return text
    return table.get(text, text)


def missing(strings, language="es"):
    """Which of these strings this table cannot say. Empty is good."""
    table = TABLES.get(language, {})
    return sorted({text for text in strings
                   if text and text not in table and text not in KEEP})


# Written the same in both languages, and declared here so that the guard test
# cannot be satisfied by forgetting one. Two kinds only:
#
#   * the names of the product and of its documents, which the programme uses
#     untranslated in its Spanish material as well;
#   * markup with no words of its own.
KEEP = frozenset({
    "Management Reasoning Simulator",
    "MANAGEMENT REASONING SIMULATOR",
    "Management Trace",
    "Faculty Assessment Brief",
})

# *[`TD-1050`, 2026-12-31: LA PALABRA QUE EN ESPAÑOL SE ESCRIBE IGUAL, que no es lo mismo que una sin traducir.
# El control de la tabla dice que una entrada cuyo español es idéntico a su inglés es un hueco, y tiene razón en
# general: un hueco se ve exactamente así. Pero «no» es «no» en los dos idiomas, y su pareja de la misma pantalla
# --`'yes': 'sí'`-- sí cambia, lo que muestra que la entrada se tradujo y no se olvidó. Un homógrafo así no cabe en
# `KEEP`, que es para lo que NO se traduce y por eso no está en la tabla: éste sí está, y con razón, porque la
# pantalla lo pide por la tabla como cualquier otra palabra. Se declara aparte, en una lista que el control exige
# **pequeña** y cuyo único miembro debe estar de verdad en la tabla: así, olvidar una traducción sigue sin pasar
# inadvertido, y la excepción no se puede conceder callando.]*
SAME_IN_BOTH_LANGUAGES = frozenset({
    "no",
})

ES = {
    'not present':
        'no presente',
    'changing':
        'en cambio',
    'uncertain':
        'incierto',
    'The resident set these against one another.':
        'El residente los contrastó entre sí.',
    "some read by a model":
        "algunos leídos por un modelo",
    'Findings mentioned':
        'Hallazgos mencionados',
    'Link expressed':
        'Relación expresada',
    'these findings were given as the reason: "{marker}"':
        'esos hallazgos se dieron como la razón: «{marker}»',
    'Link to the interpretation: not stated.':
        'Relación con la interpretación: no explicitada.',
    'Findings mentioned: not stated.':
        'Hallazgos mencionados: no explicitados.',
    'stated earlier, in decision {n} at {minute:g} min':
        'enunciado antes, en la decisión {n} al minuto {minute:g}',
    'stated in this entry':
        'enunciado en esta entrada',
    'shared with the plan of an earlier decision': 'compartido con el plan de una decisión anterior',
    'explained afterwards, as a retrospective': 'explicado después, como retrospectiva',
    'shared with the plan of decision {n} at {minute:g} min': 'compartido con el plan de la decisión {n}, a los {minute:g} min',
    'stated earlier in this encounter':
        'enunciado antes en este encuentro',
    'completed in the follow-up':
        'completado en el formulario',
    'composed by the application from your other words':
        'compuesto por la aplicación a partir de sus otras palabras',
    'Working model':
        'Modelo de trabajo',
    'Priority':
        'Prioridad',
    'Rationale':
        'Fundamento',
    'Preserve':
        'Preservar',
    "Not stated before this order: {elements}.":
        "No se enunció antes de esta orden: {elements}.",
    "which problem was being addressed first":
        "qué problema se estaba abordando primero",
    "when the reassessment would happen":
        "cuándo ocurriría la reevaluación",
    '" color="#FFFFFF"><b>Open this encounter → review and record your assessment</b></link>':
        '" color="#FFFFFF"><b>Abrir este encuentro → revisar y registrar su evaluación</b></link>',
    '- proposed by the AI and not yet confirmed or dismissed. It carries no penalty until you decide.':
        '- propuesto por la IA y aún no confirmado ni descartado. No lleva penalización hasta que usted decida.',
    '. Full generation record, citations and rationales in the complete PDF.':
        '. El registro de generación completo, las citas y los fundamentos están en el PDF completo.',
    '. It is held for your reading because':
        '. Queda retenido para su lectura porque',
    '. No new rating was assigned and no recorded faculty judgment was changed.':
        '. No se asignó ninguna calificación nueva ni se cambió ningún juicio docente registrado.',
    '. Not ACGME Milestone levels, Canadian stages or EPA supervision levels.':
        '. No son niveles de Milestone de ACGME, etapas canadienses ni niveles de supervisión de APC.',
    '1  Read the synthesis and concerns  ·  2  Check the evidence  ·  3  Record your judgment':
        '1  Lea la síntesis y las preocupaciones  ·  2  Revise la evidencia  ·  3  Registre su juicio',
    '1 · WHAT YOU HAD OBSERVED':
        '1 · LO QUE HABÍA OBSERVADO',
    '2 · HOW YOU REASONED':
        '2 · CÓMO RAZONÓ',
    '3 · WHAT YOU ORDERED':
        '3 · LO QUE INDICÓ',
    '4 · WHAT YOU EXPECTED':
        '4 · LO QUE ESPERABA',
    '5 · WHAT WAS RECORDED NEXT':
        '5 · LO QUE SE REGISTRÓ DESPUÉS',
    '6 · NEXT MANAGEMENT ADJUSTMENT':
        '6 · SIGUIENTE AJUSTE DEL MANEJO',
    '6 · POINT TO REVISIT':
        '6 · PUNTO PARA REVISAR',
    ': requested; no result was recorded':
        ': solicitado; no se registró resultado',
    '<b>Recorded course:</b>':
        '<b>Curso registrado:</b>',
    '<font size="8" color="#607482">(composed by the application from your other words, not typed by you)</font>':
        '<font size="8" color="#607482">(compuesto por la aplicación a partir de sus otras palabras, no escrito por usted)</font>',
    'A confirmed event can both lower a domain and carry the safety penalty. That double weight is deliberate.':
        'Un evento confirmado puede bajar un dominio y además llevar la penalización de seguridad. Ese doble peso es deliberado.',
    'AI INTERPRETATION INCOMPLETE':
        'INTERPRETACIÓN DE IA INCOMPLETA',
    'AI INTERPRETATION PARTIAL':
        'INTERPRETACIÓN DE IA PARCIAL',
    'AI SUGGESTION':
        'SUGERENCIA DE IA',
    'AI SUMMARY OF YOUR LATER REFLECTION':
        'RESUMEN DE IA DE SU REFLEXIÓN POSTERIOR',
    'AI draft - faculty judgment required | Model:':
        'Borrador de IA - requiere juicio docente | Modelo:',
    'AI draft. Every suggestion in this brief stays provisional until you record your own judgment. Assistance and autonomy:':
        'Borrador de IA. Toda sugerencia de este informe es provisional hasta que usted registre su propio juicio. Asistencia y autonomía:',
    'AI interpretation':
        'Interpretación de IA',
    'AI interpretation of the trajectory':
        'Interpretación de IA de la trayectoria',
    'AI passage(s) withheld from the reading above, kept here with the reason:':
        'Pasaje(s) de IA retenidos de la lectura anterior, conservados aquí con su motivo:',
    'AI suggestion on record:':
        'Sugerencia de IA registrada:',
    'AI suggestions are provisional; documented factual corrections have been applied. Resolve the concerns on page 1 before accepting a suggestion; the rationale excerpts and evidence anchors are a reading aid.':
        'Las sugerencias de IA son provisionales; se aplicaron las correcciones factuales documentadas. Resuelva las preocupaciones de la página 1 antes de aceptar una sugerencia; los extractos de fundamento y las anclas de evidencia son una ayuda de lectura.',
    'AI synthesis of your recorded decisions and subsequent reflection. It is a learning report: it does not award a grade, establish competence or infer a cognitive bias. Every interpretation below is provisional until your faculty reviews it.':
        'Síntesis de IA de sus decisiones registradas y de su reflexión posterior. Es un informe de aprendizaje: no otorga una calificación, no establece competencia y no infiere un sesgo cognitivo. Toda interpretación de abajo es provisional hasta que su docente la revise.',
    'AI-generated decision support for faculty review':
        'Apoyo a la decisión generado por IA para revisión docente',
    'AI-generated interpretation for faculty review. Suggestions remain provisional until the faculty member reviews the evidence and records a judgment.':
        'Interpretación generada por IA para revisión docente. Las sugerencias son provisionales hasta que el docente revise la evidencia y registre un juicio.',
    'AVAILABLE AND NOT ASKED ABOUT':
        'DISPONIBLE Y NO PREGUNTADO',
    'AWAITING YOUR DECISION':
        'PENDIENTE DE SU DECISIÓN',
    'Airway and ventilation':
        'Vía aérea y ventilación',
    'Alternative action':
        'Acción alternativa',
    'Ask this rather than judge it:':
        'Pregunte esto en vez de juzgarlo:',
    'Assistance context':
        'Contexto de asistencia',
    'Available and not asked about:':
        'Disponible y no preguntado:',
    "Blue excerpts reproduce the learner's recorded words. The analysis and questions are AI interpretations to verify against the complete Management Trace.":
        'Los extractos en azul reproducen las palabras registradas del residente. El análisis y las preguntas son interpretaciones de IA que hay que verificar contra el Management Trace completo.',
    'Breathing effort':
        'Esfuerzo respiratorio',
    'COMPLETED RECORD':
        'REGISTRO COMPLETADO',
    'CRITICAL EVENTS CONFIRMED':
        'EVENTOS CRÍTICOS CONFIRMADOS',
    'Capillary refill':
        'Llene capilar',
    'Changed from the proposed':
        'Cambiado respecto de lo propuesto',
    'Clinical cue to watch':
        'Señal clínica a vigilar',
    'Competency correspondence · local simulated evidence':
        'Correspondencia de competencias · evidencia simulada local',
    'D = recorded decision and simulation time. Reflection = post-encounter evidence and does not establish what was understood during care. Suggestions add no credit and save no assessment. Encounter':
        'D = decisión registrada y tiempo de simulación. Reflexión = evidencia posterior al encuentro; no establece qué se comprendió durante la atención. Las sugerencias no otorgan crédito ni guardan evaluación. Encuentro',
    'DECISION REVIEW':
        'REVISIÓN DE DECISIONES',
    'DRAFT - REVIEW IN PROGRESS':
        'BORRADOR - REVISIÓN EN CURSO',
    'Debrief question':
        'Pregunta de debriefing',
    'Decisions worth revisiting':
        'Decisiones que vale la pena revisar',
    'ENCOUNTER ASSESSMENT SUPPORT':
        'APOYO A LA EVALUACIÓN DEL ENCUENTRO',
    'Each decision is shown as it happened: what you had observed, how you reasoned, what you ordered, what you expected, what was recorded next, and what changed after it. Your later reflection is summarised separately by the model, because it is retrospective and does not describe what you necessarily knew at the time.':
        'Cada decisión se muestra tal como ocurrió: lo que había observado, cómo razonó, lo que indicó, lo que esperaba, lo que se registró después, y qué cambió tras ella. Su reflexión posterior la resume el modelo por separado, porque es retrospectiva y no describe lo que necesariamente sabía en ese momento.',
    'ENGINE CONVENTIONS THIS ENCOUNTER TOUCHED':
        'CONVENCIONES DEL MOTOR QUE ESTE ENCUENTRO TOCÓ',
    'These outputs follow engine conventions the faculty has not yet decided (docs/PESOS_CASOS.md, section 4). They bound those specific observations only: do not ground a deficiency on one of them alone. Everything else in the encounter is evaluated as usual.':
        'Estas salidas siguen convenciones del motor que la facultad aún no decide (docs/PESOS_CASOS.md, sección 4). Acotan sólo esas observaciones específicas: no funde una deficiencia únicamente en una de ellas. Todo lo demás del encuentro se evalúa como siempre.',
    'Pending: {decision}.':
        'Pendiente: {decision}.',
    'Rests on it: {depends}':
        'Descansa en ella: {depends}',
    'Weight type per drug and indication (decisions C and E)':
        'Tipo de peso por fármaco e indicación (decisiones C y E)',
    'Infusion weight basis and effect reference (decision E)':
        'Peso de las infusiones y referencia de su efecto (decisión E)',
    'Neuromuscular blocker dosing weight (decision C)':
        'Peso de dosificación del bloqueante neuromuscular (decisión C)',
    'Required minute ventilation and default tidal volume (section 4)':
        'Ventilación minuto requerida y volumen corriente por defecto (sección 4)',
    'Baseline urine output and residual renal function (decision D)':
        'Diuresis basal y función renal residual (decisión D)',
    'Baseline urine output weight basis (decision D)':
        'Base de peso de la diuresis basal (decisión D)',
    'The executed dose, and what followed from it.':
        'La dosis ejecutada, y lo que siguió de ella.',
    'The pressure and heart-rate response recorded after these rates.':
        'La respuesta de presión y frecuencia registrada tras esas tasas.',
    'How long paralysis lasted, and any decision timed against it.':
        'Cuánto duró la parálisis, y toda decisión medida contra ella.',
    'The PaCO2 and pH trajectory on the ventilator.':
        'La trayectoria de PaCO2 y pH en el ventilador.',
    'The measured urine output, and the response to the diuretic.':
        'La diuresis medida, y la respuesta al diurético.',
    'The measured urine output before and after the diuretic.':
        'La diuresis medida antes y después del diurético.',
    'The gases follow a required minute ventilation and a default tidal volume calibrated at 70 kg, while a tidal volume per kilogram uses the predicted body weight (decision B).':
        'Los gases siguen una ventilación minuto requerida y un volumen corriente por defecto calibrados a 70 kg, mientras un volumen por kilo usa el peso corporal predicho (decisión B).',
    'This case declares minimal residual renal function; the exact residual baseline the model ran on is a simulator convention pending that decision.':
        'Este caso declara una función renal residual mínima; la basal residual exacta con la que corrió el modelo es una convención del simulador pendiente de esa decisión.',
    'The baseline urine output is calibrated at 70 kg whatever the chart weighs, pending the faculty\'s basis for it.':
        'La diuresis basal está calibrada a 70 kg pese lo que pese la ficha, pendiente de la base que la facultad decida.',
    'Encounter revision':
        'Revisión del encuentro',
    'Evidence to discuss':
        'Evidencia para discutir',
    'Expected effect':
        'Efecto esperado',
    'FACULTY REVIEW · AI DRAFT':
        'REVISIÓN DOCENTE · BORRADOR DE IA',
    'FACULTY REVIEW • AI DRAFT':
        'REVISIÓN DOCENTE • BORRADOR DE IA',
    'Faculty Assessment Brief - concise review':
        'Faculty Assessment Brief - revisión concisa',
    'Feedback draft - editable in the app':
        'Borrador de retroalimentación - editable en la aplicación',
    'Flagged for review, carrying no deduction:':
        'Señalado para revisión, sin deducción:',
    'Focused debrief prompts':
        'Preguntas de debriefing focalizadas',
    'Generation record':
        'Registro de generación',
    'Guided - structured help directed the reasoning (faculty-reported).':
        'Guiada - una ayuda estructurada dirigió el razonamiento (informado por el docente).',
    'HISTORY OBTAINED':
        'HISTORIA OBTENIDA',
    'In the app: open this encounter, inspect the evidence, then edit and save each objective assessment.':
        'En la aplicación: abra este encuentro, revise la evidencia, y luego edite y guarde la evaluación de cada objetivo.',
    'Independent - faculty has verified no additional help.':
        'Independiente - el docente verificó que no hubo ayuda adicional.',
    'Initiate resuscitation':
        'Iniciar reanimación',
    'Insufficient evidence':
        'Evidencia insuficiente',
    'Insufficient evidence to judge':
        'Evidencia insuficiente para juzgar',
    'Interpretation limits':
        'Límites de la interpretación',
    'Justify action or observation':
        'Justificar la acción o la observación',
    'Keep alternatives open':
        'Mantener alternativas abiertas',
    'Learner report · AI interpretation · Renderer':
        'Informe del residente · interpretación de IA · Renderizador',
    'Look beyond the first finding':
        'Mirar más allá del primer hallazgo',
    'MANAGEMENT REASONING RUBRIC':
        'RÚBRICA DE RAZONAMIENTO DE MANEJO',
    'Manage resuscitation':
        'Conducir la reanimación',
    'Management Trace - learner synthesis':
        'Management Trace - síntesis del residente',
    'Needs faculty judgment':
        'Requiere juicio docente',
    'Needs improvement':
        'Requiere mejorar',
    'Next management priority':
        'Siguiente prioridad de manejo',
    'No additional evidence-supported pattern was identified.':
        'No se identificó ningún otro patrón sostenido por la evidencia.',
    'No before/after observations recorded.':
        'No se registraron observaciones antes ni después.',
    'No before/after observations were recorded.':
        'No se registraron observaciones antes ni después.',
    'No cited decision':
        'Ninguna decisión citada',
    'No executed action documented.':
        'No se documentó ninguna acción ejecutada.',
    'No expectation was recorded, so this decision has no expectation to compare.':
        'No se registró ninguna expectativa, así que esta decisión no tiene expectativa que comparar.',
    'No explicit working model, priority or rationale was recorded.':
        'No se registró explícitamente un modelo de trabajo, una prioridad ni un fundamento.',
    'No observations were recorded before this decision.':
        'No se registraron observaciones antes de esta decisión.',
    'No question was asked of the patient or the available history source during this encounter.':
        'No se hizo ninguna pregunta al paciente ni a la fuente de historia disponible durante este encuentro.',
    'No question was asked of the patient or the available history source.':
        'No se hizo ninguna pregunta al paciente ni a la fuente de historia disponible.',
    'No recorded measurements':
        'Sin mediciones registradas',
    'No recorded opportunity':
        'Sin oportunidad registrada',
    'No review points were provided. Verify the source evidence before accepting any suggestion.':
        'No se entregaron puntos de revisión. Verifique la evidencia de origen antes de aceptar cualquier sugerencia.',
    'No supporting reference selected':
        'Ninguna referencia de respaldo seleccionada',
    'No supporting references were selected. Do not infer an observed skill from absence of evidence.':
        'No se seleccionó ninguna referencia de respaldo. No infiera una habilidad observada a partir de la ausencia de evidencia.',
    'Non-executed entry':
        'Entrada no ejecutada',
    'Information obtained':
        'Información obtenida',
    'Autonomy not determined: requires faculty confirmation':
        'Autonomía no determinada: requiere confirmación docente',
    'No external help': 'Sin ayuda externa',
    'External help received': 'Con ayuda externa',
    'Not reported': 'No informado',
    '(declared by the resident)': '(declaración de la persona residente)',
    '(declared by faculty)': '(declaración docente)',
    '(declared by an administrator)': '(declaración de administración)',
    '(declared)': '(declarado)',
    '(nobody has declared it)': '(nadie lo ha declarado)',
    'Synthetic test: automated run without external assistance':
        'Prueba sintética: ejecución automatizada sin asistencia externa',
    'An autonomy the record cannot establish is left for faculty confirmation.':
        'Una autonomía que el registro no permite establecer queda para confirmación docente.',
    'not modelled in this version of the simulator':
        'no modelado en esta versión del simulador',
    'Not assessed in this encounter':
        'No evaluado en este encuentro',
    'Not assessed in this encounter - no recorded opportunity to demonstrate it':
        'No evaluado en este encuentro - sin oportunidad registrada para demostrarlo',
    'Not known / not documented. Faculty must establish the assistance received before judging autonomy.':
        'No se sabe / no está documentado. El docente debe establecer la asistencia recibida antes de juzgar la autonomía.',
    'Not recorded.':
        'No registrado.',
    'Not yet recorded. Complete your comparison and adaptation plan in the app.':
        'Aún no registrado. Complete su comparación y su plan de adaptación en la aplicación.',
    'Observed context':
        'Contexto observado',
    'One line each; the rationale and the evidence for these are in the complete PDF and in the app. They still need your judgment to be recorded.':
        'Una línea cada uno; el fundamento y la evidencia de estos están en el PDF completo y en la aplicación. Igual necesitan que usted registre su juicio.',
    'Oxygen saturation':
        'Saturación de oxígeno',
    'PATTERNS TO PRESERVE':
        'PATRONES QUE CONVIENE CONSERVAR',
    'POCUS in management':
        'POCUS en el manejo',
    # The foundation challenges' compact titles (DF-2, 2026-09-27).
    'Relate the rhythm to the patient':
        'Relacionar el ritmo con el paciente',
    'Anticipate and check an effect':
        'Anticipar y comprobar un efecto',
    'Pressure, flow and perfusion':
        'Presión, flujo y perfusión',
    'PROVISIONAL OBJECTIVE ASSESSMENTS':
        'EVALUACIONES DE OBJETIVOS PROVISIONALES',
    'Performance synthesis':
        'Síntesis del desempeño',
    'Points are recorded observations; lines connect them and do not show continuous monitoring. Missing values interrupt the line, and each panel has its own vertical scale. The dashed marks are the minutes at which D1-D':
        'Los puntos son observaciones registradas; las líneas los unen y no representan monitorización continua. Los valores faltantes interrumpen la línea, y cada panel tiene su propia escala vertical. Las marcas punteadas son los minutos en que se tomaron D1-D',
    'Points for faculty review':
        'Puntos para revisión docente',
    'Post-encounter reflection':
        'Reflexión posterior al encuentro',
    'Procedural sedation':
        'Sedación para procedimientos',
    'Prompted - additional prompts were needed (faculty-reported).':
        'Con orientación - se necesitó orientación adicional (informado por el docente).',
    'Pulse present':
        'Pulso presente',
    'QUESTIONS FOR YOUR NEXT ENCOUNTER':
        'PREGUNTAS PARA SU PRÓXIMO ENCUENTRO',
    'Questions before recording':
        'Preguntas antes de registrar',
    'RATIONALE EXCERPT · EVIDENCE':
        'EXTRACTO DEL FUNDAMENTO · EVIDENCIA',
    'REVIEW COMPLETE':
        'REVISIÓN COMPLETA',
    'Read the full synthesis in the app before judging this encounter.':
        'Lea la síntesis completa en la aplicación antes de juzgar este encuentro.',
    'Read this review point in full in the app; its context cannot be safely shortened here.':
        'Lea este punto de revisión completo en la aplicación; su contexto no se puede acortar aquí sin riesgo.',
    'Reasoning during the encounter and later reflection':
        'Razonamiento durante el encuentro y reflexión posterior',
    'Reassess the handover frame':
        'Reevaluar el marco de la entrega',
    'Reassessment target and timing':
        'Objetivo y momento de la reevaluación',
    'Recognize atypical illness':
        'Reconocer la enfermedad atípica',
    'Recognize instability':
        'Reconocer la inestabilidad',
    'Reconsider the initial model':
        'Reconsiderar el modelo inicial',
    "Recorded changes do not establish a treatment's causal effect.":
        'Los cambios registrados no establecen el efecto causal de un tratamiento.',
    'Recorded decision':
        'Decisión registrada',
    'Recorded evidence to inspect':
        'Evidencia registrada para revisar',
    'Recorded learner excerpt -':
        'Extracto registrado del residente -',
    'Recorded patient trajectory':
        'Trayectoria registrada del paciente',
    'Recorded reasoning under simulation: not teamwork, hands-on airway or procedural skill, and not image acquisition. A local observation awards no Milestone level or EPA. Scope per objective and competency correspondence are in the complete PDF.':
        'Razonamiento registrado bajo simulación: no es trabajo en equipo, ni destreza manual de vía aérea o procedimiento, ni adquisición de imágenes. Una observación local no otorga ningún nivel de Milestone ni APC. El alcance por objetivo y la correspondencia de competencias están en el PDF completo.',
    'Recorded reassessment plan:':
        'Plan de reevaluación registrado:',
    'Report provenance':
        'Procedencia del informe',
    'Respiratory rate':
        'Frecuencia respiratoria',
    'Review the analysis-specific limits in the app.':
        'Revise en la aplicación los límites propios de este análisis.',
    'Review the full rationale in the app before judging this objective.':
        'Revise el fundamento completo en la aplicación antes de juzgar este objetivo.',
    "Review this decision's full debrief question in the app.":
        'Revise en la aplicación la pregunta de debriefing completa de esta decisión.',
    'Review, edit and record':
        'Revisar, editar y registrar',
    'Seek discordant evidence':
        'Buscar evidencia discordante',
    'Selected analysis limit:':
        'Límite del análisis seleccionado:',
    'Selected evidence and provisional suggestions for faculty review':
        'Evidencia seleccionada y sugerencias provisionales para revisión docente',
    'Source fingerprint:':
        'Huella de origen:',
    'Source revision:':
        'Revisión de origen:',
    'Source-bound AI interpretation of management decisions and observed patient response':
        'Interpretación de IA ligada al origen, sobre las decisiones de manejo y la respuesta observada del paciente',
    'Strengths supported by the record':
        'Fortalezas sostenidas por el registro',
    'Suggested assessments':
        'Evaluaciones sugeridas',
    'Suggested depth:':
        'Profundidad sugerida:',
    'Suggested improvement needed':
        'Se sugiere que requiere mejorar',
    'Suggested satisfactory demonstration':
        'Se sugiere demostración satisfactoria',
    'Suggested satisfactory, and settled by the record':
        'Se sugiere satisfactorio, y el registro lo resuelve',
    'Systolic pressure':
        'Presión sistólica',
    'Technical record —':
        'Registro técnico —',
    'Technical record — AI passages that stopped at the analysis length limit and were therefore not used in the reading above:':
        'Registro técnico — pasajes de IA que se detuvieron en el límite de longitud del análisis y por eso no se usaron en la lectura anterior:',
    'The AI reading of the trajectory is not shown here; it is kept in the technical record at the end with the reason.':
        'La lectura de IA de la trayectoria no se muestra aquí; queda en el registro técnico del final, con su motivo.',
    'The AI synthesis is not shown here: it was withheld, and the passage is kept in the technical record at the end with the reason. What follows is read from the record, and is not an interpretation.':
        'La síntesis de IA no se muestra aquí: fue retenida, y el pasaje queda en el registro técnico del final con su motivo. Lo que sigue se lee del registro, y no es una interpretación.',
    'The encounter in perspective':
        'El encuentro en perspectiva',
    'The history you took':
        'La historia que tomó',
    "The patient answers for the whole encounter, so these were available. Not asking is an omission of the resident's, not a limitation of the record, and it is not a reason to withhold a judgement.":
        'El paciente responde durante todo el encuentro, así que esto estaba disponible. No preguntarlo es una omisión del residente, no una limitación del registro, y no es motivo para retener un juicio.',
    'The patient answers what you ask, for the whole encounter. A topic you did not ask about was available to you: it is not missing from the record, it was not obtained.':
        'El paciente responde lo que usted le pregunte, durante todo el encuentro. Un tema que no preguntó estaba disponible para usted: no falta en el registro, no se obtuvo.',
    'The record cannot settle this:':
        'El registro no puede resolver esto:',
    'The source fingerprint binds this analysis to the frozen encounter and locked reflections. The full encounter record remains available separately.':
        'La huella de origen liga este análisis al encuentro congelado y a las reflexiones bloqueadas. El registro completo del encuentro queda disponible por separado.',
    'This brief does not save an assessment, add observations, or confirm an objective. Only the supported simulated components are considered.':
        'Este informe no guarda una evaluación, no agrega observaciones y no confirma un objetivo. Sólo se consideran los componentes simulados soportados.',
    'Threshold for changing course':
        'Umbral para cambiar de rumbo',
    'Time not recorded':
        'Hora no registrada',
    'WHAT EACH MARK WAS':
        'QUÉ FUE CADA MARCA',
    'WHAT YOU ASKED, AND WHAT YOU WERE TOLD':
        'LO QUE PREGUNTÓ, Y LO QUE LE DIJERON',
    'Weigh the current evidence':
        'Sopesar la evidencia actual',
    'What this encounter can and cannot show':
        'Lo que este encuentro puede y no puede mostrar',
    'What to carry forward':
        'Qué llevarse de aquí',
    'What you did. Why you acted. What happened next.':
        'Lo que hizo. Por qué actuó. Qué pasó después.',
    'Written by the model from what you wrote after the encounter. It is retrospective and does not establish what you understood while deciding.':
        'Escrito por el modelo a partir de lo que usted escribió después del encuentro. Es retrospectivo y no establece qué comprendía mientras decidía.',
    'Written by you after the comparison. It is your own text and is not part of the AI analysis above.':
        'Escrito por usted después de la comparación. Es su propio texto y no forma parte del análisis de IA de arriba.',
    'YOUR MANAGEMENT, RECONSTRUCTED':
        'SU MANEJO, RECONSTRUIDO',
    'Your later adaptation plan':
        'Su plan de adaptación posterior',
    'airway preparation was not marked as completed':
        'la preparación de la vía aérea no quedó marcada como completada',
    'airway_prepared remained false':
        'airway_prepared siguió en falso',
    'before the encounter closed at':
        'antes de que el encuentro cerrara a las',
    'clinical update':
        'actualización clínica',
    'decision prompts shown; full analysis contains the rest.':
        'preguntas por decisión mostradas; el análisis completo contiene el resto.',
    'diagnostic result':
        'resultado de examen',
    'encounter record':
        'registro del encuentro',
    'factual correction(s) applied to the AI text; the stored brief keeps the original wording.':
        'corrección(es) factual(es) aplicada(s) al texto de IA; el informe guardado conserva la redacción original.',
    'factual correction(s) were applied to the AI text at render time; the saved analysis keeps the original wording.':
        'corrección(es) factual(es) aplicada(s) al texto de IA al renderizar; el análisis guardado conserva la redacción original.',
    'factual correction(s) were applied to the AI text at render time; the stored brief keeps the original wording.':
        'corrección(es) factual(es) aplicada(s) al texto de IA al renderizar; el informe guardado conserva la redacción original.',
    'in the full analysis before finalizing.':
        'en el análisis completo antes de finalizar.',
    'interpretation field(s) reached the analysis length limit and are marked where they stop.':
        'campo(s) de interpretación alcanzaron el límite de longitud del análisis y están marcados donde se detienen.',
    'no executed action recorded':
        'ninguna acción ejecutada registrada',
    'no recorded change':
        'sin cambio registrado',
    'patient history':
        'historia del paciente',
    'patient update':
        'actualización del paciente',
    'question(s) asked.':
        'pregunta(s) hecha(s).',
    'recorded decisions':
        'decisiones registradas',
    'recorded decisions between':
        'decisiones registradas entre',
    'requested at decision':
        'solicitado en la decisión',
    "review points, in the analysis's original order. Read the remaining":
        'puntos de revisión, en el orden original del análisis. Lea los restantes',
    'selected review priorities':
        'prioridades de revisión seleccionadas',
    'were taken: they show when you acted, and a change after a mark does not establish that the action caused it.':
        'fueron tomadas: muestran cuándo actuó, y un cambio posterior a una marca no establece que la acción lo haya causado.',
    'your later reflection on D':
        'su reflexión posterior sobre D',
    'your own order':
        'su propia orden',
    '| Prompt version:':
        '| Versión del prompt:',
    '| Suggested autonomy:':
        '| Autonomía sugerida:',
    '· Faculty judgment required':
        '· Requiere juicio docente',
    '· no result recorded':
        '· sin resultado registrado',
    '— withheld for':
        '— retenido por',
    '{id} · revision {n} · Faculty judgment required':
        '{id} · revisión {n} · requiere juicio docente',
    'DECISION {n} · CONTINUED':
        'DECISIÓN {n} · CONTINUACIÓN',
    'Learner report · AI interpretation · Renderer {v}':
        'Informe del residente · interpretación de IA · renderizador {v}',
    ', and {n} more':
        ', y {n} más',
    '3 of {n} decision prompts shown; full analysis contains the rest.':
        '3 de {n} preguntas por decisión mostradas; el análisis completo contiene el resto.',
    'AI draft - faculty judgment required | Model: {model} | Generated: {when}\nEncounter revision {revision} | Source: {source}':
        'Borrador de IA - requiere juicio docente | Modelo: {model} | Generado: {when}\nRevisión del encuentro {revision} | Origen: {source}',
    'Changed from the proposed {score}:':
        'Cambiado respecto de lo propuesto ({score}):',
    'D = recorded decision and simulation time. Reflection = post-encounter evidence and does not establish what was understood during care. Suggestions add no credit and save no assessment. Encounter {encounter} · revision {revision} · {model}. Full generation record, citations and rationales in the complete PDF.':
        'D = decisión registrada y tiempo de simulación. Reflexión = evidencia posterior al encuentro; no establece qué se comprendió durante la atención. Las sugerencias no otorgan crédito ni guardan evaluación. Encuentro {encounter} · revisión {revision} · {model}. El registro de generación completo, las citas y los fundamentos están en el PDF completo.',
    'Encounter: {encounter}\nAttempt ID: {attempt}\nSource revision: {revision} | Schema: {schema} | Prompt version: {prompt}':
        'Encuentro: {encounter}\nIdentificador del intento: {attempt}\nRevisión de origen: {revision} | Esquema: {schema} | Versión del prompt: {prompt}',
    'Encounter: {encounter} | Generated: {when} | Model: {model}\nAnalysis: {schema} | Prompt: {prompt} | Renderer: {renderer}\nSource fingerprint: {fingerprint}\nThe source fingerprint binds this analysis to the frozen encounter and locked reflections. The full encounter record remains available separately.':
        'Encuentro: {encounter} | Generado: {when} | Modelo: {model}\nAnálisis: {schema} | Prompt: {prompt} | Renderizador: {renderer}\nHuella de origen: {fingerprint}\nLa huella de origen liga este análisis al encuentro congelado y a las reflexiones bloqueadas. El registro completo del encuentro queda disponible por separado.',
    "First 3 of {total} review points, in the analysis's original order. Read the remaining {rest} in the full analysis before finalizing.":
        'Los primeros 3 de {total} puntos de revisión, en el orden original del análisis. Lea los {rest} restantes en el análisis completo antes de finalizar.',
    'Flagged for review, carrying no deduction: {concern}':
        'Señalado para revisión, sin deducción: {concern}',
    'Recorded learner excerpt - {label}: {excerpt}':
        'Extracto registrado del residente - {label}: {excerpt}',
    'Suggested depth: {depth} | Suggested autonomy: {autonomy}':
        'Profundidad sugerida: {depth} | Autonomía sugerida: {autonomy}',
    'Technical record — {n} AI passage(s) withheld from the reading above, kept here with the reason:':
        'Registro técnico — {n} pasaje(s) de IA retenidos de la lectura anterior, conservados aquí con su motivo:',
    'before the encounter closed at {n:g} min':
        ' antes de que el encuentro cerrara a los {n:g} min',
    'reported at {n:g} min':
        'informado a los {n:g} min',
    'requested at decision {n}':
        'solicitado en la decisión {n}',
    'result at {n:g} min':
        'resultado a los {n:g} min',
    'sampled at {n:g} min':
        'muestra tomada a los {n:g} min',
    'your later reflection on D{n}':
        'su reflexión posterior sobre D{n}',
    '{event} - proposed by the AI and not yet confirmed or dismissed. It carries no penalty until you decide.':
        '{event} - propuesto por la IA y aún no confirmado ni descartado. No lleva penalización hasta que usted decida.',
    '{n} factual correction(s) applied to the AI text; the stored brief keeps the original wording.':
        '{n} corrección(es) factual(es) aplicada(s) al texto de IA; el informe guardado conserva la redacción original.',
    '{n} factual correction(s) were applied to the AI text at render time; the saved analysis keeps the original wording.':
        '{n} corrección(es) factual(es) aplicada(s) al texto de IA al renderizar; el análisis guardado conserva la redacción original.',
    '{n} factual correction(s) were applied to the AI text at render time; the stored brief keeps the original wording.':
        '{n} corrección(es) factual(es) aplicada(s) al texto de IA al renderizar; el informe guardado conserva la redacción original.',
    '{n} interpretation field(s) reached the analysis length limit and are marked where they stop.':
        '{n} campo(s) de interpretación alcanzaron el límite de longitud del análisis y están marcados donde se detienen.',
    '{n} question(s) asked.':
        '{n} pregunta(s) hecha(s).',
    '{n} recorded decisions':
        '{n} decisiones registradas',
    '{n} recorded decisions between {start:g} and {finish:g} min':
        '{n} decisiones registradas entre los {start:g} y los {finish:g} min',
    '{n} selected review priorities':
        '{n} prioridades de revisión seleccionadas',
    '· {section} — withheld for {reason}:':
        '· {section} — retenido por {reason}: ',
    'AI draft. Every suggestion in this brief stays provisional until you record your own judgment. Assistance and autonomy: {assistance}':
        'Borrador de IA. Toda sugerencia de este informe es provisional hasta que usted registre su propio juicio. Asistencia y autonomía: {assistance}',
    'Points are recorded observations; lines connect them and do not show continuous monitoring. Missing values interrupt the line, and each panel has its own vertical scale. The dashed marks are the minutes at which D1-D{last} were taken: they show when you acted, and a change after a mark does not establish that the action caused it.':
        'Los puntos son observaciones registradas; las líneas los unen y no representan monitorización continua. Los valores faltantes interrumpen la línea, y cada panel tiene su propia escala vertical. Las marcas punteadas son los minutos en que se tomaron D1-D{last}: muestran cuándo actuó, y un cambio posterior a una marca no establece que la acción lo haya causado.',
    'Recorded reassessment plan: {plan}':
        'Plan de reevaluación registrado: {plan}',
    'Selected analysis limit: {limit}':
        'Límite del análisis seleccionado: {limit}',
    'The AI reasoning, the clinical identifiers and the curriculum objective titles are written in English; the scores, the sections and the recorded judgements are the same in both languages.':
        'El razonamiento de la IA, los identificadores clínicos y los títulos de los objetivos del currículo están en inglés; los puntajes, las secciones y los juicios registrados son los mismos en ambos idiomas.',
    '<b>Recorded course:</b> {course}':
        '<b>Curso registrado:</b> {course}',
    '<link href="{url}" color="#FFFFFF"><b>Open this encounter → review and record your assessment</b></link>':
        '<link href="{url}" color="#FFFFFF"><b>Abrir este encuentro → revisar y registrar su evaluación</b></link>',
    'AI suggestion on record: {suggestion}. It is held for your reading because {reason}. No new rating was assigned and no recorded faculty judgment was changed.':
        'Sugerencia de IA registrada: {suggestion}. Queda retenida para su lectura porque {reason}. No se asignó ninguna calificación nueva ni se cambió ningún juicio docente registrado.',
    'Ask this rather than judge it: {caveat}.':
        'Pregunte esto en vez de juzgarlo: {caveat}.',
    'Available and not asked about: {topics}.':
        'Disponible y no preguntado: {topics}.',
    'Held because {reason}.':
        'Retenido porque {reason}.',
    'Pilot rubric {version}. Not ACGME Milestone levels, Canadian stages or EPA supervision levels.':
        'Rúbrica piloto {version}. No son niveles de Milestone de ACGME, etapas canadienses ni niveles de supervisión de APC.',
    'Scope limit: {limit}':
        'Límite de alcance: {limit}',
    # What each competency link contributes (DF-2, 2026-09-27). Labels of the
    # scope of the evidence, never scores.
    'Direct contribution:':
        'Contribución directa:',
    'Partial contribution:':
        'Contribución parcial:',
    'Not observed: {limit}':
        'No observado: {limit}',
    # Where an objective's observation opportunity comes from (DF-1,
    # observation_opportunities._NOTES), on the faculty's assessment form.
    'Observation opportunity: {note}':
        'Oportunidad de observación: {note}',
    'What the record might show, as guidance: {items}':
        'Lo que el registro podría mostrar, como orientación: {items}',
    'The encounter was generated to offer this objective.':
        'El encuentro se generó para ofrecer este objetivo.',
    'The case declares a real opportunity to observe this objective.':
        'El caso declara una oportunidad real de observar este objetivo.',
    'The case declares no opportunity to observe this objective.':
        'El caso declara que no hay oportunidad de observar este objetivo.',
    ('Not reviewed for this case. It stays observable under the rule that applied '
     'before observation opportunities were declared.'):
        ('Sin revisar para este caso. Sigue siendo observable con la regla que regía '
         'antes de que se declararan las oportunidades de observación.'),
    ('Not reviewed for this case. Under the rule that applied before, only the '
     'encounter generated for this objective offers it.'):
        ('Sin revisar para este caso. Con la regla que regía antes, sólo el encuentro '
         'generado para este objetivo lo ofrece.'),
    'This objective is not enabled.':
        'Este objetivo no está habilitado.',
    'This objective does not exist.':
        'Este objetivo no existe.',
    'The record cannot settle this: {reason}.':
        'El registro no puede resolver esto: {reason}.',
    # A document written in the language its encounter was played in (faculty,
    # 2026-09-26): the record's observations, references, study requests and
    # decision headings, which were assembled around their values in English.
    "HR":
        "FC",
    "SBP":
        "PAS",
    "DBP":
        "PAD",
    "RR":
        "FR",
    "CRT":
        "LLC",
    "Alertness":
        "Conciencia",
    "Extremities":
        "Extremidades",
    "Rhythm":
        "Ritmo",
    "Heart rate":
        "Frecuencia cardíaca",
    "not recorded":
        "no registrado",
    "available at {time}":
        "disponible a los {time}",
    ", sampled at {time}":
        ", muestra tomada a los {time}",
    " and ":
        " y ",
    "unchanged":
        "sin cambio",
    "Unchanged:":
        "Sin cambio:",
    "Changed:":
        "Cambió:",
    "{label} at {time}":
        "{label} a los {time}",
    "history":
        "historia",
    "study result":
        "resultado de examen",
    "presentation":
        "presentación",
    "procedure":
        "procedimiento",
    "clarification":
        "aclaración",
    "Based on: {refs}":
        "Basado en: {refs}",
    "{study} requested":
        "solicitud de {study}",
    "; +{n} more":
        "; +{n} más",
    "no result recorded":
        "sin resultado registrado",
    "{start} to {end}":
        "{start} a {end}",
    "DECISION {n} · {span} · {status}":
        "DECISIÓN {n} · {span} · {status}",
    "executed":
        "ejecutada",
    "not executed":
        "no ejecutada",
    "terminal locked":
        "cerrada al terminar el encuentro",
    "clarification required":
        "requiere aclaración",
    "information":
        "información",
    "Decision {n}":
        "Decisión {n}",
    "Reflection {n}":
        "Reflexión {n}",
    "Domain {n}":
        "Dominio {n}",
    # The convention notes that name this encounter's orders (model_conventions).
    "Converted on the chart's actual weight, the engine's stated convention while the weight type for each drug is undecided: {orders}.":
        "Convertido con el peso real de la ficha, la convención declarada del motor mientras el tipo de peso de cada fármaco está pendiente: {orders}.",
    "Rates per kilogram converted on the actual weight; the simulated effect follows the absolute mcg/min, calibrated at 70 kg: {orders}.":
        "Dosis por kilo convertidas con el peso real; el efecto simulado sigue los mcg/min absolutos, calibrados a 70 kg: {orders}.",
    "The block's duration was measured on the actual weight, the engine's convention, whatever weight the dose was written on: {orders}.":
        "La duración del bloqueo se midió con el peso real, la convención del motor, cualquiera sea el peso con que se escribió la dosis: {orders}.",
    # A document whose model prose was translated for it (prose_translation).
    "The AI reasoning was translated automatically from its English original, which remains the reference record; the clinical identifiers and the curriculum objective titles are written in English.":
        "El razonamiento de la IA se tradujo automáticamente de su original en inglés, que sigue siendo el registro de referencia; los identificadores clínicos y los títulos de los objetivos del currículo están en inglés.",
    # The Decision Review record (app._review_pdf, _review_markdown) and its downloads (Idioma 4a).
    " · composed by the app from the resident's own words, not stated as such":
        ' · compuesto por la aplicación a partir de las palabras del residente, no expresado así',
    'A learner-authored commitment for a similar future encounter.':
        'Un compromiso escrito por el residente para un encuentro similar en el futuro.',
    'A portable record of the clinical trajectory, learner reflection, expert comparison, and prospective adaptation plan.':
        'Un registro portable de la trayectoria clínica, la reflexión del residente, la comparación experta y el plan de adaptación prospectivo.',
    'ATTEMPT':
        'INTENTO',
    'CASE':
        'CASO',
    'CLOSED':
        'CIERRE',
    'STATUS':
        'ESTADO',
    'Across Decisions {first}–{last} · {times}':
        'Entre las decisiones {first}–{last} · {times}',
    'Action':
        'Acción',
    'Adaptation Plan':
        'Plan de adaptación',
    'Attempt:':
        'Intento:',
    'BP':
        'PA',
    'Carry-Forward Plan':
        'Plan traído del intento anterior',
    'Case:':
        'Caso:',
    'Complete':
        'Completa',
    'Draft':
        'Borrador',
    'Complete original encounter record · PDF, Markdown and JSON':
        'Registro original completo del encuentro · PDF, Markdown y JSON',
    'Complete review':
        'Revisión completa',
    'Decision Review':
        'Revisión de decisiones',
    'Descriptive and non-scoring. No reasoning is added unless the learner explicitly stated it.':
        'Descriptiva y sin puntaje. No se agrega ningún razonamiento que el residente no haya expresado explícitamente.',
    'Diagnostic result | {time}:':
        'Resultado de examen | {time}:',
    'Diagnostic result · {time}:':
        'Resultado de examen · {time}:',
    'Download JSON':
        'Descargar JSON',
    'Download Markdown':
        'Descargar Markdown',
    'Download PDF':
        'Descargar PDF',
    'Draft export available':
        'Borrador disponible para exportar',
    'Draft review - incomplete fields remain.':
        'Borrador de revisión: quedan campos incompletos.',
    'Educational simulation - reflective and non-scoring':
        'Simulación educativa - reflexiva y sin puntaje',
    'Encounter':
        'Encuentro',
    'Encounter closed:':
        'Cierre del encuentro:',
    'Expert Comparison':
        'Comparación experta',
    'Expert comparison has not been revealed.':
        'La comparación experta todavía no se ha revelado.',
    'Expert framing':
        'Encuadre experto',
    'How has your working model changed?':
        '¿Cómo cambió tu modelo de trabajo?',
    'Key cues':
        'Claves principales',
    'Management Reasoning Decision Review':
        'Revisión de decisiones de Management Reasoning',
    'Management Reasoning<br/>Decision Review':
        'Management Reasoning<br/>Revisión de decisiones',
    'Management Trace is a time-resolved record of how a learner translates patient state into management priorities and actions, anticipates their effects, observes the resulting patient response, and adapts subsequent management.':
        'La Management Trace es un registro ordenado en el tiempo de cómo un residente traduce el estado del paciente en prioridades y acciones de manejo, anticipa sus efectos, observa la respuesta del paciente y adapta el manejo siguiente.',
    'Management priority':
        'Prioridad de manejo',
    'Management reasoning':
        'Razonamiento de manejo',
    'Mental status':
        'Estado mental',
    'Work of breathing':
        'Trabajo respiratorio',
    'No executed action recorded':
        'No se registró una acción ejecutada',
    'No executed management decisions were recorded.':
        'No se registraron decisiones de manejo ejecutadas.',
    'No material observable change recorded.':
        'No se registró un cambio observable relevante.',
    'No reflection prompt was generated.':
        'No se generó ninguna pregunta de reflexión.',
    'Not answered':
        'Sin respuesta',
    'Not explicitly stated':
        'No expresado explícitamente',
    'Not recorded':
        'No registrado',
    'Not specified':
        'No especificado',
    'Observed response | {time}':
        'Respuesta observada | {time}',
    'Observed response · {time}':
        'Respuesta observada · {time}',
    'One defensible action':
        'Una acción defendible',
    'One defensible expert reasoning model for comparison. It is non-scoring, is not an answer key, and requires faculty validation.':
        'Un modelo de razonamiento experto defendible, para comparar. No da puntaje, no es una pauta de respuestas y requiere validación docente.',
    'Original learner input':
        'Texto original del residente',
    'PATIENT STATE':
        'ESTADO DEL PACIENTE',
    'Page {page}':
        'Página {page}',
    'Patient state':
        'Estado del paciente',
    'Preservation goal':
        'Objetivo de preservación',
    'Problem':
        'Problema',
    'Prospective Adaptation Plan':
        'Plan de adaptación prospectivo',
    'Prospective commitment for a similar future encounter.':
        'Compromiso prospectivo para un encuentro similar en el futuro.',
    'Prospective learning intention brought into this repeat attempt.':
        'Intención de aprendizaje prospectiva traída a este nuevo intento.',
    'Reassessment':
        'Reevaluación',
    'Reassessment target':
        'Objetivo de reevaluación',
    'Reassessment targets':
        'Objetivos de reevaluación',
    'Reflective, non-scoring clinical management review':
        'Revisión reflexiva del manejo clínico, sin puntaje',
    'Retrospective learner reflection. These responses do not alter the Management Trace above.':
        'Reflexión retrospectiva del residente. Estas respuestas no modifican la Management Trace anterior.',
    'Retrospective learner reflection. These responses do not alter the Management Trace.':
        'Reflexión retrospectiva del residente. Estas respuestas no modifican la Management Trace.',
    'Review complete and ready to export.':
        'Revisión completa y lista para exportar.',
    'Review status:':
        'Estado de la revisión:',
    'Simulator:':
        'Simulador:',
    'Some reflection prompts or expert models were written for this case in English and are shown as written.':
        'Algunas preguntas de reflexión o modelos expertos de este caso se escribieron en inglés y se muestran tal como están.',
    'The frozen trace and current autosaved responses are exportable at any stage.':
        'La traza congelada y las respuestas guardadas automáticamente se pueden exportar en cualquier etapa.',
    'This report supports facilitated reflection and deliberate practice. It does not provide a score or replace clinical supervision.':
        'Este informe apoya la reflexión guiada y la práctica deliberada. No entrega un puntaje ni reemplaza la supervisión clínica.',
    'This review is reflective and non-scoring. The expert model is one defensible approach, not an answer key.':
        'Esta revisión es reflexiva y sin puntaje. El modelo experto es un enfoque defendible, no una pauta de respuestas.',
    'This trace is descriptive and non-scoring. It does not add reasoning that the learner did not explicitly state.':
        'Esta traza es descriptiva y sin puntaje. No agrega razonamiento que el residente no haya expresado explícitamente.',
    'Trade-off to manage':
        'Compromiso que hay que manejar',
    'What alternative action would you take?':
        '¿Qué acción alternativa tomarías?',
    'What finding or threshold should influence your next priority?':
        '¿Qué hallazgo o umbral debería influir en tu siguiente prioridad?',
    'What response would you expect, and what would you reassess?':
        '¿Qué respuesta esperarías y qué reevaluarías?',
    'What will you change or preserve next time?':
        '¿Qué cambiarás o mantendrás la próxima vez?',
    'Where did your reasoning align with this model?':
        '¿En qué coincidió tu razonamiento con este modelo?',
    'advice to the patient':
        'indicación al paciente',
    'received before your care, as reported; not given here':
        'recibido antes de tu atención, según lo informado; no se administró aquí',
    'conditional plan; not executed now':
        'plan condicional; no se ejecutó ahora',
    'disposition plan; not carried out now':
        'plan de destino; no se realizó ahora',
    'repeat instruction; not executed now':
        'instrucción de repetición; no se ejecutó ahora',
    'indicated; administration and effect not modelled':
        'indicado; administración y efecto no modelados',
    'blood product ordered; physiologic effect not modelled':
        'hemoderivado indicado; efecto fisiológico no modelado',
    'massive transfusion protocol activated; the activation gives no blood product by itself':
        'protocolo de transfusión masiva activado; la activación no administra hemoderivados por sí sola',
    'massive transfusion protocol stood down; no unit already given is taken back':
        'protocolo de transfusión masiva desactivado; ninguna unidad ya administrada se revierte',
    'prescription for home; not a dose given here':
        'receta para el domicilio; no es una dosis administrada aquí',
    'recognized; not yet executable':
        'reconocido; todavía no ejecutable',
    '{time} | Decision {number}':
        '{time} | Decisión {number}',
    "Reasoning clarification:":
        "Aclaración del razonamiento:",
    "Guided reasoning completion:":
        "Razonamiento completado con guía:",
    "Comparison point":
        "Punto de comparación",
    "Review prompt":
        "Pregunta de revisión",
    '{time} · Decision {number}':
        '{time} · Decisión {number}',
    'Review your management model':
        'Revisa tu modelo de manejo',
    'What response did you expect, what did you observe, and how would those observations influence your next priority?':
        '¿Qué respuesta esperabas, qué observaste y cómo influirían esas observaciones en tu siguiente prioridad?',
    'Reasoning not explicitly stated':
        'Razonamiento no expresado explícitamente',
    'No management reasoning was explicitly stated. What problem representation, priority, and expected effect were guiding this action?':
        'No se expresó explícitamente un razonamiento de manejo. ¿Qué representación del problema, qué prioridad y qué efecto esperado guiaban esta acción?',
    'Reasoning across decisions':
        'Razonamiento a lo largo de las decisiones',
    'You made several management decisions without explicitly stating the reasoning guiding them. Looking back across this sequence, what problem representation and management priorities drove your actions, and when did your working model change?':
        'Tomaste varias decisiones de manejo sin expresar explícitamente el razonamiento que las guiaba. Mirando esta secuencia en retrospectiva, ¿qué representación del problema y qué prioridades de manejo guiaron tus acciones, y cuándo cambió tu modelo de trabajo?',
    # The review screens after an encounter (app.render_decision_review, Idioma 4b).
    'First record your own retrospective reasoning. The expert model remains hidden until your reflection is complete and locked; comparison is reflective and non-scoring.':
        'Primero registra tu propio razonamiento retrospectivo. El modelo experto permanece oculto hasta que tu reflexión esté completa y bloqueada; la comparación es reflexiva y sin puntaje.',
    '{done}/{total} fields autosaved':
        '{done}/{total} campos guardados automáticamente',
    '{done}/{total} decisions':
        '{done}/{total} decisiones',
    '{done}/{total} plan fields':
        '{done}/{total} campos del plan',
    'Autosave is active when you leave a field or move to another step.':
        'El guardado automático se activa al salir de un campo o pasar a otro paso.',
    '{done}/{total} comparisons':
        '{done}/{total} comparaciones',
    '1 · Decision Review':
        '1 · Revisión de decisiones',
    '2 · Expert Comparison':
        '2 · Comparación experta',
    '3 · Adaptation Plan':
        '3 · Plan de adaptación',
    '4 · Final Summary':
        '4 · Resumen final',
    'No reflection prompt was generated. Continue to the Adaptation Plan.':
        'No se generó ninguna pregunta de reflexión. Continúa al Plan de adaptación.',
    'Your original reflection is locked because the expert model has been revealed.':
        'Tu reflexión original está bloqueada porque ya se reveló el modelo experto.',
    'Review point {number} of {total}':
        'Punto de revisión {number} de {total}',
    'Previous decision':
        'Decisión anterior',
    'Next decision':
        'Decisión siguiente',
    'Complete all four fields for every selected decision. Revealing the model locks these responses so the comparison cannot rewrite your initial reflection.':
        'Completa los cuatro campos de cada decisión seleccionada. Revelar el modelo bloquea estas respuestas, para que la comparación no pueda reescribir tu reflexión inicial.',
    'Lock Decision Review & Reveal Expert Comparison':
        'Bloquear la revisión y revelar la comparación experta',
    'Compare your locked reflection with one defensible expert reasoning model. This is a faculty-validation draft, not an answer key and not a score.':
        'Compara tu reflexión bloqueada con un modelo de razonamiento experto defendible. Es un borrador para validación docente, no una pauta de respuestas ni un puntaje.',
    'Other review points':
        'Otros puntos de revisión',
    '{done}/{total} fields':
        '{done}/{total} campos',
    'Reveal comparison':
        'Revelar la comparación',
    'No faculty-validation expert model is available for these review points.':
        'No hay un modelo experto para validación docente en estos puntos de revisión.',
    'Continue to Adaptation Plan':
        'Continuar al Plan de adaptación',
    'Comparison point {number} of {total}':
        'Punto de comparación {number} de {total}',
    'Previous comparison':
        'Comparación anterior',
    'Next comparison':
        'Comparación siguiente',
    '{count} fields were drafted from your locked reflection. Use the comparison insights to define your next management priority; every field remains editable.':
        '{count} campos se redactaron a partir de tu reflexión bloqueada. Usa lo que aprendiste de la comparación para definir tu siguiente prioridad de manejo; todos los campos siguen siendo editables.',
    'Decisions':
        'Decisiones',
    'Comparisons':
        'Comparaciones',
    'Plan fields':
        'Campos del plan',
    'Status':
        'Estado',
    'Start a new assigned encounter with your Adaptation Plan. The next clinical trajectory and review begin empty.':
        'Inicia un nuevo encuentro asignado con tu Plan de adaptación. La siguiente trayectoria clínica y su revisión comienzan vacías.',
    'Start a clean attempt of the same encounter. Only the prospective Adaptation Plan is carried forward; the clinical trajectory, Management Trace, self-review, and comparison restart empty.':
        'Inicia un intento limpio del mismo encuentro. Sólo se lleva el Plan de adaptación prospectivo; la trayectoria clínica, la Management Trace, la autorrevisión y la comparación comienzan vacías.',
    'Next Encounter with This Adaptation Plan':
        'Siguiente encuentro con este Plan de adaptación',
    'Repeat Encounter with This Adaptation Plan':
        'Repetir el encuentro con este Plan de adaptación',
    'Continue to Expert Comparison':
        'Continuar a la comparación experta',
    'No response recorded yet.':
        'Todavía no hay respuesta registrada.',
    'Review this decision':
        'Revisar esta decisión',
    'Your locked reflection':
        'Tu reflexión bloqueada',
    'Expert reasoning model':
        'Modelo de razonamiento experto',
    'Your comparison':
        'Tu comparación',
    'Other comparison points':
        'Otros puntos de comparación',
    'Back to Expert Comparison':
        'Volver a la comparación experta',
    'Continue to Final Summary':
        'Continuar al Resumen final',
    'Final Summary':
        'Resumen final',
    'Decision Review, Expert Comparison, and Adaptation Plan are complete and ready to export.':
        'La revisión de decisiones, la comparación experta y el Plan de adaptación están completos y listos para exportar.',
    '{count} field(s) remain incomplete. The current draft can still be exported.':
        'Quedan {count} campo(s) incompletos. El borrador actual igual se puede exportar.',
    'Decision synthesis':
        'Síntesis de las decisiones',
    'Comparison synthesis':
        'Síntesis de la comparación',
    'View Locked Review':
        'Ver la revisión bloqueada',
    'Edit Comparison':
        'Editar la comparación',
    'Edit Adaptation Plan':
        'Editar el Plan de adaptación',
    'Download complete record':
        'Descargar el registro completo',
    'Adapt & Repeat':
        'Adaptar y repetir',
    'Framing':
        'Encuadre',
    'Expert model available · faculty-validation draft':
        'Modelo experto disponible · borrador para validación docente',
    'Compare this decision':
        'Comparar esta decisión',
    'Show incomplete fields':
        'Mostrar los campos incompletos',
    'Saved response preview:':
        'Vista previa de la respuesta guardada:',
    ' · drafted from your review':
        ' · redactado a partir de tu revisión',
    # The resident's portal and the Management Trace screen (Idioma 4b).
    'A copy of your own record from a pilot simulator. It is not a certificate, a transcript, or evidence that a workplace EPA was achieved. The rubric is a pilot instrument and its scores are not ACGME Milestone levels, Canadian stages or EPA supervision levels.':
        'Una copia de tu propio registro en un simulador piloto. No es un certificado, un expediente académico ni evidencia de que se haya logrado una APC en el lugar de trabajo. La rúbrica es un instrumento piloto y sus puntajes no son niveles de los Milestones de ACGME, etapas canadienses ni niveles de supervisión de APC.',
    'A photograph of your face':
        'Una fotografía de tu cara',
    'Accepted {date} · version {version}':
        'Aceptado el {date} · versión {version}',
    "Choosing 'Not now' changes nothing else: you can begin encounters immediately, and you can add a photograph later from My progress, or never.":
        'Elegir «Ahora no» no cambia nada más: puedes comenzar encuentros de inmediato y agregar una fotografía más tarde desde Mi progreso, o nunca.',
    'Clinical encounter':
        'Encuentro clínico',
    'Continue to my encounters':
        'Continuar a mis encuentros',
    'Current initials:':
        'Iniciales actuales:',
    'Delete my photograph and initials':
        'Borrar mi fotografía y mis iniciales',
    'Download your Management Trace (PDF)':
        'Descargar tu Management Trace (PDF)',
    'Download your complete record (JSON)':
        'Descargar tu registro completo (JSON)',
    'Download your rubric assessment (PDF)':
        'Descargar tu evaluación con rúbrica (PDF)',
    'Encounters in this programme are reviewed at a distance. A face beside your initials and your training year helps a faculty member keep one encounter apart from another. It appears in one place: the centre of your profile chart. No other resident can see it.':
        'Los encuentros de este programa se revisan a distancia. Una cara junto a tus iniciales y tu año de formación ayuda a un docente a distinguir un encuentro de otro. Aparece en un solo lugar: el centro de tu gráfico de perfil. Ningún otro residente puede verla.',
    'Everything saved under your account: your encounters, your own reflections and plans, and every rubric assessment a faculty member has confirmed. It is a copy of your record, not a certificate.':
        'Todo lo guardado en tu cuenta: tus encuentros, tus propias reflexiones y planes, y cada evaluación con rúbrica que un docente haya confirmado. Es una copia de tu registro, no un certificado.',
    'I have read this and agree':
        'Lo leí y estoy de acuerdo',
    'Next encounter: {when} · {challenge}':
        'Encuentro siguiente: {when} · {challenge}',
    'No AI reading of this encounter was saved, so the Management Trace cannot be rebuilt. The encounter record itself is intact.':
        'No se guardó una lectura de IA de este encuentro, así que la Management Trace no se puede reconstruir. El registro del encuentro está intacto.',
    'No completed encounter is saved yet. Your first one will appear here with its Management Trace.':
        'Todavía no hay encuentros completados guardados. El primero aparecerá aquí con su Management Trace.',
    'No confirmed rubric assessment yet.':
        'Todavía no hay una evaluación con rúbrica confirmada.',
    'Nothing yet. Each encounter ends by asking what you would carry into the next one, and those answers collect here.':
        'Nada todavía. Cada encuentro termina preguntando qué llevarías al siguiente, y esas respuestas se reúnen aquí.',
    'One step, once. Everything else about your account is already ready.':
        'Un paso, una sola vez. Todo lo demás de tu cuenta ya está listo.',
    'Read the agreement':
        'Leer el acuerdo',
    'Set up your account':
        'Configura tu cuenta',
    'Shown in one place: the centre of your profile chart, and on the assessment documents that carry it. You and faculty of this programme can see it. No other resident can see your photograph, your chart or anything else of yours.':
        'Se muestra en un solo lugar: el centro de tu gráfico de perfil, y en los documentos de evaluación que lo incluyen. La ven tú y los docentes de este programa. Ningún otro residente puede ver tu fotografía, tu gráfico ni nada tuyo.',
    'Thank you. One last optional step, and you are ready to begin.':
        'Gracias. Un último paso opcional y estarás listo para comenzar.',
    'The agreement you accepted':
        'El acuerdo que aceptaste',
    'The file is re-encoded as a small square image before it is stored. Nothing of the original is kept, including where and when it was taken.':
        'El archivo se vuelve a codificar como una imagen cuadrada pequeña antes de guardarlo. No se conserva nada del original, ni dónde ni cuándo se tomó.',
    'This is your most recent encounter; the next one is still ahead.':
        'Este es tu encuentro más reciente; el siguiente todavía está por venir.',
    'What you said you would do differently':
        'Lo que dijiste que harías distinto',
    'Written after each encounter, in your own words, and set beside the encounter that followed it. Nothing here is scored.':
        'Escrito después de cada encuentro, con tus propias palabras, y puesto junto al encuentro que vino después. Nada de esto tiene puntaje.',
    'You can also do this later, or not at all.':
        'También puedes hacerlo más tarde, o no hacerlo.',
    'Your complete record':
        'Tu registro completo',
    'Your completed encounters':
        'Tus encuentros completados',
    'Your initials':
        'Tus iniciales',
    'Your own record. A rubric assessment appears here once a faculty member has reviewed and completed it; until then it is still theirs.':
        'Tu propio registro. Una evaluación con rúbrica aparece aquí cuando un docente la revisa y la completa; hasta entonces sigue siendo suya.',
    'Your photograph and initials':
        'Tu fotografía y tus iniciales',
    '{count} encounter(s) · {assessed} with a confirmed assessment.':
        '{count} encuentro(s) · {assessed} con una evaluación confirmada.',
    'Not now':
        'Ahora no',
    'none stored':
        'ninguna guardada',
    'A working model was not explicitly recorded.':
        'No se registró explícitamente un modelo de trabajo.',
    'AI analysis is not configured for this application. You can still review and download your original encounter record.':
        'El análisis de IA no está configurado en esta aplicación. Igual puedes revisar y descargar el registro original de tu encuentro.',
    'AI interpretation of your recorded encounter · your original decisions and locked reflection are preserved.':
        'Interpretación de IA de tu encuentro registrado · tus decisiones originales y tu reflexión bloqueada se conservan.',
    'Blood pressure · mmHg':
        'Presión arterial · mmHg',
    'Connecting your decisions, expectations and observed patient responses...':
        'Relacionando tus decisiones, expectativas y las respuestas observadas del paciente...',
    'Decision {number}':
        'Decisión {number}',
    'Download Management Trace PDF':
        'Descargar el PDF de la Management Trace',
    'Encounter information':
        'Información del encuentro',
    'Executed actions':
        'Acciones ejecutadas',
    'Expectation and observed response':
        'Expectativa y respuesta observada',
    'Heart rate · /min':
        'Frecuencia cardíaca · /min',
    'How your management evolved':
        'Cómo evolucionó tu manejo',
    'Later reflection on {decision}':
        'Reflexión posterior sobre {decision}',
    'No explicit expectation was recorded.':
        'No se registró una expectativa explícita.',
    'Order as entered':
        'Orden tal como se escribió',
    'Oxygen saturation · %':
        'Saturación de oxígeno · %',
    "Partial analysis: {count} passage(s) were withheld because they broke a rule of this report (a number in the prose, or a citation outside what that decision may cite). They are listed in the PDF's technical record. Your complete encounter record is unaffected.":
        'Análisis parcial: se retuvieron {count} pasaje(s) porque rompían una regla de este informe (un número en la prosa, o una cita fuera de lo que esa decisión puede citar). Están en el registro técnico del PDF. El registro completo de tu encuentro no se ve afectado.',
    'Patterns to retain':
        'Patrones que conservar',
    'Questions for your next encounter':
        'Preguntas para tu próximo encuentro',
    'Recorded order':
        'Orden registrada',
    'Recorded order and patient response':
        'Orden registrada y respuesta del paciente',
    'Retry Management Trace analysis':
        'Reintentar el análisis de la Management Trace',
    'The AI reasoning is shown in English; the Spanish PDF of your Management Trace translates it.':
        'El razonamiento de la IA se muestra en inglés; el PDF en español de tu Management Trace lo trae traducido.',
    'Values recorded at decision and response times. Lines connect observations; they do not represent continuous measurements.':
        'Valores registrados en los momentos de decisión y de respuesta. Las líneas unen observaciones; no representan mediciones continuas.',
    'What you expected':
        'Lo que esperabas',
    'Your Management Trace':
        'Tu Management Trace',
    'Your analysis was not available. The complete encounter record remains available below.':
        'Tu análisis no estuvo disponible. El registro completo del encuentro sigue disponible más abajo.',
    'Your later reflection':
        'Tu reflexión posterior',
    'Your recorded reasoning':
        'Tu razonamiento registrado',
    'a recorded decision':
        'una decisión registrada',
    'Evidence:':
        'Evidencia:',
    'Priority:':
        'Prioridad:',
    'Observation':
        'Observación',
    'Before':
        'Antes',
    'After':
        'Después',
    'Systolic BP':
        'PA sistólica',
    'Presentation':
        'Presentación',
    'Patient history':
        'Anamnesis',
    'Examination':
        'Examen físico',
    'Diagnostic result':
        'Resultado de examen',
    'Clinical update':
        'Actualización clínica',
    'Procedure':
        'Procedimiento',
    'Clarification':
        'Aclaración',
    'Prototype':
        'Registro',
    'Study not performed':
        'Examen no realizado',
    # The room's decision-by-decision record (app.render_management_trace).
    'No executed management decisions were recorded in this encounter.':
        'No se registraron decisiones de manejo ejecutadas en este encuentro.',
    'Clinical response':
        'Respuesta clínica',
    'New diagnostic information':
        'Nueva información diagnóstica',
    # The completed encounter's page in the room.
    'Completed encounter review':
        'Revisión del encuentro completado',
    'This saved review is read-only. Start a new encounter to apply your Adaptation Plan.':
        'Esta revisión guardada es de sólo lectura. Inicia un nuevo encuentro para aplicar tu Plan de adaptación.',
    'Your Adaptation Plan':
        'Tu Plan de adaptación',
    'Your original orders, stated reasoning and recorded responses remain unchanged.':
        'Tus órdenes originales, el razonamiento que expresaste y las respuestas registradas se mantienen sin cambios.',
    'Complete your independent reflection to receive an analyzed Management Trace with your clinical trajectory and key decisions.':
        'Completa tu reflexión independiente para recibir una Management Trace analizada con tu trayectoria clínica y tus decisiones clave.',
    'Original decision-by-decision record':
        'Registro original, decisión por decisión',
    # The faculty portals, the rubric, progress, the image bank, accounts and the curriculum (Idioma 4c).
    '- declared by the':
        '- declarado por el',
    '- nobody has declared it yet':
        '- nadie lo ha declarado aún',
    '. Help described:':
        '. Ayuda descrita:',
    '. No new rating was assigned and no recorded judgment was changed.':
        '. No se asignó ninguna calificación nueva ni se cambió ningún juicio registrado.',
    'A new declaration is added to the history; nothing earlier is overwritten, and no assessment already confirmed changes.':
        'Se agrega una nueva declaración al historial; no se sobrescribe nada anterior y ninguna evaluación ya confirmada cambia.',
    'AI draft loaded. Edit every field as needed and confirm your assessment before saving. An unanswered field is not an unsatisfactory judgment.':
        'Borrador de IA cargado. Edita cada campo según sea necesario y confirma tu evaluación antes de guardar. Un campo sin responder no es un juicio insatisfactorio.',
    'AI faculty assessment brief':
        'Informe de evaluación docente de IA',
    'AI generation is unavailable until OPENAI_API_KEY is configured in the private deployment secrets. Saved reports remain available.':
        'La generación con IA no está disponible hasta que se configure OPENAI_API_KEY en los secretos privados del despliegue. Los informes guardados siguen disponibles.',
    'AI suggestion':
        'Sugerencia de IA',
    'An unreported context is a valid state: the brief is generated either way, and an autonomy the record cannot establish is left for your confirmation.':
        'Un contexto no informado es un estado válido: el informe se genera de todos modos, y una autonomía que el registro no permite establecer queda para tu confirmación.',
    'Analyzing the completed encounter and its recorded evidence...':
        'Analizando el encuentro completado y su evidencia registrada...',
    'Autonomy the declared context did not allow the AI to propose was left for your confirmation:':
        'La autonomía que el contexto declarado no permitió proponer a la IA quedó para tu confirmación:',
    'Choose what is known about the help received.':
        'Elige lo que se sabe sobre la ayuda recibida.',
    'Complete or correct the assistance context':
        'Completar o corregir el contexto de asistencia',
    "Confirmed. The resident's profile now includes this encounter.":
        'Confirmado. El perfil del residente ahora incluye este encuentro.',
    'Decisions the help affected (optional)':
        'Decisiones en que influyó la ayuda (opcional)',
    'Declaration saved and added to the history.':
        'Declaración guardada y agregada al historial.',
    'Discard loaded AI draft':
        'Descartar el borrador de IA cargado',
    'Download 2-page faculty brief (PDF)':
        'Descargar informe docente de 2 páginas (PDF)',
    'Download full faculty analysis (PDF)':
        'Descargar análisis docente completo (PDF)',
    'Download rubric assessment (PDF)':
        'Descargar evaluación por rúbrica (PDF)',
    'Faculty analysis saved. Review it here or download the PDF.':
        'Análisis docente guardado. Revísalo aquí o descarga el PDF.',
    'Faculty document. It is not released to the resident until you have reviewed and completed it.':
        'Documento docente. No se entrega al residente hasta que lo hayas revisado y completado.',
    'Faculty judgment needed':
        'Se requiere el juicio docente',
    'Generate AI faculty brief':
        'Generar informe docente de IA',
    'Generate a brief to review the reasoning, key decisions, evidence by objective, and suggested feedback.':
        'Genera un informe para revisar el razonamiento, las decisiones clave, la evidencia por objetivo y la retroalimentación sugerida.',
    'Generate a new AI faculty brief':
        'Generar un nuevo informe docente de IA',
    'Guided - structured help directed the reasoning':
        'Guiada - una ayuda estructurada dirigió el razonamiento',
    'Help received during the encounter':
        'Ayuda recibida durante el encuentro',
    'Independent - faculty has verified no additional help':
        'Independiente - el docente verificó que no hubo ayuda adicional',
    'Insufficient evidence - faculty judgment needed':
        'Evidencia insuficiente - se requiere el juicio docente',
    'Limits of this analysis':
        'Límites de este análisis',
    'Load AI suggestion into editable form':
        'Cargar la sugerencia de IA en un formulario editable',
    'Not known / not documented':
        'No se sabe / no está documentado',
    'Points to review':
        'Puntos para revisar',
    'Private decision support for faculty. Review suggestions against the recorded evidence before making an assessment.':
        'Apoyo privado a la decisión para docentes. Contrasta las sugerencias con la evidencia registrada antes de hacer una evaluación.',
    'Prompted - additional prompts were needed':
        'Con orientación - se necesitó orientación adicional',
    'Read the analysis and debriefing questions':
        'Lee el análisis y las preguntas de debriefing',
    'Reference unavailable':
        'Referencia no disponible',
    'Reflection and adaptation':
        'Reflexión y adaptación',
    'Save declaration':
        'Guardar declaración',
    'Select an objective below to load its suggestion as an editable draft. Only Record objective assessment saves your final judgment.':
        'Selecciona un objetivo más abajo para cargar su sugerencia como borrador editable. Solo Registrar evaluación del objetivo guarda tu juicio final.',
    'Show the patient image record':
        'Mostrar el registro de imágenes del paciente',
    'Start with the 2-page brief, then review an objective below, edit its draft and record your judgment. The full analysis remains available for verification.':
        'Comienza con el informe de 2 páginas, luego revisa un objetivo más abajo, edita su borrador y registra tu juicio. El análisis completo sigue disponible para verificación.',
    'Suggested needs improvement':
        'Se sugiere que requiere mejorar',
    'The assistance context was declared again after this brief was written. The brief is kept exactly as written; generate a new one to use the current declaration, and both will remain on record.':
        'El contexto de asistencia se volvió a declarar después de redactar este informe. El informe se conserva exactamente como se redactó; genera uno nuevo para usar la declaración actual, y ambos quedarán registrados.',
    'The full PDF could not be prepared. The saved analysis and assessment form remain available here.':
        'No se pudo preparar el PDF completo. El análisis guardado y el formulario de evaluación siguen disponibles aquí.',
    'The rubric document could not be prepared. The assessment above is unchanged and remains available.':
        'No se pudo preparar el documento de la rúbrica. La evaluación anterior no cambia y sigue disponible.',
    'This report could not be fitted into the concise PDF. Open the full analysis below; you can still review and record assessments.':
        'Este informe no cupo en el PDF conciso. Abre el análisis completo más abajo; igual puedes revisar y registrar evaluaciones.',
    'What help, if any (optional)':
        'Qué ayuda, si la hubo (opcional)',
    'Why you are completing or correcting it (optional)':
        'Por qué lo completas o corriges (opcional)',
    'Written under the faculty-reported context of its time:':
        'Redactado bajo el contexto informado por el docente en ese momento:',
    'Written under:':
        'Redactado bajo:',
    'time not recorded':
        'hora no registrada',
    '\n\nThese marks change nothing by themselves; the decision stays yours.':
        '\n\nEstas marcas no cambian nada por sí solas; la decisión sigue siendo tuya.',
    '(not averaged)':
        '(no promediado)',
    'A declared exclusion is established by the record':
        'El registro establece una exclusión declarada',
    'A partial assessment keeps its events and their penalty but has no total comparable with a complete episode.':
        'Una evaluación parcial conserva sus eventos y su penalización, pero no tiene un total comparable con un episodio completo.',
    "A pilot instrument. Its scores are not ACGME Milestone levels, Canadian stages or EPA supervision levels, and they do not assess a specialist's competence. You confirm or change every value; the totals are computed from what you record.":
        'Un instrumento piloto. Sus puntajes no son niveles de Milestone de ACGME, etapas canadienses ni niveles de supervisión de APC, y no evalúan la competencia de un especialista. Tú confirmas o cambias cada valor; los totales se calculan a partir de lo que registras.',
    'AI generation is unavailable until OPENAI_API_KEY is configured. You can still score the rubric yourself.':
        'La generación con IA no está disponible hasta que se configure OPENAI_API_KEY. Igual puedes puntuar la rúbrica tú mismo.',
    'Acceptable alternatives:':
        'Alternativas aceptables:',
    'Confirm assessment':
        'Confirmar evaluación',
    'Confirmed - applies the penalty':
        'Confirmado - aplica la penalización',
    'Critical events defined for this case':
        'Eventos críticos definidos para este caso',
    'What the simulator cannot show or treat in this case':
        'Lo que el simulador no puede mostrar ni tratar en este caso',
    'Never count these against the resident: what the simulator cannot show is not evidence, and a measure written for it is not an omission.':
        'Nunca las cuente contra el residente: lo que el simulador no puede mostrar no es evidencia, y una medida escrita para ello no es una omisión.',
    'Critical omission':
        'Omisión crítica',
    'Dangerous action':
        'Acción peligrosa',
    'Dismissed - no penalty':
        'Descartado - sin penalización',
    'Does not count when:':
        'No cuenta cuando:',
    'Drawn as a gap rather than at the centre, because it is not a zero:':
        'Se dibuja como un vacío y no en el centro, porque no es un cero:',
    'Each is defined before the encounter. A confirmed event costs 3 points and stays visible however high the total is. Anything else that concerns you is recorded for review and carries no deduction.':
        'Cada uno se define antes del encuentro. Un evento confirmado cuesta 3 puntos y sigue visible por alto que sea el total. Cualquier otra cosa que te preocupe se registra para revisión y no descuenta puntos.',
    'Every condition the record can settle is met':
        'Se cumple cada condición que el registro puede resolver',
    'Generate a new AI proposal':
        'Generar una nueva propuesta de IA',
    'Generate an AI proposal':
        'Generar una propuesta de IA',
    'Latest encounter':
        'Último encuentro',
    'Management reasoning profile** (pilot rubric':
        'Perfil de razonamiento de manejo** (rúbrica piloto',
    'Management reasoning rubric - pilot 1.0':
        'Rúbrica de razonamiento de manejo - piloto 1.0',
    'No AI proposal has been generated for this encounter revision.':
        'No se ha generado ninguna propuesta de IA para esta revisión del encuentro.',
    'No encounter has a rubric assessment a faculty member has confirmed yet. An encounter nobody has assessed is absent from this profile, not a zero.':
        'Ningún encuentro tiene aún una evaluación por rúbrica confirmada por un docente. Un encuentro que nadie ha evaluado está ausente de este perfil, no es un cero.',
    'No rubric analysis model is configured.':
        'No hay ningún modelo de análisis de rúbrica configurado.',
    'Not assessable':
        'No evaluable',
    'Not decided yet':
        'Aún sin decidir',
    'Note (optional)':
        'Nota (opcional)',
    'Requesting one bounded proposal...':
        'Solicitando una propuesta acotada...',
    'The AI proposes this event occurred. Confirm or dismiss it.':
        'La IA propone que este evento ocurrió. Confírmalo o descártalo.',
    'The AI proposes this event, but the record contradicts it. Confirming it requires your written reason.':
        'La IA propone este evento, pero el registro lo contradice. Confirmarlo requiere que escribas tu motivo.',
    'The record contradicts this event':
        'El registro contradice este evento',
    'The record is compatible; part of the trigger needs your reading':
        'El registro es compatible; parte del disparador requiere tu lectura',
    'Why (the AI did not propose this one)':
        'Por qué (la IA no propuso este)',
    'Why is it not assessable? (a zero is a demonstrated failure; this is not one)':
        '¿Por qué no es evaluable? (un cero es una falla demostrada; esto no lo es)',
    'Why you confirm it although the record contradicts it':
        'Por qué lo confirmas aunque el registro lo contradiga',
    'Your decision':
        'Tu decisión',
    'date not recorded':
        'fecha no registrada',
    'never asked about':
        'nunca se preguntó',
    'not assessable in this encounter.':
        'no evaluable en este encuentro.',
    'sound and anticipatory':
        'sólido y anticipatorio',
    'without a version':
        'sin versión',
    '\n\nCould not be determined: the record does not let you judge it. It is not a negative result and not independence.':
        '\n\nNo se pudo determinar: el registro no permite juzgarla. No es un resultado negativo ni es independencia.',
    ': an assessment is already recorded for this encounter.':
        ': ya hay una evaluación registrada para este encuentro.',
    "A satisfactory observation whose autonomy could not be determined is counted and shown apart. Where an objective requires a level of autonomy, it does not meet that level: only observations at the required level count toward that objective's target.":
        'Una observación satisfactoria cuya autonomía no se pudo determinar se cuenta y se muestra aparte. Cuando un objetivo exige un nivel de autonomía, esa observación no cumple ese nivel: solo las observaciones en el nivel exigido cuentan para la meta de ese objetivo.',
    'Assess observed objectives':
        'Evaluar objetivos observados',
    'Assessed encounters':
        'Encuentros evaluados',
    'Assessment and feedback saved without increasing the satisfactory count.':
        'Evaluación y retroalimentación guardadas sin aumentar el conteo de observaciones satisfactorias.',
    'Assessment to void':
        'Evaluación que se anulará',
    'Assessment voided. Its history has been retained and the count updated.':
        'Evaluación anulada. Se conservó su historial y se actualizó el conteo.',
    'At confirmation:':
        'Al confirmar:',
    'Autonomy not determined':
        'Autonomía no determinada',
    'Before recording, confirm your review of the AI draft.':
        'Antes de registrar, confirma tu revisión del borrador de IA.',
    'Changes to assessments, targets, and faculty decisions are retained for review.':
        'Los cambios en evaluaciones, metas y decisiones docentes se conservan para revisión.',
    'Choose your assessment after reviewing the evidence':
        'Elige tu evaluación después de revisar la evidencia',
    'Competency evidence to review':
        'Evidencia de competencia para revisar',
    'Complete the encounter and reflection before recording an objective assessment.':
        'Completa el encuentro y la reflexión antes de registrar una evaluación de objetivo.',
    'Confirm simulated-component achievement':
        'Confirmar el logro del componente simulado',
    'Correct a recorded assessment':
        'Corregir una evaluación registrada',
    'Could not be determined':
        'No se pudo determinar',
    'Depth and autonomy are local observation descriptors, not ACGME milestone levels or residency years. Autonomy is asked for only to confirm this objective; a draft can keep it pending.':
        'La profundidad y la autonomía son descriptores locales de observación, no niveles de Milestone de ACGME ni años de residencia. La autonomía se pide solo para confirmar este objetivo; un borrador puede dejarla pendiente.',
    'Draft saved. It counts for nothing until you record the assessment.':
        'Borrador guardado. No cuenta para nada hasta que registres la evaluación.',
    'Evidence supporting your judgment':
        'Evidencia que respalda tu juicio',
    'Explain the judgment using the selected evidence, including any limits or areas for improvement.':
        'Explica el juicio usando la evidencia seleccionada, incluidos los límites o aspectos por mejorar.',
    'Faculty assessment decision':
        'Decisión de evaluación docente',
    'Faculty confirmation and reopening':
        'Confirmación docente y reapertura',
    'Faculty confirmation is recorded. Continued observations remain available. Review new evidence to maintain confirmation or reopen the objective; both decisions retain its history.':
        'La confirmación docente está registrada. Las observaciones continuas siguen disponibles. Revisa la nueva evidencia para mantener la confirmación o reabrir el objetivo; ambas decisiones conservan su historial.',
    'Faculty confirmation saved for the simulated component.':
        'Confirmación docente guardada para el componente simulado.',
    'Faculty rationale and feedback':
        'Fundamento y retroalimentación docente',
    'Faculty-reviewed evidence from simulated management. This record does not certify completion of a workplace EPA.':
        'Evidencia revisada por docentes, proveniente de manejo simulado. Este registro no certifica que se haya completado una APC en el lugar de trabajo.',
    'From synthetic test runs':
        'De ejecuciones de prueba sintéticas',
    'I reviewed the AI draft and confirmed the assessment fields':
        'Revisé el borrador de IA y confirmé los campos de la evaluación',
    'Latest faculty decision ·':
        'Última decisión docente ·',
    'Maintain confirmation after reviewing the continued evidence':
        'Mantener la confirmación después de revisar la evidencia posterior',
    'No progress changes have been recorded.':
        'No se han registrado cambios en el progreso.',
    'No resident accounts are available yet.':
        'Aún no hay cuentas de residentes disponibles.',
    'Not determined: requires your confirmation':
        'No determinada: requiere tu confirmación',
    'Not enabled: current encounters are not established as offering enough opportunities to observe this objective':
        'No habilitado: no se ha establecido que los encuentros actuales ofrezcan oportunidades suficientes '
        'para observar este objetivo',
    'Objective for faculty decision':
        'Objetivo para decisión docente',
    'Objective observed in this encounter':
        'Objetivo observado en este encuentro',
    'Objective progress':
        'Progreso por objetivo',
    'Objective reopened. Previous observations and the count have been retained.':
        'Objetivo reabierto. Se conservaron las observaciones anteriores y el conteo.',
    'Objective target':
        'Meta del objetivo',
    'Observation continues after the target and after faculty confirmation. New strengths and concerns remain in the record; they never automatically award or revoke achievement. Faculty confirmation concerns the simulated component and does not certify a workplace EPA.':
        'La observación continúa después de la meta y después de la confirmación docente. Las nuevas fortalezas y preocupaciones quedan en el registro; nunca otorgan ni revocan el logro automáticamente. La confirmación docente se refiere al componente simulado y no certifica una APC en el lugar de trabajo.',
    'Observation history ·':
        'Historial de observaciones ·',
    'Observed autonomy':
        'Autonomía observada',
    'Observed clinical context':
        'Contexto clínico observado',
    'Observed depth':
        'Profundidad observada',
    'Only assess what the recorded encounter demonstrates. Unobserved actions and skills outside this scope are not credited.':
        'Evalúa solo lo que demuestra el encuentro registrado. Las acciones no observadas y las destrezas fuera de este alcance no se acreditan.',
    'Program observation targets':
        'Metas de observación del programa',
    'Program target saved and added to the audit history.':
        'Meta del programa guardada y agregada al historial de auditoría.',
    'Progress audit history':
        'Historial de auditoría del progreso',
    'Read the recorded evidence':
        'Lee la evidencia registrada',
    'Reason for faculty decision':
        'Motivo de la decisión docente',
    'Reason for target change':
        'Motivo del cambio de meta',
    'Reason for voiding assessment':
        'Motivo para anular la evaluación',
    'Record follow-up decision':
        'Registrar decisión de seguimiento',
    'Record objective assessment':
        'Registrar evaluación del objetivo',
    'Recorded evidence':
        'Evidencia registrada',
    'Reopen objective':
        'Reabrir objetivo',
    'Required satisfactory observations':
        'Observaciones satisfactorias requeridas',
    'Resident progress':
        'Progreso del residente',
    'Review each demonstrated objective separately. There is no automatic credit from a completed case, a treatment keyword, or a favorable patient outcome.':
        'Revisa cada objetivo demostrado por separado. No hay crédito automático por un caso completado, una palabra clave de tratamiento ni un resultado favorable del paciente.',
    'Review later concerns':
        'Revisar preocupaciones posteriores',
    'Sandbox and self-assessment encounters do not contribute to resident progress.':
        'Los encuentros de sandbox y de autoevaluación no contribuyen al progreso del residente.',
    'Satisfactory observation saved. You can review another objective from this encounter.':
        'Observación satisfactoria guardada. Puedes revisar otro objetivo de este encuentro.',
    'Satisfactory observations':
        'Observaciones satisfactorias',
    'Satisfactory observations:':
        'Observaciones satisfactorias:',
    'Save program target':
        'Guardar meta del programa',
    'Still needed:':
        'Falta:',
    'Synthetic test run':
        'Ejecución de prueba sintética',
    'Targets are review thresholds. Changing them preserves every observation and the recorded faculty decision; counts may exceed targets.':
        'Las metas son umbrales de revisión. Cambiarlas conserva cada observación y la decisión docente registrada; los conteos pueden superar las metas.',
    'The numeric target alone does not establish achievement. Review consistency, depth, autonomy, and variation of context before confirming the simulated component.':
        'La meta numérica por sí sola no establece el logro. Revisa la consistencia, la profundidad, la autonomía y la variación de contexto antes de confirmar el componente simulado.',
    'The numeric target has not been reached. Confirmation becomes available after the target is reached.':
        'No se ha alcanzado la meta numérica. La confirmación queda disponible una vez que se alcance la meta.',
    'There are no additional eligible objectives to assess for this encounter.':
        'No hay otros objetivos elegibles que evaluar en este encuentro.',
    'These are configurable program targets. One completed encounter may contribute to several objectives. Each objective can receive at most one active observation per encounter. Only faculty-reviewed satisfactory observations increase the counter; depth and autonomy describe that observation without multiplying it.':
        'Estas son metas configurables del programa. Un encuentro completado puede contribuir a varios objetivos. Cada objetivo puede recibir como máximo una observación activa por encuentro. Solo las observaciones satisfactorias revisadas por un docente aumentan el contador; la profundidad y la autonomía describen esa observación sin multiplicarla.',
    'These configurable targets were supplied by the program owner. They have not been independently verified as official EPA observation requirements. A target applies across depth levels; it is not repeated for each level.':
        'Estas metas configurables las proporcionó el responsable del programa. No se han verificado de forma independiente como requisitos oficiales de observación de EPA. Una meta se aplica a todos los niveles de profundidad; no se repite para cada nivel.',
    'They do not meet the required level.':
        'No cumplen el nivel exigido.',
    'This completed encounter has no eligible recorded decisions or complete reflection to assess.':
        'Este encuentro completado no tiene decisiones registradas elegibles ni una reflexión completa que evaluar.',
    'This encounter already has an assessment for that objective; no duplicate was added.':
        'Este encuentro ya tiene una evaluación para ese objetivo; no se agregó un duplicado.',
    'This observation was voided and contributes no credit.':
        'Esta observación fue anulada y no aporta crédito.',
    'Part of this observation could not be read; its judgement is shown as saved.':
        'Parte de esta observación no se pudo leer; su juicio se muestra como se guardó.',
    'To record this objective, complete:':
        'Para registrar este objetivo, completa:',
    'Void an assessment only to correct its record. The original judgment and the reason remain in the audit history. A voided satisfactory observation no longer contributes to the count.':
        'Anula una evaluación solo para corregir su registro. El juicio original y el motivo quedan en el historial de auditoría. Una observación satisfactoria anulada deja de contribuir al conteo.',
    'Void assessment':
        'Anular evaluación',
    'Component this encounter can show: {component}':
        'Componente que este encuentro puede mostrar: {component}',
    'Outside this encounter: {outside}':
        'Fuera de este encuentro: {outside}',
    'The resident reads this reason on their progress page, beside the original judgment and the notes. Write it for them to read.':
        'La persona residente lee este motivo en su página de progreso, junto al juicio original y las notas. Escríbelo para que lo lea.',
    'This draft does not replace confirmed revision {v0}: the resident, the profile and the radar keep showing that revision until you confirm another.':
        'Este borrador no reemplaza la revisión confirmada {v0}: la persona residente, el perfil y el radar siguen mostrando esa revisión hasta que confirmes otra.',
    'You can save everything else as a draft; nothing is lost.':
        'Puedes guardar todo lo demás como borrador; no se pierde nada.',
    'later observation(s) need improvement. Review the evidence and decide whether the existing confirmation remains appropriate.':
        'observación(es) posterior(es) requieren mejorar. Revisa la evidencia y decide si la confirmación existente sigue siendo adecuada.',
    'observations since confirmation':
        'observaciones desde la confirmación',
    "of them from synthetic test runs, not a person's performance.":
        'de ellas provienen de ejecuciones de prueba sintéticas, no del desempeño de una persona.',
    'of them with an autonomy that could not be determined.':
        'de ellas con una autonomía que no se pudo determinar.',
    "satisfactory observation(s) come from synthetic test runs: an automated agent on a test account. They exercise the simulator and show nothing about a person's performance.":
        'observación(es) satisfactoria(s) provienen de ejecuciones de prueba sintéticas: un agente automatizado en una cuenta de prueba. Ejercitan el simulador y no muestran nada sobre el desempeño de una persona.',
    'satisfactory observations.':
        'observaciones satisfactorias.',
    '· Faculty feedback':
        '· Retroalimentación docente',
    '\nIn use: approved in the visual and clinical reviews over the automated screen':
        '\nEn uso: aprobada en las revisiones visual y clínica, por sobre el cribado automático',
    '\nNot shown, on a reading of the photograph (not a review):':
        '\nNo mostrado, según una lectura de la fotografía (no una revisión):',
    '\nScreen found:':
        '\nEl cribado encontró:',
    'Accepted, with limitations':
        'Aceptada, con limitaciones',
    'Being prepared':
        'En preparación',
    'Clinical review':
        'Revisión clínica',
    'Decision (for a review)':
        'Decisión (para una revisión)',
    'Each change in what the encounter room showed. Without a photograph the room showed its neutral view, with the monitor and the examination current; a finding the photograph could not show was stated beside it.':
        'Cada cambio en lo que mostró la sala del encuentro. Sin fotografía, la sala mostró su vista neutra, con el monitor y el examen actualizados; un hallazgo que la fotografía no podía mostrar se indicó a su lado.',
    'No usable photograph of this person.':
        'No hay una fotografía utilizable de esta persona.',
    'None (failed)':
        'Ninguna (falló)',
    'Not discernible':
        'No discernible',
    'Not screened yet':
        'Aún sin cribado',
    'Patient image bank (faculty)':
        'Banco de imágenes de pacientes (docentes)',
    'Recorded with your account.':
        'Registrado con tu cuenta.',
    'Show rejected and excluded images too':
        'Mostrar también las imágenes rechazadas y excluidas',
    'Synthetic people and the photographs the encounter room shows. The automated screen is a check, not an approval: the visual and clinical reviews below are recorded with the account that records them. Nothing here is a real patient.':
        'Personas sintéticas y las fotografías que muestra la sala del encuentro. El cribado automático es una verificación, no una aprobación: las revisiones visual y clínica de más abajo se registran con la cuenta que las registra. Nada de esto corresponde a un paciente real.',
    'The bank is empty.':
        'El banco está vacío.',
    'Visual review':
        'Revisión visual',
    'What you looked at and why':
        'Qué revisaste y por qué',
    'breathing effort not discernible':
        'esfuerzo respiratorio no discernible',
    'degree of distress not shown':
        'grado de angustia no mostrado',
    'level of consciousness not shown':
        'nivel de conciencia no mostrado',
    'mild pallor not discernible':
        'palidez leve no discernible',
    'mild sweat not discernible':
        'sudoración leve no discernible',
    'no respiratory support':
        'sin soporte respiratorio',
    'skin colour not shown':
        'color de piel no mostrado',
    'sweating not shown':
        'sudoración no mostrada',
    'unknown identity':
        'identidad desconocida',
    'Access is temporarily closed. The account mode is not configured correctly.':
        'El acceso está cerrado temporalmente. El modo de cuentas no está configurado correctamente.',
    'Account access is temporarily unavailable. Ask the administrator to configure persistent account storage.':
        'El acceso a las cuentas no está disponible temporalmente. Pide al administrador que configure el almacenamiento persistente de cuentas.',
    'Account access is temporarily unavailable. Please contact the application administrator.':
        'El acceso a las cuentas no está disponible temporalmente. Contacta al administrador de la aplicación.',
    'Account access is temporarily unavailable. Please try again later.':
        'El acceso a las cuentas no está disponible temporalmente. Inténtalo de nuevo más tarde.',
    'Account access is temporarily unavailable. The administrator account configuration is incomplete.':
        'El acceso a las cuentas no está disponible temporalmente. La configuración de la cuenta de administrador está incompleta.',
    'Account access requires persistent database storage. Local test storage is not enabled for this deployment.':
        'El acceso a las cuentas requiere almacenamiento persistente en base de datos. El almacenamiento local de prueba no está habilitado en este despliegue.',
    'Account active':
        'Cuenta activa',
    'Account administration':
        'Administración de cuentas',
    'Account storage is temporarily unavailable.':
        'El almacenamiento de cuentas no está disponible temporalmente.',
    'Account updated. The user must sign in again.':
        'Cuenta actualizada. El usuario debe volver a iniciar sesión.',
    'Administrator access is required to manage accounts.':
        'Se requiere acceso de administrador para administrar cuentas.',
    'At least 12 characters. Signing in again will be required everywhere else you are signed in.':
        'Al menos 12 caracteres. Deberás volver a iniciar sesión en todos los demás lugares donde tengas la sesión iniciada.',
    'Change password':
        'Cambiar contraseña',
    'Change your password':
        'Cambia tu contraseña',
    "Changing access invalidates this user's existing sessions.":
        'Cambiar el acceso invalida las sesiones existentes de este usuario.',
    'Choose a password':
        'Elige una contraseña',
    'Choose a password with at least 12 characters.':
        'Elige una contraseña de al menos 12 caracteres.',
    'Choose a username':
        'Elige un nombre de usuario',
    'Confirm password':
        'Confirma la contraseña',
    'Copy this invitation and share it privately:':
        'Copia esta invitación y compártela en privado:',
    'Create account':
        'Crear cuenta',
    'Create invitation':
        'Crear invitación',
    'Current password':
        'Contraseña actual',
    'Hide invitation':
        'Ocultar invitación',
    'Individual accounts are not enabled for this deployment.':
        'Las cuentas individuales no están habilitadas en este despliegue.',
    'Invitation code':
        'Código de invitación',
    'Invitations define access privileges. Send each invitation privately to its intended user.':
        'Las invitaciones definen los privilegios de acceso. Envía cada invitación en privado a su destinatario.',
    'Manage an account':
        'Administrar una cuenta',
    'Password changed. Other sessions were signed out.':
        'Contraseña cambiada. Se cerraron las demás sesiones.',
    'Repeat the new password':
        'Repite la nueva contraseña',
    'Resident year':
        'Año de residencia',
    # 2026-12-27: la introducción de la portada, para quien entra por primera vez y no conoce el proyecto.
    '**What this is.** A simulated patient whose physiology responds to what you decide. You manage the encounter in your own words: you say what you think is going on, what you are going to do and why, what you expect to happen, and what you will check. The patient then evolves, and you reassess.':
        '**Qué es esto.** Un paciente simulado cuya fisiología responde a lo que decides. Manejas el encuentro con tus propias palabras: dices qué crees que está pasando, qué vas a hacer y por qué, qué esperas que ocurra y qué vas a revisar. El paciente evoluciona y tú reevalúas.',
    '**How it differs from a diagnostic simulator.** The point is not to name the diagnosis or reach a good outcome. It is to make your *management reasoning* visible: the priorities you set, the consequences you anticipate, the difference between what you expected and what you observed, and whether you keep, change or abandon your plan. Your encounter is recorded as a traceable Management Trace, decision by decision.':
        '**En qué se diferencia de un simulador de diagnóstico.** No se trata de acertar el diagnóstico ni de llegar a un buen desenlace. Se trata de hacer visible tu *razonamiento de manejo*: las prioridades que fijas, las consecuencias que anticipas, la diferencia entre lo que esperabas y lo que observaste, y si mantienes, cambias o abandonas tu plan. Tu encuentro queda registrado como un Management Trace trazable, decisión por decisión.',
    'The Management Trace is a record of your reasoning, not an automatic competency score. The simulator never assigns a grade; a faculty member reviews the evidence. All patients are synthetic.':
        'El Management Trace es un registro de tu razonamiento, no un puntaje automático de competencia. El simulador nunca califica; una persona docente revisa la evidencia. Todos los pacientes son sintéticos.',
    'Continue your review': 'Continuar tu revisión',

    'Sign in to continue your training. New accounts require an invitation.':
        'Inicia sesión para continuar tu formación. Las cuentas nuevas requieren una invitación.',
    'The passwords do not match.':
        'Las contraseñas no coinciden.',
    'The two new passwords do not match.':
        'Las dos contraseñas nuevas no coinciden.',
    'Training year':
        'Año de formación',
    'Unable to create an invitation. Check your administrator access.':
        'No se pudo crear la invitación. Revisa tu acceso de administrador.',
    'Unable to create this account. Check that your username is available and your invitation is valid.':
        'No se pudo crear esta cuenta. Verifica que tu nombre de usuario esté disponible y que tu invitación sea válida.',
    'Unable to sign in. Check your credentials or try again later.':
        'No se pudo iniciar sesión. Revisa tus credenciales o inténtalo de nuevo más tarde.',
    'Unable to update this account. At least one active administrator must remain.':
        'No se pudo actualizar esta cuenta. Debe quedar al menos un administrador activo.',
    'Use a unique password with at least 12 characters. Your invitation determines your role and training year.':
        'Usa una contraseña única de al menos 12 caracteres. Tu invitación determina tu rol y tu año de formación.',
    'Your session has ended. Please sign in again.':
        'Tu sesión terminó. Vuelve a iniciar sesión.',
    'opening the account store failed at administrator bootstrap: %s: %s':
        'la apertura del almacén de cuentas falló al inicializar el administrador: %s: %s',
    'opening the account store failed at connection: %s: %s':
        'la apertura del almacén de cuentas falló en la conexión: %s: %s',
    'A pilot instrument. These are not ACGME Milestone levels, Canadian stages or EPA supervision levels, and they neither feed nor replace the objective record above. Only assessments a faculty member has confirmed appear here.':
        'Un instrumento piloto. No son niveles de Milestone de ACGME, etapas canadienses ni niveles de supervisión de APC, y no alimentan ni reemplazan el registro de objetivos de más arriba. Aquí solo aparecen las evaluaciones que un docente ha confirmado.',
    "Administrators may choose any resident's next case. A faculty member may choose only the cases of the residents authorized here. Each authorization keeps its reason, and a revoked one stays in the history.":
        'Los administradores pueden elegir el próximo caso de cualquier residente. Un docente solo puede elegir los casos de los residentes autorizados aquí. Cada autorización conserva su motivo, y una revocada queda en el historial.',
    'As usual: the application chooses':
        'Como de costumbre: la aplicación elige',
    'Authorizing needs at least one faculty account and one resident account.':
        'Para autorizar se necesita al menos una cuenta docente y una cuenta de residente.',
    'Awaiting your review':
        'Esperando tu revisión',
    'Begin Encounter':
        'Comenzar encuentro',
    'Case preparation diagnostics':
        'Diagnósticos de preparación del caso',
    'Case to open (faculty review)':
        'Caso para abrir (revisión docente)',
    'Changes requested':
        'Cambios solicitados',
    'Clinical and cognitive catalog':
        'Catálogo clínico y cognitivo',
    'Clinical encounters':
        'Encuentros clínicos',
    'Clinical review of the hypoglycemia catalogue (faculty)':
        'Revisión clínica del catálogo de hipoglicemia (docentes)',
    'Cognitive focus':
        'Foco cognitivo',
    'Cognitive focus:':
        'Foco cognitivo:',
    'Compatible and tested are computed by the code (docs/CATALOGO_HIPOGLICEMIA.md). A clinical review is yours alone: it is recorded with your account and refers to this version of the configuration; a clinically relevant change later asks for a new one.':
        'Compatible y probado los calcula el código (docs/CATALOGO_HIPOGLICEMIA.md). La revisión clínica es solo tuya: se registra con tu cuenta y se refiere a esta versión de la configuración; un cambio clínicamente relevante posterior pide una nueva.',
    'Complete encounter record and export':
        'Registro completo del encuentro y exportación',
    "Direct a resident's next encounter":
        'Dirigir el próximo encuentro de un residente',
    "Discard this tab's unsaved changes and reopen dashboard":
        'Descartar los cambios no guardados de esta pestaña y volver a abrir el panel',
    'Download case preparation diagnostic':
        'Descargar diagnóstico de preparación del caso',
    'Download faculty record':
        'Descargar registro docente',
    'Download report':
        'Descargar informe',
    'Download your complete record':
        'Descarga tu registro completo',
    'Encounter record':
        'Registro del encuentro',
    # `TD-507`, 2026-12-27: la palabra del rol bajo el nombre de usuario. `Resident` ya tenía su español y
    # `Faculty` y `Admin` no, así que una residente leía «Residente» y una docente leía «Faculty» en la misma
    # barra. Lo vio una captura del portal en español, no una prueba: la guarda de idioma exime las cadenas
    # de una sola palabra, y una palabra de rol es exactamente eso.
    'Faculty':
        'Docente',
    # `TD-508`, 2026-12-27: los controles de DESARROLLO que sólo ve el personal. No son parte del encuentro
    # --lo dice la UX del 2026-10-02, §10-- pero se dibujan sobre la sala, y en una sala por lo demás entera en
    # español quedaban en inglés. Se traducen; lo que hacen no cambia, y siguen siendo del personal.
    'Image issue details':
        'Detalles del problema de imagen',
    'Developer: Management Trace':
        'Desarrollo · Management Trace',
    'Developer: last structured interpretation':
        'Desarrollo · última interpretación estructurada',
    'Structured longitudinal decision-response log for faculty inspection.':
        'Registro longitudinal y estructurado de decisión y respuesta, para inspección docente.',
    'Admin':
        'Administración',
    'Faculty member':
        'Docente',
    # `TD-507`: el aviso de qué interpreta el idioma, que sólo ven las cuentas docentes.
    'Local language interpretation is active.':
        'La interpretación de idioma es local.',
    'AI language interpretation is active.':
        'La interpretación de idioma la hace la IA.',
    'Faculty sandbox':
        'Sandbox docente',
    'Last reviewer':
        'Último revisor',
    'Learning focus':
        'Foco de aprendizaje',
    'The Spanish translation of the AI reasoning is out of date: its English original changed since it was translated. The changed passages are shown in English until it is asked for again.':
        'La traducción al español del razonamiento de la IA está desactualizada: su original en inglés cambió desde que se tradujo. Los pasajes que cambiaron se muestran en inglés hasta que se vuelva a pedir.',
    'Part of the AI reasoning has no stored Spanish translation yet and is shown in its English original.':
        'Parte del razonamiento de la IA todavía no tiene una traducción al español guardada y se muestra en su original en inglés.',
    'The AI reasoning has no stored Spanish translation yet and is shown in its English original.':
        'El razonamiento de la IA todavía no tiene una traducción al español guardada y se muestra en su original en inglés.',
    'Translate the AI reasoning into Spanish':
        'Traducir al español el razonamiento de la IA',
    'Your learning focus for this encounter is shared after a faculty member reviews it.':
        'El foco de aprendizaje de este encuentro se comparte cuando un docente lo haya revisado.',
    'Learning focus for this encounter':
        'Foco de aprendizaje de este encuentro',
    'Load saved generation failures':
        'Cargar las fallas de generación guardadas',
    'Manage the patient, explain your reasoning, and reassess as the encounter evolves. Your learning focus will be discussed after the encounter.':
        'Maneja al paciente, explica tu razonamiento y reevalúa a medida que evoluciona el encuentro. Tu foco de aprendizaje se discutirá después del encuentro.',
    'Management challenge':
        'Desafío de manejo',
    'Management reasoning rubric profile':
        'Perfil de la rúbrica de razonamiento de manejo',
    'Mechanism · access · severity':
        'Mecanismo · acceso · gravedad',
    'New AI-authored clinical case':
        'Nuevo caso clínico escrito por IA',
    'No resident account exists yet.':
        'Aún no existe ninguna cuenta de residente.',
    'No resident has been assigned to you for choosing cases. An administrator can authorize it.':
        'No se te ha asignado ningún residente para elegirle casos. Un administrador puede autorizarlo.',
    'No saved generation failures.':
        'No hay fallas de generación guardadas.',
    'Not assessed automatically':
        'No se evalúa automáticamente',
    'Opened for clinical review in the sandbox: no generation, no picture, and never offered to residents.':
        'Abierto para revisión clínica en el sandbox: sin generación, sin imagen y nunca ofrecido a los residentes.',
    'Previous completed reviews':
        'Revisiones completadas anteriores',
    'Record clinical review':
        'Registrar revisión clínica',
    'Resident activity and recorded evidence':
        'Actividad del residente y evidencia registrada',
    'Resident to authorize for':
        'Residente para el que se autoriza',
    'Resume encounter':
        'Retomar encuentro',
    'Review outdated':
        'Revisión desactualizada',
    'Review recorded.':
        'Revisión registrada.',
    'Reviewed (approved)':
        'Revisado (aprobado)',
    'Revoked by an administrator from the dashboard.':
        'Revocada por un administrador desde el panel.',
    'Save directive':
        'Guardar directiva',
    "Saved. The resident's next encounter will use this case.":
        'Guardado. El próximo encuentro del residente usará este caso.',
    'Show the history of directives':
        'Mostrar el historial de directivas',
    'Single-program pilot. These are activity records and evidence prompts for faculty review, not competency scores.':
        'Piloto de un solo programa. Estos son registros de actividad y orientaciones sobre la evidencia para la revisión docente, no puntajes de competencia.',
    'Support report:':
        'Informe de soporte:',
    'The linked encounter is not available to this account. Select an available encounter below.':
        'El encuentro enlazado no está disponible para esta cuenta. Selecciona un encuentro disponible más abajo.',
    "The resident's next launch uses this case instead of the curriculum's choice, once. Who chose it and why stay in this history, for faculty; the resident is not told that the case was chosen, which one it is, or why. Without a directive the curriculum decides, exactly as before.":
        'El próximo inicio del residente usa este caso en lugar de la elección del currículo, una sola vez. Quién lo eligió y por qué quedan en este historial, para los docentes; al residente no se le informa que el caso fue elegido, cuál es ni por qué. Sin una directiva, decide el currículo, exactamente como antes.',
    'The support report could not be saved. The failure remains in this session.':
        'No se pudo guardar el informe de soporte. La falla sigue en esta sesión.',
    "These are formative teaching opportunities. The catalog does not diagnose a learner's cognitive bias or establish competence.":
        'Estas son oportunidades de enseñanza formativa. El catálogo no diagnostica el sesgo cognitivo de un estudiante ni establece competencia.',
    'This local curriculum mapping supports formative faculty review. Completing a case does not establish competence.':
        'Esta correspondencia local con el currículo apoya la revisión docente formativa. Completar un caso no establece competencia.',
    'What you reviewed and why':
        'Qué revisaste y por qué',
    "Who may choose a resident's cases":
        'Quién puede elegir los casos de un residente',
    'Why this case':
        'Por qué este caso',
    'Why this faculty member':
        'Por qué este docente',
    "You may enter your reasoning and orders in English or Spanish. The patient's information and the feedback are shown in the language set in the sidebar.":
        'Puedes ingresar tu razonamiento y tus indicaciones en inglés o en español. La información del paciente y la retroalimentación se muestran en el idioma seleccionado en la barra lateral.',
    'Your current work remains in this browser session. Resolve the save problem before continuing. If another tab changed this attempt, reopen it from your dashboard.':
        'Tu trabajo actual sigue en esta sesión del navegador. Resuelve el problema de guardado antes de continuar. Si otra pestaña cambió este intento, vuelve a abrirlo desde tu panel.',
    'Your encounter and reflection are saved to your account. Faculty in this pilot program can review them.':
        'Tu encuentro y tu reflexión se guardan en tu cuenta. Los docentes de este programa piloto pueden revisarlos.',
    'Your next clinical encounter':
        'Tu próximo encuentro clínico',
    'challenge objective(s)':
        'objetivo(s) de desafío',
    'nothing pending':
        'nada pendiente',
    '. It is held for your reading because ':
        '. Queda retenido para tu lectura porque ',
    'AI suggestion on record: ':
        'Sugerencia de IA registrada: ',
    'Autonomy the declared context did not allow the AI to propose was left for your confirmation: ':
        'La autonomía que el contexto declarado no permitió proponer a la IA quedó para tu confirmación: ',
    'Written under the faculty-reported context of its time: ':
        'Redactado bajo el contexto informado por el docente en ese momento: ',
    'Written under: ':
        'Redactado bajo: ',
    ' not assessable in this encounter.':
        ' no evaluable en este encuentro.',
    'Acceptable alternatives: ':
        'Alternativas aceptables: ',
    'Does not count when: ':
        'No cuenta cuando: ',
    'Drawn as a gap rather than at the centre, because it is not a zero: ':
        'Se dibuja como un vacío y no en el centro, porque no es un cero: ',
    ' You can save everything else as a draft; nothing is lost.':
        ' Puedes guardar todo lo demás como borrador; no se pierde nada.',
    ' later observation(s) need improvement. Review the evidence and decide whether the existing confirmation remains appropriate.':
        ' observación(es) posterior(es) requieren mejorar. Revisa la evidencia y decide si la confirmación existente sigue siendo adecuada.',
    " of them from synthetic test runs, not a person's performance.":
        ' de ellas provienen de ejecuciones de prueba sintéticas, no del desempeño de una persona.',
    ' of them with an autonomy that could not be determined.':
        ' de ellas con una autonomía que no se pudo determinar.',
    " satisfactory observation(s) come from synthetic test runs: an automated agent on a test account. They exercise the simulator and show nothing about a person's performance.":
        ' observación(es) satisfactoria(s) provienen de ejecuciones de prueba sintéticas: un agente automatizado en una cuenta de prueba. Ejercitan el simulador y no muestran nada sobre el desempeño de una persona.',
    ' satisfactory observations.':
        ' observaciones satisfactorias.',
    ' · Faculty feedback':
        ' · Retroalimentación docente',
    'At confirmation: ':
        'Al confirmar: ',
    'Latest faculty decision · ':
        'Última decisión docente · ',
    'Observation history · ':
        'Historial de observaciones · ',
    'Satisfactory observations: ':
        'Observaciones satisfactorias: ',
    'Cognitive focus: ':
        'Foco cognitivo: ',
    'Download report ':
        'Descargar informe ',
    'Support report: ':
        'Informe de soporte: ',
    'AI draft: ':
        'Borrador de IA: ',
    'the brief on record does not cover this objective. Assess it yourself.':
        'el informe registrado no cubre este objetivo. Evalúalo tú.',
    'Declaration history ({v0})':
        'Historial de declaraciones ({v0})',
    'Discuss: ':
        'Para conversar: ',
    'Generated ':
        'Generado ',
    '   {v0}: proposed {v1} → {v2} — {v3}':
        '   {v0}: propuesto {v1} → {v2} — {v3}',
    '**Check before deciding: the proposal and the record disagree.**\n\n':
        '**Revisa antes de decidir: la propuesta y el registro no coinciden.**\n\n',
    '**Domain {v0} · {v1}**':
        '**Dominio {v0} · {v1}**',
    '**Domain {v0} · {v1}** — {v2}':
        '**Dominio {v0} · {v1}** — {v2}',
    '**Management reasoning profile** (pilot rubric ':
        '**Perfil de razonamiento de manejo** (rúbrica piloto ',
    'AI proposal {v0} · model {v1} · prompt {v2} · generated {v3}':
        'Propuesta de IA {v0} · modelo {v1} · prompt {v2} · generada {v3}',
    'AI proposes **{v0}**. {v1}':
        'La IA propone **{v0}**. {v1}',
    'Against it: {v0}':
        'En contra: {v0}',
    'At minute {v0}: “{v1}”':
        'Al minuto {v0}: «{v1}»',
    'Available on asking — {v0} ({v1}): {v2}. The patient answers for the whole encounter, so this was available either way; not asking is part of the omission, not an excuse for it.':
        'Disponible al preguntar — {v0} ({v1}): {v2}. El paciente responde durante todo el encuentro, así que esto estaba disponible de todos modos; no preguntar es parte de la omisión, no una excusa para ella.',
    'Descriptors for domain {v0}':
        'Descriptores del dominio {v0}',
    'Domain {v0} · {v1}':
        'Dominio {v0} · {v1}',
    'Encounters included: {v0} (confirmed, rubric {v1}).':
        'Encuentros incluidos: {v0} (confirmados, rúbrica {v1}).',
    'For the next level: {v0}':
        'Para el siguiente nivel: {v0}',
    'Individual results ({v0})':
        'Resultados individuales ({v0})',
    'Lowest mean: domain {v0} · {v1}. This is where the shape is pulled in, not a judgement about the resident.':
        'Media más baja: dominio {v0} · {v1}. Es donde la figura se contrae, no un juicio sobre el residente.',
    'Mean adjusted total {v0}/{v1} over {v2} encounter(s) where all five domains were assessable. Partial assessments keep their events but have no comparable total.':
        'Total ajustado medio {v0}/{v1} en {v2} encuentro(s) en que los cinco dominios fueron evaluables. Las evaluaciones parciales conservan sus eventos pero no tienen un total comparable.',
    'No rubric coverage is declared for {v0}. Scores remain available; no critical event is defined for this case.':
        'No hay cobertura de rúbrica declarada para {v0}. Los puntajes siguen disponibles; no hay eventos críticos definidos para este caso.',
    'Record: {v0}':
        'Registro: {v0}',
    'Revision history ({v0})':
        'Historial de revisiones ({v0})',
    'Revision {v0} · {v1} · {v2} · {v3}':
        'Revisión {v0} · {v1} · {v2} · {v3}',
    'Save draft':
        'Guardar borrador',
    'Saved as revision {v0} · {v1}':
        'Guardado como revisión {v0} · {v1}',
    'Triggers when: {v0} · Window {v1}–{v2} min':
        'Se activa cuando: {v0} · Ventana {v1}–{v2} min',
    'Why you changed it from the proposed {v0}':
        'Por qué lo cambiaste respecto del {v0} propuesto',
    'Your score':
        'Tu puntaje',
    '{v0} The rubric assessment remains pending.':
        '{v0} La evaluación por rúbrica sigue pendiente.',
    "{v0} completed encounter(s) await a faculty member's confirmation and are not included: a suggestion is not a result.":
        '{v0} encuentro(s) completado(s) esperan la confirmación de un docente y no se incluyen: una sugerencia no es un resultado.',
    '{v0} confirmed critical event(s) across these encounters. A safety event is counted, never averaged into a domain.':
        '{v0} evento(s) crítico(s) confirmado(s) en estos encuentros. Un evento de seguridad se cuenta, nunca se promedia dentro de un dominio.',
    '{v0} encounter(s) confirmed under rubric {v1} are listed below and not averaged in: the two scales are not assumed to be the same.':
        '{v0} encuentro(s) confirmado(s) con la rúbrica {v1} se listan abajo y no se promedian: no se asume que ambas escalas sean iguales.',
    '{v0}: proposed {v1} → {v2} — {v3}':
        '{v0}: propuesto {v1} → {v2} — {v3}',
    '⚠ {v0} · confirmed {v1}':
        '⚠ {v0} · confirmado {v1}',
    'Draft {v0} saved by {v1}. Still needed to confirm:':
        'Borrador {v0} guardado por {v1}. Falta para confirmar:',
    'Draft {v0} saved by {v1}. Still needed to confirm: ':
        'Borrador {v0} guardado por {v1}. Falta para confirmar: ',
    "**Budget `{v0}`** · committed {v1} of {v2} ({v3} from the provider's reported usage, {v4} estimated, {v5} reserved in flight) · image requests {v6} of {v7} · retries {v8}":
        '**Presupuesto `{v0}`** · comprometido {v1} de {v2} ({v3} según el uso informado por el proveedor, {v4} estimado, {v5} reservado en curso) · solicitudes de imagen {v6} de {v7} · reintentos {v8}',
    "Budget `{v0}` (not the one this app spends from) · committed {v1} of {v2} ({v3} from the provider's reported usage, {v4} estimated) · image requests {v5} of {v6} · retries {v7}":
        'Presupuesto `{v0}` (no es el que usa esta aplicación) · comprometido {v1} de {v2} ({v3} según el uso informado por el proveedor, {v4} estimado) · solicitudes de imagen {v5} de {v6} · reintentos {v7}',
    'Image':
        'Imagen',
    'Patient image · what the room showed ({v0})':
        'Imagen del paciente · lo que mostró la sala ({v0})',
    'Record':
        'Registrar',
    '{v0} · {v1}  \nScreen: {v2}{v3} · visual review {v4} · clinical review {v5}':
        '{v0} · {v1}  \nCribado: {v2}{v3} · revisión visual {v4} · revisión clínica {v5}',
    'Invite role':
        'Rol de la invitación',
    'New password':
        'Nueva contraseña',
    'Password':
        'Contraseña',
    'Role':
        'Rol',
    'Save account':
        'Guardar cuenta',
    'Sign in':
        'Iniciar sesión',
    'Sign out':
        'Cerrar sesión',
    'Signed in':
        'Sesión iniciada',
    'Username':
        'Usuario',
    'Authorize':
        'Autorizar',
    'Authorized.':
        'Autorizado.',
    'Cancel':
        'Cancelar',
    'Case':
        'Caso',
    'Challenge':
        'Desafío',
    'Configuration':
        'Configuración',
    'Decision':
        'Decisión',
    'Encounter review · {v0}':
        'Revisión del encuentro · {v0}',
    'Navigation':
        'Navegación',
    'Open review':
        'Abrir revisión',
    'Resident':
        'Residente',
    'Retry save':
        'Reintentar guardado',
    'Revoke':
        'Revocar',
    'These encounters are excluded from resident progress. {v0} challenges are available.':
        'Estos encuentros se excluyen del progreso del residente. Hay {v0} desafíos disponibles.',
    'Training year {v0} · {v1} completed encounter reviews':
        'Año de formación {v0} · {v1} revisiones de encuentro completadas',
    ' (inactive)': ' (inactiva)',
    '{v0} completed · {v1} confirmed review(s)': '{v0} completados · {v1} revisión(es) confirmada(s)',
    "Faculty-confirmed evidence only. There is no overall score and no ranking: each card is one resident's own record, in training-year and name order.": 'Sólo evidencia confirmada por docentes. No hay puntaje global ni ranking: cada tarjeta es el registro de un residente, en orden de año de formación y nombre.',
    'Search residents': 'Buscar residentes',
    'D1–D5 profile of {v0}': 'Perfil D1–D5 de {v0}',
    '⚑ {v0} awaiting review': '⚑ {v0} esperan revisión',
    'inactive account': 'cuenta inactiva',
    'Needs your attention: {v0} completed encounter(s) awaiting review.': 'Requiere su atención: {v0} encuentro(s) completado(s) esperan revisión.',
    'No encounter is awaiting review.': 'Ningún encuentro espera revisión.',
    'No resident matches this search.': 'Ningún residente coincide con la búsqueda.',
    'Training year {v0}': 'Año de formación {v0}',
    'Completed encounters: **{v0}** · Confirmed rubric reviews: **{v1}** · Awaiting review: **{v2}** · Confirmed critical safety events: **{v3}**': 'Encuentros completados: **{v0}** · Revisiones de rúbrica confirmadas: **{v1}** · Esperan revisión: **{v2}** · Eventos críticos de seguridad confirmados: **{v3}**',
    'The shape is the mean of faculty-confirmed domain scores; a domain not assessable is left out, never counted as zero. No overall score is shown.': 'La forma es el promedio de los puntajes por dominio confirmados por docentes; un dominio no evaluable se deja fuera, nunca cuenta como cero. No se muestra un puntaje global.',
    'Back to all residents': 'Volver a todos los residentes',
    'Faculty-confirmed encounters per domain: ': 'Encuentros confirmados por docentes por dominio: ',
    'Training year not recorded': 'Año de formación no registrado',
    'Residents': 'Residentes',
    'Show': 'Mostrar',
    'All': 'Todos',
    'Needs review': 'Esperan revisión',
    'Open': 'Abrir',
    # Cycle 9 role phase: the resident's pages, the evidence views, the portfolio and the account list.
    'Next encounter: {when}': 'Encuentro siguiente: {when}',
    'Deactivating is not deleting: the account can no longer sign in, and its encounters, Traces, rubrics, evidence and portfolio are kept.':
        'Desactivar no es borrar: la cuenta ya no puede iniciar sesión, y se conservan sus encuentros, Traces, rúbricas, evidencia y portafolio.',
    'Inactive': 'Inactiva',
    'Account change history': 'Historial de cambios de cuentas',
    'No account has been changed yet.': 'Todavía no se ha cambiado ninguna cuenta.',
    'Change': 'Cambio',
    'Changed by': 'Cambiado por',
    'When': 'Cuándo',
    'Account': 'Cuenta',
    'Year': 'Año',
    'resident': 'residente',
    'faculty': 'docente',
    'admin': 'administrador',
    'My encounters': 'Mis encuentros',
    'My portfolio': 'Mi portafolio',
    'Your progress, your encounters and your portfolio are in the sidebar.':
        'Tu progreso, tus encuentros y tu portafolio están en la barra lateral.',
    'Assigned to me': 'Asignado a mí',
    'New clinical encounter · assigned {v0}': 'Nuevo encuentro clínico · asignado el {v0}',
    'Overview': 'Resumen',
    'Decision challenges': 'Decision Challenges',
    'Royal College EPAs': 'EPA del Royal College',
    'Royal College': 'Royal College de Canadá',
    'ACGME Milestones': 'Milestones ACGME',
    'Safety': 'Seguridad',
    'Portfolio': 'Portafolio',
    'View': 'Vista',
    'Evidence by framework and portfolio': 'Evidencia por marco y portafolio',
    'The views the resident reads, from the same faculty-confirmed evidence. Nothing here is a level, a percentage or a completion.':
        'Las vistas que lee el residente, a partir de la misma evidencia confirmada por docentes. Nada aquí es un nivel, un porcentaje ni un logro completado.',
    'Faculty-confirmed objective observations: {v0}': 'Observaciones de objetivos confirmadas por docentes: {v0}',
    'The observation target represents the amount of evidence the program aims to collect. It is not a competency score or percentage.':
        'La meta de observación representa la cantidad de evidencia que el programa busca reunir. No es un puntaje de competencia ni un porcentaje.',
    'The Decision Challenges with faculty-confirmed evidence. Read-only: faculty record and correct observations; nothing here can be edited.':
        'Los Decision Challenges con evidencia confirmada por docentes. Sólo lectura: los docentes registran y corrigen las observaciones; aquí no se puede editar nada.',
    'Royal College EPAs as observational evidence of simulated components. No EPA is completed, no percentage is shown and no entrustment is inferred here.':
        'Las EPA del Royal College como evidencia observacional de componentes simulados. Aquí ninguna EPA se da por completada, no se muestra ningún porcentaje y no se infiere confianza (entrustment).',
    "Evidence related to ACGME Milestones subcompetencies. No Milestone level is assigned or inferred: a contribution is evidence for the program's Clinical Competency Committee to weigh.":
        'Evidencia relacionada con subcompetencias de los ACGME Milestones. No se asigna ni se infiere ningún nivel de Milestone: una contribución es evidencia para que la sopese el Clinical Competency Committee del programa.',
    'A partial contribution observes part of a subcompetency; what remains outside is named with each objective. It is not a lesser result.':
        'Una contribución parcial observa una parte de una subcompetencia; lo que queda fuera se nombra con cada objetivo. No es un resultado menor.',
    'Where the record still holds little, not where performance is weak. Fewer than {v0} faculty-confirmed observations is listed here; that is a display rule, not a standard.':
        'Dónde el registro todavía reúne poco, no dónde el desempeño es débil. Aquí se lista lo que tiene menos de {v0} observaciones confirmadas por docentes; es una regla de presentación, no un estándar.',
    'Critical safety events a faculty member confirmed. They are shown apart from the management reasoning profile and never change its shape; AI candidates and unconfirmed events are not listed.':
        'Eventos críticos de seguridad que un docente confirmó. Se muestran aparte del perfil de razonamiento de manejo y nunca cambian su forma; no se listan candidatos de IA ni eventos sin confirmar.',
    'Open this encounter and its Management Trace': 'Abrir este encuentro y su Management Trace',
    'Evidence · {v0}': 'Evidencia · {v0}',
    'No Decision Challenge has faculty-confirmed evidence yet.': 'Ningún Decision Challenge tiene todavía evidencia confirmada por docentes.',
    '{v0} faculty-confirmed observation(s) ({v1} satisfactory) · {v2} encounter(s) · last observed {v3}':
        '{v0} observación(es) confirmada(s) por docentes ({v1} satisfactoria(s)) · {v2} encuentro(s) · última observación {v3}',
    '{v0} faculty-confirmed observation(s) across {v1} encounter(s).':
        '{v0} observación(es) confirmada(s) por docentes en {v1} encuentro(s).',
    'No objective followed here is linked to an ACGME subcompetency.':
        'Ningún objetivo que se sigue aquí está vinculado a una subcompetencia ACGME.',
    'No area is in this range yet.': 'Todavía ningún área está en este rango.',
    'Not observed yet: {v0}': 'Aún sin observar: {v0}',
    'No confirmed critical safety event.': 'Ningún evento crítico de seguridad confirmado.',
    'Confirmed {v0} by {v1}': 'Confirmado el {v0} por {v1}',
    'faculty-confirmed observation(s)': 'observación(es) confirmada(s) por docentes',
    'faculty-confirmed encounter(s)': 'encuentro(s) confirmado(s) por docentes',
    'Not enabled: current encounters are not established as offering enough opportunities to observe this objective.':
        'No habilitado: no está establecido que los encuentros actuales ofrezcan suficientes oportunidades para observar este objetivo.',
    'Local observation target: {v0}': 'Meta local de observación: {v0}',
    'Components observed: {v0}': 'Componentes observados: {v0}',
    'What remains outside this simulator: {v0}': 'Lo que queda fuera de este simulador: {v0}',
    'Observed in: {v0}': 'Observado en: {v0}',
    'CanMEDS milestones related through the Decision Challenges': 'Hitos CanMEDS relacionados a través de los Decision Challenges',
    'Encounters': 'Encuentros',
    'Through': 'A través de',
    'Observations': 'Observaciones',
    'Direct': 'Directas',
    'Partial': 'Parciales',
    'Observed by faculty on {v0}': 'Observado por un docente el {v0}',
    'Observations: faculty-confirmed observations of the objectives linked to the code. Direct and Partial: the contribution recorded with each observation.':
        'Observaciones: observaciones confirmadas por docentes de los objetivos vinculados al código. Directas y Parciales: la contribución registrada con cada observación.',
    '{v0} observation(s) were recorded before contributions existed and show none; none is inferred for them.':
        '{v0} observación(es) se registraron antes de que existieran las contribuciones y no muestran ninguna; no se infiere ninguna para ellas.',
    'Source: {v0}': 'Fuente: {v0}',
    'Source': 'Fuente',
    'Title': 'Título',
    'Date': 'Fecha',
    'Areas with limited evidence': 'Áreas con evidencia limitada',
    'Observed clinical context: {v0}': 'Contexto clínico observado: {v0}',
    'Faculty feedback: {v0}': 'Retroalimentación docente: {v0}',
    "A copy of finalized documents from a pilot simulator: each encounter's Management Trace and every rubric assessment a faculty member confirmed. It is not a certificate, a transcript, or evidence that a workplace EPA was achieved. The rubric is a pilot instrument and its scores are not ACGME Milestone levels, Canadian stages or EPA supervision levels. Drafts, AI proposals and pending assessments are not included.":
        'Una copia de documentos finalizados de un simulador piloto: la Management Trace de cada encuentro y cada evaluación con rúbrica que un docente confirmó. No es un certificado, un certificado de notas ni evidencia de que se haya logrado una EPA en el lugar de trabajo. La rúbrica es un instrumento piloto y sus puntajes no son niveles de ACGME Milestones, etapas canadienses ni niveles de supervisión de EPA. No se incluyen borradores, propuestas de IA ni evaluaciones pendientes.',
    "Finalized documents only: each encounter's Management Trace and every rubric assessment a faculty member confirmed. Drafts, AI proposals and pending assessments are never part of it.":
        'Sólo documentos finalizados: la Management Trace de cada encuentro y cada evaluación con rúbrica que un docente confirmó. Los borradores, las propuestas de IA y las evaluaciones pendientes nunca forman parte de él.',
    "One ZIP with every finalized document, in folders Management_Traces/ and Rubrics/, and a manifest naming each document's encounter, date, reviewer and revision. Built from what is saved: no AI call is made.":
        'Un ZIP con cada documento finalizado, en las carpetas Management_Traces/ y Rubrics/, y un manifiesto que nombra el encuentro, la fecha, el revisor y la revisión de cada documento. Se arma con lo guardado: no se hace ninguna llamada de IA.',
    'Prepare the documents': 'Preparar los documentos',
    'Each document is in the language its encounter was played in.': 'Cada documento está en el idioma en que se jugó su encuentro.',
    'This encounter has no finalized document yet.': 'Este encuentro todavía no tiene documentos finalizados.',
    'Download the Management Trace (PDF)': 'Descargar la Management Trace (PDF)',
    'Download the confirmed rubric assessment (PDF)': 'Descargar la evaluación con rúbrica confirmada (PDF)',
    'No completed encounter yet. Each one you complete adds its documents here.':
        'Todavía no hay encuentros completados. Cada uno que completes agrega aquí sus documentos.',
    'Prepare the complete portfolio': 'Preparar el portafolio completo',
    'Download the complete portfolio (ZIP)': 'Descargar el portafolio completo (ZIP)',
    "This account is inactive: its complete portfolio, for delivery to its owner, is prepared by an administrator. Each encounter's documents stay available above.":
        "Esta cuenta está inactiva: su portafolio completo, para entregarlo a su titular, lo prepara un administrador. Los documentos de cada encuentro siguen disponibles arriba.",
    '{v0} document(s).': '{v0} documento(s).',
    'Clinical context': 'Contexto clínico',
    'Complete portfolio': 'Portafolio completo',
    'Confirmed (revision {v0})': 'Confirmada (revisión {v0})',
    'Not confirmed yet': 'Aún sin confirmar',
    'Available': 'Disponible',
    'Not saved': 'No guardada',
    'Your profile is based on faculty-confirmed observations from completed encounters. More observations make the profile more informative.':
        'Tu perfil se basa en observaciones confirmadas por docentes de encuentros completados. Más observaciones hacen que el perfil sea más informativo.',
    'Several kinds of evidence, never one score. Everything here is read-only and comes from what a faculty member observed and confirmed.':
        'Varios tipos de evidencia, nunca un único puntaje. Todo aquí es de sólo lectura y proviene de lo que un docente observó y confirmó.',
    'The primary record of what you decided and why. Read it before any score.':
        'El registro principal de lo que decidiste y por qué. Léelo antes que cualquier puntaje.',
    'Objective record': 'Registro por objetivo',
    'No faculty feedback on this encounter yet.': 'Todavía no hay retroalimentación docente sobre este encuentro.',
    'Confirmed {v0} by {v1} (revision {v2}). Its document is with the Management Trace above.':
        'Confirmada el {v0} por {v1} (revisión {v2}). Su documento está junto a la Management Trace, arriba.',
    'No observation has been recorded for this encounter yet.': 'Todavía no se ha registrado ninguna observación para este encuentro.',
    'No confirmed critical safety event in this encounter.': 'Ningún evento crítico de seguridad confirmado en este encuentro.',
    'Faculty review': 'Revisión docente',
    'Confirmed observations': 'Observaciones confirmadas',
    '2 · Faculty feedback': '2 · Retroalimentación docente',
    '3 · Management reasoning rubric': '3 · Rúbrica de razonamiento de manejo',
    '4 · Confirmed observations': '4 · Observaciones confirmadas',
    '5 · Safety events': '5 · Eventos de seguridad',
    'Awaiting faculty review': 'Espera revisión docente',
    'Reviewed': 'Revisado',
    'Waiting: {v0} · {v1} · {v2} · by {v3} · {v4}':
        'En espera: {v0} · {v1} · {v2} · por {v3} · {v4}',
    '{v0}: {v1} → {v2} · by {v3} · {v4}':
        '{v0}: {v1} → {v2} · por {v3} · {v4}',
    ' - declared by the ':
        ' - declarado por el ',
    ' - nobody has declared it yet':
        ' - nadie lo ha declarado aún',
    '. Help described: ':
        '. Ayuda descrita: ',
    ' (not averaged)':
        ' (no promediado)',
    '**never asked about**':
        '**nunca se preguntó**',
    'partial {v0} ({v1}/5)':
        'parcial {v0} ({v1}/5)',
    ' Before recording, confirm your review of the AI draft.':
        ' Antes de registrar, confirma que revisaste el borrador de IA.',
    ' Still needed: ':
        ' Falta: ',
    ' They do not meet the required level.':
        ' No alcanzan el nivel requerido.',
    ' at {level} or above ({count} satisfactory)':
        ' en nivel {level} o superior ({count} satisfactorias)',
    ' observations since confirmation':
        ' observaciones desde la confirmación',
    'Could not be determined: the record does not let you judge it. It is not a negative result and not independence.':
        'No se pudo determinar: el registro no permite juzgarla. No es un resultado negativo ni equivale a independencia.',
    'Pending':
        'Pendiente',
    'To record this objective, complete: ':
        'Para registrar este objetivo, completa: ',
    'nothing':
        'nada',
    'Excluded: ':
        'Excluida: ',
    'In use: approved in the visual and clinical reviews over the automated screen':
        'En uso: aprobada en las revisiones visual y clínica por sobre el cribado automático',
    'Not shown, on a reading of the photograph (not a review): ':
        'No se muestra, según una lectura de la fotografía (no una revisión): ',
    'Screen found: ':
        'El cribado encontró: ',
    ' ({fields} changed)':
        ' (cambió: {fields})',
    ' challenge objective(s)':
        ' objetivo(s) de desafío',
    ' · revoked: {reason}':
        ' · revocada: {reason}',
    'Foundational':
        'Básica',
    'Integrated':
        'Integrada',
    'Complex':
        'Compleja',
    'Guided':
        'Guiada',
    'Prompted':
        'Con orientación',
    'Independent':
        'Independiente',
    'Satisfactory':
        'Satisfactoria',
    'Requires faculty review':
        'Requiere revisión docente',
    'A focused management decision with explicit supporting evidence.':
        'Una decisión de manejo focalizada, con evidencia de apoyo explícita.',
    'Related decisions integrating response, reassessment, and competing priorities.':
        'Decisiones relacionadas que integran respuesta, reevaluación y prioridades en competencia.',
    'Management reasoning under uncertainty or evolving, competing clinical problems.':
        'Razonamiento de manejo frente a incertidumbre o a problemas clínicos que evolucionan y compiten.',
    'Faculty or structured guidance directed the management reasoning.':
        'Un docente o una guía estructurada dirigió el razonamiento de manejo.',
    'Prompts were needed before the resident completed the reasoning.':
        'Se necesitó orientación antes de que el residente completara el razonamiento.',
    'The observed reasoning was completed without additional guidance or prompts.':
        'El razonamiento observado se completó sin guía ni orientación adicionales.',
    'the decision':
        'la decisión',
    'the depth':
        'la profundidad',
    'the autonomy (a level, or that it could not be determined)':
        'la autonomía (un nivel, o que no se pudo determinar)',
    'the clinical context':
        'el contexto clínico',
    'the supporting evidence':
        'la evidencia de apoyo',
    'the rationale and feedback':
        'el fundamento y la retroalimentación',
    'Anchor':
        'Ancla',
    'State':
        'Estado',
    'Active':
        'Activa',
    'Revoked':
        'Revocada',
    'yes':
        'sí',
    'Photograph':
        'Fotografía',
    'None':
        'Ninguna',
    'Exclude':
        'Excluir',
    'Bring back':
        'Restituir',
    'My progress':
        'Mi progreso',
    'Objective':
        'Objetivo',
    'Depth':
        'Profundidad',
    'Autonomy':
        'Autonomía',
    'Confirmed':
        'Confirmado',
    'Alerts':
        'Alertas',
    'Rubric':
        'Rúbrica',
    'Follow-up':
        'Seguimiento',
    'Scope':
        'Alcance',
    'Minute':
        'Minuto',
    'Shown':
        'Mostrada',
    'Why none':
        'Por qué ninguna',
    'Person':
        'Persona',
    'Origin':
        'Origen',
    'Saved':
        'Guardado',
    'By':
        'Por',
    'Why':
        'Por qué',
    'Code':
        'Código',
    'Scenario':
        'Escenario',
    'Competencies':
        'Competencias',
    'Updated':
        'Actualizado',
    'Not available':
        'No disponible',
    'Deleted.':
        'Eliminado.',
    'Save':
        'Guardar',
    'Saved.':
        'Guardado.',
    'Descriptors a faculty member has not yet approved in Spanish are shown in English.':
        'Los descriptores que un docente aún no aprueba en español se muestran en inglés.',
    'D4 assesses monitoring and reassessment; D5 assesses how that information is used to adapt the management or justifiably keep it, and to secure its continuity.':
        'D4 evalúa monitorización y reevaluación; D5 evalúa cómo se utiliza esa información para adaptar o mantener justificadamente el manejo y asegurar su continuidad.',
    'Developing':
        'En desarrollo',
    'Not observed':
        'No observado',
    'Target reached':
        'Meta alcanzada',
    # The clinical encounter's screen (faculty instruction of 2026-10-02, which gives
    # these words in both languages): its four views, the writing area's button, its
    # one clock, its menu and the button that opens an ECG from its notice.
    'Evolution':
        'Evolución',
    'History & Exam':
        'Historia y examen',
    'Results':
        'Resultados',
    'Orders':
        'Indicaciones',
    'Send':
        'Enviar',
    'Simulated time':
        'Tiempo simulado',
    'Menu':
        'Menú',
    'View ECG':
        'Ver ECG',
    # X-1 (faculty, 2026-10-07; B-5, IG-5): the room's labels, the reasoning gate, the after-close
    # screens. Decided whole in XR-01 to XR-28 (docs/revision/X1_ESPANOL_PROPUESTO.md, §5 to §8).
    # L-01, I-9: the modes and the selector's hidden name.
    'Talk': 'Conversar', 'Examine': 'Examinar', 'Tests': 'Exámenes', 'Treat': 'Tratar',
    # L-02, L-03 (XR-10).
    'Enter your clinical reasoning and/or actions':
        'Ingresa tu razonamiento clínico y/o tus acciones.',
    'Describe your reasoning naturally. For example: I think...; I am addressing... first; I expect...; reassess ... in ... minutes.':
        'Describe tu razonamiento con naturalidad. Por ejemplo: Creo que…; Primero abordo…; Espero que…; Reevalúo … en … minutos.',
    # L-04 to L-08, L-10 (XR-11).
    'Ask the patient': 'Pregúntale al paciente',
    'Ask the available history source': 'Pregunta al informante disponible',
    'What brought you in today?': '¿Por qué consulta hoy?',
    'Ask': 'Preguntar',
    'History topics': 'Temas de la historia', 'Explore': 'Explorar', 'Ask about this topic': 'Preguntar por este tema',
    'Presenting symptoms and onset': 'Motivo de consulta e inicio',
    'Associated symptoms': 'Síntomas asociados', 'Previous health': 'Antecedentes',
    'The patient cannot provide a history at present. Review the history already obtained in the clinical chart.':
        'El paciente no puede dar su historia por ahora. Revisa la historia ya obtenida en la ficha clínica.',
    'The patient cannot answer at present. Questions are directed to the available collateral source.':
        'El paciente no puede responder por ahora. Las preguntas se dirigen al informante disponible.',
    # L-11 (XR-12).
    'Examine patient': 'Examinar al paciente',
    # L-12, L-13, L-19, L-20, P-01 (XR-24).
    'Complete Encounter & Begin Review': 'Terminar el encuentro y comenzar la revisión',
    'Save & return to dashboard': 'Guardar y volver al inicio',
    'End this attempt without completing review': 'Terminar este intento sin completar la revisión',
    'Management Reasoning Simulator · Clinical encounter v{version}':
        'Management Reasoning Simulator · Encuentro clínico v{version}',
    'Return to dashboard': 'Volver al inicio',
    # L-14, L-15, L-16 (XR-14, XR-26, XR-13).
    'Current treatments': 'Tratamientos en curso',
    'Diagnostics': 'Resultados de exámenes',
    'Current support · ': 'Soporte actual · ',
    # The reasoning gate: G-04 to G-11, G-14 to G-16 (XR-01, XR-03, XR-09).
    'An understood order is being held. The patient state is unchanged; complete the reasoning in your own words or use the guided fields.':
        'Hay una orden entendida que está retenida. El estado del paciente no ha cambiado; completa el razonamiento con tus palabras o con los campos guiados.',
    '**Held order:** {summary}': '**Orden retenida:** {summary}',
    'Or answer naturally below. You only need to add what is missing; you do not need to repeat the held order.':
        'O responde con tus palabras abajo. Basta con agregar lo que falta; no necesitas repetir la orden retenida.',
    'e.g. HR and rhythm, BP/MAP, capillary refill, mental status':
        'p. ej., FC y ritmo, PA/PAM, llene capilar, estado mental',
    'Complete reasoning & execute held order': 'Completar el razonamiento y ejecutar la orden retenida',
    'Cancel pending orders': 'Cancelar las órdenes pendientes',
    'Explain an urgent decision afterwards (optional, recorded as retrospective)':
        'Explicar después una decisión urgente (opcional; queda registrada como retrospectiva)',
    'The intervention already ran. What you write here is recorded as written now, after the decision, and never as reasoning shown when it was taken.':
        'La intervención ya se ejecutó. Lo que escribas aquí queda registrado como escrito ahora, después de la decisión, y nunca como un razonamiento expresado cuando se tomó.',
    'Save retrospective explanation': 'Guardar la explicación retrospectiva',
    # T-01 to T-10, T-13 (XR-14, XR-27): what is running and what has been given.
    'Bag-mask assisted ventilation': 'Ventilación asistida con bolsa-mascarilla',
    'Cumulative crystalloid: {volume} mL': 'Cristaloide acumulado: {volume} mL',
    'Fluid order: {amount} mL over {duration} min; delivered {delivered} mL.':
        'Orden de fluido: {amount} mL en {duration} min; pasados {delivered} mL.',
    'Crystalloid pending: {volume} mL. Delivery continues as simulation time advances.':
        'Cristaloide pendiente: {volume} mL. Sigue pasando a medida que avanza el tiempo simulado.',
    '{drug}: {dose} mg total': '{drug}: {dose} mg en total',
    'Procedural sedation administered: ': 'Sedación para el procedimiento: ',
    '{drug} {dose} mg total': '{drug} {dose} mg en total',
    'Oxygen: {device} at {flow} L/min': 'Oxígeno: {device} a {flow} L/min',
    'Airway equipment and team prepared for intubation': 'Equipo y personal preparados para la intubación',
    'Disposition: {destination}': 'Destino: {destination}',
    'Furosemide administered: {dose} mg total': 'Furosemida administrada: {dose} mg en total',
    # P-02 to P-07 (XR-28).
    '**Expert comparison · faculty-validation draft**':
        '**Comparación con el experto · borrador pendiente de validación docente**',
    '### Attempt {number} · Carry-Forward Learning Goal':
        '### Intento {number} · Objetivo de aprendizaje del intento anterior',
    # ES-P1, ES-P3 and ES-P4 (TD-86; faculty, 2026-10-08): the selector's help and the two folds after the close.
    'Presentation only. Orders are read in Spanish and English either way.':
        'Sólo cambia la presentación. Las órdenes se leen igual en español y en inglés.',
    'Latest response': 'Última respuesta',
    'Clinical chart · examination · results · treatment record':
        'Ficha clínica · examen · resultados · registro de tratamientos',
    'This prospective plan came from the previous attempt. Use it as an intention for action and reassessment; the new Management Trace records only what you actually do now.':
        'Este plan prospectivo viene del intento anterior. Úsalo como una intención de acción y de reevaluación; el nuevo Management Trace registra sólo lo que haces ahora.',
    '**Previous attempt record · Attempt {number}**': '**Registro del intento anterior · Intento {number}**',
    'The completed prior trajectory remains separate and available for download.':
        'La trayectoria anterior completa se mantiene aparte y disponible para descargar.',
    'Previous PDF': 'PDF anterior', 'Previous Markdown': 'Markdown anterior', 'Previous JSON': 'JSON anterior',

    # The deterministic Management Trace on the screen (FD-CT-12). What is STORED is shown as stored: the
    # resident's own words are never translated here, only the words the screen itself writes.
    'Recorded Management Trace': 'Management Trace registrado',
    'This is the record kept with the encounter when it closed.':
        'Este es el registro que se guardó con el encuentro al cerrarse.',
    'A newer reading of the same evidence exists. It is offered beside this one, never in its place.':
        'Existe una lectura más nueva de la misma evidencia. Se ofrece junto a ésta, nunca en su lugar.',
    'Read the recorded Management Trace': 'Leer el Management Trace registrado',
    'The record of this encounter, taken from what the simulator stored. It is not an AI analysis: nothing here is interpreted, scored or assessed, and an absence is not a shortcoming.':
        'El registro de este encuentro, tomado de lo que el simulador guardó. No es un análisis de IA: aquí no se interpreta, no se puntúa y no se evalúa nada, y una ausencia no es una carencia.',
    '"Not stated" means the encounter has no words of yours there. It does not mean you did not think it, and it is not a finding.':
        '«No explicitado» significa que el encuentro no tiene palabras tuyas ahí. No significa que no lo hayas pensado, y no es un hallazgo.',
    'The same record the resident sees. It adds nothing to the encounter and says of no decision that it was right or wrong: a reading of it against a curriculum is a separate, declared layer.':
        'El mismo registro que ve el residente. No agrega nada al encuentro y no dice de ninguna decisión que estuviera bien o mal: leerlo contra un currículo es una capa aparte y declarada.',
    'Where the simulator, not the resident, decided what happened. No conduct is read from these lines.':
        'Donde decidió el simulador, no el residente, lo que ocurrió. De estas líneas no se lee ninguna conducta.',
    'This encounter has no recorded decisions, so it has no deterministic record.':
        'Este encuentro no tiene decisiones registradas, así que no tiene registro determinista.',
    'The stored record of this encounter cannot be read as a Management Trace.':
        'El registro guardado de este encuentro no se puede leer como un Management Trace.',
    'What was ordered': 'Qué se indicó',
    'What they said they expected': 'Qué dijo esperar',
    'What the encounter showed': 'Qué mostró el encuentro',
    'What they said they would reassess': 'Qué dijo que reevaluaría',
    'Not stated': 'No explicitado',
    'not carried out': 'no se ejecutó',
    'Nothing measured moved.': 'Nada de lo medido se movió.',
    'The encounter recorded no reading to compare.': 'El encuentro no registró una lectura para comparar.',
    'Nothing was recorded for this decision.': 'No se registró nada para esta decisión.',
    '(phrased by the application from your other words)':
        '(frase compuesta por la aplicación a partir de tus otras palabras)',
    '(said earlier in this encounter)': '(enunciado antes en este encuentro)',
    'At the moment of deciding: ': 'En el momento de decidir: ',
    'Handed over at the door, by another clinician: ': 'Lo que otra persona entreg\u00f3 en la puerta: ',
    'Earlier in this simulated shift: ': 'Antes, en este turno simulado: ',
    # `CT-5` (2026-12-30): lo que el residente dijo que hizo con el encuadre, que vio tras su orden y que decidio
    # en un turno sin ninguna orden. Son palabras suyas y el rotulo dice de quien son; el texto guardado no se
    # traduce nunca.
    'You said about the handover: ': 'Lo que dijiste de la entrega: ',
    'You said about that earlier exposure: ': 'Lo que dijiste de esa exposici\u00f3n previa: ',
    'You said you saw, with the response already in front of you: ':
        'Lo que dijiste que viste, con la respuesta ya delante: ',
    'You said about ordering nothing this turn: ': 'Lo que dijiste de no ordenar nada en este turno: ',
    'Said before acting': 'Dicho antes de actuar',
    'Working model: ': 'Modelo de trabajo: ',
    'Priority: ': 'Prioridad: ',
    'Expected effect: ': 'Efecto esperado: ',
    'Reassessment: ': 'Reevaluación: ',
    'Decided': 'Decidido',
    'Orders: ': 'Indicaciones: ',
    'What followed': 'Qué siguió',
    'Measured: ': 'Medido: ',
    'Recorded by the simulator': 'Registrado por el simulador',
    'What the declared model represents for these actions':
        'Qué representa el modelo declarado para estas acciones',
    'Decision {v0} · minute {v1}': 'Decisión {v0} · minuto {v1}',
    'Where each line of this record comes from': 'De dónde viene cada línea de este registro',
    'Record {v0}, version {v1}, {v2} decision(s). Same events, same record: its fingerprint is {v3}.':
        'Registro {v0}, versión {v1}, {v2} decisión(es). Mismos eventos, mismo registro: su huella es {v3}.',
    'Observed: produced by the runtime of this encounter.':
        'Observado: lo produjo el motor de este encuentro.',
    'Said: what the resident typed or answered, and how it reached the record.':
        'Dicho: lo que el residente tecleó o respondió, y cómo llegó al registro.',
    'Not recorded: the simulator stored nothing there.': 'No registrado: el simulador no guardó nada ahí.',
    'This record names no competency, milestone or training stage, and says of no decision that it was right or wrong.':
        'Este registro no nombra competencia, milestone ni nivel de formación, y no dice de ninguna decisión que estuviera bien o mal.',

    # La barrera del intento activo único (`curriculum_runtime.MORE_THAN_ONE_OPEN`). El hueco es ANTERIOR a esta
    # reparación: el mensaje llegó a la pantalla sin español y el censo lo marcaba ya en `phase-5-integration`.
    'Your account has more than one open encounter, which should not be possible. Ask a faculty member to close the extra one before continuing.':
        'Tu cuenta tiene más de un encuentro abierto, y eso no debería ser posible. Pide a una persona docente que cierre el sobrante antes de continuar.',

    # El taller docente de casos (`case_workshop_screen.py`): generar, revisar, modificar y probar un esqueleto.
    'Faculty case workshop · development drafts': 'Taller docente de casos · borradores de desarrollo',
    # 2026-12-27: el paso 4 del taller dejó de comprobar la FORMA y pasó a anclar y correr el arribo propio del
    # esqueleto (`TD-491`). Sus frases nuevas no tenían español y la guarda de pantallas lo encontró.
    "**4 · Probed.** The skeleton's own arrival, anchored and run by the certified common core.":
        '**4 · Probado.** El arribo propio del esqueleto, anclado y corrido por el núcleo común certificado.',
    'The skeleton anchors on its own values. Its narrative is still missing and a person writes it.':
        'El esqueleto se ancla con sus propios valores. Le falta la narrativa, y la escribe una persona.',
    'Not run: a case the certified rule does not anchor is not run, and that is the result.':
        'No se corrió: un caso que la regla certificada no ancla no se corre, y ése es el resultado.',
    'The case declares': 'El caso declara',
    'The core derives': 'El núcleo deriva',
    'The certified arrival rule was not read from here, so this step cannot say whether the skeleton anchors. The three declarative verbs above are complete; anchoring and running the draft against the certified physiology belong to the development harness.':
        'La regla certificada del arribo no se leyó desde aquí, así que este paso no puede decir si el esqueleto se ancla. Los tres verbos declarativos de arriba están completos; anclar y correr el borrador contra la fisiología certificada son del arnés de desarrollo.',
    'Not run from here: this screen does not reach the common core.':
        'No se corrió desde aquí: esta pantalla no alcanza el núcleo común.',
    'no': 'no',
    "Over {v0} minutes nothing moved, and that is correct: no disease writer ran. They are keyed by the case in the bank and a draft is not in it yet, so giving it writers would be inventing physiology for it. The course of the disease comes when the case enters its family's bank.":
        'En {v0} minutos no se movió nada, y eso es correcto: no corrió ningún escritor de enfermedad. Están indexados por el caso del banco y un borrador todavía no está en él, así que dárselos sería inventarle fisiología. El curso de la enfermedad llega cuando el caso entra al banco de su familia.',
    'Something moved over {v0} minutes with no disease writer: that is a finding and not an expected result.':
        'Algo se movió en {v0} minutos sin ningún escritor de enfermedad: eso es un hallazgo, no un resultado esperado.',
    'Inherited section': 'Sección heredada',
    'Values it brought': 'Cuántos valores trajo',
    'A deterministic draft, with no model call and nothing saved: the draft lives in this browser session only. No state of the workshop authorizes use with residents; clinical validation and educational approval are separate steps.':
        'Un borrador determinista, sin llamadas a ningún modelo y sin guardar nada: el borrador vive sólo en esta sesión del navegador. Ningún estado del taller habilita el uso con residentes; la validación clínica y la aprobación educativa son pasos independientes.',
    'No curricular programme is declared.': 'No hay ningún programa curricular declarado.',
    'This programme is provisional: its official document has not been verified, so it may not read the evidence of any real encounter. Proposing a case does not read evidence.':
        'Este programa es provisional: su documento oficial no se ha verificado, así que no puede leer la evidencia de ningún encuentro real. Proponer un caso no lee evidencia.',
    'This programme declares no competency.': 'Este programa no declara ninguna competencia.',
    'Programme': 'Programa',
    'Competency': 'Competencia',
    'New value': 'Valor nuevo',
    'Training level': 'Nivel de formación',
    'Clinical family': 'Familia clínica',
    'Template': 'Plantilla',
    'does not anchor': 'no se ancla',
    'anchoring not read': 'el anclaje no se leyó',
    # La lectura del marco curricular (`curricular_framework_screen.py`, `TD-502`): la declaración de un programa,
    # nunca la evidencia de un encuentro ni un juicio sobre nadie.
    'Curricular framework (faculty reading)': 'Marco curricular (lectura docente)',
    'What a programme declares, read from its own declaration: no encounter is read, nobody is judged and '
    'nothing is scored. No framework is approved as an assessment instrument, and none of this authorizes use '
    'with residents.':
        'Lo que un programa declara, leído de su propia declaración: no se lee ningún encuentro, no se juzga a '
        'nadie y no se puntúa nada. Ningún marco está aprobado como instrumento de evaluación, y nada de esto '
        'autoriza el uso con residentes.',
    'No programme is declared.': 'No hay ningún programa declarado.',
    'Programme': 'Programa',
    'Document state: {state}.': 'Estado del documento: {state}.',
    'Official document': 'Documento oficial',
    'Organization': 'Organización',
    'Version': 'Versión',
    'Verified on': 'Verificado el',
    'This framework is provisional: its official document has not been obtained and verified, so it cannot read '
    'the evidence of any real encounter. The registry and the reading layer both refuse it.':
        'Este marco es provisional: su documento oficial no se ha obtenido ni verificado, así que no puede leer '
        'la evidencia de ningún encuentro real. Lo rechazan el registro y la capa de lectura.',
    'What is counted': 'Qué se cuenta',
    'How many': 'Cuántos',
    'Competencies declared': 'Competencias declaradas',
    'Observable behaviors': 'Comportamientos observables',
    'Behaviors a record field carries': 'Comportamientos que un campo del registro lleva',
    'Behaviors no field carries yet': 'Comportamientos que ningún campo lleva todavía',
    'Approval: {approval}. {why}': 'Aprobación: {approval}. {why}',
    'Declared use: {scope}.': 'Uso declarado: {scope}.',
    'Competency': 'Competencia',
    'Behavior': 'Comportamiento',
    'Where its evidence would be recorded': 'Dónde quedaría registrada su evidencia',
    'Declared gap': 'Hueco declarado',
    'no field carries it yet': 'ningún campo lo lleva todavía',
    'A behavior with no field is a declared gap, never a finding about a person: nobody is measured here. '
    'Adding a specialty costs one declaration in the registry; no module of the engine branches by specialty.':
        'Un comportamiento sin campo es un hueco declarado, nunca un hallazgo sobre una persona: aquí no se mide '
        'a nadie. Agregar una especialidad cuesta una declaración en el registro; ningún módulo del motor '
        'ramifica por especialidad.',
    'The certified arrival rule anchored this template when it was read on {date}. It is a dated reading of a '
    'sealed record, not a live one.':
        'La regla certificada del arribo ancló esta plantilla cuando se leyó el {date}. Es una lectura fechada de '
        'un registro sellado, no una lectura viva.',
    'The certified arrival rule anchors this template.':
        'La regla certificada del arribo ancla esta plantilla.',
    'The certified arrival rule did not anchor this template when it was read on {date}: {why}. It is a dated '
    'reading of a sealed record, not a live one.':
        'La regla certificada del arribo no ancló esta plantilla cuando se leyó el {date}: {why}. Es una lectura '
        'fechada de un registro sellado, no una lectura viva.',
    'The certified arrival rule does not anchor this template: {why}.':
        'La regla certificada del arribo no ancla esta plantilla: {why}.',
    'Whether this template anchors was not read from here: this screen does not reach the common core. '
    'The development harness reads it.':
        'Si esta plantilla se ancla no se leyó desde aquí: esta pantalla no alcanza el núcleo común. '
        'Lo lee el arnés de desarrollo.',
    'This template does not anchor, and step 4 says why. Another template of the same family may anchor.':
        'Esta plantilla no se ancla, y el paso 4 dice por qué. Otra plantilla de la misma familia puede anclarse.',
    'Identifier for the draft': 'Identificador del borrador',
    'Build the draft': 'Construir el borrador',
    'The draft could not be built: {v0}': 'No se pudo construir el borrador: {v0}',
    '**1 · Generated.** The declarative skeleton, from a declared template.':
        '**1 · Generado.** El esqueleto declarativo, a partir de una plantilla declarada.',
    'Template: {v0}': 'Plantilla: {v0}',
    '**2 · Reviewed.** What is missing and what was inherited, which are not the same thing.':
        '**2 · Revisado.** Lo que falta y lo que se heredó, que no son la misma cosa.',
    'What is missing': 'Qué falta',
    'Who writes it': 'Quién lo escribe',
    'A person, never a model': 'Una persona, nunca un modelo',
    'It came from the template': 'Viene de la plantilla',
    'Value to change': 'Valor que cambiar',
    '**3 · Modified.** Every change, with the value it had before.':
        '**3 · Modificado.** Cada cambio, con el valor que tenía antes.',
    'That value is not in the case: {v0}': 'Ese valor no está en el caso: {v0}',
    '**4 · Probed.** Whether the shape of the skeleton allows anchoring and running it.':
        '**4 · Probado.** Si la forma del esqueleto permite anclarlo y correrlo.',
    'The skeleton can be anchored. Its narrative is still missing and a person writes it.':
        'El esqueleto se puede anclar. Su narrativa sigue faltando y la escribe una persona.',
    'The skeleton cannot be anchored yet, and this is why.':
        'El esqueleto todavía no se puede anclar, y éste es el motivo.',
    'Still to be written by a person: {v0}': 'Falta que lo escriba una persona: {v0}',
    # La décima etapa de la ruta de demostración docente (FD-CURR4-01): la lectura curricular de un encuentro de
    # DESARROLLO, nunca del de un residente. Lo que el marco declara de sí mismo se dice en el idioma del lector;
    # lo que el encuentro guardó se muestra como se guardó.
    'Faculty demonstration · development encounters':
        'Demostración docente · encuentros de desarrollo',
    'The experimental demonstration route, on development encounters only. No resident\'s encounter is read here, nothing is assessed, and nothing is saved.':
        'La ruta experimental de demostración, sólo sobre encuentros de desarrollo. Aquí no se lee el encuentro de ningún residente, no se evalúa nada y no se guarda nada.',
    'There are no finished development encounters to demonstrate.':
        'No hay encuentros de desarrollo terminados que demostrar.',
    'This is not a development encounter, so it is not read here.':
        'Éste no es un encuentro de desarrollo, así que aquí no se lee.',
    'No faculty decision has declared a demonstration scope for this framework.':
        'Ninguna decisión docente ha declarado un alcance de demostración para este marco.',
    'This framework\'s curricular document was not verified.':
        'El documento curricular de este marco no fue verificado.',
    'This encounter recorded no decisions, so it has no Management Trace to read.':
        'Este encuentro no registró decisiones, así que no tiene Management Trace que leer.',
    'Development encounter': 'Encuentro de desarrollo',
    # La lectura de la ruta de los valores de la cabecera (AF12): qué motor produce cada uno. Es una lectura de
    # desarrollo dentro de la misma demostración y no cambia nada de lo que ve el residente.
    'Which engine produces each value on the bedside header':
        'Qué motor produce cada valor de la cabecera',
    'Measured on a real encounter by its test, not declared here. Four values are painted; of those, the pressure is the only one that goes through the provenance view, and even that one is shown without an engine mark. The distinction is in the route, not in what the header says.':
        'Medido sobre un encuentro real por su prueba, no declarado aquí. Se pintan cuatro valores; de ellos, la presión es el único que pasa por la vista de procedencia, y aun ése se muestra sin marca de motor. La distinción está en la ruta, no en lo que la cabecera dice.',
    'Value': 'Valor',
    'Where it comes from': 'De dónde sale',
    'What the screen shows': 'Qué muestra la pantalla',
    'physiology_view.pressure_from, asked for by this reader\'s name':
        'physiology_view.pressure_from, pedido por el nombre de este lector',
    'the observable, directly': 'el observable, directo',
    'the number the legacy engine left written': 'el número que el motor heredado dejó escrito',
    'the number, with no engine mark: the view does not rewrite the legacy engine\'s provenance, and the adapter only marks with its switch on':
        'el número, sin marca de motor: la vista no reescribe la procedencia del heredado, y el adaptador sólo marca con su interruptor encendido',
    'Curricular reading · faculty demonstration (development)':
        'Lectura curricular · demostración docente (desarrollo)',
    'A reading of this encounter\'s recorded Management Trace against a declared curricular framework. It is evidence, not a judgement: it says where the record has something for each criterion and where it has nothing, and nothing more.':
        'Una lectura del Management Trace registrado de este encuentro frente a un marco curricular declarado. Es evidencia, no un juicio: dice dónde el registro tiene algo para cada criterio y dónde no tiene nada, y nada más.',
    'It is not an assessment and not a score. No competency is decided here, nothing is ranked, and an absence of evidence is not a shortcoming: a criterion the record cannot carry is listed apart, because a behaviour nothing can observe was not a behaviour that was absent.':
        'No es una evaluación ni un puntaje. Aquí no se decide ninguna competencia, no se ordena nada por mérito, y una ausencia de evidencia no es una carencia: un criterio que el registro no puede llevar se lista aparte, porque un comportamiento que nada puede observar no es un comportamiento que estuvo ausente.',
    'This framework is NOT approved as a formative reading framework and NOT approved as an instrument of competence assessment. What a faculty decision did authorize is development work and faculty demonstrations, on encounters that are not a resident\'s.':
        'Este marco NO está aprobado como marco de lectura formativa ni como instrumento de evaluación de competencia. Lo que una decisión docente sí autorizó es trabajo de desarrollo y demostraciones docentes, sobre encuentros que no son de un residente.',
    'No language model takes part in this reading: no call, no key, no provider.':
        'Ningún modelo de lenguaje participa en esta lectura: ni llamada, ni clave, ni proveedor.',
    # La barrera del intento activo único (`TD-440`). Su español queda aquí porque la cadena vive en una pantalla;
    # que la aplicación muestre los `AccountError` con `st.error(str(exc))`, sin pasar por el catálogo, es un hueco
    # medido y declarado aparte: traducir la cadena no hace, por sí solo, que el residente la lea en español.
    'Your account has more than one open encounter, which should not be possible. Ask a faculty member to close the extra one before continuing.':
        'Tu cuenta tiene más de un encuentro abierto, y eso no debería ser posible. Pide a una persona docente que cierre el sobrante antes de continuar.',
    'Framework': 'Marco',

    # TD-479: los mensajes de `AccountError` que una persona alcanza en operación NORMAL. Medidos, no supuestos:
    # 36 mensajes únicos se levantan en `account_store.py`, de los cuales 26 son alcanzables sin que el despliegue
    # esté mal configurado. Los otros 10 son de configuración —PostgreSQL, la base, la vida de la sesión, el hash
    # del administrador— y quedan declarados como exentos en `test_account_messages_speak_the_readers_language.py`,
    # no traducidos en silencio. La redacción en español la propone esta línea y **no la ha revisado una persona
    # docente**: el mecanismo está verificado, el texto queda a su revisión.
    'Use a password between 12 and 1,024 characters.':
        'Usa una contraseña de entre 12 y 1.024 caracteres.',
    'Use 3–80 letters, numbers, or . _ @ + - for the username.':
        'Usa entre 3 y 80 letras, números o . _ @ + - para el nombre de usuario.',
    'An encounter record must be an object.': 'El registro de un encuentro tiene que ser un objeto.',
    'The encounter record is too large to save.': 'El registro del encuentro es demasiado grande para guardarlo.',
    'The encounter record contains unsupported values.':
        'El registro del encuentro contiene valores que no se admiten.',
    'Choose a valid account role.': 'Elige un rol de cuenta válido.',
    'The training year must be 1, 2, or 3.': 'El año de formación tiene que ser 1, 2 o 3.',
    'A resident needs a training year.': 'Un residente necesita un año de formación.',
    'Please sign in again.': 'Vuelve a iniciar sesión.',
    'Your account does not have permission for this action.':
        'Tu cuenta no tiene permiso para esta acción.',
    'The invitation is invalid, expired, or already used.':
        'La invitación no es válida, ha caducado o ya se usó.',
    'The assigned challenge is invalid.': 'El reto asignado no es válido.',
    'The encounter status is invalid.': 'El estado del encuentro no es válido.',
    'The encounter revision is invalid.': 'La revisión del encuentro no es válida.',
    'That username is already registered.': 'Ese nombre de usuario ya está registrado.',
    'The account was not found.': 'No se encontró la cuenta.',
    'The account status is invalid.': 'El estado de la cuenta no es válido.',
    'The current password is incorrect.': 'La contraseña actual no es correcta.',
    'Generation diagnostics require an administrator account.':
        'El diagnóstico de generación requiere una cuenta de administración.',
    'The encounter was not found or is not available to your account.':
        'No se encontró el encuentro, o no está disponible para tu cuenta.',
    'A closed encounter is read-only and cannot be reopened or changed.':
        'Un encuentro cerrado es de sólo lectura: no se puede reabrir ni modificar.',
    'This encounter changed in another session. Reload it before continuing.':
        'Este encuentro cambió en otra sesión. Vuelve a cargarlo antes de continuar.',
    'Keep at least one active administrator.': 'Deja al menos una cuenta de administración activa.',
    'Faculty sandbox access requires a faculty account.':
        'El entorno de prueba docente requiere una cuenta docente.',
    'This challenge has not been assigned to your training stage.':
        'Este reto no está asignado a tu nivel de formación.',
    'use scope declared by': 'alcance de uso declarado por',
    'This encounter\'s record cannot be read against a curricular framework.':
        'El registro de este encuentro no puede leerse frente a un marco curricular.',
    'What this curriculum asks for and this record cannot carry, listed apart:':
        'Lo que este currículo pide y este registro no puede llevar, listado aparte:',
    'The record has evidence for this criterion': 'El registro tiene evidencia para este criterio',
    'The record has nothing for this criterion': 'El registro no tiene nada para este criterio',
    'The simulator decided this step, so no conduct is read from it':
        'El simulador decidió este paso, así que de él no se lee ninguna conducta',
    'What it asks': 'Qué pregunta',
    'In this record': 'En este registro',
    'Minutes with evidence': 'Minutos con evidencia',
}
TABLES = {"es": ES}
