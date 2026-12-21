"""FD-CT-14: a curricular framework comes from THIS repository's curriculum, not from a second copy of one.

What these tests protect.

* A framework built for a challenge carries the official documents, codes, observable behaviors and the standing
  assessment limitation **as this repository already holds them** -- this module keeps no copy of its own.
* What the curriculum asks for and a Management Trace cannot carry is reported as a GAP, apart from the criteria.
  A behavior nothing can observe is never shown as a behavior that was absent.
* A programme can declare a framework as data, with its training stage and rotation; a criterion that names a
  field no record has fails when it is declared.
* Nothing built here is approved for assessment, and nothing built here scores.
"""
import ast
import json
import re
from pathlib import Path

import pytest

import clinical_trace as ct
import curricular_sources as cs
import curricular_view as cv

ROOT = Path(__file__).resolve().parent
JUDGEMENT = re.compile(r"\b(score|grade|satisfactory|insufficient|percentile|rank|pass|fail)\w*\b", re.I)

EVENTS = [
    {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
     "learner_input": "Give 250 mL of crystalloid and reassess perfusion in five minutes.",
     "reasoning": {"problem_representation": "Hypoperfusion with a tachycardia that the findings explain.",
                   "management_priority": "Restore perfusion before anything else.",
                   "expected_effect": "I expect the heart rate to fall and the refill to shorten.",
                   "reassessment_target": "Refill and heart rate in five minutes.",
                   "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                       "expected_effect": "stated", "reassessment_target": "stated"}},
     "execution_status": "executed",
     "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
     "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}}},
]


def test_g1_the_framework_carries_this_repository_s_own_documents_and_never_a_copy_of_them():
    import competency_mapping
    framework = cs.framework_from_challenge("R1-03")
    mapping = competency_mapping.mapping_for_challenge("R1-03")
    assert framework.source["competency_mapping"] == mapping["competency_mapping"]
    assert framework.source["observable_behaviors"] == mapping["observable_behaviors"]
    assert framework.source["assessment_limitation"] == competency_mapping.ASSESSMENT_LIMITATION
    assert framework.source["mapping_version"] == competency_mapping.MAPPING_VERSION
    assert framework.source["training_year"] == 1 and framework.source["challenge_id"] == "R1-03"
    # the documents themselves are the ones this repository verified, with their page convention
    sources = {item["source_id"] for item in framework.source["competency_mapping"]}
    assert sources and sources <= set(competency_mapping.SOURCES)


def test_g2_what_the_curriculum_asks_for_and_the_record_cannot_carry_is_a_gap_not_a_criterion():
    """The post-encounter reflection is a separate layer of the attempt. It is NOT a decision of the encounter, so
    it is named as a gap -- never a criterion that would report "no evidence in this record" for ever."""
    import curriculum
    framework = cs.framework_from_challenge("R1-05")
    assert "reflection" in curriculum.CHALLENGES["R1-05"]["evidence_fields"]
    assert not any("reflection" in item.id for item in framework.criteria)
    gaps = {item["evidence_field"]: item["why"] for item in framework.not_yet_readable}
    assert "reflection" in gaps and "separate layer" in gaps["reflection"]
    # and every challenge of the curriculum is mapped, with its gaps named rather than hidden
    catalogue = cs.catalogue()
    assert set(catalogue) == set(curriculum.CHALLENGES)
    assert all(entry["readable_now"] for entry in catalogue.values())
    assert all(entry["approval"] == cs.NOT_APPROVED for entry in catalogue.values())


def test_g3_the_challenge_s_own_framework_reads_a_record_and_judges_nothing():
    trace = ct.read(EVENTS, encounter={"case_id": "synthetic"})
    framework = cs.framework_from_challenge("R1-03")
    view = cv.interpret(trace, framework)
    found = {item["criterion_id"]: item["status"] for item in view["criteria"]}
    assert set(found) == {"R1-03·working_model", "R1-03·expected_effect", "R1-03·reassessment"}
    assert all(status == cv.EVIDENCE_PRESENT for status in found.values()), found
    assert view["framework"]["source"]["approval"] == cs.NOT_APPROVED
    assert "never a judgment" in view["what_this_is_not"]
    said = json.dumps(view["criteria"]) + json.dumps(view["framework"]["note"])
    assert not JUDGEMENT.search(said), JUDGEMENT.search(said)
    # an encounter that expressed nothing is read as no evidence, never as a failure
    silent = ct.read([{**EVENTS[0], "reasoning": {}}], encounter={"case_id": "synthetic"})
    quiet = {item["criterion_id"]: item["status"] for item in cv.interpret(silent, framework)["criteria"]}
    assert set(quiet.values()) == {cv.NO_EVIDENCE}
    absence = {gap["absence"] for item in cv.interpret(silent, framework)["criteria"]
               for entry in item["absences"] for gap in entry["absences"]}
    # what the resident did not say, and what the runtime never recorded (this synthetic turn has no
    # time semantics): two different absences, and neither of them is a conduct
    assert absence == {cv.NOT_EXPRESSED, cv.NOT_RECORDED}


def test_g4_a_programme_declares_a_framework_as_data_and_a_bad_path_fails_at_declaration():
    declared = {
        "id": "PEDS_WARD_ROTATION_V0", "label": "Paediatrics · ward rotation", "specialty": "paediatrics",
        "training_stage": "PGY-2", "rotation": "general paediatrics ward",
        "source": {"document": "A programme's own objectives, as supplied", "version": "draft"},
        "criteria": [{"id": "P1", "label": "Working model", "question": "What did they say they were facing?",
                      "reads": ["reasoning.problem_representation"]}],
    }
    framework = cs.framework_from_declaration(declared)
    assert framework.source["training_stage"] == "PGY-2" and framework.source["rotation"].endswith("ward")
    assert framework.source["approval"] == cs.NOT_APPROVED          # a document is not a criterion until approved
    # ... and the declaration says nothing about anybody verifying that document, so it may NOT read a real
    # encounter's evidence. Until 2026-12-21 it did: the reading layer refused only an explicit no, and this
    # declaration simply did not mention the question (FD-CURR-01).
    assert framework.source["document_state"] == "NOT_VERIFIED_AGAINST_AN_OFFICIAL_DOCUMENT"
    assert framework.source["may_read_evidence"] is False and not cs.may_read_evidence(framework)
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.read(ct.read(EVENTS), framework)
    assert "not verified" in str(refused.value)
    # the route that IS open: the declaration says the document was verified, and says who verified it and when
    verified = cs.framework_from_declaration({**declared, "document_state": cs.VERIFIED,
                                              "source": {**declared["source"], "verified_on": "2026-09-13",
                                                         "verified_by": "the programme's own curriculum office"}})
    assert verified.source["may_read_evidence"] is True
    view = cs.read(ct.read(EVENTS), verified)
    assert view["criteria"][0]["status"] == cv.EVIDENCE_PRESENT
    # and a verification nobody signed or dated is not one
    with pytest.raises(cs.CurricularSourceError):
        cs.framework_from_declaration({**declared, "document_state": cs.VERIFIED})
    with pytest.raises(cv.CurricularViewError):                      # a field no record has: caught HERE
        cs.framework_from_declaration({**declared, "criteria": [
            {"id": "P2", "label": "x", "question": "x?", "reads": ["reasoning.empathy_expressed"]}]})
    for missing in ("id", "label", "criteria"):
        with pytest.raises(cs.CurricularSourceError):
            cs.framework_from_declaration({key: value for key, value in declared.items() if key != missing})
    with pytest.raises(cs.CurricularSourceError):
        cs.framework_from_challenge("NOT-A-CHALLENGE")


def test_g5_this_module_holds_no_curriculum_of_its_own():
    """The guard against a second parallel system: no competency code, no milestone link and no behavior sentence
    is written here. They are read from the modules that already hold them."""
    source = (ROOT / "curricular_sources.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    literals = [node.value for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    for text in literals:
        assert not re.search(r"\b(PC|MK|SBP|PBLI|ICS|PROF)\d\b", text), text      # an ACGME code
        assert not re.search(r"\bTP\d+\.ME\d", text), text                         # a Royal College link
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    assert {"competency_mapping", "curriculum"} <= imported, imported
    # and the one thing it does declare is a bridge into the record, nothing else
    import clinical_trace as trace
    paths = {path for group in cs.EVIDENCE_FIELD_PATHS.values() for path in group}
    assert paths <= cv.STEP_PATHS, paths - cv.STEP_PATHS
    assert trace.PRIORITY_SLOT and "priority" in paths


def test_g6_a_reading_built_this_way_still_cannot_write_the_record():
    trace = ct.read(EVENTS, encounter={"case_id": "synthetic"})
    before = ct.canonical(trace)
    for challenge_id in ("R1-03", "R2-05", "R3-01"):
        view = cv.interpret(trace, cs.framework_from_challenge(challenge_id))
        assert view["trace"]["trace_digest"] == trace["trace_digest"]
        said = {key: value for key, value in view.items() if key != "what_this_is_not"}
        assert "score" not in json.dumps(said).lower()   # the denial sentence is its only place
    assert ct.canonical(trace) == before
