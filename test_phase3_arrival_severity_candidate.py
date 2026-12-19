"""P3-564 (stage 3B, towards E5): what the GI arrival severity measures, and that nothing is chosen by measuring it.

WHAT THIS PROTECTS.

* The E4 finding is reproducible and has ONE cause: the two cases declare no arrival severity, so the shared oxygen
  debt stays at zero through any resuscitated course and the three findings that read it cannot move.
* The mechanisms are not missing: declaring one admissible arrival severity gives the heart rate, the respiratory rate
  and the lactate a path below their arrival value, with no change to any mechanism or parameter.
* Closing the heart rate is not a declaration: under the COMMITTED profile no admissible arrival severity reproduces
  the 57-year-old man's authored arrival rate, and only one combination of the forty-two reproduces the woman's.
* The survey chooses nothing, approves nothing, writes nothing and is on no screen.
"""
import ast
from pathlib import Path

import pytest

import test_gi_arrival_severity_survey as das

ROOT = Path(__file__).resolve().parent
#: Computed once: each row of the survey is a 120-minute run of the core.
SURVEY = das.arrival_rate_survey()


# -- A: the cause -----------------------------------------------------------------------------------------------
def test_a1_the_two_cases_declare_no_arrival_severity_at_all():
    for case_id in das.CASES:
        anchors = das.certified_arrival(case_id)
        assert anchors.arrival_oxygen_debt == 0.0 and anchors.arrival_lactate_excess == 0.0
        assert anchors.arrival_delivery_ratio == 1.0, "arrival delivery exactly meets demand, so no deficit accrues"
        assert anchors.intrinsic_sinus_rate is None, "undeclared, so the arrival rate IS the intrinsic rate"


def test_a2_under_the_certified_arrival_a_resuscitated_course_moves_neither_rate_nor_lactate():
    """The E4 finding, reproduced on the core's own integrator: it is the arrival, not the resuscitation."""
    read = das.reading("gi_bleed_57m", "volume_and_blood")
    assert all(row["debt"] == 0.0 for row in read["minutes"]), "the oxygen debt never leaves zero"
    # delivery really does recover, and well above arrival: the findings are not waiting for a bigger stimulus
    assert max(row["delivery_rel"] for row in read["minutes"]) > 1.25
    found = das.paths("gi_bleed_57m", "volume_and_blood")
    for key in ("hr", "respiratory_rate", "lactate"):
        assert not found[key]["falls_below_arrival"] and not found[key]["rises_above_arrival"], (key, found[key])
    # capillary refill is the exception, and it is the one anchored on arrival with a two-sided deficit
    assert found["crt_s"]["falls_below_arrival"]


# -- B: the mechanisms are there ---------------------------------------------------------------------------------
@pytest.mark.parametrize("case_id", das.CASES)
def test_b1_one_declared_admissible_arrival_gives_all_three_findings_a_path_below_arrival(case_id):
    found = das.paths(case_id, "volume_and_blood", pair=("midpoint", "midpoint"), intrinsic=80.0)
    for key in ("hr", "respiratory_rate", "lactate", "crt_s"):
        assert found[key]["falls_below_arrival"], (case_id, key, found[key])


def test_b2_without_the_resuscitation_the_same_arrival_makes_them_worse_instead():
    """Two-sided, not merely moved: the same declared arrival sends them the other way when delivery is not restored."""
    treated = das.paths("gi_bleed_57m", "volume_and_blood", pair=("midpoint", "midpoint"), intrinsic=80.0)
    untreated = das.paths("gi_bleed_57m", "untreated", pair=("midpoint", "midpoint"), intrinsic=80.0)
    for key in ("hr", "respiratory_rate", "lactate"):
        assert treated[key]["last"] < untreated[key]["last"], (key, treated[key], untreated[key])
        assert untreated[key]["rises_above_arrival"], (key, untreated[key])


# -- C: and closing the heart rate is not a declaration -------------------------------------------------------------
def test_c1_the_survey_covers_every_admissible_arrival_at_every_intrinsic_rate_of_both_cases():
    assert len(das.admissible_pairs()) == 7
    assert len(SURVEY) == 7 * len(das.CASES) * len(das.INTRINSIC_RATES) == 42
    assert {row["case_id"] for row in SURVEY} == set(das.CASES)


