"""Development-only collector for GI: one specimen, one source, one clock.

This is the proposed collection seam for a future declared succession of the
sealed family engine. It deliberately does NOT install itself in that engine,
issue a grant, or change runtime configuration. A caller supplies the existing
shadow session and the original collector for unrelated studies. Owned GI
measurements never call the original collector, even on failure.
"""
from __future__ import annotations

from copy import deepcopy
import math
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


def owned_studies(session):
    adapter = getattr(getattr(session, "runner", None), "adapter", None)
    return {**OWNED, **({"abg": "paco2_mm_hg"} if getattr(adapter, "acid_base_declared", False) else {}),
            **({"vbg": "pco2_mm_hg"} if getattr(session, "_gi_venous_witness", None) == "AUTHORED_PAIR_LINEAR" else {})}



def classify_gaps(session, *, allow_unsettled=False):
    """Retain raw mapping gaps; distinguish receipt-proven observation logistics.

    The sealed monitoring order says that the monitor watches and treats
    nothing. This is the only noncontributor acknowledged here. A matching
    executed receipt and identity are mandatory; no physiological gap can
    take this route. No mutation to either gap list or shadow is performed.
    """
    gaps = []
    for item in (*session.gaps, *(getattr(getattr(session, "runner", None), "gaps", ()) or ())):
        if item not in gaps:
            gaps.append(item)
    acknowledged, unresolved = [], []
    mirrors = list(getattr(session, "mirrored", ()))
    declared = []
    catheter = []
    renal = "renal" in (getattr(getattr(getattr(session, "runner", None), "adapter", None),
                                "organ_parameters", None) or {})
    for gap in gaps:
        event = [m for m in mirrors if m.order_id == gap.get("order_id")]
        if (renal and gap.get("kind") == "urinary_catheter"
                and gap.get("why") == "no core intervention for this order type yet"
                and len(event) == 1 and event[0].kind == "urinary_catheter"):
            catheter.append(gap)
            continue
        if (gap.get("kind") != "monitoring"
                or gap.get("why") != "no core intervention for this order type yet"
                or len(event) != 1 or event[0].kind != "monitoring"):
            unresolved.append(gap)
        else:
            declared.append(gap)
    # The shadow deduplicates gaps by kind/reason. Check every receipt, not
    # only the first monitoring order whose ID survived that deduplication.
    if declared:
        gap = declared[0]
        from family_engine import _SUPPORT_ORDERS
        name, done, minutes, note = _SUPPORT_ORDERS["monitoring"]
        if note != "The monitor watches the patient and treats nothing.":
            return [], [*unresolved, *declared]
        for m in (event for event in mirrors if event.kind == "monitoring"):
            settled_identity = bool(m.ledger_order_id) and m.action.get("_order_id") == m.ledger_order_id
            provisional_identity = (allow_unsettled and m.ledger_order_id is None
                                    and m.action.get("_order_id") is None
                                    and m.order_id.endswith("-monitoring") and bool(m.submission_id))
            operation = m.action.get("operation")
            valid_label = (m.receipt.get("label") in (f"{name} {done}", f"{name} already in place; not repeated")
                           if operation == "start" else m.receipt.get("label") == f"{name} removed")
            if (m.action.get("type") != "monitoring" or m.receipt.get("type") != "monitoring"
                    or not (settled_identity or provisional_identity) or operation not in ("start", "stop")
                    or m.receipt.get("operation") != operation or not valid_label
                    or type(m.receipt.get("duration_min")) is not int
                    or m.receipt["duration_min"] not in (0, minutes)):
                unresolved.append({**gap, "order_id": m.order_id,
                                   "why": "monitoring receipt could not prove observation-only execution"})
                continue
            acknowledged.append({"raw_gap": dict(gap), "shadow_order_id": m.order_id,
                                 "ledger_order_id": m.ledger_order_id,
                                 "executed_at_min": m.minute, "receipt": dict(m.receipt),
                                 "classification": "OBSERVATION_LOGISTICS_NO_PHYSIOLOGICAL_CONTRIBUTOR"})
    # A catheter measures the newly owned output; it is never a renal
    # intervention. Only acknowledge the exact settled placement/removal.
    if catheter:
        from family_engine import _SUPPORT_ORDERS
        name, done, minutes, note = _SUPPORT_ORDERS["urinary_catheter"]
        if note != "Urine is collected and measured from now on; the catheter does not make any.":
            return acknowledged, [*unresolved, *catheter]
        gap = catheter[0]
        for m in (event for event in mirrors if event.kind == "urinary_catheter"):
            op = m.action.get("operation")
            labels = ((f"{name} {done}", f"{name} already in place; not repeated") if op == "start"
                      else (f"{name} removed",))
            if (not m.ledger_order_id or m.action.get("_order_id") != m.ledger_order_id
                    or m.action.get("type") != "urinary_catheter" or op not in ("start", "stop")
                    or m.receipt.get("type") != "urinary_catheter" or m.receipt.get("operation") != op
                    or m.receipt.get("label") not in labels
                    or type(m.receipt.get("duration_min")) is not int
                    or m.receipt["duration_min"] not in (0, minutes)):
                unresolved.append({**gap, "order_id": m.order_id,
                                  "why": "catheter receipt could not prove observation-only execution"})
                continue
            acknowledged.append({"raw_gap": dict(gap), "shadow_order_id": m.order_id,
                "ledger_order_id": m.ledger_order_id, "executed_at_min": m.minute,
                "receipt": dict(m.receipt),
                "classification": "OBSERVATION_LOGISTICS_NO_PHYSIOLOGICAL_CONTRIBUTOR"})
    return acknowledged, unresolved


