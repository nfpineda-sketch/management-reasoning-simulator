"""Read-only organ model port; collection logistics are kept distinct.

The core's contributor owns production, temperature and modeled work/energy
reserve. This boundary owns only observation and receipt reconciliation.
No physiology is computed from inherited circulation or medication tables.
"""
from copy import deepcopy
from laboratory_route.collection import CollectionRefused


def validate_orders(state, actions, adapter):
    models = getattr(adapter, "organ_parameters", None) or {}
    if "renal" in models:
        if state["family_state"].get("furosemide_doses") or any(a.get("type") == "diuretic" for a in actions):
            raise CollectionRefused("GI_CORE_RENAL_DIURETIC_EFFECT_NOT_DECLARED")
    if "thermal" in models:
        if state["family_state"].get("antipyretic_doses") or any(a.get("type") == "antipyretic" for a in actions):
            raise CollectionRefused("GI_CORE_THERMAL_MEDICATION_EFFECT_NOT_DECLARED")


def advance(state, before, after):
    f = state["family_state"]
    if "thermal" in after and f.get("antipyretic_doses"):
        raise CollectionRefused("GI_CORE_THERMAL_MEDICATION_EFFECT_NOT_DECLARED")
    if "renal" not in after:
        return
    if f.get("furosemide_doses"):
        raise CollectionRefused("GI_CORE_RENAL_DIURETIC_EFFECT_NOT_DECLARED")
    previous, current = before["renal"], after["renal"]
    # The inherited cumulative field is a compatibility reading of actual
    # production, not a separately integrated rate. Collection counters
    # may legitimately be reset by catheter placement.
    if f.get("urine_ml", 0.) != previous["produced_ml"]:
        raise CollectionRefused("GI_CORE_URINE_PRODUCTION_CHANGED")
    amount = current["produced_ml"] - previous["produced_ml"]
    if amount < 0:
        raise CollectionRefused("GI_CORE_URINE_CUMULATIVE_REVERSED")
    f["urine_ml"] = current["produced_ml"]
    f["urine_since_report_ml"] = f.get("urine_since_report_ml", 0.) + amount
    f["urine_report_min"] = f.get("urine_report_min", 0) + 1
    # Preserve the existing explicit reporting protocol. These are
    # observation logistics, not renal physiology or a fluid sink.
    from urine_output import REPORT_EVERY_MIN, VOID_ML
    volume, minutes = f["urine_since_report_ml"], f["urine_report_min"]
    ended = int(state["sim_time"]) + 1
    if f.get("urinary_catheter") and minutes >= REPORT_EVERY_MIN:
        label = (f"{volume:.0f} mL of urine collected between minute {max(0, ended-minutes)} "
                 f"and minute {ended} (about {volume*60/minutes:.0f} mL/h).")
    elif not f.get("urinary_catheter") and volume >= VOID_ML:
        label = "The patient passes urine. Nobody is collecting it, so the volume is not quantified."
    else:
        return
    f["urine_since_report_ml"] = 0.
    f["urine_report_min"] = 0
    f.setdefault("procedure_events", []).append({"type": "procedure", "label": label,
        "time_min": ended, "duration_min": 0})


def surface(state, reading):
    state["hidden"]["core_organ_models"] = deepcopy(reading)
    if "thermal" in reading:
        state["observable"]["temperature_c"] = round(reading["thermal"]["temperature_c"], 1)


def reconcile(state, reading):
    if state["hidden"].get("core_organ_models") != reading:
        raise CollectionRefused("GI_CORE_ORGAN_SURFACE_CHANGED")
    if "thermal" in reading and state["observable"].get("temperature_c") != round(reading["thermal"]["temperature_c"], 1):
        raise CollectionRefused("GI_CORE_TEMPERATURE_SURFACE_CHANGED")
    if "renal" in reading and state["family_state"].get("urine_ml", 0.) != reading["renal"]["produced_ml"]:
        raise CollectionRefused("GI_CORE_URINE_PRODUCTION_CHANGED")
