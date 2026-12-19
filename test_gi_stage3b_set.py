"""Stage 3B · E2/E4: the BUILDER of the multivariable GI review set (a tool, never imported by a page; it holds no test).

WHAT IT BUILDS. One item per management path and per GI case: the SAME ten paths the faculty already reviewed
(`test_gi_management_trace_paths.PATHS`), run again through the real live development authority, but recorded as a
COMPLETE clinical picture instead of a pressure trajectory -- pressure, heart rate, respiratory rate, saturation,
capillary refill, consciousness, haemoglobin and lactate, minute by minute, with the interventions marked and with
what the room showed beside it at each decision point.

WHAT IT DOES NOT DO. It runs no new physiology and chooses no parameter: every number comes from the certified
run (`development_trajectory`, which only reads the shadow, the single replay primitive and the authority's own
consciousness overlay). The paths, their authored priorities and their proposed categories are unchanged.

WHERE THE MECHANISM GOES. The reviewer's items carry clinical values only. The channels, the oxygen debt, the
tone, the snapshot and grant identities and the coherence findings live in the record's ``audit``, apart from the
items, exactly as the management-trace set keeps them apart.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Mapping

import development_management_trace as mt
import development_trajectory as dt
import faculty_gi_review as fgr
import historical_records as hr
import runtime_shadow_families as rsf
import test_gi_management_trace_paths as paths

ROOT = Path(__file__).resolve().parent
SET_PATH = fgr.SET_PATH
SET_ID = fgr.SET_ID
GENERATED_ON = "2026-12-19"
DECISIONS = "FD-MANDATE-02 to FD-MANDATE-05"
#: Both GI cases: the stage asks whether the mechanisms carry, so one case alone cannot answer it.
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: The clinical variables the faculty judges together. Mechanism names never appear in an item.
SHOWN = ("sbp", "map", "dbp", "hr", "respiratory_rate", "spo2", "crt_s", "hb", "lactate")
#: How often a point is kept for the chart: every minute is 120 points per variable per item.
STEP_MIN = 5

#: The review modules are LEFT OUT by the same rule the management-trace builder follows: the loader holds the pin, so naming
#: them here would make the pin and the record's own provenance impossible to settle at once.
REVIEW_MODULES = ("faculty_gi_review.py", "faculty_gi_review_ui.py")
#: This builder's own code, on top of what the paths builder already names (the live core, the live authority modules, the trace module).
GENERATING_FILES = ("development_trajectory.py", "test_gi_stage3b_set.py")
#: The ONE primitive of the runtime layer that may replay a captured input. This tool hands it to the reading layer,
#: which imports no runtime module of its own: the guards that say nothing outside the layer reaches the shadow or an
#: authority artifact keep holding, unchanged, with the new reading layer in the tree.
REPLAY = rsf._replay_trajectory


def generating_code() -> dict:
    """What generated this set, by content: everything the path builder names, plus the coherence layer and this builder."""
    named = paths.generating_code()
    excluded = sorted({*(named.get("excluded_review_modules") or ()), *REVIEW_MODULES})
    return {**named, **{name: hr.file_sha256(ROOT / name) for name in GENERATING_FILES}, "excluded_review_modules": excluded}


def _round(value: Any, places: int = 1) -> Any:
    return round(float(value), places) if isinstance(value, (int, float)) and not isinstance(value, bool) else value


def _series(trajectory: Mapping) -> dict:
    """One series per shown variable, thinned to the chart's step, always including the first and last minute."""
    rows = list(trajectory.get("minutes") or ())
    if not rows:
        return {}
    # The first and the last minute of the encounter are always kept: the chart must start where the encounter started
    # (the core's own series begin at minute 1, not at 0) and end at the boundary, never cropped to the step.
    keep = [row for row in rows if int(row["minute"]) % STEP_MIN == 0]
    if keep and keep[0]["minute"] != rows[0]["minute"]:
        keep.insert(0, rows[0])
    if keep and keep[-1]["minute"] != rows[-1]["minute"]:
        keep.append(rows[-1])
    out = {}
    for key in SHOWN:
        points = [{"minute": int(row["minute"]), "value": _round((row.get("observables") or {}).get(key), 2)}
                  for row in keep]
        if any(point["value"] is not None for point in points):
            out[key] = points
    return out


