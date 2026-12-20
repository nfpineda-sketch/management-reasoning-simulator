"""FD-MANDATE-06: the deterministic Management Trace and the curricular layer that reads it.

WHAT THESE TESTS PROTECT.

* The record is DETERMINISTIC: the same events give the same bytes, and an edited record says so.
* It never attributes what the resident did not express, and it keeps the three absences apart: what the resident
  did not say, what the runtime did not record, and where the SIMULATOR decided what happened.
* The resident's own expectation and the model's expected effect are two different fields with two different
  provenance classes, and they are never mixed.
* No language model is involved: the module imports none, and the record is a pure function of the events.
* The trace carries no curriculum: no competency, milestone, training stage or objective, and no judgment of a
  conduct. A framework reads it from outside and cannot change it; two frameworks read the SAME record.
* It reads a complete encounter, an incomplete one, an abandoned one, an older record without the Phase-0 fields,
  a turn with several orders at once, and a reassessment.
"""
import ast
import copy
import json
from pathlib import Path

import pytest

import clinical_trace as ct
import clinical_trace_example as example
import curricular_view as cv
import historical_records as hr
from test_phase3_management_trace_page import page_run  # noqa: F401  (a REAL encounter on the real page)

ROOT = Path(__file__).resolve().parent


def _event(number, *, minute, advance=15, text="Reassess in 15 minutes.", orders=(), reasoning=None,
           visible=None, before=None, events=(), limitations=None, status="executed", extensions=True):
    """One recorded turn, in the shape the encounter writes (``management_trace_v1`` plus its Phase-0 fields)."""
    event = {
        "trace_schema": "management_trace_v1", "code_version": "test",
        "decision_time_min": minute, "response_time_min": minute + advance, "elapsed_minutes": advance,
        "learner_input": text, "interpreted_action": [text], "execution_status": status,
        "reasoning": dict(reasoning or {}),
        "state_before": {"observable": dict(before or {"sbp": 90, "hr": 110})},
        "state_after": {"observable": dict(visible or {"sbp": 95, "hr": 105})},
        "results_pending": [],
    }
    if extensions:
        event["trace_extensions"] = ["phase0_v1"]
        event["orders"] = [dict(order) for order in orders]
        event["events"] = [dict(item) for item in events]
        event["time_semantics"] = [{"phrase": "in 15 minutes", "minutes": advance}]
        event["observation_snapshot"] = {"minute": minute + advance, "visible": dict(visible or {"sbp": 95, "hr": 105}),
                                         "arrest": None, "static_results_reported": [], "inconsistencies": []}
        event["limitations"] = [dict(item) for item in (limitations or ())]
        event["versions"] = {"code": "test"}
    return event


def _order(order_id, canonical, order_class, fate="EXECUTED"):
    return {"order_id": order_id, "span": canonical, "canonical": canonical, "class": order_class, "fate": fate,
            "timing": {"delay_min": 0, "wait": False}}


COMPLETE = [
    _event(1, minute=0, text="Give 1 litre of normal saline. I expect the pressure to improve. Reassess in 15 minutes.",
           orders=[_order("t0:0", "fluid normal saline 1000 mL", "fluid"), _order("t0:1", "reassessment 15 min", "reassessment")],
           reasoning={"problem_representation": "Hypotension with tachycardia after a bleed.",
                      "management_priority": "Restore circulating volume first.",
                      "expected_effect": "I expect the blood pressure to rise.",
                      "reassessment_target": "The blood pressure in fifteen minutes."},
           before={"sbp": 85, "hr": 120}, visible={"sbp": 92, "hr": 112}),
    _event(2, minute=15, orders=[_order("t1:0", "reassessment 15 min", "reassessment")],
           before={"sbp": 92, "hr": 112}, visible={"sbp": 89, "hr": 116}),
]


# -- A: the record ---------------------------------------------------------------------------------------------
def test_a1_the_same_events_give_the_same_record_byte_for_byte():
    first, second = ct.read(COMPLETE), ct.read(copy.deepcopy(COMPLETE))
    assert ct.problems(first) == [] and first["trace_digest"] == second["trace_digest"]
    assert ct.canonical(first) == ct.canonical(second)
    assert ct.reproduces(first, COMPLETE)


def test_a2_an_edited_record_says_so_and_the_steps_keep_their_order():
    trace = ct.read(COMPLETE)
    edited = copy.deepcopy(trace)
    edited["steps"][0]["priority"]["value"] = "Something the resident never wrote."
    assert any("digest does not recompute" in problem for problem in ct.problems(edited))
    out_of_order = copy.deepcopy(trace)
    out_of_order["steps"] = list(reversed(out_of_order["steps"]))
    out_of_order["trace_digest"] = ct.digest({k: v for k, v in out_of_order.items() if k != "trace_digest"})
    assert any("numbered in order" in problem for problem in ct.problems(out_of_order))


