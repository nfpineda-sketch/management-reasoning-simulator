"""An arterial specimen comes from the very replay that drives this encounter."""
import math
from copy import deepcopy

import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture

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


@pytest.mark.parametrize("case", ["gi_bleed_57m", "gi_bleed_72f"])
def test_venous_witness_uses_actual_flow_and_authored_pair_and_freezes_result(case, monkeypatch):
    original = family_engine._diagnostic
    def legacy(state, diagnostic, duration):
        assert diagnostic != "vbg", "venous panel must not call legacy"
        return original(state, diagnostic, duration)
    monkeypatch.setattr(family_engine, "_diagnostic", legacy)
    e = DevelopmentEncounter(case, bound_tone=True, core_source_control=True,
                             require_certified=True, core_hb_minute=True, core_gas_panel=True,
                             venous_witness="AUTHORED_PAIR_LINEAR")
    e.order("Send a venous blood gas. Reassess in 1 minute.")
    first = deepcopy(next(iter(e.specimens.values())))
    assert first["released_at_min"] is None and "vbg" not in e.state["diagnostics"]
    e.order("Reassess in 30 minutes.")
    e.order("Send a venous blood gas. Reassess in 10 minutes.")
    e.order("Transfuse 2 units of packed red cells. Reassess in 30 minutes.")
    e.order("Send a venous blood gas. Reassess in 10 minutes.")
    course, _, _ = e.shadow.replay_primitive()(e.shadow.runner.replay_input().to_dict()["scenario"])
    from runtime_shadow_families import venous_gas_minute
    pair = {k: e.state["encounter_spec"]["clinical_case"]["investigations"][k]["result"] for k in ("abg", "vbg")}
    for sample in e.specimens.values():
        audit = sample["collection"]
        reading = audit["reading"]
        minute = reading[SPECIMEN]["minute"]
        assert sample["released_at_min"] == reading[AVAILABILITY]["minute"]
        assert reading[KNOWN]["minute"] is None
        assert reading["field"] == "pco2_mm_hg" and reading["engine"] == "common_core_derived_venous_witness"
        assert not reading["is_the_patients_value"]
        assert audit["state_digest"] == course.states[minute].digest()
        expect = venous_gas_minute(course.states[minute], e.shadow.runner.anchors,
                                  e.shadow.runner.profile, course.derived()[minute].to_dict(), pair)
        assert expect["values"] == audit["panel"]["raw_values"]
        assert expect["transport"] == audit["panel"]["transport"]
        raw = expect["values"]
        assert raw["ph"] == pytest.approx(6.1 + math.log10(raw["bicarbonate_mmol_l"] / (.03 * raw["pco2_mm_hg"])))
        assert sample["sample_result"]["base_excess_mmol_l"] is None
        assert "pao2_mm_hg" not in sample["sample_result"]
        assert expect["transport"]["site"] == "AUTHORED_VENOUS_SITE_UNSPECIFIED"
    items = list(e.specimens.values())
    assert items[0]["sample_result"] == first["sample_result"]
    assert items[0]["sample_result"]["pco2_mm_hg"] == pair["vbg"]["pco2_mm_hg"]
    transport = [s["collection"]["panel"]["transport"] for s in items]
    assert transport[1]["relative_flow"] < transport[0]["relative_flow"]
    assert transport[1]["gradient_multiplier"] > transport[0]["gradient_multiplier"]
    assert transport[2]["gradient_multiplier"] < transport[1]["gradient_multiplier"]


def test_venous_witness_rejects_missing_pair_and_zero_flow():
    from runtime_shadow_families import venous_gas_minute
    e = strict("gi_bleed_57m")
    course, _, _ = e.shadow.replay_primitive()(e.shadow.runner.replay_input().to_dict()["scenario"])
    core = course.states[0]
    derived = course.derived()[0].to_dict()
    pair = {k: e.state["encounter_spec"]["clinical_case"]["investigations"][k]["result"] for k in ("abg", "vbg")}
    with pytest.raises(ValueError, match="PERFUSION"):
        venous_gas_minute(core, e.shadow.runner.anchors, e.shadow.runner.profile, {**derived, "output_rel": 0}, pair)
    with pytest.raises(ValueError, match="AUTHORED_PAIR"):
        venous_gas_minute(core, e.shadow.runner.anchors, e.shadow.runner.profile, derived, {**pair, "vbg": {}})


def test_rhythm_is_read_from_core_and_conflicting_legacy_override_refused():
    from laboratory_route import surface
    e = strict("gi_bleed_57m")
    e.order("Reassess in 5 minutes.")
    course, _, _ = e.shadow.replay_primitive()(e.shadow.runner.replay_input().to_dict()["scenario"])
    actual = course.derived()[-1].to_dict()
    read = surface.core_readings(actual)
    assert actual["rhythm"] == "sinus"
    assert e.state["observable"]["rhythm"] == read["rhythm"]
    with pytest.raises(CollectionRefused, match="RHYTHM_UNSUPPORTED"):
        surface.core_readings({**actual, "rhythm": "af"})
    state = deepcopy(e.state)
    state["family_state"]["surface_rhythm"] = "Atrial fibrillation"
    read["glucose_mg_dl"] = state["observable"]["glucose_mg_dl"]
    with pytest.raises(CollectionRefused, match="LEGACY_RHYTHM_CONFLICT"):
        surface.surface(state, read)


@pytest.mark.parametrize("case", ["gi_bleed_57m", "gi_bleed_72f"])
def test_hidden_delivery_comes_from_same_core_course_not_refill_proxy(case):
    e = strict(case)
    e.order("Reassess in 10 minutes.")
    e.order("Transfuse 2 units of packed red cells. Reassess in 20 minutes.")
    course, _, _ = e.shadow.replay_primitive()(e.shadow.runner.replay_input().to_dict()["scenario"])
    expected = course.derived()[-1].to_dict()
    hidden = e.state["hidden"]
    assert "oxygen_delivery" not in hidden
    assert hidden["core_oxygen_delivery_relative_to_arrival"] == expected["delivery_rel"]
    assert hidden["core_output_relative_to_arrival"] == expected["output_rel"]
    assert "pulmonary_congestion" not in hidden
    assert hidden["core_lung_water_coordinate"] == course.states[-1].L
    assert hidden["core_gas_exchange_impairment"] == course.states[-1].G
    # A genuine contrast: the old CRT/Hb proxy is not the same coordinate.
    o, f = e.state["observable"], e.state["family_state"]
    old = min(1.2, max(.02, (1 - (o["crt"] - 2) / 8) * o["spo2"] / 100 * f["hemoglobin"] / 12))
    assert old != expected["delivery_rel"]
