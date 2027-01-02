"""Successor measurement of the original R1–R5, on the ordinary GI route.

No additional clinical requirement or magnitude. These are authored test
orders, not a person's clinical reasoning or clinical recommendations.
The certification preview, when used, is only a test fixture.
"""
from copy import deepcopy
from itertools import combinations
from hashlib import sha256
import json
import math

import pytest
import pilot_acceptance
from laboratory_route import ordinary, successor, minute_hb, surface
from laboratory_route.collection import CollectionRefused
from family_parser import parse_family_actions
import test_gi_management_trace_paths as historical
from test_gi_paths_independent_candidate import candidate_steps, BOUND_SOURCE_CASES
from test_gi_development_source_control import VOLUME, CONSULT, LABS, HORIZON, RESCUE

CASES = ("gi_bleed_57m", "gi_bleed_72f")
REQUIREMENTS = (
    "R1_THE_SEVEN_SITUATIONS_ARE_COVERED",
    "R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE",
    "R3_EVERY_DOMAIN_PASSES_THE_SIX_CAUSAL_TESTS",
    "R4_THE_ENCOUNTERS_ARE_COMPLETE",
    "R5_NO_SITUATION_REPEATS_ANOTHERS_COURSE",
)
# Freeze the ORIGINAL encounter denominator, including fields that may
# be unmodeled. Never delete a row to improve the fraction.
OBSERVABLE = (
    "sbp", "dbp", "map", "hr", "spo2", "respiratory_rate", "crt",
    "temperature_c", "glucose_mg_dl", "pain_score", "respiratory_support",
    "work_of_breathing", "extremities", "mental_status", "peripheral_perfusion",
    "rhythm", "discomfort", "pulse_present", "visual",
)
LABORATORY = (
    "hemoglobin.hemoglobin_g_dl", "lactate.lactate_mmol_l", "vbg.ph",
    "vbg.pco2_mm_hg", "vbg.bicarbonate_mmol_l",
)
FIELDS = OBSERVABLE + LABORATORY


def test_scope_has_exactly_the_old_requirements_and_fields():
    from test_gi_closure_condition_analysis import CLOSURE_REQUIREMENTS, SITUATION_KEYS
    from test_engine_attribution_analysis import SENTINEL_VALUES, LAB_CHANNELS
    assert REQUIREMENTS == tuple(key for key, _ in CLOSURE_REQUIREMENTS)
    assert len(SITUATION_KEYS) == 7
    assert len(FIELDS) == len(set(FIELDS)) == 24
    assert tuple(ordinary.FROZEN_OBSERVABLES) == OBSERVABLE
    assert tuple(ordinary.FROZEN_LABORATORY) == LABORATORY
    assert set(OBSERVABLE) == set(SENTINEL_VALUES)
    assert set(LABORATORY) == {f"{study}.{field}" for study, fields in LAB_CHANNELS.items() for field in fields}


@pytest.fixture
def ordinary_scope(monkeypatch):
    from test_gi_ordinary_development import setup
    import runtime_shadow_evidence as evidence
    # The preview is never a runtime override. This uses the test-only
    # convention used by the existing A9 ordinary route tests.
    verdict = evidence.core_lineage_verdict()
    if not verdict["ok"]:
        pytest.skip("Requires certified lineage or explicit A9 certification-preview test plugin")
    # Under a real certified lineage the actual application gate must open
    # without any monkeypatch. Only the explicit test plugin may exercise
    # the proposed route while the candidate is still being certified.
    if getattr(evidence.successor_status, "real", None) is not None:
        monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", evidence.core_lineage_verdict)
    else:
        assert pilot_acceptance.gi_development_lineage()["ok"]
    setup(monkeypatch)
    monkeypatch.delenv(ordinary.ASSISTED_FLAG, raising=False)
    monkeypatch.delenv(ordinary.CONGESTION_FLAG, raising=False)
    import family_engine
    import airway_pharmacology
    import analgesia
    import antipyretics
    import urine_output
    import work_of_breathing
    import inotrope_support

    def retired(*args, **kwargs):
        raise AssertionError("Frozen ordinary GI called a retired physiology calculation")

    for module in (family_engine, successor):
        monkeypatch.setattr(module, "_minute", retired)
        monkeypatch.setattr(module, "_surface", retired)
    for module, name in ((airway_pharmacology, "step"), (analgesia, "step"),
                         (analgesia, "pain"), (antipyretics, "temperature"),
                         (urine_output, "step"), (work_of_breathing, "count_minute"),
                         (work_of_breathing, "describe"), (inotrope_support, "burden_relief")):
        monkeypatch.setattr(module, name, retired)
    original = family_engine._diagnostic

    def diagnostic(state, study, duration):
        if study in {"hemoglobin", "lactate", "abg", "vbg", "temperature"}:
            raise AssertionError("Owned laboratory fell back to legacy")
        return original(state, study, duration)

    monkeypatch.setattr(family_engine, "_diagnostic", diagnostic)