def _room(trajectory: Mapping) -> list:
    """What the room showed at each decision point: the comparison the faculty is asked to judge."""
    rows = []
    for row in trajectory.get("minutes") or ():
        visible = (row.get("legacy") or {}).get("visible")
        if not visible:
            continue
        rows.append({"minute": int(row["minute"]),
                     "room": {key: visible.get(key) for key in ("sbp", "hr", "respiratory_rate", "spo2", "crt_s", "consciousness")
                              if visible.get(key) is not None},
                     "core": {key: _round((row.get("observables") or {}).get(key), 1)
                              for key in ("sbp", "hr", "respiratory_rate", "spo2", "crt_s")
                              if (row.get("observables") or {}).get(key) is not None}})
    return rows


def _consciousness(trajectory: Mapping) -> list:
    """The two readings of consciousness AT EACH DECISION POINT: the one the room showed and the shared mechanism's.

    The shared mechanism reads every minute and the room only at a decision point, so a row per minute would be a
    table of 120 lines with one column almost empty. The comparison the stage asks for is the one the reviewer could
    have made at the bedside, so it is kept at the minutes the room spoke.
    """
    rows = []
    for row in trajectory.get("minutes") or ():
        visible = (row.get("legacy") or {}).get("visible") or {}
        if visible.get("consciousness") is None:
            continue
        rows.append({"minute": int(row["minute"]), "room": visible.get("consciousness"),
                     "shared_mechanism": (row.get("overlay") or {}).get("mental_status")})
    return rows


#: Why a step of the plan never happened, in the words of its own condition. A step is given at the FIRST decision
#: point where its condition holds; a condition that never holds leaves the order ungiven, and a step that follows an
#: ungiven one is never reached either. The runner has always recorded this (``not_reached``); the reviewer-facing
#: record has to carry it too, or a title promises an order the encounter never gave.
WHY_NOT_REACHED = {
    "hypotensive_from": ("The plan called for this order once the blood pressure was low again. From minute {value} on it was never low at a decision "
                         "point by the plan's own reading (systolic below {sbp} mmHg or mean below {mean} mmHg), so the order was never given."),
    "hypotensive_after": ("The plan called for this order {value} minutes after the step before it, once the blood pressure was low again. At no such "
                          "decision point was it low by the plan's own reading (systolic below {sbp} mmHg or mean below {mean} mmHg), so the order was never given."),
    "not_hypotensive_after": ("The plan called for this order {value} minutes after the step before it, once the blood pressure was no longer low. That "
                              "point never came, so the order was never given."),
    "after": "The plan called for this order {value} minutes after the step before it. That point never came, so the order was never given.",
    "at": "The plan called for this order at minute {value}, and it was never given.",
}
def _not_reached(path_id: str, result: Mapping) -> list:
    """Every step of the plan the encounter never took, with the order as written and why it never happened.

    The runner gives the conditions that never held (``not_given``). It is the plan's own UNGIVEN TAIL: steps are given
    in order, from the front, so what is left is always a suffix of ``PATHS[path_id]["steps"]`` and the order's text is
    read from there. The runner itself is not touched: its file digest is named in the sealed management-trace record.
    """
    pending = list(result.get("not_given") or ())
    if not pending:
        return []
    steps = list(paths.PATHS[path_id]["steps"])[-len(pending):]
    if [list(step[0]) for step in steps] != [list(when) for when in pending]:
        raise AssertionError(f"{path_id}: the steps the encounter never took are not the plan's own ungiven tail")
    rows = []
    for n, (when, text, _priority) in enumerate(steps, start=1):
        why = (WHY_NOT_REACHED[when[0]].format(value=when[1], sbp=mt.HYPOTENSION_SBP, mean=mt.HYPOTENSION_MAP) if n == 1
               else "The step before it was never given, so this one was never reached.")
        rows.append({"n": n, "order": text, "why": why})
    return rows


def _course_key(item: Mapping) -> str:
    """What a reviewer actually SEES of a course: the arrival, the actions and every series. Two scenarios with the
    same key are one recorded encounter shown under two plans."""
    return hr.digest_of({"arrival": item["arrival"], "timeline": item["timeline"], "series": item["series"],
                         "room": item["room"], "consciousness": item["consciousness"]})


