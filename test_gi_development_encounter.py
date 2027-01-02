"""The actual order/settle pipeline, with a single scoped collection seam."""
from copy import deepcopy
import json

import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture  # noqa: F401 (explicit preview fixture)

import family_engine as fe
import pilot_acceptance
from laboratory_route import AVAILABILITY, KNOWN, PHYSIOLOGICAL_TRUTH
from laboratory_route.collection import CollectionRefused
from laboratory_route.encounter import DevelopmentEncounter, _bind_collection

CASES = ("gi_bleed_57m", "gi_bleed_72f")


@pytest.mark.parametrize("case", CASES)
def test_sample_releases_at_its_own_clock_and_survives_treatment(case):
    original = fe._diagnostic
    development = DevelopmentEncounter(case, generation=case)
    legacy = pilot_acceptance.Encounter(case)
    commands = (
        "Reassess in 20 minutes.",
        "Send a hemoglobin. Transfuse 2 units of packed red cells. Reassess in 1 minute.",
        "Reassess in 35 minutes.",
        "Send a hemoglobin. Reassess in 10 minutes.",
        "Reassess in 1 minute.",
    )
    actual = []
    for command in commands:
        new = development.order(command)
        old = legacy.order(command)
        assert new["executed"] and old["executed"]
        assert new["decision_time_min"] == old["decision_time_min"]
        assert new["response_time_min"] == old["response_time_min"]
        # The candidate does not transfer any other physiological quantity.
        assert new["observable"] == old["observable"]
        assert fe._diagnostic is original
        actual.append(new)
    first, second = development.specimens.values()
    first_id, second_id = development.specimens
    assert actual[1]["development_laboratory"]["collected"] == [first_id]
    assert actual[1]["development_laboratory"]["available_after_response"] == []
    assert actual[2]["development_laboratory"]["current_results_before_decision"] == {}
    assert actual[3]["development_laboratory"]["current_results_before_decision"] == {"hemoglobin": first_id}
    assert actual[4]["development_laboratory"]["current_results_before_decision"] == {"hemoglobin": second_id}
    assert first["sample_result"]["collected_at_min"] == 20
    assert first["released_result"]["time_min"] == first["released_at_min"] == 25
    assert first["sample_result"]["hemoglobin_g_dl"] != second["sample_result"]["hemoglobin_g_dl"]
    for record in (first, second):
        reading = record["collection"]["reading"]
        assert reading[PHYSIOLOGICAL_TRUTH]["value"] == record["released_result"]["hemoglobin_g_dl"]
        assert reading[AVAILABILITY]["minute"] == record["released_at_min"]
        assert reading[KNOWN]["minute"] is None
        assert record["collection"]["status"] == "DEVELOPMENT_SPECIMEN_NOT_A_RUNTIME_GRANT"
    assert not development.encounter.shadow.failures and not development.encounter.shadow.gaps
    json.dumps(development.specimens)
    assert "development_laboratory" not in legacy.entries[-1]


def test_collector_is_scoped_and_independent_between_encounters():
    original = fe._diagnostic
    original_release = fe._release_due_orders
    a = DevelopmentEncounter(CASES[0], generation="attempt-a")
    b = DevelopmentEncounter(CASES[0], generation="attempt-b")
    for enc in (a, b):
        enc.order("Send a hemoglobin. Reassess in 1 minute.")
    assert set(a.specimens).isdisjoint(b.specimens)
    a.order("Reassess in 10 minutes.")
    assert next(iter(a.specimens.values()))["released_at_min"] == 5
    assert next(iter(b.specimens.values()))["released_at_min"] is None
    assert fe._diagnostic is original
    assert fe._release_due_orders is original_release
    assert not hasattr(a.encounter, "_development_bundle_executor")