class ActualRoute:
    """Consecutive accepted bundles via ordinary.execute, never a second engine."""

    def __init__(self, case, name):
        self.state = pilot_acceptance.Encounter(case).state
        self.live = {}
        self.configuration = {"generation": f"frozen-{case}-{name}", "account": True}
        self.turns = []

    def submit(self, text):
        parsed = parse_family_actions(text)
        start = self.state["sim_time"]
        result = ordinary.execute(self.state, self.live, parsed, parsed["actions"], **self.configuration)
        assert result["executed"], result
        proof = result["common_core_development"]
        assert proof["status"] == ordinary.VERSION
        end = self.state["sim_time"]
        assert [r["end_minute"] for r in proof["minute_receipts"]] == list(range(start+1, end+1))
        assert all(r["legacy_hb_calculated"] is False and r["legacy_circulation_calculated"] is False
                   and r["legacy_glucose_calculated"] is False for r in proof["minute_receipts"])
        if end > start:
            reading = proof["surface"][-1]["fields"]
            assert all(self.state["observable"][key] == reading[field]
                       for key, field in surface.OBSERVABLE_FIELDS.items())
            assert self.state["hidden"]["gi_urine_production"]["produced_ml"] is None
            assert self.state["observable"]["temperature_c"] is None
            assert "pain_score" not in self.state["observable"]
            assert self.state["observable"]["work_of_breathing"] == "Visible effort not modeled"
            # R2: check the same 19 surface fields on every actually
            # consumed route turn, not just the final sampled specimen.
            # A lab that was not requested/released remains a distinct gap.
            scope = proof["frozen_scope"]
            assert scope["denominator"] == 24 and set(scope["fields"]) == set(FIELDS)
            assert set(scope["unverified_fields"]) <= set(LABORATORY), scope
            assert scope["verified_source_boundaries"] >= len(OBSERVABLE)
        self.turns.append({"started": start, "ended": end, "text": text, "proof": proof,
                           "actions": result["action_summaries"]})
        return result

    def series(self):
        session = self.live[ordinary.SESSION].shadow
        scenario = session.runner.replay_input().to_dict()["scenario"]
        course, _, _ = session.replay_primitive()(scenario)
        assert len(course.states) == self.state["sim_time"] + 1
        # Compare the actual numerical physiology, not labels, receipt IDs,
        # or state digests that could differ just because an input is named.
        return tuple((float(s.hb), float(s.V), d.sbp, d.dbp, d.output_rel, d.spo2,
                      d.respiratory_rate, d.lactate)
                     for s, d in zip(course.states, course.derived()))


def path(case, name):
    route = ActualRoute(case, name)
    planned = candidate_steps(name)
    last = None
    given = []
    from development_management_trace import hypotensive, HORIZON_MIN
    while route.state["sim_time"] < HORIZON_MIN:
        now = route.state["sim_time"]
        o = route.state["observable"]
        shown = {key: float(o[key]) for key in ("sbp", "dbp")}
        shown["map"] = float(o.get("map", (shown["sbp"] + 2*shown["dbp"])/3))
        low = hypotensive(shown)
        text = None
        if planned and historical._holds(planned[0][0], now, last, low):
            condition, text, _ = planned.pop(0)
            given.append((now, condition, text))
            last = now
        route.submit(text or historical.REASSESS.format(n=min(historical.STEP_MIN, HORIZON_MIN-now)))
        assert route.state["sim_time"] > now
    return route, given, planned