def _markers(trajectory: Mapping) -> list:
    """Every intervention on the chart, by the minute it acted, in the words of the order."""
    by_minute: dict = {}
    for act in trajectory.get("interventions") or ():
        label = fgr.intervention_label(act.get("class"), act.get("order"))
        if label:
            by_minute.setdefault(int(act["minute"]), [])
            if label not in by_minute[int(act["minute"])]:
                by_minute[int(act["minute"])].append(label)
    return [{"minute": minute, "label": " + ".join(labels)} for minute, labels in sorted(by_minute.items())]


def _expected(result: Mapping) -> dict:
    """What the model says each turn should do, by turn number, from the ALREADY CERTIFIED management trace.

    It is the trace's own ``Expected (model)`` line and nothing else: no priority, no category, no provenance
    vocabulary. The faculty is asked to read it against the whole picture, which is the observed response.
    """
    out: dict = {}
    for step in (result.get("trace") or {}).get("steps") or ():
        sentences = ((step.get("expected") or {}).get("model") or {}).get("value") or ()
        text = " ".join(str(sentence) for sentence in sentences).strip()
        if text:
            out[int(step["n"])] = text
    return out


def _timeline(result: Mapping) -> list:
    """The encounter as it ran: one row per turn, with what was ordered, what became of it and what the model expects of it."""
    rows, expected = [], _expected(result)
    for index, entry in enumerate(result["entries"], start=1):
        executed = bool(entry.get("executed"))
        orders = [str(order.get("canonical") or order.get("span") or "") for order in entry.get("orders") or ()]
        rows.append({"n": index, "minute": int(entry.get("decision_time_min", 0) or 0),
                     "advance": int(entry.get("response_time_min", 0) or 0) - int(entry.get("decision_time_min", 0) or 0),
                     "action": str(entry.get("text") or ""), "result": "carried out" if executed else "not carried out",
                     "executed": executed,
                     "intervention": bool(executed and any(order.get("class") in fgr.INTERVENTION_CLASSES
                                                           for order in entry.get("orders") or ())),
                     "expected": expected.get(index, "")})
    return rows


def _overlay_rows(artifact: Mapping) -> list:
    """The shared neurologic reading the live authority ALREADY recorded, minute by minute, read HERE and handed to
    the trajectory layer. The layer itself opens no authority record: only this tool and the runtime layer do.
    """
    rows = []
    for minute in (artifact or {}).get("minutes") or ():
        overlay = dict(minute.get("consciousness_overlay") or {})
        if not overlay.get("available"):
            continue
        rows.extend(dict(row) for row in overlay.get("rows") or ())
    return rows


def build_item(case_id: str, path_id: str) -> dict:
    """One scenario: the whole clinical picture of one path on one case, with nothing of the mechanism in it."""
    path = paths.PATHS[path_id]
    result = paths.run_path(path_id, case_id)
    never_reached = _not_reached(path_id, result)
    trajectory = dt.trajectory(case_id=case_id, path_id=path_id, shadow=result["run"].enc.shadow,
                               overlay_rows=_overlay_rows(result["artifact"]), entries=result["run"].entries,
                               replay=REPLAY, given=result["given"])
    coherence = dt.coherence(trajectory)
    arrival = result["arrival"]
    first = (trajectory.get("minutes") or [{}])[0]
    item = {
        "scenario_id": fgr.scenario_id(case_id, path_id),
        "short": f"{fgr.CASE_SHORT[case_id]} · {path['short']}",
        "title": f"{fgr.CASE_TITLE[case_id]}: {path['title']}",
        "kind": fgr.KIND_CASE,
        "banner": fgr.CASE_BANNER,
        "note": fgr.CASE_NOTE,
        "context": fgr.CASE_CONTEXT[case_id],
        "baseline_facts": fgr.BASELINE_FACTS[case_id],
        "purpose": path["purpose"],
        "arrival": {"sbp": int(arrival["sbp"]), "dbp": int(arrival["dbp"]), "map": int(arrival["map"]),
                    "spo2": arrival.get("spo2"), "rr": arrival.get("respiratory_rate"), "hr": arrival.get("hr"),
                    "consciousness": arrival.get("mental_status"),
                    "hb": _round((first.get("observables") or {}).get("hb"), 1),
                    "lactate": _round((first.get("observables") or {}).get("lactate"), 1)},
        "timeline": _timeline(result),
        "series": _series(trajectory),
        "room": _room(trajectory),
        "consciousness": _consciousness(trajectory),
        "markers": _markers(trajectory),
        "boundary": {"minute": trajectory["horizon_min"], "message": fgr.BOUNDARY_MESSAGE},
        "not_reached": never_reached,
        # Filled in by ``build()``, which is the only place that sees every scenario at once.
        "same_course_as": None,
        "required": list(fgr.REQUIRED_QUESTIONS),
    }
    audit = {
        "scenario_id": item["scenario_id"], "case_id": case_id, "path_id": path_id,
        # The management meaning the path was WRITTEN with travels in the record, so the reviewer's loader never has to
        # import this tool (which reaches the engine, the authority and the core) to know it.
        "category_proposed": str(path["category"]),
        "trajectory_digest": hr.digest_of(trajectory), "coherence": coherence,
        "artifact_digest": hr.digest_of(dt.plain(result["artifact"])), "trace_digest": hr.digest_of(dt.plain(result["trace"])),
        "steps_given": trajectory["steps_given"], "steps_not_reached": [dict(row) for row in never_reached], "variables": trajectory["variables"],
        "mechanism_minutes": [{"minute": row["minute"], "mechanism": row.get("mechanism"), "state": row.get("state")}
                              for row in trajectory["minutes"] if int(row["minute"]) % STEP_MIN == 0],
    }
    return {"item": item, "audit": audit}