def test_a3_it_reconstructs_what_the_record_carries_step_by_step():
    step = ct.read(COMPLETE)["steps"][0]
    assert step["state_before"]["value"] == {"sbp": 85, "hr": 120} and step["state_before"]["provenance"] == ct.OBSERVED
    assert step["state_after"]["value"] == {"sbp": 92, "hr": 112}
    # what they had WHEN THEY DECIDED is the turn's opening reading; the closing one belongs to the next decision
    assert step["available_information"]["visible_at_the_decision"]["value"] == {"sbp": 85, "hr": 120}
    assert step["available_information"]["visible_after_the_turn"]["value"] == {"sbp": 92, "hr": 112}
    assert step["priority"]["value"] == "Restore circulating volume first."
    assert [order["class"] for order in step["action"]["orders"]["value"]] == ["fluid", "reassessment"]
    assert step["action"]["execution_status"]["value"] == "executed"
    assert step["expected_by_resident"]["value"] == "I expect the blood pressure to rise."
    assert step["reassessment"]["resident"]["value"] == "The blood pressure in fifteen minutes."
    assert {item["field"]: item["direction"] for item in step["observed"]["changes"]["value"]} == {"sbp": "rose", "hr": "fell"}
    assert step["decision_minute"]["value"] == 0 and step["response_minute"]["value"] == 15 and step["advance_minutes"]["value"] == 15
    assert step["links"] == {"follows_step": None, "orders_of_this_step": ["t0:0", "t0:1"], "events_follow_orders": []}
    assert ct.read(COMPLETE)["steps"][1]["links"]["follows_step"] == 1


def test_a4_what_the_resident_did_not_express_is_never_attributed_to_them():
    step = ct.read(COMPLETE)["steps"][1]
    for name in ("priority", "expected_by_resident"):
        assert step[name]["value"] == ct.NOT_EXPRESSED and step[name]["provenance"] == ct.RESIDENT_EXPRESSED
        assert step[name]["how"] is None
    # the DATA of the record, not the fixed legends that explain what an absence is and is not
    text = json.dumps({"steps": ct.read(COMPLETE)["steps"], "encounter": ct.read(COMPLETE)["encounter"]}).lower()
    for word in ("omission", "omitted", "failed", "should have", "did not recognise", "missed"):
        assert word not in text, word


def test_a5_the_two_expectations_are_different_fields_and_are_never_mixed():
    trace = ct.read(COMPLETE)
    step = trace["steps"][0]
    assert step["expected_by_resident"]["provenance"] == ct.RESIDENT_EXPRESSED
    assert step["expected_by_model"]["value"] is None and step["expected_by_model"]["provenance"] == ct.UNKNOWN
    # ...and with a profile the model's expectation appears, under its own provenance, beside the resident's
    profile = ct.Profile(id="TEST", expected_effects={"fluid": "Crystalloid adds circulating volume for a while."})
    with_profile = ct.read(COMPLETE, profile=profile)["steps"][0]
    assert with_profile["expected_by_model"]["provenance"] == ct.MODEL_DERIVED
    assert with_profile["expected_by_model"]["value"] == [{"order_class": "fluid", "order": "fluid normal saline 1000 mL",
                                                           "effect": "Crystalloid adds circulating volume for a while."}]
    assert with_profile["expected_by_resident"] == step["expected_by_resident"], "the resident's words do not change"


def test_a6_the_three_absences_are_kept_apart():
    historical = [_event(1, minute=0, extensions=False)]                      # an older encounter: no Phase-0 fields
    limited = [_event(1, minute=0, limitations=[{"kind": "unrecognized_order", "order": "give something"}])]
    assert ct.read(historical)["steps"][0]["action"]["orders"]["provenance"] == ct.UNKNOWN
    assert ct.read(historical)["steps"][0]["priority"]["value"] == ct.NOT_EXPRESSED
    assert [item["kind"] for item in ct.read(limited)["steps"][0]["limitations"]["value"]] == ["unrecognized_order"]
    legend = ct.read(COMPLETE)["absences"]
    assert set(legend) == {ct.NOT_EXPRESSED, ct.UNKNOWN, ct.NOT_RECORDED, "limitations"}
    assert "not an omission" in legend[ct.NOT_EXPRESSED]
    # a turn the encounter recorded NO reasoning for is the fourth absence, not "the resident did not say it"
    silent = _event(1, minute=0)
    silent.pop("reasoning")
    quiet = ct.read([silent])["steps"][0]
    assert quiet["priority"]["value"] == ct.NOT_RECORDED and quiet["priority"]["provenance"] == ct.UNKNOWN


def test_a7_a_record_without_the_phase_0_fields_still_reads_and_never_raises():
    trace = ct.read([_event(1, minute=0, extensions=False), _event(2, minute=15, extensions=False)])
    assert ct.problems(trace) == []
    assert trace["steps"][0]["state_before"]["value"] == {"sbp": 90, "hr": 110}
    assert trace["steps"][0]["available_information"]["inconsistencies"]["provenance"] == ct.UNKNOWN


def test_a8_an_incomplete_an_abandoned_and_an_empty_encounter_are_all_readable():
    held = [_event(1, minute=0, status="clarification_required", orders=[_order("t0:0", "norepinephrine", "vasopressor", fate="HELD")])]
    assert ct.read(held)["steps"][0]["action"]["execution_status"]["value"] == "clarification_required"
    assert ct.read(held)["steps"][0]["action"]["orders"]["value"][0]["fate"] == "HELD"
    abandoned = COMPLETE[:1]                                                  # the encounter stops after one turn
    assert ct.problems(ct.read(abandoned)) == [] and ct.read(abandoned)["encounter"]["turns"]["value"] == 1
    empty = ct.read([])
    assert ct.problems(empty) == [] and empty["steps"] == [] and empty["encounter"]["last_minute"]["provenance"] == ct.UNKNOWN


