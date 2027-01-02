"""Opt-in handoff on the ordinary learner page, not the faculty lab.

Exactly the actual generated arrival and the page's validated bundle enter the
transaction. No second patient, no string re-parsing, no post-legacy repaint.
This environment cannot coexist with the public demo, a pilot, a certification
preview or a separate authority mode. A failed or lost session never falls back.
"""
from copy import deepcopy
from hashlib import sha256
import json
import os

from laboratory_route.collection import CollectionRefused
from laboratory_route.encounter import DevelopmentEncounter

FLAG = "MRS_GI_ORDINARY_DEVELOPMENT"
CONGESTION_FLAG = "MRS_GI_CONGESTION_WITNESS"
ASSISTED_FLAG = "MRS_GI_ASSISTED_DELIVERY"
ASSISTED_REPLAY_VERSION = "GI_RECEIPT_REPLAY_V8_FROZEN_SCOPE"
MARK = "common_core_gi_development"
SESSION = "_gi_ordinary_core_route"
VERSION = "GI_ORDINARY_DEVELOPMENT_V1"
CHECKPOINT = "common_core_gi_replay"
REPLAY_VERSION = "GI_RECEIPT_REPLAY_V4"
# The page may append its own order/trace metadata outside the engine. These
# are the engine's transaction-owned regions, not UI state.
REGIONS = ("engine_family", "sim_time", "case_id", "variant_id", "family_state",
           "observable", "hidden", "treatments", "diagnostics", "diagnostic_history", "encounter_spec")

# Immutable scope for this development milestone: the original 19 state
# observables plus the five original specimen fields. A logistical,
# authored or unknown field stays in the denominator.
FROZEN_OBSERVABLES = (
    "sbp", "dbp", "map", "hr", "spo2", "respiratory_rate", "crt",
    "temperature_c", "glucose_mg_dl", "pain_score", "respiratory_support",
    "work_of_breathing", "extremities", "mental_status", "peripheral_perfusion",
    "rhythm", "discomfort", "pulse_present", "visual",
)
FROZEN_LABORATORY = (
    "hemoglobin.hemoglobin_g_dl", "lactate.lactate_mmol_l", "vbg.ph",
    "vbg.pco2_mm_hg", "vbg.bicarbonate_mmol_l",
)


def requested(state):
    return state.get("engine_family") == "gi_bleed" and (
        bool(os.environ.get(FLAG, "").strip()) or MARK in state or CHECKPOINT in state)


def require_configuration(*, account, on_cloud, in_secrets=False):
    import candidate_lab
    conflict = (*candidate_lab.AUTHORITY_FLAGS, *candidate_lab.PILOT_FLAGS,
                *candidate_lab.OTHER_ENVIRONMENTS, candidate_lab.FLAG,
                candidate_lab.CERTIFICATION_PREVIEW_FLAG, candidate_lab.SHADOW_FLAG)
    if (os.environ.get(FLAG) != "on" or on_cloud or in_secrets
            or os.environ.get("MRS_OFFLINE_CASES") != "1" or not account
            or any(os.environ.get(key, "").strip() not in ("", "off") for key in conflict)):
        raise CollectionRefused("GI_ORDINARY_DEVELOPMENT_CONFIGURATION_REFUSED")



def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(value):
    return sha256(_canonical(value).encode()).hexdigest()


def _regions(state):
    return {k: state.get(k) for k in REGIONS}


def assisted_configuration(state):
    """Only server-authored, case-scoped development witnesses can enter.

    An order, browser form, checkpoint or device prescription cannot populate
    this configuration. Missing declarations never infer delivered breaths.
    """
    raw = os.environ.get(ASSISTED_FLAG)
    # The ordinary development route always uses the explicit boundary.
    # An empty witness enables no intervention or organ coefficient. It
    # prevents a return to the inherited effort, pain and medication clocks.
    empty = {"delivered": {}, "withdrawals": {}}
    if raw is None:
        return empty
    try:
        cases = json.loads(raw)
        if not isinstance(cases, dict):
            raise ValueError("expected case mapping")
        case = state["encounter_spec"]["variant_id"]
        declaration = cases.get(case)
        if declaration is not None and (not isinstance(declaration, dict)
                or not {"delivered", "withdrawals"} <= set(declaration) <= {"delivered", "withdrawals", "pharmacology", "organ_models"}
                or not all(isinstance(v, dict) for v in declaration.values())):
            raise ValueError("expected delivered and withdrawals mappings")
        if declaration is not None:
            thermal = declaration.get("organ_models", {}).get("thermal")
            if thermal is not None and (thermal.get("arrival_c") != state["encounter_spec"]["clinical_case"]["observable"].get("temperature_c")
                    or (state.get("sim_time") == 0 and thermal.get("arrival_c") != state["observable"].get("temperature_c"))):
                raise ValueError("thermal arrival does not match the authored patient")
        return deepcopy(declaration) if declaration is not None else empty
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        raise CollectionRefused("GI_ORDINARY_ASSISTED_CONFIGURATION_INVALID") from exc


