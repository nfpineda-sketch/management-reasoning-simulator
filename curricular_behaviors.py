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
    # Las seis entradas que cierran los HUECOS DE VOCABULARIO que `curricular_gap_kind` había separado de los de
    # mecanismo (encargo del 2026-12-20, línea 3). Cada una liga palabras del currículo de Urgencia a un campo del
    # registro que YA existe: no abren ninguna capacidad nueva, y por eso eran de vocabulario y no de mecanismo.
    (("leaves unresolved", "what it leaves", "unresolved"), ("reasoning.problem_representation",)),
    (("alternatives", "consequential alternatives"), ("reasoning.problem_representation",)),
    (("integrates several", "rather than the pressure alone", "circulatory observations"),
     ("reasoning.problem_representation",)),
    (("remaining abnormalities", "could recur"), ("reassessment.resident", "reassessment.timing")),
    (("immediate response", "resolution of the patient"), ("reassessment.resident", "observed.changes")),
    (("protects immediate patient needs", "working through uncertainty"), ("priority", "action.orders")),
)


#: Fields the ENCOUNTER produced, not the resident: the patient's response, the state, what was on the screen.
#: They are shown BESIDE a behavior as the context of a comparison, and they are never evidence that the resident
#: made that comparison -- reading them as conduct would attribute to a person what the simulator did.
CONTEXT_PREFIXES = ("observed.", "state_before", "state_after", "available_information.")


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
        found.append({"behavior_id": f"{challenge_id}·b{index + 1}", "behavior": str(text),
                      # what can carry the RESIDENT's own evidence, and what the encounter produced around it
                      "reads": evidence, "context": context, "matched_phrases": list(phrases),
                      "bound": bool(evidence), "source": DURING_THE_ENCOUNTER, "approval": PROPOSED})
    return found


def reflection_of(record: Mapping | None) -> dict:
    """The resident's reflection AFTER the encounter, as a source of its own.

    It is read from the attempt, never from the Management Trace, and it is reported under its own source so that
    nothing can read it as conduct during the encounter. Its presence is evidence that they reflected; it is never
    evidence that they acted.
    """
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    answers = dict(session.get("precomparison_decision_review") or {})
    plan = dict(session.get("adaptation_plan") or {})
    said = {key: value for key, value in answers.items() if value}
    return {"source": AFTER_THE_ENCOUNTER, "present": bool(said or plan),
            "answers": len(said), "adaptation_plan": bool(plan),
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


def classify(trace: Mapping, binding: Mapping, *, opportunity: Mapping | None = None) -> dict:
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
        return {**answer, "state": NOT_ASSESSABLE, "why": why,
                "meaning": STATE_MEANING[NOT_ASSESSABLE], "evidence": []}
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


def read(trace: Mapping, challenge_id: str, *, record: Mapping | None = None) -> dict:
    """Every observable behavior of one challenge, read against one record. A reading, never an assessment.

    When ``record`` is given, the opportunity of each behavior is the repository's own
    (``observation_opportunities.resolve``) and the reflection is reported as the separate source it is.
    """
    opportunity = None
    if record is not None:
        import observation_opportunities
        opportunity = observation_opportunities.resolve(str(challenge_id), record)
    behaviors = [classify(trace, binding, opportunity=opportunity) for binding in bindings_of(challenge_id)]
    body = {
        "schema": "curricular_behavior_reading_v1", "challenge_id": str(challenge_id),
        "trace_digest": trace.get("trace_digest"), "behaviors": behaviors,
        "reflection": reflection_of(record) if record is not None else None,
        "states": {state: len([item for item in behaviors if item["state"] == state]) for state in STATES},
        "approval": PROPOSED,
        "what_this_is_not": ("None of these states is a score, a level or a judgment of competence, and they do "
                            "not add up to one. A person reads them, with the evidence beside each."),
    }
    return body
