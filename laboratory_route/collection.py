"""Development-only collector for GI: one specimen, one source, one clock.

This is the proposed collection seam for a future declared succession of the
sealed family engine. It deliberately does NOT install itself in that engine,
issue a grant, or change runtime configuration. A caller supplies the existing
shadow session and the original collector for unrelated studies. Owned GI
measurements never call the original collector, even on failure.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping

import laboratory_route as route


class CollectionRefused(RuntimeError):
    """An opted-in collection cannot produce a trustworthy specimen."""


OWNED = {
    "hemoglobin": "hemoglobin_g_dl",
    "basic_labs": "hemoglobin_g_dl",
    "lactate": "lactate_mmol_l",
}
# The gas panel must remain internally coherent; a PaCO2-only substitution
# would leave pH and bicarbonate coming from a different physiological source.
UNRESOLVED_GAS = frozenset({"abg", "vbg"})


def _exact_minute(state: Mapping, session: Any, generation: Any):
    minute = state.get("sim_time")
    if type(minute) is not int or minute < 0:
        raise CollectionRefused("INVALID_COLLECTION_MINUTE")
    if session is None or getattr(session, "family", None) != "gi_bleed":
        raise CollectionRefused("NO_GI_CORE_SESSION")
    if not session.is_for(state, generation=generation):
        raise CollectionRefused("CORE_SESSION_BELONGS_TO_ANOTHER_ENCOUNTER")
    if session.failures or session.gaps:
        raise CollectionRefused("CORE_SESSION_HAS_UNRESOLVED_GAPS")
    if not session.generation or generation is None:
        raise CollectionRefused("MISSING_ATTEMPT_IDENTITY")
    runner = session.runner
    if runner is None or runner.minutes_done != minute:
        raise CollectionRefused("CORE_NOT_AT_COLLECTION_MINUTE")
    rows = session.minutes
    # The live runner records minutes 1..n, not the immutable arrival (0).
    matches = [row for row in rows if row.minute == minute]
    if (minute == 0 and rows) or (minute > 0 and len(matches) != 1):
        raise CollectionRefused("AMBIGUOUS_COLLECTION_MINUTE")
    if not session.encounter_id:
        raise CollectionRefused("MISSING_CORE_PROVENANCE")
    # The shadow supplies its existing immutable replay primitive. We do not
    # construct another profile or infer a treatment from the legacy state.
    try:
        captured = runner.replay_input()
        if captured is None:
            raise CollectionRefused("MISSING_CORE_REPLAY_INPUT")
        trajectory, _, _ = session.replay_primitive()(captured.to_dict()["scenario"])
        if len(trajectory.states) != minute + 1:
            raise CollectionRefused("CORE_REPLAY_WRONG_HORIZON")
        core_state = trajectory.states[minute]
        digest = core_state.digest()
        derived = trajectory.derived()[minute].to_dict()
    except CollectionRefused:
        raise
    except Exception as exc:
        raise CollectionRefused("CORE_REPLAY_UNAVAILABLE") from exc
    if session.failures or session.gaps or runner.failures or runner.gaps:
        raise CollectionRefused("CORE_SESSION_HAS_UNRESOLVED_GAPS")
    if matches and (digest != matches[0].state_digest or derived != dict(matches[0].derived)):
        raise CollectionRefused("CORE_REPLAY_DISAGREES_WITH_RECORDED_MINUTE")
    return minute, core_state, derived, digest


def collect(state: dict, diagnostic: str, duration: int, *, session: Any,
            generation: Any, original: Any) -> dict:
    """Collect a GI specimen without reading the legacy owned measurement.

    Called at the existing collection boundary, on the same private collection
    copy as the original function. Return the original diagnostic summary
    schema; the caller's scheduling and release machinery owns availability.
    The extra summary metadata identifies the exact specimen source, not a
    clinical judgment. Knowledge is explicitly unknown until a decision sees it.

    Other families and unrelated studies follow the unmodified collector. Blood
    gases are *not* transferred: their entire coupled panel remains legacy and
    this boundary reports that limitation in the summary.
    """
    if state.get("engine_family") != "gi_bleed" or diagnostic not in OWNED:
        summary = original(state, diagnostic, duration)
        if state.get("engine_family") == "gi_bleed" and diagnostic in UNRESOLVED_GAS:
            summary["common_core_collection"] = {"status": "NOT_TRANSFERRED_COUPLED_GAS_PANEL"}
        return summary
    if type(duration) is not int or duration < 0:
        raise CollectionRefused("INVALID_RESULT_DELAY")
    minute, core_state, derived, digest = _exact_minute(state, session, generation)
    field = OWNED[diagnostic]
    if field == "hemoglobin_g_dl":
        value = core_state.hb
    else:
        value = derived.get("lactate")
    if isinstance(value, bool) or value is None:
        raise CollectionRefused(f"CORE_VALUE_UNAVAILABLE: {field}")
    try:
        reading = route.reading(field, value=value, drawn_at_min=minute,
                                available_at_min=minute + duration,
                                known_at_min=None, engine="common_core")
    except route.LaboratoryRouteRefused as exc:
        raise CollectionRefused(f"CORE_VALUE_INVALID: {field}") from exc
    displayed = reading[route.PHYSIOLOGICAL_TRUTH]["value"]
    # Reuse the authored panel for the quantities outside the transferred
    # domain. Calling _diagnostic first would recalculate the owned quantity.
    case = state["encounter_spec"]["clinical_case"]
    result = deepcopy(case["investigations"][diagnostic]["result"])
    if diagnostic == "lactate":
        result = {field: displayed, "report": f"Lactate {displayed:g} mmol/L"}
    elif diagnostic == "hemoglobin":
        result[field] = displayed
        result["report"] = f"Hemoglobin {displayed:.1f} g/dL."
    else:
        result[field] = displayed
        result.pop("report", None)
        if "glucose_mg_dl" in result:
            result["glucose_mg_dl"] = state["observable"]["glucose_mg_dl"]
        import observation_consistency
        observation_consistency.lab_follows_state(state, diagnostic, result)
    result["collected_at_min"] = minute
    result["time_min"] = minute
    # Same two writes as the original collector; never write physiology.
    state["diagnostics"][diagnostic] = deepcopy(result)
    state["diagnostic_history"].append({"diagnostic_type": diagnostic, "result": deepcopy(result)})
    return {"type": "diagnostic", "diagnostic_type": diagnostic, "result": result,
            "duration_min": duration, "common_core_collection": {
                "status": "DEVELOPMENT_SPECIMEN_NOT_A_RUNTIME_GRANT",
                "encounter_id": session.encounter_id, "generation": session.generation,
                "state_digest": digest, "reading": reading,
            }}