@pytest.mark.parametrize("case", CASES)
def test_original_ten_paths_on_actual_ordinary_route(case, ordinary_scope):
    results = {}
    for name in historical.PATH_IDS:
        route, given, remaining = path(case, name)
        series = route.series()
        results[name] = series
        print(json.dumps({"case": case, "path": name, "minutes": route.state["sim_time"],
                          "steps": len(given), "not_reached": len(remaining),
                          "series_digest": sha256(repr(series).encode()).hexdigest(),
                          "start_sbp": series[0][2], "end_sbp": series[-1][2]}), flush=True)
    duplicates = [(a,b) for a,b in combinations(results, 2) if results[a] == results[b]]
    assert not duplicates, duplicates


@pytest.mark.parametrize("case,extra,previous_completion", BOUND_SOURCE_CASES)
def test_original_four_source_paths_on_actual_ordinary_route(case, extra, previous_completion, ordinary_scope):
    route = ActualRoute(case, str(extra))
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS):
        route.submit(text)
    if extra:
        assert route.state["family_state"].get("endoscopy_at") is None
        route.submit({"blood": RESCUE, "pressure_support": historical.NE.format(rate=5)}[extra])
    route.submit(LABS)
    while route.state["sim_time"] < HORIZON:
        now = route.state["sim_time"]
        route.submit(f"Reassess in {min(30, HORIZON-now)} minutes.")
        assert route.state["sim_time"] > now
    course = route.series()
    actual = route.state["family_state"].get("endoscopy_at")
    proof = [p for t in route.turns for p in t["proof"]["source_control"]]
    assert proof and route.turns
    assert route.state["sim_time"] == HORIZON
    # The earlier completion timestamp is a historical measurement of a
    # different profile. Report rather than force it on this candidate.
    print(json.dumps({"case": case, "extra": extra, "minutes": HORIZON,
                      "completed_at": actual, "previous_completion": previous_completion,
                      "source_checks": len(proof), "decisions": len(route.turns),
                      "series_digest": sha256(repr(course).encode()).hexdigest()}), flush=True)
    if actual is not None:
        assert any(t["started"] > actual for t in route.turns)
    assert route.state["diagnostics"]["hemoglobin"]
    assert route.state["diagnostics"]["lactate"]


def test_unmodeled_organs_never_run_legacy_and_refusal_is_atomic(ordinary_scope):
    route = ActualRoute(CASES[0], "boundary")
    route.submit("Reassess in 5 minutes.")
    route.submit("Measure temperature. Reassess in 1 minute.")
    result = route.state["diagnostics"]["temperature"]
    assert result["temperature_c"] is None and "not modeled" in result["report"]
    prior = deepcopy(route.state)
    with pytest.raises(CollectionRefused, match="THERMAL_MEDICATION_EFFECT_NOT_DECLARED"):
        route.submit("Give acetaminophen 650 mg PO. Reassess in 5 minutes.")
    assert route.state == prior
    before = deepcopy(route.state)
    with pytest.raises(CollectionRefused):
        ordinary.activity(route.state, route.live, "Examination", 1, **route.configuration)
    assert route.state == before