def test_a9_several_interventions_in_one_turn_are_each_recorded_with_their_own_fate():
    many = [_event(1, minute=0, text="Give fluid, transfuse two units and start norepinephrine at 5 mcg/min.",
                   orders=[_order("t0:0", "fluid normal saline 1000 mL", "fluid"),
                           _order("t0:1", "blood 2 units", "blood"),
                           _order("t0:2", "norepinephrine 5 mcg/min", "vasopressor", fate="NOT_EXECUTED")],
                   events=[{"kind": "transfusion_started", "minute": 2, "label": "Red cells running",
                            "source": "engine", "follows_orders": ["t0:1"]}])]
    step = ct.read(many)["steps"][0]
    assert [(order["class"], order["fate"]) for order in step["action"]["orders"]["value"]] == [
        ("fluid", "EXECUTED"), ("blood", "EXECUTED"), ("vasopressor", "NOT_EXECUTED")]
    assert step["observed"]["events"]["value"][0]["follows_orders"] == ["t0:1"]
    assert step["links"]["events_follow_orders"] == ["t0:1"]
    # the model's expectation covers the orders that RAN, never the one that did not
    profile = ct.Profile(id="TEST", expected_effects={"fluid": "Volume.", "blood": "Red cells.", "vasopressor": "Tone."})
    classes = {item["order_class"] for item in ct.read(many, profile=profile)["steps"][0]["expected_by_model"]["value"]}
    assert classes == {"fluid", "blood"}


# -- B: what it must not be ------------------------------------------------------------------------------------
def _imports_of(name):
    tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
    found = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    return found | {str(node.module).split(".")[0] for node in ast.walk(tree)
                    if isinstance(node, ast.ImportFrom) and node.module}


def test_b1_no_language_model_is_imported_reached_or_needed():
    for name in ("clinical_trace.py", "curricular_view.py", "clinical_trace_example.py"):
        imports = _imports_of(name)
        for banned in ("openai", "ai_interpreter", "management_trace_analysis", "faculty_analysis", "streamlit",
                       "family_engine", "clinical_core", "runtime_authority", "app"):
            assert banned not in imports, (name, banned, sorted(imports))
        text = (ROOT / name).read_text(encoding="utf-8").lower()
        for word in ("prompt_version", "max_output_tokens", "llm", "gpt-"):
            assert word not in text, (name, word)


def test_b1b_reading_a_record_loads_no_provider_client_in_a_fresh_process():
    """The decisive check, and the one a static import list cannot make: in a PROCESS OF ITS OWN, read a record,
    build the example's profile, render it and interpret it from both frameworks -- then ask the interpreter which
    modules got loaded. A provider client reached through any path, however indirect or deferred, would be there.
    (A textual import closure is not this test: in this repository almost every module is reachable from almost
    every other, so the question that means something is what a real reading actually loads.)"""
    import subprocess
    import sys
    program = """
import json, sys
import clinical_trace as ct, curricular_view as cv, clinical_trace_example as example
trace = ct.read(example.events(), encounter=example.ENCOUNTER, profile=example.profile())
assert ct.problems(trace) == [], ct.problems(trace)
ct.render(trace)
cv.readings(trace, cv.FRAMEWORKS)
print(json.dumps(sorted({name.split('.')[0] for name in sys.modules})))
"""
    done = subprocess.run([sys.executable, "-c", program], cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-2000:]
    loaded = set(json.loads(done.stdout))
    for banned in ("openai", "anthropic", "httpx", "requests", "streamlit", "ai_interpreter",
                   "management_trace_analysis", "faculty_analysis", "app"):
        assert banned not in loaded, (banned, sorted(loaded))


