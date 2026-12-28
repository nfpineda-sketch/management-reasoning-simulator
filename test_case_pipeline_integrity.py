"""FD-CURR-02 and FD-CURR-03: what the case-generation state machine refuses, measured step by step.

THREE THINGS THIS MEASURES, each of which was open on 2026-12-21 and is closed here:

    1 A case may not be SPECIFIED from a curriculum nobody verified. ``case_specification.REQUIRED_FIELDS``
      already justified requiring the document -- "the curricular review ... cannot confirm a competency whose
      document nobody verified" -- and then required only that the field be non-empty. The provisional sample of
      the adaptability test satisfied it with ``verified_on="not verified"`` and ``verified_by="nobody: this is
      the adaptability test, not a source"``: measured, it reached COMPLETE and started a pipeline.

    2 The curricular review must have the DOCUMENT in front of it. ``start`` kept five keys of the specification
      and the document was not one of them.

    3 A pipeline must still be the pipeline OF its specification. ``start`` recorded a digest that nothing ever
      checked again, so a pipeline could be carried from one specification to another between two steps.

AND WHAT NEVER CHANGES, whatever the state: ``usable_with_residents`` is false, nothing is generated, nothing is
scored, and the pilot with residents stays postponed.
"""
from __future__ import annotations

import pytest

import case_pipeline as pipe
import case_specification as csp
import curricular_program as cp
import curricular_registry as cr


def _em():
    return cr.emergency_medicine()


def _spec(code="R1-05", *, level=1, family="gi_bleed", program=None):
    return cp.propose(program or _em(), code, training_level=level, family=family)


def _passing_curricular_evidence(specification):
    import observation_opportunities
    return {"reviewer": "faculty-1", "decision": pipe.PASSES,
            "behaviors_confirmed": [item["behavior_id"] for item in specification["behaviors_to_observe"]],
            "opportunity_declared": {name: "declared" for name in observation_opportunities._NEEDS["yes"]}}


# -- 1 · an unverified curriculum specifies no case ----------------------------------------------------------------
def test_q1_a_provisional_programme_cannot_specify_a_case():
    # 2026-12-28 (`TD-556`): el código era `SAMPLE-HM1` y la declaración superada dejó de tenerlo cuando `TD-529` la
    # devolvió a sus seis competencias candidatas (`IM-CANDIDATE-1..6`), que es como era antes de la separación del
    # 2026-12-22. La prueba llevaba desde entonces fallando por un código inexistente, es decir sin proteger nada: con
    # un código REAL del programa, la negativa tiene que venir de `document_state`, que es lo que importa.
    program = cr.internal_hospital_medicine()
    assert "IM-CANDIDATE-1" in [item["code"] for item in program["competencies"]]
    specification = _spec("IM-CANDIDATE-1", program=program)
    # the specification can still be INSPECTED -- that is what the adaptability test is for
    assert specification["schema"] == "case_proposal_specification_v1"
    assert specification["document"]["document_state"] == cp.PROVISIONAL
    assert specification["document"]["may_read_evidence"] is False
    found = csp.completeness(specification)
    assert found["state"] == csp.INCOMPLETE
    assert found["document_verification"]["may_specify_a_case_from_it"] is False
    assert [item["field"] for item in found["missing"]] == ["document.document_state"]
    assert "provisional sample" in found["missing"][0]["why_missing"]
    with pytest.raises(pipe.PipelineError) as refused:
        pipe.start(specification)
    assert "document.document_state" in str(refused.value)


def test_q2_the_verified_reference_programme_does_specify_one():
    specification = _spec()
    assert specification["document"]["document_state"] == cp.VERIFIED
    found = csp.completeness(specification)
    assert found["state"] == csp.COMPLETE
    assert found["document_verification"]["may_specify_a_case_from_it"] is True
    assert len(found["present"]) == len(csp.REQUIRED_FIELDS) and found["missing"] == []
    assert pipe.start(specification)["state"] == pipe.SPECIFIED


