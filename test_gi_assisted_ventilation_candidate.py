"""Unsealed research proposal: delivered breaths and filling, not an NIV order mapping."""
from dataclasses import replace

import pytest

from clinical_core.derived import respiration
from clinical_core.integration import run, scenario_from_dict, scenario_to_dict
from clinical_core.interventions.assisted_ventilation import AssistedVentilation
from clinical_core.state import CoreState
from clinical_core.ventilation_support import after_settings
from clinical_core.provenance import SettingChange, Source, SourceKind
from runtime_shadow_families import GiHaemorrhageAdapter, COMMITTED, with_acid_base


def data(case, acid=True):
    adapter = GiHaemorrhageAdapter()
    if acid:
        adapter = with_acid_base(adapter)
    return adapter.anchors(case, COMMITTED), adapter.writers(case, COMMITTED), adapter.profile(COMMITTED)


def witness(**changes):
    # Synthetic delivered/measured quantities; not a prescription or calibrated device response.
    return replace(AssistedVentilation("support_witness", 5, .60, 16, 450, 150, 4.8, 8, 4,
                                       stop_minute=12, post_stop_fio2=.21), **changes)


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_actual_core_course(case):
    anchors, disease, profile = data(case)
    usual = run(anchors, disease, 20, profile)
    course = run(anchors, (*disease, witness()), 20, profile)
    assert [s.to_dict() for s in course.states[:6]] == [s.to_dict() for s in usual.states[:6]]
    first = course.states[6]
    assert first.assisted_support.alveolar_l_min == pytest.approx(4.8)
    assert first.fio2 == .60
    assert first.blood == usual.states[6].blood
    assert first.V == usual.states[6].V
    assert first.hb == usual.states[6].hb
    row, control = course.derived()[6].to_dict(), usual.derived()[6].to_dict()
    assert row["output_rel"] == pytest.approx(control["output_rel"] * .5)
    assert row["pressure_rel"] == pytest.approx(control["pressure_rel"] * .5)
    assert course.derived()[10].to_dict()["delivery_rel"] < usual.derived()[10].to_dict()["delivery_rel"]
    assert course.states[12].assisted_support is not None
    assert course.states[13].assisted_support is None
    assert course.states[13].fio2 == .21
    assert "assisted_support" not in course.states[13].to_dict()
    assert CoreState.from_dict(first.to_dict()) == first
    args = scenario_from_dict(scenario_to_dict(anchors, (*disease, witness()), 20, profile))
    assert run(*args).digest() == course.digest()


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_pressure_gradient_and_ventilation_are_independent(case):
    anchors, disease, profile = data(case)
    slow = run(anchors, (*disease, witness(delivered_rate=10)), 6, profile)
    fast = run(anchors, (*disease, witness(delivered_rate=20)), 6, profile)
    a, b = (respiration(t.states[-1], anchors, profile) for t in (slow, fast))
    assert a.paco2 == pytest.approx(2 * b.paco2)
    assert slow.derived()[-1].to_dict()["output_rel"] == fast.derived()[-1].to_dict()["output_rel"]
    no_gradient_cost = run(anchors, (*disease, witness(supported_gradient_mmhg=8)), 6, profile)
    assert respiration(no_gradient_cost.states[-1], anchors, profile).paco2 == respiration(
        run(anchors, (*disease, witness()), 6, profile).states[-1], anchors, profile).paco2


