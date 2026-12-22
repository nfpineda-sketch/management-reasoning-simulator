"""The approved structure, applied to encounters other than the demonstration.

Closing check of 2026-09-23. The three documents must come out of the shared
templates for any encounter, bank or AI-authored, without a manual correction,
an identifier or a phrase belonging to one case. What varies with the encounter
is the content, the charts, the decisions, the assessable objectives and the
pagination; what does not vary is the structure.

The analyses here are authored fixtures built from each payload's own evidence
references, so no provider is called.
"""
import json
import os
from copy import deepcopy
from io import BytesIO
from pathlib import Path

import pytest
from pypdf import PdfReader

import record_findings as findings
import report_corrections
import report_presentation as presentation
from faculty_report import render_faculty_brief_pdf
from management_trace_analysis import (PROMPT_VERSION, SCHEMA_VERSION,
                                       build_analysis_source, source_fingerprint)
from management_trace_report import render_management_trace_pdf
from test_faculty_report import brief_example


def analysis_for(payload, *, truncate=False):
    """A valid authored analysis for any frozen payload. No model is called."""
    source = build_analysis_source(payload)
    executed = [row for row in source["timeline"] if row["execution_status"] == "executed"]
    assert executed, "the fixture encounter has to contain an executed decision"
    reflections = {row["decision_ref"]: row["source_ref"] for row in source.get("reflections", [])}

    def claim(text, refs):
        return {"text": text, "evidence_refs": list(dict.fromkeys(refs))[:12]}

    claim_caps, title_caps = presentation.caps_for(PROMPT_VERSION)

    def moment(row):
        before = row["state_before"]["encounter_evidence_refs"]
        after = row["state_after"]["encounter_evidence_refs"]
        insight = (claim("The later reflection revisits this decision.", [reflections[row["source_ref"]]])
                   if row["source_ref"] in reflections else None)
        return {
            "decision_ref": row["source_ref"],
            "title": ("A" * title_caps[-1]) if truncate else "A recorded decision and its response",
            "interpretation": claim("The record before this step is described here.",
                                    [row["source_ref"]] + list(before)[:3]),
            "expected_vs_observed": claim("The stated expectation is compared with the recorded response.",
                                          [row["source_ref"]] + list(after)[:3]),
            "adaptation": claim("The next recorded change is described here.",
                                [row["source_ref"]] + [r["source_ref"] for r in executed[:2]]),
            "reflection_insight": insight,
        }

    first = executed[0]["source_ref"]
    overview = ("B" * claim_caps[-1]) if truncate else "The encounter is summarised here in one finished sentence."
    return {
        "schema_version": SCHEMA_VERSION, "prompt_version": PROMPT_VERSION,
        "source_hash": source_fingerprint(payload),
        "generated_at": "2026-09-22T00:00:00+00:00", "model": "authored-fixture-no-model-call",
        "analysis": {
            "overview": claim(overview, [first]),
            "trajectory": claim("The trajectory is summarised here.", [first]),
            "pivotal_decisions": [moment(row) for row in executed[:5]],
            "strengths": [claim("A documented behaviour worth keeping.", [first])],
            "questions": [claim("An open question for the next encounter.", [first])],
        },
    }


SYNTHETIC_CASE_ID = "synthetic_report_contract_case"


def synthetic_payload():
    """A reproducible stand-in for the saved demonstration encounter, built from the analysis module's own sample.

    Why it exists: these tests check the REPORT CONTRACT -- structure, truncation, page breaks, provenance -- and
    that contract does not depend on a particular encounter. Pinning them to `local-data/...`, which is a real saved
    encounter and is never committed, meant they were skipped in every checkout and in every level-3 run. The
    fixture is synthetic, carries no real data, and is built the same way every time, so the contract is actually
    exercised. A checkout that does have the saved encounter still uses it, so nothing that was covered is lost.
    """
    import test_management_trace_analysis as analysis
    payload = deepcopy(analysis.sample_payload())
    base = deepcopy(payload["trace"][0])
    answers = deepcopy(next(iter((payload.get("reflections") or {}).values()), {}))
    trace, reflections, prompts = [], {}, []
    for index in range(1, 7):
        row = deepcopy(base)
        row["learner_input"] = f"Synthetic management decision {index}: reassess and act."
        row["reasoning"] = {key: f"{value} (synthetic decision {index})"
                            for key, value in (base.get("reasoning") or {}).items()}
        row["decision_time_min"] = (index - 1) * 5
        row["response_time_min"] = (index - 1) * 5 + 5
        trace.append(row)
        reflections[f"decision-{index}"] = deepcopy(answers)
        prompts.append({"review_id": f"decision-{index}", "kind": "decision", "decision": index})
    # El identificador del caso vive en el estado de cada evento, como en un encuentro real: las correcciones
    # docentes se guardan por caso y dos pruebas del contrato lo leen de ahí.
    for row in trace:
        for lado in ("state_before", "state_after"):
            if isinstance(row.get(lado), dict):
                row[lado] = {**row[lado], "case_id": SYNTHETIC_CASE_ID}
    payload["trace"] = trace
    payload["reflections"] = reflections
    payload["reflection_prompts"] = prompts
    return payload