@pytest.mark.parametrize("case", CASES)
def test_fixed_domain_substitution_and_exact_laboratory_receipts(case, ordinary_scope):
    # Same patient/horizon; one already authored volume intervention and
    # one no-treatment control. The runner's exact minute receipts prove
    # the input/reader chain, not a correlation between two engines.
    treated = ActualRoute(case, "causal-treated")
    untreated = ActualRoute(case, "causal-control")
    treated.submit(VOLUME)
    untreated.submit("Reassess in 15 minutes.")
    for route in (treated, untreated):
        route.submit("Send a hemoglobin and lactate and a venous blood gas. Reassess in 15 minutes.")
        current = route.live[ordinary.SESSION]
        records = current.specimens
        studies = {r["diagnostic_type"] for r in records.values()}
        assert {"hemoglobin", "lactate", "vbg"} <= studies
        assert all(r["released_at_min"] is not None for r in records.values())
        scenario = current.shadow.runner.replay_input().to_dict()["scenario"]
        course, _, _ = current.shadow.replay_primitive()(scenario)
        # The settled intervention receipts, not the words of the orders or
        # their legacy effects, identify the exact core contributors.
        delivered = [m for m in current.shadow.mirrored if m.kind in ("blood", "fluid")]
        contributors = {c.id: c for c in course.contributors}
        assert len(delivered) == (2 if route is treated else 0)
        for receipt in delivered:
            contributor = contributors[receipt.order_id]
            assert contributor.start_minute == receipt.receipt.get("delivery_starts_at_min", receipt.minute)
            if receipt.kind == "blood":
                assert contributor.units == receipt.action["units"]
            else:
                assert contributor.volume_ml == receipt.action["volume_ml"]
        # Reconcile every consumed minute with the final physiological course,
        # including the causal dependency of pressure and measured Hb on volume.
        from laboratory_route.minute_port import circulation_reading
        for turn in route.turns:
            for receipt in turn["proof"]["minute_receipts"]:
                for boundary in ("start", "end"):
                    actual = course.states[receipt[boundary + "_minute"]]
                    assert receipt[boundary + "_digest"] == actual.digest()
                    assert receipt[boundary + "_hb"] == actual.hb
                    assert receipt[boundary + "_volume"] == circulation_reading(actual)
                assert not receipt["legacy_hb_calculated"]
                assert not receipt["legacy_circulation_calculated"]
        for record in records.values():
            study = record["diagnostic_type"]
            fields = [field.split(".")[1] for field in LABORATORY if field.startswith(study + ".")]
            assert all(route.state["diagnostics"][study][field] == record["sample_result"][field] for field in fields)
            audit = record["collection"]
            collected = record["sample_result"]["collected_at_min"]
            assert collected >= 15
            assert audit["state_digest"] == course.states[collected].digest()
            assert record["released_at_min"] >= collected
            truth = audit["reading"]["PHYSIOLOGICAL_TRUTH"]
            assert truth["minute"] == collected
            if study == "hemoglobin":
                assert truth["raw_value"] == course.states[collected].hb
            elif study == "lactate":
                assert truth["raw_value"] == course.derived()[collected].lactate
            elif study == "vbg":
                raw = audit["panel"]["raw_values"]
                assert truth["raw_value"] == raw["pco2_mm_hg"]
                assert truth["measured_by_this_route"] is False
                assert raw["lactate_mmol_l"] == course.derived()[collected].lactate
                assert raw["ph"] == pytest.approx(6.1 + math.log10(
                    raw["bicarbonate_mmol_l"] / (.03 * raw["pco2_mm_hg"])), abs=1e-12)
                assert all(record["sample_result"][key] == round(raw[key], digits)
                           for key, digits in (("ph", 2), ("pco2_mm_hg", 0), ("bicarbonate_mmol_l", 1)))
        from laboratory_route.minute_port import circulation_reading
        assert route.state["family_state"]["circulation"] == circulation_reading(course.states[-1])["circulation"]
        assert route.state["family_state"]["hemoglobin"] == route.series()[-1][0]
        final = route.turns[-1]["proof"]["surface"][-1]["fields"]
        # The 10 direct core readings and the 5 original laboratory fields
        # are tested without replacing an unavailable observation with a label.
        assert set(surface.OBSERVABLE_FIELDS) <= set(OBSERVABLE)
        assert len(surface.OBSERVABLE_FIELDS) == 10
        assert all(route.state["observable"][k] == final[v] for k, v in surface.OBSERVABLE_FIELDS.items())
        assert route.state["observable"]["pulse_present"] is True
        assert route.state["observable"]["temperature_c"] is None
        assert route.state["observable"]["respiratory_support"] == route.state["family_state"]["oxygen_device"]
        audit = route.turns[-1]["proof"]["frozen_scope"]
        assert audit["denominator"] == 24 and set(audit["fields"]) == set(FIELDS)
        assert audit["verified_direct_core_receipts"] == 15
        assert audit["fields"]["temperature_c"]["status"] == "AUTHORED_ARRIVAL_ONLY"
        assert audit["fields"]["respiratory_support"]["status"] == "EXECUTED_SUPPORT_LOGISTICS"
        assert audit["fields"]["pulse_present"]["status"] == "CORE_PULSE_GUARD_PRESENT_ONLY"
        assert audit["verified_source_boundaries"] == 24
        assert audit["unverified_fields"] == []
        latest = course.derived()[-1]
        assert final["sbp"] == latest.sbp and final["dbp"] == latest.dbp
        assert final["map"] == latest.map == (latest.sbp + 2 * latest.dbp) / 3
        # Corrupt each previously unchecked boundary independently. A label,
        # stale observation or false normal must not be counted as verified.
        original = {"development_core_surface": route.turns[-1]["proof"]["surface"]}
        bad_values = {"pulse_present": False, "extremities": "invented",
                      "peripheral_perfusion": "invented", "respiratory_support": "invented",
                      "visual": {"skin_color": "invented"}, "temperature_c": 37.0,
                      "pain_score": 0, "discomfort": "no pain", "work_of_breathing": "Normal"}
        for key, value in bad_values.items():
            corrupt = deepcopy(route.state)
            corrupt["observable"][key] = value
            measured = ordinary.frozen_scope_evidence(corrupt, original, records)
            assert measured["denominator"] == 24
            assert measured["unverified_fields"] == [key]
            assert measured["verified_source_boundaries"] == 23
            with pytest.raises(CollectionRefused, match="GI_CORE_"):
                surface.reconcile_explicit_surface(corrupt, final)
        # A specimen stays frozen even after subsequent physiology changes.
        diagnostics = deepcopy(route.state["diagnostics"])
        route.submit("Reassess in 5 minutes.")
        assert route.state["diagnostics"] == diagnostics
        # Four independent corruption controls, one per original R3 domain.
        for region, subregion, key in (("observable", None, "sbp"),
                                       ("family_state", None, "circulation"),
                                       ("diagnostics", "hemoglobin", "hemoglobin_g_dl"),
                                       ("diagnostics", "vbg", "ph")):
            corrupt = deepcopy(route.state)
            target = corrupt[region] if subregion is None else corrupt[region][subregion]
            target[key] = -1
            before = deepcopy(corrupt)
            with pytest.raises(CollectionRefused, match="ENGINE_STATE_CHANGED_OUTSIDE_PORT"):
                ordinary.activity(corrupt, route.live, "Examination", 1, **route.configuration)
            assert corrupt == before
    assert treated.series()[0] == untreated.series()[0]
    assert treated.series()[-1] != untreated.series()[-1]
    assert treated.state["treatments"]["packed_red_cells_units"] > 0
    assert untreated.state["treatments"]["packed_red_cells_units"] == 0
    print(json.dumps({"case": case, "governed_direct_vitals": 10, "original_lab_fields": 5,
                      "treated_sbp": treated.state["observable"]["sbp"],
                      "control_sbp": untreated.state["observable"]["sbp"],
                      "treated_hb": treated.state["family_state"]["hemoglobin"],
                      "control_hb": untreated.state["family_state"]["hemoglobin"]}), flush=True)