def test_closes_on_unknown_or_conflicting_settings():
    for changes in ({"delivered_rate": 0}, {"dead_space_ml": 450}, {"supported_gradient_mmhg": 0},
                    {"reference_alveolar_l_min": float("inf")}, {"post_stop_fio2": None}):
        with pytest.raises(ValueError):
            witness(**changes)
    anchors, disease, profile = data(GiHaemorrhageAdapter.cases[0])
    with pytest.raises(ValueError, match="AMBIGUOUS"):
        run(anchors, (*disease, witness(), witness(id="another")), 6, profile)
    src = Source(SourceKind.INTERVENTION, "other")
    current = run(anchors, (*disease, witness()), 6, profile).states[-1].assisted_support
    with pytest.raises(ValueError, match="WITHDRAWAL"):
        after_settings(current, [SettingChange("assisted_active", 0, src, 7, "stop")], acid_base_enabled=True)
    with pytest.raises(ValueError, match="COMPLETE"):
        after_settings(None, [SettingChange("assisted_active", 1, src, 7, "start")], acid_base_enabled=True)
    from clinical_core.ventilation_support import ACTIVE, FIELDS_BY_SETTING
    actual = witness()
    full = [SettingChange(ACTIVE, 1, actual.source, 6, "start")] + [
        SettingChange(key, getattr(actual, field), actual.source, 6, "support")
        for key, field in FIELDS_BY_SETTING.items()]
    with pytest.raises(ValueError, match="UNAMBIGUOUS_FIO2"):
        after_settings(None, full, acid_base_enabled=True)
    with pytest.raises(ValueError, match="UNAMBIGUOUS_FIO2"):
        after_settings(None, full + [SettingChange("fio2", .6, src, 6, "conflict")], acid_base_enabled=True)
    with pytest.raises(ValueError, match="UNAMBIGUOUS_FIO2"):
        after_settings(current, [SettingChange(ACTIVE, 0, actual.source, 13, "stop")], acid_base_enabled=True)
    anchors, disease, profile = data(GiHaemorrhageAdapter.cases[0], acid=False)
    with pytest.raises(ValueError, match="REQUIRES_ACID_BASE"):
        run(anchors, (*disease, witness()), 6, profile)


def test_actual_niv_execution_receipts_can_drive_explicit_offline_candidate():
    from copy import deepcopy
    from pilot_acceptance import Encounter
    from runtime_shadow_families import assisted_ventilation_from_receipts
    from clinical_core.ventilation_support import FIELDS

    e = Encounter("gi_bleed_57m")
    first = e.order("Start BiPAP 12/6 with FiO2 60%. Reassess in 5 minutes.")
    active = deepcopy(e.state["treatments"]["active_orders"]["niv"])
    last = e.order("Stop BiPAP. Reassess in 2 minutes.")
    order_id = first["orders"][0]["order_id"]
    values = {"order_id": order_id, **{k: getattr(witness(), k) for k in FIELDS}}
    contributor = assisted_ventilation_from_receipts(
        first, active, values, stop_entry=last, stop_target_order_id=order_id,
        post_stop_fio2=.21)
    assert contributor.start_minute == first["orders"][0]["executed_at_min"] == 0
    assert contributor.stop_minute == last["orders"][0]["executed_at_min"] == 5
    anchors, disease, profile = data("gi_bleed_57m")
    course = run(anchors, (*disease, contributor), 7, profile)
    assert course.states[0].assisted_support is None
    assert course.states[1].assisted_support.source_key == "intervention:" + order_id
    assert course.states[5].fio2 == .60
    assert course.states[6].assisted_support is None and course.states[6].fio2 == .21
    # Pressure alone, a held receipt, ambiguous FiO2 and unlinked withdrawal
    # never create a support contributor.
    with pytest.raises(ValueError, match="BOUND_DELIVERED_WITNESS"):
        assisted_ventilation_from_receipts(first, active, {"order_id": order_id})
    with pytest.raises(ValueError, match="EXPLICIT_FIO2"):
        assisted_ventilation_from_receipts(first, {**active, "fio2_assumed": True}, values)
    with pytest.raises(ValueError, match="NOT_EXECUTED"):
        assisted_ventilation_from_receipts({**first, "executed": False}, active, values)
    with pytest.raises(ValueError, match="TARGET_MISMATCH"):
        assisted_ventilation_from_receipts(first, active, values, stop_entry=last,
                                           stop_target_order_id="wrong", post_stop_fio2=.21)


