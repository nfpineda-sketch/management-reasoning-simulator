"""P3-565: what the JOINT arrival-state sweep measures, and that solving it jointly chooses nothing.

WHAT THIS PROTECTS.

* D0, D1 and D2 are ONE problem: a single arrival state judged against everything the case authors, not three fits.
* The faculty condition of FD-E4-23 holds in the result: the LACTATE DOES NOT DETERMINE THE DEBT. Across the
  candidates that meet every criterion, the arrival lactate excess is free over its whole band while the debt is
  pinned -- by the arrival rate and by the direction of the response, not by the lactate.
* The legacy engine is not read, let alone fitted (FD-E4-24, FD-E4-28).
* The criteria are a tolerance the repository declares, four orderings and one published bound. No invented tolerance.
* The sweep chooses nothing and is on no screen.
"""
import ast
from pathlib import Path

import pytest

import test_gi_arrival_joint_solve as js
import test_gi_arrival_severity_survey as survey

ROOT = Path(__file__).resolve().parent
SWEEPS = {case_id: js.sweep(case_id) for case_id in js.CASES}
REGIONS = {case_id: js.region(case_id, rows) for case_id, rows in SWEEPS.items()}


# -- A: the shape of the problem --------------------------------------------------------------------------------
def test_a1_at_arrival_only_the_heart_rate_is_composed_so_a_minute_zero_sweep_would_be_degenerate():
    """Measured, because it is why this sweep scores the RESPONSE and not the arrival reading."""
    cc, _, gi_reference, _ = survey._core()
    for case_id in js.CASES:
        certified = cc.run(gi_reference.canonical_anchors(case_id), (), 0).derived()[0]
        # a vector far from the one that reproduces the authored rate, so the point is visible
        candidate = cc.run(js.anchors_for(case_id, {"arrival_oxygen_debt": 0.0, "intrinsic_sinus_rate": 60.0,
                                                    "arrival_lactate_excess": "midpoint", "arrival_delivery_ratio": "lower"}), (), 0).derived()[0]
        # anchored at minute 0 whatever the arrival state says
        for key in ("respiratory_rate", "lactate", "crt_s", "sbp"):
            assert getattr(certified, key) == pytest.approx(getattr(candidate, key), abs=1e-6), key
        assert certified.output_rel == candidate.output_rel == 1.0
        # and the heart rate is the one that moves
        assert abs(certified.monitor_rate_bpm - candidate.monitor_rate_bpm) > 40.0, "the rate is the one that can deviate"


def test_a2_the_axes_and_the_criteria_each_name_where_they_come_from():
    assert len(js.vectors()) == 6 * 3 * 3 * 3 == 162
    for name, axis in js.AXES.items():
        assert axis["source"] and isinstance(axis["source"], str), name
    kinds = {item["kind"] for item in js.criteria()}
    assert kinds == {"TOLERANCE_THE_REPOSITORY_DECLARES", "ORDERING", "PUBLISHED_BOUND"}
    assert sum(1 for item in js.criteria() if item["kind"] == "ORDERING") == 3
    # the one tolerance is the repository's own arrival rule, not ours
    rule = next(item for item in js.criteria() if item["name"] == "arrival_rate")
    assert f"{survey.ARRIVAL_HR_TOLERANCE_BPM:g} bpm" in rule["statement"]


# -- B: the result ------------------------------------------------------------------------------------------------
def test_b1_the_joint_region_is_not_empty_and_is_narrow_for_both_cases():
    assert REGIONS["gi_bleed_57m"]["meets_all"] == 6, REGIONS["gi_bleed_57m"]["meets_all"]
    assert REGIONS["gi_bleed_72f"]["meets_all"] == 12, REGIONS["gi_bleed_72f"]["meets_all"]
    for case_id, found in REGIONS.items():
        assert 0 < found["meets_all"] < found["ran"] / 10, case_id


def test_b2_the_lactate_does_not_determine_the_debt():
    """FD-E4-23's condition, as a measured property of the solution and not a promise."""
    for case_id, found in REGIONS.items():
        axes = found["axes"]
        # the lactate excess is free over its WHOLE band among the candidates that meet every criterion
        assert sorted(axes["arrival_lactate_excess"]["values"]) == ["lower", "midpoint", "upper"], case_id
        # while the debt is pinned to one or two points of six
        assert axes["arrival_oxygen_debt"]["count"] <= 2, (case_id, axes["arrival_oxygen_debt"])
        assert 0.0 not in axes["arrival_oxygen_debt"]["values"], "an arrival with no debt cannot meet the criteria"


def test_b3_what_each_criterion_excludes_says_which_mechanisms_were_already_right():
    for case_id, found in REGIONS.items():
        failed = found["failed_only_on"]
        # the two mechanisms the review found correct never fail
        assert failed["lactate_direction"] == 0 and failed["refill_direction"] == 0, (case_id, failed)
        # and the two the review found broken are what excludes most candidates
        assert failed["arrival_rate"] > 100 and failed["rate_direction"] >= 54, (case_id, failed)


def test_b4_the_debt_that_survives_is_the_one_the_severity_ordering_wants():
    man = REGIONS["gi_bleed_57m"]["axes"]["arrival_oxygen_debt"]["values"]
    woman = REGIONS["gi_bleed_72f"]["axes"]["arrival_oxygen_debt"]["values"]
    assert man == [120.0]
    assert min(woman) < min(man), "the man is at least as severe at arrival (arrival_severity's ordering rule)"