def test_late_treatment_is_an_actual_encounter_not_an_outcome_calendar(ordinary_scope):
    route = ActualRoute(CASES[0], "late-treatment")
    route.submit("Reassess in 15 minutes.")
    assert route.state["sim_time"] == 15
    assert route.state["treatments"]["packed_red_cells_units"] == 0
    route.submit(VOLUME)
    assert route.turns[1]["started"] == 15
    assert route.state["treatments"]["packed_red_cells_units"] > 0
    series = route.series()
    sbp = [row[2] for row in series]
    assert min(sbp[:16]) < sbp[0]
    # Recovery can be assessed from the existing measured pressure rule,
    # independently of the title and the fact somebody ordered treatment.
    assert max(sbp[15:]) - min(sbp[:16]) >= 5


@pytest.mark.real_core_lineage
def test_ordinary_gate_uses_the_real_status_and_never_falls_back(monkeypatch):
    from test_gi_ordinary_development import setup
    setup(monkeypatch)
    import runtime_shadow
    actual = runtime_shadow.gi_development_lineage()
    route = ActualRoute(CASES[0], "real-lineage")
    if actual["real_certification_status"] == "CERTIFIED":
        route.submit("Reassess in 1 minute.")
        assert route.state["sim_time"] == 1
        assert ordinary.MARK in route.state
    else:
        assert actual["real_certification_status"] == "CANDIDATE"
        before = deepcopy(route.state)
        with pytest.raises(CollectionRefused, match="GI_DEVELOPMENT_REQUIRES_REAL_CERTIFIED_CORE"):
            route.submit("Reassess in 1 minute.")
        assert route.state == before and ordinary.SESSION not in route.live


