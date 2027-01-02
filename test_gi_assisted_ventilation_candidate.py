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
