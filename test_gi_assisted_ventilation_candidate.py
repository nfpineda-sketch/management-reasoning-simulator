"""Unsealed research proposal: delivered breaths and filling, not an NIV order mapping."""
from dataclasses import replace
import json

import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture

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
def test_a9_lineage_rebuilds_certified_a8_and_respects_real_certification():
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
    assert verdict["active_core"] == a9.REVISION
    # This check remains meaningful both before and after the certification.
    # Read the actual (not previewed) record independently of the gate.
    declared = json.loads((a9.ROOT / "docs/revision/PHASE2_AMENDMENT_9.json").read_text())["certification"]["status"]
    assert declared in ("CANDIDATE", "CERTIFIED")
    assert verdict["status"] == declared
    assert verdict["failed"] == (["active_core_certified"] if declared == "CANDIDATE" else [])
    assert shadow.gi_development_lineage()["ok"] is (declared == "CERTIFIED")
    assert records.index_problems() == []
    # A8's serialized shape AND generated dataclass repr belong to the
    # historical view. Restoring the view must restore the live A9 field.
    from dataclasses import fields
    from clinical_core.derived import arrival_state
    anchors, _, profile = data("gi_bleed_57m")
    state = arrival_state(anchors, profile)
    assert "assisted_support" in {f.name for f in fields(CoreState)}
    assert "assisted_support=" in repr(state)
    with a9.closure_view():
        assert "assisted_support" not in {f.name for f in fields(CoreState)}
        assert "assisted_support=" not in repr(state)
    assert "assisted_support" in {f.name for f in fields(CoreState)}
    assert "assisted_support=" in repr(state)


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


def test_real_ordinary_boluses_and_spontaneous_recovery_with_explicit_witness(monkeypatch):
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
        pytest.skip("requires explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    case = "gi_bleed_57m"
    sed = parse_family_actions("Give etomidate 10 mg IV. Reassess in 1 minute.")
    blocker = parse_family_actions("Give rocuronium 50 mg IV. Reassess in 1 minute.")
    # Synthetic coordinates are not the effects or duration of those drugs.
    from runtime_shadow_families import gi_airway_drug_action
    sed_rows = [[.5, .5, True, False, False], [.5, .25, False, False, False],
                [.25, .125, False, False, False], [.125, .0625, False, False, False],
                [0, 0, False, False, False]]
    block_rows = [[0, 0, False, True, False], [0, 0, False, False, False]]
    declaration = {
        "delivered": {"t0:0": {k: getattr(witness(), k) for k in FIELDS}},
        "withdrawals": {"t3:0": {"target_order_id": "t0:0", "post_stop_fio2": .21}},
        "pharmacology": {
            "t1:0": {"action": gi_airway_drug_action(sed["actions"][0]), "rows": sed_rows},
            "t2:0": {"action": gi_airway_drug_action(blocker["actions"][0]), "rows": block_rows}}}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: declaration}))
    legacy_order = successor._order
    def forbid_legacy_drug(state, action):
        if action["type"] in ("procedural_sedation", "neuromuscular_blockade", "sedation_infusion"):
            raise AssertionError("legacy drug dynamics ran")
        return legacy_order(state, action)
    def forbid_clock(*args, **kwargs):
        raise AssertionError("legacy airway clock ran")
    monkeypatch.setattr(successor, "_order", forbid_legacy_drug)
    monkeypatch.setattr(minute_hb.airway_pharmacology, "step", forbid_clock)
    import analgesia
    monkeypatch.setattr(analgesia, "step", forbid_clock)
    state, live = pilot_acceptance.Encounter(case).state, {}
    config = {"account": True, "generation": "pharmacology-witness-test"}

    def order(parsed, n):
        tagged = [{**a, "_order_id": f"t{n}:{i}"} for i, a in enumerate(parsed["actions"])]
        return ordinary.execute(state, live, {**parsed, "actions": [strip_tags(a) for a in tagged]}, tagged, **config)
    start = order(parse_family_actions("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 5 minutes."), 0)
    assert start["executed"]
    prior = deepcopy(state)
    with pytest.raises(CollectionRefused, match="OPIOID_PRELOAD_AND_ANALGESIA"):
        order(parse_family_actions("Give morphine 2 mg IV. Reassess in 1 minute."), 1)
    assert state == prior
    live = {}  # reopen only from the unchanged, validated checkpoint
    assert order(sed, 1)["executed"]
    a = state["family_state"]["common_core_airway_drug_reading"]
    assert a["active"] == {"hypnosis": True, "motor_block": False, "analgesia": False}
    assert a["central_availability"] == .5
    assert a["vasodilatory_burden"] == .5
    assert "hypnosis" in state["observable"]["mental_status"]
    assert "pain_score" not in state["observable"]
    assert state["observable"]["respiratory_rate"] == 16  # delivered, not drive
    assert order(blocker, 2)["executed"]
    b = state["family_state"]["common_core_airway_drug_reading"]
    assert b["active"] == {"hypnosis": False, "motor_block": True, "analgesia": False}
    assert "awareness unknown" in state["observable"]["mental_status"]
    assert b["central_availability"] == .5
    # Unsupported withdrawal is transactional, blocked until the actual motor
    # observation resolves; not an assessment of readiness.
    stop = {"actions": [{"type": "extubation", "post_stop_fio2": .21, "device": "Room air"},
                        {"type": "reassessment", "delay_min": 2}]}
    before = deepcopy(state)
    with pytest.raises(CollectionRefused):
        order(stop, 3)
    assert state == before
    live = {}
    ordinary.activity(state, live, "Examination", 1, **config)
    c = state["family_state"]["common_core_airway_drug_reading"]
    assert not c["active"]["motor_block"] and c["central_availability"] == .75
    result = order(stop, 3)
    assert result["executed"] and state["observable"]["respiratory_support"] == "Room air"
    d = state["family_state"]["common_core_airway_drug_reading"]
    assert d["central_availability"] == 1.0 and d["vasodilatory_burden"] == 0.0
    surface = result["common_core_development"]["surface"]
    assert surface[0]["fields"]["airway_drug_effects"]["central_availability"] == .875
    assert surface[0]["fields"].get("assisted_delivery") is None
    assert not any(state["family_state"].get(k) for k in ("sedation_at", "paralysis_until", "sedation_bp_drop"))
    # The serialized ordinary checkpoint actually replays every source and domain.
    restored = json.loads(json.dumps(state))
    ordinary.activity(restored, {}, "Examination", 1, **config)
    ordinary.activity(state, live, "Examination", 1, **config)
    assert ordinary._regions(restored) == ordinary._regions(state)