def _new_route(state, identity, witness, assisted=None):
    case = state["encounter_spec"]["variant_id"]
    current = DevelopmentEncounter(case, generation=identity, bound_tone=True,
                                   core_source_control=True, require_certified=True,
                                   core_hb_minute=True, core_gas_panel=True,
                                   application_state=state, congestion_witness=witness, venous_witness="AUTHORED_PAIR_LINEAR",
                                   assisted_delivery=assisted)
    current._ordinary_replay = {
        "version": ASSISTED_REPLAY_VERSION if assisted is not None else REPLAY_VERSION,
        "generation": identity, "witness": witness,
        **({"assisted_delivery": deepcopy(assisted)} if assisted is not None else {}),
        "arrival": json.loads(_canonical(state)),
        "lineage": list(current._lineage),
        "adapter": current.shadow.runner.adapter.version,
        "venous_witness": "AUTHORED_PAIR_LINEAR", "turns": [],
    }
    return current


def _proof(current, entry):
    return {"state": _digest(_regions(current.state)),
            "receipts": _digest({k: entry.get(k) for k in (
                "action_summaries", "development_source_control", "development_hb_minutes",
                "development_core_surface", "development_laboratory")}),
            "specimens": _digest(current.specimens),
            "minute": current.state["sim_time"]}


def _perform(current, event):
    if event["kind"] == "bundle" and set(event) == {"kind", "parsed", "tagged"}:
        return current.execute_parsed(event["parsed"], event["tagged"])
    if event["kind"] == "activity" and set(event) == {"kind", "label", "minutes"}:
        return current.activity(event["label"], event["minutes"])
    raise CollectionRefused("GI_ORDINARY_REPLAY_EVENT_INVALID")