def test_refusal_is_atomic_for_entire_encounter():
    develop = DevelopmentEncounter(CASES[0])
    develop.order("Reassess in 20 minutes.")
    fe.advance_clinical_time(develop.state, 1)  # Deliberately out of sync.
    before = deepcopy(develop.state)
    ledger = deepcopy(develop.encounter.ledger)
    entries = deepcopy(develop.encounter.entries)
    turns = develop.encounter._turns
    shadow = develop.encounter.shadow
    journal = deepcopy(develop.specimens)
    with pytest.raises(CollectionRefused, match="CORE_NOT_AT_COLLECTION_MINUTE"):
        develop.order("Send a hemoglobin. Transfuse 2 units of packed red cells. Reassess in 1 minute.")
    assert develop.state == before and develop.specimens == journal
    assert develop.encounter.ledger == ledger and develop.encounter.entries == entries
    assert develop.encounter._turns == turns and develop.encounter.shadow is shadow
    with pytest.raises(CollectionRefused, match="DEVELOPMENT_ENCOUNTER_HALTED"):
        develop.order("Reassess in 1 minute.")


def test_two_owned_studies_have_separate_specimens():
    develop = DevelopmentEncounter(CASES[0])
    one = develop.order("Send a hemoglobin and lactate. Reassess in 1 minute.")
    assert one["executed"]
    assert {r["diagnostic_type"] for r in develop.specimens.values()} == {"hemoglobin", "lactate"}
    develop.order("Reassess in 20 minutes.")
    assert all(r["released_at_min"] is not None for r in develop.specimens.values())
    assert len(develop.state["diagnostic_history"]) == 2


def test_changed_collection_source_is_refused(monkeypatch):
    import laboratory_route.encounter as candidate
    monkeypatch.setattr(candidate, "SEALED_SOURCE", "wrong")
    with pytest.raises(CollectionRefused, match="SEALED_COLLECTION_BOUNDARY_CHANGED"):
        _bind_collection(lambda *args: None)


def test_non_gi_encounter_is_refused():
    with pytest.raises(CollectionRefused, match="NOT_A_GI_ENCOUNTER"):
        DevelopmentEncounter("acs_54m_inferior")


@pytest.mark.parametrize("case", CASES)
def test_both_core_readings_reach_the_real_result_slot(case):
    development, legacy = DevelopmentEncounter(case), pilot_acceptance.Encounter(case)
    for text in ("Reassess in 20 minutes.",
                 "Send a hemoglobin and lactate. Transfuse 2 units of packed red cells. Reassess in 1 minute.",
                 "Reassess in 35 minutes.",
                 "Send a hemoglobin and lactate. Reassess in 10 minutes."):
        new, old = development.order(text), legacy.order(text)
        assert new["executed"] and old["executed"]
        assert new["observable"] == old["observable"]
    latest = {r["diagnostic_type"]: r for r in development.specimens.values()}
    assert len(development.specimens) == 4
    for diagnostic, field in (("hemoglobin", "hemoglobin_g_dl"), ("lactate", "lactate_mmol_l")):
        core_result = development.state["diagnostics"][diagnostic]
        assert core_result == latest[diagnostic]["released_result"]
        assert core_result[field] != legacy.state["diagnostics"][diagnostic][field]
        assert core_result["collected_at_min"] == 56 and core_result["time_min"] == 61
        assert latest[diagnostic]["collection"]["reading"][KNOWN]["minute"] is None


