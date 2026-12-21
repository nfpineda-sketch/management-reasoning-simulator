"""FD-CASE-01: the road a case proposal travels, and the gates nothing may skip.

What these tests protect.

* The pipeline starts from a deterministic specification, never from an idea.
* Each step needs its own evidence recorded, and the step after the current one is the only one available.
* A curricular review that does not confirm exactly the behaviors asked for, or a case that does not declare its
  own opportunity, does not pass.
* A review decision that is not "approved" leaves the case where it is.
* **No state makes a case usable with residents**: that needs the pilot decision, which is postponed.
* Nothing here generates, reviews or approves: it records who did.
"""
import json

import pytest

import case_pipeline as pipe
import curricular_program as cp
import curricular_registry as cr


def _specification():
    return cp.propose(cr.emergency_medicine(), "R1-03", training_level=1, family="gi_bleed")


def _curricular_evidence(pipeline, decision="approved"):
    return {"reviewer": "faculty-one", "decision": decision,
            "behaviors_confirmed": [item["behavior_id"] for item in
                                    pipeline["specification"]["behaviors_to_observe"]],
            "opportunity_declared": {"rationale": "The encounter shows a tachycardia to explain.",
                                     "observable_component": "The resident's stated working model.",
                                     "expected_evidence": "A working model and a reassessment in the record."}}


def test_c1_the_pipeline_starts_from_a_specification_and_nothing_else():
    pipeline = pipe.start(_specification())
    assert pipeline["state"] == pipe.SPECIFIED and pipeline["schema"] == "case_pipeline_v1"
    assert pipeline["specification"]["competency"]["code"] == "R1-03"
    assert pipeline["specification"]["behaviors_to_observe"]
    for wrong in ({}, {"schema": "something_else"}, {"schema": "case_proposal_specification_v1"}):
        with pytest.raises(pipe.PipelineError):
            pipe.start(wrong)


def test_c2_only_the_next_step_is_available_and_it_needs_its_evidence():
    pipeline = pipe.start(_specification())
    with pytest.raises(pipe.PipelineError) as refused:
        pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, _curricular_evidence(pipeline))
    assert "the step after" in str(refused.value)
    with pytest.raises(pipe.PipelineError) as needs:
        pipe.advance(pipeline, pipe.DRAFTED, {"origin": "ai_proposal"})
    assert "draft_id" in str(needs.value)
    drafted = pipe.advance(pipeline, pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "draft-1"})
    assert drafted["state"] == pipe.DRAFTED and drafted["history"][-1]["evidence"]["origin"] == "ai_proposal"
    assert [item["state"] for item in drafted["history"]] == [pipe.SPECIFIED, pipe.DRAFTED]


def test_c3_a_curricular_review_confirms_the_behaviors_and_the_declared_opportunity():
    pipeline = pipe.advance(pipe.start(_specification()), pipe.DRAFTED,
                            {"origin": "ai_proposal", "draft_id": "draft-1"})
    evidence = _curricular_evidence(pipeline)
    # a review that confirms other behaviors than the ones asked for does not pass
    with pytest.raises(pipe.PipelineError) as wrong:
        pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, {**evidence, "behaviors_confirmed": ["R9-99·b1"]})
    assert "exactly the behaviors" in str(wrong.value)
    # nor one whose case does not declare its own opportunity, in this repository's own words
    import observation_opportunities
    for field in observation_opportunities._NEEDS["yes"]:
        thin = {**evidence, "opportunity_declared": {key: value for key, value
                                                     in evidence["opportunity_declared"].items() if key != field}}
        with pytest.raises(pipe.PipelineError) as absent:
            pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, thin)
        assert field in str(absent.value)
    passed = pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, evidence)
    assert passed["state"] == pipe.CURRICULAR_REVIEWED


def test_c4_a_review_that_does_not_pass_leaves_the_case_where_it_is():
    import case_catalog
    pipeline = pipe.advance(pipe.start(_specification()), pipe.DRAFTED,
                            {"origin": "composition", "draft_id": "draft-2"})
    for decision in [item for item in case_catalog.REVIEW_DECISIONS if item != pipe.PASSES]:
        with pytest.raises(pipe.PipelineError) as refused:
            pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, _curricular_evidence(pipeline, decision))
        assert "did not pass" in str(refused.value)
    with pytest.raises(pipe.PipelineError) as unknown:
        pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, _curricular_evidence(pipeline, "looks_fine"))
    assert "not a review decision" in str(unknown.value)
    assert pipeline["state"] == pipe.DRAFTED


def test_c5_the_whole_road_and_what_is_still_missing_at_each_point():
    pipeline = pipe.start(_specification())
    assert [item["state"] for item in pipe.blocked_by(pipeline)] == list(pipe.STATES[1:]) + [pipe.PILOT_DECISION]
    pipeline = pipe.advance(pipeline, pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "draft-3"})
    pipeline = pipe.advance(pipeline, pipe.CURRICULAR_REVIEWED, _curricular_evidence(pipeline))
    assert [item["state"] for item in pipe.blocked_by(pipeline)] == [pipe.CLINICALLY_VALIDATED,
                                                                    pipe.APPROVED_FOR_DEVELOPMENT,
                                                                    pipe.PILOT_DECISION]
    pipeline = pipe.advance(pipeline, pipe.CLINICALLY_VALIDATED,
                            {"reviewer": "clinician-one", "decision": "approved", "configuration_id": "cfg-1"})
    pipeline = pipe.advance(pipeline, pipe.APPROVED_FOR_DEVELOPMENT, {"approved_by": "faculty-one"})
    assert pipeline["state"] == pipe.APPROVED_FOR_DEVELOPMENT
    # the machine is finished and the blocker that outlives it is named in the same answer (2026-12-21)
    assert [item["state"] for item in pipe.blocked_by(pipeline)] == [pipe.PILOT_DECISION]
    assert "DEVELOPMENT" in pipeline["meaning"]
    assert [item["state"] for item in pipeline["history"]] == list(pipe.STATES)


def test_c6_no_state_makes_a_case_usable_with_residents():
    """The pilot is postponed. Said as code, so the final state cannot be read as that permission."""
    pipeline = pipe.start(_specification())
    for state in pipe.STATES:
        assert pipe.usable_with_residents({**pipeline, "state": state}) is False
    assert pipeline["usable_with_residents"] is False
    source = __import__("pathlib").Path(pipe.__file__).read_text(encoding="utf-8")
    assert "the pilot is" in source.lower() and "postponed" in source.lower()
    # and nothing here generates or approves by itself
    for word in ("openai", "generate(", "def write_case", "def approve("):
        assert word not in source, word


def test_c7_the_pipeline_says_what_each_step_means_and_who_answers_it():
    assert set(pipe.STATE_MEANING) == set(pipe.STATES)
    assert "separate generation step" in pipe.STATE_MEANING[pipe.DRAFTED]
    assert "A clinician validated the medicine" in pipe.STATE_MEANING[pipe.CLINICALLY_VALIDATED]
    assert "declares its own opportunity" in pipe.STATE_MEANING[pipe.CURRICULAR_REVIEWED]
    pipeline = pipe.start(_specification())
    assert "refuses to skip one" in pipeline["what_this_is_not"]
    assert json.dumps(pipeline)      # it is plain data, storable as it is