def test_drug_witness_rejects_unsettled_wrong_axis_overlap_and_unobserved_tail():
    from runtime_shadow import MirroredAction
    from runtime_shadow_families import (gi_airway_drug_action, gi_airway_drug_key,
                                         gi_airway_drug_witness, gi_airway_drug_contributors)
    sed = {"type": "procedural_sedation", "agent": "synthetic sedative", "route": "IV", "dose_mg": 1}
    block = {"type": "neuromuscular_blockade", "agent": "synthetic blocker", "route": "IV", "dose_mg": 1}
    def spec(action, rows):
        return {"action": gi_airway_drug_action(action), "rows": rows}
    neutral = [0, 0, False, False, False]
    hyp = [.5, .5, True, False, False]
    motor = [0, 0, False, True, False]
    exact = gi_airway_drug_key(sed)
    authored = {exact: spec(sed, [hyp, neutral])}
    tagged = {**sed, "_order_id": "actual"}
    built = gi_airway_drug_witness(tagged, authored, start_minute=0)
    assert built.observed_at(1) == tuple(hyp)
    assert built.observed_at(20) == tuple(neutral)
    for action in ({**tagged, "dose_mg": 2}, {**tagged, "route": "IM"},
                   {**tagged, "after_result": "lab"}, {**tagged, "dose_mg_per_kg": 1}):
        with pytest.raises(ValueError):
            gi_airway_drug_witness(action, authored, start_minute=0)
    for action, row in ((block, hyp), (sed, motor), (sed, [float("nan"), 0, False, False, False])):
        with pytest.raises(ValueError):
            gi_airway_drug_witness({**action, "_order_id": "actual"},
                                   {"actual": spec(action, [row])}, start_minute=0)
    tail = gi_airway_drug_witness(tagged, {"actual": spec(sed, [hyp])}, start_minute=0)
    with pytest.raises(ValueError, match="HORIZON_EXHAUSTED"):
        tail.observed_at(2)
    def settled(action, id, minute, **changes):
        receipt = {**action, "source": "COMMON_CORE_EXPLICIT_AIRWAY_WITNESS", "label": "Executed", **changes}
        return MirroredAction("mirror-" + id, minute, action["type"], action, receipt, None, id)
    event = settled(sed, "actual", 0)
    assert len(gi_airway_drug_contributors([event], authored)) == 1
    with pytest.raises(ValueError, match="SETTLED_RECEIPT_REQUIRED"):
        gi_airway_drug_contributors([settled(sed, "actual", 0, source="legacy")], authored)
    with pytest.raises(ValueError, match="OVERLAPPING_EFFECT"):
        gi_airway_drug_contributors([event, settled(sed, "repeat", 0)], authored)
    assert len(gi_airway_drug_contributors([event, settled(block, "motor", 0)],
                                          {**authored, "motor": spec(block, [motor, neutral])})) == 2