def test_c2_no_admissible_arrival_reproduces_the_authored_arrival_rate_of_the_57_year_old_man():
    """The core's own +-5 bpm arrival rule: the patient who arrives is the patient the case authored."""
    man = [row for row in SURVEY if row["case_id"] == "gi_bleed_57m"]
    assert man and not any(row["within_the_arrival_rule"] for row in man)
    highest = max(row["arrival_hr"] for row in man)
    assert highest == pytest.approx(112.39, abs=0.05), highest
    assert das.AUTHORED_ARRIVAL_HR["gi_bleed_57m"] - highest > 10.0, "the shortfall is more than a rounding margin"
    # the most the committed chronotropic gain adds from an admissible arrival debt, over the top of the intrinsic band
    assert highest - max(das.INTRINSIC_RATES) == pytest.approx(12.39, abs=0.05)


def test_c3_exactly_one_combination_of_the_forty_two_satisfies_the_arrival_rule_and_it_is_the_woman():
    within = [row for row in SURVEY if row["within_the_arrival_rule"]]
    assert len(within) == 1, within
    only = within[0]
    assert only["case_id"] == "gi_bleed_72f" and only["pair"] == ["upper", "upper"] and only["intrinsic"] == 100.0
    assert abs(only["difference_bpm"]) <= das.ARRIVAL_HR_TOLERANCE_BPM


# -- D: it chooses nothing and is nowhere ---------------------------------------------------------------------------
def test_d1_the_survey_chooses_nothing_and_approves_nothing():
    assert das.CHOSEN is None and das.APPROVED is False
    assert das.STATUS == "DEVELOPMENT_SURVEY_NOT_APPROVED_AND_NOTHING_CHOSEN"
    found = das.findings()
    assert found["chosen"] is None and found["approved"] is False
    assert "choose an arrival pair" in found["what_it_does_not_do"]


def test_d2_it_fails_closed_on_anything_it_does_not_run():
    with pytest.raises(das.NotPartOfTheSurvey):
        das.certified_arrival("acs_57m")
    with pytest.raises(das.NotPartOfTheSurvey):
        das.declared_arrival("gi_bleed_57m", ("midpoint", "nowhere"), 80.0)
    with pytest.raises(das.NotPartOfTheSurvey):
        das.declared_arrival("gi_bleed_57m", ("midpoint", "midpoint"), 70.0)
    with pytest.raises(das.NotPartOfTheSurvey):
        das.course("gi_bleed_57m", "whatever")


