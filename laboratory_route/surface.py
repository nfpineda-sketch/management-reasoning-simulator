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
    circulation = max(1.0, f['circulation'] - inotrope_support.burden_relief(f)) if f['circulation'] > 1 else f['circulation']
    sbp = readings['sbp']
    dbp = readings['dbp']
    hr = readings['monitor_rate_bpm']
    spo2 = readings['spo2']
    rr = readings['respiratory_rate']
    mental = readings['mental_status']
    support = f['invasive'] or f['niv'] or f['bag_mask']
    effort = 1 + (circulation - 1)
    import analgesia
    sedation_steps, rr_cost = analgesia.sedation(state)
    if (rr_cost > 0 or sedation_steps or airway_pharmacology.sedated_now(f)
            or airway_pharmacology.paralysed(f)):
        raise CollectionRefused("GI_CORE_SURFACE_RESPIRATORY_SEDATION_UNRESOLVED")
    crt = readings['crt_s']
    perfusion = 'preserved' if crt < 2.6 else 'mildly impaired' if crt < 3.5 else 'impaired' if crt < 5.5 else 'severely impaired' if crt < 7 else 'critical'
    baseline_crt = float(base.get('crt') or 2)
    extremities = str(base.get('extremities', 'Warm'))
    if abs(crt - baseline_crt) < 0.75:
        perfusion = str(base.get('peripheral_perfusion', perfusion))
    else:
        extremities = 'Warm' if crt < 3 else 'Cool' if crt < 5.5 else 'Cold'
    coordinates = readings.get("respiratory_coordinates")
    if coordinates is not None:
        # One core reader for respiratory drive and efficacy. Neither
        # measured drive nor imposed ventilation is measured muscle work.
        f.pop("respiratory_load", None)
        f.pop("high_load_min", None)
        state["hidden"]["core_respiratory_coordinates"] = coordinates.copy()
        wob = ("Not modeled during assisted ventilation" if delivered is not None else
               "Visible effort after withdrawal not modeled" if "common_core_airway_withdrawal_at" in f else
               "Visible effort not modeled")
    elif delivered is not None:
        # Delivered breaths are modeled, spontaneous patient effort is not.
        wob = 'Not modeled during assisted ventilation'
    elif "common_core_airway_withdrawal_at" in f:
        wob = 'Visible effort after withdrawal not modeled'
    else:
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
    if drugs is not None and drugs.get("pharmacological_assessment_unknown"):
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
    elif coordinates is not None:
        # No newly observed report: do not recycle an arrival score or
        # an inherited pain/antipyretic arithmetic as a patient report.
        o.pop("pain_score", None)
        o["discomfort"] = "Current pain not observed"
    else:
        pain_score = max(0.0, analgesia.pain(state) - antipyretics.relief(f))
        o['pain_score'] = round(pain_score, 1)
        o['discomfort'] = analgesia.descriptor(pain_score)
    o.update(sbp=sbp, dbp=dbp, map=readings['map'], hr=hr, spo2=spo2, respiratory_rate=rr, work_of_breathing=wob, mental_status=mental, crt=crt, peripheral_perfusion=perfusion, glucose_mg_dl=readings['glucose_mg_dl'], rhythm=readings['rhythm'], pulse_present=True, extremities=extremities)
    if f.get('surface_rhythm') and f['surface_rhythm'] != readings['rhythm']:
        raise CollectionRefused("GI_CORE_LEGACY_RHYTHM_CONFLICT")
    o['respiratory_support'] = 'Invasive ventilation' if f['invasive'] else 'NIV' if f['niv'] else 'Bag-mask ventilation' if f['bag_mask'] else f['oxygen_device']
    baseline_skin = _case(state).get('visual_profile', {}).get('baseline', {}).get('skin_color')
    if baseline_skin in {'mild pallor', 'pallor'} and f['hemoglobin'] < 9:
        o['visual'] = {'skin_color': baseline_skin}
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
    active = drugs["active"] if drugs is not None else {}
    report = (drugs.get("pain_report") if drugs is not None
              and not (active.get("hypnosis") or active.get("motor_block")) else None)
    if (report is None and "pain_score" in o) or (report is not None and o.get("pain_score") != report):
        raise CollectionRefused("GI_CORE_PAIN_REPORT_SURFACE_CHANGED")
