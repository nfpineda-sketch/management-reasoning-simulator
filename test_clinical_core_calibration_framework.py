"""Phase 2 shadow core, P2F: GI repository truth, candidate bands, the Level-2 registry, the frozen
qualitative rules, the deterministic sweep, Appendix A9 and the GI migration-gate dry run.

Nothing here approves a number, migrates GI or reads the family engine to accept a candidate.
"""
import contextlib
import hashlib
import inspect
import json
from dataclasses import replace

import pytest

import reader_succession as succession
from clinical_core import a9, calibration, gi_reference
from clinical_core.derived import DEFAULT_PROFILE, CoreProfile
from clinical_core.migration import (FACULTY, FACULTY_AUTHORING_DECISION_REQUIRED, FAMILY_DEFAULT, NOT_REQUIRED,
                                     gate_dry_run)
from clinical_core.shadow import GOLDEN

#: The calibration freeze by component, recorded when P2G-1 extended it to the family-engine path,
#: the materialized inputs and the harness files whole (docs/PHASE2_SHADOW_CORE.md §13.1; P2F's
#: c7b2f4bb... covered less), P2H-0 added the migration gate and its trusted registries (§14.6), and
#: P2H-1 added the authority registries as loaded, policies included (§15.6), and P2H-2 the policy
#: vocabulary and each approval's fallback (§16.6). P2I-2T (§23) replaced the GI module's two
#: independent drifts with the shared blood state: bands and harness_sources (the registry: one
#: whole-blood rate, no Hb rate, the provisional blood-state entries), migration_sources (the GI
#: family parameters), input_adapter_sources (one blood-loss rate, no Hb literals, the provisional
#: red-cell unit) and scenario_inputs (the materialized specs) changed; the rules did not. P2I-2U
#: (§24) replaced the Level-2 haemorrhage probe's two independent V / Hb drifts, which the faculty
#: retired, with one synthetic whole-blood flow through the shared blood state, and stated in the
#: registry that no blood-state constant is decided on its own (preload_curve_scale_ml only as
#: lambda / kappa), and marked the Hb of the probes that still write V outside the blood state: only
#: harness_sources (bands.py and calibration.py) changed; the rules, bands and every other component
#: did not. P2I-2V declared the faculty's authority policy for the GI bleed rate (the category only,
#: no rate): migration_sources (migration_authority.py) and authority_registries changed; nothing else.
#: P2I-2V-R moved the four Level-2 probes that wrote V directly out of the active harness, as
#: HISTORICAL_PROBES (bands.py): only harness_sources changed; the rules and bands did not. P2I-2W-8 labelled the
#: Level-1 checks that write V or Hb directly as SYNTHETIC_STATE_PERTURBATION (LEVEL1_DIRECT_WRITES) and renamed
#: check_hr's "bleed" run to "volume_loss": the rules component (check_hr's source) and harness_sources
#: (calibration.py) changed; no rule, probe size, assertion or band did. P2I-2X widened NOT_EVIDENCE_FOR to the
#: faculty's list (2026-10-28): only harness_sources (calibration.py) changed. P2I-2AC corrected the debt
#: semantics in the core (no repayment while a deficit lasts): harness_sources (calibration.py's delivery
#: probes) and gi_reference (the pre-arrival plausibility probe's recurrence) changed; no rule, band or
#: assertion did. P2I-2AD gave lactate production its own gain (debt_to_lactate_gain): only gi_reference
#: changed (the plausibility probe's production reads it); no rule, band or assertion did. P2I-2AF made the arrival HR
#: the one the arrival physiology predicts (no residual forces the authored HR; faculty decision), so HR1 and HR2
#: compare with the run's own arrival HR instead of the authored one, and HR2 asks an arrival with no sympathetic
#: share (HR at intrinsic: nothing to resolve) to end at it instead of below: the rules component (check_hr's source,
#: HR2's criterion text) and harness_sources (calibration.py) changed; no probe size, threshold or band did. P2I-2AG
#: (faculty) made HR1 / HR2 structural tests of the current predicted-arrival model and required an explicit intrinsic
#: rate in calibration: check_hr refuses an arrival without one (CALIBRATION_REQUIRES_EXPLICIT_INTRINSIC_HR) and checks
#: that an arrival with no sympathetic contribution predicts the declared intrinsic rate (HR2 (a)); the HR1, HR2 and
#: AC1 texts and arrival_sympathetic_drive's registry description were updated: the rules component and
#: harness_sources (calibration.py) changed; no probe size, threshold or band did. P2K-2 gave the anchors three candidate
#: inputs of the acid-base physiology (off by default), None at every canonical arrival: only scenario_inputs changed
#: (the anchors' dictionary holds the three None fields); without them it is the P2I-2AG digest
#: (SCENARIO_INPUTS_BEFORE_P2K2), and no rule, band, probe, threshold or input value changed. P2O-3 gave the anchors
#: one more candidate input (reversible_lung_water, read only by the L -> G coupling, off by default), 0 at every
#: canonical arrival: again only scenario_inputs changed, and without the four fields it is the P2I-2AG digest. P2S-2 gave
#: them one more (arrival_mechanics_efficiency, read only by the respiratory mechanics candidate, off by default), at its
#: structural reference 1 at every canonical arrival: again only scenario_inputs changed, and without the five fields it
#: is the P2I-2AG digest. P2T-1 gave them one more (arrival_respiratory_distress, read only by the two UNSET distress
#: readers), at 0 at every canonical arrival: again only scenario_inputs changed, and without the six fields it is the
#: P2I-2AG digest. P2W-1 gave them one more (arrival_vasodilatory_burden, read only by the common tone target's UNSET
#: reader), at 0 at every canonical arrival: again only scenario_inputs changed, and without the nine fields it is the
#: P2I-2AG digest.
FROZEN_COMPONENTS = {
    "rules": "af88ab18a117b24b79fb7654ac78d83404c93abc7c0c1e86ca1d6c4c156e0709",
    "bands": "99ca99f1b0d032056cfdabb90e1354683ef5ba093e896a0d5c10bc9c2ca192ca",
    "harness_sources": "995aefa0835d6ba233c75357c9acfaede22058306f6654ad865327a726a56bda",
    "migration_sources": "6033f4437627ed1f78c2c2ea03764986572639d94596982963a44f5964a2cb29",
    "authority_registries": "e305793eefead76fb733761f3305148e3df85aa9074445d94f051cb5709d2314",
    "gi_reference": "ee3114ce9eeeb426a7b843943819aa88095b6cb09674e4c895c93a6ad1de0867",
    "scenarios": "7380daec5536c8f9a23c857df2138c99a16d63eace51d62b295aa3f4ed100b58",
    "input_path_sources": "8bbff3d408efba2024917559156cfaa732c920b3bc7a45e0bac0e3e4838f65b9",
    "input_adapter_sources": "e83dca618fdaaa9239d861e1e1d6928dc703bfe33206a05cef44a5b0e9495bc5",
    # P2U-1: the materialized inputs gained the arrival central drive availability, 1 (its reference) in every GI
    # scenario; the test below pops it and checks the hash of the inputs before P2K-2 is unchanged.
    # P2V-1: and the arrival systemic stress, 0 (its reference) in every GI scenario; the same.
    # P2W-1: and the arrival vasodilatory burden, 0 (its reference) in every GI scenario; the same.
    "scenario_inputs": "8de2bd0a29a820dbb46493064ffdbb72542fb0e98175b7d886dcfa22049cb36d",
}
FROZEN_DIGEST = "c1eeb5538a4ea990cbcb4432b0c28e6cb8c351ffe08c96a6036f82d3b65a9b85"
#: FD-TARGET-01 (2026-11-20): the faculty lifted the reader freeze for ONE safety correction, so ``family_parser.py`` -- one of the ``INPUT_PATH_SOURCES`` -- changed once. EXACTLY ONE component of the freeze moves
#: with it (``input_path_sources``); the materialized ``scenario_inputs`` and every other component do not. The frozen values above stay the values of the reader of the Phase-2 closure, and they still recompute:
#: ``reader_succession.historical_reader_view()`` rebuilds that reader from the live file. The successor values are pinned here. (``scripts: regenerated with the reader pin``)
TARGET_SAFETY_INPUT_PATH_SOURCES = "e879d406b6d87575dd1ac8f85a874548ccd5bb5ac453bf9dea787919126e1236"
TARGET_SAFETY_FROZEN_DIGEST = "4bdf9ef3430278aec5eb3038ecb5d062c459a58227993959a7075bfd67be2bca"
#: FD-ORDER-01 to FD-ORDER-11 (2026-11-21): the SECOND successor. Again exactly one component moves (``input_path_sources``); the first successor's values above recompute under
#: ``reader_succession.target_safety_reader_view()``, and the closure's under ``historical_reader_view()``. (``scripts: regenerated with the reader pin``)
ORDER_SAFETY_INPUT_PATH_SOURCES = "abf609da252cd150c2031c0c1161bd25835e86d571e3d28caeca11d09be7ac98"
ORDER_SAFETY_FROZEN_DIGEST = "b40083f58eb9efbd05f9336da776d28af96b7ac1b6ba9d4a52dab92099af24af"
SCENARIO_INPUTS_BEFORE_P2K2 = "afb2051e7fa04f1765aaf920c82f51dc6675d19bcbcb425c2ee581d8fa60d347"
P2K2_INPUTS = ("intrinsic_respiratory_rate", "arrival_bicarbonate", "arrival_paco2")
P2O3_INPUTS = ("reversible_lung_water",)
P2S2_INPUTS = ("arrival_mechanics_efficiency",)
P2T1_INPUTS = ("arrival_respiratory_distress",)
P2U1_INPUTS = ("arrival_central_availability",)
P2V1_INPUTS = ("arrival_systemic_stress",)
P2W1_INPUTS = ("arrival_vasodilatory_burden",)