def test_d3_nothing_the_resident_or_the_faculty_sees_imports_the_survey():
    """It reaches the core and the engine, so a page that imported it would reach them too."""
    name = "test_gi_arrival_severity_survey"
    for path in sorted(ROOT.glob("*.py")):
        if path.name in (name + ".py", Path(__file__).name) or path.name.startswith("test_"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            imported = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                        else [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            assert name not in imported, f"{path.name} imports the development survey"


def test_d4_the_survey_writes_no_record_and_holds_no_authority():
    source = (ROOT / "test_gi_arrival_severity_survey.py").read_text(encoding="utf-8")
    for forbidden in ("write_text", "historical_records", "runtime_authority", "runtime_ne_authority", "open(",
                      "GRANT", "write(", "Path("):
        assert forbidden not in source, f"the survey carries {forbidden!r}"
    # every value it hands the core is declared to the core as a probe, which is what keeps the migration gate shut
    anchors = das.declared_arrival("gi_bleed_57m", ("midpoint", "midpoint"), 80.0)
    declared = dict(anchors.declared)
    assert all(declared[name] == "synthetic_probe" for name in das.VARIES), declared


# -- E: the preliminary review quotes what was measured, and is never a human review ---------------------------------
REVIEW_DOC = ROOT / "docs" / "PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md"


def test_e1_the_preliminary_review_quotes_the_numbers_this_survey_measured():
    text = REVIEW_DOC.read_text(encoding="utf-8")
    within = [row for row in SURVEY if row["within_the_arrival_rule"]]
    highest = max(row["arrival_hr"] for row in SURVEY if row["case_id"] == "gi_bleed_57m")
    assert f"{len(SURVEY)}" in text and f"**{len(within)} de {len(SURVEY)}**" in text
    assert f"{highest:.1f}".replace(".", ",") in text, f"the document does not quote the highest reachable arrival rate ({highest})"
    assert f"{highest - max(das.INTRINSIC_RATES):.1f}".replace(".", ",") in text
    for case_id in das.CASES:
        anchors = das.certified_arrival(case_id)
        assert anchors.intrinsic_sinus_rate is None
    assert "`arrival_oxygen_debt`" in text and "**0,0**" in text and "**sin declarar**" in text


def test_e2_the_preliminary_review_says_it_is_not_a_faculty_review_and_registered_nothing():
    text = REVIEW_DOC.read_text(encoding="utf-8")
    assert "**no** una revisión docente" in text or "**No es una revisión docente.**" in text
    assert "cero trayectorias revisadas" in text, "the document must state that the human review is still at zero"
    assert "no cuenta para la retención del" in text
    # and it claims no verdict of the review's own vocabulary as its own
    for verdict in ("ACCEPT_WITH_LIMITATION", "RECALIBRATE 0", "REJECT 0"):
        assert f"\n| {verdict}" not in text and f"veredicto {verdict}" not in text


# -- F: the band, not the gain, is what is out of date --------------------------------------------------------------
def test_f1_the_declared_debt_band_no_longer_agrees_with_the_committed_kinetics():
    """The band's upper bound was derived at a repayment time the committed profile no longer uses."""
    _, _, gi_reference, _ = das._core()
    body = das.profile()
    assert (body.debt_clearance_tau_min, body.debt_per_delivery_deficit) == (120.0, 2.0)
    assert das.kinetic_ceiling() == 240.0
    for case_id in das.CASES:
        band = gi_reference.case_bands(case_id)["arrival_oxygen_debt"]
        assert (band.lower, band.upper) == (0.0, 60.0)
        assert band.upper < das.kinetic_ceiling(), "the band would not be the binding limit"
        assert "faculty decision" in band.rationale, "the band itself says its reachability limit is a faculty decision"


def test_f2_the_authored_arrival_rates_are_reachable_inside_the_committed_kinetics():
    reached = {}
    for case_id in das.CASES:
        found = das.reproducing_arrival(case_id)
        read = das._course_under(case_id, "volume_and_blood", found["anchors"])[0]
        difference = read["hr"] - das.AUTHORED_ARRIVAL_HR[case_id]
        assert abs(difference) <= das.ARRIVAL_HR_TOLERANCE_BPM, (case_id, read["hr"], difference)
        assert found["within_the_kinetic_ceiling"]
        reached[case_id] = found["debt"]
    # the severity ordering of clinical_core.arrival_severity: the man is at least as severe, strictly on one side
    assert reached["gi_bleed_57m"] > reached["gi_bleed_72f"]
    # and only the man's value leaves the family's declared band: the woman's is inside it
    assert das.reproducing_arrival("gi_bleed_57m")["above_the_declared_band"] is True
    assert das.reproducing_arrival("gi_bleed_72f")["above_the_declared_band"] is False


def test_f3_with_that_declaration_every_finding_separates_treatment_from_no_treatment():
    for case_id in das.CASES:
        found = das.corroboration(case_id)["variables"]
        for key in ("hr", "respiratory_rate", "lactate", "crt_s"):
            assert found[key]["separation"] > 0, (case_id, key, found[key])
            assert found[key]["treated_improves"], (case_id, key, found[key])
        # the heart rate is the one the legacy engine can be compared on: it FALLS when treated and RISES when not
        assert found["hr"]["treated_change"] < -8.0 and found["hr"]["untreated_change"] > 8.0, found["hr"]
        # and the refill keeps the sign the review asked to protect
        assert found["crt_s"]["treated_change"] < 0.0 < found["crt_s"]["untreated_change"]


def test_f4_the_joint_region_has_three_witnesses_and_none_is_chosen():
    assert sorted(das.JOINT_WITNESSES) == ["CENTER_REFERENCE", "HIGH", "LOW"]
    assert das.CHOSEN is None and das.APPROVED is False
    found = das.findings()
    assert found["kinetic_ceiling"] == 240.0 and found["joint_witnesses_none_chosen"] == das.JOINT_WITNESSES
    assert found["reproducing_debt_measured_not_chosen"] == dict(das.REPRODUCING_DEBT)
    assert "choose an arrival pair" in found["what_it_does_not_do"]
