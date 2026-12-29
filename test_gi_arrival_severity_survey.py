"""P3-564 (stage 3B, towards E5): the GI family's ARRIVAL SEVERITY as a development candidate, measured, never chosen.

    python test_gi_arrival_severity_survey.py        # the survey, as JSON

A TOOL, never imported by a page: it holds no test of its own (``test_phase3_arrival_severity_candidate.py`` tests it).
It is named ``test_*`` for the reason ``test_gi_management_trace_paths.py`` and ``test_gi_stage3b_set.py`` are: a module
that reaches the family engine, the live authority and the common core is kept out of every runtime reachability graph
by being test-side, not by being exempted from the shadow-layer ban.

WHY THIS EXISTS. The whole-picture review (E4) measures that four of the common mechanisms do not move under the live
GI profile: the heart rate holds its arrival value through any resuscitation, the respiratory rate and the lactate
hold theirs, and the shown level of consciousness answers a pressure ladder rather than a mechanism. This module
measures WHY, and what it would take to change it, without changing anything.

WHAT IT FOUND (reproduced by this module's own tests, on the core's own arithmetic).

1. The two GI cases declare NO arrival severity: ``arrival_oxygen_debt`` 0, ``arrival_lactate_excess`` 0,
   ``arrival_delivery_ratio`` 1.0 and ``intrinsic_sinus_rate`` undeclared. With delivery meeting demand at arrival and
   no accrued debt, the oxygen debt D stays at 0 for the whole encounter of any resuscitated course, and three
   mechanisms that read it therefore cannot move: the heart rate's debt term is a gain times 0, the lactate is its
   arrival value plus an excess that starts at 0 and has nothing to produce it, and the respiratory rate's metabolic
   share is the share THAT arrival lactate explains, which never falls because the lactate never falls.
2. The mechanisms are not missing and they are not one-sided. The core's lactate clears to a baseline the case may
   declare (``lactate_baseline``), its respiratory rate takes away at most the metabolic share of the arrival rate
   (never bradypnoea on its own), and its capillary refill already answers the output deficit in BOTH directions.
   What is missing is two numbers per case, not a mechanism.
3. Declaring them is not free. This module runs every arrival pair that ``clinical_core.arrival_severity`` already
   certifies as CLINICALLY ADMISSIBLE, at each of the intrinsic rates that layer explores, and measures the arrival
   heart rate the core then reads. Inside the family's DECLARED arrival-debt band (0 to 60) the authored arrival rate
   of the 57-year-old man (124/min) is out of reach of every one of them: the most the committed chronotropic gain
   adds from a debt of 60 is 12.4 bpm, and the intrinsic band stops at 100.

4. But the band, not the gain, is what is out of date. The arrival rate the core reads depends ONLY on the intrinsic
   rate and the arrival debt -- the acute-deficit gain is zero in this profile, so the arrival delivery ratio adds
   nothing at minute 0 -- and the committed kinetics repay the debt with tau 120 at a deficit gain of 2, whose
   reachable ceiling is 240. The band's upper bound of 60 was derived at tau 60, and its own rationale says a
   reachability limit is a faculty decision. Inside the committed kinetics the authored arrival rates ARE reachable:
   the 57-year-old man at a debt of 120 (124.1/min, +0.1) and the 72-year-old woman at 60 (112.4/min, +0.4), with the
   severity ordering of ``arrival_severity`` satisfied (120 >= 60, strictly). So closing the heart rate is a
   DECLARATION against the committed kinetics, not a reopening of the chronotropic gain.

5. And then every finding behaves. With that declaration the treated course separates from the untreated one on all
   of them, and the heart rate lands within a couple of beats of what the legacy engine itself shows, with no gain
   touched: see ``corroboration``.

WHAT IT IS NOT. Nothing here is chosen, fitted, approved or promoted. ``CHOSEN`` is None and stays None: selecting an
arrival pair for a case is a faculty decision, open since 2026-10-29 (``clinical_core.arrival_severity``, FACULTY). The
module writes no record, holds no authority, is imported by no page and edits no file of ``clinical_core/``: it reads
the family's own candidate bands, the core's own admissible pairs and the core's own integrator, and reports what they
give. Every value it passes to the core is declared to the core as a synthetic probe, which is what keeps the
migration gate shut on it.
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

LAYER_VERSION = "3B-E5-ARRIVAL-CANDIDATE-1"
EXPERIMENT = "GI_ARRIVAL_SEVERITY_DEVELOPMENT_SURVEY_V1"
#: No arrival pair, intrinsic rate or witness is selected here. Selecting one is a faculty decision.
CHOSEN = None
APPROVED = False
STATUS = "DEVELOPMENT_SURVEY_NOT_APPROVED_AND_NOTHING_CHOSEN"

CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: What the two cases authored at arrival: the reading the core must still produce, within the core's own +-5 bpm rule.
AUTHORED_ARRIVAL_HR = {"gi_bleed_57m": 124.0, "gi_bleed_72f": 112.0}
ARRIVAL_HR_TOLERANCE_BPM = 5.0
#: The intrinsic sinus rates ``clinical_core.arrival_severity`` explores per case (patient-specific, never identified).
INTRINSIC_RATES = (60.0, 80.0, 100.0)
#: The two courses that bracket the question: the one that restores delivery, and the one that does not.
COURSES = {
    "untreated": {},
    "volume_and_blood": {0: "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells."},
}
HORIZON_MIN = 120
#: The minutes the survey reports. The whole series is available from ``reading``.
REPORTED_MINUTES = (0, 15, 30, 60, 90, 120)
#: The arrival parameters this survey varies. Everything else stays exactly as the certified mapping builds it.
VARIES = ("arrival_oxygen_debt", "arrival_delivery_ratio", "arrival_lactate_excess", "intrinsic_sinus_rate")
#: The arrival debt that reproduces each case's authored arrival rate under the COMMITTED kinetics, with the intrinsic
#: rate at the top of the family's band. MEASURED here, not chosen: choosing it is a faculty decision, and both values
#: are above the family's declared band of 0 to 60, which was derived at a repayment time the profile no longer uses.
REPRODUCING_DEBT = {"gi_bleed_57m": 120.0, "gi_bleed_72f": 60.0}
REPRODUCING_INTRINSIC = 100.0
#: The three witnesses of the joint arrival-severity region (debt x delivery ratio), on the severity axis. NONE is
#: chosen: they exist so a reviewer can see the consequence of each end before deciding.
JOINT_WITNESSES = {
    "LOW": {"debt_scale": 0.5, "delivery": "upper"},
    "CENTER_REFERENCE": {"debt_scale": 1.0, "delivery": "midpoint"},
    "HIGH": {"debt_scale": 1.25, "delivery": "lower"},
}


class NotPartOfTheSurvey(Exception):
    """A case, pair, intrinsic rate or course this survey does not run. It fails closed; it never substitutes one."""


def _core():
    import clinical_core as cc
    from clinical_core import arrival_severity, gi_reference, legacy_adapter
    return cc, arrival_severity, gi_reference, legacy_adapter


def profile():
    """The family's COMMITTED profile: the survey asks what the published physiology gives, not a new one."""
    import runtime_shadow_families as rsf
    return rsf.ADAPTERS["gi_bleed"].profile("upper")  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680