@pytest.mark.parametrize("case", CASES)
def test_repeated_study_waits_for_new_specimen_not_old_result_or_other_study(case):
    import runtime_shadow
    development, legacy = DevelopmentEncounter(case), pilot_acceptance.Encounter(case)
    cmds = (
        "Send a hemoglobin. Reassess in 5 minutes.",
        "Send a lactate. Reassess in 1 minute.",
        "Order a hemoglobin and wait for the result, then transfuse 2 units of packed red cells.",
        "Reassess in 3 minutes.",
        "Reassess in 1 minute.",
    )
    for index, cmd in enumerate(cmds):
        entry = development.order(cmd)
        old = legacy.order(cmd)
        assert entry["executed"] and old["executed"]
        assert entry["response_time_min"] == old["response_time_min"]
        blood = [c for c in development.encounter.shadow.runner.replay_input().to_dict()
                 ["scenario"]["contributors"] if c["type"] == "packed_red_cells"]
        if index == 2:
            # Negative control: the sealed legacy scheduler releases against
            # the previous Hb, despite a fresh sample still pending until 11.
            assert any(s.get("released_after") == "hemoglobin" for s in old["action_summaries"])
            assert development.state["diagnostics"]["hemoglobin"]["time_min"] == 5
        if index < 4:
            assert blood == []
            assert not any(s.get("released_after") == "hemoglobin" for s in entry["action_summaries"])
        if index == 3:
            assert development.state["diagnostics"]["lactate"]["time_min"] == 10
            assert development.state["diagnostics"]["hemoglobin"]["time_min"] == 5
        if index == 4:
            assert len(blood) == 1 and blood[0]["start_minute"] == 11
            receipt = next(s for s in entry["action_summaries"] if s.get("released_after") == "hemoglobin")
            proof = receipt["specimen_release"]
            assert proof["available_at_min"] == proof["executed_at_min"] == 11
            assert proof["sample_result"]["collected_at_min"] == 6
            assert proof["specimen_id"] in development.specimens
            state = development.state
            # Independent negative controls for the explicit shadow receipt.
            held = {"after_result": "hemoglobin", "placed_minute": 6}
            assert runtime_shadow.specimen_execution_minute(held, {"sim_time": 10}, state, receipt) == 11
            for k, value in (("specimen_id", ""), ("available_at_min", 5),
                             ("executed_at_min", 10), ("diagnostic_type", "lactate")):
                bad = deepcopy(receipt)
                bad["specimen_release"][k] = value
                assert runtime_shadow.specimen_execution_minute(held, {"sim_time": 10}, state, bad) is None
            assert runtime_shadow.specimen_execution_minute(
                held, {"sim_time": 10}, {**state, "diagnostic_history": []}, receipt) is None


def test_first_sample_held_order_releases_at_actual_result_minute():
    development = DevelopmentEncounter(CASES[0])
    first = development.order("Order a hemoglobin and wait for the result, then transfuse 2 units of packed red cells.")
    assert first["executed"] and any(s["type"] == "deferred" for s in first["action_summaries"])
    assert not any(s.get("released_after") for s in first["action_summaries"])
    result = development.order("Reassess in 12 minutes.")
    release = next(s for s in result["action_summaries"] if s.get("released_after") == "hemoglobin")
    assert release["specimen_release"]["executed_at_min"] == 5
    assert [c["start_minute"] for c in development.encounter.shadow.runner.replay_input().to_dict()
            ["scenario"]["contributors"] if c["type"] == "packed_red_cells"] == [5]


@pytest.mark.parametrize("case", CASES)
def test_fresh_specimen_releases_treatment_inside_a_long_same_turn(case):
    text = ("Reassess in 20 minutes. Order a hemoglobin and wait for the result, "
            "then transfuse 2 units of packed red cells.")
    development, legacy = DevelopmentEncounter(case), pilot_acceptance.Encounter(case)
    actual = development.order(text)
    control = legacy.order(text)
    assert actual["executed"] and actual["response_time_min"] == 20
    assert control["executed"] and control["response_time_min"] == 20
    release, = [s for s in actual["action_summaries"] if s.get("specimen_release")]
    proof = release["specimen_release"]
    assert proof["available_at_min"] == proof["executed_at_min"] == 5
    assert proof["sample_result"]["collected_at_min"] == 0
    assert any(s.get("released_after") == "hemoglobin" for s in control["action_summaries"])
    blood = [c for c in development.shadow.runner.replay_input().to_dict()["scenario"]["contributors"]
             if c["type"] == "packed_red_cells"]
    assert len(blood) == 1 and blood[0]["start_minute"] == 5
    # The control waits until the end of the turn: no blood has been delivered.
    assert development.state["family_state"]["blood_delivered_units"] > 0
    assert legacy.state["family_state"]["blood_delivered_units"] == 0


