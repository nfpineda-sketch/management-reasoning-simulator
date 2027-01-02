"""GI development surface successor for core pressure and capillary refill.

Other domains still use their inherited readers. No old surface is called
and then repainted. The pulse/arrest mismatch refuses the development route.
"""
import math

from laboratory_route.collection import CollectionRefused

from family_engine import (
    EPINEPHRINE, GI_BLEED, TRANSFUSION, _MENTAL_LADDER, _RECOVERY_MARGIN, _case, _clamp, _epinephrine_equivalent, _level_with_margin, _mental_after_recovery, airway_pharmacology, antipyretics, transfusion_overload, work_of_breathing,
)


def core_readings(derived):
    result = {k: derived.get(k) for k in ("sbp", "dbp", "map", "crt_s")}
    if derived.get("pulse_present") is not True:
        raise CollectionRefused("GI_CORE_SURFACE_REQUIRES_PULSE")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
           for v in result.values()):
        raise CollectionRefused("GI_CORE_SURFACE_INPUT_UNAVAILABLE")
    return result


def surface(state, readings):
    if state["engine_family"] != "gi_bleed":
        raise CollectionRefused("GI_CORE_SURFACE_REQUIRES_GI")
    f = state["family_state"]
    if f.get("arrest_at") is not None or f.get("vf_at") is not None or f.get("surface_arrest"):
        raise CollectionRefused("GI_CORE_SURFACE_TERMINAL_MISMATCH")
    import analgesia, inotrope_support
    f, family = (state['family_state'], state['engine_family'])
    if f.get('pain_baseline') is None:
        f['pain_baseline'] = analgesia.arrival_pain(state)
    base = f['baseline']
    o = state.setdefault('observable', {})
    circulation = max(1.0, f['circulation'] - inotrope_support.burden_relief(f)) if f['circulation'] > 1 else f['circulation']
    lung = f['lung']
    effort = 1.0
    sbp = readings['sbp']
    dbp = readings['dbp']
    hr = float(base.get('hr', 100)) + (circulation - 1) * 25
    spo2 = float(base.get('spo2', 96))
    rr = float(base.get('respiratory_rate', 20))
    mental = str(base.get('mental_status', 'Alert'))
    support = f['invasive'] or f['niv'] or f['bag_mask']
    fio2 = max(f['oxygen_fio2'], 0.85 if f['bag_mask'] else 0.21)
    oxygen_gain = max(0, fio2 - 0.21) * (30 if family not in {'opioid'} else 22)
    effort = 1 + (circulation - 1)
    rr = max(GI_BLEED['rr_floor'], rr + (circulation - 1) * GI_BLEED['rr_per_circulation'])
    hr -= GI_BLEED['recovery_hr_relief'] * f.get('hemostasis_relief', 0.0)
    overload = transfusion_overload(state)
    if overload:
        spo2 -= TRANSFUSION['spo2_per_unit'] * overload
        rr += TRANSFUSION['rr_per_unit'] * overload
    spo2 += oxygen_gain
    import analgesia
    sedation_steps, rr_cost = analgesia.sedation(state)
    rr = max(4.0, rr - rr_cost)
    _, inotrope_hr = inotrope_support.surface(state)
    hr += inotrope_hr
    equivalent = _epinephrine_equivalent(f)
    hr += min(EPINEPHRINE['max_hr'], EPINEPHRINE['hr_per_mcg_min'] * equivalent)
    crt = readings['crt_s']
    perfusion = 'preserved' if crt < 2.6 else 'mildly impaired' if crt < 3.5 else 'impaired' if crt < 5.5 else 'severely impaired' if crt < 7 else 'critical'
    baseline_crt = float(base.get('crt') or 2)
    extremities = str(base.get('extremities', 'Warm'))
    if abs(crt - baseline_crt) < 0.75:
        perfusion = str(base.get('peripheral_perfusion', perfusion))
    else:
        extremities = 'Warm' if crt < 3 else 'Cool' if crt < 5.5 else 'Cold'
    raw_spo2, raw_sbp = (spo2, sbp)
    spo2 = int(round(_clamp(spo2, 55, 99)))
    anchor = f.get('consciousness_anchor')
    if anchor:
        previous = f.get('anchored_level', 0)
        level = max(_level_with_margin(raw_sbp, [tuple(p) for p in anchor['sbp']], previous, _RECOVERY_MARGIN['sbp'], anchor['arrival']), _level_with_margin(raw_spo2, [tuple(p) for p in anchor['spo2']], previous, _RECOVERY_MARGIN['spo2'], anchor['arrival']))
        f['anchored_level'] = level
        if level >= 2:
            mental = 'Obtunded'
        elif level == 1 and mental == 'Alert':
            mental = 'Drowsy'
        elif family not in {'hypoglycemia', 'opioid'}:
            mental = _mental_after_recovery(f, str(base.get('mental_status', 'Alert')), mental)
    elif spo2 < 80 or sbp < 65:
        mental = 'Obtunded'
    elif (spo2 < 87 or sbp < 80) and mental == 'Alert':
        mental = 'Drowsy'
    elif family not in {'hypoglycemia', 'opioid'}:
        mental = _mental_after_recovery(f, str(base.get('mental_status', 'Alert')), mental)
    if f['invasive']:
        mental, wob = airway_pharmacology.mental_and_effort(f)
    elif family == 'opioid':
        spontaneous_rr = 14 - (14 - float(base.get('respiratory_rate', 6))) * max(0, f['opioid'] - f['naloxone'])
        wob = 'Reduced' if spontaneous_rr < 10 else 'Normal'
    else:
        baseline_wob = str(base.get('work_of_breathing', 'Normal'))
        f['respiratory_load'] = float(effort)
        wob = work_of_breathing.describe(family, baseline_wob, effort, f, support)
        if family == 'pulmonary_edema' and effort < 1 and (not work_of_breathing.exhausted(f, support)):
            index = work_of_breathing.load_index(baseline_wob)
            wob = work_of_breathing.LEVELS[int(_clamp(round(index * effort), 0, 4))]
    if sedation_steps and mental in _MENTAL_LADDER:
        mental = _MENTAL_LADDER[max(0, _MENTAL_LADDER.index(mental) - sedation_steps)]
    o['temperature_c'] = antipyretics.temperature(f, float(base.get('temperature_c') or 37))
    pain_score = max(0.0, analgesia.pain(state) - antipyretics.relief(f))
    o['pain_score'] = round(pain_score, 1)
    o['discomfort'] = analgesia.descriptor(pain_score)
    hr_floor = 20 if family == 'bradycardia' else 42
    o.update(sbp=sbp, dbp=dbp, map=readings['map'], hr=int(round(_clamp(hr, hr_floor, 180))), spo2=spo2, respiratory_rate=int(round(_clamp(rr, 3, 45))), work_of_breathing=wob, mental_status=mental, crt=crt, peripheral_perfusion=perfusion, glucose_mg_dl=int(round(f['glucose'])), rhythm=str(base.get('rhythm', 'Sinus rhythm')), pulse_present=True, extremities=extremities)
    if f.get('surface_rhythm'):
        o['rhythm'] = f['surface_rhythm']
    if str(base.get('rhythm', '')).lower().startswith('sinus') and (not f.get('surface_rhythm')) and (f.get('vf_at') is None) and (not f.get('surface_arrest')):
        o['rhythm'] = 'Sinus tachycardia' if o['hr'] > 100 else 'Sinus bradycardia' if o['hr'] < 60 else 'Sinus rhythm'
    o['respiratory_support'] = 'Invasive ventilation' if f['invasive'] else 'NIV' if f['niv'] else 'Bag-mask ventilation' if f['bag_mask'] else f['oxygen_device']
    baseline_skin = _case(state).get('visual_profile', {}).get('baseline', {}).get('skin_color')
    if baseline_skin in {'mild pallor', 'pallor'} and f['hemoglobin'] < 9:
        o['visual'] = {'skin_color': baseline_skin}
    state['hidden'].update(tissue_perfusion=_clamp(1 - (crt - 2) / 8, 0.05, 1), effective_map=o['map'], oxygen_delivery=_clamp((1 - (crt - 2) / 8) * spo2 / 100 * f['hemoglobin'] / 12, 0.02, 1.2), pulmonary_congestion=_clamp(lung * 0.65, 0, 1) if family == 'pulmonary_edema' else 0, terminal_collapse=False)