def test_existing_runner_replays_actual_niv_receipts_with_declared_delivered_values():
    from pilot_acceptance import Encounter
    import runtime_shadow as rs
    from runtime_shadow_families import with_gi_assisted_delivery, ShadowPhysiologyRunner
    from clinical_core.ventilation_support import FIELDS

    encounter = Encounter("gi_bleed_57m")
    adapter = with_gi_assisted_delivery(with_acid_base(GiHaemorrhageAdapter()),
        {"t0:0": {k: getattr(witness(), k) for k in FIELDS}},
        {"t1:0": {"target_order_id": "t0:0", "post_stop_fio2": .21}})
    # The actual application's order pipeline produces the ledger and mirrored
    # receipts. This deliberately unbound shadow test is not live authority.
    session = rs.ShadowSession.start(encounter.state, environ={rs.FLAG: rs.MODE_SHADOW_COMPARE})
    assert session is not None
    session.runner = ShadowPhysiologyRunner.open("gi_bleed", encounter.variant, state=encounter.state, adapter=adapter)
    session.ensemble = None
    session._compare_legacy = False
    encounter.shadow = session
    first = encounter.order("Start BiPAP 12/6 with FiO2 60%. Reassess in 5 minutes.")
    assert first["orders"][0]["fate"] == "EXECUTED"
    assert not session.runner.failures, session.runner.failures
    assert session.runner.minutes_done == 5
    prior = [r.state_digest for r in session.runner.results]
    last = encounter.order("Stop BiPAP. Reassess in 2 minutes.")
    assert last["orders"][0]["fate"] == "EXECUTED"
    assert not session.runner.failures, session.runner.failures
    assert session.runner.minutes_done == 7
    assert [r.state_digest for r in session.runner.results][:len(prior)] == prior
    scenario = session.runner.replay_input().to_dict()["scenario"]
    replay = run(*scenario_from_dict(scenario))
    assert replay.states[1].assisted_support.source_key == "intervention:t0:0"
    assert replay.states[5].fio2 == .6
    assert replay.states[6].assisted_support is None
    assert replay.states[6].fio2 == .21


@pytest.mark.real_core_lineage
def test_a9_lineage_candidate_rebuilds_certified_a8_and_refuses_authority():
    from clinical_core import amendment_9 as a9
    import runtime_shadow_evidence as evidence
    import runtime_shadow as shadow
    import historical_records as records
    assert all(a9.proofs().values())
    assert a9.amendment_8_digest_now() == a9.AMENDMENT_8_DIGEST
    assert a9.amendment_8_verifies()["verifies"]
    assert all(a9.historical_closure_verifies()[key] for key in
               ("reversal_proven", "closure_digest_recomputes", "closure_record_states_it"))
    verdict = evidence.core_lineage_verdict()
    assert verdict["active_core"] == a9.REVISION and verdict["status"] == "CANDIDATE"
    assert verdict["failed"] == ["active_core_certified"]
    assert shadow.gi_development_lineage()["ok"] is False
    assert records.index_problems() == []


def test_preview_only_strict_minute_route_uses_delivered_support(monkeypatch):
    # A test-only substitute for the final certification state. The production
    # gi_development_lineage() still refuses every CANDIDATE, even with preview.
    import runtime_shadow_evidence as ev
    import pilot_acceptance
    from laboratory_route.encounter import DevelopmentEncounter
    from clinical_core.ventilation_support import FIELDS

    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires the explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    declared = {"delivered": {"t0:0": {k: getattr(witness(), k) for k in FIELDS}},
                "withdrawals": {"t1:0": {"target_order_id": "t0:0", "post_stop_fio2": .21}}}
    e = DevelopmentEncounter("gi_bleed_57m", bound_tone=True, core_source_control=True,
                             require_certified=True, core_hb_minute=True, core_gas_panel=True,
                             assisted_delivery=declared)
    start = e.order("Start BiPAP 12/6 with FiO2 60%. Reassess in 5 minutes.")
    assert e.state["observable"]["respiratory_support"] == "NIV"
    assert e.state["observable"]["respiratory_rate"] == 16
    assert e.state["observable"]["work_of_breathing"] == "Not modeled during assisted ventilation"
    assert start["development_core_surface"][-1]["fields"]["assisted_delivery"]["source_key"] == "intervention:t0:0"
    stop_at = e.state["sim_time"]
    stop = e.order("Stop BiPAP. Reassess in 2 minutes.")
    assert e.state["sim_time"] > stop_at
    assert stop["orders"][0]["executed_at_min"] == stop_at
    assert "assisted_delivery" not in stop["development_core_surface"][-1]["fields"]


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_invasive_start_and_adjustment_through_strict_port(case, monkeypatch):
    import runtime_shadow_evidence as ev
    import pilot_acceptance
    from laboratory_route.encounter import DevelopmentEncounter
    from clinical_core.ventilation_support import FIELDS

    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires the explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    init = witness()
    adjusted = witness(delivered_rate=12, supported_gradient_mmhg=6)
    delivery = {"delivered": {"t0:0": {k: getattr(init, k) for k in FIELDS},
                             "t1:0": {k: getattr(adjusted, k) for k in FIELDS}},
                "withdrawals": {}}
    e = DevelopmentEncounter(case, bound_tone=True, core_source_control=True,
                             require_certified=True, core_hb_minute=True, core_gas_panel=True,
                             assisted_delivery=delivery)
    start = e.order("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes.")
    assert start["orders"][0]["fate"] == "EXECUTED"
    assert e.state["observable"]["respiratory_support"] == "Invasive ventilation"
    assert e.state["observable"]["respiratory_rate"] == 16
    assert e.state["observable"]["work_of_breathing"] == "Not modeled during assisted ventilation"
    assert start["development_core_surface"][-1]["fields"]["assisted_delivery"]["source_key"] == "intervention:t0:0"
    prior = [r.state_digest for r in e.shadow.runner.results]
    second = e.order("Adjust the ventilator to VC/AC FiO2 50%, PEEP 5, Vt 450 mL, rate 12. Reassess in 2 minutes.")
    assert second["orders"][0]["fate"] == "EXECUTED"
    assert e.state["observable"]["respiratory_rate"] == 12
    assert e.state["observable"]["respiratory_support"] == "Invasive ventilation"
    assert second["development_core_surface"][-1]["fields"]["assisted_delivery"]["source_key"] == "intervention:t1:0"
    assert [r.state_digest for r in e.shadow.runner.results][:len(prior)] == prior
    scenario = e.shadow.runner.replay_input().to_dict()["scenario"]
    course = run(*scenario_from_dict(scenario))
    assert course.states[-1].fio2 == .5
    assert course.states[-1].assisted_support.relative_venous_return == .75