def test_q3_a_specification_whose_document_state_is_stripped_or_faked_is_refused():
    """Fail closed on every shape of the answer, including a missing one and an unknown word."""
    specification = _spec()
    for state in (None, "", "PROBABLY_FINE", cp.NOT_VERIFIED, cp.PROVISIONAL):
        document = {key: value for key, value in specification["document"].items() if key != "document_state"}
        if state is not None:
            document["document_state"] = state
        tampered = {**specification, "document": document}
        found = csp.completeness(tampered)
        assert found["state"] == csp.INCOMPLETE, f"{state!r} was accepted"
        with pytest.raises(pipe.PipelineError):
            pipe.start(tampered)
    # and a non-empty prose verification is NOT the answer: that is exactly what the provisional sample carries
    prose = {**specification["document"], "document_state": "", "verified_on": "not verified",
             "verified_by": "nobody at all"}
    assert csp.completeness({**specification, "document": prose})["state"] == csp.INCOMPLETE


# -- 2 · the curricular review sees what it is required to see ------------------------------------------------------
def test_q4_the_document_travels_with_the_pipeline():
    specification = _spec()
    started = pipe.start(specification)
    assert started["specification"]["document"]["document_state"] == cp.VERIFIED
    assert started["specification"]["document"]["organization"]
    # every field the completeness report says the curricular review consumes is reachable from the pipeline
    consumed = {item["field"].split(".")[0] for item in csp.completeness(specification)["required"]
                if "curricular review" in item["consumed_by"]}
    reachable = set(started["specification"]) | set(specification)
    assert consumed <= reachable, f"the review cannot see {sorted(consumed - reachable)}"


# -- 3 · a pipeline stays the pipeline of its specification ---------------------------------------------------------
def test_q5_a_pipeline_carried_to_another_specification_is_caught():
    one, other = _spec("R1-05"), _spec("R1-06")
    started = pipe.start(one)
    assert pipe.verify(started, one)["matches"] is True
    swapped = pipe.verify(started, other)
    assert swapped["matches"] is False
    assert swapped["recorded_digest"] != swapped["digest_of_the_specification_given"]
    with pytest.raises(pipe.PipelineError) as refused:
        pipe.advance(started, pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "d1"}, specification=other)
    assert "another specification" in str(refused.value)
    # the honest step still happens
    assert pipe.advance(started, pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "d1"},
                        specification=one)["state"] == pipe.DRAFTED


def test_q6_the_same_specification_digests_the_same_and_a_changed_input_does_not():
    one, again = _spec(), _spec()
    assert csp.digest(one)["digest"] == csp.digest(again)["digest"]
    for changed in (_spec(level=2), _spec(family="acs"), _spec("R1-06")):
        assert csp.digest(changed)["digest"] != csp.digest(one)["digest"]


# -- what never changes ---------------------------------------------------------------------------------------------
def test_q7_no_state_of_this_machine_is_usable_with_residents():
    specification = _spec()
    found = pipe.start(specification)
    seen = [found["state"]]
    steps = {
        pipe.DRAFTED: {"origin": "ai_proposal", "draft_id": "draft-1"},
        pipe.CURRICULAR_REVIEWED: _passing_curricular_evidence(specification),
        pipe.CLINICALLY_VALIDATED: {"reviewer": "clinician-1", "decision": pipe.PASSES,
                                    "configuration_id": "cfg-1"},
        pipe.APPROVED_FOR_DEVELOPMENT: {"approved_by": "faculty-1"},
    }
    for state, evidence in steps.items():
        found = pipe.advance(found, state, evidence, specification=specification)
        seen.append(found["state"])
        assert found["usable_with_residents"] is False
        assert pipe.usable_with_residents(found) is False
    assert seen == list(pipe.STATES)
    # nothing left in the machine -- and the blocker that outlives it is named in the same answer
    remaining = pipe.blocked_by(found)
    assert [item["state"] for item in remaining] == [pipe.PILOT_DECISION]
    assert "postponed" in remaining[0]["meaning"]
    assert pipe.usable_with_residents(found) is False
    # and at the very first state the pilot decision is already the last thing in the list, never one of the states
    first = pipe.blocked_by(pipe.start(specification))
    assert [item["state"] for item in first] == list(pipe.STATES[1:]) + [pipe.PILOT_DECISION]
    assert pipe.PILOT_DECISION not in pipe.STATES


