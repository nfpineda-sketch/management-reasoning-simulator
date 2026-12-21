"""FD-CT-19: the flow that brings an official curricular document in, stage by stage, and stops before generating.

What these tests protect.

* A document is DECLARED with everything a source needs -- including who verified it and when -- or it is refused.
* Every observable behavior is bound to what the simulator can record, or named as a **mechanism gap**. A gap is
  never a criterion, and never an absent behavior.
* A declared programme becomes a framework that READS a Management Trace, closing the loop with the existing
  curricular layer; the training stage and the rotation travel with it.
* The case-proposal stage assembles the brief and stops: generation is a separate, unauthorized step, and the
  brief says so.
* This module builds no catalog of its own: the clinical contexts are the families the repository already models.
* Nothing here is approved, and nothing here scores.
"""
import ast
import json
import re
from pathlib import Path

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_program as cp
import curricular_sources as cs
import curricular_view as cv

ROOT = Path(__file__).resolve().parent
DOCUMENT = {"organization": "A College of Physicians", "document": "Internal Medicine Competencies",
            "version": "2024 v1.0", "url": "https://example.org/competencies.pdf", "verified_on": "2026-12-18",
            "verified_by": "declared and verified for this flow", "specialty": "internal_medicine",
            "page_convention": "1-based PDF page, including the cover"}
BEHAVIORS = [{"behavior": "States the working model before acting.", "locator": "p. 12, bullet 1"},
             {"behavior": "Names the management priority and what they expect of it.", "locator": "p. 12, b2"},
             {"behavior": "Hands over the plan to the receiving team.", "locator": "p. 13, bullet 1"}]
EVENT = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
         "learner_input": "Give 250 mL of crystalloid and reassess in five minutes.", "execution_status": "executed",
         "reasoning": {"problem_representation": "Hypoperfusion after blood loss.",
                       "management_priority": "Restore circulating volume.",
                       "expected_effect": "I expect the pressure to rise.",
                       "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                           "expected_effect": "stated"}},
         "state_before": {"observable": {"sbp": 88, "hr": 124}},
         "state_after": {"observable": {"sbp": 96, "hr": 112}}}


def _program(document_state=None):
    # The verification state is declared WITH the document since 2026-12-21, and it defaults to NOT_VERIFIED: a
    # programme that is to READ a real encounter has to claim an affirmative verification, here as anywhere.
    document = cp.declare_document(**DOCUMENT,
                                   **({} if document_state is None else {"document_state": document_state}))
    competency = cp.declare_competency("IM-PC1", "Management of the unstable patient", "p. 12", BEHAVIORS)
    return cp.build(document, [competency])


def test_p1_a_document_is_declared_with_everything_a_source_needs_or_it_is_refused():
    document = cp.declare_document(**DOCUMENT)
    assert document["stage"] == cp.STAGES[0] and document["approval"] == cp.NOT_APPROVED
    assert "does not approve its competencies" in document["what_it_is_not"]
    for field in cp.DOCUMENT_FIELDS:
        with pytest.raises(cp.ProgramError) as refused:
            cp.declare_document(**{key: value for key, value in DOCUMENT.items() if key != field})
        assert field in str(refused.value)
    # a competency with no observable behavior cannot be observed, and says so
    with pytest.raises(cp.ProgramError):
        cp.declare_competency("IM-PC2", "Something", "p. 20", [])
    with pytest.raises(cp.ProgramError):
        cp.declare_competency("IM-PC2", "Something", "p. 20", [{"locator": "p. 20"}])
    with pytest.raises(cp.ProgramError):
        cp.build(cp.declare_document(**DOCUMENT), [])


def test_p2_a_behavior_nothing_can_record_is_a_mechanism_gap_and_never_a_criterion():
    program = _program()
    assert program["behaviors"] == 3 and program["bound"] == 2
    gaps = {item["behavior_id"]: item["why"] for item in program["mechanism_gaps"]}
    assert set(gaps) == {"IM-PC1·b3"}, gaps
    assert "Nothing this simulator records is bound to it yet" in gaps["IM-PC1·b3"]
    # the handover behavior is the gap: it is what the simulator would have to be able to show
    said = next(item for entry in program["competencies"] for item in entry["bindings"]
                if item["behavior_id"] == "IM-PC1·b3")
    assert said["reads"] == [] and said["bound"] is False
    assert program["approval"] == cp.NOT_APPROVED
    # and the bound ones show WHICH words bound them, through the same lexicon as the existing curriculum
    bound = [item for entry in program["competencies"] for item in entry["bindings"] if item["bound"]]
    assert all(item["matched_phrases"] for item in bound)
    assert all(set(item["reads"]) <= cv.STEP_PATHS for item in bound)