# P2F-2 / P2F-5 -- repository truth, candidate inference, faculty decision ---------------------

def test_every_inventoried_value_is_on_the_line_it_cites_and_in_the_bank():
    assert gi_reference.verify_inventory() == []
    for case in gi_reference.GI_CASES:
        items = {entry.item for entry in gi_reference.INVENTORY if entry.case == case}
        assert {"rhythm", "hr", "sbp", "dbp", "map", "spo2", "respiratory_rate", "mental_status", "crt_s", "hb_g_dl",
                "lactate_mmol_l", "glucose_mg_dl", "oxygen_support", "pocus_ivc", "active_bleeding",
                "prehospital_therapy", "medications", "temperature_c", "pain"} <= items


def test_the_inventory_says_what_the_cases_do_not_state():
    rows = {(entry.case, entry.item): entry for entry in gi_reference.INVENTORY}
    for case in gi_reference.GI_CASES:
        assert rows[(case, "prehospital_therapy")].value == "not stated"
        assert "not authored by the case" in rows[(case, "potassium")].value
        assert "not stated" in rows[(case, "medications")].note or "does not state" in rows[(case, "medications")].note


def test_truth_candidates_and_decisions_are_kept_apart():
    for case in gi_reference.GI_CASES:
        mapping = gi_reference.reference_mapping(case)
        truth_items = {row["item"] for row in mapping["repository_truth"]}
        assert not truth_items & set(mapping["candidate_inference"]), "no candidate is reported as truth"
        assert all(band["status"] == "CANDIDATE" for band in mapping["candidate_inference"].values())
        assert {"intrinsic_sinus_rate", "arrival_sympathetic_drive", "arrival_oxygen_debt", "arrival_lactate_excess",
                "metabolic_demand_baseline"} <= set(mapping["faculty_decision_required"])