@pytest.mark.parametrize("domain,command,reason", [
    ("pressure", "Reassess in 1 minute.", "GI_CORE_SURFACE_INPUT_UNAVAILABLE"),
    ("volume", "Reassess in 1 minute.", "GI_CORE_VOLUME_READING_UNAVAILABLE"),
    ("hemoglobin", "Send a hemoglobin. Reassess in 10 minutes.", "CORE_VALUE_UNAVAILABLE: hemoglobin_g_dl"),
    ("acid_base", "Send a venous blood gas. Reassess in 10 minutes.", "GI_VENOUS_GAS_WITNESS_UNAVAILABLE: bicarbonate_mmol_l"),
    ("acid_base_missing_ph", "Send a venous blood gas. Reassess in 10 minutes.", "GI_VENOUS_GAS_WITNESS_UNAVAILABLE: ph"),
    ("acid_base_invalid_pco2", "Send a venous blood gas. Reassess in 10 minutes.", "GI_VENOUS_GAS_WITNESS_UNAVAILABLE: pco2_mm_hg"),
])
def test_frozen_r3_missing_source_is_a_named_atomic_refusal(domain, command, reason,
                                                       ordinary_scope, monkeypatch):
    """Exercise the sixth original causal condition at each actual source."""
    from laboratory_route import minute_port, collection
    from types import SimpleNamespace

    route = ActualRoute(CASES[0], "missing-" + domain)
    route.submit("Reassess in 1 minute.")
    before = deepcopy(route.state)
    specimens = deepcopy(route.live[ordinary.SESSION].specimens)
    if domain == "pressure":
        original = surface.core_readings
        def missing_pressure(derived):
            incomplete = dict(derived)
            incomplete.pop("sbp")
            return original(incomplete)
        monkeypatch.setattr(surface, "core_readings", missing_pressure)
    elif domain == "volume":
        original = minute_port.gi_development_read
        def missing_volume(kind, *args, **kwargs):
            return None if kind == "legacy_load_from_core_volume" else original(kind, *args, **kwargs)
        monkeypatch.setattr(minute_port, "gi_development_read", missing_volume)
    elif domain == "hemoglobin":
        original = collection._exact_minute
        def missing_hb(*args, **kwargs):
            minute, state, derived, digest = original(*args, **kwargs)
            if not kwargs.get("allow_unsettled"):
                state = SimpleNamespace(hb=None)
            return minute, state, derived, digest
        monkeypatch.setattr(collection, "_exact_minute", missing_hb)
    else:
        original = pilot_acceptance.gi_development_read
        def missing_gas(kind, *args, **kwargs):
            result = original(kind, *args, **kwargs)
            if kind == "venous_gas_minute":
                result = deepcopy(result)
                if domain == "acid_base":
                    result["values"].pop("bicarbonate_mmol_l")
                elif domain == "acid_base_missing_ph":
                    result["values"].pop("ph")
                else:
                    result["values"]["pco2_mm_hg"] = float("nan")
            return result
        monkeypatch.setattr(pilot_acceptance, "gi_development_read", missing_gas)

    parsed = parse_family_actions(command)
    with pytest.raises(CollectionRefused, match=reason):
        ordinary.execute(route.state, route.live, parsed, parsed["actions"], **route.configuration)
    assert route.state == before
    assert route.live[ordinary.SESSION].specimens == specimens