def test_drug_exact_key_executes_through_real_learner_ui(monkeypatch, tmp_path):
    import json
    import pilot_acceptance
    import runtime_shadow_evidence as ev
    from clinical_core.ventilation_support import FIELDS
    from family_parser import parse_family_actions
    from active_order_context import complete_active_order
    from runtime_shadow_families import gi_assisted_receipt_key, gi_airway_drug_key, gi_airway_drug_action
    from test_gi_ordinary_development import setup
    from test_doses_by_solution_and_by_weight import start, submit
    from laboratory_route import ordinary, successor
    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    case = "gi_bleed_57m"
    start_text = "Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16."
    initial = pilot_acceptance.Encounter(case).state
    action, error = complete_active_order(initial, parse_family_actions(start_text)["actions"][0])
    assert not error
    start_key = gi_assisted_receipt_key("intubation", action)
    drug_text = "Give etomidate 10 mg IV."
    drug = parse_family_actions(drug_text)["actions"][0]
    drug_key = gi_airway_drug_key(drug)
    declaration = {"delivered": {start_key: {k: getattr(witness(), k) for k in FIELDS}}, "withdrawals": {},
                   "pharmacology": {drug_key: {"action": gi_airway_drug_action(drug),
                       "rows": [[.5, .5, True, False, False], [0, 0, False, False, False]]}}}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: declaration}))
    original = successor._order
    def no_legacy_drug(state, a):
        assert a["type"] != "procedural_sedation"
        return original(state, a)
    monkeypatch.setattr(successor, "_order", no_legacy_drug)
    app = start(tmp_path, monkeypatch, case, "R2-05")
    submit(app, "My working model is hemorrhage causing shock. My priority is airway support. "
                + start_text + " I expect oxygenation to improve. Reassess oxygenation in 5 minutes.")
    assert app.session_state["state"].get(ordinary.MARK), [w.value for w in app.warning]
    submit(app, "My working model is hemorrhage causing shock. My priority is sedation. "
                + drug_text + " I expect hypnosis. Reassess blood pressure in 1 minute.")
    state = app.session_state["state"]
    assert state["family_state"].get("common_core_airway_drug_reading"), [w.value for w in app.warning]
    drugs = state["family_state"]["common_core_airway_drug_reading"]
    assert drugs["active"]["hypnosis"] and drugs["central_availability"] == .5
    assert drugs["effects"][0]["order_id"] != drug_key
    assert state["observable"]["respiratory_rate"] == 16
    evidence = app.session_state["management_trace"][-1]["common_core_development_v1"]
    assert evidence["surface"][-1]["fields"]["airway_drug_effects"] == drugs


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_drug_capability_without_receipt_is_inert_and_effects_reach_core(case, monkeypatch):
    from runtime_shadow_families import with_gi_assisted_delivery, airway_drug_contributor_type
    base = with_acid_base(GiHaemorrhageAdapter())
    baseline = with_gi_assisted_delivery(base, {}, {})
    # Configuration alone must not administer anything or change a patient.
    enabled = with_gi_assisted_delivery(base, {}, {}, {"unused": {"action": {}, "rows": []}})
    anchors = base.anchors(case, COMMITTED)
    disease = base.writers(case, COMMITTED)
    prior = run(anchors, (*disease, witness()), 16, baseline.profile(COMMITTED))
    empty = run(anchors, (*disease, witness()), 16, enabled.profile(COMMITTED))
    assert [s.to_dict() for s in prior.states] == [s.to_dict() for s in empty.states]
    assert [r.to_dict() for r in prior.derived()] == [r.to_dict() for r in empty.derived()]
    # Exogenous coordinates are deliberately synthetic. The vascular effect
    # must be computed by the common tone reader, rather than painted on MAP.
    drug = airway_drug_contributor_type()("s", 10, "synthetic probe", "procedural_sedation",
                                          [[.5, .5, True, False, False],
                                           [.5, .5, False, False, False],
                                           [.5, .5, False, False, False],
                                           [0, 0, False, False, False]])
    profile = enabled.profile(COMMITTED)
    actual = run(anchors, (*disease, witness(), drug), 16, profile)
    assert actual.states[11].aux.central_availability == .5
    assert actual.states[11].aux.vasodilatory_burden == .5
    assert actual.derived()[12].to_dict()["pressure_rel"] < empty.derived()[12].to_dict()["pressure_rel"]
    assert actual.states[11].assisted_support == empty.states[11].assisted_support
    assert actual.states[13].assisted_support is None
    assert actual.states[13].aux.central_availability == .5
    assert respiration(actual.states[13], anchors, profile).paco2 > respiration(empty.states[13], anchors, profile).paco2
    assert actual.states[14].aux.central_availability == 1
    assert actual.states[14].aux.vasodilatory_burden == 0
    scenario = scenario_to_dict(anchors, (*disease, witness(), drug), 16, profile)
    assert run(*scenario_from_dict(scenario)).digest() == actual.digest()
    # A fresh process has no lazy development type registered yet. Exercise
    # the actual replay bridge without assuming a previous live encounter.
    from clinical_core import integration
    from runtime_shadow_families import replay_trajectory, GI_AIRWAY_DRUG_TYPE
    monkeypatch.delitem(integration._REGISTRY, GI_AIRWAY_DRUG_TYPE)
    assert replay_trajectory(scenario)[0].digest() == actual.digest()