def test_the_arrival_bands_are_independent_of_the_kinetics_and_of_any_history():
    from dataclasses import replace
    for case in gi_reference.GI_CASES:
        canonical = gi_reference.case_bands(case)
        other = gi_reference.case_bands(case, replace(DEFAULT_PROFILE, lactate_per_output_deficit=12.0,
                                                      debt_clearance_tau_min=30.0))
        for name in ("arrival_oxygen_debt", "arrival_lactate_excess", "arrival_delivery_ratio",
                     "intrinsic_sinus_rate", "metabolic_demand_baseline"):
            assert canonical[name] == other[name]
        excess = canonical["arrival_lactate_excess"]
        lactate = gi_reference.authored(case, "lactate_mmol_l")
        assert (excess.lower, excess.upper) == pytest.approx((lactate - 2.0, lactate - 0.8))


def test_reconstructed_histories_are_only_a_labelled_plausibility_probe(monkeypatch):
    histories = gi_reference.pre_arrival_plausibility_probe(3.4, DEFAULT_PROFILE)
    assert all(item.status == "SYNTHETIC_PLAUSIBILITY_PROBE" for item in histories)
    candidate = calibration.GICandidate({"debt_clearance_tau_min": 60.0, "lactate_per_output_deficit": 2.0,
                                         "lactate_clearance_tau_min": 60.0})
    expected = calibration.gi_physiology(candidate)
    assert expected["valid"], "the canonical kinetics are not rejected because no history reproduces the lactate"

    def unavailable(*args, **kwargs):
        raise AssertionError("acceptance must not read the plausibility probe")

    monkeypatch.setattr(gi_reference, "pre_arrival_plausibility_probe", unavailable)
    assert calibration.gi_physiology(candidate) == expected