def test_legacy_snapshot_failure_is_not_hidden_in_the_comparison_route(monkeypatch):
    import family_engine
    enc = DevelopmentEncounter(CASES[0])
    before = deepcopy(enc.state)
    original = family_engine._diagnostic

    def refused(state, diagnostic, duration):
        if diagnostic == "lactate":
            raise RuntimeError("legacy comparison sentinel")
        return original(state, diagnostic, duration)

    monkeypatch.setattr(family_engine, "_diagnostic", refused)
    with pytest.raises(CollectionRefused, match="legacy_snapshot"):
        enc.order("Reassess in 5 minutes.")
    assert enc.halted and enc.state == before


@pytest.mark.parametrize("case", CASES)
def test_non_order_activity_releases_exact_sample_without_fabricating_order(case):
    enc = DevelopmentEncounter(case, require_certified=True)
    enc.order("Order a hemoglobin and wait for the result, then transfuse 2 units of packed red cells.")
    ledger, entries, turns = deepcopy(enc.encounter.ledger), len(enc.entries), enc.encounter._turns
    enc.activity("Review history", 3)
    assert enc.state["sim_time"] == 4
    assert all(x["released_result"] is None for x in enc.specimens.values())
    step = enc.activity("Examine the patient", 6)
    assert step["started_at_min"] == 4 and step["ended_at_min"] == 10
    release, = [s["specimen_release"] for s in step["action_summaries"] if s.get("specimen_release")]
    assert release["executed_at_min"] == release["available_at_min"] == 5
    assert enc.state["family_state"]["blood_delivered_units"] > 0
    assert enc.encounter._turns == turns and len(enc.entries) == entries
    assert enc.encounter.ledger == ledger
    assert len(enc.activities) == 2 and all(a["not_a_resident_order"] for a in enc.activities)
    assert enc.shadow.runner.minutes_done == 10
    blood = [c for c in enc.shadow.runner.replay_input().to_dict()["scenario"]["contributors"]
             if c["type"] == "packed_red_cells"]
    assert len(blood) == 1 and blood[0]["start_minute"] == 5


def test_non_order_activity_source_control_and_rollback(monkeypatch):
    import laboratory_route.source_control as source
    from test_gi_development_source_control import VOLUME, CONSULT
    enc = DevelopmentEncounter(CASES[1], bound_tone=True, core_source_control=True, require_certified=True)
    enc.order(VOLUME)
    enc.order(CONSULT)
    first = enc.state["sim_time"]
    count = len(enc.entries)
    halted = enc.activity("Review the transfer record", 75 - first)
    assert enc.state["sim_time"] == 75
    assert len(enc.entries) == count
    assert halted["development_source_control"][0]["completed_at"] == 75
    before, specimens, activities = deepcopy(enc.state), deepcopy(enc.specimens), deepcopy(enc.activities)
    # Refuse a subsequent clock step rather than publishing a partially
    # advanced patient, even if the refusal is after local physiology ran.
    import laboratory_route.successor as successor
    original = successor.advance_activity
    def fail(*args, **kwargs):
        original(*args, **kwargs)
        raise CollectionRefused("ACTIVITY_PORT_REFUSED")
    monkeypatch.setattr(successor, "advance_activity", fail)
    with pytest.raises(CollectionRefused, match="ACTIVITY_PORT_REFUSED"):
        enc.activity("Examine", 1)
    assert enc.state == before and enc.specimens == specimens and enc.activities == activities


@pytest.mark.parametrize("case", CASES)
def test_same_elapsed_time_and_receipts_give_same_core_course(case):
    a, b = [DevelopmentEncounter(case, generation="parity", require_certified=True) for _ in range(2)]
    for enc in (a, b):
        enc.order("Order a hemoglobin and wait for the result, then transfuse 2 units of packed red cells.")
    a.activity("Review information", 10)
    b.order("Reassess in 10 minutes.")
    assert a.state["sim_time"] == b.state["sim_time"] == 11
    assert a.state["family_state"]["blood_delivered_units"] == b.state["family_state"]["blood_delivered_units"]
    assert tuple((m.minute, m.state_digest, m.derived) for m in a.shadow.minutes) == tuple(
        (m.minute, m.state_digest, m.derived) for m in b.shadow.minutes)
    assert len(a.entries) == 1 and len(b.entries) == 2


