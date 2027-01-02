"""Explicit successor must keep the sealed turn semantics outside its two ports."""
import ast
import inspect

import pytest

import family_engine as predecessor
import pilot_acceptance
from laboratory_route import successor


def test_only_explicit_ports_change_the_sealed_turn_coordinator():
    old = ast.parse(inspect.getsource(predecessor.execute_family_bundle)).body[0]
    new = ast.parse(inspect.getsource(successor.execute)).body[0]
    # The successor is GI-only and adds two explicit required dependencies.
    assert [arg.arg for arg in new.args.kwonlyargs] == ["collector", "release_due_orders", "before_minute", "specimen_waits", "core_minute"]
    assert len(new.args.kw_defaults) == 5 and new.args.kw_defaults[:2] == [None, None]
    assert isinstance(new.args.kw_defaults[2], ast.Constant) and new.args.kw_defaults[2].value is None
    assert isinstance(new.args.kw_defaults[3], ast.Constant) and new.args.kw_defaults[3].value is None
    assert isinstance(new.args.kw_defaults[4], ast.Constant) and new.args.kw_defaults[4].value is None
    new.args = old.args
    new.name = old.name
    # Drop only dispatch guards: both implementations then run the same GI body.
    assert isinstance(old.body[1], ast.If) and isinstance(old.body[2], ast.If)
    assert isinstance(new.body[1], ast.If)
    assert "gi_bleed" in ast.unparse(new.body[1].test)
    old.body = old.body[3:]
    new.body = new.body[2:]
    loop = next(n for n in ast.walk(new) if isinstance(n, ast.For)
                and isinstance(n.target, ast.Name) and n.target.id == "minute")
    assert ast.unparse(loop.body[0]) == "if before_minute is not None:\n    before_minute(candidate, parsed, summaries)"
    loop.body.pop(0)
    minute_port, = [n for n in loop.body if isinstance(n, ast.If)
                    and ast.unparse(n.test) == "core_minute is None"
                    and ast.unparse(n.body[0]) == "_minute(candidate)"]
    assert ast.unparse(minute_port) == ("if core_minute is None:\n    _minute(candidate)\n"
                                        "else:\n    core_minute.advance(candidate, parsed, summaries, requested_until)")
    loop.body[loop.body.index(minute_port)] = minute_port.body[0]
    surface_port, = [n for n in loop.body if isinstance(n, ast.If)
                     and ast.unparse(n.test) == "core_minute is None"]
    assert ast.unparse(surface_port) == ("if core_minute is None:\n    _surface(candidate)\n"
                                         "else:\n    core_minute.publish_surface(candidate, parsed, summaries, requested_until)")
    loop.body[loop.body.index(surface_port)] = surface_port.body[0]
    zero = next(n for n in new.body if isinstance(n, ast.If)
                and ast.unparse(n.test).startswith("elapsed == 0"))
    assert ast.dump(zero.body[0], include_attributes=False) == ast.dump(surface_port, include_attributes=False)
    zero.body = surface_port.body
    # The only new scheduling steps are the declared optional port: register
    # before the initial result releases, and read after a result could arrive.
    port_nodes = [n for n in new.body if isinstance(n, ast.If)
                  and ast.unparse(n.test) == "specimen_waits is not None"]
    assert [ast.unparse(n.body[0]) for n in port_nodes] == [
        "waiting_orders = specimen_waits.register(candidate, waiting_orders, summaries, started_at)",
        "summaries.extend(specimen_waits.release(candidate))",
    ]
    watch = next(n for n in new.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "watch" for t in n.targets))
    assert new.body.index(watch) < new.body.index(port_nodes[0]) < new.body.index(loop)
    for n in port_nodes:
        new.body.remove(n)
    in_loop = [n for n in loop.body if isinstance(n, ast.If)
               and ast.unparse(n.test) == "specimen_waits is not None"]
    assert [ast.unparse(n.body[0]) for n in in_loop] == [
        "summaries.extend(specimen_waits.release(candidate))"]
    loop.body.remove(in_loop[0])
    names = {"collector": "_diagnostic", "release_due_orders": "_release_due_orders"}
    counts = dict.fromkeys(names, 0)
    for n in ast.walk(new):
        if isinstance(n, ast.Name) and n.id in names:
            counts[n.id] += 1
            n.id = names[n.id]
    assert counts == {"collector": 1, "release_due_orders": 2}
    assert ast.dump(new, include_attributes=False) == ast.dump(old, include_attributes=False)