def test_the_lactate_gain_band_is_not_inferred_from_the_arrival_lactate():
    entry = calibration.REGISTRY["lactate_per_output_deficit"]
    assert entry.lower == 2.0, "the family engine's 2 stays inside the band"
    assert "not inferred from fitting" in entry.rationale
    assert not any("AR2" in item.constraints for item in calibration.REGISTRY.values())


def test_arrival_is_not_required_to_be_in_steady_state():
    candidate = calibration.GICandidate({"debt_clearance_tau_min": 60.0, "lactate_per_output_deficit": 6.0,
                                         "lactate_clearance_tau_min": 120.0}, debt="upper", delivery="lower")
    diagnostics = calibration.gi_diagnostics(candidate)
    assert all(row["steady_state_required"] is False and abs(row["arrival_dD_per_min"]) > 1e-6
               for row in diagnostics.values())
    assert calibration.gi_physiology(candidate)["valid"], "a dynamically evolving arrival is accepted"


# P2F-6 -- oxygen delivery ---------------------------------------------------------------------

def test_delivery_is_dimensionless_relative_and_each_factor_lowers_it():
    assert "dimensionless relative delivery" in calibration.DELIVERY_MODEL
    assert "not an indexed physical DO2" in calibration.DELIVERY_MODEL
    rows = {row["probe"]: row for row in calibration.delivery_probes()}
    for single in ("isolated low output", "isolated anaemia", "isolated hypoxaemia"):
        assert rows[single]["delivery"] < 1.0
    assert rows["low output + anaemia"]["delivery"] == pytest.approx(0.6 * 0.6)
    assert rows["all three"]["delivery"] == pytest.approx(0.6 * 0.6 * 0.85)
    assert rows["all three"]["delivery"] < rows["low output + anaemia"]["delivery"] < rows["isolated anaemia"][
        "delivery"]
    for row in rows.values():
        assert row["deficit_at_demand_1_2"] > row["deficit_at_demand_1"], "higher demand, higher deficit"


def test_hypoxaemia_in_a_run_comes_only_from_fio2_and_lowers_delivery():
    probe = calibration.hypoxaemia_trajectory_probe()
    assert probe["spo2"][1] < probe["spo2"][0] and probe["delivery"][1] < 1.0 and probe["D_at_60"] > 0


# P2F-7 -- registry ----------------------------------------------------------------------------

REQUIRED = {"debt_clearance_tau_min", "debt_per_delivery_deficit", "lactate_per_output_deficit",
            "lactate_clearance_tau_min", "arrival_oxygen_debt", "arrival_lactate_excess", "rr_per_lactate",
            "rr_metabolic_max", "rr_ventilatory_floor", "rr_max", "sympathetic_per_pressure_deficit",
            "sympathetic_per_debt", "sympathetic_per_hypoxaemia_point", "sympathetic_per_hypoglycaemia_mg_dl",
            "sympathetic_decay_tau_min", "intrinsic_sinus_rate", "arrival_sympathetic_drive",
            "preload_curve_scale_ml", "preload_fraction", "pump_preload_coupling", "afterload_sensitivity",
            "pump_reserve", "congestion_preload_knee", "congestion_per_excess_preload",
            "lung_water_clearance_tau_min", "collapse_output_threshold", "collapse_burden_per_minute",
            "collapse_burden_limit", "collapse_repayment_tau_min", "collapse_terminal_rhythm",
            "low_output_pressure_knee", "sbp_per_pressure_deficit", "dbp_per_pressure_deficit",
            "metabolic_demand_baseline", "sepsis_demand_multiplier"}