def test_infusion_transition_owns_effects_and_horizon(monkeypatch):
    from runtime_shadow import MirroredAction
    from runtime_shadow_families import (gi_airway_drug_action, gi_airway_drug_key,
                                         gi_infusion_contributors)
    def action(op, rate):
        return {"type": "sedation_infusion", "agent": "synthetic", "route": "IV",
                "operation": op, "rate": rate, "units": "mg/h" if rate is not None else None}
    start, adjust, stop = action("start", 1), action("adjust", 2), action("stop", None)
    def declaration(a, rows, target):
        return {"action": gi_airway_drug_action(a), "rows": rows, "target_order_id": target}
    probes = {gi_airway_drug_key(start): declaration(start, [[.125, 0, False, False, True, 2],
                        [.25, 0, False, False, True, 1]], None),
              gi_airway_drug_key(adjust): declaration(adjust, [[.5, 0, False, False, True, 1]],
                        gi_airway_drug_key(start)),
              gi_airway_drug_key(stop): declaration(stop, [[.25, 0, False, False, True, 2],
                        [0, 0, False, False, False, 4]], gi_airway_drug_key(adjust))}
    def event(a, identity, minute, target):
        return MirroredAction("mirror-" + identity, minute, a["type"], a,
            {**a, "type": "sedation_infusion", "label": "settled",
             "source": "COMMON_CORE_EXPLICIT_AIRWAY_WITNESS", "target_order_id": target,
             "episode_id": "s"}, None, identity)
    started = event(start, "s", 0, None)
    changed = event(adjust, "a", 2, "s")
    stopped = event(stop, "z", 3, "a")
    early, = gi_infusion_contributors([started], probes)
    with pytest.raises(ValueError, match="HORIZON_EXHAUSTED"):
        early.observed_at(3)
    full, = gi_infusion_contributors([started, changed, stopped], probes)
    assert full.source == early.source
    assert [full.observed_at(i) for i in range(3)] == [early.observed_at(i) for i in range(3)]
    assert full.observed_at(3)[0] == .5
    assert full.observed_at(4)[0] == .25  # stopping is not recovery
    assert full.observation_at(5) == (0, 0, False, False, False, 4)
    assert full.observation_at(6) == (0, 0, False, False, False, None)
    from clinical_core import integration
    from runtime_shadow_families import (replay_trajectory, GI_AIRWAY_INFUSION_TYPE,
                                          with_gi_assisted_delivery)
    adapter = with_gi_assisted_delivery(with_acid_base(GiHaemorrhageAdapter()), {}, {}, probes)
    anchors = adapter.anchors("gi_bleed_57m", COMMITTED)
    writers = (*adapter.writers("gi_bleed_57m", COMMITTED), full)
    profile = adapter.profile(COMMITTED)
    course = run(anchors, writers, 6, profile)
    scenario = scenario_to_dict(anchors, writers, 6, profile)
    monkeypatch.delitem(integration._REGISTRY, GI_AIRWAY_INFUSION_TYPE)
    assert replay_trajectory(scenario)[0].digest() == course.digest()
    for history in ([changed], [started, event(adjust, "a", 2, "other")],
                    [started, event(adjust, "a", 3, "s")], [started, started]):
        with pytest.raises(ValueError):
            gi_infusion_contributors(history, probes)
    wrong = {**probes, gi_airway_drug_key(adjust): declaration(adjust,
                [[.5, 0, True, False, True, 1]], "s")}
    with pytest.raises(ValueError, match="PAIN_REPORT_NOT_ASSESSABLE"):
        gi_infusion_contributors([started, changed], wrong)


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_infusion_actual_orders_residual_analgesia_and_core_respiratory_reader(case, monkeypatch):
    import json
    from copy import deepcopy
    import runtime_shadow_evidence as ev
    import pilot_acceptance
    from clinical_core.ventilation_support import FIELDS
    from family_parser import parse_family_actions
    from order_ledger import strip_tags
    from runtime_shadow_families import gi_airway_drug_action
    from laboratory_route import ordinary, successor, support
    from laboratory_route.collection import CollectionRefused
    from test_gi_ordinary_development import setup
    import work_of_breathing, analgesia
    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    # These are test inputs only; the observations are synthetic and do not
    # describe actual pharmacology of the named agent or its clinical doses.
    texts = ["Start fentanyl 50 mcg/h IV. Reassess in 1 minute.",
             "Adjust fentanyl to 25 mcg/h IV. Reassess in 1 minute.",
             "Stop fentanyl. Reassess in 1 minute."]
    parsed = [parse_family_actions(t) for t in texts]
    actions = [p["actions"][0] for p in parsed]
    assert [a["operation"] for a in actions] == ["start", "adjust", "stop"]
    rows = [[[.125, .125, False, False, True, 2], [.125, .125, False, False, True, 2]],
            [[.25, .125, False, False, True, 1]],
            [[.125, .0625, False, False, True, None], [0, 0, False, False, False, 3]]]
    declarations = {f"t{i+1}:0": {"action": gi_airway_drug_action(a), "rows": rows[i],
                                  "target_order_id": None if i == 0 else f"t{i}:0"}
                    for i, a in enumerate(actions)}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: {
        "delivered": {"t0:0": {k: getattr(witness(), k) for k in FIELDS}},
        "withdrawals": {"t4:0": {"target_order_id": "t0:0", "post_stop_fio2": .21}},
        "pharmacology": declarations}}))
    old = successor._order
    def no_legacy_drug(s, a):
        assert a["type"] != "sedation_infusion"
        return old(s, a)
    def forbidden(*args, **kwargs):
        raise AssertionError("retired clock/reader called")
    monkeypatch.setattr(successor, "_order", no_legacy_drug)
    monkeypatch.setattr(work_of_breathing, "count_minute", forbidden)
    monkeypatch.setattr(work_of_breathing, "describe", forbidden)
    monkeypatch.setattr(analgesia, "step", forbidden)
    state, live = pilot_acceptance.Encounter(case).state, {}
    config = {"account": True, "generation": "infusion-witness-test"}
    def order(p, n):
        tagged = [{**a, "_order_id": f"t{n}:{i}"} for i, a in enumerate(p["actions"])]
        return ordinary.execute(state, live, {**p, "actions": [strip_tags(a) for a in tagged]}, tagged, **config)
    start = order(parse_family_actions("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 1 minute."), 0)
    assert start["executed"]
    assert order(parsed[0], 1)["executed"]
    f = state["family_state"]
    assert f["common_core_active_infusions"]["fentanyl"]["order_id"] == "t1:0"
    assert state["observable"]["pain_score"] == 2
    assert f["common_core_airway_drug_reading"]["central_availability"] == .875
    spontaneous = state["hidden"]["core_respiratory_coordinates"]["spontaneous_rate_equivalent"]
    assert state["hidden"]["core_respiratory_coordinates"]["delivered_respiratory_rate"] == 16
    assert state["hidden"]["core_respiratory_coordinates"]["mechanical_work"] is None
    # The generic legacy infusion resolver must not touch a different drug.
    with pytest.raises(CollectionRefused, match="NAME_EXPLICITLY_REQUIRED"):
        support.split_assisted_bundle(state, parse_family_actions("Stop fentanyl infusion. Reassess in 1 minute."),
                                       enabled=True)
    before = deepcopy(state)
    assert order(parsed[1], 2)["executed"]
    f = state["family_state"]
    assert f["common_core_active_infusions"]["fentanyl"]["episode_id"] == "t1:0"
    effect = f["common_core_airway_drug_reading"]["effects"][0]
    assert effect["order_id"] == "t1:0" and effect["transition_order_id"] == "t2:0"
    assert f["common_core_airway_drug_reading"]["central_availability"] == .75
    assert state["observable"]["pain_score"] == 1
    assert state["hidden"]["core_respiratory_coordinates"]["spontaneous_rate_equivalent"] < spontaneous
    assert state["observable"]["respiratory_rate"] == 16
    assert order(parsed[2], 3)["executed"]
    f = state["family_state"]
    assert not f["common_core_active_infusions"] and not state["treatments"]["sedation_infusion"]
    assert f["common_core_airway_drug_reading"]["active"]["analgesia"]
    assert f["common_core_airway_drug_reading"]["central_availability"] == .875
    assert "pain_score" not in state["observable"]
    assert not f.get("sedation_infusion") and not f.get("morphine_mg")
    stop = {"actions": [{"type": "extubation", "post_stop_fio2": .21, "device": "Room air"},
                        {"type": "reassessment", "delay_min": 1}]}
    result = order(stop, 4)
    assert result["executed"] and state["observable"]["respiratory_support"] == "Room air"
    reading = state["hidden"]["core_respiratory_coordinates"]
    assert reading["central_availability"] == 1 and reading["delivered_respiratory_rate"] is None
    assert reading["spontaneous_rate_equivalent"] == state["observable"]["respiratory_rate"]
    assert state["observable"]["pain_score"] == 3
    assert state["observable"]["work_of_breathing"] == "Visible effort after withdrawal not modeled"
    assert "high_load_min" not in state["family_state"]
    restored = json.loads(json.dumps(state))
    ordinary.activity(restored, {}, "Examination", 1, **config)
    ordinary.activity(state, live, "Examination", 1, **config)
    assert ordinary._regions(restored) == ordinary._regions(state)
    assert "pain_score" not in state["observable"]
    assert state["observable"]["discomfort"] == "Pain not observed after treatment"
    receipts = state["treatments"]["common_core_infusion_receipts"]
    assert [r["target_order_id"] for r in receipts] == [None, "t1:0", "t2:0"]
    assert before["family_state"]["common_core_active_infusions"]["fentanyl"]["order_id"] == "t1:0"


