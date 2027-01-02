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
