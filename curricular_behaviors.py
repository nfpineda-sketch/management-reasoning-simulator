"""FD-CT-18: from a field of evidence to the OBSERVABLE BEHAVIOR itself, and the four things a record can say.

WHERE THIS SITS. ``curricular_sources`` binds a curriculum's *evidence fields* to the fields of a Management
Trace. That is coarse: a challenge's three observable behaviors share those fields, so they shared one answer.
This layer binds each **behavior** on its own and says, for each one, which of four things the evidence supports:

    OBSERVED                            the record carries evidence of this behavior
    NOT_OBSERVED_WITH_OPPORTUNITY       the encounter offered the chance and the record carries nothing
    NOT_ASSESSABLE_IN_THIS_ENCOUNTER    this encounter could not show it (no opportunity, or the simulator decided)
    INSUFFICIENT_INFORMATION            the runtime recorded nothing where the evidence would be

**None of the four is a score, a level or a judgment of competence.** They are what the record can support, and a
person decides what it means. "Not observed" is not "did it badly"; "not assessable" is about the encounter, not
the resident; "insufficient information" is about the runtime.

WHAT IS REUSED, NOT REBUILT.

* The behaviors are ``competency_mapping.CHALLENGE_MAPPINGS[...]["observable_behaviors"]``, read as they are.
* **Whether the encounter offered the opportunity** is not decided here: it is
  ``observation_opportunities.resolve``, the repository's own gate, taken from the declaration frozen WITH the
  encounter (DF-1, 2026-09-27), with its own rule and note.
* The reading of the record is ``curricular_view``'s, with its absences kept apart.
* That **the reflection is not conduct** is the repository's own rule too
  (``competency_mapping.objective_evidence_is_eligible``: "new reasoning observations must cite a real decision,
  not reflection alone"). Here it becomes explicit: reflection evidence is a SEPARATE source, carried beside the
  encounter's conduct and never merged into it.

WHAT THIS MODULE DECLARES, and is open to review: the lexicon that maps the curriculum's own words to the fields
of the record (``BEHAVIOR_LEXICON``). It is deterministic and inspectable -- every binding reports which phrases
matched -- and a behavior no phrase matches is reported as **not bound**, never guessed. The whole table is
``PROPOSED_NOT_APPROVED`` until a faculty decision says otherwise.

AND, since 2026-12-21, WHY each remaining gap is a gap (``DECLARED_GAPS``). A gap used to answer "no field is bound
to it yet", which tells the person who has to decide nothing at all. Each one now says which of three different
problems it is -- its evidence would be in the post-encounter reflection, or the encounter supplies the material
and the record carries no field for it, or nothing is declared yet -- where that answer was read from in this
repository, and what would close it. **Closing a gap is still never done by widening a phrase**: every phrase
ADDED to close one matches exactly one behavior of the curriculum, and a test measures that phrase by phrase.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import curricular_view as cv

#: The four things the evidence can support. Not a scale, not an order, not a score.
OBSERVED = "OBSERVED"
NOT_OBSERVED_WITH_OPPORTUNITY = "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY"
NOT_ASSESSABLE = "NOT_ASSESSABLE_IN_THIS_ENCOUNTER"
INSUFFICIENT = "INSUFFICIENT_INFORMATION"
STATES = (OBSERVED, NOT_OBSERVED_WITH_OPPORTUNITY, NOT_ASSESSABLE, INSUFFICIENT)

#: What each one means, in the words a reader needs beside it. Shown with the state, always.
STATE_MEANING = {
    OBSERVED: "The record of this encounter carries evidence of this behavior. It does not say it was done well.",
    NOT_OBSERVED_WITH_OPPORTUNITY: ("The encounter offered a chance to show this and the record carries nothing. "
                                    "It is not a finding about the resident's ability."),
    NOT_ASSESSABLE: ("This encounter could not show it: it offered no opportunity, or the simulator decided what "
                     "happened there. It says nothing about the resident."),
    INSUFFICIENT: ("The runtime recorded nothing where this evidence would be -- an older encounter, or a field "
                   "that did not exist yet. It is not an absence of conduct."),
}

#: Where the evidence of a behavior comes from. The two are never mixed.
DURING_THE_ENCOUNTER = "CONDUCT_DURING_THE_ENCOUNTER"
AFTER_THE_ENCOUNTER = "REFLECTION_AFTER_THE_ENCOUNTER"

#: Until a faculty decision says otherwise.
PROPOSED = "PROPOSED_NOT_APPROVED"

#: The lexicon: the curriculum's OWN words, and the fields of the record where that evidence can be. Declared in
#: one place, applied the same way to every behavior, and reported with the phrases that matched.
BEHAVIOR_LEXICON: tuple = (
    (("working model", "explanation", "explains the proposed contribution", "states what they", "representation",
      "second explanation", "unexplained"), ("reasoning.problem_representation",)),
    (("priority", "priorities", "comes first", "first action", "next management decision",
      "additional management needs"), ("priority",)),
    (("expect", "benefit", "harm", "intended effect"), ("expected_by_resident",)),
    (("reassess", "monitored", "observation should end", "escalation", "when to", "interval",
      "further observation"), ("reassessment.resident", "reassessment.timing")),
    (("observed response", "actual response", "compares the observed", "response, in", "what followed",
      "observed change"), ("observed.changes", "observed.events")),
    (("orders", "action with", "intervention", "treatment given", "action directed at",
      "independent assessment", "corroboration"), ("action.orders",)),
    # 2026-12-21: the four entries below close four of the eight gaps of the Emergency Medicine framework, and
    # each one closes it the only way this layer may -- by naming a slot of the record that ALREADY exists and
    # that the lexicon had never read. Nothing was loosened: every phrase added here matches exactly ONE behavior
    # of the whole curriculum (a test measures it), so no behavior became bound by widening another's words.
    #
    # ``reasoning.rationale`` is the resident's own justification, recorded for every decision since the record
    # existed and shown on the page as "Rationale" -- and no entry of this lexicon read it. A behavior whose own
    # words ask for a JUSTIFICATION ("justifies ...", "... using clinical evidence") belongs to that slot.
    (("justif", "using clinical evidence", "in consideration"), ("reasoning.rationale",)),
    # ``reasoning.preservation_goal`` is the constraint the resident states explicitly and the application keeps
    # apart from the improvement they want ("while preserving X", "without compromising X"), so it is bound by THOSE
    # words and not by a bare "protect".
    #
    # 2026-12-27 (`TD-497`), resuelto por contexto y por el comportamiento observable. Las dos líneas paralelas
    # leyeron «protects …» en ranuras distintas, y hay **un solo** comportamiento en todo el currículo que contiene
    # la palabra: `R2-04 · "Protects immediate patient needs while working through uncertainty."` Leído como lo que
    # pide: el residente **actúa** sobre lo que está en juego **mientras** el diagnóstico sigue abierto. Lo que eso
    # deja ver es una **prioridad** que nombra la necesidad inmediata y unas **órdenes** que la atienden antes de
    # resolver la incertidumbre; no es una restricción declarada del tipo «sin comprometer X», que es de lo que vive
    # `preservation_goal`. Ligarlo ahí habría dado por observado un comportamiento desde una casilla en la que el
    # residente no dijo nada de esto: **inferir evidencia donde no la hay**, que es peor que no contarla.
    #
    # Así que el prefijo ancho se retira y cada lectura queda en su sitio: la de `R2-04`, abajo, en prioridad y
    # orden; y `preservation_goal`, ligada por sus propias palabras. Hoy ningún comportamiento del currículo las usa,
    # y eso se dice en vez de taparlo con una palabra que significa otra cosa.
    # 2026-12-28 (`CT-2`): el traspaso que el encuentro entrega llega ahora al registro, asi que el lexico puede
    # nombrarlo. Va como CONTEXTO y no como evidencia: el comportamiento pide que el residente SEPARE la
    # interpretacion de las observaciones, y la frase del traspaso es lo que recibio, no lo que concluyo. Por eso
    # `R1-07.b1` sigue sin estar `bound` y su hueco sigue declarado, con la razon corregida. La palabra casa con
    # exactamente UN comportamiento de todo el curriculo, medido.
    # 2026-12-28 (`TD-525`): de las TRES entradas que el 2026-12-20 (`a6511f2`, «Linea 3: huecos de vocabulario
    # resueltos») aprobo y que la integracion posterior dejo fuera, aqui se restaura UNA, verbatim: la de las
    # alternativas consecuentes. Medido, no cambia ningun comportamiento de Urgencia --su efecto es sobre el
    # comportamiento candidato de Interna y sobre el censo de capacidades-- y ninguna fuente la contradice.
    # Las otras dos, («immediate response», «resolution of the patient») y («remaining abnormalities», «could
    # recur»), NO se restauran, porque hay una CONTRADICCION entre dos fuentes y elegir en silencio no corresponde:
    # ligan exactamente los dos comportamientos de `R1-06` cuyo `DECLARED_GAPS` --escrito un dia DESPUES, el
    # 2026-12-21-- declara que esa ligadura es justo la lectura gruesa que esta capa existe para reemplazar
    # («Binding it to the reassessment the resident already names would make it indistinguishable from R1-06's third
    # behavior»). Queda como decision docente pendiente: `TD-531`.
    (("alternatives", "consequential alternatives"), ("reasoning.problem_representation",)),
    (("handover",), ("context.handover.interpretation",)),
    # `CT-3`, 2026-12-28: el material del contexto de caso reciente llega al registro; igual que el traspaso, es
    # CONTEXTO y ligar un comportamiento a el no lo vuelve observado. Las palabras son las que el PROPIO curriculo
    # usa para nombrarlo (`encounter_framing.ELEMENT_WORDS[RECENT_CASE_CONTEXT]`), no palabras sueltas: `_match`
    # casa por CUALQUIERA de las palabras de una entrada, asi que una entrada de palabras sueltas como
    # («recent», «shift») ligaria medio curriculo. Medido: estas dos frases casan con exactamente un comportamiento.
    (("recent-case context", "recent case context"), ("context.recent_cases",)),
    (("while preserving", "without compromising"), ("reasoning.preservation_goal",)),
    # What a finding explains and what it leaves UNRESOLVED is the working model, exactly as "the explanation does
    # not cover" already is.
    (("unresolved", "finding explains"), ("reasoning.problem_representation",)),
    # INTEGRATING several observations is the resident's own explanation; the observations themselves are what the
    # encounter put in front of them, so they travel as CONTEXT and are never evidence of the resident's conduct.
    (("integrat",), ("reasoning.problem_representation", "available_information.visible_at_the_decision")),

    # 2026-12-27 (`TD-497`), la consolidación de las dos líneas, resuelta MIRANDO lo que cada frase haría.
    #
    # `clinical-encounter-v0.13` anadio seis entradas el 2026-12-20 y esta linea cuatro el 2026-12-21. De las seis,
    # **ninguna entra**, y el motivo no es de estilo: al medirlas, ligaban comportamientos a ranuras que esta capa ya
    # habia analizado y descartado POR ESCRITO en el hueco declarado de cada uno.
    #
    #  · «immediate response» / «resolution of the patient» ligaban `R1-06·b1` a `reassessment.resident`, y su hueco
    #    dice que lo que haria falta es «una casilla donde el residente diga que resolvio la respuesta y que no».
    #  · «remaining abnormalities» / «could recur» ligaban `R1-06·b2` a la reevaluacion, y su hueco lo prohibe con
    #    todas las letras: «ligarlo a la reevaluacion que el residente ya nombra lo volveria indistinguible del
    #    tercer comportamiento de R1-06, que es la lectura gruesa que esta capa existe para reemplazar».
    #  · «alternatives» anadia `reasoning.problem_representation` a `R2-04·b2`, ya ligado a `reasoning.rationale` por
    #    sus propias palabras: ensanchar de donde se lee la evidencia sin que nadie lo decidiera.
    #
    # Las tres habrian **inferido evidencia donde no la hay**, que es peor que contar un hueco. Los dos huecos de
    # `R1-06` siguen declarados, con su clase y con lo que los cerraria, y eso sigue siendo una decision docente.
    # prioridad que el residente fija y en lo que ordena, no en una restricción que no enunció.
    (("protects immediate patient needs", "working through uncertainty"), ("priority", "action.orders")),
)

#: Why a behavior that NOTHING of the record binds is unbound. Declared one by one, with where the answer is read
#: from and what would close it -- never a blanket "no field is bound to it", which says nothing to the person who
#: has to decide. The three classes are NOT degrees of one scale: they are three different problems.
GAP_REFLECTION = "ITS_EVIDENCE_WOULD_BE_IN_THE_POST_ENCOUNTER_REFLECTION"
GAP_AUTHORED_FRAMING = "THE_ENCOUNTER_SUPPLIES_IT_AND_THE_RECORD_CARRIES_NO_FIELD_FOR_IT"
GAP_NOT_DECLARED = "NOTHING_IS_DECLARED_FOR_IT_YET"
GAP_CLASSES = (GAP_REFLECTION, GAP_AUTHORED_FRAMING, GAP_NOT_DECLARED)

#: 2026-12-28 (`TD-556`): LA VINCULACIÓN ESPECÍFICA DE LA REFLEXIÓN, y la medición que la acotó a una sola.
#:
#: Los dos huecos de `R1-06` son de clase `GAP_REFLECTION` y los dos citan una pregunta del catálogo
#: (`cognitive_catalog.BIAS_CHALLENGES['R1-06']['debrief_questions']`) como el sitio donde estaría su evidencia. Al
#: medirlo salió algo que ninguno de los dos decía: **las preguntas del catálogo no son las que la revisión
#: pregunta**. El encuentro pregunta las cuatro de `app.REVIEW_RESPONSE_FIELDS`, y de esas cuatro:
#:
#:  · `R1-06·b2` SÍ tiene una, y una sola. El catálogo pide «What findings would prompt further treatment or
#:    observation?» y la revisión pregunta «What finding or threshold should influence your next priority?»: las dos
#:    piden **un hallazgo que obligaría a hacer algo más**. Es la única de las cuatro que lo pide, así que la
#:    vinculación es específica y se puede defender mirando las dos frases una al lado de la otra;
#:  · `R1-06·b1` NO tiene ninguna. Pide lo que la respuesta inicial resolvió y lo que dejó sin resolver, y ninguna
#:    de las cuatro lo pregunta; la más cercana, `working_model_update`, pregunta cómo cambió el modelo, que no es lo
#:    mismo. Ligarla ahí habría sido inferir evidencia donde no la hay. Su hueco queda, con la razón **corregida**:
#:    no es que la reflexión no pueda leerse, es que **nadie le pregunta esto**.
#:
#: Y lo que esta vinculación es: **evidencia de comprensión expresada después**, nunca conducta. No cambia el estado
#: del comportamiento, no sube el conteo de `OBSERVED` y no cierra el hueco: lo que hace es que la persona que lee
#: vea las palabras del residente sobre exactamente eso, con su fuente y con la decisión de la que hablan, en vez de
#: un hueco mudo. El mandato pidió una vinculación «específica y defendible aunque baje la cobertura»; medida, la
#: cobertura de conducta **no se mueve**, porque esto no es conducta.
REFLECTION_BINDINGS: dict = {
    "R1-06·b2": {
        "field": "priority_trigger",
        "catalog_question": "What findings would prompt further treatment or observation?",
        "review_question": "What finding or threshold should influence your next priority?",
        "why_this_one": ("Both ask for a finding that would oblige further action, and it is the only one of the "
                         "four review questions that asks for one."),
        "is": "EVIDENCE_OF_UNDERSTANDING_EXPRESSED_AFTER_THE_ENCOUNTER",
        "is_not": "EVIDENCE_OF_THE_RESIDENTS_CONDUCT_DURING_THE_ENCOUNTER",
        "changes_the_state": False,
    },
}

#: Por qué un comportamiento de clase `GAP_REFLECTION` NO recibe vinculación. Dicho uno por uno, igual que los huecos.
NO_REFLECTION_BINDING: dict = {
    "R1-06·b1": ("None of the four questions the review asks is this one: it asks what the initial response settled "
                 "and what it did not, and the nearest, `working_model_update`, asks how the model changed, which is "
                 "a different question. Binding it there would infer evidence where there is none. What would close "
                 "it is a question that asks it -- and `retrospective_capture` (RC-1) already asks something very "
                 "close, gated off by default: 'What did you observe after your last order, and how does it compare "
                 "with what you had said would happen?'"),
}


def reflection_evidence_for(behavior_id: str, record: Mapping | None) -> dict | None:
    """Las palabras que el residente escribió en la pregunta que este comportamiento tiene vinculada, o `None`.

    Siempre bajo `AFTER_THE_ENCOUNTER`, nunca como conducta, y declarando a qué decisión pertenecen por el
    identificador que el propio intento guarda. Una lectura nunca escribe.
    """
    binding = REFLECTION_BINDINGS.get(str(behavior_id))
    if not binding or record is None:
        return None
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    answers = dict(session.get("precomparison_decision_review") or {})
    found = []
    for decision, value in sorted(answers.items()):
        if not isinstance(value, Mapping):
            # El intento no siempre guarda por campo; decir a qué pregunta responde ESO sería adivinarlo (`TD-331`).
            continue
        words = str(value.get(binding["field"]) or "").strip()
        if words:
            found.append({"decision": str(decision), "words": words, "field": binding["field"]})
    if not found:
        return None
    return {"source": AFTER_THE_ENCOUNTER, "binding": dict(binding), "answers": tuple(found),
            "what_this_is_not": ("Evidence of what the resident DID during the encounter. It is what they expressed "
                                 "afterwards about it, and it leaves the behavior's state exactly as it was.")}


DECLARED_GAPS: dict = {
    "R1-06·b1": {
        "class": GAP_REFLECTION,
        "why": ("The record carries what the resident said about the decision they were taking: the six slots of "
                "the encounter. None of them is a statement that the patient's needs are, or are not, resolved. "
                "This encounter asks for that distinction AFTER it closes."),
        "source": ("cognitive_catalog.BIAS_CHALLENGES['R1-06']['debrief_questions'][0]: 'What did the initial "
                   "response explain, and what remained uncertain?'"),
        "what_would_close_it": ("Either a slot of the encounter where the resident states what the response "
                               "settled and what it did not, or a faculty decision that the reflection may be "
                               "read for this behavior -- which it may not be today, because reflection is never "
                               "read as conduct."),
        # 2026-12-28 (`TD-556`): al buscarle vinculación específica salió que la razón de arriba, siendo cierta, no
        # es la que manda. Aunque una decisión docente permitiera leer la reflexión, esta evidencia seguiría sin
        # aparecer: **ninguna de las cuatro preguntas que la revisión hace es ésta** (`NO_REFLECTION_BINDING`). El
        # hueco se mantiene, y lo que lo cerraría es más preciso de lo que decía: una pregunta que lo pregunte.
        "and_also": ("Measured: none of the four questions `app.REVIEW_RESPONSE_FIELDS` asks is this one, so the "
                     "reflection would not carry it either. See `NO_REFLECTION_BINDING['R1-06\u00b7b1']`."),
    },
    "R1-06·b2": {
        "class": GAP_REFLECTION,
        "why": ("The re-check itself can reach the record as an order, but what the resident says COULD RECUR has "
                "no slot in it: a recurrence is about a time after the decision, and every slot of the record "
                "belongs to the decision being taken."),
        "source": ("cognitive_catalog.BIAS_CHALLENGES['R1-06']['debrief_questions'][2]: 'What findings would "
                   "prompt further treatment or observation?'"),
        "what_would_close_it": ("A slot where the resident names what could recur, or the same faculty decision "
                               "about reading the reflection. Binding it to the reassessment the resident already "
                               "names would make it indistinguishable from R1-06's third behavior, which is the "
                               "coarse reading this layer exists to replace."),
        # 2026-12-28 (`TD-556`): este sí recibió vinculación específica, y a una sola pregunta: `priority_trigger`,
        # la única de las cuatro que pide un hallazgo que obligaría a hacer algo más, que es exactamente lo que el
        # catálogo pide para este comportamiento. La vinculación **no cierra el hueco** y **no cambia el estado**:
        # es evidencia de comprensión expresada después, en su propio campo (`REFLECTION_BINDINGS`).
        "and_also": ("The reflection now carries a specific binding for this behavior -- `priority_trigger` -- which "
                     "a reader sees beside the gap. It is evidence of understanding expressed afterwards, it is not "
                     "conduct, and the behavior's state is unchanged."),
    },
    "R1-07·b1": {
        "class": GAP_AUTHORED_FRAMING,
        "why": ("HALF of this gap closed on 2026-12-28 with reader version CT-2, and the half that is left is a "
                "different problem from the one this gap used to name. What closed: the handover impression six "
                "catalogued cases append to the presentation now REACHES the record, with AUTHORED provenance, "
                "recovered from the bank by the case the attempt already keeps, and the lexicon names it at "
                "`context.handover.interpretation`, so what the resident was handed can at last be seen beside what "
                "they said. What is left: that path is CONTEXT, what the encounter produced, and this behavior asks "
                "the resident to SEPARATE the interpretation from the observations -- which is their own conduct. "
                "No slot of the record carries the resident SAYING they set the handover aside, so the behavior is "
                "still not bound and this encounter still cannot show it."),
        "source": ("encounter_framing.handover_impression_of, read from the case bank itself; "
                   "clinical_trace_view.clinical_context_of; curricular_behaviors.CONTEXT_PREFIXES"),
        "what_would_close_it": ("A place in the encounter where the resident says what they made of the handover, "
                               "which is a NEW FIELD of the encounter and not only a new record version: CT-2 "
                               "arrived and closed only the material half. Adding that field is a faculty and "
                               "architecture decision, and it is not taken here."),
    },
    "R2-03·b2": {
        "class": GAP_AUTHORED_FRAMING,
        "why": ("HALF of this gap closed on 2026-12-28 with reader version CT-3, and what this entry used to say was "
                "MEASURABLY WRONG: it claimed the context is indexed by cognitive bias and would need the encounter "
                "to RETAIN something. The bias is declared by the CHALLENGE, and `challenge_id` is exactly what the "
                "attempt already keeps, so the chain `challenge_id` -> `bias_id` -> prime text is complete with no "
                "retention at all -- the same shape as the handover, not a different gap. It is the SECOND declared "
                "reason in this table whose claim fell when it was measured. What closed: the one sentence of a "
                "simulated shift that `R2-03` prefixes to the presentation now REACHES the record, with AUTHORED "
                "provenance, and the lexicon names it at `context.recent_cases`. What is left: that path is CONTEXT, "
                "what the encounter OFFERED, and this behavior asks whether the resident WEIGHED it -- which is their "
                "own conduct. No slot carries the resident saying so, so the behavior is still not bound."),
        "source": ("encounter_framing.recent_case_context_of, derived from cognitive_catalog.BIAS_CHALLENGES and "
                   "BIAS_CONTEXTS by the challenge the attempt already keeps; "
                   "clinical_trace_view.clinical_context_of; curricular_behaviors.CONTEXT_PREFIXES"),
        "what_would_close_it": ("A place in the encounter where the resident says what they made of that exposure, "
                               "which is a NEW FIELD of the encounter and not only a new record version: `CT-3` "
                               "arrived and closed only the material half, exactly as `CT-2` did for the handover. "
                               "Adding that field is a faculty and architecture decision, and it is not taken here."),
    },
}


def declared_gap(behavior_id: str) -> dict | None:
    """Why this behavior is unbound, as declared above -- or None when nothing is declared for it."""
    found = DECLARED_GAPS.get(str(behavior_id))
    return {**found, "behavior_id": str(behavior_id), "approval": PROPOSED} if found else None


#: Fields the ENCOUNTER produced, not the resident: the patient's response, the state, what was on the screen.
#: They are shown BESIDE a behavior as the context of a comparison, and they are never evidence that the resident
#: made that comparison -- reading them as conduct would attribute to a person what the simulator did.
#: Rutas que llevan lo que el ENCUENTRO produjo, nunca lo que la persona hizo. `context.` entro el 2026-12-28
#: con la version `CT-2`: el encuadre autorizado que el encuentro entrega es material, y ligar un
#: comportamiento a el no lo vuelve observado.
CONTEXT_PREFIXES = ("observed.", "state_before", "state_after", "available_information.", "context.")


def _is_context(path: str) -> bool:
    return any(str(path).startswith(prefix) for prefix in CONTEXT_PREFIXES)


class BehaviorBindingError(ValueError):
    """A behavior that cannot be bound as declared."""


def match(text: str) -> tuple:
    """(paths, phrases) for one behavior sentence, from the lexicon alone. Public: a programme bringing its own
    document binds its behaviors through the SAME lexicon as the curriculum this repository already holds."""
    return _match(text)


def _match(text: str) -> tuple:
    """(paths, phrases) for one behavior sentence, from the lexicon alone."""
    said = str(text or "").lower()
    paths, phrases = [], []
    for words, fields in BEHAVIOR_LEXICON:
        found = [word for word in words if word in said]
        if found:
            phrases += found
            paths += [path for path in fields if path not in paths]
    return tuple(paths), tuple(sorted(set(phrases)))


def bindings_of(challenge_id: str) -> list:
    """Every observable behavior of one challenge, bound to the fields of the record, with its own evidence.

    A behavior no phrase of the lexicon matches is returned **not bound**, with no paths: it is a gap to review,
    never a behavior silently reported as absent.
    """
    import competency_mapping
    mapping = competency_mapping.CHALLENGE_MAPPINGS.get(str(challenge_id))
    if mapping is None:
        raise BehaviorBindingError(f"{challenge_id!r} has no declared observable behaviors")
    found = []
    for index, text in enumerate(mapping.get("observable_behaviors") or ()):
        paths, phrases = _match(text)
        for path in paths:
            if path not in cv.STEP_PATHS:                       # a lexicon entry that no longer names a field
                raise BehaviorBindingError(f"{challenge_id}: {path!r} is not a field of a trace step")
        evidence = [path for path in paths if not _is_context(path)]
        context = [path for path in paths if _is_context(path)]
        behavior_id = f"{challenge_id}·b{index + 1}"
        item = {"behavior_id": behavior_id, "behavior": str(text),
                # what can carry the RESIDENT's own evidence, and what the encounter produced around it
                "reads": evidence, "context": context, "matched_phrases": list(phrases),
                "bound": bool(evidence), "source": DURING_THE_ENCOUNTER, "approval": PROPOSED}
        if not evidence:
            # a gap travels with its own declared reason, so a reader never has to go looking for it
            item["declared_gap"] = declared_gap(behavior_id)
        found.append(item)
    return found


def reflection_of(record: Mapping | None) -> dict:
    """The resident's reflection AFTER the encounter, as a source of its own.

    It is read from the attempt, never from the Management Trace, and it is reported under its own source so that
    nothing can read it as conduct during the encounter. Its presence is evidence that they reflected; it is never
    evidence that they acted.

    ``answers`` counts the review PROMPTS that carry something, which is what it has always counted and what the
    attempt groups them by. Since 2026-12-22 the reading also says WHICH QUESTION each answer answers
    (``answers_by_question``, by the field the attempt stored it under), because the attempt marks the whole block
    ``retrospective: True`` and the block's four questions do not all ask about what already happened: two of them
    ask what would be done next. An undifferentiated count is therefore never, on its own, evidence that a
    retrospective comparison took place -- and a reading that needs the direction of each question takes it from
    the application's own declaration of them (``app.REVIEW_RESPONSE_FIELDS``), which is where the questions live.
    """
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    answers = dict(session.get("precomparison_decision_review") or {})
    plan = dict(session.get("adaptation_plan") or {})
    said = {key: value for key, value in answers.items() if value}
    by_question: dict = {}
    unnamed = 0
    for value in said.values():
        # The store does not always keep the answers by field: an attempt may carry a single string under the
        # identifier. Saying which question THAT one answers would be guessing it, so it is counted apart.
        if not isinstance(value, Mapping):
            unnamed += 1
            continue
        for field in value:
            if str(value.get(field) or "").strip():
                by_question[str(field)] = by_question.get(str(field), 0) + 1
    return {"source": AFTER_THE_ENCOUNTER, "present": bool(said or plan),
            "answers": len(said), "adaptation_plan": bool(plan),
            # which question each answer answers. The field is the link the attempt itself stored; this layer adds
            # no question of its own and classifies nothing about what the resident wrote under it.
            "answers_by_question": {field: by_question[field] for field in sorted(by_question)},
            "answers_the_attempt_stored_without_naming_a_question": unnamed,
            "the_block_flag_is_not_the_evidence": (
                "The attempt marks the whole decision_review block retrospective. That mark is of the BLOCK, not "
                "of each question: an answer to a question that asks what would be done next is a prospective "
                "statement, and counting it as evidence of a retrospective comparison would confuse two different "
                "moments. Which question each answer answers is above, field by field."),
            "what_it_is_not": ("Written after the encounter closed. It is not conduct during the encounter and is "
                               "never merged with it (competency_mapping.objective_evidence_is_eligible: a "
                               "reasoning observation cites a real decision, not reflection alone)."),
            "approval": PROPOSED}


def _evidence_for(trace: Mapping, paths: Sequence[str]) -> tuple:
    """(evidence, absences) across every step for these paths, through the curricular layer's own reading."""
    evidence, absences, limited = [], [], False
    for step in trace.get("steps") or ():
        for path in paths:
            found, gap = cv._evidence(step, path)
            if found:
                evidence.append({"step": step["n"], **found})
            elif gap:
                absences.append({"step": step["n"], **gap})
        if (step.get("limitations") or {}).get("value"):
            limited = True
    return evidence, absences, limited