@pytest.mark.parametrize("case", CASES)
def test_core_hb_owns_each_actual_minute_with_delayed_order_and_activity(case, monkeypatch):
    from laboratory_route import successor
    def old_minute(*args, **kwargs):
        raise AssertionError("independent legacy minute must not run")
    monkeypatch.setattr(successor, "_minute", old_minute)
    monkeypatch.setattr(fe, "_minute", old_minute)
    monkeypatch.setattr(successor, "_surface", old_minute)
    monkeypatch.setattr(fe, "_surface", old_minute)
    enc = DevelopmentEncounter(case, require_certified=True, core_source_control=True,
                               core_hb_minute=True, bound_tone=True)
    first = enc.order("Reassess in 20 minutes. Order a hemoglobin and wait for the result, "
                      "then transfuse 2 units of packed red cells.")
    assert first["response_time_min"] == 20
    release, = [s["specimen_release"] for s in first["action_summaries"] if s.get("specimen_release")]
    assert release["executed_at_min"] == 5
    second = enc.activity("Review laboratory history", 10)
    readings = first["development_hb_minutes"] + second["development_hb_minutes"]
    assert [r["end_minute"] for r in readings] == list(range(1, 31))
    assert all(r["source"] == "COMMON_CORE_DEVELOPMENT" and not r["legacy_hb_calculated"] for r in readings)
    final_input = enc.shadow.runner.replay_input().to_dict()["scenario"]
    course, _, _ = enc.shadow.replay_primitive()(final_input)
    derived = course.derived()
    for receipt, state in zip(readings, course.states[1:]):
        assert (receipt["end_digest"], receipt["end_hb"]) == (state.digest(), state.hb)
        assert receipt["legacy_recovery_clock_calculated"] is False
        assert receipt["legacy_circulation_calculated"] is False
        from laboratory_route.minute_port import circulation_reading, glucose_reading, display_reading
        assert receipt["end_volume"] == circulation_reading(state)
        assert receipt["start_volume"] == circulation_reading(course.states[state.minute - 1])
        assert receipt["legacy_glucose_calculated"] is False
        assert receipt["end_glucose"] == glucose_reading(state)
    assert enc.state["family_state"]["hemoglobin"] == course.states[-1].hb
    assert enc.state["family_state"]["circulation"] == circulation_reading(course.states[-1])["circulation"]
    from laboratory_route.surface import core_readings, OBSERVABLE_FIELDS
    surfaces = first["development_core_surface"] + second["development_core_surface"]
    assert [r["minute"] for r in surfaces] == list(range(1, 31))
    for receipt in surfaces:
        i = receipt["minute"]
        assert receipt["fields"] == display_reading(derived[i].to_dict(), course.states[i], enc.shadow.runner.anchors, enc.shadow.runner.profile)
        assert receipt["state_digest"] == course.states[i].digest()
    assert set(OBSERVABLE_FIELDS) == {"sbp","dbp","map","crt","hr","respiratory_rate","spo2","mental_status","glucose_mg_dl","rhythm"}
    assert {k: enc.state["observable"][k] for k in OBSERVABLE_FIELDS} == {
        k: display_reading(derived[-1].to_dict(), course.states[-1], enc.shadow.runner.anchors, enc.shadow.runner.profile)[v] for k,v in OBSERVABLE_FIELDS.items()}
    assert len(set(r["end_hb"] for r in readings)) > 1
    assert len(enc.entries) == 1 and len(enc.activities) == 1