@pytest.mark.parametrize("case", ("gi_bleed_57m", "gi_bleed_72f"))
def test_original_ports_give_identical_turns(case):
    from functools import partial
    original = pilot_acceptance.Encounter(case)
    candidate = pilot_acceptance.Encounter(case)
    candidate._development_bundle_executor = partial(
        successor.execute, collector=predecessor._diagnostic,
        release_due_orders=predecessor._release_due_orders)
    for text in (
        "Send a hemoglobin and lactate. Reassess in 1 minute.",
        "Reassess in 10 minutes.",
        "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. Reassess in 15 minutes.",
        "Consult gastroenterology for urgent endoscopy. Reassess in 15 minutes.",
        "Reassess in 30 minutes.",
        "Reassess in 30 minutes.",
    ):
        assert candidate.order(text) == original.order(text)
        assert candidate.state == original.state
        assert candidate.ledger == original.ledger


def test_non_gi_fails_closed_before_calling_ports():
    def must_not_run(*args):
        raise AssertionError("unsupported family reached port")
    state = {"engine_family": "asthma"}
    outcome = successor.execute(state, {}, collector=must_not_run,
                                release_due_orders=must_not_run)
    assert not outcome["executed"] and state == {"engine_family": "asthma"}


@pytest.mark.parametrize("case", ("gi_bleed_57m", "gi_bleed_72f"))
def test_activity_without_overdue_specimens_preserves_original_clock(case):
    original = pilot_acceptance.Encounter(case)
    candidate = pilot_acceptance.Encounter(case)
    text = "Send a hemoglobin and lactate. Reassess in 1 minute."
    assert candidate.order(text) == original.order(text)
    assert successor.advance_activity(candidate.state, 20, label="information activity",
                                      release_due_orders=predecessor._release_due_orders) == (
        predecessor.advance_clinical_time(original.state, 20, label="information activity"))
    assert candidate.state == original.state


def test_hb_successor_keeps_gi_projection_except_explicit_core_readings():
    from laboratory_route import minute_hb
    old = ast.parse(inspect.getsource(predecessor._minute)).body[0]
    new = ast.parse(inspect.getsource(minute_hb.advance)).body[0]
    # Flatten only the two exclusive family dispatches to GI; no altered
    # non-GI logic or new clinical constants can enter this comparison.
    projected = []
    family_branches = 0
    for node in old.body:
        if isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and ast.unparse(node.test.left) == "family":
            family_branches += 1
            while ast.unparse(node.test) != "family == 'gi_bleed'":
                node, = node.orelse
                assert isinstance(node, ast.If)
            projected.extend(node.body)
        else:
            projected.append(node)
    assert family_branches == 2
    retired_recovery = [n for n in projected if
        isinstance(n, (ast.Assign, ast.If)) and
        (ast.unparse(n).startswith("f['perfusion_recovered_min'] =")
         or ast.unparse(n).startswith("if f['perfusion_recovered_min'] >="))]
    assert len(retired_recovery) == 2
    projected = [n for n in projected if n not in retired_recovery]
    old_text = ast.unparse(ast.Module(body=projected, type_ignores=[]))
    changes = {
        "f['glucose'] = min(350, f['glucose'] + glucose * 4)": "f['glucose'] = end_glucose",
        "f['glucose'] = _clamp(f['glucose'], 15, 350)": None,
        "g = GI_BLEED": None,
        "gain = fluid * g['crystalloid_per_ml']": None,
        "f['circulation'] -= gain + blood * 0.36": None,
        "f['crystalloid_boost'] = f.get('crystalloid_boost', 0.0) + gain * g['crystalloid_transient']": None,
        "leak = f['crystalloid_boost'] * (1 - math.exp(-1 / g['crystalloid_leak_tau_min']))": None,
        "f['crystalloid_boost'] -= leak": None,
        "f['circulation'] += leak": None,
        "bleeding = _gi_bleeding_fraction(f)": None,
        "f['circulation'] += (0.003 + 0.002 * f['anticoagulant_exposure']) * bleeding": "f['circulation'] = end_circulation",
        "{'lung', 'circulation', 'obstruction'}": "{'lung', 'obstruction'}",
        "f['hemoglobin'] -= fluid * g['hemodilution_g_dl_per_ml']": None,
        "f['hemoglobin'] += blood * 0.85": None,
        "f['hemoglobin'] - blood * 0.85": "start_hb",
        "if blood:\n    if not replacing_a_haemorrhage": "if blood and (not core_congestion):\n    if not replacing_a_haemorrhage",
        "if f.get('transfusion_overload_units') and (not f.get('transfusion_overload_reported')):":
            "if not core_congestion and f.get('transfusion_overload_units') and (not f.get('transfusion_overload_reported')):",
        "_endoscopy_minute(state)": None,
        "recovering = f.get('endoscopy_at') is not None and f['hemoglobin'] >= GI_BLEED['recovery_min_hemoglobin']": None,
        "relief = f.get('hemostasis_relief', 0.0)": None,
        "f['hemostasis_relief'] = relief + ((1 if recovering else 0) - relief) / GI_BLEED['recovery_tau_min']": None,
        "f['hemoglobin'] -= (0.009 + 0.006 * f['anticoagulant_exposure']) * bleeding": None,
        "f['hemoglobin'] = _clamp(f['hemoglobin'], 3, 18)": "f['hemoglobin'] = end_hb",
    }
    for before, after in changes.items():
        assert old_text.count(before) == 1, before
        old_text = old_text.replace(before + "\n", "") if after is None else old_text.replace(before, after)
    assert all(isinstance(n, ast.If) for n in new.body[1:6])
    assert ast.dump(ast.parse(old_text), include_attributes=False) == ast.dump(
        ast.Module(body=new.body[6:], type_ignores=[]), include_attributes=False)


