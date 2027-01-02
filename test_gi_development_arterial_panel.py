"""An arterial specimen comes from the very replay that drives this encounter."""
import math
from copy import deepcopy

import pytest

import family_engine
from laboratory_route import AVAILABILITY, KNOWN, SPECIMEN
from laboratory_route.collection import CollectionRefused
from laboratory_route.encounter import DevelopmentEncounter


def strict(case):
    return DevelopmentEncounter(case, bound_tone=True, core_source_control=True,
                                require_certified=True, core_hb_minute=True, core_gas_panel=True)


@pytest.mark.parametrize("case", ["gi_bleed_57m", "gi_bleed_72f"])
def test_panel_is_sampled_from_actual_course_and_not_legacy(case, monkeypatch):
    original = family_engine._diagnostic

    def refuse_legacy_gas(state, diagnostic, duration):
        assert diagnostic not in {"abg", "vbg"}
        return original(state, diagnostic, duration)

    monkeypatch.setattr(family_engine, "_diagnostic", refuse_legacy_gas)
    e = strict(case)
    first = e.order("Send an arterial blood gas. Reassess in 1 minute.")
    assert first["executed"]
    specimen = next(iter(e.specimens.values()))
    assert specimen["released_at_min"] is None
    assert "abg" not in e.state["diagnostics"]
    e.order("Transfuse 2 units of packed red cells. Reassess in 20 minutes.")
    e.order("Send an arterial blood gas. Reassess in 10 minutes.")
    assert len(e.specimens) == 2
    captured = e.shadow.runner.replay_input().to_dict()["scenario"]
    course, _, _ = e.shadow.replay_primitive()(captured)
    from runtime_shadow_families import arterial_gas_minute
    for sample in e.specimens.values():
        collection = sample["collection"]
        reading = collection["reading"]
        minute = reading[SPECIMEN]["minute"]
        assert sample["released_at_min"] == reading[AVAILABILITY]["minute"]
        assert reading[KNOWN]["minute"] is None
        assert collection["state_digest"] == course.states[minute].digest()
        raw = collection["panel"]["raw_values"]
        expected = arterial_gas_minute(course.states[minute], e.shadow.runner.anchors,
                                        e.shadow.runner.profile, course.derived()[minute].to_dict()["spo2"])
        assert raw == expected
        assert sample["sample_result"]["ph"] == round(raw["ph"], 2)
        assert raw["ph"] == pytest.approx(6.1 + math.log10(raw["bicarbonate_mmol_l"] /
                                                           (.03 * raw["paco2_mm_hg"])))
        assert raw["pf_ratio"] == pytest.approx(raw["pao2_mm_hg"] / (raw["fio2_percent"] / 100))
    assert list(e.specimens.values())[0]["sample_result"] == specimen["sample_result"]
    assert "acid_base/" in e.shadow.runner.adapter.version


def test_venous_refusal_is_atomic():
    e = strict("gi_bleed_57m")
    before = deepcopy(e.state)
    with pytest.raises(CollectionRefused, match="GI_VENOUS_GAS_NOT_MODELED"):
        e.order("Send a venous blood gas. Reassess in 5 minutes.")
    assert e.state == before and not e.specimens


def test_no_finite_pao2_invented_on_saturation_plateau():
    e = strict("gi_bleed_57m")
    course, _, _ = e.shadow.replay_primitive()(e.shadow.runner.replay_input().to_dict()["scenario"])
    from runtime_shadow_families import arterial_gas_minute
    raw = arterial_gas_minute(course.states[0], e.shadow.runner.anchors, e.shadow.runner.profile, 100)
    assert raw["pao2_mm_hg"] is None and raw["pf_ratio"] is None