def admissible_pairs() -> list:
    """Every (57m, 72f) arrival pair the core already certifies as clinically admissible. Read, never extended."""
    _, arrival_severity, _, _ = _core()
    return [tuple(pair) for pair in arrival_severity.admissible()]


def certified_arrival(case_id: str):
    """The anchors the shadow comparison builds today: every arrival reference undeclared."""
    _, _, gi_reference, _ = _core()
    _check_case(case_id)
    return gi_reference.canonical_anchors(case_id)


def declared_arrival(case_id: str, pair: Sequence[str], intrinsic: float):
    """The same anchors with ONE admissible arrival severity declared to the core as a synthetic probe."""
    _, arrival_severity, gi_reference, _ = _core()
    _check_case(case_id)
    pair = tuple(pair)
    if pair not in tuple(arrival_severity.PAIRS):
        raise NotPartOfTheSurvey(f"{pair!r} is not one of the core's existing arrival pairs")
    if intrinsic not in INTRINSIC_RATES:
        raise NotPartOfTheSurvey(f"{intrinsic!r} is not one of the intrinsic rates this survey runs")
    values = arrival_severity.pair_values(case_id, pair)
    bands = gi_reference.case_bands(case_id)
    return gi_reference.candidate_anchors(case_id, {
        "arrival_oxygen_debt": values["D0"], "arrival_delivery_ratio": values["delivery"],
        "arrival_lactate_excess": bands["arrival_lactate_excess"].midpoint, "intrinsic_sinus_rate": float(intrinsic)})


def _check_case(case_id: str) -> None:
    if case_id not in CASES:
        raise NotPartOfTheSurvey(f"{case_id!r} is not one of the two haemorrhage cases of this survey")


