"""No assisted or congestion effect is manufactured from an unmodeled order."""
from copy import deepcopy

import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture  # noqa: F401 (explicit preview fixture)

from laboratory_route import support, SPECIMEN
from laboratory_route.collection import CollectionRefused
from test_gi_development_arterial_panel import strict


def test_actual_niv_receipt_is_represented_but_not_committed():
    encounter = strict("gi_bleed_57m")
    before = deepcopy(encounter.state)
    with pytest.raises(CollectionRefused, match="GI_CORE_SURFACE_VENTILATION_UNRESOLVED"):
        encounter.order("Start BiPAP 12/6 with FiO2 60%. Reassess in 5 minutes.")
    assert encounter.state == before
    evidence = encounter.halted_evidence
    assert evidence["support"] == "NIV"
    assert evidence["fio2_setting"] == .60
    assert evidence["set_ipap_cmh2o"] == 12 and evidence["set_epap_cmh2o"] == 6
    assert evidence["effective_alveolar_ventilation"] is None
    assert evidence["positive_pressure_hemodynamic_effect"] is None
    probe = evidence["fio2_core_probe"]
    assert probe["control"]["fio2"] == .21 and probe["oxygen_component_only"]["fio2"] == .60
    assert probe["oxygen_component_only"]["spo2"] > probe["control"]["spo2"]
    assert probe["imposed_ventilation_effect"] is None and probe["positive_pressure_effect"] is None


def test_actual_refused_overload_names_core_channels_and_unresolved_coupling():
    from test_gi_paths_independent_candidate import run_bound_source
    encounter, data = run_bound_source("gi_bleed_57m", "blood", strict=True)
    assert data["refusal"]["reason"] == "GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED"
    evidence = encounter.halted_evidence
    assert evidence["legacy_risk_witness"] > 0
    assert evidence["pump_reserve"] == 1
    assert evidence["lung_water"] == evidence["gas_exchange_impairment"] == 0
    assert not evidence["lung_water_to_gas_declared"]
    # The certified common overload mechanism can produce lung water and G
    # on its predeclared synthetic positive control. This does not change GI.
    from clinical_core.lung_water_reference import probe_r7_r8
    r8 = probe_r7_r8()["R8"]
    assert r8["pass"] and r8["L_end"] > 0 and r8["G_end"] > 0


def test_controlled_ventilation_dimensional_probe_has_no_default():
    # Synthetic input, no proposed patient treatment magnitude.
    inputs = dict(rate_per_min=10, delivered_tidal_volume_ml=600,
                  dead_space_ml=100, reference_alveolar_l_min=5,
                  reference_paco2_mm_hg=40)
    neutral = support.controlled_ventilation_candidate(**inputs)
    increased = support.controlled_ventilation_candidate(**{**inputs, "rate_per_min": 20})
    assert neutral["relative_ventilation"] == 1
    assert increased["relative_ventilation"] == 2
    assert increased["paco2_mm_hg"] == neutral["paco2_mm_hg"] / 2
    with pytest.raises(CollectionRefused, match="EXPLICIT_VALID_INPUTS"):
        support.controlled_ventilation_candidate(**{**inputs, "dead_space_ml": None})


@pytest.mark.parametrize("witness,expected", [
    ("REFERENCE", False), ("LOW_RESERVE", False), ("LOW_RESERVE_EARLY_KNEE", True)])
def test_congestion_is_a_core_consequence_of_delivered_volume_not_units(witness, expected, monkeypatch):
    from laboratory_route.encounter import DevelopmentEncounter
    from test_gi_development_source_control import VOLUME, CONSULT, LABS
    import family_engine
    def retired(*args, **kwargs):
        raise AssertionError("legacy overload rule was read")
    # The old evaluator cannot even be called by the new minute or surface.
    from laboratory_route import minute_hb, surface
    for m in (minute_hb, surface):
        monkeypatch.setattr(m, "transfusion_overload", retired)
    monkeypatch.setattr(family_engine, "transfusion_overload", retired)
    e = DevelopmentEncounter("gi_bleed_72f", bound_tone=True, core_source_control=True,
                             require_certified=True, core_hb_minute=True, core_gas_panel=True,
                             congestion_witness=witness)
    for order in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS,
                  *["Transfuse 4 units of packed red cells over 15 minutes. Reassess in 15 minutes."] * 2,
                  "Reassess in 15 minutes.", "Send an arterial blood gas. Reassess in 10 minutes."):
        assert e.order(order)["executed"]
    coords = e.state["family_state"]["common_core_congestion"]
    assert e.state["sim_time"] == 130
    assert (coords["lung_water"] > 0) == expected
    assert (coords["gas_exchange_impairment"] > 0) == expected
    assert (e.state["observable"]["spo2"] < 96) == expected
    assert not e.state["family_state"].get("transfusion_overload_units")
    assert coords["legacy_overload_authority"] is False
    assert coords["clinical_validation"] is False
    scenario = e.shadow.runner.replay_input().to_dict()["scenario"]
    course, _, _ = e.shadow.replay_primitive()(scenario)
    assert coords["lung_water"] == course.states[-1].L
    assert coords["gas_exchange_impairment"] == course.states[-1].G
    assert e.state["observable"]["spo2"] == course.derived()[-1].spo2
    sample = next(s for s in e.specimens.values() if s["diagnostic_type"] == "abg")
    minute = sample["collection"]["reading"][SPECIMEN]["minute"]
    assert sample["collection"]["panel"]["raw_values"]["sao2_percent"] == course.derived()[minute].spo2
    if expected:
        # No stale clear lung findings are allowed in this branch.
        assert e.order("Perform a bedside ultrasound. Reassess in 5 minutes.")["executed"]
        assert "not determined" in e.state["diagnostics"]["pocus"]["lungs"]
        assert e.order("Obtain a chest X-ray. Reassess in 15 minutes.")["executed"]
        assert "not determined" in e.state["diagnostics"]["chest_xray"]["report"]