def test_ordinary_assisted_receipts_replay_and_reject_changed_witness(monkeypatch):
    import json
    from copy import deepcopy
    import runtime_shadow_evidence as ev
    import pilot_acceptance
    from laboratory_route import ordinary, successor
    from laboratory_route.collection import CollectionRefused
    from family_parser import parse_family_actions
    from order_ledger import strip_tags
    from clinical_core.ventilation_support import FIELDS
    from test_gi_ordinary_development import setup

    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires the explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    def old(*args, **kwargs):
        raise AssertionError("the legacy minute/surface ran")
    monkeypatch.setattr(successor, "_minute", old)
    monkeypatch.setattr(successor, "_surface", old)
    case = "gi_bleed_57m"
    values = {k: getattr(witness(), k) for k in FIELDS}
    configuration = {case: {"delivered": {"t0:0": values, "t1:0": {**values, "delivered_rate": 12}},
                            "withdrawals": {}}}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps(configuration))
    state = pilot_acceptance.Encounter(case).state
    live = {}
    config = {"account": True, "generation": "invasive-attempt"}
    def order_on(state, live, text, n):
        parsed = parse_family_actions(text)
        tagged = [{**a, "_order_id": f"t{n}:{i}"} for i, a in enumerate(parsed["actions"])]
        return ordinary.execute(state, live, {**parsed, "actions": [strip_tags(a) for a in tagged]},
                                tagged, **config)
    start = order_on(state, live, "Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes.", 0)
    assert start["executed"]
    assert state["observable"]["respiratory_support"] == "Invasive ventilation"
    adjust = order_on(state, live, "Adjust the ventilator to VC/AC FiO2 50%, PEEP 5, Vt 450 mL, rate 12. Reassess in 2 minutes.", 1)
    assert adjust["executed"]
    assert state["observable"]["respiratory_rate"] == 12
    assert state[ordinary.CHECKPOINT]["version"] == ordinary.ASSISTED_REPLAY_VERSION
    assert "tissue_perfusion" not in state["hidden"]
    assert state["hidden"].get("pulmonary_congestion") is None
    assert state["hidden"]["core_lung_water_coordinate"] is not None
    restored = json.loads(json.dumps(state))
    ordinary.activity(restored, {}, "Examination", 1, **config)
    ordinary.activity(state, live, "Examination", 1, **config)
    assert ordinary._regions(restored) == ordinary._regions(state)
    before = deepcopy(state)
    configuration[case]["delivered"]["t1:0"]["delivered_rate"] = 13
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps(configuration))
    with pytest.raises(CollectionRefused, match="ASSISTED_WITNESS_CHANGED"):
        ordinary.activity(state, live, "Examination", 1, **config)
    assert state == before