# -- C: it fits nothing to the legacy engine and chooses nothing ----------------------------------------------------
def test_c1_the_sweep_never_reads_the_legacy_engine_s_own_readings():
    """Checked on the CODE, not on the prose: the module says the engine is not a reference, and must not read it.

    What it does use is the certified legacy MAPPING that turns the authored orders into the core's own contributors
    (that is how every shadow comparison is built). What it must never read is what the engine SHOWS: its vital signs,
    its mental status, its room. Those names appear nowhere in what this module touches.
    """
    tree = ast.parse((ROOT / "test_gi_arrival_joint_solve.py").read_text(encoding="utf-8"))
    names = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    names |= {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    for forbidden in ("legacy", "room", "family_engine", "visible", "mental_status", "legacy_points"):
        assert forbidden not in names, f"the sweep reads {forbidden!r}"
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    imported |= {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert imported == {"__future__", "json", "typing", "dataclasses", "test_gi_arrival_severity_survey"}, imported
    # and the judgement itself reads only the core's two courses
    judged = js.judge("gi_bleed_57m", js.vectors()[0])
    assert set(judged) == {"case_id", "vector", "arrival_hr", "difference_bpm", "treated", "untreated", "met", "meets_all"}


def test_c2_it_chooses_nothing_approves_nothing_and_writes_nothing():
    assert js.CHOSEN is None and js.APPROVED is False
    for found in REGIONS.values():
        assert found["chosen"] is None
    source = (ROOT / "test_gi_arrival_joint_solve.py").read_text(encoding="utf-8")
    for forbidden in ("write_text", "historical_records", "runtime_authority", "GRANT", "Path("):
        assert forbidden not in source, f"the sweep carries {forbidden!r}"


def test_c3_it_fails_closed_and_no_page_imports_it():
    with pytest.raises(js.NotPartOfTheSweep):
        js.anchors_for("acs_57m", {"arrival_oxygen_debt": 0.0})
    with pytest.raises(js.NotPartOfTheSweep):
        js.anchors_for("gi_bleed_57m", {"arrival_lactate_excess": "nowhere"})
    name = "test_gi_arrival_joint_solve"
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            imported = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                        else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            assert name not in imported, f"{path.name} imports the development sweep"


# -- D: the chronotropic reserve, the axis D1's amendment would add -------------------------------------------------
def test_d1_the_chronotropic_reserve_is_not_a_per_patient_lever_today():
    """What D1's controlled amendment is FOR, stated as the structure it finds."""
    import dataclasses
    from clinical_core import Anchors, CoreProfile
    anchor_fields = {field.name for field in dataclasses.fields(Anchors)}
    profile_fields = {field.name for field in dataclasses.fields(CoreProfile)}
    # the reserve lives on the FAMILY profile
    assert "sinus_rate_ceiling_bpm" in profile_fields and "sinus_rate_ceiling_bpm" not in anchor_fields
    assert survey.profile().sinus_rate_ceiling_bpm == 175.0
    # and the per-patient chronotropic levers are only the resting rate and a DRUG effect
    assert {"intrinsic_sinus_rate", "beta_blockade"} <= anchor_fields
    # FD-A4-05 (adaptación declarada): la Enmienda 4 **hizo** exactamente esto -- llevó la reserva a las anclas como
    # `chronotropic_reserve_bpm` --, así que la frase «hoy no es una palanca por paciente» dejó de describir el
    # árbol. Lo que sigue siendo cierto, y es lo que esta prueba pasa a proteger, es que la palanca existe y **no
    # está en uso**: nace None, ningún caso la declara y por eso cada caso se comporta como antes (FD-A4-02).
    assert not [name for name in anchor_fields if "ceiling" in name]
    assert "chronotropic_reserve_bpm" in anchor_fields, "la etapa la añadió: eso es lo que la enmienda es"
    import dataclasses as _dc
    campo = next(f for f in _dc.fields(Anchors) if f.name == "chronotropic_reserve_bpm")
    assert campo.default is None, "nace sin declarar"
    for case_id in js.CASES:
        assert survey.certified_arrival(case_id).chronotropic_reserve_bpm is None, "ningún caso la declara"
    for case_id in js.CASES:
        assert survey.certified_arrival(case_id).beta_blockade == 0.0, "neither case is beta blocked"


def test_d2_the_reserve_changes_the_deterioration_and_barely_moves_the_arrival_reading():
    """Nearly separable: that is what makes it usable as a per-patient axis without reopening the arrival solve."""
    for case_id in js.CASES:
        rows = js.chronotropic_reserve(case_id)
        assert [row["ceiling_bpm"] for row in rows] == list(js.RESERVE_PROBE_CEILINGS)
        arrival = [row["arrival_hr"] for row in rows]
        untreated = [row["untreated_at_horizon"] for row in rows]
        spread = [row["spread"] for row in rows]
        # the arrival reading hardly moves across the whole probe
        assert max(arrival) - min(arrival) < 3.0, (case_id, arrival)
        # while how far the untreated rate climbs, and the treated/untreated spread, follow the reserve monotonically
        assert untreated == sorted(untreated) and spread == sorted(spread), (case_id, untreated, spread)
        # and it moves the deterioration more than it moves the arrival reading: that is what "separable" means here
        assert (max(untreated) - min(untreated)) > (max(arrival) - min(arrival)), (case_id, untreated, arrival)


def test_d3_the_reserve_probe_changes_nothing_and_fits_nothing():
    before = survey.profile().sinus_rate_ceiling_bpm
    js.chronotropic_reserve("gi_bleed_57m")
    assert survey.profile().sinus_rate_ceiling_bpm == before, "the probe replaced the profile for one run only"
    assert js.CHOSEN is None and js.APPROVED is False
