"""FD-CASE-01: the road a competency-based case proposal travels before anyone may use it.

WHY A PIPELINE AND NOT A FUNCTION. A case that lets a competency be observed is not one artefact: it is a
specification (what must be observable), a draft (the narrative, the findings, the physiology), a CURRICULAR
review (does it in fact let those behaviors be shown, and does it declare its own opportunity?) and a CLINICAL
validation (is the medicine right?). Each is a different question answered by a different person, and none of them
implies the next. This module holds the states and the gates between them, so that nothing can skip one.

WHAT IT DOES NOT DO.

* It does not generate. The draft is written in the separate, authorized step that uses a language model, and this
  module only records that a draft exists.
* It does not review, validate or approve. A person does each of those; this records which ones happened, with who
  and when, and refuses to move on without them.
* It does not open the door to residents. The final state means the case may be used in DEVELOPMENT. Use with
  residents additionally needs the pilot decision, which is postponed: ``usable_with_residents`` is false for every
  case today, whatever its state.

WHAT IT REUSES. The repository's own vocabulary: the review decisions of the case catalogue
(``case_catalog.REVIEW_DECISIONS``: approved / changes_requested / rejected), the origin of a case
(``ORIGINS``, including ``ai_proposal``: "proposed by a model outside any resident's session, not accepted yet"),
and what a case must declare for an opportunity to count (``observation_opportunities``).

AND, since 2026-12-21, ``case_specification.completeness``: a specification that does not carry what the later
steps consume does not start a pipeline at all, and the refusal names the fields.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

#: The states, in order. Nothing skips one, and nothing goes back by itself.
SPECIFIED = "SPECIFIED_FROM_A_COMPETENCY"
DRAFTED = "DRAFTED_BY_THE_SEPARATE_GENERATION_STEP"
CURRICULAR_REVIEWED = "CURRICULAR_REVIEW_PASSED"
CLINICALLY_VALIDATED = "CLINICALLY_VALIDATED"
APPROVED_FOR_DEVELOPMENT = "APPROVED_FOR_DEVELOPMENT_USE"
STATES = (SPECIFIED, DRAFTED, CURRICULAR_REVIEWED, CLINICALLY_VALIDATED, APPROVED_FOR_DEVELOPMENT)

#: What each step answers, and who answers it. Said beside the state, always.
STATE_MEANING = {
    SPECIFIED: ("What must be observable, derived deterministically from one competency at one training level in "
                "one clinical context. No narrative, no findings, no physiology."),
    DRAFTED: ("A draft exists, written by the separate generation step. Its existence says nothing about whether "
              "it is clinically sound or curricularly adequate."),
    CURRICULAR_REVIEWED: ("A person confirmed that this case lets the declared behaviors be shown, and that it "
                          "declares its own opportunity as this repository requires."),
    CLINICALLY_VALIDATED: ("A clinician validated the medicine: the findings, the course and the physiology, "
                           "through the catalogue's own review."),
    APPROVED_FOR_DEVELOPMENT: ("Both reviews passed. The case may be used in DEVELOPMENT. Use with residents is a "
                               "separate decision that is postponed."),
}

#: What each step needs to be recorded. A step without its evidence does not happen.
REQUIREMENTS = {
    DRAFTED: ("origin", "draft_id"),
    CURRICULAR_REVIEWED: ("reviewer", "decision", "behaviors_confirmed", "opportunity_declared"),
    CLINICALLY_VALIDATED: ("reviewer", "decision", "configuration_id"),
    APPROVED_FOR_DEVELOPMENT: ("approved_by",),
}

#: Only this decision of the catalogue's own vocabulary lets a step pass.
PASSES = "approved"


class PipelineError(ValueError):
    """A step that cannot happen as declared."""


def requirements_for(state: str) -> tuple:
    """What the next step needs recorded before it can happen."""
    return tuple(REQUIREMENTS.get(str(state)) or ())


def _decisions() -> tuple:
    import case_catalog
    return tuple(case_catalog.REVIEW_DECISIONS)


def _opportunity_fields() -> tuple:
    import observation_opportunities
    return tuple(observation_opportunities._NEEDS["yes"])


def start(specification: Mapping) -> dict:
    """The pipeline of one specification. It begins where ``curricular_program.propose`` left it.

    A specification that is not COMPLETE does not start a pipeline (2026-12-21). Until then this checked only the
    schema and that at least one behavior was named, so a dict carrying those two things and nothing else could
    enter here and travel to the last state: a curricular review would have been asked to confirm behaviors
    without the competency, the document or the opportunity in front of it. ``case_specification.completeness``
    says which fields each later step consumes, and the refusal names exactly what is missing.
    """
    import case_specification
    specification = dict(specification or {})
    if specification.get("schema") != "case_proposal_specification_v1":
        raise PipelineError("a case pipeline starts from a case proposal specification")
    if not specification.get("behaviors_to_observe"):
        raise PipelineError("a specification with no observable behavior cannot become a case")
    complete = case_specification.completeness(specification)
    if complete["state"] != case_specification.COMPLETE:
        raise PipelineError("an incomplete specification does not start a pipeline, it needs " +
                            ", ".join(item["field"] for item in complete["missing"]))
    return {"schema": "case_pipeline_v1", "state": SPECIFIED,
            "specification_digest": case_specification.digest(specification)["digest"],
            # The document travels WITH the pipeline (2026-12-21, FD-CURR-03). The curricular review is required
            # to see it -- that is the justification ``case_specification.REQUIRED_FIELDS`` gives for requiring it
            # at all -- and until today the pipeline kept five keys and dropped it, so the reviewer at
            # CURRICULAR_REVIEWED was asked to confirm a competency with no document in front of them.
            "specification": {key: specification[key] for key in
                              ("competency", "document", "training_level", "clinical_context",
                               "behaviors_to_observe", "behaviors_that_cannot_be_observed_yet")
                              if key in specification},
            "history": [{"state": SPECIFIED, "evidence": {}}],
            "meaning": STATE_MEANING[SPECIFIED],
            "usable_with_residents": False,
            "what_this_is_not": ("A record of which steps happened. It generates nothing, reviews nothing and "
                                 "approves nothing: a person does each step, and this refuses to skip one."),
            }


def verify(pipeline: Mapping, specification: Mapping) -> dict:
    """Is this pipeline still the pipeline OF this specification? Measured over the digest it recorded.

    WHY IT EXISTS. ``start`` records the specification's digest and then nothing ever looked at it again, so a
    pipeline could be carried from one specification to another between two steps: the curricular review would
    have confirmed one set of behaviors and the clinical validation would have validated another family's
    medicine, with the record showing a single unbroken history. Measured on this module's own code, not supposed.

    It answers and does not act: a caller that wants the refusal passes the specification to ``advance``.
    """
    import case_specification
    pipeline = dict(pipeline or {})
    if pipeline.get("schema") != "case_pipeline_v1":
        raise PipelineError("not a case pipeline")
    recorded = str(pipeline.get("specification_digest") or "")
    given = case_specification.digest(specification)["digest"]
    return {"schema": "case_pipeline_verification_v1", "matches": bool(recorded) and recorded == given,
            "recorded_digest": recorded, "digest_of_the_specification_given": given,
            "what_it_is_not": ("A check of identity, not of quality. Two specifications that differ in any input "
                              "digest differently, and a matching digest says nothing about whether the case is "
                              "clinically sound.")}


def advance(pipeline: Mapping, to: str, evidence: Mapping | None = None,
            *, specification: Mapping | None = None) -> dict:
    """Record that a step happened. The NEXT one only, with its evidence, or it does not happen.

    When ``specification`` is given it is re-verified against the digest this pipeline recorded at ``start``, and
    a step on the wrong specification does not happen (2026-12-21, FD-CURR-03).
    """
    pipeline = dict(pipeline or {})
    if pipeline.get("schema") != "case_pipeline_v1":
        raise PipelineError("not a case pipeline")
    if specification is not None:
        checked = verify(pipeline, specification)
        if not checked["matches"]:
            raise PipelineError(
                "this pipeline was started from another specification: it recorded "
                f"{checked['recorded_digest'][:12]}… and the one given digests to "
                f"{checked['digest_of_the_specification_given'][:12]}…")
    if to not in STATES:
        raise PipelineError(f"{to!r} is not a step of this pipeline")
    here, there = STATES.index(pipeline["state"]), STATES.index(to)
    if there != here + 1:
        raise PipelineError(f"the step after {pipeline['state']} is {STATES[here + 1] if here + 1 < len(STATES) else 'none'},"
                            f" not {to}")
    given = dict(evidence or {})
    missing = [name for name in requirements_for(to) if not given.get(name)]
    if missing:
        raise PipelineError(f"{to} needs {', '.join(missing)}")
    if to in (CURRICULAR_REVIEWED, CLINICALLY_VALIDATED):
        if given["decision"] not in _decisions():
            raise PipelineError(f"{given['decision']!r} is not a review decision of this repository")
        if given["decision"] != PASSES:
            raise PipelineError(f"this review did not pass ({given['decision']}): the case stays where it is")
    if to == CURRICULAR_REVIEWED:
        declared = dict(given.get("opportunity_declared") or {})
        absent = [name for name in _opportunity_fields() if not declared.get(name)]
        if absent:
            raise PipelineError("the case must declare its opportunity: " + ", ".join(absent))
        if set(given.get("behaviors_confirmed") or ()) != {item["behavior_id"] for item in
                                                           pipeline["specification"]["behaviors_to_observe"]}:
            raise PipelineError("the curricular review confirms exactly the behaviors the specification asked for")
    return {**pipeline, "state": to, "meaning": STATE_MEANING[to],
            "history": list(pipeline["history"]) + [{"state": to, "evidence": given}],
            "usable_with_residents": False}


def usable_with_residents(pipeline: Mapping) -> bool:
    """Always false today, in every state: using a case with residents needs the pilot decision, and the pilot is
    postponed. Said here as code and not only as prose, so nothing reads the final state as that permission."""
    return False


#: The step that is NOT a state of this machine, and never becomes one by finishing the machine.
PILOT_DECISION = "THE_PILOT_DECISION_WITH_RESIDENTS"


def blocked_by(pipeline: Mapping) -> list:
    """Everything still between this case and a resident, in order, with who answers each.

    The last entry is never a state of this machine. Until 2026-12-21 this returned an EMPTY LIST once the final
    state was reached, beside a ``usable_with_residents`` that was still false -- so the two halves of the answer
    sat in different places and "nothing blocking" could be read as "ready". The pilot decision is the blocker
    that outlives the machine, and it is postponed.
    """
    here = STATES.index(dict(pipeline or {}).get("state") or SPECIFIED)
    found = [{"state": state, "needs": list(requirements_for(state)), "meaning": STATE_MEANING[state]}
             for state in STATES[here + 1:]]
    return found + [{"state": PILOT_DECISION, "needs": ["a faculty decision to start the pilot"],
                     "meaning": ("Not a state of this pipeline. Reaching the last state means the case may be "
                                 "used in DEVELOPMENT; using it with a resident needs the pilot decision, which "
                                 "is postponed, and no state of this machine grants it.")}]