def saved_payload():
    path = Path("local-data/demo_2026-09-22/management_trace_payload.json")
    if path.exists():
        return json.loads(path.read_text())
    return synthetic_payload()


def is_synthetic(payload):
    """Whether this is the committed stand-in rather than the saved demonstration encounter.

    The saved encounter is never committed, so a checkout normally reads the stand-in. The
    builders below add evidence to the stand-in only: a real saved encounter is read exactly
    as it was recorded and nothing is written into it.
    """
    state = (payload or {}).get("trace") or [{}]
    state = state[0].get("state_before") if isinstance(state[0], dict) else {}
    return (state or {}).get("case_id") == SYNTHETIC_CASE_ID


def short_payload():
    """A two-decision encounter built from the saved one, to vary the length."""
    payload = deepcopy(saved_payload())
    payload["trace"] = payload["trace"][:2]
    payload["reflections"] = {key: value for key, value in (payload.get("reflections") or {}).items()
                              if key in {"decision-1", "decision-2"}}
    payload["reflection_prompts"] = [row for row in (payload.get("reflection_prompts") or [])
                                     if str(row.get("review_id")) in {"decision-1", "decision-2"}]
    return payload


# --- the evidence each report DEFECT is about, built from the shared payload --
#
# The regressions in `test_report_regressions.py` are not about the report contract: each one
# protects one defect, and a defect about orders needs a record that actually records an order.
# The saved demonstration encounter has all of it, and it is never committed, so without these
# builders those five tests only passed on a machine that had the private data and failed in
# every clean checkout -- which is the opposite of what a regression is for.
#
# So each test builds the trace its defect needs from the shared payload, rather than the shared
# payload carrying everything. When the saved encounter is present it is returned untouched.
#
# Everything written below is a SYNTHETIC DEVELOPMENT VALUE and not a clinical finding: the
# minutes, the lactate concentration and the work-of-breathing descriptor were chosen only so
# that the record has the shape each defect is about, and nothing here is calibrated, approved
# or read as clinical truth. The one sentence that is not invented is the engine's own line for
# a urinary catheter, copied verbatim from `family_engine._SUPPORT_ORDERS` so that what the
# record holds about urine is the narrative the engine really writes.

# Decision and response minutes: the lactate drawn at minute 0 is reported at minute 20, which
# is inside the second decision's interval and not inside the first one's.
_ORDER_TIMES = ((0, 15), (15, 35), (35, 60), (60, 65), (65, 70), (70, 75))
LACTATE_RESULT = {"collected_at_min": 0, "time_min": 20, "value_mmol_l": 3.1}
CATHETER_NARRATIVE = "Urine is collected and measured from now on; the catheter does not make any."
CATHETER_MINUTE = 35