def _exact_minute(state: Mapping, session: Any, generation: Any, *, allow_unsettled=False):
    minute = state.get("sim_time")
    if type(minute) is not int or minute < 0:
        raise CollectionRefused("INVALID_COLLECTION_MINUTE")
    if session is None or getattr(session, "family", None) != "gi_bleed":
        raise CollectionRefused("NO_GI_CORE_SESSION")
    if not session.is_for(state, generation=generation):
        raise CollectionRefused("CORE_SESSION_BELONGS_TO_ANOTHER_ENCOUNTER")
    if session.failures or classify_gaps(session, allow_unsettled=allow_unsettled)[1]:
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
    if session.failures or runner.failures or classify_gaps(session, allow_unsettled=allow_unsettled)[1]:
        raise CollectionRefused("CORE_SESSION_HAS_UNRESOLVED_GAPS")
    if matches and (digest != matches[0].state_digest or derived != dict(matches[0].derived)):
        raise CollectionRefused("CORE_REPLAY_DISAGREES_WITH_RECORDED_MINUTE")
    return minute, core_state, derived, digest



def core_pocus(state, duration, session, generation):
    """Use the declared IVC/cavity teaching scale on the actual core volume.

    No elapsed-since-haemostasis variable infers myocardial contractility.
    The authored scan remains the arrival observation; later contractility
    has no validated core -> ultrasound mapping and is said to be unknown.
    """
    import math
    from family_engine import GI_BLEED_POCUS
    from pilot_acceptance import gi_development_read
    minute, core_state, _, digest = _exact_minute(state, session, generation)
    case = state["encounter_spec"]["clinical_case"]
    result = deepcopy(case["investigations"]["pocus"]["result"])
    scale = GI_BLEED_POCUS["ivc"]
    arrival = result.get("ivc")
    volume = gi_development_read("legacy_load_from_core_volume", core_state.V)
    if arrival not in scale or volume is None or not math.isfinite(volume):
        raise CollectionRefused("GI_CORE_POCUS_FILLING_UNAVAILABLE")
    steps = math.floor((1 - volume) / GI_BLEED_POCUS["step"] + .5)
    position = max(0, min(len(scale) - 1, scale.index(arrival) + steps))
    result["ivc"] = scale[position]
    if minute > 0 and "lv" in result:
        result["lv"] = GI_BLEED_POCUS["lv"][position].replace(" with {contraction}", "")
        result["lv"] += "; contractility not determined by the candidate core"
    if getattr(session.runner.adapter, "congestion_witness", None) is not None and core_state.L > 0:
        result["lungs"] = "Current lung ultrasound findings not determined by the experimental model"
    result.pop("report", None)
    result.update(collected_at_min=minute, time_min=minute)
    state["diagnostics"]["pocus"] = deepcopy(result)
    state["diagnostic_history"].append({"diagnostic_type": "pocus", "result": deepcopy(result)})
    return {"type": "diagnostic", "diagnostic_type": "pocus", "result": result,
            "duration_min": duration, "common_core_collection": {
                "status": "CORE_FILLING_WITH_DECLARED_ULTRASOUND_SCALE",
                "state_digest": digest, "volume_ml_eq": core_state.V, "circulation": volume,
                "contractility": ("AUTHORED_ARRIVAL" if minute == 0 else "NO_VALIDATED_CORE_MAPPING"),
            }}

