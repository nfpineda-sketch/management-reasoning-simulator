"""R4 development witness: a real series of orders beyond the pilot frontier.

The requests, delays, actual endoscopy and laboratory deliveries are executed
by the existing order pipeline, not scheduled as a physiological script. This
does not change the pilot or assert that the simulated treatment is clinically
approved. The 240-minute horizon is the existing source-outcome review horizon.
"""
from copy import deepcopy

import pytest

import family_engine
from laboratory_route.encounter import DevelopmentEncounter

CASES = ("gi_bleed_57m", "gi_bleed_72f")
HORIZON = 240
VOLUME = ("Give 1 litre of normal saline over 15 minutes. "
          "Transfuse 2 units of packed red cells. Reassess in 15 minutes.")
CONSULT = "Consult gastroenterology for urgent endoscopy. Reassess in 15 minutes."
RESCUE = "Transfuse 2 units of packed red cells. Reassess in 15 minutes."
LABS = "Send a hemoglobin and lactate. Reassess in 15 minutes."


def _scenario(encounter):
    return encounter.encounter.shadow.runner.replay_input().to_dict()["scenario"]


def _hemostasis(scenario):
    return [c for c in scenario["contributors"] if c["type"] == "endoscopic_hemostasis"]


def _source_minute(encounter):
    return encounter.state["family_state"].get("endoscopy_at")


def _order(encounter, text):
    entry = encounter.order(text)
    assert entry["executed"] and not entry["terminal_locked"]
    assert not entry["ledger_problems"]
    assert not encounter.encounter.shadow.gaps and not encounter.encounter.shadow.failures
    return entry


def play(case):
    encounter = DevelopmentEncounter(case, generation=f"r4-{case}")
    _order(encounter, VOLUME)
    request = _order(encounter, CONSULT)
    # A request is not a receipt of a procedure, or its physiological effect.
    assert any(s.get("type") == "consult" for s in request["action_summaries"])
    assert _source_minute(encounter) is None and not _hemostasis(_scenario(encounter))
    _order(encounter, "Reassess in 30 minutes.")
    assert _source_minute(encounter) is None and not _hemostasis(_scenario(encounter))
    first_lab = _order(encounter, LABS)
    first_attempt = {
        "minute": encounter.encounter.minute,
        "legacy_hb": encounter.state["family_state"]["hemoglobin"],
        "core_result": deepcopy(encounter.state["diagnostics"]["hemoglobin"]),
    }
    _order(encounter, "Reassess in 30 minutes.")
    deferred = _source_minute(encounter) is None
    if deferred:
        # Explicit alternative synthetic management using the already-authored
        # blood order, not an automatic rescue or change of a clinical threshold.
        assert any("defers endoscopy" in s.get("label", "")
                   for entry in encounter.encounter.entries for s in entry["action_summaries"])
        assert not _hemostasis(_scenario(encounter))
        _order(encounter, RESCUE)
    assert _source_minute(encounter) is not None
    _order(encounter, LABS)
    while encounter.encounter.minute < HORIZON:
        remaining = HORIZON - encounter.encounter.minute
        _order(encounter, f"Reassess in {min(30, remaining)} minutes.")
    assert encounter.encounter.minute == HORIZON
    return encounter, first_lab, deferred, first_attempt


@pytest.mark.parametrize("case,completion,deferred", [
    (CASES[0], 75, False),
    (CASES[1], 120, True),
])
def test_real_encounter_continues_after_request_and_actual_hemostasis(case, completion, deferred):
    encounter, first_lab, actual_deferred, first_attempt = play(case)
    assert actual_deferred == deferred
    assert _source_minute(encounter) == completion
    session = encounter.encounter.shadow
    scenario = _scenario(encounter)
    # The one physiological contributor derives from the actual logistical
    # completion, never from the order's minute or an invented schedule.
    assert [c["completes_at_minute"] for c in _hemostasis(scenario)] == [completion]
    procedure = [s for e in encounter.encounter.entries for s in e["action_summaries"]
                 if s.get("type") == "procedure" and "performed upper endoscopy" in s.get("label", "")]
    assert len(procedure) == 1 and procedure[0]["time_min"] == completion
    assert first_lab["decision_time_min"] == 60
    assert any(e["decision_time_min"] >= completion for e in encounter.encounter.entries)
    assert len(encounter.specimens) == 4
    assert all(r["released_at_min"] is not None for r in encounter.specimens.values())
    assert max(r["sample_result"]["collected_at_min"] for r in encounter.specimens.values()) >= completion

    # Counterfactual replay of the identical accepted inputs, with *only* the
    # completed hemostasis removed. No overlaid values or new physiology.
    without = deepcopy(scenario)
    without["contributors"] = [c for c in without["contributors"] if c["type"] != "endoscopic_hemostasis"]
    course, _, _ = session.replay_primitive()(scenario)
    control, _, _ = session.replay_primitive()(without)
    assert len(course.states) == len(control.states) == HORIZON + 1
    assert [s.digest() for s in course.states[:completion]] == [s.digest() for s in control.states[:completion]]
    assert course.states[HORIZON].blood.shed_ml < control.states[HORIZON].blood.shed_ml

    if deferred:
        # Causal leak in R2/R3: a core specimen was already released, but the
        # LOGISTICAL deferral still consumes legacy current Hb. Compare the
        # two current physiological values as well as the past specimen:
        # this is not an instruction to make the procedure happen sooner.
        threshold = family_engine.GI_BLEED["endoscopy_min_hemoglobin"]
        assert first_attempt["minute"] == 75
        assert first_attempt["core_result"]["time_min"] == 65
        assert first_attempt["core_result"]["hemoglobin_g_dl"] >= threshold
        assert course.states[first_attempt["minute"]].hb >= threshold
        assert first_attempt["legacy_hb"] < threshold