def test_surface_successor_reads_pressure_and_refill_once_without_legacy_calculation():
    from laboratory_route import surface
    tree = ast.parse(inspect.getsource(surface.surface))
    for name, key in (("sbp", "sbp"), ("dbp", "dbp"), ("crt", "crt_s"), ("hr", "monitor_rate_bpm"), ("rr", "respiratory_rate"), ("spo2", "spo2"), ("mental", "mental_status")):
        stores = [n for n in ast.walk(tree) if isinstance(n, ast.Name)
                  and n.id == name and isinstance(n.ctx, ast.Store)]
        assert len(stores) == 1
        node, = [n for n in ast.walk(tree) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]
        assert ast.unparse(node.value) == f"readings[{key!r}]"
    writes, = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
               and ast.unparse(n.func) == "o.update"]
    items = {k.arg: ast.unparse(k.value) for k in writes.keywords}
    assert {k: items[k] for k in ("sbp", "dbp", "map", "crt", "hr", "respiratory_rate", "spo2", "mental_status", "glucose_mg_dl")} == {
        "sbp": "sbp", "dbp": "dbp", "map": "readings['map']", "crt": "crt",
        "hr": "hr", "respiratory_rate": "rr", "spo2": "spo2", "mental_status": "mental", "glucose_mg_dl": "readings['glucose_mg_dl']"}
    forbidden = {"_surface", "_nitro_equivalent", "infusion_pressure_cost", "_mental_after_recovery", "_level_with_margin", "_MENTAL_LADDER"}
    assert not forbidden.intersection(n.id for n in ast.walk(tree) if isinstance(n, ast.Name))