def test_the_registry_holds_every_required_parameter_with_its_fields():
    assert REQUIRED <= set(calibration.REGISTRY)
    for entry in calibration.REGISTRY.values():
        assert entry.status in calibration.STATUSES and entry.rationale and entry.units


def test_nothing_in_the_registry_is_faculty_approved():
    statuses = {entry.status for entry in calibration.REGISTRY.values()}
    assert calibration.FACULTY_APPROVED not in statuses
    assert {name for name, entry in calibration.REGISTRY.items() if entry.status == calibration.SYNTHETIC_ONLY} == {
        "collapse_rule_test_values", "vasodilation_with_demand_probe_factor"}
    assert all(entry.status == calibration.DEFAULT_UNMAPPED for name, entry in calibration.REGISTRY.items()
               if name.endswith("_demand_multiplier"))


def test_every_profile_band_contains_the_canonical_value_or_says_it_is_off():
    for entry in calibration.REGISTRY.values():
        if entry.target == "profile" and entry.lower is not None and entry.canonical is not None:
            assert entry.lower <= entry.canonical <= entry.upper, entry.name


# P2F-8 / P2F-9 -- frozen rules, sweep, no legacy optimization ---------------------------------

#: FD-A4-05: lo que la Enmienda 4 movió del congelamiento, fijado como todo lo demás. Medido, no supuesto: el único
#: cambio es que los inputs de los dos escenarios REPORTAN el ancla opcional nueva, con valor None en ambos.
#: El campo que la Enmienda 4 añadió a las anclas, neutro (None) en los dos escenarios.
AMENDMENT_4_INPUTS = ("chronotropic_reserve_bpm",)
AMENDMENT_4_SCENARIO_INPUTS = "b1d386c39dd9eefcaafb1a9a2d047de20c460204bd480e828e509ebae16caaab"
AMENDMENT_4_FROZEN_DIGEST = "6df376926f504d92d58ff0109083d5cdca0275dd727fcd978336178426b44c52"


@contextlib.contextmanager
def amendment_4_anchors_as_before():
    """Las anclas como las tenía todo árbol anterior a la Enmienda 4: sin el campo que la etapa añadió."""
    from clinical_core import tone_domain as x1
    import test_core_stage as core_stage
    patcher = x1._Patcher()
    try:
        core_stage.anchor_fields_as_before(patcher)   # TD-185: la etapa que AÑADIÓ el ancla, resuelta por el linaje
        yield
    finally:
        patcher.restore()