@pytest.mark.parametrize("field,reason", [
    ("hemoglobin", "GI_HB_STATE_CHANGED_AFTER_CORE_READ"),
    ("circulation", "GI_CORE_CIRCULATION_STATE_CHANGED"),
    ("glucose", "GI_CORE_GLUCOSE_STATE_CHANGED"),
])
def test_core_hb_minute_refuses_and_rolls_back_after_corrupted_state(monkeypatch, field, reason):
    from laboratory_route import minute_hb
    enc = DevelopmentEncounter(CASES[0], require_certified=True, core_source_control=True,
                               core_hb_minute=True, bound_tone=True)
    before = deepcopy(enc.state)
    original = minute_hb.advance
    def corrupt(*args, **kwargs):
        original(*args, **kwargs)
        args[0]["family_state"][field] += 0.5
    monkeypatch.setattr(minute_hb, "advance", corrupt)
    with pytest.raises(CollectionRefused, match=reason):
        enc.order("Send a hemoglobin. Reassess in 10 minutes.")
    assert enc.state == before and not enc.specimens and not enc.entries


def test_hb_successor_does_not_consume_prior_legacy_hb_or_circulation():
    from laboratory_route import minute_hb
    enc = DevelopmentEncounter(CASES[0])
    enc.order("Reassess in 1 minute.")
    a, b = deepcopy(enc.state), deepcopy(enc.state)
    b["family_state"]["hemoglobin"] = 16.0
    b["family_state"]["circulation"] = 0.4
    for state in (a, b):
        minute_hb.advance(state, start_hb=6.7, end_hb=6.65, end_circulation=2.3, end_glucose=118)
    assert a == b and a["family_state"]["hemoglobin"] == 6.65
    assert a["family_state"]["circulation"] == 2.3


def test_gi_consciousness_obeys_core_category_not_legacy_observation():
    from laboratory_route import surface
    enc = DevelopmentEncounter(CASES[0])
    enc.order("Reassess in 1 minute.")
    readings = {"sbp": 130, "dbp": 80, "map": 97, "spo2": 99, "crt_s": 2,
                "monitor_rate_bpm": 80, "pulse_rate_bpm": 80, "respiratory_rate": 20,
                "pulse_present": True, "delivery_rel": 1.0, "output_rel": 1.0, "rhythm": "sinus"}
    from laboratory_route import support
    runner = enc.shadow.runner
    scenario = runner.replay_input().to_dict()["scenario"]
    course, _, _ = enc.shadow.replay_primitive()(scenario)
    overload = support.overload_coordinates(course.states[-1], runner.anchors, runner.profile)
    # Even with the old pressure/oxygen recovery threshold satisfied, the
    # explicit core level controls the actual state and does not latch.
    for level in (0, 2, 3, 0, 1):
        values = surface.core_readings({**readings, "consciousness_level": level})
        before = deepcopy(enc.state["family_state"])
        surface.surface(enc.state, {**values, "glucose_mg_dl": 118, "overload_coordinates": overload})
        assert enc.state["observable"]["mental_status"] == fe._NAME_OF[level]
        assert values["open_decision"] == "C-D4"
        for key in ("mental_recovered", "perfusion_recovered_min", "anchored_level"):
            assert enc.state["family_state"].get(key) == before.get(key)
    for invalid in (None, -1, 4, True, 1.5):
        with pytest.raises(CollectionRefused, match="GI_CORE_CONSCIOUSNESS_LEVEL_UNAVAILABLE"):
            surface.core_readings({**readings, "consciousness_level": invalid})


def test_corrupted_recovery_clock_refuses_whole_encounter(monkeypatch):
    from laboratory_route import minute_hb
    enc = DevelopmentEncounter(CASES[1], require_certified=True, core_source_control=True,
                               core_hb_minute=True, bound_tone=True)
    before = deepcopy(enc.state)
    original = minute_hb.advance
    def corrupt(*args, **kwargs):
        original(*args, **kwargs)
        args[0]["family_state"]["perfusion_recovered_min"] = 999
    monkeypatch.setattr(minute_hb, "advance", corrupt)
    with pytest.raises(CollectionRefused, match="GI_CORE_RETIRED_RECOVERY_CLOCK_CHANGED"):
        enc.order("Reassess in 3 minutes.")
    assert enc.state == before and not enc.entries