_COURSE_CACHE: dict = {}


def course(case_id: str, name: str) -> tuple:
    """The contributors of one course, built by the certified legacy mapping. Cached: the engine runs it minute by minute."""
    _check_case(case_id)
    if name not in COURSES:
        raise NotPartOfTheSurvey(f"{name!r} is not one of the courses this survey runs")
    key = (case_id, name)
    if key not in _COURSE_CACHE:
        _, _, _, legacy_adapter = _core()
        run = legacy_adapter.run_legacy(case_id, COURSES[name], HORIZON_MIN)
        _COURSE_CACHE[key] = legacy_adapter.contributors_from_legacy(run)
    return _COURSE_CACHE[key]


def reading(case_id: str, name: str, *, pair: Sequence[str] | None = None, intrinsic: float | None = None) -> dict:
    """One course under one arrival, read from the CORE's own integrator. ``pair`` None: the certified arrival."""
    cc, _, _, _ = _core()
    anchors = certified_arrival(case_id) if pair is None else declared_arrival(case_id, pair, intrinsic)
    trajectory = cc.run(anchors, course(case_id, name), HORIZON_MIN, profile())
    derived = trajectory.derived()
    minutes = [{"minute": int(row.minute), "hr": round(float(row.monitor_rate_bpm), 2),
                "respiratory_rate": round(float(row.respiratory_rate), 2), "lactate": round(float(row.lactate), 3),
                "crt_s": round(float(row.crt_s), 3), "consciousness_level": int(row.consciousness_level),
                "delivery_rel": round(float(row.delivery_rel), 4), "debt": round(float(trajectory.states[int(row.minute)].D), 3)}
               for row in derived]
    return {"case_id": case_id, "course": name, "arrival": "certified" if pair is None else {"pair": list(pair), "intrinsic": intrinsic},
            "minutes": minutes, "reported": [row for row in minutes if row["minute"] in REPORTED_MINUTES]}


def _path(minutes: Sequence[Mapping], key: str) -> dict:
    """Whether a finding moved, and in which directions, against its own arrival value."""
    first = minutes[0][key]
    values = [row[key] for row in minutes]
    return {"arrival": first, "lowest": min(values), "highest": max(values), "last": values[-1],
            "falls_below_arrival": min(values) < first - 1e-9, "rises_above_arrival": max(values) > first + 1e-9}


def paths(case_id: str, name: str, **arrival: Any) -> dict:
    """The two-sided behaviour of the findings this stage asks about, on one course under one arrival."""
    read = reading(case_id, name, **arrival)
    return {key: _path(read["minutes"], key) for key in ("hr", "respiratory_rate", "lactate", "crt_s")}


def arrival_rate_survey() -> list:
    """Every admissible arrival severity, per case, with the arrival heart rate the core then reads.

    The core's own arrival rule is +-5 bpm of the authored rate. A combination that misses it is not a candidate for
    that case, whatever else it gives: the patient who arrives is the patient the case authored.
    """
    out = []
    for p57, p72 in admissible_pairs():
        for case_id, pair in (("gi_bleed_57m", p57), ("gi_bleed_72f", p72)):
            for intrinsic in INTRINSIC_RATES:
                read = reading(case_id, "volume_and_blood", pair=pair, intrinsic=intrinsic)
                first = read["minutes"][0]
                difference = first["hr"] - AUTHORED_ARRIVAL_HR[case_id]
                out.append({"case_id": case_id, "pair": list(pair), "intrinsic": intrinsic,
                            "arrival_hr": first["hr"], "authored_arrival_hr": AUTHORED_ARRIVAL_HR[case_id],
                            "difference_bpm": round(difference, 2),
                            "within_the_arrival_rule": abs(difference) <= ARRIVAL_HR_TOLERANCE_BPM})
    return out


def kinetic_ceiling() -> float:
    """The largest arrival debt the COMMITTED kinetics can ever accrue: deficit gain x demand x repayment time.

    The family's declared band stops at 60, which its own rationale derives from a repayment time of 60 minutes. The
    committed profile repays with 120 at a deficit gain of 2, so the band and the profile no longer agree, and the
    band's own text says whether to add a reachability limit is a faculty decision.
    """
    body = profile()
    return float(body.debt_per_delivery_deficit) * 1.0 * float(body.debt_clearance_tau_min)


