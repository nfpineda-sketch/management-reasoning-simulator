"""GI development surface successor for core vital signs, refill and consciousness.

Other domains still use their inherited readers. No old surface is called
and then repainted. The pulse/arrest mismatch refuses the development route.
"""
import math

from laboratory_route.collection import CollectionRefused
from pilot_acceptance import gi_development_read

from family_engine import (
    _case, airway_pharmacology, antipyretics, transfusion_overload, work_of_breathing,
)


OBSERVABLE_FIELDS = {"sbp": "sbp", "dbp": "dbp", "map": "map", "crt": "crt_s",
                     "hr": "monitor_rate_bpm", "respiratory_rate": "respiratory_rate", "spo2": "spo2", "mental_status": "mental_status", "glucose_mg_dl": "glucose_mg_dl", "rhythm": "rhythm"}


def core_readings(derived):
    result = {k: derived.get(k) for k in ("sbp", "dbp", "map", "crt_s", "monitor_rate_bpm", "pulse_rate_bpm", "respiratory_rate", "spo2", "delivery_rel", "output_rel")}
    if derived.get("pulse_present") is not True:
        raise CollectionRefused("GI_CORE_SURFACE_REQUIRES_PULSE")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
           for v in result.values()):
        raise CollectionRefused("GI_CORE_SURFACE_INPUT_UNAVAILABLE")
    if result["monitor_rate_bpm"] != result["pulse_rate_bpm"]:
        raise CollectionRefused("GI_CORE_SURFACE_RATE_DISSOCIATION_UNRESOLVED")
    mental = gi_development_read("consciousness_reading", derived)
    if mental is None:
        raise CollectionRefused("GI_CORE_CONSCIOUSNESS_LEVEL_UNAVAILABLE")
    result.update(mental)
    if derived.get("rhythm") != "sinus":
        raise CollectionRefused("GI_CORE_SURFACE_RHYTHM_UNSUPPORTED")
    rate = result["monitor_rate_bpm"]
    result["rhythm"] = ("Sinus tachycardia" if rate > 100 else
                        "Sinus bradycardia" if rate < 60 else "Sinus rhythm")
    return result


def perfusion_labels(state, crt):
    base = state["family_state"]["baseline"]
    perfusion = 'preserved' if crt < 2.6 else 'mildly impaired' if crt < 3.5 else 'impaired' if crt < 5.5 else 'severely impaired' if crt < 7 else 'critical'
    extremities = str(base.get('extremities', 'Warm'))
    if abs(crt - float(base.get('crt') or 2)) < 0.75:
        perfusion = str(base.get('peripheral_perfusion', perfusion))
    else:
        extremities = 'Warm' if crt < 3 else 'Cool' if crt < 5.5 else 'Cold'
    return perfusion, extremities


def support_label(state):
    f = state["family_state"]
    return 'Invasive ventilation' if f['invasive'] else 'NIV' if f['niv'] else 'Bag-mask ventilation' if f['bag_mask'] else f['oxygen_device']


def visible_effort(state, reading):
    return ("Not modeled during assisted ventilation" if reading.get("assisted_delivery") is not None else
            "Visible effort after withdrawal not modeled" if "common_core_airway_withdrawal_at" in state["family_state"] else
            "Visible effort not modeled")


def explicit_pain(reading):
    """Current reported pain, never a value reconstructed from an arrival or relief."""
    import analgesia
    drugs = reading.get("airway_drug_effects") or {}
    active = drugs.get("active", {})
    if drugs.get("pharmacological_assessment_unknown"):
        return None, "Pain not assessed under modeled pharmacology"
    if active.get("hypnosis") or active.get("motor_block"):
        return None, "Behavioral pain response unassessable"
    if drugs.get("pain_report") is not None:
        return drugs["pain_report"], analgesia.descriptor(drugs["pain_report"])
    if active.get("analgesia"):
        return None, "Analgesic effect observed; intensity unmodeled"
    if drugs.get("analgesia_history"):
        return None, "Pain not observed after treatment"
    return None, "Current pain not observed"


def visual_projection(state):
    """Only the pre-existing authored pallor mapping, not simulated appearance."""
    skin = _case(state).get('visual_profile', {}).get('baseline', {}).get('skin_color')
    if skin in {'mild pallor', 'pallor'} and state['family_state']['hemoglobin'] < 9:
        return {'skin_color': skin}
    return None