def test_invasive_witness_and_sedation_refuse_instead_of_fabricating_physiology(monkeypatch):
    from copy import deepcopy
    import runtime_shadow_evidence as ev
    import pilot_acceptance
    from laboratory_route.encounter import DevelopmentEncounter
    from laboratory_route.collection import CollectionRefused
    from clinical_core.ventilation_support import FIELDS

    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires the explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    def enter(delivered):
        return DevelopmentEncounter("gi_bleed_57m", bound_tone=True, core_source_control=True,
                                    require_certified=True, core_hb_minute=True, core_gas_panel=True,
                                    assisted_delivery={"delivered": delivered, "withdrawals": {}})
    e = enter({})
    prior = deepcopy(e.state)
    with pytest.raises(CollectionRefused, match="CORE_SESSION_HAS_UNRESOLVED_GAPS"):
        e.order("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes.")
    assert e.state == prior
    # Even with a complete delivered witness, sedation is not an awake CNS
    # trajectory. The surface refuses it instead of issuing a mental status.
    from laboratory_route.surface import surface, core_readings
    e = enter({"t0:0": {k: getattr(witness(), k) for k in FIELDS}})
    e.order("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes.")
    trial = deepcopy(e.state)
    trial["family_state"]["sedation_at"] = trial["family_state"]["elapsed"]
    from laboratory_route.minute_port import display_reading
    scenario = e.shadow.runner.replay_input().to_dict()["scenario"]
    course = run(*scenario_from_dict(scenario))
    current = course.states[-1]
    readings = display_reading(course.derived()[-1].to_dict(), current, e.shadow.runner.anchors,
                               e.shadow.runner.profile, None)
    with pytest.raises(CollectionRefused, match="RESPIRATORY_SEDATION_UNRESOLVED"):
        surface(trial, readings)


def test_authored_exact_settings_bind_real_unknown_ledger_id(monkeypatch, tmp_path):
    """Real Streamlit learner page, random ledger ids, no prescription-derived witness."""
    import json
    from clinical_core.ventilation_support import FIELDS
    from family_parser import parse_family_actions
    from active_order_context import complete_active_order
    from runtime_shadow_families import gi_assisted_receipt_key
    from test_gi_ordinary_development import setup
    from test_doses_by_solution_and_by_weight import start, submit
    from laboratory_route import ordinary, successor
    import pilot_acceptance
    import runtime_shadow_evidence as ev

    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires the explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    case = "gi_bleed_57m"
    text = "Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes."
    raw = parse_family_actions(text)["actions"][0]
    initial = pilot_acceptance.Encounter(case).state
    action, error = complete_active_order(initial, raw)
    assert not error
    key = gi_assisted_receipt_key("intubation", action)
    adjustment_text = "Adjust the ventilator to VC/AC FiO2 50%, PEEP 5, Vt 450 mL, rate 12."
    # All changed settings are explicit. The exact authored key is not a
    # delivery calculation, and cannot match a different prescription.
    raw_adjustment = parse_family_actions(adjustment_text)["actions"][0]
    adjust_key = gi_assisted_receipt_key("ventilator_adjustment", raw_adjustment)
    values = {k: getattr(witness(), k) for k in FIELDS}
    withdrawal_action = {"type": "extubation", "post_stop_fio2": .21, "device": "Room air"}
    stop_key = gi_assisted_receipt_key("extubation", withdrawal_action)
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: {
        "delivered": {key: values, adjust_key: {**values, "delivered_rate": 12}},
        "withdrawals": {stop_key: {"target_order_id": adjust_key, "post_stop_fio2": .21}}}}))
    def old(*args, **kwargs):
        raise AssertionError("the retired physiology ran")
    monkeypatch.setattr(successor, "_minute", old)
    monkeypatch.setattr(successor, "_surface", old)
    app = start(tmp_path, monkeypatch, case, "R2-05")
    # Explicit reasoning may be needed by the actual encounter gate.
    submit(app, "My working model is that ongoing hemorrhage drives shock. My priority is airway support. "
                "Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. "
                "I expect oxygenation to improve. Reassess blood pressure and oxygenation in 5 minutes.")
    state = app.session_state["state"]
    assert state.get(ordinary.MARK), [w.value for w in app.warning]
    assert state["observable"]["respiratory_support"] == "Invasive ventilation"
    assert state["observable"]["respiratory_rate"] == 16
    assert state["hidden"].get("tissue_perfusion") is None
    evidence = app.session_state["management_trace"][-1]["common_core_development_v1"]
    source = evidence["surface"][-1]["fields"]["assisted_delivery"]["source_key"]
    assert source.startswith("intervention:") and source != "intervention:" + key
    submit(app, "My working model is that ongoing hemorrhage drives shock. My priority is ventilation. "
                + adjustment_text + " I expect ventilation to change. Reassess respiratory rate in 5 minutes.")
    state = app.session_state["state"]
    assert state["observable"]["respiratory_rate"] == 12, [w.value for w in app.warning]
    next_evidence = app.session_state["management_trace"][-1]["common_core_development_v1"]
    next_source = next_evidence["surface"][-1]["fields"]["assisted_delivery"]["source_key"]
    assert next_source != source and next_source.startswith("intervention:")
    from test_doses_by_solution_and_by_weight import widget
    before = app.session_state["state"]["sim_time"]
    submit(app, "Extubate to room air. Reassess in 2 minutes.")
    assert app.session_state["pending_reasoning"]
    assert app.session_state["state"]["sim_time"] == before
    assert app.session_state["state"]["observable"]["respiratory_support"] == "Invasive ventilation"
    widget(app.text_area, "What do you think is going on?").set_value("Synthetic withdrawal test.")
    widget(app.text_area, "What do you expect to happen, or what are you trying to clarify?").set_value(
        "Whether spontaneous breathing appears.")
    widget(app.text_area, "What will you check, and when?").set_value("Breathing and blood pressure in two minutes.")
    widget(app.button, "Complete reasoning & execute held order").click().run()
    assert not app.exception
    assert app.session_state["state"]["observable"]["respiratory_support"] == "Room air", [w.value for w in app.warning]
    assert app.session_state["state"]["sim_time"] > before


