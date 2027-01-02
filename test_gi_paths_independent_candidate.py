"""R5: executable counterfactual path candidates, not a clinical review record.

The existing management strategies were authored with thresholds that may never
trigger in a different patient. Preserve the original package and thresholds.
These explicit experimental timing variants use only the doses, orders and
delays already authored in that package. They do not claim vasopressors are
indicated at the specified times, or that the patient has met those thresholds.
"""
from copy import deepcopy
from hashlib import sha256

import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture  # noqa: F401 (explicit preview fixture)

import development_management_trace as mt
from candidate_lab import bedside
from laboratory_route.collection import _exact_minute, CollectionRefused
import test_gi_management_trace_paths as historical
from laboratory_route.encounter import DevelopmentEncounter

CASES = ("gi_bleed_57m", "gi_bleed_72f")
TIMED_VARIANTS = {"B", "D", "E", "J"}


def candidate_steps(path_id):
    steps = deepcopy(historical.PATHS[path_id]["steps"])
    if path_id in TIMED_VARIANTS:
        steps[1] = (("at", 15), steps[1][1],
                    "Counterfactual timed support; no clinical indication is asserted.")
    if path_id == "D":
        steps[2] = (("after", 15), steps[2][1],
                    "Counterfactual timed escalation, not an indication.")
    return steps


def run_candidate(case, path_id, *, strict=False, gas=False):
    encounter = DevelopmentEncounter(case, generation=f"r5-{case}-{path_id}",
                                     bound_tone=True, require_certified=strict,
                                     core_source_control=strict, core_hb_minute=strict, core_gas_panel=gas)
    pending = candidate_steps(path_id)
    given, last, decisions = [], None, []
    while encounter.encounter.minute < mt.HORIZON_MIN:
        now = encounter.encounter.minute
        minute, _, derived, state_digest = _exact_minute(
            encounter.state, encounter.shadow, encounter.generation)
        assert minute == now
        # The lab itself has no panel until the first integrated minute. All
        # initial actions are timed (not conditional on a blank panel).
        shown = {c["key"]: float(c["value"]) for c in bedside.panel(derived)["cells"]
                 if c["key"] in ("sbp", "dbp", "map")}
        if strict and now:
            # Conditional decisions must use the values the encounter actually
            # published, not a parallel bedside view of a shadow course.
            live = {key: encounter.state["observable"][key] for key in shown}
            assert live == {key: derived[key] for key in shown}
            # The faculty panel rounds only for presentation. Keep conditional
            # thresholds on the displayed values, as in the original paths.
            assert shown == {c["key"]: float(c["value"]) for c in bedside.panel(live)["cells"]
                             if c["key"] in live}
        low = bool(mt.hypotensive(shown))
        text = None
        if pending and historical._holds(pending[0][0], now, last, low):
            when, text, purpose = pending.pop(0)
            given.append({"minute": now, "condition": when, "text": text,
                          "purpose": purpose, "low_at_decision": low if now else None,
                          "pressure": shown if now else None})
            last = now
        entry = encounter.order(text or historical.REASSESS.format(
            n=min(historical.STEP_MIN, mt.HORIZON_MIN - now)))
        assert entry["executed"] and not entry["terminal_locked"]
        assert not entry["ledger_problems"]
        assert encounter.encounter.minute > now
        decisions.append({"minute": now, "response": entry["response_time_min"],
                          "core_state_digest": state_digest,
                          "pressure_displayed": shown if now else None,
                          "order": entry["text"], "orders": entry["orders"],
                          "receipts": entry["action_summaries"]})
    session = encounter.encounter.shadow
    assert not session.gaps and not session.failures
    if strict:
        assert_strict_route(encounter, mt.HORIZON_MIN)
    scenario = session.runner.replay_input().to_dict()["scenario"]
    course, _, _ = session.replay_primitive()(scenario)
    assert len(course.states) == mt.HORIZON_MIN + 1
    # Exclude scenario labels, order identities, clocks of decision, and
    # generation IDs: this hashes only the simulated physiological states.
    series = tuple(s.digest() for s in course.states)
    return {
        "series": series,
        "digest": sha256("".join(series).encode()).hexdigest(),
        "given": given,
        "not_given": [condition for condition, _, _ in pending],
        "end_hb": course.states[-1].hb,
        "replay": scenario,
        "decisions": decisions,
        "arrival_core_digest": series[0],
        "development_authority": "MINUTE_AND_SURFACE" if strict else "BOUND_PRESSURE_ONLY",
    }


@pytest.fixture(scope="module", params=CASES)
def courses(request):
    return {path_id: run_candidate(request.param, path_id)
            for path_id in historical.PATH_IDS}


def test_ten_independent_physiological_courses(courses):
    assert len(courses) == 10
    assert len({c["series"][0] for c in courses.values()}) == 1
    duplicates = [(a, b) for a in courses for b in courses if a < b
                  and courses[a]["series"] == courses[b]["series"]]
    assert not duplicates, duplicates
    assert all(courses[p]["given"][1]["minute"] == 15 for p in TIMED_VARIANTS)
    assert courses["D"]["given"][2]["minute"] == 30
    assert courses["J"]["given"][2]["minute"] == 30


