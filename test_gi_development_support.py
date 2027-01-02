"""No assisted or congestion effect is manufactured from an unmodeled order."""
from copy import deepcopy

import pytest

from laboratory_route import support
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
