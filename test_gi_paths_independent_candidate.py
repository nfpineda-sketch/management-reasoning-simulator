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

import development_management_trace as mt
import runtime_authority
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


def run_candidate(case, path_id):
    encounter = DevelopmentEncounter(case, generation=f"r5-{case}-{path_id}", bound_tone=True)
    pending = candidate_steps(path_id)
    given, last = [], None
    while encounter.encounter.minute < mt.HORIZON_MIN:
        now = encounter.encounter.minute
        observed = encounter.state["observable"]
        low = bool(mt.hypotensive({
            "sbp": observed["sbp"], "dbp": observed["dbp"],
            "map": runtime_authority.derived_map(observed["sbp"], observed["dbp"]),
        }))
        text = None
        if pending and historical._holds(pending[0][0], now, last, low):
            when, text, purpose = pending.pop(0)
            given.append({"minute": now, "condition": when, "text": text,
                          "purpose": purpose, "low_at_decision": low})
            last = now
        entry = encounter.order(text or historical.REASSESS.format(
            n=min(historical.STEP_MIN, mt.HORIZON_MIN - now)))
        assert entry["executed"] and not entry["terminal_locked"]
        assert not entry["ledger_problems"]
        assert encounter.encounter.minute > now
    session = encounter.encounter.shadow
    assert not session.gaps and not session.failures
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