def classify(trace: Mapping, binding: Mapping, *, opportunity: Mapping | None = None,
             record: Mapping | None = None,
             framing: Mapping | None = None) -> dict:
    """What the record supports for ONE behavior. One of four states, with why, and never a judgment.

    ``opportunity`` is ``observation_opportunities.resolve(...)`` for this challenge in this encounter, when the
    caller has it: this layer does not decide whether there was an opportunity, it reads that decision.
    """
    binding = dict(binding or {})
    offered = None if opportunity is None else bool(dict(opportunity).get("eligible"))
    answer = {"behavior_id": binding.get("behavior_id"), "behavior": binding.get("behavior"),
              "source": binding.get("source") or DURING_THE_ENCOUNTER, "reads": list(binding.get("reads") or ()),
              "context": list(binding.get("context") or ()),
              "opportunity": (None if opportunity is None
                              else {key: dict(opportunity).get(key) for key in ("state", "rule", "note")}),
              "approval": PROPOSED}
    if not binding.get("bound"):
        why = ("No field of a Management Trace is bound to it yet." if not binding.get("context") else
               "Only what the encounter produced is bound to it, which is never evidence of the resident's own "
               "conduct.")
        # When the gap is DECLARED, that declaration is the answer: it says which of the three problems this is,
        # where that was read from and what would close it. The generic sentence is kept beside it, never instead.
        gap = binding.get("declared_gap") or declared_gap(binding.get("behavior_id"))
        found = {**answer, "state": NOT_ASSESSABLE, "why": (gap["why"] if gap else why),
                 "declared_gap": gap, "gap_class": gap["class"] if gap else GAP_NOT_DECLARED,
                 "binding_note": why,
                 "meaning": STATE_MEANING[NOT_ASSESSABLE], "evidence": []}
        # For a gap whose material the ENCOUNTER supplies, say whether this encounter supplied it. It changes no
        # state -- the behavior is unobservable either way -- and it separates two different facts that looked the
        # same: "the record has no field for it" and "this encounter did not even put it in front of them".
        if gap and gap["class"] == GAP_AUTHORED_FRAMING and framing is not None:
            import encounter_framing
            found["encounter_framing"] = encounter_framing.supplied_for(
                framing, encounter_framing.element_named_in(binding.get("behavior") or ""))
        # Para un hueco de clase REFLECTION con vinculación específica, las palabras que el residente escribió en
        # esa pregunta, bajo su propia fuente. NO cambia el estado --sigue sin ser observable como conducta-- y por
        # eso va en su propio campo: es evidencia de COMPRENSIÓN expresada después, que no es ninguna de las otras
        # tres cosas. Donde no hay vinculación, se dice por qué no la hay.
        if gap and gap["class"] == GAP_REFLECTION:
            reflejo = reflection_evidence_for(binding.get("behavior_id"), record)
            if reflejo is not None:
                found["reflection_evidence"] = reflejo
            elif str(binding.get("behavior_id")) in NO_REFLECTION_BINDING:
                found["no_reflection_binding"] = NO_REFLECTION_BINDING[str(binding.get("behavior_id"))]
        return found
    evidence, absences, limited = _evidence_for(trace, binding["reads"])
    if evidence:
        context, _, _ = _evidence_for(trace, binding.get("context") or ())
        return {**answer, "state": OBSERVED, "why": "The record carries the resident's own evidence of it.",
                "meaning": STATE_MEANING[OBSERVED], "evidence": evidence,
                # what the encounter produced around it, shown but never counted as the behavior
                "context_evidence": context}
    kinds = {item.get("absence") for item in absences}
    if kinds and kinds <= {cv.NOT_RECORDED, cv.NO_SUCH_FIELD}:
        return {**answer, "state": INSUFFICIENT, "why": "The runtime recorded nothing where it would be.",
                "meaning": STATE_MEANING[INSUFFICIENT], "evidence": [], "absences": absences}
    if offered is False:
        return {**answer, "state": NOT_ASSESSABLE,
                "why": "This encounter offered no opportunity to show it, by the declaration frozen with it.",
                "meaning": STATE_MEANING[NOT_ASSESSABLE], "evidence": [], "absences": absences}
    if offered is None and limited:
        return {**answer, "state": NOT_ASSESSABLE,
                "why": "The simulator decided what happened in this encounter where the evidence would be.",
                "meaning": STATE_MEANING[NOT_ASSESSABLE], "evidence": [], "absences": absences}
    if offered is None:
        return {**answer, "state": INSUFFICIENT,
                "why": "Whether this encounter offered the opportunity was not established.",
                "meaning": STATE_MEANING[INSUFFICIENT], "evidence": [], "absences": absences}
    return {**answer, "state": NOT_OBSERVED_WITH_OPPORTUNITY,
            "why": "The encounter offered the opportunity and the record carries nothing there.",
            "meaning": STATE_MEANING[NOT_OBSERVED_WITH_OPPORTUNITY], "evidence": [], "absences": absences}