def test_candidate_neither_reauthors_original_nor_invents_an_order():
    original = deepcopy(historical.PATHS)
    for p, data in original.items():
        proposed = candidate_steps(p)
        assert [s[1] for s in proposed] == [s[1] for s in data["steps"]]
        for index, (new, old) in enumerate(zip(proposed, data["steps"])):
            if new != old:
                assert p in TIMED_VARIANTS and (index == 1 or (p == "D" and index == 2))
                assert new[0][1] == old[0][1] == 15
    assert historical.PATHS == original


def run_bound_source(case, extra=None, *, strict=False, gas=False, congestion_witness=None):
    """R4 with the same bound pressure/tone as the faculty page.

    Preserve failure and success as separate observations. An explicit
    counterfactual support order is only issued after a real deferral.
    """
    from test_gi_development_source_control import VOLUME, CONSULT, LABS, HORIZON, RESCUE
    encounter = DevelopmentEncounter(case, generation=f"review-source-{case}-{extra}",
                                     bound_tone=True, core_source_control=True,
                                     require_certified=strict, core_hb_minute=strict, core_gas_panel=gas,
                                     congestion_witness=congestion_witness)
    refusal = None

    def submit(text):
        before = deepcopy(encounter.state)
        entries_before = deepcopy(encounter.entries)
        try:
            return encounter.order(text)
        except CollectionRefused as exc:
            assert encounter.state == before and encounter.entries == entries_before
            assert encounter.halted
            nonlocal refusal
            refusal = {"reason": str(exc), "order": text,
                       "last_committed_minute": encounter.encounter.minute}
            raise

    try:
        for text in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS):
            assert submit(text)["executed"]
        if extra is not None:
            assert encounter.state["family_state"].get("endoscopy_at") is None
            assert any(check["completed_at"] is None
                       for e in encounter.entries for check in e.get("development_source_control", ()))
            assert submit({"blood": RESCUE, "pressure_support": historical.NE.format(rate=5)}[extra])["executed"]
        assert submit(LABS)["executed"]
        while encounter.encounter.minute < HORIZON:
            remaining = HORIZON - encounter.encounter.minute
            assert submit(f"Reassess in {min(30, remaining)} minutes.")["executed"]
    except CollectionRefused:
        if not strict:
            raise
        assert refusal is not None
    core = encounter.shadow
    assert not core.gaps and not core.failures
    actual_horizon = encounter.encounter.minute
    if strict:
        assert_strict_route(encounter, actual_horizon)
    replay = core.runner.replay_input().to_dict()["scenario"]
    course, _, _ = core.replay_primitive()(replay)
    assert len(course.states) == actual_horizon + 1
    completed = encounter.state["family_state"].get("endoscopy_at")
    contributors = [c["completes_at_minute"] for c in replay["contributors"]
                    if c["type"] == "endoscopic_hemostasis"]
    assert contributors == ([] if completed is None else [completed])
    return encounter, {
        "case_id": case,
        "development_authority": "MINUTE_AND_SURFACE" if strict else "BOUND_PRESSURE_ONLY",
        "extra_counterfactual_order": extra,
        "horizon": HORIZON,
        "actual_horizon": actual_horizon,
        "completed_at": completed,
        "refusal": refusal,
        "outcome": ("REFUSED_UNSUPPORTED_CORE_ROUTE" if refusal else
                    "DEFERRED_AT_HORIZON" if completed is None else "SIMULATED_PROCEDURE_COMPLETED"),
        "state_series_digest": sha256("".join(s.digest() for s in course.states).encode()).hexdigest(),
        "replay": replay,
        "turns": [{"minute": e["decision_time_min"], "response": e["response_time_min"],
                   "text": e["text"], "orders": e["orders"], "receipts": e["action_summaries"],
                   "source_checks": e.get("development_source_control", ()),
                   "laboratory": e.get("development_laboratory")} for e in encounter.entries],
        "specimens": encounter.specimens,
    }


BOUND_SOURCE_CASES = (
    (CASES[0], None, None),
    (CASES[0], "blood", None),
    (CASES[0], "pressure_support", 90),
    (CASES[1], None, 75),
)


@pytest.mark.parametrize("case,extra,completed", BOUND_SOURCE_CASES)
def test_bound_source_outcomes_without_changing_thresholds(case, extra, completed):
    encounter, data = run_bound_source(case, extra)
    assert data["completed_at"] == completed
    checks = [check for turn in data["turns"] for check in turn["source_checks"]]
    first = checks[0]
    assert first["decision_minute"] == 74
    if case == CASES[0]:
        import family_engine
        threshold = family_engine.GI_BLEED["endoscopy_min_sbp"]
        assert first["core_sbp"] < threshold <= first["legacy_sbp"]
        assert first["completed_at"] is None
    assert encounter.encounter.minute == data["horizon"] == 240