def test_b2_the_trace_carries_no_curriculum_and_judges_no_conduct():
    trace = ct.read(COMPLETE)
    text = json.dumps({"steps": trace["steps"], "encounter": trace["encounter"]}).lower()
    for word in ("competency", "milestone", "objective", "epa", "pgy", "rotation", "satisfactory",
                 "needs_improvement", "score", "grade", "correct", "incorrect", "appropriate", "inappropriate"):
        assert word not in text, word
    # ...and the one place those words MAY appear is the fixed sentence that says the record does not carry them
    assert "no competency, milestone, training stage or objective" in trace["what_it_is_not"]
    source = (ROOT / "clinical_trace.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    imports |= {str(node.module).split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    for banned in ("objectives", "curriculum", "curriculum_runtime", "progress_store", "curricular_view"):
        assert banned not in imports, banned


def test_b3_a_profile_adds_readings_and_cannot_add_a_judgment():
    profile = ct.Profile(id="LOUD", expected_effects={"fluid": "The patient is stable and resuscitated."},
                         forbidden_claims=("stable", "resuscitated"))
    trace = ct.read(COMPLETE, profile=profile)
    assert ct.claim_problems(trace, profile), "a reading that claims control must be refused"
    assert ct.claim_problems(ct.read(COMPLETE), None) == [], "with no profile there is no reading to refuse"
    # the resident's own words are never censored, whatever they say
    said = [_event(1, minute=0, reasoning={"rationale": "I think the patient is now stable."})]
    assert ct.claim_problems(ct.read(said, profile=profile), profile) == []


# -- C: the curricular layer -----------------------------------------------------------------------------------
def test_c1_two_frameworks_read_the_same_record_and_neither_changes_it():
    trace = ct.read(COMPLETE)
    before = ct.canonical(trace)
    views = cv.readings(trace, cv.FRAMEWORKS)
    assert ct.canonical(trace) == before, "reading a trace must not touch it"
    assert {view["trace"]["trace_digest"] for view in views.values()} == {trace["trace_digest"]}
    assert set(views) == {"EM_RESUSCITATION_V1", "IM_WARD_V1"}
    em = {item["criterion_id"]: item["status"] for item in views["EM_RESUSCITATION_V1"]["criteria"]}
    im = {item["criterion_id"]: item["status"] for item in views["IM_WARD_V1"]["criteria"]}
    assert em["EM2"] == cv.EVIDENCE_PRESENT and em["EM4"] == cv.EVIDENCE_PRESENT
    assert im["IM1"] == cv.EVIDENCE_PRESENT and im["IM5"] == cv.EVIDENCE_PRESENT
    assert em != im, "two frameworks read the same record differently"


def test_c2_a_reading_states_no_judgment_and_no_score():
    view = cv.interpret(ct.read(COMPLETE), cv.EMERGENCY_MEDICINE)
    text = json.dumps(view["criteria"]).lower()                 # the reading itself, not the sentence that frames it
    for word in ("satisfactory", "needs_improvement", "score", "points", "grade", "pass", "fail", "met", "unmet",
                 "correct", "incorrect", "level"):
        assert word not in text, word
    assert "never a judgment" in view["what_this_is_not"] and "nothing is scored" in view["what_this_is_not"]
    assert {item["status"] for item in view["criteria"]} <= {cv.EVIDENCE_PRESENT, cv.NO_EVIDENCE}


def test_c3_an_absence_is_reported_as_an_absence_of_evidence_never_as_a_failure():
    quiet = ct.read([_event(1, minute=0, reasoning={})])
    view = cv.interpret(quiet, cv.EMERGENCY_MEDICINE)
    silent = {item["criterion_id"]: item for item in view["criteria"]}
    assert silent["EM2"]["status"] == cv.NO_EVIDENCE and silent["EM2"]["steps"] == []
    assert "never a failure" in view["what_this_is_not"] or "not a failure" in view["what_this_is_not"]


def test_c4_a_step_the_simulator_decided_is_reported_as_unreadable():
    limited = ct.read([_event(1, minute=0, limitations=[{"kind": "recorded_not_modelled", "order": "ondansetron"}])])
    view = cv.interpret(limited, cv.EMERGENCY_MEDICINE)
    assert view["criteria"][0]["steps_where_the_simulator_decided"] == [1]
    for item in view["criteria"]:
        for step in item["steps"]:
            assert step["limitations"] == ["recorded_not_modelled"]


def test_c5_a_framework_can_only_name_fields_a_trace_has():
    with pytest.raises(cv.CurricularViewError):
        cv.Criterion("X", "x", "x?", ("what_the_resident_knew",))
    assert cv.Criterion("OK", "ok", "ok?", ("priority", "observed.changes"))


def test_c6_a_record_that_does_not_check_out_is_not_read_at_all():
    broken = copy.deepcopy(ct.read(COMPLETE))
    broken["steps"][0]["priority"]["value"] = "invented"
    with pytest.raises(cv.CurricularViewError):
        cv.interpret(broken, cv.EMERGENCY_MEDICINE)


def test_a10_the_origin_of_each_slot_is_the_encounter_s_own_and_composed_text_is_not_the_resident_s_words():
    """A phrase the APPLICATION composed, and one the resident stated for an earlier decision, are not read as
    stated here. The encounter records where each slot came from and this record repeats it, nothing else."""
    events = [_event(1, minute=0, text="Start norepinephrine at 5 mcg/min.",
                     orders=[_order("t0:0", "norepinephrine start 5 mcg/min", "norepinephrine")],
                     reasoning={"problem_representation": "Haemorrhagic shock.",
                                "management_priority": "improve arterial pressure",
                                "expected_effect": "A higher perfusion pressure.",
                                "slot_provenance": {"problem_representation": "carried",
                                                    "management_priority": "composed",
                                                    "expected_effect": "completed"}})]
    step = ct.read(events)["steps"][0]
    assert step["priority"]["how"] == "composed" and step["priority"]["own_words"] is False
    assert step["reasoning"]["problem_representation"]["how"] == "carried"
    assert step["reasoning"]["problem_representation"]["own_words"] is True       # their words, from an earlier turn
    assert step["expected_by_resident"]["how"] == "completed" and step["expected_by_resident"]["own_words"] is True
    assert all(part["how"] != "stated" for part in
               (step["priority"], step["reasoning"]["problem_representation"], step["expected_by_resident"]))


def test_a11_a_slot_whose_origin_was_not_recorded_is_not_read_as_stated():
    """The fourth absence: text is there, but the encounter did not record where it came from. Claiming "stated"
    would be a claim about the resident, so the record says NOT_RECORDED and the legend explains it."""
    events = [_event(1, minute=0, reasoning={"management_priority": "Restore circulating volume."})]
    trace = ct.read(events)
    assert trace["steps"][0]["priority"]["how"] == ct.NOT_RECORDED
    assert trace["steps"][0]["priority"]["own_words"] is None
    assert trace["steps"][0]["priority"]["value"] == "Restore circulating volume."
    assert ct.NOT_RECORDED in trace["how_legend"] and "NOT read as stated" in trace["how_legend"][ct.NOT_RECORDED]


def test_a12_an_execution_status_the_runtime_never_recorded_is_not_read_as_not_executed():
    """"Not executed" is a CONDUCT. An encounter that recorded neither word says nothing about it, and other
    readers of this repository read that same absence the opposite way, so it stays UNKNOWN here."""
    event = _event(1, minute=0, extensions=False)
    event.pop("execution_status")
    step = ct.read([event])["steps"][0]
    assert step["action"]["execution_status"]["value"] is None
    assert step["action"]["execution_status"]["provenance"] == ct.UNKNOWN
    # ...and the two words the encounter does write are read as written
    for recorded, expected in (({"execution_status": "executed"}, "executed"), ({"executed": False}, "not_executed")):
        again = ct.read([{**event, **recorded}])["steps"][0]["action"]["execution_status"]
        assert (again["value"], again["provenance"]) == (expected, ct.OBSERVED)


def test_a13_both_readings_of_a_turn_use_the_encounter_s_own_list_of_visible_fields():
    """The opening and the closing reading have to be the same KIND of reading, or nothing can be compared. The
    list is the encounter's own (``trace_phase0._VISIBLE``): a field it hides is not shown here, and a field it
    derives for the screen is not lost here."""
    import trace_phase0
    hidden_by_the_encounter = "extremities"
    assert hidden_by_the_encounter not in trace_phase0._VISIBLE, "this test is about a field the encounter hides"
    events = [_event(1, minute=0, before={"sbp": 85, "hr": 120, hidden_by_the_encounter: "Cool"},
                     visible={"sbp": 92, "hr": 112, "map": 70}),
              _event(2, minute=15, before={}, visible={"sbp": 100, "hr": 104, "map": 79})]
    first, second = ct.read(events)["steps"]
    assert hidden_by_the_encounter not in first["available_information"]["visible_at_the_decision"]["value"]
    # the mean pressure is absent from the FIRST opening reading, and that is reported, not dropped
    assert {item["field"] for item in first["observed"]["not_comparable"]["value"]} == {"map"}
    # and from the second turn on it compares with itself, because the opening reading is the screen they had
    assert second["available_information"]["visible_at_the_decision"]["value"]["map"] == 70
    assert {item["field"]: item["direction"] for item in second["observed"]["changes"]["value"]}["map"] == "rose"


def test_a14_a_malformed_record_is_named_not_thrown():
    """The curricular layer refuses to read on this answer alone, so it must always BE an answer."""
    for broken in ({"record_type": ct.RECORD_TYPE, "schema": ct.SCHEMA, "version": ct.VERSION, "encounter": {},
                    "steps": {"not": "a list"}, "trace_digest": "x"},
                   {"record_type": ct.RECORD_TYPE, "schema": ct.SCHEMA, "version": ct.VERSION, "encounter": {},
                    "steps": ["not a step"], "trace_digest": "x"}):
        assert ct.problems(broken), broken
    trace = ct.read(COMPLETE)
    without_legend = {key: value for key, value in trace.items() if key != "absences"}
    assert any("absences" in problem for problem in ct.problems(without_legend)), \
        "the legend that says an absence is not a failure is part of the record"


def test_b4_a_profile_cannot_smuggle_a_judgment_a_score_or_a_competency():
    """FD-CT-03: a profile adds READINGS. The forbidden vocabulary is this MODULE's, not the profile's own
    honesty -- a profile that declares no forbidden word of its own is checked just the same, and a record that
    carries such a reading is UNREADABLE, so the curricular layer will not read it either."""
    judge = ct.Profile(id="JUDGE", expected_effects={
        "fluid": "Inappropriate choice: the resident should have transfused first. Score 2/5, below the milestone."},
        state_reading=lambda visible: "Unsatisfactory resuscitation: competency not met.")
    trace = ct.read(COMPLETE, profile=judge)
    assert ct.claim_problems(trace, judge), "the module's own vocabulary catches it"
    assert ct.claim_problems(trace), "...even when the profile is not handed over"
    assert ct.problems(trace), "a record carrying a judgment cannot be read"
    with pytest.raises(cv.CurricularViewError):
        cv.interpret(trace, cv.EMERGENCY_MEDICINE)
    # the resident's own words are never censored: the same sentence from the resident is kept
    said = ct.read([_event(1, minute=0, reasoning={"management_priority": "My score should have been higher."})])
    assert ct.problems(said) == [] and ct.claim_problems(said) == []


def test_c7_a_criterion_that_names_a_field_that_does_not_exist_fails_when_it_is_DECLARED():
    """A typo in a declaration must not reach a reviewer as "no evidence in this record", which is exactly what a
    real absence looks like. The valid paths come from a real step of this version of the record, not from a list
    kept by hand."""
    for path in ("reasoning.empathy_expressed", "observed.chnages", "action.orderz", "priority.value.text"):
        with pytest.raises(cv.CurricularViewError):
            cv.Criterion("X", "x", "x?", (path,))
    cv.Criterion("OK", "x", "x?", ("reasoning.problem_representation", "observed.changes"))   # a real one is fine
    assert "reasoning.problem_representation" in cv.STEP_PATHS and "reasoning.empathy_expressed" not in cv.STEP_PATHS


def test_c8_the_reading_keeps_the_absences_apart_instead_of_showing_one_empty_cell():
    """The record distinguishes "the encounter observed it and nothing moved" from "the runtime recorded nothing"
    and from "the resident did not express it". So does the reading: a criterion without evidence says WHICH."""
    flat = _event(1, minute=0, before={"sbp": 90, "hr": 110}, visible={"sbp": 90, "hr": 110})   # nothing moved
    silent = _event(2, minute=15, before={}, visible={}, extensions=False)                      # nothing recorded
    silent.pop("state_after"), silent.pop("state_before")
    trace = ct.read([flat, silent])
    view = cv.interpret(trace, cv.EMERGENCY_MEDICINE)
    response = next(item for item in view["criteria"] if item["criterion_id"] == "EM6")
    said = {entry["step"]: {gap["path"]: gap["absence"] for gap in entry["absences"]} for entry in response["absences"]}
    assert said[1]["observed.changes"] == cv.OBSERVED_AND_EMPTY
    assert said[2]["observed.changes"] == cv.NOT_RECORDED
    # and a slot the resident did not express is neither of those two
    priority = next(item for item in view["criteria"] if item["criterion_id"] == "EM2")
    assert {gap["absence"] for entry in priority["absences"] for gap in entry["absences"]} == {cv.NOT_EXPRESSED}


def test_c9_a_criterion_that_reads_a_GROUP_still_sees_how_each_phrase_reached_the_record():
    """FD-CT-04 exists because the origin has to travel WITH the text. It travels through the group reading too:
    a phrase the application composed is marked as composed there as well, not just in the record."""
    events = [_event(1, minute=0, reasoning={"problem_representation": "Haemorrhagic shock.",
                                             "rationale": "The pressure is falling.",
                                             "slot_provenance": {"problem_representation": "composed",
                                                                 "rationale": "stated"}})]
    trace = ct.read(events)
    framework = cv.Framework(id="G", label="group", criteria=(cv.Criterion("G1", "all of it", "?", ("reasoning",)),))
    carried = cv.interpret(trace, framework)["criteria"][0]["steps"][0]["evidence"][0]["value"]
    assert carried["problem_representation"]["how"] == "composed"
    assert carried["problem_representation"]["own_words"] is False
    assert carried["rationale"]["how"] == "stated" and carried["rationale"]["own_words"] is True


def test_c10_a_reading_cannot_reach_back_into_the_record_even_by_accident():
    """"It does not copy or modify it" has to be true of the VALUES too: a consumer that edits its own view must
    not be editing the record, or a second framework could no longer read it."""
    trace = ct.read(COMPLETE)
    before = ct.canonical(trace)
    view = cv.interpret(trace, cv.EMERGENCY_MEDICINE)
    orders = next(item for item in view["criteria"] if item["criterion_id"] == "EM3")["steps"][0]["evidence"][0]
    orders["value"][0]["fate"] = "NOT_EXECUTED"
    orders["value"][0]["class"] = "vasopressor"
    assert ct.canonical(trace) == before, "the record did not move"
    assert ct.problems(trace) == [] and cv.interpret(trace, cv.INTERNAL_MEDICINE)["criteria"]


# -- D: real encounters, not fixtures ----------------------------------------------------------------------------
def test_d1_the_real_page_s_own_events_are_read_with_the_resident_s_words_exactly_as_typed(page_run):
    """The strongest evidence: the events of a REAL encounter on the real page, read by this module alone."""
    events = page_run["events"]
    trace = ct.read(events, encounter={"case_id": "gi_bleed_57m"})
    assert ct.problems(trace) == []
    assert trace["encounter"]["turns"]["value"] == len(events) >= 2
    assert ct.reproduces(trace, events, encounter={"case_id": "gi_bleed_57m"})
    said = [step for step in trace["steps"] if step["expected_by_resident"]["value"] != ct.NOT_EXPRESSED]
    assert said, "this encounter typed an expectation: the trace must carry it"
    typed = said[0]["expected_by_resident"]["value"]
    assert typed.lower() in json.dumps(events).lower(), "the words are the resident's own, unchanged"
    assert said[0]["expected_by_resident"]["provenance"] == ct.RESIDENT_EXPRESSED
    # every step of a real encounter carries its clock, what was visible and what became of each order
    for step in trace["steps"]:
        assert step["decision_minute"]["provenance"] == ct.OBSERVED
        assert step["available_information"]["visible_at_the_decision"]["provenance"] == ct.OBSERVED
        assert step["action"]["submission"]["provenance"] == ct.OBSERVED
        assert step["action"]["orders"]["provenance"] == ct.OBSERVED


def test_d2_a_real_encounter_reads_the_same_from_two_frameworks_and_the_record_does_not_move(page_run):
    trace = ct.read(page_run["events"], encounter={"case_id": "gi_bleed_57m"})
    before = ct.canonical(trace)
    views = cv.readings(trace, cv.FRAMEWORKS)
    assert ct.canonical(trace) == before
    assert {view["trace"]["trace_digest"] for view in views.values()} == {trace["trace_digest"]}
    em = {item["criterion_id"]: item["status"] for item in views["EM_RESUSCITATION_V1"]["criteria"]}
    assert em["EM3"] == cv.EVIDENCE_PRESENT and em["EM4"] == cv.EVIDENCE_PRESENT


def test_d3_the_ten_development_paths_of_both_gi_cases_read_deterministically():
    import test_gi_management_trace_paths as paths
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        for path_id in ("A", "H"):                                    # one with treatment, one without
            result = paths.run_path(path_id, case_id)
            events = result["run"].entries
            trace = ct.read(events, encounter={"case_id": case_id, "path": path_id})
            assert ct.problems(trace) == [], (case_id, path_id, ct.problems(trace))
            assert ct.reproduces(trace, events, encounter={"case_id": case_id, "path": path_id})
            assert trace["encounter"]["turns"]["value"] == len(events)
            for step in trace["steps"]:
                # NOBODY TYPED THIS: a scripted development path is AUTHORED, never the resident's words
                assert step["action"]["text"]["provenance"] == ct.AUTHORED, step["action"]["text"]
                assert step["action"]["text"]["value"], "the scripted text is still in the record, as written"
                # and the encounter recorded no reasoning at all, which is not "the resident did not express it"
                assert step["priority"]["value"] == ct.NOT_RECORDED
                assert step["priority"]["provenance"] == ct.UNKNOWN


def test_d4_the_real_page_s_own_slot_provenance_is_what_the_record_repeats(page_run):
    """On the real page the first turn's priority is COMPOSED by the application and the second turn's working
    model is CARRIED from the first. Neither is read as stated, and the second turn's text is identical to the
    first's -- which is exactly why its origin has to travel with it."""
    trace = ct.read(page_run["events"], encounter={"case_id": "gi_bleed_57m"})
    first, second = trace["steps"][0], trace["steps"][1]
    assert first["priority"]["how"] == "composed" and first["priority"]["own_words"] is False
    assert second["reasoning"]["problem_representation"]["how"] == "carried"
    assert (second["reasoning"]["problem_representation"]["value"]
            == first["reasoning"]["problem_representation"]["value"])
    assert second["reasoning"]["problem_representation"]["how"] != first["reasoning"]["problem_representation"]["how"]
    assert second["priority"]["value"] == ct.NOT_EXPRESSED        # the second turn named no priority of its own


# -- E: the published example ------------------------------------------------------------------------------------
def test_e1_the_published_example_is_reproduced_byte_for_byte_from_its_captured_events():
    """The worked example of the report is not a picture of a record: it is a sealed record (FD-RECORD-01..04)
    computed from the encounter's captured events, and rebuilding it HERE gives the same bytes -- no page run, no
    model call, no edit in place. The FIRST representation stays where it is and the one in force names it."""
    first = json.loads(example.FIRST_RECORD_PATH.read_text(encoding="utf-8"))
    assert hr.record_problems(first) == [] and first["provenance"]["record_id"] == example.FIRST_RECORD_ID
    assert first["provenance"]["supersedes"] is None, "the first representation succeeds nothing"
    # The chain, walked whole: each representation names the one immediately before it by name AND by the sha256 of
    # the file as it stands, so an earlier one that was edited breaks the link instead of passing quietly. Walking it
    # (instead of naming two links by hand) is what keeps this test true of a chain of any length: the next successor
    # adds a link and changes nothing here.
    previous = json.loads(example.PREVIOUS_RECORD_PATH.read_text(encoding="utf-8"))
    assert previous["provenance"]["record_id"] == example.PREVIOUS_RECORD_ID
    stored = json.loads(example.RECORD_PATH.read_text(encoding="utf-8"))
    assert stored["provenance"]["supersedes"] == {"record": example.PREVIOUS_RECORD_PATH.name,
                                                  "file_sha256": hr.file_sha256(example.PREVIOUS_RECORD_PATH)}
    walked, seen = stored, [example.RECORD_PATH.name]
    while walked["provenance"]["supersedes"] is not None:
        named = walked["provenance"]["supersedes"]
        earlier = example.RECORD_PATH.parent / named["record"]
        assert earlier.exists(), f"a representation names {named['record']}, which is not published"
        assert hr.file_sha256(earlier) == named["file_sha256"], f"{named['record']} is not the file it was named by"
        walked, _ = json.loads(earlier.read_text(encoding="utf-8")), seen.append(named["record"])
        assert hr.record_problems(walked) == []
    assert walked["provenance"]["record_id"] == example.FIRST_RECORD_ID, "the chain ends at the first representation"
    assert len(seen) == len(set(seen)) and example.FIRST_RECORD_PATH.name in seen
    rebuilt = example.reproduce()
    assert rebuilt == stored, "the published example is not what this code produces: publish a SUCCESSOR record"
    assert hr.record_problems(stored) == [] and hr.index_problems() == []
    trace = stored["trace"]
    assert ct.problems(trace) == []
    assert trace["trace_digest"] == ct.read(example.events(), encounter=example.ENCOUNTER,
                                            profile=example.profile())["trace_digest"]
    assert stored["events_capture"]["sha256"] == hr.file_sha256(example.EVENTS_PATH)
    # the representation names WHAT it read, WHICH code read it and WHAT came out
    assert stored["representation"] == ct.representation(trace) == {
        "schema": ct.SCHEMA, "version": ct.VERSION,
        "events_digest": ct.digest(example.events()), "trace_digest": trace["trace_digest"]}
    assert ct.reads_the_same_events(trace, example.events())
    assert not ct.reads_the_same_events(trace, example.events()[:1])
    assert {key: view["trace"]["trace_digest"] for key, view in stored["views"].items()} == \
           {key: trace["trace_digest"] for key in stored["views"]}


def test_e2_the_published_example_names_no_competency_and_judges_no_conduct():
    stored = json.loads(example.RECORD_PATH.read_text(encoding="utf-8"))
    text = json.dumps({"steps": stored["trace"]["steps"], "encounter": stored["trace"]["encounter"]}).lower()
    for word in ("milestone", "epa", "acgme", "pgy", "competency", "score", "grade", "satisfactory", "fail"):
        assert word not in text, word
    for view in stored["views"].values():                        # a reading names a criterion and still judges none
        assert all(item["status"] in (cv.EVIDENCE_PRESENT, cv.NO_EVIDENCE) for item in view["criteria"])
        assert "never a judgment" in view["what_this_is_not"]


def test_e3_the_record_reads_as_text_with_no_model_call_and_keeps_every_absence(page_run):
    """FD-MANDATE-06 asks for a trace a resident and a faculty member can read WITHOUT an AI call. The rendering
    is a pure function of the record: every line is a field, every provenance is shown, and absence is printed."""
    trace = ct.read(page_run["events"], encounter={"case_id": "gi_bleed_57m"}, profile=example.profile())
    text = ct.render(trace)
    assert ct.render(trace) == text                                   # deterministic
    assert "step 1: minute 0 -> 15" in text and "step 2: minute 15 -> 30" in text
    assert "Priority expressed [RESIDENT_EXPRESSED, composed]:" in text      # the composed priority says so
    # every line of a multi-line field stays inside that field, marked, and none of it floats free
    body = text.split("What this is not:")[0]
    for line in body.split("\n"):
        assert not line or line.startswith("   ") or line.startswith("--") or line.startswith("CLINICAL") \
            or line.startswith("encounter:") or line.startswith("turns:"), repr(line)
    assert "     | **Management priority:**" in text, "the guided block is marked as part of the action's own text"
    assert "[MODEL_DERIVED]" in text and "[OBSERVED]" in text
    assert ct.NOT_EXPRESSED in text                                   # the priority the second turn did not express
    steps_only = text.split("What this is not:")[0].lower()           # the closing legend NAMES what it excludes
    for word in ("milestone", "competency", "score", "satisfactory"):
        assert word not in steps_only, word
    # the resident's own words reach the text unchanged
    assert "A higher perfusion pressure while the source is controlled" in text


# -- F: the three layers of the contract -------------------------------------------------------------------------
def test_f1_the_same_evidence_under_newer_code_is_a_SUCCESSOR_representation_not_a_correction(monkeypatch):
    """The guarantee the persistence contract rests on: the events are one thing, the reading of them another.
    Newer code reading the SAME events keeps the evidence digest and changes the record's own digest, so the two
    readings can sit side by side and the older encounter is never retroactively rewritten."""
    first = ct.read(COMPLETE, encounter={"case_id": "x"})
    monkeypatch.setattr(ct, "VERSION", "CT-TEST-NEXT")
    later = ct.read(COMPLETE, encounter={"case_id": "x"})
    assert ct.representation(first)["events_digest"] == ct.representation(later)["events_digest"]
    assert ct.representation(first)["trace_digest"] != ct.representation(later)["trace_digest"]
    assert ct.representation(later)["version"] == "CT-TEST-NEXT"
    # and both say they read these events, which is what a store checks before showing one beside the other
    assert ct.reads_the_same_events(first, COMPLETE) and ct.reads_the_same_events(later, COMPLETE)
    assert ct.problems(first) == [] and ct.problems(later) == []


def test_f2_a_curricular_reading_names_the_record_it_read_and_never_enters_it():
    """The third layer: an interpretation is bound to the representation it read, and the representation does not
    carry it. A curriculum that changes tomorrow cannot change what this encounter recorded."""
    trace = ct.read(COMPLETE, encounter={"case_id": "x"})
    before = ct.canonical(trace)
    views = cv.readings(trace, cv.FRAMEWORKS)
    for view in views.values():
        assert view["trace"]["trace_digest"] == trace["trace_digest"]
        assert view["framework"]["id"] in {item.id for item in cv.FRAMEWORKS}
    assert ct.canonical(trace) == before
    assert "criteria" not in trace and "framework" not in trace and "views" not in trace