def test_reference_knee_cannot_be_crossed_within_guard_of_bound_gi_profile():
    from clinical_core import derived as dv
    from laboratory_route.encounter import DevelopmentEncounter
    from dataclasses import replace
    import math
    e = DevelopmentEncounter("gi_bleed_57m", bound_tone=True, core_source_control=True,
                             require_certified=True, core_hb_minute=True, core_gas_panel=True,
                             congestion_witness="LOW_RESERVE")
    a, p = e.shadow.runner.anchors, e.shadow.runner.profile
    # Analytical inversion of the very same core curve, at P = 1.
    need = -p.preload_curve_scale_ml * math.log1p(-p.congestion_preload_knee) - dv.arrival_filling(a, p)
    assert need > 3000
    state = dv.arrival_state(a, p).evolve(V=3000)
    assert dv.congestion_rate(state, a, p) == 0
    from clinical_core.calibration import REGISTRY
    early = replace(p, congestion_preload_knee=REGISTRY["congestion_preload_knee"].lower)
    assert dv.congestion_rate(state, a, early) > 0

def test_ventilation_and_venous_return_are_independent_on_exact_core_state():
    from runtime_shadow_families import assisted_ventilation_projection
    e = strict("gi_bleed_57m")
    e.order("Reassess in 5 minutes.")
    scenario = e.shadow.runner.replay_input().to_dict()["scenario"]
    course, anchors, profile = e.shadow.replay_primitive()(scenario)
    core = course.states[-1]
    # Explicit synthetic measurement fixture, no patient/device defaults.
    values = dict(delivered_rate_per_min=10, delivered_tidal_ml=600, dead_space_ml=100,
                  reference_alveolar_l_min=5, reference_paco2_mm_hg=40,
                  systemic_filling_pressure_mmhg=10, right_atrial_pressure_mmhg=2,
                  venous_resistance_mmhg_per_l_min=2)
    def project(**changes):
        return assisted_ventilation_projection(core, anchors, profile, **{**values, **changes})
    base = project()
    plus_breaths = project(delivered_rate_per_min=20)
    plus_rap = project(right_atrial_pressure_mmhg=6)
    assert base["state_digest"] == core.digest()
    assert plus_breaths["paco2_mm_hg"] == base["paco2_mm_hg"] / 2
    assert plus_breaths["ph"] > base["ph"]
    assert plus_breaths["venous_return_reference_l_min"] == base["venous_return_reference_l_min"]
    assert plus_rap["venous_return_reference_l_min"] == base["venous_return_reference_l_min"] / 2
    assert plus_rap["paco2_mm_hg"] == base["paco2_mm_hg"]
    assert plus_rap["blood_volume_ml_eq"] == core.V
    assert plus_rap["systemic_map_effect"] is None
    with pytest.raises(ValueError, match="EXPLICIT_DELIVERED"):
        project(delivered_tidal_ml=None)


def test_previously_refused_source_course_reaches_real_horizon_without_overload_heuristic(monkeypatch):
    from test_gi_paths_independent_candidate import run_bound_source
    import family_engine
    from laboratory_route import minute_hb, surface, successor
    def retired(*args, **kwargs):
        raise AssertionError("legacy minute/surface/overload must not be invoked")
    for module in (family_engine, successor):
        monkeypatch.setattr(module, "_minute", retired)
        monkeypatch.setattr(module, "_surface", retired)
    for module in (family_engine, minute_hb, surface):
        monkeypatch.setattr(module, "transfusion_overload", retired)
    encounter, data = run_bound_source("gi_bleed_57m", "blood", strict=True, gas=True,
                                       congestion_witness="REFERENCE")
    assert data["refusal"] is None
    assert data["actual_horizon"] == encounter.encounter.minute == 240
    assert any(t["source_checks"] for t in data["turns"])
    assert encounter.state["family_state"]["common_core_congestion"]["legacy_overload_authority"] is False
    assert not encounter.state["family_state"].get("transfusion_overload_units")