def _with_recorded_orders(payload):
    """Studies asked for, one result arriving later, and a catheter that measures nothing."""
    trace = payload["trace"]
    for event, (start, end) in zip(trace, _ORDER_TIMES):
        event["decision_time_min"], event["response_time_min"] = start, end
        for side, minute in (("state_before", start), ("state_after", end)):
            event[side] = {**event[side], "sim_time_min": minute}
    # Decision 1 asks for two studies. Neither is drawn inside its own interval, which is why
    # the order has to be listed where it was given and not where a result turns up.
    trace[0]["interpreted_action"] = [{"type": "diagnostic", "diagnostic": "lactate"},
                                      {"type": "diagnostic", "diagnostic": "troponin"},
                                      {"type": "reassessment", "delay_min": 15}]
    # Decision 2 is where the lactate comes back. The request, the sample and the report are
    # three different minutes, and this is the one order they all belong to.
    trace[1]["action_summaries"] = list(trace[1]["action_summaries"]) + [
        {"type": "diagnostic", "diagnostic_type": "lactate", "duration_min": 0,
         "result": dict(LACTATE_RESULT)}]
    for event in trace[1:]:
        event["state_after"] = {**event["state_after"], "diagnostics": {"lactate": dict(LACTATE_RESULT)}}
    for event in trace[2:]:
        event["state_before"] = {**event["state_before"], "diagnostics": {"lactate": dict(LACTATE_RESULT)}}
    # Decision 3 asks for a control lactate, which this encounter never answers, and places the
    # catheter. The catheter order is what the resident did; the sentence that follows it is the
    # engine narrating that there is nothing to collect, which is not a measured volume of zero.
    trace[2]["interpreted_action"] = [{"type": "diagnostic", "diagnostic": "lactate"}]
    trace[2]["action_summaries"] = list(trace[2]["action_summaries"]) + [
        {"type": "urinary_catheter", "label": "urinary catheter placed", "duration_min": 4},
        {"type": "procedure", "label": CATHETER_NARRATIVE,
         "time_min": CATHETER_MINUTE, "duration_min": 0}]
    return payload


def _breathing(event, before, after):
    for side, value in (("state_before", before), ("state_after", after)):
        state = event[side]
        event[side] = {**state, "observable": {**state["observable"], "work_of_breathing": value}}


def _with_support_that_did_not_move(payload):
    """Ventilatory support given, and a respiratory descriptor that never moves after it."""
    trace = payload["trace"]
    # It moves once before the support, so the descriptor is not simply flat for the whole
    # encounter: what the record cannot settle is whether it could have answered an adjustment.
    _breathing(trace[0], "Severely increased", "Increased")
    for event in trace[1:]:
        _breathing(event, "Increased", "Increased")
    trace[1]["action_summaries"] = list(trace[1]["action_summaries"]) + [
        {"type": "oxygen", "label": "Oxygen started", "device": "nasal cannula",
         "flow_lpm": 2, "duration_min": 1}]
    for event in trace[1:]:
        event["state_after"] = {**event["state_after"],
                                "treatments": {**event["state_after"]["treatments"], "oxygen": True}}
    for event in trace[2:]:
        event["state_before"] = {**event["state_before"],
                                 "treatments": {**event["state_before"]["treatments"], "oxygen": True}}
    return payload


def payload_with_recorded_orders():
    """The shared payload, recording the orders the first four defects are about."""
    payload = saved_payload()
    return payload if not is_synthetic(payload) else _with_recorded_orders(payload)


def payload_with_support_that_did_not_move():
    """The shared payload, recording the support the held-suggestion defect is about."""
    payload = saved_payload()
    return payload if not is_synthetic(payload) else _with_support_that_did_not_move(payload)


def pages(data):
    return [" ".join(page.extract_text().split()) for page in PdfReader(BytesIO(data)).pages]


# --- the stand-in really carries what the defect regressions read -----------

def test_the_stand_in_carries_the_evidence_the_report_defects_are_about():
    """Without the saved demonstration, the five defect regressions must still have a record.

    They read the stand-in through the two builders above. If a later change empties what those
    write, the regressions would go green on an encounter that records nothing, so the fixture's
    own contract is checked here rather than inferred from five passing reports.
    """
    stages = findings.order_stages(_with_recorded_orders(synthetic_payload())["trace"])
    assert {"lactate", "troponin"} <= set(stages["trace:0"]["requested"])
    reported = [row for row in stages["trace:1"]["reported"] if row["study"] == "lactate"]
    assert [(row["requested_at_decision"], row["sampled_at_min"], row["reported_at_min"])
            for row in reported] == [(1, 0, 20)]
    assert stages["trace:2"]["requested"] == ["lactate"] and stages["trace:2"]["awaiting"] == ["lactate"]
    urine = findings.urine_evidence(_with_recorded_orders(synthetic_payload())["trace"])
    assert urine["kind"] == "narrative"
    assert findings.unresponsive_to_support(
        _with_support_that_did_not_move(synthetic_payload())["trace"]) == ["work of breathing"]


# --- the structure holds for encounters other than the demonstration --------

@pytest.mark.parametrize("builder", [saved_payload, short_payload])
def test_the_learner_structure_is_the_same_whatever_the_encounter(builder):
    payload = builder()
    printed = pages(render_management_trace_pdf(analysis_for(payload), payload, case_label="R1-05"))
    text = " ".join(printed)
    for section in ("The encounter in perspective", "Recorded patient trajectory",
                    "WHAT EACH MARK WAS", "What to carry forward", "Decisions worth revisiting",
                    "1 · WHAT YOU HAD OBSERVED", "2 · HOW YOU REASONED", "3 · WHAT YOU ORDERED",
                    "4 · WHAT YOU EXPECTED", "5 · WHAT WAS RECORDED NEXT", "Report provenance"):
        assert section in text, section