def collect(state: dict, diagnostic: str, duration: int, *, session: Any,
            generation: Any, original: Any) -> dict:
    """Collect a GI specimen without reading the legacy owned measurement.

    Called at the existing collection boundary, on the same private collection
    copy as the original function. Return the original diagnostic summary
    schema; the caller's scheduling and release machinery owns availability.
    The extra summary metadata identifies the exact specimen source, not a
    clinical judgment. Knowledge is explicitly unknown until a decision sees it.

    Other families and unrelated studies follow the unmodified collector.
    Arterial gases are owned only by an explicitly acid-base-enabled replay;
    the unmodified route marks the panel legacy. Venous gas requires a separately
    declared paired transport witness, not an arterial value relabeled as venous.
    """
    if (state.get("engine_family") == "gi_bleed" and diagnostic == "temperature"
            and session is not None and getattr(session.runner.adapter, "assisted_delivery_declared", False)):
        minute, core_state, _, digest = _exact_minute(state, session, generation)
        model = getattr(session.runner.adapter, "organ_parameters", None) or {}
        if "thermal" not in model:
            # A repeat measurement cannot turn the arrival into a new result.
            value = state["family_state"]["baseline"].get("temperature_c") if minute == 0 else None
        else:
            thermal = (core_state.internal_for("disease_module:gi_declared_organ_models").get("thermal") or {})
            value = model["thermal"]["arrival_c"] if minute == 0 else thermal.get("temperature_c")
            if not isinstance(value, (float, int)):
                raise CollectionRefused("GI_CORE_THERMAL_OBSERVATION_UNAVAILABLE")
            value = round(value, 1)
        result = {"temperature_c": value, "collected_at_min": minute, "time_min": minute,
                  "report": ("Current temperature not modeled in this development encounter"
                             if value is None else f"Temperature {value:g} °C")}
        state["diagnostics"][diagnostic] = deepcopy(result)
        state["diagnostic_history"].append({"diagnostic_type": diagnostic, "result": deepcopy(result)})
        return {"type": "diagnostic", "diagnostic_type": diagnostic, "result": result,
                "duration_min": duration, "common_core_collection": {
                    "status": ("CORE_DECLARED_THERMAL_MODEL" if "thermal" in model else
                               "AUTHORED_ARRIVAL_ONLY" if minute == 0 else "NOT_MODELED"),
                    "state_digest": digest}}
    if (state.get("engine_family") == "gi_bleed" and diagnostic == "pocus"
            and session is not None and not getattr(session, "_compare_legacy", True)):
        return core_pocus(state, duration, session, generation)
    if (state.get("engine_family") == "gi_bleed" and diagnostic == "chest_xray"
            and session is not None and getattr(session.runner.adapter, "congestion_witness", None) is not None):
        minute, core_state, _, digest = _exact_minute(state, session, generation)
        if core_state.L > 0:
            # Neither the authored negative film nor a fabricated edema film
            # is a valid observation of the current congestion witness.
            result = {"report": "Current chest radiograph findings not determined by the experimental model",
                      "collected_at_min": minute, "time_min": minute}
            state["diagnostics"][diagnostic] = deepcopy(result)
            state["diagnostic_history"].append({"diagnostic_type": diagnostic, "result": deepcopy(result)})
            return {"type": "diagnostic", "diagnostic_type": diagnostic, "result": result,
                    "duration_min": duration, "common_core_collection": {
                        "status": "CORE_CONGESTION_NO_VALIDATED_RADIOGRAPH_MAPPING", "state_digest": digest}}
    owned = owned_studies(session)
    if state.get("engine_family") == "gi_bleed" and diagnostic == "vbg" and "abg" in owned and "vbg" not in owned:
        raise CollectionRefused("GI_VENOUS_GAS_NOT_MODELED")
    if state.get("engine_family") != "gi_bleed" or diagnostic not in owned:
        summary = original(state, diagnostic, duration)
        if state.get("engine_family") == "gi_bleed" and diagnostic in UNRESOLVED_GAS:
            summary["common_core_collection"] = {"status": "NOT_TRANSFERRED_COUPLED_GAS_PANEL"}
        return summary
    if type(duration) is not int or duration < 0:
        raise CollectionRefused("INVALID_RESULT_DELAY")
    minute, core_state, derived, digest = _exact_minute(state, session, generation)
    field = owned[diagnostic]
    gas = None
    transport = None
    if diagnostic == "abg":
        from pilot_acceptance import gi_development_read
        try:
            gas = gi_development_read("arterial_gas_minute", core_state, session.runner.anchors,
                                      session.runner.profile, derived["spo2"])
        except Exception as exc:
            raise CollectionRefused("GI_ARTERIAL_GAS_UNAVAILABLE") from exc
        value = gas[field]
    elif diagnostic == "vbg":
        from pilot_acceptance import gi_development_read
        try:
            case = state["encounter_spec"]["clinical_case"]
            pair = {kind: case["investigations"][kind]["result"] for kind in ("abg", "vbg")}
            candidate = gi_development_read("venous_gas_minute", core_state, session.runner.anchors,
                                          session.runner.profile, derived, pair)
            gas, transport = candidate["values"], candidate["transport"]
            # The three acid-base quantities are a single panel, not
            # independently optional observations. Reject it before writing
            # any specimen if the core transport reader cannot supply one.
            # Base excess remains explicitly unmodeled.
            for required in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l", "lactate_mmol_l"):
                v = gas.get(required)
                if (isinstance(v, bool) or not isinstance(v, (int, float))
                        or not math.isfinite(v) or v <= 0):
                    raise CollectionRefused(f"GI_VENOUS_GAS_WITNESS_UNAVAILABLE: {required}")
        except CollectionRefused:
            raise
        except Exception as exc:
            raise CollectionRefused("GI_VENOUS_GAS_WITNESS_UNAVAILABLE") from exc
        value = gas[field]
    elif field == "hemoglobin_g_dl":
        value = core_state.hb
    else:
        value = derived.get("lactate")
    if isinstance(value, bool) or value is None:
        raise CollectionRefused(f"CORE_VALUE_UNAVAILABLE: {field}")
    try:
        reading = (route.development_venous_reading(value=value, drawn_at_min=minute,
                                                    available_at_min=minute + duration)
                   if diagnostic == "vbg" else
                   route.reading(field, value=value, drawn_at_min=minute,
                                 available_at_min=minute + duration,
                                 known_at_min=None, engine="common_core"))
    except route.LaboratoryRouteRefused as exc:
        raise CollectionRefused(f"CORE_VALUE_INVALID: {field}") from exc
    displayed = reading[route.PHYSIOLOGICAL_TRUTH]["value"]
    # Reuse the authored panel for the quantities outside the transferred
    # domain. Calling _diagnostic first would recalculate the owned quantity.
    case = state["encounter_spec"]["clinical_case"]
    result = deepcopy(case["investigations"][diagnostic]["result"])
    if diagnostic == "abg":
        # Every quantity comes from this exact state/profile; no authored or
        # legacy numerical field is carried into the collected panel.
        decimals = {"ph": 2, "paco2_mm_hg": 0, "bicarbonate_mmol_l": 1,
                    "sao2_percent": 1, "fio2_percent": 0, "pao2_mm_hg": 0, "pf_ratio": 0}
        result = {key: (round(val, decimals[key]) if val is not None else None)
                  for key, val in gas.items()}
        result["paco2_mm_hg"] = displayed
        result["report"] = ("Experimental common-core arterial panel; PaO2/PF derived from the saturation curve"
                            if gas["pao2_mm_hg"] is not None else
                            "Experimental common-core arterial panel; PaO2/PF indeterminate at saturation plateau")
    elif diagnostic == "vbg":
        decimals = {"ph": 2, "pco2_mm_hg": 0, "bicarbonate_mmol_l": 1, "lactate_mmol_l": 1,
                    "base_excess_mmol_l": 1}
        result = {key: round(val, decimals[key]) if val is not None else None for key, val in gas.items()}
        result[field] = displayed
        result["report"] = "Experimental venous transport approximation; sampling site and base excess not determined"
    elif diagnostic == "lactate":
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
                **({"panel": {"raw_values": gas,
                              "source": ("SAME_CORE_STATE_WITH_AUTHORED_VENOUS_TRANSPORT_WITNESS" if transport is not None else
                                         "SAME_CORE_STATE_AND_ACID_BASE_PROFILE"),
                              "adapter": session.runner.adapter.version,
                              **({"transport": transport} if transport is not None else
                                 {"pao2_method": "CORE_SATURATION_CURVE_INVERSE"}),
                              "clinical_validation": False}} if gas is not None else {}),
            }}