def test_infusion_exact_keys_execute_through_real_learner_ui(monkeypatch, tmp_path):
    import json
    import pilot_acceptance
    import runtime_shadow_evidence as ev
    from clinical_core.ventilation_support import FIELDS
    from family_parser import parse_family_actions
    from active_order_context import complete_active_order
    from runtime_shadow_families import gi_assisted_receipt_key, gi_airway_drug_key, gi_airway_drug_action
    from test_gi_ordinary_development import setup
    from test_doses_by_solution_and_by_weight import start, submit
    from laboratory_route import ordinary, successor
    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    case = "gi_bleed_57m"
    start_text = "Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16."
    initial = pilot_acceptance.Encounter(case).state
    action, error = complete_active_order(initial, parse_family_actions(start_text)["actions"][0])
    assert not error
    start_key = gi_assisted_receipt_key("intubation", action)
    texts = ["Start fentanyl 50 mcg/h IV.", "Adjust fentanyl to 25 mcg/h IV.", "Stop fentanyl."]
    actions = [parse_family_actions(t)["actions"][0] for t in texts]
    keys = [gi_airway_drug_key(a) for a in actions]
    rows = [[[.125, 0, False, False, True, 2]], [[.25, 0, False, False, True, 1]],
            [[.125, 0, False, False, True, None], [0, 0, False, False, False, 3]]]
    declarations = {k: {"action": gi_airway_drug_action(a), "rows": rows[i],
                        "target_order_id": keys[i-1] if i else None}
                    for i, (k, a) in enumerate(zip(keys, actions))}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: {
        "delivered": {start_key: {k: getattr(witness(), k) for k in FIELDS}},
        "withdrawals": {}, "pharmacology": declarations}}))
    original = successor._order
    def no_legacy_drug(state, a):
        assert a["type"] != "sedation_infusion"
        return original(state, a)
    monkeypatch.setattr(successor, "_order", no_legacy_drug)
    app = start(tmp_path, monkeypatch, case, "R2-05")
    submit(app, "My working model is hemorrhage causing shock. My priority is airway support. "
                + start_text + " I expect oxygenation to improve. Reassess oxygenation in 1 minute.")
    assert app.session_state["state"].get(ordinary.MARK), [w.value for w in app.warning]
    identities = []
    for i, t in enumerate(texts):
        submit(app, "My working model is hemorrhage causing shock. My priority is analgesia. "
                    + t + " I expect pain relief. Reassess blood pressure in 1 minute.")
        state = app.session_state["state"]
        receipts = state["treatments"].get("common_core_infusion_receipts", [])
        assert len(receipts) == i + 1, [w.value for w in app.warning]
        identities.append(receipts[-1]["order_id"])
        assert identities[-1] != keys[i]
        assert receipts[-1]["target_order_id"] == (identities[i-1] if i else None)
        assert state["observable"]["respiratory_rate"] == 16
        effect = state["family_state"]["common_core_airway_drug_reading"]
        assert effect["active"]["analgesia"]
        if i < 2:
            assert state["observable"]["pain_score"] == 2-i
        else:
            assert "pain_score" not in state["observable"]
            assert not state["family_state"]["common_core_active_infusions"]
            assert effect["central_availability"] == .875
        evidence = app.session_state["management_trace"][-1]["common_core_development_v1"]
        assert evidence["surface"][-1]["fields"]["airway_drug_effects"] == effect