def test_p3_the_programme_reads_a_management_trace_through_the_existing_curricular_layer():
    program = _program(cp.VERIFIED)
    framework = cp.framework_of(program, training_stage="PGY-2", rotation="general medicine ward")
    assert framework.source["training_stage"] == "PGY-2" and framework.source["rotation"].endswith("ward")
    assert framework.source["approval"] == cs.NOT_APPROVED
    assert framework.source["organization"] == DOCUMENT["organization"]
    assert [item["evidence_field"] for item in framework.not_yet_readable] == ["IM-PC1·b3"]
    trace = ct.read([EVENT], encounter={"case_id": "synthetic"})
    view = cv.interpret(trace, framework)
    found = {item["criterion_id"]: item["status"] for item in view["criteria"]}
    assert found == {"IM-PC1·b1": cv.EVIDENCE_PRESENT, "IM-PC1·b2": cv.EVIDENCE_PRESENT}
    assert view["framework"]["not_yet_readable"][0]["evidence_field"] == "IM-PC1·b3"
    assert view["trace"]["trace_digest"] == trace["trace_digest"]
    # a programme whose behaviors none of the record's fields can carry is refused, not read as empty
    only_gaps = cp.build(cp.declare_document(**DOCUMENT, document_state=cp.VERIFIED),
                         [cp.declare_competency("IM-PC9", "Handover", "p. 30", [BEHAVIORS[2]])])
    with pytest.raises(cp.ProgramError):
        cp.framework_of(only_gaps)


def test_p4_the_proposal_stage_assembles_the_brief_and_does_not_generate():
    program = _program()
    brief = cp.proposal_inputs(program, "IM-PC1", training_stage="PGY-2", family="gi_bleed")
    assert brief["stage"] == cp.STAGES[5] and brief["schema"] == "case_proposal_inputs_v1"
    assert brief["clinical_context"]["family"] == "gi_bleed"
    assert [item["behavior_id"] for item in brief["behaviors_to_observe"]] == ["IM-PC1·b1", "IM-PC1·b2"]
    assert [item["behavior_id"] for item in brief["behaviors_that_cannot_be_observed_yet"]] == ["IM-PC1·b3"]
    assert "NOT PERFORMED HERE" in brief["generation"] and "language model" in brief["generation"]
    assert "Clinical validation" in brief["generation"]
    assert brief["document"]["verified_on"] == DOCUMENT["verified_on"]
    for wrong in (("IM-PC9", "gi_bleed"), ("IM-PC1", "not_a_family")):
        with pytest.raises(cp.ProgramError):
            cp.proposal_inputs(program, wrong[0], training_stage="PGY-2", family=wrong[1])


def test_p5_this_module_builds_no_catalog_of_its_own():
    import clinical_cases
    source = (ROOT / "curricular_program.py").read_text(encoding="utf-8")
    literals = [node.value for node in ast.walk(ast.parse(source))
                if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    for text in literals:
        assert not re.search(r"\b(PC|MK|SBP|PBLI|ICS|PROF)\d\b", text), text
        for family in clinical_cases.FAMILIES:
            assert family not in text, (family, text)
    contexts = {item["family"] for item in cp.clinical_contexts()}
    assert contexts == set(clinical_cases.FAMILIES), "the contexts are the ones this repository models"
    imported = {alias.name for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Import)
                for alias in node.names}
    assert {"curricular_behaviors", "curricular_sources"} <= imported
    # the binding is the SHARED lexicon, not a second one
    assert cb.match(BEHAVIORS[0]["behavior"]) == (("reasoning.problem_representation",), ("working model",))


def test_p6_nothing_in_the_flow_scores_or_approves():
    program = _program()
    brief = cp.proposal_inputs(program, "IM-PC1", training_stage="PGY-2", family="gi_bleed")
    for payload in (program, brief):
        said = json.dumps({key: value for key, value in payload.items()
                           if key not in ("what_this_is_not", "generation")})
        for word in ("score", "grade", "level", "percentile", "rank", "satisfactory", "pass", "fail"):
            assert not re.search(rf"\b{word}\w*\b", said, re.I), (word, payload.get("schema"))
        assert payload["approval"] == cp.NOT_APPROVED