@pytest.mark.parametrize("case", CASES)
def test_common_core_controls_the_actual_logistical_decision(case):
    """The procedure must consume the core, not merely display its lab."""
    encounter = DevelopmentEncounter(case, generation=f"source-core-{case}",
                                     core_source_control=True)
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS):
        _order(encounter, text)
    assert encounter.encounter.minute == 75
    assert _source_minute(encounter) == 75
    proof, = encounter.encounter.entries[-1]["development_source_control"]
    assert proof["decision_minute"] == 74
    assert proof["completed_at"] == 75 and proof["blood_pending"] == 0
    threshold = family_engine.GI_BLEED["endoscopy_min_hemoglobin"]
    assert proof["core_hb"] >= threshold
    if case == CASES[1]:
        assert proof["legacy_hb"] < threshold
    _order(encounter, LABS)
    while encounter.encounter.minute < HORIZON:
        remaining = HORIZON - encounter.encounter.minute
        _order(encounter, f"Reassess in {min(30, remaining)} minutes.")
    session = encounter.encounter.shadow
    scenario = _scenario(encounter)
    assert [c["completes_at_minute"] for c in _hemostasis(scenario)] == [75]
    course, _, _ = session.replay_primitive()(scenario)
    assert course.states[74].digest() == proof["core_state_digest"]
    without = deepcopy(scenario)
    without["contributors"] = [c for c in scenario["contributors"] if c["type"] != "endoscopic_hemostasis"]
    control, _, _ = session.replay_primitive()(without)
    assert [s.digest() for s in course.states[:75]] == [s.digest() for s in control.states[:75]]
    assert course.states[-1].blood.shed_ml < control.states[-1].blood.shed_ml
    assert len(encounter.specimens) == 4
    assert len([s for e in encounter.encounter.entries for s in e["action_summaries"]
                if s.get("type") == "procedure" and "performed upper endoscopy" in s["label"]]) == 1


def test_logistics_view_is_independent_of_poisoned_legacy_inputs():
    from laboratory_route import source_control
    encounter = DevelopmentEncounter(CASES[1])
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes.",
                 "Reassess in 14 minutes."):
        _order(encounter, text)
    assert encounter.encounter.minute == 74
    assert source_control.due(encounter.state)
    a = deepcopy(encounter.state)
    b = deepcopy(a)
    b["observable"]["sbp"] = 1
    b["family_state"]["hemoglobin"] = 1
    session = encounter.encounter.shadow
    good = source_control.decide(a, session, encounter.generation)
    poisoned = source_control.decide(b, session, encounter.generation)
    assert good["core_state_digest"] == poisoned["core_state_digest"]
    assert good["completed_at"] == poisoned["completed_at"] == 75
    assert b["observable"]["sbp"] == b["family_state"]["hemoglobin"] == 1
    assert a["family_state"]["procedure_events"] == b["family_state"]["procedure_events"]
    assert not source_control.due(a) and not source_control.due(b)


def test_unreconciled_preview_rolls_back_logistics_and_whole_turn(monkeypatch):
    from laboratory_route import source_control, collection
    encounter = DevelopmentEncounter(CASES[1], core_source_control=True)
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes."):
        _order(encounter, text)
    before = deepcopy(encounter.state)
    entries = deepcopy(encounter.encounter.entries)
    real_decide = source_control.decide

    def bad(*args, **kwargs):
        proof = real_decide(*args, **kwargs)
        proof["core_state_digest"] = "not the actual core state"
        return proof

    monkeypatch.setattr(source_control, "decide", bad)
    with pytest.raises(collection.CollectionRefused, match="PREVIEW_DISAGREES"):
        encounter.order(LABS)
    assert encounter.state == before
    assert encounter.encounter.entries == entries
    assert _source_minute(encounter) is None