def synthetic_organ_parameters(temperature=37.):
    # Deliberately synthetic dimensional model parameters. No calibration.
    return {"renal": {"baseline_ml_min": 1.},
            "thermal": {"arrival_c": temperature, "ambient_c": 30.,
                        "heat_capacity_j_k": 60000., "conductance_w_k": 10., "heat_input_w": 30.},
            "respiratory_work": {"tidal_volume_l": .5, "elastance_cm_h2o_l": 20.,
                "resistance_cm_h2o_s_l": 5., "inspiratory_fraction": .4, "reserve_j": 20.,
                "recovery_j_min": 1., "assisted_patient_work_j_min": 0.}}


def synthetic_kinetics():
    return {"volume_l": 1., "clearance_l_min": .5, "central_ec50_mg_l": .1,
            "tone_ec50_mg_l": .2, "central_max_loss": .5, "tone_max_load": .2}


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_organ_models_are_core_owned_dimensional_and_replayable(case, monkeypatch):
    from clinical_core import integration
    from runtime_shadow_families import (gi_organ_contributor_type, GI_ORGAN_MODEL_TYPE,
                                         gi_organ_reading, replay_trajectory)
    from math import exp
    anchors, disease, profile = data(case)
    p = synthetic_organ_parameters()
    model = gi_organ_contributor_type()("gi_declared_organ_models", p)
    writers = (*disease, witness(), model)
    course = run(anchors, writers, 20, profile)
    usual = run(anchors, (*disease, witness()), 20, profile)
    readings = [gi_organ_reading(state, writers) for state in course.states]
    volumes = [r["renal"]["produced_ml"] for r in readings]
    assert volumes[0] == 0
    for i in range(1, 21):
        assert volumes[i]-volumes[i-1] == pytest.approx(usual.derived()[i-1].output_rel)
        assert readings[i]["thermal"]["temperature_c"] == pytest.approx(33 + 4 * exp(-.01 * i))
        assert course.states[i].blood == usual.states[i].blood
    assert readings[4]["respiratory_work"]["reserve_j"] < readings[0]["respiratory_work"]["reserve_j"]
    assert readings[8]["respiratory_work"]["reserve_j"] > readings[6]["respiratory_work"]["reserve_j"]
    assert readings[8]["respiratory_work"]["work_input_j_min"] == 0
    assert readings[15]["respiratory_work"]["work_input_j_min"] > 0
    assert readings[15]["respiratory_work"]["ventilation_feedback"] is None
    assert readings[15]["renal"]["circulating_volume_debit"] is None
    scenario = scenario_to_dict(anchors, writers, 20, profile)
    monkeypatch.delitem(integration._REGISTRY, GI_ORGAN_MODEL_TYPE)
    assert replay_trajectory(scenario)[0].digest() == course.digest()
    with pytest.raises(ValueError):
        gi_organ_contributor_type()("gi_declared_organ_models",
                                   {**p, "renal": {"baseline_ml_min": -1}})