def read(trace: Mapping, challenge_id: str, *, record: Mapping | None = None,
         framing: Mapping | None = None) -> dict:
    """Every observable behavior of one challenge, read against one record. A reading, never an assessment.

    When ``record`` is given, the opportunity of each behavior is the repository's own
    (``observation_opportunities.resolve``) and the reflection is reported as the separate source it is.

    When ``framing`` is given (``encounter_framing.framing_of(state)``), a behavior whose gap is about material
    the ENCOUNTER supplies also says whether this encounter supplied it. That changes no state and judges nothing.
    """
    opportunity = None
    if record is not None:
        import observation_opportunities
        opportunity = observation_opportunities.resolve(str(challenge_id), record)
    behaviors = [classify(trace, binding, opportunity=opportunity, framing=framing, record=record)
                 for binding in bindings_of(challenge_id)]
    body = {
        "schema": "curricular_behavior_reading_v1", "challenge_id": str(challenge_id),
        "trace_digest": trace.get("trace_digest"), "behaviors": behaviors,
        "reflection": reflection_of(record) if record is not None else None,
        "encounter_framing": (None if framing is None else
                              {"supplied": list(dict(framing).get("supplied") or ()),
                               "case_id": dict(framing).get("case_id"),
                               "what_it_is_not": ("What the encounter put in front of them before they decided. It "
                                                  "is not the resident's conduct and declares no opportunity.")}),
        "states": {state: len([item for item in behaviors if item["state"] == state]) for state in STATES},
        # Contado APARTE del estado, y a propósito: sumarlo a `OBSERVED` convertiría unas palabras escritas después
        # en conducta durante el encuentro, que es justo lo que las cuatro fuentes no deben confundir.
        "reflection_evidence": len([item for item in behaviors if item.get("reflection_evidence")]),
        "approval": PROPOSED,
        "what_this_is_not": ("None of these states is a score, a level or a judgment of competence, and they do "
                            "not add up to one. A person reads them, with the evidence beside each."),
    }
    return body