@pytest.mark.parametrize("field,value", [("sbp", -1), ("mental_status", "NOT_A_CORE_CATEGORY")])
def test_corrupted_core_surface_is_not_published(monkeypatch, field, value):
    from laboratory_route import surface
    enc = DevelopmentEncounter(CASES[0], require_certified=True, core_source_control=True,
                               core_hb_minute=True, bound_tone=True)
    before = deepcopy(enc.state)
    original = surface.surface
    def corrupt(*args, **kwargs):
        original(*args, **kwargs)
        args[0]["observable"][field] = value
    monkeypatch.setattr(surface, "surface", corrupt)
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_CHANGED"):
        enc.order("Reassess in 3 minutes.")
    assert enc.state == before and not enc.entries


def test_core_surface_refuses_terminal_ambiguity_and_missing_values():
    from laboratory_route import surface
    d = {"pulse_present": True, "sbp": 92, "dbp": 55, "map": 66.5, "crt_s": 4.1,
         "monitor_rate_bpm": 120, "pulse_rate_bpm": 120, "respiratory_rate": 23, "spo2": 95,
         "delivery_rel": 1.0, "output_rel": 1.0}
    numeric = d.copy()
    d["rhythm"] = "sinus"
    d["consciousness_level"] = 0
    read = surface.core_readings(d)
    assert {k: read[k] for k in numeric if k != "pulse_present"} == {
        k: v for k, v in numeric.items() if k != "pulse_present"}
    assert read["mental_status"] == "Alert" and read["open_decision"] == "C-D4"
    for key in (k for k in numeric if k != "pulse_present"):
        with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_INPUT_UNAVAILABLE"):
            surface.core_readings(dict(d, **{key: None}))
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_REQUIRES_PULSE"):
        surface.core_readings(dict(d, pulse_present=False))
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_RATE_DISSOCIATION_UNRESOLVED"):
        surface.core_readings(dict(d, pulse_rate_bpm=90))
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_RHYTHM_UNSUPPORTED"):
        surface.core_readings(dict(d, rhythm="unknown"))
    enc = DevelopmentEncounter(CASES[0])
    enc.order("Reassess in 1 minute.")
    state = deepcopy(enc.state)
    state["family_state"]["arrest_at"] = 0
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_TERMINAL_MISMATCH"):
        surface.surface(state, surface.core_readings(d))
    state["family_state"]["arrest_at"] = None
    state["family_state"]["niv"] = True
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_VENTILATION_UNRESOLVED"):
        surface.surface(state, surface.core_readings(d))
    state["family_state"]["niv"] = False
    state["family_state"].update(transfusion_overload_at=0, transfusion_overload_units=1.0)
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED"):
        surface.surface(state, surface.core_readings(d))


@pytest.mark.parametrize("case", CASES)
def test_monitoring_is_recorded_logistics_not_a_missing_physiological_contributor(case):
    from laboratory_route.collection import classify_gaps
    a, b = [DevelopmentEncounter(case, require_certified=True, core_source_control=True,
                                 core_hb_minute=True, bound_tone=True) for _ in range(2)]
    turn = a.order("Place the patient on cardiac monitor.")
    assert turn["executed"] and a.state["family_state"]["monitoring"]
    assert a.state["sim_time"] == 2
    b.order("Reassess in 2 minutes.")
    assert a.shadow.digests() == b.shadow.digests()
    assert a.shadow.runner.replay_input().to_dict()["scenario"] == b.shadow.runner.replay_input().to_dict()["scenario"]
    assert len(a.shadow.gaps) == len(a.shadow.runner.gaps) == 1
    known, unresolved = classify_gaps(a.shadow)
    assert not unresolved and len(known) == 1
    assert known[0]["classification"] == "OBSERVATION_LOGISTICS_NO_PHYSIOLOGICAL_CONTRIBUTOR"
    assert known[0]["ledger_order_id"] == turn["orders"][0]["order_id"]
    # Repeating the same action is a separate receipt even though the raw
    # gap table deduplicates it.
    a.order("Place the patient on cardiac monitor.")
    known, unresolved = classify_gaps(a.shadow)
    assert len(known) == 2 and not unresolved and len(a.shadow.gaps) == 1
    # Subsequent sampling and minute evolution still work with the raw gap retained.
    a.order("Send a hemoglobin. Reassess in 10 minutes.")
    assert len(a.specimens) == 1
    assert a.shadow.gaps
    # An invented physiological gap or a missing execution receipt never passes.
    from dataclasses import replace
    mirror = next(m for m in a.shadow.mirrored if m.kind == "monitoring")
    a.shadow.mirrored = [replace(m, receipt={}) if m == mirror else m for m in a.shadow.mirrored]
    assert classify_gaps(a.shadow)[1]
    a.shadow.gaps.append({"kind": "niv", "why": "no core intervention for this order type yet",
                          "order_id": mirror.order_id})
    assert len(classify_gaps(a.shadow)[1]) == 2