def assert_strict_route(encounter, horizon):
    """Prove actual minute and surface receipt ownership, not just replay."""
    from laboratory_route.surface import OBSERVABLE_FIELDS
    hb = [r for e in encounter.entries for r in e.get("development_hb_minutes", ())]
    surfaces = [r for e in encounter.entries for r in e.get("development_core_surface", ())]
    assert [r["end_minute"] for r in hb] == list(range(1, horizon + 1))
    assert all(r["source"] == "COMMON_CORE_DEVELOPMENT" and
               r["legacy_hb_calculated"] is False for r in hb)
    assert set(range(1, horizon + 1)) <= {r["minute"] for r in surfaces}
    assert all(r["source"] == "COMMON_CORE_DEVELOPMENT" for r in surfaces)
    assert all(encounter.state["observable"][name] == surfaces[-1]["fields"][key]
               for name, key in OBSERVABLE_FIELDS.items())
    assert encounter.state["family_state"]["hemoglobin"] == hb[-1]["end_hb"]


@pytest.fixture(scope="module")
def retired_calculators():
    import family_engine
    from laboratory_route import successor
    with pytest.MonkeyPatch.context() as patch:
        def retired(*args, **kwargs):
            raise AssertionError("strict R4/R5 ran retired legacy physiology")
        for module in (family_engine, successor):
            patch.setattr(module, "_minute", retired)
            patch.setattr(module, "_surface", retired)
        yield


@pytest.mark.parametrize("case", CASES)
def test_strict_r5_courses_reach_horizon_without_legacy_calculators(case, retired_calculators):
    courses = {p: run_candidate(case, p, strict=True) for p in historical.PATH_IDS}
    test_ten_independent_physiological_courses(courses)
    assert all(c["development_authority"] == "MINUTE_AND_SURFACE" for c in courses.values())


@pytest.mark.parametrize("case,extra,completed", BOUND_SOURCE_CASES)
def test_strict_r4_source_through_real_minute_route(case, extra, completed, retired_calculators):
    encounter, data = run_bound_source(case, extra, strict=True)
    assert data["development_authority"] == "MINUTE_AND_SURFACE"
    assert data["completed_at"] == completed
    assert data["turns"] and any(turn["source_checks"] for turn in data["turns"])
    assert data["horizon"] == 240
    if extra == "blood":
        # The previously completed comparison course now encounters a real
        # unsupported mechanism. Keep it in the denominator, not as a pass
        # for clinical closure. Verify the refusal rather than bypass it.
        assert data["outcome"] == "REFUSED_UNSUPPORTED_CORE_ROUTE"
        assert data["refusal"]["reason"] == "GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED"
        assert data["actual_horizon"] == data["refusal"]["last_committed_minute"] < 240
    else:
        assert data["refusal"] is None
        assert encounter.encounter.minute == data["actual_horizon"] == 240


def review_packet():
    """Reproducible faculty review material, never an approved historical record."""
    import platform
    import subprocess
    import sys

    from pathlib import Path
    import candidate_lab.identity as identity

    root = Path(__file__).resolve().parent
    paths = {}
    for case in CASES:
        paths[case] = {path_id: run_candidate(case, path_id, strict=True) for path_id in historical.PATH_IDS}
        assert len({c["digest"] for c in paths[case].values()}) == len(historical.PATH_IDS)
    source_encounters = {}
    for case, extra, _ in BOUND_SOURCE_CASES:
        encounter, result = run_bound_source(case, extra, strict=True)
        source_encounters[f"{case}:{extra or 'no_extra'}"] = result
    core = encounter.shadow
    # Only an immutable, clean source candidate can identify its evidence by SHA.
    dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=root).decode().strip()
    if dirty:
        raise ValueError("REVIEW_ARTIFACT_REQUIRES_CLEAN_SOURCE_CANDIDATE")
    provenance = identity.candidate(core)
    return {
        "record_type": "PHASE18_GI_DEVELOPMENT_REVIEW_CANDIDATE",
        "status": "NOT_CLINICALLY_OR_EDUCATIONALLY_APPROVED",
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root).decode().strip(),
        "source_tree": subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=root).decode().strip(),
        "environment": {"python": sys.version, "platform": platform.platform(), "libc": platform.libc_ver()},
        "core": {k: provenance.get(k) for k in ("core_version", "core_digest", "core_certification_status",
                                                "parameter_snapshot_id", "parameter_point")},
        "path_decisions": "AUTHORED_COUNTERFACTUALS_NOT_RESIDENT_REASONING_OR_TREATMENT_RECOMMENDATIONS",
        "runtime_authority": False,
        "paths": paths,
        "source_control_encounters": source_encounters,
        "limits": ["No actual resident reasoning observed.",
                   "Strict faculty development route only; not an authority grant for the ordinary resident application.",
                   "Not a replacement of the historical review record.",
                   "Gas panel and remaining domains not transferred.",
                   "Exact state digests are evidence for the recorded environment."],
    }


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python test_gi_paths_independent_candidate.py /path/to/review.json")
    destination = Path(sys.argv[1])
    if destination.exists():
        raise SystemExit("Refusing to replace existing review evidence")
    packet = review_packet()
    destination.write_text(json.dumps(packet, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