def test_exact_authored_witness_refuses_a_different_receipt_or_conflict():
    from runtime_shadow import MirroredAction
    from runtime_shadow_families import gi_assisted_contributors, gi_assisted_receipt_key
    from clinical_core.ventilation_support import FIELDS
    action = {"type": "intubation", "ventilator_mode": "VC/AC", "fio2_percent": 60,
              "peep_cmh2o": 5, "rate_per_min": 16, "tidal_volume_ml": 450}
    receipt = {**action, "label": "Intubation completed"}
    event = MirroredAction("mirror", 0, "intubation", action, receipt, .6, "actual", "submission")
    values = {k: getattr(witness(), k) for k in FIELDS}
    key = gi_assisted_receipt_key("intubation", action)
    declared = {key: values}
    assert gi_assisted_contributors([event], declared, {})[0].id == "actual"
    changed = replace(event, action={**action, "rate_per_min": 20},
                      receipt={**receipt, "rate_per_min": 20})
    with pytest.raises(ValueError, match="EXPLICIT_DELIVERED_WITNESS"):
        gi_assisted_contributors([changed], declared, {})
    with pytest.raises(ValueError, match="CONFLICTING_DELIVERED_WITNESSES"):
        gi_assisted_contributors([event], {**declared, "actual": {**values, "delivered_rate": 20}}, {})