def _restore(state, identity, witness, assisted=None):
    # Only committed event receipts are replayed through the identical port.
    # No pickle, no client code, no second physiology, no legacy replay.
    saved = state.get(CHECKPOINT)
    try:
        if (not isinstance(saved, dict) or saved.get("version") != (ASSISTED_REPLAY_VERSION if assisted is not None else REPLAY_VERSION)
                or saved.get("generation") != identity or saved.get("witness") != witness
                or not isinstance(saved.get("turns"), list) or not saved["turns"]):
            raise CollectionRefused("GI_ORDINARY_CANNOT_REOPEN_TREATED_OR_RESUMED_ATTEMPT")
        arrival = deepcopy(saved["arrival"])
        if (arrival.get("sim_time") != 0 or MARK in arrival or CHECKPOINT in arrival
                or arrival.get("engine_family") != "gi_bleed"):
            raise CollectionRefused("GI_ORDINARY_REPLAY_ARRIVAL_INVALID")
        current = _new_route(arrival, identity, witness, assisted)
        fresh = current._ordinary_replay
        if any(_canonical(fresh[k]) != _canonical(saved[k]) for k in fresh if k != "turns"):
            raise CollectionRefused("GI_ORDINARY_REPLAY_LINEAGE_OR_CONFIGURATION_CHANGED")
        for record in saved["turns"]:
            entry = _perform(current, record["event"])
            if _proof(current, entry) != record["proof"]:
                raise CollectionRefused("GI_ORDINARY_REPLAY_RECEIPT_MISMATCH")
            fresh["turns"].append(deepcopy(record))
        if _digest(_regions(current.state)) != _digest(_regions(state)):
            raise CollectionRefused("GI_ORDINARY_REPLAY_STATE_MISMATCH")
        current.encounter.state = deepcopy(state)
        return current
    except CollectionRefused:
        raise
    except Exception as exc:
        raise CollectionRefused("GI_ORDINARY_REPLAY_INVALID_OR_UNAVAILABLE") from exc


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
    assisted = assisted_configuration(state)
    if current is not None and current._ordinary_replay.get("assisted_delivery") != assisted:
        raise CollectionRefused("GI_ORDINARY_ASSISTED_WITNESS_CHANGED")
    if current is not None and current.congestion_witness != witness:
        raise CollectionRefused("GI_ORDINARY_CONGESTION_WITNESS_CHANGED")
    if current is None:
        if marker is not None:
            if marker != {"version": VERSION, "generation": identity}:
                raise CollectionRefused("GI_ORDINARY_ATTEMPT_MARKER_MISMATCH")
            current = _restore(state, identity, witness, assisted)
        elif state.get("sim_time") != 0 or CHECKPOINT in state:
            raise CollectionRefused("GI_ORDINARY_CANNOT_REOPEN_TREATED_OR_RESUMED_ATTEMPT")
        else:
            current = _new_route(state, identity, witness, assisted)
        # Install nothing until the complete replay and final state match.
        live[SESSION] = current
    elif marker != {"version": VERSION, "generation": identity}:
        raise CollectionRefused("GI_ORDINARY_ATTEMPT_MARKER_MISMATCH")
    if marker is not None and _digest(state.get(CHECKPOINT)) != _digest(current._ordinary_replay):
        raise CollectionRefused("GI_ORDINARY_REPLAY_CHECKPOINT_CHANGED")
    if current.halted:
        raise CollectionRefused("GI_ORDINARY_ATTEMPT_HALTED")
    if _digest(_regions(state)) != _digest(_regions(current.state)):
        raise CollectionRefused("GI_ORDINARY_ENGINE_STATE_CHANGED_OUTSIDE_PORT")
    # Retain current UI metadata, while all engine regions have been checked.
    current.encounter.state = deepcopy(state)
    return current


def frozen_scope_evidence(state, entry, specimens):
    """Measured ownership, not a new authority grant or closure verdict.

    Only values matching actual current surface/specimen receipts count as
    direct core readings. In particular, a refusal/unknown is not a value.
    The historical denominator never shrinks.
    """
    from laboratory_route.surface import OBSERVABLE_FIELDS, explicit_observation_projection
    from laboratory_route.organ import reconcile_unmodeled

    o = state["observable"]
    minute = state["sim_time"]
    proof = next((p for p in reversed(entry.get("development_core_surface", ()))
                  if p.get("minute") == minute), None)
    fields = proof["fields"] if proof else {}
    rows = {k: {"status": "NOT_VERIFIED_THIS_TURN"} for k in FROZEN_OBSERVABLES}
    for key, source in OBSERVABLE_FIELDS.items():
        if source in fields and o.get(key) is not None and o.get(key) == fields[source]:
            rows[key] = {"status": "DIRECT_CORE_RECEIPT", "state_digest": proof["state_digest"]}
    # Audit the actual projection, not merely the presence of a receipt.
    # No observation is upgraded to a direct physiological result.
    if proof and fields.get("respiratory_coordinates") is not None:
        expected = explicit_observation_projection(state, fields)
        statuses = {
            "pulse_present": "CORE_PULSE_GUARD_PRESENT_ONLY",
            "extremities": "CORE_CRT_WITH_AUTHORED_ARRIVAL_MAPPING",
            "peripheral_perfusion": "CORE_CRT_WITH_AUTHORED_ARRIVAL_MAPPING",
            "respiratory_support": "EXECUTED_SUPPORT_LOGISTICS",
            "visual": "AUTHORED_OR_PARTIAL_VISUAL_MAPPING",
            "pain_score": "OBSERVATION_NOT_INFERRED_FROM_CORE",
            "discomfort": "OBSERVATION_NOT_INFERRED_FROM_CORE",
            "work_of_breathing": "OBSERVATION_NOT_INFERRED_FROM_CORE",
        }
        for key, value in expected.items():
            if o.get(key) == value and (value is not None or key not in o):
                rows[key] = {"status": statuses[key], "state_digest": proof["state_digest"],
                             "value": deepcopy(value)}
        thermal = (fields.get("organ_models") or {}).get("thermal")
        if thermal and o.get("temperature_c") == round(thermal["temperature_c"], 1):
            rows["temperature_c"] = {"status": "DIRECT_CORE_RECEIPT", "state_digest": proof["state_digest"]}
        elif thermal is None:
            try:
                reconcile_unmodeled(state, fields)
            except CollectionRefused:
                pass
            else:
                rows["temperature_c"] = {"status": "AUTHORED_ARRIVAL_ONLY",
                                          "value": o.get("temperature_c")}
    # The result visible now must be the actual released specimen, not a
    # late read of the patient's current value or an arrival investigation.
    for composite in FROZEN_LABORATORY:
        study, field = composite.split(".")
        current = state.get("diagnostics", {}).get(study)
        matches = [r for r in specimens.values()
                   if r.get("diagnostic_type") == study and r.get("released_at_min") is not None
                   and r.get("released_result") == current
                   and current is not None and current.get(field) is not None
                   and r["sample_result"].get(field) == current[field]]
        if len(matches) == 1:
            rows[composite] = {"status": "DIRECT_CORE_RECEIPT",
                               "state_digest": matches[0]["collection"]["state_digest"],
                               "specimen_id": matches[0]["specimen_id"]}
        else:
            rows[composite] = {"status": "NO_UNAMBIGUOUS_RELEASED_CORE_SPECIMEN"}
    return {
        "denominator": len(FROZEN_OBSERVABLES) + len(FROZEN_LABORATORY),
        "verified_direct_core_receipts": sum(r["status"] == "DIRECT_CORE_RECEIPT" for r in rows.values()),
        "verified_source_boundaries": sum(r["status"] not in
            ("NOT_VERIFIED_THIS_TURN", "NO_UNAMBIGUOUS_RELEASED_CORE_SPECIMEN") for r in rows.values()),
        "unverified_fields": [k for k, r in rows.items() if r["status"] in
            ("NOT_VERIFIED_THIS_TURN", "NO_UNAMBIGUOUS_RELEASED_CORE_SPECIMEN")],
        "fields": rows,
        "clinical_validation": False,
    }