def explicit_observation_projection(state, reading):
    """Boundaries owned by the view, distinct from direct physiological receipts."""
    perfusion, extremities = perfusion_labels(state, reading["crt_s"])
    pain, discomfort = explicit_pain(reading)
    return {"pulse_present": True, "peripheral_perfusion": perfusion,
            "extremities": extremities, "respiratory_support": support_label(state),
            "work_of_breathing": visible_effort(state, reading), "pain_score": pain,
            "discomfort": discomfort, "visual": visual_projection(state)}



def surface(state, readings):
    if state["engine_family"] != "gi_bleed":
        raise CollectionRefused("GI_CORE_SURFACE_REQUIRES_GI")
    f = state["family_state"]
    if f.get("arrest_at") is not None or f.get("vf_at") is not None or f.get("surface_arrest"):
        raise CollectionRefused("GI_CORE_SURFACE_TERMINAL_MISMATCH")
    delivered = readings.get("assisted_delivery")
    if (f.get("bag_mask") or (f.get("invasive") and f.get("niv"))
            or bool(f.get("niv") or f.get("invasive")) != bool(delivered)):
        raise CollectionRefused("GI_CORE_SURFACE_VENTILATION_UNRESOLVED")
    if (readings.get("overload_coordinates", {}).get("legacy_overload_authority") is not False
            and transfusion_overload(state) > 0):
        raise CollectionRefused("GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED")
    import analgesia, inotrope_support
    f, family = (state['family_state'], state['engine_family'])
    if readings.get("respiratory_coordinates") is None and f.get('pain_baseline') is None:
        f['pain_baseline'] = analgesia.arrival_pain(state)
    base = f['baseline']
    o = state.setdefault('observable', {})
    sbp = readings['sbp']
    dbp = readings['dbp']
    hr = readings['monitor_rate_bpm']
    spo2 = readings['spo2']
    rr = readings['respiratory_rate']
    mental = readings['mental_status']
    support = f['invasive'] or f['niv'] or f['bag_mask']
    import analgesia
    sedation_steps, rr_cost = analgesia.sedation(state)
    if (rr_cost > 0 or sedation_steps or airway_pharmacology.sedated_now(f)
            or airway_pharmacology.paralysed(f)):
        raise CollectionRefused("GI_CORE_SURFACE_RESPIRATORY_SEDATION_UNRESOLVED")
    crt = readings['crt_s']
    perfusion, extremities = perfusion_labels(state, crt)
    coordinates = readings.get("respiratory_coordinates")
    if coordinates is not None:
        # One core reader for respiratory drive and efficacy. Neither
        # measured drive nor imposed ventilation is measured muscle work.
        f.pop("respiratory_load", None)
        f.pop("high_load_min", None)
        state["hidden"]["core_respiratory_coordinates"] = coordinates.copy()
        wob = visible_effort(state, readings)
    elif delivered is not None:
        # Delivered breaths are modeled, spontaneous patient effort is not.
        wob = 'Not modeled during assisted ventilation'
    elif "common_core_airway_withdrawal_at" in f:
        wob = 'Visible effort after withdrawal not modeled'
    else:
        circulation = max(1.0, f['circulation'] - inotrope_support.burden_relief(f)) if f['circulation'] > 1 else f['circulation']
        effort = 1 + (circulation - 1)
        baseline_wob = str(base.get('work_of_breathing', 'Normal'))
        f['respiratory_load'] = float(effort)
        wob = work_of_breathing.describe(family, baseline_wob, effort, f, support)
    organ_models = readings.get("organ_models")
    if organ_models is not None:
        from laboratory_route import organ
        organ.surface(state, organ_models)
    if coordinates is not None:
        from laboratory_route import organ
        organ.unmodeled_surface(state, readings)
    elif organ_models is None or "thermal" not in organ_models:
        o['temperature_c'] = antipyretics.temperature(f, float(base.get('temperature_c') or 37))
    drugs = readings.get("airway_drug_effects")
    if drugs is not None:
        from copy import deepcopy
        f["common_core_airway_drug_reading"] = deepcopy(drugs)
        state["hidden"]["core_systemic_mental_status"] = readings["systemic_mental_status"]
    active = drugs["active"] if drugs is not None else {}
    if coordinates is not None:
        reported, description = explicit_pain(readings)
        if reported is None:
            o.pop("pain_score", None)
        else:
            o["pain_score"] = reported
        o["discomfort"] = description
    elif drugs is not None and drugs.get("pharmacological_assessment_unknown"):
        o.pop("pain_score", None)
        o["discomfort"] = "Pain not assessed under modeled pharmacology"
    elif active.get("hypnosis") or active.get("motor_block"):
        o.pop("pain_score", None)
        o["discomfort"] = "Behavioral pain response unassessable"
    elif drugs is not None and drugs.get("pain_report") is not None:
        o["pain_score"] = drugs["pain_report"]
        o["discomfort"] = analgesia.descriptor(o["pain_score"])
    elif active.get("analgesia"):
        o.pop("pain_score", None)
        o["discomfort"] = "Analgesic effect observed; intensity unmodeled"
    elif drugs is not None and drugs.get("analgesia_history"):
        o.pop("pain_score", None)
        o["discomfort"] = "Pain not observed after treatment"
    else:
        pain_score = max(0.0, analgesia.pain(state) - antipyretics.relief(f))
        o['pain_score'] = round(pain_score, 1)
        o['discomfort'] = analgesia.descriptor(pain_score)
    o.update(sbp=sbp, dbp=dbp, map=readings['map'], hr=hr, spo2=spo2, respiratory_rate=rr, work_of_breathing=wob, mental_status=mental, crt=crt, peripheral_perfusion=perfusion, glucose_mg_dl=readings['glucose_mg_dl'], rhythm=readings['rhythm'], pulse_present=True, extremities=extremities)
    if f.get('surface_rhythm') and f['surface_rhythm'] != readings['rhythm']:
        raise CollectionRefused("GI_CORE_LEGACY_RHYTHM_CONFLICT")
    o['respiratory_support'] = support_label(state)
    visual = visual_projection(state)
    if visual is not None:
        o['visual'] = visual
    elif readings.get("respiratory_coordinates") is not None:
        # No current mapped pallor: do not carry a stale override from a prior minute.
        o.pop("visual", None)
    # The CRT-to-unitless-perfusion proxy was not a common-core quantity.
    # The exact output and delivery coordinates already have distinct names.
    state['hidden'].pop('tissue_perfusion', None)
    state['hidden'].update(effective_map=o['map'], terminal_collapse=False)
    state['hidden'].pop('pulmonary_congestion', None)
    coordinates = readings['overload_coordinates']
    state['hidden'].update(core_lung_water_coordinate=coordinates['lung_water'],
                           core_gas_exchange_impairment=coordinates['gas_exchange_impairment'])
    state['hidden'].pop('oxygen_delivery', None)
    state['hidden'].update(core_oxygen_delivery_relative_to_arrival=readings['delivery_rel'], core_output_relative_to_arrival=readings['output_rel'])


def reconcile_explicit_surface(state, reading):
    """Check the additional explicitly owned fields against the same reading."""
    if reading.get("organ_models") is not None:
        from laboratory_route import organ
        organ.reconcile(state, reading["organ_models"])
    coords = reading.get("respiratory_coordinates")
    if coords is None:
        return
    from laboratory_route import organ
    organ.reconcile_unmodeled(state, reading)
    f, o = state["family_state"], state["observable"]
    if (state["hidden"].get("core_respiratory_coordinates") != coords
            or "respiratory_load" in f or "high_load_min" in f):
        raise CollectionRefused("GI_CORE_RESPIRATORY_PROXY_NOT_RETIRED")
    drugs = reading.get("airway_drug_effects")
    if drugs is not None and f.get("common_core_airway_drug_reading") != drugs:
        raise CollectionRefused("GI_CORE_AIRWAY_DRUG_SURFACE_CHANGED")
    expected = explicit_observation_projection(state, reading)
    for key, value in expected.items():
        if o.get(key) != value or (value is None and key in o):
            raise CollectionRefused("GI_CORE_OBSERVATION_BOUNDARY_CHANGED:" + key)