def test_q8_a_step_cannot_be_skipped_repeated_or_passed_without_its_review():
    specification = _spec()
    started = pipe.start(specification)
    with pytest.raises(pipe.PipelineError):                            # skipping
        pipe.advance(started, pipe.CURRICULAR_REVIEWED, _passing_curricular_evidence(specification))
    drafted = pipe.advance(started, pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "d"})
    with pytest.raises(pipe.PipelineError):                            # going back
        pipe.advance(drafted, pipe.SPECIFIED)
    with pytest.raises(pipe.PipelineError) as refused:                 # a review that did not pass
        pipe.advance(drafted, pipe.CURRICULAR_REVIEWED,
                     {**_passing_curricular_evidence(specification), "decision": "changes_requested"})
    assert "did not pass" in str(refused.value)
    with pytest.raises(pipe.PipelineError):                            # a decision this repository does not know
        pipe.advance(drafted, pipe.CURRICULAR_REVIEWED,
                     {**_passing_curricular_evidence(specification), "decision": "looks good to me"})
    # a review that confirms a behavior the specification did not ask for, or misses one, is not this review
    for confirmed in ([], ["INVENTED-b1"],
                      [item["behavior_id"] for item in specification["behaviors_to_observe"]][:-1]):
        with pytest.raises(pipe.PipelineError):
            pipe.advance(drafted, pipe.CURRICULAR_REVIEWED,
                         {**_passing_curricular_evidence(specification), "behaviors_confirmed": confirmed})
    # and a GAP cannot be confirmed as observable: R1-06 has two, and neither is in behaviors_to_observe
    with_gaps = _spec("R1-06")
    gap_ids = [item["behavior_id"] for item in with_gaps["behaviors_that_cannot_be_observed_yet"]]
    assert gap_ids, "R1-06 is expected to carry declared gaps"
    its_drafted = pipe.advance(pipe.start(with_gaps), pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "d"})
    with pytest.raises(pipe.PipelineError):
        pipe.advance(its_drafted, pipe.CURRICULAR_REVIEWED,
                     {**_passing_curricular_evidence(with_gaps),
                      "behaviors_confirmed": [item["behavior_id"] for item in with_gaps["behaviors_to_observe"]]
                                             + gap_ids})
    # an opportunity declaration missing any of the three fields this repository requires
    import observation_opportunities
    for absent in observation_opportunities._NEEDS["yes"]:
        broken = {name: "declared" for name in observation_opportunities._NEEDS["yes"] if name != absent}
        with pytest.raises(pipe.PipelineError) as denied:
            pipe.advance(drafted, pipe.CURRICULAR_REVIEWED,
                         {**_passing_curricular_evidence(specification), "opportunity_declared": broken})
        assert absent in str(denied.value)


def test_q9_nothing_in_this_line_generates_a_case_or_calls_a_model():
    """Measured over the modules' own source: no provider, no client, no key, no request."""
    import inspect
    for module in (pipe, csp, cp, cr):
        body = inspect.getsource(module).lower()
        for forbidden in ("anthropic", "openai", "api_key", "requests.post", "httpx", "urllib.request",
                          "completion(", "chat(", "generate_case("):
            assert forbidden not in body, f"{module.__name__} mentions {forbidden}"
    specification = _spec()
    assert "NOT PERFORMED HERE" in specification["generation"]
    bridge = csp.bridge(_em(), "R1-05", training_level=1, family="gi_bleed")
    assert bridge["deterministic"] == {"model_calls": 0, "random": False, "clock": False,
                                       "note": bridge["deterministic"]["note"]}
    assert bridge["usable_with_residents"] is False
