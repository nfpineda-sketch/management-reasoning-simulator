"""Scoped GI minute succession: retire the independent legacy Hb computation.

The shared logistics and remaining legacy domains are the GI projection of
family_engine._minute, pinned by the same source guard as the turn successor.
No runtime source cloning, alteration of sealed code, or new clinical model.
"""
import math

from family_engine import (
    ANTICOAGULANT_TAU_MIN, BRONCHODILATOR_DECAY_PER_MIN, BRONCHODILATOR_ONSET_MIN,
    CONTINUOUS_NEBULIZER, EDEMA, EPINEPHRINE, GI_BLEED, KETAMINE, MAGNESIUM,
    MENTAL_RECOVERY, SEDATION_BP_TAU_MIN, TRANSFUSION, TRANSFUSION_OVERLOAD_TEXT,
    _advance_deliveries, _clamp, _gi_bleeding_fraction, _haemorrhage_active,
    airway_pharmacology, transfusion_overload,
    urine_output, work_of_breathing,
)
from laboratory_route import source_control
from laboratory_route.collection import CollectionRefused


def advance(state, *, start_hb, end_hb, start_recovered):
    """Advance GI logistics and still-legacy domains, without legacy Hb arithmetic.

    The two Hb readings are supplied by the common core at actual minute
    boundaries, after receipt settlement. The end value exists before the
    existing surface reads it. This function never calls the old minute.
    """
    if state["engine_family"] != "gi_bleed":
        raise CollectionRefused("GI_HB_MINUTE_REQUIRES_GI")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0
           for v in (start_hb, end_hb)):
        raise CollectionRefused("GI_HB_MINUTE_VALUE_UNAVAILABLE")
    if type(start_recovered) is not bool:
        raise CollectionRefused("GI_CORE_RECOVERY_READING_UNAVAILABLE")
    if source_control.due(state):
        raise CollectionRefused("GI_HB_MINUTE_SOURCE_NOT_SETTLED")
    f, family = state["family_state"], state["engine_family"]
    f["elapsed"] += 1
    observation = f.get("ed_observation")
    if (observation and observation.get("hours") and observation.get("completed_at") is None
            and f["elapsed"] - observation["ordered_at"] >= observation["hours"] * 60):
        # Only time that actually ran completes an observation period.
        observation["completed_at"] = f["elapsed"]
        f.setdefault("procedure_events", []).append({
            "type": "procedure", "duration_min": 0, "time_min": int(state.get("sim_time", 0)) + 1,
            "label": (f"The {observation['hours']:g} h of emergency department observation ordered at "
                      f"{observation['ordered_at']} min are complete. What happened in them is in the "
                      "record; a discharge is still a decision of its own.")})
    # A minute of recovered perfusion counts, a minute without it discounts: a
    # one-mmHg wobble around the threshold must not restart the half hour. Once
    # the half hour is complete the patient is awake, and only a real
    # deterioration puts them back down, through the rules that already do that.
    f["perfusion_recovered_min"] = max(0, f.get("perfusion_recovered_min", 0)
                                       + (1 if start_recovered else -1))
    if f["perfusion_recovered_min"] >= MENTAL_RECOVERY["delay_min"]:
        f["mental_recovered"] = True
    if f.get("deliveries"):
        # Timed volume runs at its own rate; any untimed bolus keeps running alongside.
        timed_remaining = {kind: sum(item["amount"] - item["delivered"] for item in f["deliveries"]
                                     if item["key"][0] == kind) for kind in ("fluid", "blood")}
        given = _advance_deliveries(state)
        fluid = given["fluid"] + min(50, max(0, f["pending_fluid_ml"] - timed_remaining["fluid"]))
        blood = given["blood"] + min(1 / 30, max(0, f["pending_blood_units"] - timed_remaining["blood"]))
        f["deliveries"] = [item for item in f["deliveries"] if item["delivered"] < item["amount"]]
    else:
        fluid = min(50, f["pending_fluid_ml"])
        blood = min(1 / 30, f["pending_blood_units"])
    glucose = min(10, f["dextrose_g"])
    f["pending_fluid_ml"] = max(0, f["pending_fluid_ml"] - fluid)
    f["pending_blood_units"] = max(0, f["pending_blood_units"] - blood)
    f["dextrose_g"] -= glucose
    # Read before this minute's unit and this minute's bleeding: is the unit replacing an
    # active haemorrhage? (TD-21, principle D)
    replacing_a_haemorrhage = bool(blood) and _haemorrhage_active(family, f, state)
    f["blood_delivered_units"] += blood
    f["fluid_delivered_ml"] += fluid
    state["treatments"]["total_crystalloid_ml"] = round(f["fluid_delivered_ml"], 1)
    state["treatments"]["cumulative_crystalloid_ml"] = round(f["fluid_delivered_ml"], 1)
    state["treatments"]["packed_red_cells_units"] = round(f["blood_delivered_units"], 3)
    g = GI_BLEED
    gain = fluid * g["crystalloid_per_ml"]
    f["circulation"] -= gain + blood * .36
    # Part of the crystalloid leaves the circulation; the pressure it bought fades.
    f["crystalloid_boost"] = f.get("crystalloid_boost", 0.0) + gain * g["crystalloid_transient"]
    leak = f["crystalloid_boost"] * (1 - math.exp(-1 / g["crystalloid_leak_tau_min"]))
    f["crystalloid_boost"] -= leak
    f["circulation"] += leak
    if blood:
        # Volume the patient did not need is volume all the same -- unless it is replacing a
        # haemorrhage that is still active, where the haemoglobin alone cannot say so (TD-21).
        if (not replacing_a_haemorrhage
                and start_hb >= TRANSFUSION["unnecessary_above_g_dl"]):
            f["transfusion_overload_units"] = min(TRANSFUSION["max_units"],
                                                  f.get("transfusion_overload_units", 0.0) + blood)
            f.setdefault("transfusion_overload_at", f["elapsed"])
    f["glucose"] = min(350, f["glucose"] + glucose * 4)
    # Recovery is conditional: it reverses if the bleeding is not controlled
    # or the anemia returns.
    recovering = f.get("endoscopy_at") is not None and end_hb >= GI_BLEED["recovery_min_hemoglobin"]
    relief = f.get("hemostasis_relief", 0.0)
    f["hemostasis_relief"] = relief + ((1 if recovering else 0) - relief) / GI_BLEED["recovery_tau_min"]
    bleeding = _gi_bleeding_fraction(f)
    f["circulation"] += (.003 + .002 * f["anticoagulant_exposure"]) * bleeding
    urine_event = urine_output.step(state)
    if urine_event:
        f.setdefault("procedure_events", []).append(
            {"type": "procedure", "label": urine_event, "time_min": int(state.get("sim_time", 0)) + 1, "duration_min": 0})
    airway_event = airway_pharmacology.step(state)
    if airway_event:
        f.setdefault("procedure_events", []).append(
            {"type": "procedure", "label": airway_event, "time_min": int(state.get("sim_time", 0)) + 1, "duration_min": 0})
    # One more minute of carrying the load the last surface measured.
    work_of_breathing.count_minute(f, bool(f.get("invasive") or f.get("niv") or f.get("bag_mask")))
    import analgesia
    pain_event = analgesia.step(state, float(state.get("observable", {}).get("sbp") or 110))
    if pain_event:
        f.setdefault("procedure_events", []).append(
            {"type": "procedure", "label": pain_event, "time_min": int(state.get("sim_time", 0)) + 1, "duration_min": 0})
    import inotrope_support
    event = inotrope_support.step(state)
    if event:
        f.setdefault("procedure_events", []).append(
            {"type": "procedure", "label": event, "time_min": int(state.get("sim_time", 0)) + 1, "duration_min": 0})
    if f.get("nitro_bolus_pool"):
        f["nitro_bolus_pool"] *= math.exp(-1 / EDEMA["nitro_bolus_tau_min"])
        if f["nitro_bolus_pool"] < 1:
            f["nitro_bolus_pool"] = 0.0
    # Continuous nebulization holds a level of bronchodilation instead of fading.
    if f.get("continuous_bronchodilator_mg_h"):
        target = min(CONTINUOUS_NEBULIZER["max_bronchodilation"],
                     CONTINUOUS_NEBULIZER["bronchodilation_per_mg_h"] * f["continuous_bronchodilator_mg_h"])
        if target > f["bronchodilation"]:
            f["bronchodilation"] += (target - f["bronchodilation"]) / CONTINUOUS_NEBULIZER["tau_min"]
    if f.get("epi_bolus_pool"):
        f["epi_bolus_pool"] *= math.exp(-1 / EPINEPHRINE["bolus_tau_min"])
        if f["epi_bolus_pool"] < 1:
            f["epi_bolus_pool"] = 0.0
    if f.get("sedation_bp_drop"):
        f["sedation_bp_drop"] *= math.exp(-1 / SEDATION_BP_TAU_MIN)
        if f["sedation_bp_drop"] < .5:
            f["sedation_bp_drop"] = 0.0
    if f.get("ketamine_mg"):
        f["ketamine_mg"] *= math.exp(-1 / KETAMINE["tau_min"])
        if f["ketamine_mg"] < .5:
            f["ketamine_mg"] = 0.0
    if f.get("transfusion_overload_units") and not f.get("transfusion_overload_reported"):
        if transfusion_overload(state) >= .5:
            f["transfusion_overload_reported"] = True
            f.setdefault("procedure_events", []).append(
                {"type": "procedure", "label": TRANSFUSION_OVERLOAD_TEXT,
                 "time_min": int(state.get("sim_time", 0)) + 1, "duration_min": 0})
    if f.get("magnesium_pending"):
        grams = f["magnesium_pending"]
        share = min(1.0, 1 / MAGNESIUM["onset_min"])
        gain = min(MAGNESIUM["max_bronchodilation"] - f.get("magnesium_effect", 0.0),
                   grams * MAGNESIUM["bronchodilation_per_g"] * share)
        f["magnesium_effect"] = f.get("magnesium_effect", 0.0) + max(0.0, gain)
        f["bronchodilation"] = min(1.3, f["bronchodilation"] + max(0.0, gain))
        f["magnesium_pending"] = max(0.0, grams - grams * share)
    f["anticoagulant_exposure"] *= math.exp(-1 / ANTICOAGULANT_TAU_MIN)
    # The naloxone decay lives in opioid_reversal.step, which both engines call.
    if f.get("bronchodilator_pending"):
        share = min(1.0, 1 / BRONCHODILATOR_ONSET_MIN)
        arriving = f["bronchodilator_pending"] * share
        f["bronchodilation"] = min(1.3, f["bronchodilation"] + arriving)
        f["bronchodilator_pending"] -= arriving
    f["bronchodilation"] *= BRONCHODILATOR_DECAY_PER_MIN
    for key in {"lung", "circulation", "obstruction"}:
        f[key] = _clamp(f[key], .25, 1.9)
    f["glucose"] = _clamp(f["glucose"], 15, 350)
    # Compatibility field: an exact core reading, never a second Hb integrator.
    f["hemoglobin"] = end_hb
