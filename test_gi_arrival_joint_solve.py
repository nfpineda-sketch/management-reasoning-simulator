"""P3-565 (FD-E4-23/24/25, instruction 1): D0, D1 and D2 as ONE problem — the joint arrival state of the two GI cases.

    python test_gi_arrival_joint_solve.py            # the sweep, as JSON

A TOOL, never imported by a page; it holds no test (``test_phase3_arrival_joint_solve.py`` tests it). Named ``test_*``
for the reason ``test_gi_management_trace_paths.py`` is: a module that reaches the family engine and the common core
stays out of every runtime reachability graph by being test-side.

WHY A JOINT SOLVE AND NOT THREE CALIBRATIONS.

The faculty decision of 2026-12-19 approved D0 with an explicit condition: **the lactate does not determine the oxygen
debt uniquely**. It also approved D1 as a controlled amendment of the chronotropic mechanism and D2 as something to be
resolved first through D0. So the three cannot be three fits: they are one arrival state judged against everything the
case authors at arrival.

WHAT THE STRUCTURE OF THE CORE MEANS FOR THAT.

Measured first, because it decides the shape of the problem: at minute 0 the core's respiratory rate, lactate,
capillary refill and pressure are ANCHORED to the authored values, and the relative output and delivery are 1.0 by
definition (they are relative to arrival). Only the HEART RATE is composed (intrinsic + a saturated drive), so it is
the only arrival reading that can deviate. A sweep scored at minute 0 would therefore be degenerate.

What the arrival state actually determines is the RESPONSE. So this sweep scores each candidate arrival on:

1. the arrival heart rate, against the core's own +-5 bpm arrival rule (the one tolerance the repository declares);
2. the DIRECTION of the response, treated against untreated, on each finding: a criterion of ordering, never of
   magnitude, so it needs no invented tolerance;
3. one PUBLISHED bound: lactate in sustained class III-IV haemorrhagic shock runs 4 to 10 mmol/L, so a treated course
   that leaves that range at two hours of uncontrolled bleeding is reported as out of it.

Everything else -- how fast, how far, which witness -- is reported, not judged.

WHAT IT IS NOT. Nothing is chosen, fitted to the legacy engine, approved or promoted. ``CHOSEN`` is None. The legacy
engine is NOT a reference here (FD-E4-28): its readings are not read by this module at all. The arrival-debt axis
extends past the family's declared band of 0-60 up to the reachability ceiling of the COMMITTED kinetics, and says so:
the band was derived at a repayment time the profile no longer uses, and its own text leaves that limit to the faculty.
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

import test_gi_arrival_severity_survey as survey

LAYER_VERSION = "3B-D0-JOINT-SOLVE-1"
EXPERIMENT = "GI_JOINT_ARRIVAL_STATE_DEVELOPMENT_SWEEP_V1"
CHOSEN = None
APPROVED = False
STATUS = "DEVELOPMENT_SWEEP_NOT_APPROVED_AND_NOTHING_CHOSEN"

CASES = survey.CASES
HORIZON_MIN = survey.HORIZON_MIN
#: Published bound, not a tolerance of ours: lactate in sustained class III-IV haemorrhagic shock.
PUBLISHED_LACTATE_RANGE = (4.0, 10.0)
#: The axes, each naming where its points come from. Nothing here is invented.
AXES = {
    "arrival_oxygen_debt": {
        "points": (0.0, 20.0, 60.0, 120.0, 180.0, 240.0),
        "source": ("the family's declared band (0 / 20 / 60) extended to the reachability ceiling of the committed "
                   "kinetics (deficit gain x demand x repayment time = 240); the band's upper bound was derived at a "
                   "repayment time the committed profile no longer uses, and its own rationale leaves the "
                   "reachability limit to the faculty"),
    },
    "intrinsic_sinus_rate": {
        "points": (60.0, 80.0, 100.0),
        "source": "the per-case intrinsic rates clinical_core.arrival_severity explores (never identified, never approved)",
    },
    "arrival_lactate_excess": {
        "points": ("lower", "midpoint", "upper"),
        "source": "the case's own band in clinical_core.gi_reference (arrival lactate less a non-shock clearance baseline)",
    },
    "arrival_delivery_ratio": {
        "points": ("lower", "midpoint", "upper"),
        "source": "the case's own band in clinical_core.gi_reference",
    },
}


#: The chronotropic RESERVE (ceiling minus the resting rate) this module probes for D1. The ceiling is a FAMILY
#: profile parameter today (``CoreProfile.sinus_rate_ceiling_bpm``, committed at 175); the per-patient chronotropic
#: levers on the anchors are only the resting rate and ``beta_blockade``, which is a DRUG effect. A reduced reserve --
#: the classic reason an older bleeding patient cannot mount the tachycardia -- therefore has no representation except
#: by mislabelling it as pharmacological blockade. Probing it here does not change it: the probe replaces the profile
#: for one run and nothing is written.
RESERVE_PROBE_CEILINGS = (140.0, 150.0, 175.0, 200.0)


class NotPartOfTheSweep(Exception):
    """A case or axis point this sweep does not run. It fails closed; it never substitutes one."""


def criteria() -> list:
    """What each candidate is judged on, and where that judgement comes from."""
    return [
        {"name": "arrival_rate", "kind": "TOLERANCE_THE_REPOSITORY_DECLARES",
         "statement": f"the arrival heart rate is within {survey.ARRIVAL_HR_TOLERANCE_BPM:g} bpm of the authored one",
         "source": "clinical_core.arrival_severity / baroreflex: the authored minute-0 rate, +-5 bpm"},
        {"name": "rate_direction", "kind": "ORDERING",
         "statement": "the heart rate falls on the treated course and rises on the untreated one",
         "source": "no magnitude: a compensatory response that cannot fall is what the review measured as the defect"},
        {"name": "lactate_direction", "kind": "ORDERING",
         "statement": "the treated lactate is below the untreated lactate at the horizon",
         "source": "no magnitude: resuscitation slows the debt, it does not stop the bleeding"},
        {"name": "refill_direction", "kind": "ORDERING",
         "statement": "the refill improves on the treated course and worsens on the untreated one",
         "source": "the mechanism the review asked to protect: perfusion answers the output deficit"},
        {"name": "lactate_in_published_range", "kind": "PUBLISHED_BOUND",
         "statement": f"the treated lactate at the horizon is within {PUBLISHED_LACTATE_RANGE[0]:g} to {PUBLISHED_LACTATE_RANGE[1]:g} mmol/L",
         "source": "sustained class III-IV haemorrhagic shock; the bleeding is uncontrolled in every trajectory"},
    ]


def _point(bands: Mapping, name: str, point: Any) -> float:
    if isinstance(point, (int, float)):
        return float(point)
    band = bands[name]
    if point not in ("lower", "midpoint", "upper"):
        raise NotPartOfTheSweep(f"{point!r} is not a point of {name}")
    return float(getattr(band, point))


def vectors() -> list:
    """Every candidate arrival this sweep runs, as the product of the declared axes."""
    out = []
    for debt in AXES["arrival_oxygen_debt"]["points"]:
        for intrinsic in AXES["intrinsic_sinus_rate"]["points"]:
            for excess in AXES["arrival_lactate_excess"]["points"]:
                for delivery in AXES["arrival_delivery_ratio"]["points"]:
                    out.append({"arrival_oxygen_debt": debt, "intrinsic_sinus_rate": intrinsic,
                                "arrival_lactate_excess": excess, "arrival_delivery_ratio": delivery})
    return out


def anchors_for(case_id: str, vector: Mapping):
    _, _, gi_reference, _ = survey._core()
    if case_id not in CASES:
        raise NotPartOfTheSweep(f"{case_id!r} is not one of the two haemorrhage cases")
    bands = gi_reference.case_bands(case_id)
    return gi_reference.candidate_anchors(case_id, {name: _point(bands, name, point) for name, point in vector.items()})


def judge(case_id: str, vector: Mapping) -> dict:
    """One candidate arrival: its arrival reading, its two courses, and which criteria it meets."""
    anchors = anchors_for(case_id, vector)
    treated = survey._course_under(case_id, "volume_and_blood", anchors)
    untreated = survey._course_under(case_id, "untreated", anchors)
    first, last_t, last_u = treated[0], treated[-1], untreated[-1]
    difference = first["hr"] - survey.AUTHORED_ARRIVAL_HR[case_id]
    met = {
        "arrival_rate": abs(difference) <= survey.ARRIVAL_HR_TOLERANCE_BPM,
        "rate_direction": last_t["hr"] < first["hr"] < last_u["hr"],
        "lactate_direction": last_t["lactate"] < last_u["lactate"],
        "refill_direction": last_t["crt_s"] < first["crt_s"] < last_u["crt_s"],
        "lactate_in_published_range": PUBLISHED_LACTATE_RANGE[0] <= last_t["lactate"] <= PUBLISHED_LACTATE_RANGE[1],
    }
    return {"case_id": case_id, "vector": dict(vector), "arrival_hr": first["hr"], "difference_bpm": round(difference, 2),
            "treated": {key: last_t[key] for key in ("hr", "respiratory_rate", "lactate", "crt_s")},
            "untreated": {key: last_u[key] for key in ("hr", "respiratory_rate", "lactate", "crt_s")},
            "met": met, "meets_all": all(met.values())}


def sweep(case_id: str) -> list:
    return [judge(case_id, vector) for vector in vectors()]


def _span(rows: Sequence[Mapping], name: str) -> dict:
    values = sorted({row["vector"][name] for row in rows}, key=lambda value: (isinstance(value, str), value))
    return {"values": list(values), "count": len(values)}


def region(case_id: str, rows: Sequence[Mapping] | None = None) -> dict:
    """The candidates that meet every criterion, and the span of each axis across them. NO witness is chosen."""
    rows = list(rows if rows is not None else sweep(case_id))
    kept = [row for row in rows if row["meets_all"]]
    return {"case_id": case_id, "ran": len(rows), "meets_all": len(kept),
            "axes": {name: _span(kept, name) for name in AXES} if kept else {},
            "candidates": kept,
            "failed_only_on": {name: sum(1 for row in rows if not row["met"][name]) for name in rows[0]["met"]} if rows else {},
            "chosen": CHOSEN}


def chronotropic_reserve(case_id: str, vector: Mapping | None = None) -> list:
    """What a per-patient chronotropic reserve would do, measured by probing the family profile for one run.

    The question D1 asks is whether the compensatory response can VARY BETWEEN PATIENTS without fitting anything to
    the legacy engine. The answer this measures: the reserve changes the DETERIORATION (how far the untreated rate
    climbs) while barely moving the arrival reading, so it is a nearly separable per-patient axis.
    """
    from dataclasses import replace
    cc, _, _, _ = survey._core()
    vector = dict(vector or {"arrival_oxygen_debt": survey.REPRODUCING_DEBT[case_id],
                             "intrinsic_sinus_rate": survey.REPRODUCING_INTRINSIC,
                             "arrival_lactate_excess": "midpoint", "arrival_delivery_ratio": "midpoint"})
    anchors, base = anchors_for(case_id, vector), survey.profile()
    out = []
    for ceiling in RESERVE_PROBE_CEILINGS:
        body = replace(base, sinus_rate_ceiling_bpm=ceiling)
        treated = cc.run(anchors, survey.course(case_id, "volume_and_blood"), HORIZON_MIN, body).derived()
        untreated = cc.run(anchors, survey.course(case_id, "untreated"), HORIZON_MIN, body).derived()
        out.append({"case_id": case_id, "ceiling_bpm": ceiling,
                    "reserve_bpm": round(ceiling - float(anchors.intrinsic_sinus_rate), 2),
                    "arrival_hr": round(float(treated[0].monitor_rate_bpm), 2),
                    "treated_at_horizon": round(float(treated[-1].monitor_rate_bpm), 2),
                    "untreated_at_horizon": round(float(untreated[-1].monitor_rate_bpm), 2),
                    "spread": round(float(untreated[-1].monitor_rate_bpm - treated[-1].monitor_rate_bpm), 2)})
    return out


def findings() -> dict:
    out = {"experiment": EXPERIMENT, "layer_version": LAYER_VERSION, "status": STATUS, "chosen": CHOSEN,
           "approved": APPROVED, "axes": {name: dict(axis, points=list(axis["points"])) for name, axis in AXES.items()},
           "criteria": criteria(), "vectors_per_case": len(vectors()), "by_case": {}}
    for case_id in CASES:
        rows = sweep(case_id)
        out["by_case"][case_id] = region(case_id, rows)
    out["chronotropic_reserve_probe"] = {case_id: chronotropic_reserve(case_id) for case_id in CASES}
    out["what_it_does_not_do"] = ["choose an arrival state", "fit anything to the legacy engine",
                                 "approve a parameter", "write a record", "hold any authority", "appear on any screen"]
    return out


def main(argv=None) -> int:                                             # pragma: no cover - the tool's own entry point
    print(json.dumps(findings(), indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