def test_surface_successor_is_sealed_gi_projection_with_only_declared_domain_changes():
    from laboratory_route import surface
    old = ast.parse(inspect.getsource(predecessor._surface)).body[0]
    new = ast.parse(inspect.getsource(surface.surface)).body[0]
    projected = []
    for node in old.body:
        if isinstance(node, ast.If) and ast.unparse(node.test) in (
                "family == 'pulmonary_edema'", "family == 'hypoglycemia'"):
            while ast.unparse(node.test) != "family == 'gi_bleed'":
                node, = node.orelse
                assert isinstance(node, ast.If)
            projected.extend(node.body)
        else:
            projected.append(node)
    # The four inherited terminal/bradycardia branches are not allowed to
    # overwrite a core value. Pulse disagreement is explicitly refused.
    terminal = {"f.get('arrest_at') is not None", "f.get('surface_arrest')",
                "f.get('vf_at') is not None", "family == 'bradycardia'"}
    found = [n for n in projected if isinstance(n, ast.If) and ast.unparse(n.test) in terminal]
    assert {ast.unparse(n.test) for n in found} == terminal
    retired_mental = [n for n in projected if ast.unparse(n).startswith((
        "raw_spo2, raw_sbp =", "anchor = f.get('consciousness_anchor')",
        "if anchor:", "if sedation_steps and mental in _MENTAL_LADDER:"))]
    assert len(retired_mental) == 4
    text = ast.unparse(ast.Module(body=[n for n in projected if n not in found + retired_mental], type_ignores=[]))
    changes = {
        "glucose_mg_dl=int(round(f['glucose']))": "glucose_mg_dl=readings['glucose_mg_dl']",
        ", oxygen_delivery=_clamp((1 - (crt - 2) / 8) * spo2 / 100 * f['hemoglobin'] / 12, 0.02, 1.2)": "",
        "terminal_collapse=False)": "terminal_collapse=False)\nstate['hidden'].pop('oxygen_delivery', None)\nstate['hidden'].update(core_oxygen_delivery_relative_to_arrival=readings['delivery_rel'], core_output_relative_to_arrival=readings['output_rel'])",

        "rhythm=str(base.get('rhythm', 'Sinus rhythm'))": "rhythm=readings['rhythm']",
        "if f.get('surface_rhythm'):\n    o['rhythm'] = f['surface_rhythm']": "if f.get('surface_rhythm') and f['surface_rhythm'] != readings['rhythm']:\n    raise CollectionRefused('GI_CORE_LEGACY_RHYTHM_CONFLICT')",
        "if str(base.get('rhythm', '')).lower().startswith('sinus') and (not f.get('surface_rhythm')) and (f.get('vf_at') is None) and (not f.get('surface_arrest')):\n    o['rhythm'] = 'Sinus tachycardia' if o['hr'] > 100 else 'Sinus bradycardia' if o['hr'] < 60 else 'Sinus rhythm'\n": "",

        "mental = str(base.get('mental_status', 'Alert'))": "mental = readings['mental_status']",
        "mental, wob = airway_pharmacology.mental_and_effort(f)": "_, wob = airway_pharmacology.mental_and_effort(f)",
        "sbp = float(base.get('sbp', 110)) - (circulation - 1) * 45": "sbp = readings['sbp']",
        "dbp = float(base.get('dbp', 70)) - (circulation - 1) * 25": "dbp = readings['dbp']",
        "if family != 'pulmonary_edema':\n    sbp -= min(45, _nitro_equivalent(f) * 0.3)\n    dbp -= min(25, _nitro_equivalent(f) * 0.15)\n": "",
        "from weight_based_doses import effect_weight\nsedation_drop = airway_pharmacology.infusion_pressure_cost(f, effect_weight(state), weight_rules_apply(state))\nsbp -= sedation_drop\ndbp -= sedation_drop * 0.6\n": "",
        "morphine_drop = float(f.get('morphine_preload_drop') or 0)\nsbp -= morphine_drop\ndbp -= morphine_drop * 0.6\n": "",
        "inotrope_sbp, inotrope_hr = inotrope_support.surface(state)\nsbp += inotrope_sbp\ndbp += inotrope_sbp * 0.6\nhr += inotrope_hr\n": "",
        "hr = float(base.get('hr', 100)) + (circulation - 1) * 25": "hr = readings['monitor_rate_bpm']",
        "rr = float(base.get('respiratory_rate', 20))": "rr = readings['respiratory_rate']",
        "spo2 = float(base.get('spo2', 96))": "spo2 = readings['spo2']",
        "fio2 = max(f['oxygen_fio2'], 0.85 if f['bag_mask'] else 0.21)\noxygen_gain = max(0, fio2 - 0.21) * (30 if family not in {'opioid'} else 22)\n": "",
        "rr = max(GI_BLEED['rr_floor'], rr + (circulation - 1) * GI_BLEED['rr_per_circulation'])\nhr -= GI_BLEED['recovery_hr_relief'] * f.get('hemostasis_relief', 0.0)\n": "",
        "overload = transfusion_overload(state)\nif overload:\n    spo2 -= TRANSFUSION['spo2_per_unit'] * overload\n    rr += TRANSFUSION['rr_per_unit'] * overload\nspo2 += oxygen_gain\n": "",
        "rr = max(4.0, rr - rr_cost)": "if rr_cost > 0 or sedation_steps:\n    raise CollectionRefused('GI_CORE_SURFACE_RESPIRATORY_SEDATION_UNRESOLVED')",
        "equivalent = _epinephrine_equivalent(f)\n": "",
        "hr += min(EPINEPHRINE['max_hr'], EPINEPHRINE['hr_per_mcg_min'] * equivalent)\n": "",
        "spo2 = int(round(_clamp(spo2, 55, 99)))\n": "",
        "hr_floor = 20 if family == 'bradycardia' else 42\n": "",
        "hr=int(round(_clamp(hr, hr_floor, 180)))": "hr=hr",
        "respiratory_rate=int(round(_clamp(rr, 3, 45)))": "respiratory_rate=rr",
        "vasopressor_boost = min(35, f['norepinephrine'] * 1.5)\n": "",
        "vasopressor_boost += min(EPINEPHRINE['max_sbp'], EPINEPHRINE['sbp_per_mcg_min'] * equivalent)\n": "",
        "sbp += vasopressor_boost - float(f.get('sedation_bp_drop') or 0)\ndbp += vasopressor_boost * 0.7 - float(f.get('sedation_bp_drop') or 0) * 0.6\n": "",
        "crt = _clamp(float(base.get('crt') or 2) + (circulation - 1) * 4, 2, 8)": "crt = readings['crt_s']",
        "sbp = int(round(_clamp(sbp, 50, 240)))\ndbp = int(round(_clamp(dbp, 25, min(140, sbp - 15))))\n": "",
        "map=int(round((sbp + 2 * dbp) / 3))": "map=readings['map']",
        "crt=round(crt, 1)": "crt=crt",
    }
    for before, after in changes.items():
        assert text.count(before) == 1, before
        text = text.replace(before, after)
    assert ast.dump(ast.parse(text), include_attributes=False) == ast.dump(
        ast.Module(body=new.body[5:], type_ignores=[]), include_attributes=False)