def test_kinetic_infusion_exact_solution_and_core_replay(monkeypatch):
    from clinical_core import integration
    from dataclasses import replace
    from math import exp
    from runtime_shadow_families import (airway_kinetic_infusion_type, GI_KINETIC_INFUSION_TYPE,
                                         replay_trajectory)
    anchors, disease, profile = data("gi_bleed_57m")
    p = synthetic_kinetics()
    writer = airway_kinetic_infusion_type()("s", 0, "synthetic",
        (("s", 0, "start", .1, "mg/min", p), ("a", 2, "adjust", .2, "mg/min", p),
         ("z", 4, "stop", None, None, p)))
    assert writer.concentration_at(2) == pytest.approx(.2*(1-exp(-1)))
    assert writer.concentration_at(4) == pytest.approx(.4 + (writer.concentration_at(2)-.4)*exp(-1))
    assert writer.concentration_at(6) == pytest.approx(writer.concentration_at(4)*exp(-1))
    profile = replace(profile, vasodilatory_burden_to_tone_gain=1.)
    course = run(anchors, (*disease, writer), 15, profile)
    assert course.states[5].aux.central_availability < course.states[15].aux.central_availability < 1
    for state in course.states:
        assert state.aux.central_availability == pytest.approx(1-writer.observed_at(state.minute)[0])
    scenario = scenario_to_dict(anchors, (*disease, writer), 15, profile)
    monkeypatch.delitem(integration._REGISTRY, GI_KINETIC_INFUSION_TYPE)
    assert replay_trajectory(scenario)[0].digest() == course.digest()
    with pytest.raises(ValueError, match="AMBIGUOUS_TRANSITION"):
        airway_kinetic_infusion_type()("s", 0, "synthetic", (("s", 0, "start", .1, "mg/min", p),
            ("a", 1, "adjust", .2, "mg/min", {**p, "volume_l": 2.})))