@pytest.mark.parametrize("case", CASES)
def test_pocus_and_respiratory_load_consume_settled_core_volume(case, monkeypatch):
    from test_gi_bleed_pocus import SCAN, TWO_UNITS, ivc_position
    from laboratory_route.minute_port import circulation_reading
    def record(result, f):
        raise AssertionError("retired legacy POCUS recovery reader ran")

    monkeypatch.setattr(fe, "_gi_bleed_pocus", record)
    observed = []
    for order in ("Reassess in 35 minutes.", TWO_UNITS):
        enc = DevelopmentEncounter(case, require_certified=True,
                                   core_source_control=True, core_hb_minute=True, bound_tone=True)
        enc.order(order)
        r = enc.entries[-1]["development_hb_minutes"][-1]["end_volume"]
        core = enc.shadow.runner.replay_input().to_dict()["scenario"]
        course, _, _ = enc.shadow.replay_primitive()(core)
        assert r == circulation_reading(course.states[-1])
        assert enc.state["family_state"]["circulation"] == r["circulation"]
        entry = enc.order(SCAN)
        reading = next(item["common_core_collection"] for item in entry["action_summaries"]
                       if item.get("diagnostic_type") == "pocus")
        assert reading["circulation"] == r["circulation"]
        assert reading["contractility"] == "NO_VALIDATED_CORE_MAPPING"
        current = enc.entries[-1]["development_hb_minutes"][-1]["end_volume"]
        assert enc.state["family_state"]["respiratory_load"] == current["circulation"]
        observed.append((ivc_position(enc.state["diagnostics"]["pocus"]),
                         enc.state["observable"]["work_of_breathing"]))
    assert observed[0][0] < observed[1][0]
    assert observed[0][1] != observed[1][1]


@pytest.mark.parametrize("case", CASES)
def test_requested_bedside_glucose_reads_core_without_pre_releasing_result(case):
    enc = DevelopmentEncounter(case, require_certified=True, core_source_control=True,
                               core_hb_minute=True, bound_tone=True)
    enc.order("Reassess in 10 minutes.")
    assert "poc_glucose" not in enc.state.get("diagnostics", {})
    last = enc.entries[-1]["development_hb_minutes"][-1]
    enc.order("Order a bedside glucose.")
    found = enc.state["diagnostics"]["poc_glucose"]
    assert found["glucose_mg_dl"] == int(round(last["end_glucose"]))
    assert found["collected_at_min"] == 10 and found["time_min"] == 11
    assert enc.state["family_state"]["glucose"] == enc.entries[-1]["development_hb_minutes"][-1]["end_glucose"]


def test_unmapped_glucose_treatment_is_not_silently_applied_to_old_glucose():
    enc = DevelopmentEncounter(CASES[0], require_certified=True,
                               core_source_control=True, core_hb_minute=True, bound_tone=True)
    enc.order("Reassess in 1 minute.")
    before, entries = deepcopy(enc.state), deepcopy(enc.entries)
    with pytest.raises(CollectionRefused, match="CORE_SESSION_HAS_UNRESOLVED_GAPS"):
        enc.order("Give 25 g dextrose IV. Reassess in 5 minutes.")
    assert enc.state == before and enc.entries == entries