def test_the_rules_are_frozen():
    # FD-A4-05 (declared adaptation): the three HISTORICAL statements below are recomputed on the tree as it was --
    # the reader of their own time AND the anchors without the stage's optional field, which is what every earlier
    # tree's view does (``amendment_4._hide_the_anchor_field``). Without that, the closure's own freeze would read as
    # changed by a field that did not exist when it was sealed, which is the opposite of what this test protects.
    # the freeze of the Phase-2 closure, recomputed under the reader of its own time (reader_succession): it did not move
    with amendment_4_anchors_as_before(), succession.historical_reader_view():
        assert calibration.digest_components() == FROZEN_COMPONENTS, (
            "a component of the calibration freeze changed: record which and why, then update the digest")
        assert calibration.frozen_digest() == FROZEN_DIGEST
    # the freeze under the reader of the FIRST successor (FD-TARGET-01): one component moved, nothing else
    with amendment_4_anchors_as_before(), succession.target_safety_reader_view():
        first = calibration.digest_components()
        assert {name: value for name, value in first.items() if name != "input_path_sources"} == {name: value for name, value in FROZEN_COMPONENTS.items() if name != "input_path_sources"}
        assert first["input_path_sources"] == TARGET_SAFETY_INPUT_PATH_SOURCES != FROZEN_COMPONENTS["input_path_sources"]
        assert calibration.frozen_digest() == TARGET_SAFETY_FROZEN_DIGEST != FROZEN_DIGEST
    # the live freeze after the reader's SECOND successor (FD-ORDER-01 to 11): again one component moved, nothing else
    assert ORDER_SAFETY_INPUT_PATH_SOURCES != TARGET_SAFETY_INPUT_PATH_SOURCES != FROZEN_COMPONENTS["input_path_sources"]
    assert ORDER_SAFETY_FROZEN_DIGEST != TARGET_SAFETY_FROZEN_DIGEST != FROZEN_DIGEST
    # FD-A4-05 (declared adaptation): under PHASE2_AMENDMENT_4 a SECOND component moves, and exactly one more. The
    # stage added the optional anchor ``chronotropic_reserve_bpm``, so every scenario's arrival anchors now REPORT
    # that field -- measured: it is the only difference, its value is None in both cases, and no other field and no
    # other component changed (``amendment_4._hide_the_anchor_field`` gives the inputs as every earlier tree had them
    # and they are identical bar that one key). The freeze is not loosened: it is restated with what moved and why,
    # which is exactly what the message of this assertion asks for.
    live = calibration.digest_components()
    unchanged = [name for name in FROZEN_COMPONENTS if name not in ("input_path_sources", "scenario_inputs")]
    assert {name: live[name] for name in unchanged} == {name: FROZEN_COMPONENTS[name] for name in unchanged}
    assert live["input_path_sources"] == ORDER_SAFETY_INPUT_PATH_SOURCES
    assert live["scenario_inputs"] == AMENDMENT_4_SCENARIO_INPUTS != FROZEN_COMPONENTS["scenario_inputs"]
    assert calibration.frozen_digest() == AMENDMENT_4_FROZEN_DIGEST != ORDER_SAFETY_FROZEN_DIGEST
    with amendment_4_anchors_as_before():
        before = calibration.digest_components()
        assert before["scenario_inputs"] == FROZEN_COMPONENTS["scenario_inputs"], \
            "sin el ancla de la etapa, los inputs son los congelados: lo único que se movió es ese campo"
        assert calibration.frozen_digest() == ORDER_SAFETY_FROZEN_DIGEST
    inputs = calibration.scenario_inputs()
    for case in inputs:
        assert all(inputs[case]["arrival_anchors"].pop(name) is None for name in P2K2_INPUTS)
        assert all(inputs[case]["arrival_anchors"].pop(name) == 0.0 for name in P2O3_INPUTS)
        assert all(inputs[case]["arrival_anchors"].pop(name) == 1.0 for name in P2S2_INPUTS)
        assert all(inputs[case]["arrival_anchors"].pop(name) == 0.0 for name in P2T1_INPUTS)
        assert all(inputs[case]["arrival_anchors"].pop(name) == 1.0 for name in P2U1_INPUTS)
        assert all(inputs[case]["arrival_anchors"].pop(name) == 0.0 for name in P2V1_INPUTS)
        assert all(inputs[case]["arrival_anchors"].pop(name) == 0.0 for name in P2W1_INPUTS)
        # FD-A4-05 (declared adaptation): PHASE2_AMENDMENT_4 added a TENTH neutral field, the optional chronotropic
        # reserve, None in every scenario. Quitado, los inputs vuelven a ser los de antes de P2K-2, bit a bit: eso es
        # lo que esta aserción protege, y es lo que sigue siendo cierto con un campo más.
        assert all(inputs[case]["arrival_anchors"].pop(name) is None for name in AMENDMENT_4_INPUTS)
    assert hashlib.sha256(json.dumps(inputs, sort_keys=True, default=repr).encode("utf-8")).hexdigest() == \
        SCENARIO_INPUTS_BEFORE_P2K2, ("P2K-2, P2O-3, P2S-2, P2T-1, P2U-1, P2V-1, P2W-1 and PHASE2_AMENDMENT_4 added "
                                      "only ten neutral anchor fields to the scenario inputs")
    covered = {part for name in calibration.CHECKS for part in name.replace("-", "/").split("/")}
    assert {"DL1", "DL2", "DL3", "DL4", "RR1", "HR1", "PL1", "PL4", "PR1", "CO1", "DM1"} <= covered | {"HR1"}
    assert set(calibration.FROZEN_RULES) >= {"DL1", "DL2", "DL3", "DL4", "RR1", "HR1", "HR2", "HR3", "HR4", "PL1",
                                             "PL2", "PL3", "PL4", "PR1", "PR2", "PR3", "CO1", "CO2", "DM1", "AC1",
                                             "AC2"}
    assert "reverted" in calibration.FROZEN_RULES["CO1"].rationale