def publish(state, current, entry, event):
    checkpoint = deepcopy(current._ordinary_replay)
    checkpoint["turns"].append({"event": json.loads(_canonical(event)), "proof": _proof(current, entry)})
    current._ordinary_replay = checkpoint
    committed = deepcopy(current.state)
    committed[CHECKPOINT] = deepcopy(checkpoint)
    committed[MARK] = {"version": VERSION, "generation": current.generation}
    evidence = {
        "status": VERSION, "generation": current.generation,
        "surface": deepcopy(entry.get("development_core_surface", [])),
        "minute_receipts": deepcopy(entry.get("development_hb_minutes", [])),
        "specimens": deepcopy(entry.get("development_laboratory", {})),
        "source_control": deepcopy(entry.get("development_source_control", [])),
        "arrival_model": deepcopy(current.arrival_model),
        "frozen_scope": frozen_scope_evidence(committed, entry, current.specimens),
        "clinical_validation": False,
    }
    current.encounter.state[MARK] = deepcopy(committed[MARK])
    current.encounter.state[CHECKPOINT] = deepcopy(checkpoint)
    state.clear()
    state.update(committed)
    return evidence


def execute(state, live, parsed, tagged_actions, **configuration):
    current = route(state, live, **configuration)
    event = {"kind": "bundle", "parsed": deepcopy(parsed), "tagged": deepcopy(tagged_actions)}
    entry = _perform(current, event)
    result = deepcopy(entry["application_result"])
    result["common_core_development"] = publish(state, current, entry, event)
    return result


def activity(state, live, label, minutes, **configuration):
    current = route(state, live, **configuration)
    event = {"kind": "activity", "label": label, "minutes": minutes}
    entry = _perform(current, event)
    return {"elapsed_min": entry["elapsed_min"], "action_summaries": entry["action_summaries"],
            "common_core_development": publish(state, current, entry, event)}


def examination_finding(state, region):
    """Never reuse a negative arrival lung examination after modeled congestion."""
    from family_engine import examination_finding as original
    coordinates = state.get("family_state", {}).get("common_core_congestion") or {}
    if (MARK in state and region == "Respiratory"
            and coordinates.get("legacy_overload_authority") is False
            and coordinates.get("lung_water", 0) > 0):
        return "Current lung auscultation findings not determined by the experimental model."
    return original(state, region)
