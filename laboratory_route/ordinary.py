"""Opt-in handoff on the ordinary learner page, not the faculty lab.

Exactly the actual generated arrival and the page's validated bundle enter the
transaction. No second patient, no string re-parsing, no post-legacy repaint.
This environment cannot coexist with the public demo, a pilot, a certification
preview or a separate authority mode. A failed or lost session never falls back.
"""
from copy import deepcopy
import os

from laboratory_route.collection import CollectionRefused
from laboratory_route.encounter import DevelopmentEncounter

FLAG = "MRS_GI_ORDINARY_DEVELOPMENT"
CONGESTION_FLAG = "MRS_GI_CONGESTION_WITNESS"
MARK = "common_core_gi_development"
SESSION = "_gi_ordinary_core_route"
VERSION = "GI_ORDINARY_DEVELOPMENT_V1"
# The page may append its own order/trace metadata outside the engine. These
# are the engine's transaction-owned regions, not UI state.
REGIONS = ("engine_family", "sim_time", "case_id", "variant_id", "family_state",
           "observable", "hidden", "treatments", "diagnostics", "diagnostic_history")


def requested(state):
    return state.get("engine_family") == "gi_bleed" and (
        bool(os.environ.get(FLAG, "").strip()) or MARK in state)


def require_configuration(*, account, on_cloud, in_secrets=False):
    import candidate_lab
    conflict = (*candidate_lab.AUTHORITY_FLAGS, *candidate_lab.PILOT_FLAGS,
                *candidate_lab.OTHER_ENVIRONMENTS, candidate_lab.FLAG,
                candidate_lab.CERTIFICATION_PREVIEW_FLAG, candidate_lab.SHADOW_FLAG)
    if (os.environ.get(FLAG) != "on" or on_cloud or in_secrets
            or os.environ.get("MRS_OFFLINE_CASES") != "1" or not account
            or any(os.environ.get(key, "").strip() not in ("", "off") for key in conflict)):
        raise CollectionRefused("GI_ORDINARY_DEVELOPMENT_CONFIGURATION_REFUSED")


def route(state, live, *, generation, account, on_cloud=False, in_secrets=False):
    require_configuration(account=account, on_cloud=on_cloud, in_secrets=in_secrets)
    if not generation:
        raise CollectionRefused("GI_ORDINARY_REQUIRES_ATTEMPT_IDENTITY")
    identity = str(generation)
    current = live.get(SESSION)
    if current is not None and current.generation != identity:
        current = None
    marker = state.get(MARK)
    witness = os.environ.get(CONGESTION_FLAG, "REFERENCE")
    if witness not in ("REFERENCE", "LOW_RESERVE", "LOW_RESERVE_EARLY_KNEE"):
        raise CollectionRefused("GI_ORDINARY_CONGESTION_WITNESS_INVALID")
    if current is not None and current.congestion_witness != witness:
        raise CollectionRefused("GI_ORDINARY_CONGESTION_WITNESS_CHANGED")
    if current is None:
        if marker is not None or state.get("sim_time") != 0:
            raise CollectionRefused("GI_ORDINARY_CANNOT_REOPEN_TREATED_OR_RESUMED_ATTEMPT")
        case = state["encounter_spec"]["variant_id"]
        current = DevelopmentEncounter(case, generation=identity, bound_tone=True,
                                       core_source_control=True, require_certified=True,
                                       core_hb_minute=True, core_gas_panel=True,
                                       application_state=state, congestion_witness=witness)
        live[SESSION] = current
    elif marker != {"version": VERSION, "generation": identity}:
        raise CollectionRefused("GI_ORDINARY_ATTEMPT_MARKER_MISMATCH")
    if current.halted:
        raise CollectionRefused("GI_ORDINARY_ATTEMPT_HALTED")
    if any(state.get(k) != current.state.get(k) for k in REGIONS):
        raise CollectionRefused("GI_ORDINARY_ENGINE_STATE_CHANGED_OUTSIDE_PORT")
    # Retain current UI metadata, while all engine regions have been checked.
    current.encounter.state = deepcopy(state)
    return current


def publish(state, current, entry):
    committed = deepcopy(current.state)
    committed[MARK] = {"version": VERSION, "generation": current.generation}
    evidence = {
        "status": VERSION, "generation": current.generation,
        "surface": deepcopy(entry.get("development_core_surface", [])),
        "minute_receipts": deepcopy(entry.get("development_hb_minutes", [])),
        "specimens": deepcopy(entry.get("development_laboratory", {})),
        "source_control": deepcopy(entry.get("development_source_control", [])),
        "arrival_model": deepcopy(current.arrival_model),
        "clinical_validation": False,
    }
    current.encounter.state[MARK] = deepcopy(committed[MARK])
    state.clear()
    state.update(committed)
    return evidence


def execute(state, live, parsed, tagged_actions, **configuration):
    current = route(state, live, **configuration)
    entry = current.execute_parsed(parsed, tagged_actions)
    result = deepcopy(entry["application_result"])
    result["common_core_development"] = publish(state, current, entry)
    return result


def activity(state, live, label, minutes, **configuration):
    current = route(state, live, **configuration)
    entry = current.activity(label, minutes)
    return {"elapsed_min": entry["elapsed_min"], "action_summaries": entry["action_summaries"],
            "common_core_development": publish(state, current, entry)}


def examination_finding(state, region):
    """Never reuse a negative arrival lung examination after modeled congestion."""
    from family_engine import examination_finding as original
    coordinates = state.get("family_state", {}).get("common_core_congestion") or {}
    if (MARK in state and region == "Respiratory"
            and coordinates.get("legacy_overload_authority") is False
            and coordinates.get("lung_water", 0) > 0):
        return "Current lung auscultation findings not determined by the experimental model."
    return original(state, region)