@pytest.mark.parametrize("case", GiHaemorrhageAdapter.cases)
def test_organ_and_kinetic_models_actual_ordinary_route(case, monkeypatch):
    import json
    import pilot_acceptance
    import runtime_shadow_evidence as ev
    import urine_output, antipyretics, work_of_breathing
    from clinical_core.ventilation_support import FIELDS
    from family_parser import parse_family_actions
    from runtime_shadow_families import gi_airway_drug_action
    from order_ledger import strip_tags
    from laboratory_route import ordinary
    from laboratory_route.collection import CollectionRefused
    from test_gi_ordinary_development import setup
    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    state, live = pilot_acceptance.Encounter(case).state, {}
    temp = state["observable"]["temperature_c"]
    texts = ["Start fentanyl 50 mcg/h IV. Reassess in 2 minutes.",
             "Adjust fentanyl to 25 mcg/h IV. Reassess in 2 minutes.",
             "Stop fentanyl. Reassess in 2 minutes."]
    parsed = [parse_family_actions(t) for t in texts]
    declarations = {f"t{i+2}:0": {"action": gi_airway_drug_action(p["actions"][0]),
        "kinetics": synthetic_kinetics(), "target_order_id": None if i == 0 else f"t{i+1}:0"}
        for i,p in enumerate(parsed)}
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: {
        "delivered": {"t1:0": {k: getattr(witness(), k) for k in FIELDS}},
        "withdrawals": {}, "pharmacology": declarations, "organ_models": synthetic_organ_parameters(temp)}}))
    def forbidden(*args, **kwargs):
        raise AssertionError("retired physiological reader ran")
    monkeypatch.setattr(urine_output, "step", forbidden)
    monkeypatch.setattr(antipyretics, "temperature", forbidden)
    monkeypatch.setattr(work_of_breathing, "describe", forbidden)
    monkeypatch.setattr(work_of_breathing, "count_minute", forbidden)
    config = {"account": True, "generation": "organ-kinetic"}
    def order(p, n):
        tagged = [{**a, "_order_id": f"t{n}:{i}"} for i,a in enumerate(p["actions"])]
        return ordinary.execute(state, live, {**p, "actions": [strip_tags(a) for a in tagged]}, tagged, **config)
    assert order(parse_family_actions("Insert urinary catheter. Reassess in 5 minutes."), 0)["executed"]
    first = state["hidden"]["core_organ_models"]
    assert state["family_state"]["urinary_catheter"]
    assert first["renal"]["produced_ml"] > 0
    assert state["observable"]["temperature_c"] == round(first["thermal"]["temperature_c"], 1)
    assert order(parse_family_actions("Intubate VC/AC FiO2 60% PEEP 5 Vt 450 mL rate 16. Reassess in 1 minute."), 1)["executed"]
    assert order(parsed[0], 2)["executed"]
    assert order(parsed[1], 3)["executed"]
    before = state["family_state"]["common_core_airway_drug_reading"]
    assert before["pharmacological_assessment_unknown"] and before["active"]["hypnosis"] is None
    assert order(parsed[2], 4)["executed"]
    stopped = state["family_state"]["common_core_airway_drug_reading"]
    assert stopped["effects"][0]["concentration_mg_l"] < before["effects"][0]["concentration_mg_l"]
    assert stopped["central_availability"] > before["central_availability"]
    assert not state["family_state"]["common_core_active_infusions"]
    assert "pain_score" not in state["observable"]
    restored = json.loads(json.dumps(state))
    replayed = ordinary.activity(restored, {}, "Examination", 30, **config)
    observed = ordinary.activity(state, live, "Examination", 30, **config)
    assert ordinary._regions(state) == ordinary._regions(restored)
    assert replayed["action_summaries"] == observed["action_summaries"]
    assert state["family_state"]["urine_ml"] == state["hidden"]["core_organ_models"]["renal"]["produced_ml"]
    assert any("mL of urine collected" in e["label"] for e in observed["action_summaries"])
    before_state = json.loads(json.dumps(state))
    with pytest.raises(CollectionRefused, match="RENAL_DIURETIC"):
        order({"actions": [{"type": "diuretic", "agent": "furosemide", "dose_mg": 20, "route": "IV"}]}, 5)
    assert ordinary._regions(state) == ordinary._regions(before_state)
    # A refusal intentionally halts the session. Exercise the independent
    # negative control from a separate restored checkpoint, not that session.
    thermal_state = json.loads(json.dumps(before_state))
    thermal_order = {"type": "antipyretic", "agent": "paracetamol", "dose_mg": 1000, "route": "IV"}
    with pytest.raises(CollectionRefused, match="THERMAL_MEDICATION"):
        ordinary.execute(thermal_state, {}, {"actions": [thermal_order]},
                         [{**thermal_order, "_order_id": "t6:0"}], **config)
    assert ordinary._regions(thermal_state) == ordinary._regions(before_state)


def test_organ_model_real_learner_surface_and_observation(monkeypatch, tmp_path):
    import json
    import pilot_acceptance
    import runtime_shadow_evidence as ev
    from test_gi_ordinary_development import setup
    from test_doses_by_solution_and_by_weight import start, submit
    from laboratory_route import ordinary
    if ev.core_lineage_verdict()["status"] != "CERTIFIED":
        pytest.skip("requires explicit A9 certification-preview test plugin")
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", ev.core_lineage_verdict)
    setup(monkeypatch)
    case = "gi_bleed_57m"
    initial = pilot_acceptance.Encounter(case).state
    monkeypatch.setenv(ordinary.ASSISTED_FLAG, json.dumps({case: {
        "delivered": {}, "withdrawals": {}, "organ_models": synthetic_organ_parameters(
            initial["observable"]["temperature_c"])}}))
    app = start(tmp_path, monkeypatch, case, "R2-05")
    submit(app, "My working model is hemorrhage causing shock. My priority is to measure urine output. "
                "Insert urinary catheter. I expect the collection to quantify urine production. "
                "Reassess urine output in 30 minutes.")
    state = app.session_state["state"]
    assert state.get(ordinary.MARK), [w.value for w in app.warning]
    records = state["hidden"]["core_organ_models"]
    assert state["observable"]["temperature_c"] == round(records["thermal"]["temperature_c"], 1)
    assert state["family_state"]["urine_ml"] == records["renal"]["produced_ml"]
    assert records["respiratory_work"]["work_input_j_min"] > 0
    evidence = app.session_state["management_trace"][-1]["common_core_development_v1"]
    assert evidence["surface"][-1]["fields"]["organ_models"] == records
    assert any("mL of urine collected" in e.get("label", "") for e in app.session_state["management_trace"][-1]["action_summaries"])
    # Temperature is a specimen of the exact modeled minute, not a
    # rereading of the arrival or a later surface. Test the real UI.
    temperature_before = state["observable"]["temperature_c"]
    submit(app, "Measure temperature. Reassess in 1 minute.")
    result = app.session_state["state"]["diagnostics"]["temperature"]
    assert result["temperature_c"] == temperature_before