def reproducing_arrival(case_id: str, *, delivery: str = "midpoint") -> dict:
    """The arrival reading the core gives for the MEASURED debt that reproduces this case's authored rate."""
    _, _, gi_reference, _ = _core()
    _check_case(case_id)
    bands = gi_reference.case_bands(case_id)
    anchors = gi_reference.candidate_anchors(case_id, {
        "arrival_oxygen_debt": REPRODUCING_DEBT[case_id], "intrinsic_sinus_rate": REPRODUCING_INTRINSIC,
        "arrival_delivery_ratio": getattr(bands["arrival_delivery_ratio"], {"lower": "lower", "upper": "upper"}.get(delivery, "midpoint")),
        "arrival_lactate_excess": bands["arrival_lactate_excess"].midpoint})
    return {"case_id": case_id, "debt": REPRODUCING_DEBT[case_id], "intrinsic": REPRODUCING_INTRINSIC,
            "above_the_declared_band": REPRODUCING_DEBT[case_id] > bands["arrival_oxygen_debt"].upper,
            "within_the_kinetic_ceiling": REPRODUCING_DEBT[case_id] <= kinetic_ceiling(), "anchors": anchors}


def _course_under(case_id: str, name: str, anchors) -> list:
    cc, _, _, _ = _core()
    return [{"minute": int(row.minute), "hr": round(float(row.monitor_rate_bpm), 2),
             "respiratory_rate": round(float(row.respiratory_rate), 2), "lactate": round(float(row.lactate), 3),
             "crt_s": round(float(row.crt_s), 3)}
            for row in cc.run(anchors, course(case_id, name), HORIZON_MIN, profile()).derived()]


def corroboration(case_id: str) -> dict:
    """What the declaration does to the SEPARATION between the treated and the untreated course, beside the room's own.

    The legacy engine is not the reference (it over-normalises a patient who is still bleeding), but its SEPARATION is
    an independent check on direction and order of magnitude, and the heart rate is where the two can be compared.
    """
    anchors = reproducing_arrival(case_id)["anchors"]
    treated = _course_under(case_id, "volume_and_blood", anchors)
    untreated = _course_under(case_id, "untreated", anchors)
    out = {}
    for key in ("hr", "respiratory_rate", "lactate", "crt_s"):
        first = treated[0][key]
        out[key] = {"arrival": first, "treated_at_horizon": treated[-1][key], "untreated_at_horizon": untreated[-1][key],
                    "treated_change": round(treated[-1][key] - first, 2), "untreated_change": round(untreated[-1][key] - first, 2),
                    "separation": round(untreated[-1][key] - treated[-1][key], 2),
                    "treated_improves": treated[-1][key] < untreated[-1][key] if key != "hr" else treated[-1][key] < first}
    return {"case_id": case_id, "debt": REPRODUCING_DEBT[case_id], "variables": out}


def findings() -> dict:
    """What the survey measured, in the terms the stage's decisions are written in. No recommendation, no choice."""
    survey = arrival_rate_survey()
    reach = {case_id: max(row["arrival_hr"] for row in survey if row["case_id"] == case_id) for case_id in CASES}
    certified = {case_id: paths(case_id, "volume_and_blood") for case_id in CASES}
    declared = {}
    for case_id in CASES:
        pair, intrinsic = ("midpoint", "midpoint"), 80.0
        declared[case_id] = paths(case_id, "volume_and_blood", pair=pair, intrinsic=intrinsic)
    return {
        "experiment": EXPERIMENT, "layer_version": LAYER_VERSION, "status": STATUS, "chosen": CHOSEN, "approved": APPROVED,
        "certified_arrival_declares": {case_id: {name: getattr(certified_arrival(case_id), name) for name in VARIES} for case_id in CASES},
        "under_the_certified_arrival": certified,
        "under_one_declared_arrival": {"pair": ["midpoint", "midpoint"], "intrinsic": 80.0, "paths": declared},
        "arrival_rate_survey": survey,
        "combinations_within_the_arrival_rule": [row for row in survey if row["within_the_arrival_rule"]],
        "highest_arrival_hr_reachable": reach,
        "kinetic_ceiling": kinetic_ceiling(),
        "reproducing_debt_measured_not_chosen": dict(REPRODUCING_DEBT),
        "corroboration": {case_id: corroboration(case_id) for case_id in CASES},
        "joint_witnesses_none_chosen": dict(JOINT_WITNESSES),
        "what_it_does_not_do": ["choose an arrival pair", "choose an intrinsic rate", "change a profile parameter",
                                "write a record", "hold any authority", "appear on any screen"],
    }


def main(argv=None) -> int:                                             # pragma: no cover - the tool's own entry point
    print(json.dumps(findings(), indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