@pytest.mark.parametrize("builder", [saved_payload, short_payload])
def test_no_page_is_empty_whatever_the_encounter(builder):
    payload = builder()
    for number, page in enumerate(pages(render_management_trace_pdf(analysis_for(payload), payload)), 1):
        assert len(page.replace("MANAGEMENT REASONING SIMULATOR", "")) > 350, (number, page[:120])


def test_the_pagination_follows_the_evidence_and_is_not_fixed():
    long_pages = len(pages(render_management_trace_pdf(analysis_for(saved_payload()), saved_payload())))
    short_pages = len(pages(render_management_trace_pdf(analysis_for(short_payload()), short_payload())))
    assert short_pages < long_pages


# --- an incomplete analysis degrades without blocking the report ------------

def test_a_cut_analysis_keeps_the_record_and_says_the_interpretation_is_incomplete():
    payload = saved_payload()
    printed = pages(render_management_trace_pdf(analysis_for(payload, truncate=True), payload))
    text = " ".join(printed)
    assert "AI INTERPRETATION INCOMPLETE" in text
    assert "is not an interpretation" in text
    assert "Recorded course:" in text
    assert "Technical record" in text
    # The cut fragment is kept, and not read as a finished sentence.
    assert presentation.TRUNCATION_NOTE.strip().split(":")[0].strip("[… ") in text


def test_a_complete_analysis_says_nothing_about_being_incomplete():
    payload = saved_payload()
    text = " ".join(pages(render_management_trace_pdf(analysis_for(payload), payload)))
    assert "AI INTERPRETATION INCOMPLETE" not in text
    assert "Technical record" not in text


# --- the app and the PDFs read the same corrections -------------------------

def test_the_shared_store_is_what_a_renderer_reads_when_nothing_is_passed(tmp_path, monkeypatch):
    payload = saved_payload()
    case_id = payload["trace"][0]["state_before"]["case_id"]
    (tmp_path / (case_id + ".json")).write_text(json.dumps({"corrections": [
        {"original": "The trajectory is summarised here.",
         "replacement": "A CORRECTION FROM THE SHARED STORE.",
         "reason": "checked against the record"}]}))
    monkeypatch.setenv(report_corrections.ENV, str(tmp_path))
    text = " ".join(pages(render_management_trace_pdf(analysis_for(payload), payload)))
    assert "A CORRECTION FROM THE SHARED STORE." in text
    assert "factual correction" in text


def test_without_the_store_nothing_is_corrected(monkeypatch):
    monkeypatch.delenv(report_corrections.ENV, raising=False)
    payload = saved_payload()
    text = " ".join(pages(render_management_trace_pdf(analysis_for(payload), payload)))
    assert "The trajectory is summarised here." in text
    assert "factual correction" not in text


def test_a_faculty_record_reads_the_same_store(tmp_path, monkeypatch):
    report, record = brief_example()
    record.setdefault("payload", {}).setdefault("session", {})["state"] = {"case_id": "CE-contract-check"}
    target = next(item for item in report["analysis"]["objectives"]
                  if item["recommendation"] != "satisfactory")
    original = target["rationale"]
    (tmp_path / "CE-contract-check.json").write_text(json.dumps({"corrections": [
        {"original": original, "replacement": "A CORRECTED FACULTY RATIONALE.", "reason": "checked"}]}))
    monkeypatch.setenv(report_corrections.ENV, str(tmp_path))
    for compact in (True, False):
        assert "A CORRECTED FACULTY RATIONALE." in " ".join(
            pages(render_faculty_brief_pdf(report, record, compact=compact)))
    # The stored brief is never modified.
    assert target["rationale"] == original


def test_a_malformed_store_does_not_break_a_report(tmp_path, monkeypatch):
    payload = saved_payload()
    case_id = payload["trace"][0]["state_before"]["case_id"]
    (tmp_path / (case_id + ".json")).write_text("{not json")
    monkeypatch.setenv(report_corrections.ENV, str(tmp_path))
    assert report_corrections.for_payload(payload) == []
    assert pages(render_management_trace_pdf(analysis_for(payload), payload))