def test_invasive_withdrawal_on_ordinary_page_transaction(monkeypatch):
    import json
    from copy import deepcopy
    import runtime_shadow_evidence as ev
    import pilot_acceptance
    from laboratory_route import ordinary, successor, minute_hb
    from laboratory_route.collection import CollectionRefused
    from family_parser import parse_family_actions
    from order_ledger import strip_tags
    from clinical_core.ventilation_support import FIELDS
    from test_gi_ordinary_development import setup

    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires the explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    def old(*args, **kwargs):
        raise AssertionError("the legacy minute/surface ran")
    monkeypatch.setattr(successor, "_minute", old)
    monkeypatch.setattr(successor, "_surface", old)
    monkeypatch.setattr(minute_hb.airway_pharmacology, "step", old)
    case = "gi_bleed_57m"
    values = {k: getattr(witness(), k) for k in FIELDS}
    declaration = {"delivered": {"t0:0": values},
                   "withdrawals": {"t1:0": {"target_order_id": "t0:0", "post_stop_fio2": .21}}}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: declaration}))
    state, live = pilot_acceptance.Encounter(case).state, {}
    config = {"account": True, "generation": "withdrawal-attempt"}
    def order(parsed, n):
        tagged = [{**a, "_order_id": f"t{n}:{i}"} for i, a in enumerate(parsed["actions"])]
        return ordinary.execute(state, live, {**parsed, "actions": [strip_tags(a) for a in tagged]},
                                tagged, **config)
    start = order(parse_family_actions("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes."), 0)
    assert start["executed"] and state["observable"]["respiratory_support"] == "Invasive ventilation"
    saved = deepcopy(state)
    # The strict route cannot run the inherited drug mechanics and repaint them.
    for kind in ("procedural_sedation", "neuromuscular_blockade", "sedation_infusion"):
        with pytest.raises(CollectionRefused, match="GI_CORE_AIRWAY_PHARMACOLOGY_NOT_REPRESENTED"):
            order({"actions": [{"type": kind, "agent": "synthetic test"}]}, 1)
        assert state == saved
        live = {}  # reconstruct the last committed state; the refusal is not a committed order
    # No implicit oxygen setting or immediate withdrawal without reassessment.
    bad = {"actions": [{"type": "extubation"}]}
    with pytest.raises(CollectionRefused):
        order(bad, 1)
    assert state == saved
    # A refused transaction halts its in-memory route; replay the last committed checkpoint.
    live = {}
    stop = {"actions": [{"type": "extubation", "post_stop_fio2": .21, "device": "Room air"},
                        {"type": "reassessment", "delay_min": 2}]}
    result = order(stop, 1)
    assert result["executed"]
    assert state["observable"]["respiratory_support"] == "Room air"
    assert not state["family_state"]["invasive"]
    assert state["family_state"]["oxygen_fio2"] == .21
    assert state["observable"]["work_of_breathing"] == "Visible effort after withdrawal not modeled"
    assert "high_load_min" not in state["family_state"]
    assert not any(k.startswith("ventilator_") for k in state["treatments"])
    restored = json.loads(json.dumps(state))
    ordinary.activity(restored, {}, "Examination", 1, **config)
    ordinary.activity(state, live, "Examination", 1, **config)
    assert ordinary._regions(restored) == ordinary._regions(state)


def test_airway_effect_observations_separate_hypnosis_movement_and_analgesia():
    from runtime_shadow import MirroredAction
    from laboratory_route.support import airway_effect_observation
    from laboratory_route.collection import CollectionRefused
    def event(identity, kind, minute, agent, operation=None):
        return MirroredAction(identity, minute, kind, {"agent": agent, "operation": operation},
                              {"type": kind, "agent": agent, "label": "synthetic executed receipt"}, .6,
                              ledger_order_id=identity)
    events = [event("hyp", "procedural_sedation", 1, "synthetic hypnotic"),
              event("motor", "neuromuscular_blockade", 1, "synthetic blocker"),
              event("pain", "sedation_infusion", 2, "synthetic analgesic"),
              event("stop", "sedation_infusion", 3, "synthetic analgesic", "stop")]
    # Authored test observations, not drug durations. No automatic offset.
    witnesses = {"hyp": {"axis": "hypnosis", "observed_onset_min": 2, "observed_resolution_min": 4},
                 "motor": {"axis": "motor_block", "observed_onset_min": 2, "observed_resolution_min": 7},
                 "pain": {"axis": "analgesia", "observed_onset_min": 3, "observed_resolution_min": None}}
    # Produce the supported boundary with the actual core, not the
    # prescription/test contributor that requests delivered settings.
    anchors, disease, profile = data("gi_bleed_57m")
    course = run(anchors, (*disease, witness(start_minute=0)), 8, profile)
    def delivered(minute):
        active = course.states[minute].assisted_support
        return {**active.to_dict(), "alveolar_l_min": active.alveolar_l_min,
                "relative_venous_return": active.relative_venous_return}
    a = airway_effect_observation(events, witnesses, 3, delivered_support=delivered(3))
    assert a["active"] == {"hypnosis": True, "motor_block": True, "analgesia": True}
    b = airway_effect_observation(events, witnesses, 5, delivered_support=delivered(5))
    assert not b["active"]["hypnosis"] and b["active"]["motor_block"]
    assert b["consciousness_assessment"] == "MOTOR_RESPONSE_UNASSESSABLE_AWARENESS_UNKNOWN"
    assert b["pain_assessment"] == "BEHAVIORAL_RESPONSE_UNASSESSABLE"
    assert b["active"]["analgesia"]  # stopping an infusion is not observed recovery
    c = airway_effect_observation(events, witnesses, 5, delivered_support=None)
    assert c["ventilation"] == "SPONTANEOUS_DURING_BLOCK_UNREPRESENTED"
    d = airway_effect_observation(events, witnesses, 8, delivered_support=None)
    assert not d["active"]["motor_block"]
    assert d["hemodynamic_effect"] is d["spontaneous_drive_effect"] is None
    assert not d["runtime_authority"]
    with pytest.raises(CollectionRefused):
        airway_effect_observation(events, {**witnesses, "motor": {**witnesses["motor"], "axis": "hypnosis"}},
                                  5, delivered_support=None)
    with pytest.raises(CollectionRefused):
        airway_effect_observation(events, {**witnesses, "hyp": {**witnesses["hyp"], "observed_onset_min": 0}},
                                  5, delivered_support=None)
    with pytest.raises(CollectionRefused):
        airway_effect_observation(events, {}, 5, delivered_support=None)
    with pytest.raises(CollectionRefused, match="REQUIRES_DELIVERED_CORE_READING"):
        airway_effect_observation(events, witnesses, 5, delivered_support=witness())
    corrupt = [replace(events[0], receipt={**events[0].receipt, "agent": "another agent"}), *events[1:]]
    with pytest.raises(CollectionRefused, match="SETTLED_RECEIPT_AND_WITNESS_REQUIRED"):
        airway_effect_observation(corrupt, witnesses, 5, delivered_support=delivered(5))