def test_the_hr_rules_read_the_candidates_full_declared_arrival():
    # Review finding: HR1-HR4 used to run on an arrival that declared only the intrinsic rate. Under the
    # P2F semantics a 72f arrival debt of 60 with a 30-min repayment failed HR1 (decision_pack.p2f_rejection
    # keeps that written outcome). Since P2I-2AC the debt is not repaid while a deficit lasts, so that
    # rejection no longer occurs live; what stays protected is that every HR run starts from the candidate's
    # full declared arrival (its debt, drive and intrinsic rate), not a midpoint or partial one.
    profile = {"debt_clearance_tau_min": 30.0}
    candidate = calibration.GICandidate(profile, debt="upper")
    arrivals = {case: gi_reference.candidate_anchors(case, calibration.case_values(case, candidate))
                for case in gi_reference.GI_CASES}
    seen = []
    original = calibration.run

    def spy(anchors, *args, **kwargs):
        seen.append(anchors)
        return original(anchors, *args, **kwargs)

    calibration.run = spy
    try:
        calibration.check_hr(replace(DEFAULT_PROFILE, **profile), arrivals=arrivals)
        hr_runs, seen[:] = list(seen), []
        calibration.gi_physiology(candidate)
    finally:
        calibration.run = original
    assert hr_runs and all(any(a == arrival for arrival in arrivals.values()) for a in hr_runs)
    assert {a.case_id for a in hr_runs} == set(gi_reference.GI_CASES)
    assert all(arrival in seen for arrival in arrivals.values())
    # The full arrival changes the 72f HR course relative to the midpoint arrival: the input is read, not ignored.
    midpoint = calibration._midpoint_arrivals()["gi_bleed_72f"]
    assert midpoint.arrival_oxygen_debt != 60.0
    loss = (calibration.Drift("loss", "V", 0, 30, -8.0),)
    rates = [[item.pulse_rate_bpm for item in calibration.run(arrival, loss, 30, replace(DEFAULT_PROFILE, **profile))
              .derived()] for arrival in (arrivals["gi_bleed_72f"], midpoint)]
    assert rates[0] != rates[1]
    assert "HR1-HR4" not in calibration.gi_physiology(calibration.GICandidate(profile))["failed"]


def test_dm1_runs_through_the_integrator_and_reads_the_profile():
    # Review finding: DM1 used to test only the arithmetic of max(0, .), whatever the profile.
    source = inspect.getsource(calibration.check_demand)
    assert "run(" in source and "Demand(" in source
    calibration.check_demand(DEFAULT_PROFILE)
    trajectories = []
    original = calibration.run

    def spy(*args, **kwargs):
        trajectories.append(args[3] if len(args) > 3 else kwargs.get("profile"))
        return original(*args, **kwargs)

    calibration.run = spy
    try:
        calibration.check_demand(replace(DEFAULT_PROFILE, debt_clearance_tau_min=30.0))
    finally:
        calibration.run = original
    assert trajectories and all(item.debt_clearance_tau_min == 30.0 for item in trajectories)


def test_the_rules_say_which_ones_construction_already_guarantees():
    guaranteed = {name for name, rule in calibration.FROZEN_RULES.items() if rule.guaranteed}
    assert {"DL1", "DL2", "DL4", "HR3", "HR4", "PR1", "PR2", "DM1", "CO1", "AC1"} <= guaranteed
    assert not {"HR1", "HR2", "PL2", "PL3", "PR3"} & guaranteed


def test_the_canonical_profile_passes_every_frozen_rule():
    assert calibration.physiology({}) == {"valid": True, "failed": {}, "passed": list(calibration.CHECKS)}