def build() -> dict:
    """The whole set: every path on every case, with the audit and the coherence summary kept apart from the items."""
    built = [build_item(case_id, path_id) for case_id in CASES for path_id in paths.PATH_IDS]
    items = [entry["item"] for entry in built]
    audits = [entry["audit"] for entry in built]
    first_of: dict = {}
    for item in items:
        first = first_of.setdefault(_course_key(item), item["scenario_id"])
        item["same_course_as"] = None if first == item["scenario_id"] else first
    coherences = [entry["audit"]["coherence"] for entry in built]
    body = {
        "record_type": fgr.SET_TYPE, "version": "P3-564", "set_id": SET_ID, "decision_reference": DECISIONS,
        "statement": ("The ten reviewed management paths of the upper GI bleed, on both cases, recorded as ONE clinical picture: pressure, heart rate, "
                      "respiratory rate, saturation, capillary refill, consciousness, haemoglobin and lactate together, with the interventions marked "
                      "and with what the room showed beside them. No new physiology, no parameter chosen, no authority widened."),
        "what_it_is": fgr.WHAT_IT_IS,
        "order": [{"scenario_id": item["scenario_id"], "short": item["short"]} for item in items],
        "items": items,
        "limitations": list(fgr.LIMITATIONS),
        "audit": {"generated_on": GENERATED_ON, "cases": list(CASES), "paths": list(paths.PATH_IDS),
                  "scenarios": audits, "coherence_summary": dt.divergence_summary(coherences),
                  "layer_version": dt.LAYER_VERSION},
    }
    # A newer representation is a SUCCESSOR record: it names the one it succeeds and that file's digest, and the first
    # one stays where it is, byte for byte (FD-RECORD-01..04). Nothing is edited in place.
    # The record this one SUCCEEDS is the newest stored representation, not the first: the chain is first ->
    # successor 1 -> successor 2, and each link names the one before it with that file's digest.
    previous = fgr.PREVIOUS_SET_PATH if fgr.PREVIOUS_SET_PATH.exists() else fgr.FIRST_SET_PATH
    supersedes = ({"record": previous.name, "file_sha256": hr.file_sha256(previous)} if previous != SET_PATH and previous.exists() else None)
    body["provenance"] = hr.provenance(record_id=SET_ID, generating_code=generating_code(), generated_on=GENERATED_ON,
                                       source_data={"paths": list(paths.PATH_IDS), "cases": list(CASES),
                                                    "step_min": STEP_MIN, "shown": list(SHOWN)},
                                       supersedes=supersedes)
    return hr.seal(body)


def write_all() -> dict:
    return {str(SET_PATH.relative_to(ROOT)): hr.write(SET_PATH, build())}


def reproduce() -> dict:
    return build()


if __name__ == "__main__":                                              # pragma: no cover - the tool's own entry point
    print(json.dumps(write_all(), indent=1))
    sys.exit(0)