def test_withdrawal_reader_is_narrow_and_not_a_readiness_decision():
    from laboratory_route.support import parse_explicit_withdrawal
    assert parse_explicit_withdrawal("Extubate to room air. Reassess in 2 minutes.")["actions"] == [
        {"type": "extubation", "post_stop_fio2": .21, "device": "Room air"},
        {"type": "reassessment", "delay_min": 2}]
    for text in ["Consider extubation to room air. Reassess in 2 minutes.",
                 "Extubate to room air if improved. Reassess in 2 minutes.",
                 "Do not extubate to room air. Reassess in 2 minutes.",
                 "Extubate to room air. Reassess in 2 minutes. Give blood.",
                 "Extubate to room air.", "Extubate to room air. Reassess in 121 minutes."]:
        assert parse_explicit_withdrawal(text) is None


def test_invasive_withdrawal_refuses_wrong_source_and_conflicting_witnesses():
    from runtime_shadow import MirroredAction
    from runtime_shadow_families import gi_assisted_contributors, gi_assisted_receipt_key
    from clinical_core.ventilation_support import FIELDS
    action = {"type": "intubation", "ventilator_mode": "VC/AC", "fio2_percent": 60,
              "peep_cmh2o": 5, "rate_per_min": 16, "tidal_volume_ml": 450}
    start = MirroredAction("mirror", 0, "intubation", action, {**action, "label": "Executed"}, .6, "actual")
    stop = {"type": "extubation", "device": "Room air", "post_stop_fio2": .21}
    stopped = MirroredAction("mirror2", 5, "extubation", stop, {**stop, "label": "Executed"}, .21, "stop")
    delivered = {"actual": {k: getattr(witness(), k) for k in FIELDS}}
    valid = {"target_order_id": "actual", "post_stop_fio2": .21}
    actual = gi_assisted_contributors([start, stopped], delivered, {"stop": valid})
    assert actual[0].stop_minute == 5
    for wrong in ({"stop": {**valid, "target_order_id": "wrong"}},
                  {"stop": {**valid, "post_stop_fio2": .5}}, {}):
        with pytest.raises(ValueError, match="EXPLICIT_WITHDRAWAL_REQUIRED"):
            gi_assisted_contributors([start, stopped], delivered, wrong)
    with pytest.raises(ValueError, match="CONFLICTING_WITHDRAWAL"):
        gi_assisted_contributors([start, stopped], delivered, {"stop": valid,
            gi_assisted_receipt_key("extubation", stop): {**valid, "target_order_id": "other"}})
    with pytest.raises(ValueError, match="EXPLICIT_WITHDRAWAL_REQUIRED"):
        gi_assisted_contributors([stopped], delivered, {"stop": valid})