def test_a_rejected_candidate_says_why():
    rows = calibration.group_sweep("preload", quick=True)["rows"]
    rejected = [row for row in rows if not row["valid"]]
    assert all(row["failed"] and all(reason for reason in row["failed"].values()) for row in rejected)


def test_acceptance_reads_only_the_physiology():
    results = [{"key": "a", "physiology": {"valid": True}, "legacy_difference": {"x": {"hr": {"mismatched": 99}}},
                "diagnostics": {}},
               {"key": "b", "physiology": {"valid": False}, "legacy_difference": {}, "diagnostics": {}}]
    accepted = calibration.acceptable(results)
    results[0]["legacy_difference"] = {}
    results[1]["legacy_difference"] = {"x": {"hr": {"mismatched": 0}}}
    assert calibration.acceptable(results) == accepted == ["a"]


def test_a_quick_gi_sweep_never_changes_the_canonical_defaults_or_the_golden():
    before = hashlib.sha256(GOLDEN.read_bytes()).hexdigest()
    sweep = calibration.gi_sweep(quick=True, scenarios=("untreated_60", "definitive_management"))
    assert sweep["evaluated"] == 8 and set(sweep) >= {"accepted", "rejected", "rejection_reasons"}
    assert not any(key in json.dumps(sweep["results"][0]) for key in ("best", "selected", "rank"))
    assert hashlib.sha256(GOLDEN.read_bytes()).hexdigest() == before
    assert DEFAULT_PROFILE == CoreProfile()
    assert dict(gi_reference.canonical_anchors("gi_bleed_57m").declared) == {}
    for result in sweep["results"]:
        assert set(result) == {"key", "candidate", "physiology", "trajectories", "legacy_difference", "diagnostics"}


# P2F-10 -- Appendix A9 ------------------------------------------------------------------------

def test_every_compared_variable_has_a_type_and_no_tolerance():
    assert set(a9.RESIDENT_VISIBLE) == {"sbp", "dbp", "map", "hr", "respiratory_rate", "spo2", "crt_s",
                                        "consciousness_level", "lactate", "hb", "event_timing", "pulse_arrest_state"}
    assert set(a9.INTERNAL) == {"V", "D", "L", "effective_output", "oxygen_demand", "sympathetic_drive",
                                "collapse_burden"}
    assert all(row["tolerance"] == "TBD" for row in a9.table())
    assert {row.comparison for row in a9.A9.values()} <= set(a9.COMPARISON_TYPES)
    with pytest.raises(ValueError):
        a9.Comparison("x", True, a9.BOUNDED_ABSOLUTE, (), "", tolerance=1.0)


# P2F-11 -- GI migration-gate dry run ----------------------------------------------------------

@pytest.mark.parametrize("case", gi_reference.GI_CASES)
def test_the_gi_dry_run_classifies_every_parameter_and_never_migrates(case):
    result = gate_dry_run(case)
    assert result["passes_gate"] is False
    categories = {name: row["category"] for name, row in result["parameters"].items()}
    for name in ("intrinsic_sinus_rate", "arrival_oxygen_debt", "arrival_lactate_excess", "arrival_delivery_ratio",
                 "metabolic_demand_baseline", "preload_fraction"):
        assert categories[name] == FACULTY
    for name in ("pump_reserve", "blood_loss_ml_per_min", "fraction_with_ppi"):
        assert categories[name] == FAMILY_DEFAULT
    # P2H-1: whether 0 needs a complete medication reconciliation or a family default is faculty's choice.
    assert categories["beta_blockade"] == FACULTY_AUTHORING_DECISION_REQUIRED
    reason = result["parameters"]["beta_blockade"]["path"]
    assert "absence of mention is not evidence of 0" in reason and "Undecided" in reason
    assert result["not_required"]["reference_preload_fraction"]["category"] == NOT_REQUIRED
    # P2I-2T: one whole-blood rate; the separate Hb rate is gone, so 11 blockers instead of 12.
    assert len(result["blockers"]) == 11 and set(result["blockers"]) == set(result["parameters"])
    assert "hr" in result["anchors_from_case_truth"] and result["anchors_from_bank_defaults"] == ["k", "rhythm", "fio2"]
    assert not {"rhythm", "fio2"} & set(result["anchors_from_case_truth"])
