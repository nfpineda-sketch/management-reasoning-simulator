"""P3-558 (page level): the STAGE-3B WHOLE-PICTURE REVIEW on the REAL page (Streamlit AppTest, individual accounts, the actual ``app.py``).

It runs the flow a faculty reviewer follows -- login (the whole-picture review is where the launcher lands while it is pending: nothing to choose), trajectory 1 with its action table, the figure of every
finding on one clock, the two readings of consciousness, what the room showed beside the model and the development boundary, seven answers (the lock waits for Q7), the lock, the overall judgment, ONE submit,
the move to trajectory 2 -- then the summary after the twentieth, the only place where the proposed categories and the limitations appear. And it attacks it: leakage of the mechanism or of the audit, the
proposed category before the end, a technical link, and the hold that keeps the other review modes closed until the twentieth submit.
"""
import re
from pathlib import Path

import pytest

import faculty_gi_review as fgr
import faculty_gi_review_ui as gui
import faculty_review_ui as launcher
import faculty_trajectory_review as ftr
import test_phase3_faculty_review_page as page
import test_phase3_trajectory_review_page as old
import test_phase3_trajectory_rereview_page as rp
from test_phase3_faculty_review_page import world  # noqa: F401  (the module's fixture: one review process, one store, individual accounts)

ROOT = Path(__file__).resolve().parent
LOADED = fgr.load_set()
ITEMS = LOADED["items"]
SCENARIOS = list(fgr.SCENARIOS)
ANSWERS = {"Q1": "Expected", "Q2": "Plausible", "Q3": "Plausible", "Q4": "Coherent", "Q5": "No", "Q6": "Reasonable", "Q7": "They fit"}
_check, _radio, _button, _disabled, _snap, _everything = rp._check, rp._radio, rp._button, rp._disabled, rp._snap, rp._everything
#: What a reviewer-facing screen must never carry. The vital signs this review EXISTS to show are not on the list (that is the whole point of the stage); the mechanism behind them is.
FORBIDDEN = ("grant", "snapshot", "digest", "fingerprint", "tone_gain", "half_effect", "legacy", "candidate", "lineage", "artifact", "authority", "written as", "category", "CENTER_REFERENCE",
             "kernel", "parameter", "oxygen debt", "delivery_rel", "output_rel", "amendment", "shadow", "titrat")


def _open(world, credentials=None, *, hold=True):
    """Sign in with the earlier reviews' holds released by the operator's switches (the shared review environment does that); ``hold=True`` leaves THIS review's own hold in force (what a reviewer lives)."""
    if hold:
        world["mp"].delenv(gui.OPERATOR_FLAG, raising=False)
    else:
        world["mp"].setenv(gui.OPERATOR_FLAG, gui.OPERATOR_OPEN)
    return page._open(world, credentials, mode="stage3b")


#: On the COMPLETION screen three of those words belong there: "Written as (proposal)" and "category" are the proposed
#: categories, which this package shows only now and never before, and "titration" is the name of ANOTHER review mode
#: in the radio, which comes back once this review is complete. Everything about the mechanism stays forbidden.
BY_DESIGN_AT_THE_END = ("written as", "category", "titrat")
FORBIDDEN_AT_THE_END = tuple(token for token in FORBIDDEN if token.lower() not in BY_DESIGN_AT_THE_END)


def _leaks(snapshot, forbidden=None) -> list:
    """What of the mechanism a screen shows. The approved FIXED texts -- the boundary message, which says the patient
    has NOT recovered, and the limitations, which name the heart rate and the authority because that is what they are
    about -- are taken out first and checked for equality elsewhere, exactly as the loader does."""
    found = []
    for source in ("text", "protos"):
        lowered = snapshot[source]
        for fixed in fgr.FIXED_TEXTS:
            lowered = lowered.replace(fixed, "")
        lowered = lowered.lower()
        found += [(source, token) for token in (forbidden or FORBIDDEN) if token.lower() in lowered]
    found += [("kinds", kind) for kind in snapshot["kinds"] & {"download_button", "link_button", "page_link", "iframe", "html", "code", "json"}]
    found += [("links", "markdown link") for _ in [0] if re.search(r"\]\(|<a |href", " ".join(snapshot["markdown"]))]
    return found


def _answer(at, upto=7):
    for question in list(ANSWERS)[:upto]:
        _radio(at, question + " ·").set_value(ANSWERS[question])
    at.run()
    _check(at)


def _log_of(world, credentials, scenario_id):
    user = world["accounts"].get_user(world["accounts"].authenticate(*credentials))
    return fgr.Stage3BReviewLog(Path(world["store"]) / "faculty_review", ftr.reviewer_ref(user["id"]), ITEMS[scenario_id], set_digest=LOADED["digest"], audit=LOADED["audit"])


@pytest.fixture(scope="module")
def journey(world):  # noqa: F811
    credentials = page._faculty(world)
    at = _open(world, credentials)
    result = {"credentials": credentials, "landing": _snap(at), "text_landing": _everything(at), "charts_landing": old._charts(at)}
    _answer(at, upto=6)
    result["six"] = {"lock_disabled": _disabled(_button(at, gui.LOCK_LABEL))}
    _answer(at)
    result["seven"] = {"lock_disabled": _disabled(_button(at, gui.LOCK_LABEL))}
    _button(at, gui.LOCK_LABEL).click().run()
    _check(at)
    _radio(at, "Overall judgment").set_value("ACCEPT_WITH_LIMITATION")
    at.run()
    _check(at)
    _button(at, gui.NEXT_LABEL).click().run()
    _check(at)
    result["second"] = _snap(at)
    result["before_end"] = _everything(at)
    for scenario_id in SCENARIOS[1:]:
        log = _log_of(world, credentials, scenario_id)
        for question, value in ANSWERS.items():
            assert log.answer(question, value)["ok"]
        assert log.lock()["ok"] and log.set_overall("ACCEPT")["ok"] and log.submit()["ok"]
    at = _open(world, credentials)
    result["complete"] = _snap(at)
    result["text_complete"] = _everything(at)
    result["modes_after"] = [item.label for item in at.radio if item.label == "Review mode"]
    return result


def test_p1_the_launcher_lands_on_the_whole_picture_review_with_twenty_trajectories(journey):
    text = journey["text_landing"]
    assert launcher.STAGE3B_HELD_NOTE in text and "Faculty Trajectory Review" in text
    assert "The whole picture" in text and "Development model boundary" in text
    first = ITEMS[SCENARIOS[0]]
    assert first["purpose"] in text and "Q7 · ONE PATIENT" in text and "Q6 · MANAGEMENT MEANING" in text
    buttons = [label for label, _ in journey["landing"]["buttons"] if re.match(r"(✓ )?\d+ · 3B-", label)]
    assert len(buttons) == 20, buttons
    assert _leaks(journey["landing"]) == []


def test_p2_the_figure_draws_every_finding_of_the_stored_scenario_on_one_clock(journey):
    """One panel per finding, each carrying exactly the stored series of this scenario, all on the same pinned clock."""
    item = ITEMS[SCENARIOS[0]]
    panels = [panel for panel in fgr.panels(item) if any(point.get("value") is not None for point in panel["points"])]
    charts = journey["charts_landing"]
    assert len(charts) == len(panels) == 9, (len(charts), len(panels))
    horizon = item["boundary"]["minute"]
    for panel, spec in zip(panels, charts):
        rows = {(point["minute"], point["value"]) for point in panel["points"] if point.get("value") is not None}
        drawn = set()

        def walk(node):
            if isinstance(node, dict):
                if set(node) == {"minute", "value"}:
                    drawn.add((node["minute"], node["value"]))
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)
        walk(spec)
        assert rows <= drawn, (panel["key"], sorted(rows - drawn)[:4])
        titles = {layer.get("encoding", {}).get("y", {}).get("title") for layer in spec["layer"]}
        assert f"{panel['label']} ({panel['units']})" in titles, (panel["key"], titles)
        domains = [layer.get("encoding", {}).get("x", {}).get("scale", {}).get("domain") for layer in spec["layer"]]
        assert all(domain == [0, horizon] for domain in domains if domain is not None), (panel["key"], domains)


def test_p3_every_intervention_is_marked_across_the_panels(journey):
    item = ITEMS[SCENARIOS[0]]
    marked = {marker["minute"] for marker in item["markers"]}
    assert marked, "this scenario is one where treatment was given"
    for spec in journey["charts_landing"]:
        rules = [layer for layer in spec["layer"] if layer.get("mark", {}).get("type") == "rule"]
        assert len(rules) == 1, spec["layer"]
        values = {row["minute"] for row in rules[0]["data"]["values"]}
        assert values == marked, (values, marked)
    for marker in item["markers"]:
        assert f"minute {marker['minute']}: {marker['label']}" in journey["text_landing"]


def test_p4_the_lock_waits_for_q7(journey):
    assert journey["six"]["lock_disabled"] is True and journey["seven"]["lock_disabled"] is False


def test_p5_after_the_submit_the_second_trajectory_opens_and_nothing_of_the_proposal_or_the_limitations_is_shown_before_the_end(journey):
    assert ITEMS[SCENARIOS[1]]["purpose"] in journey["before_end"]
    assert "Written as" not in journey["before_end"] and fgr.LIMITATIONS[0]["text"] not in journey["before_end"]
    assert _leaks(journey["second"]) == []


def test_p6_the_summary_after_the_twentieth_counts_tabulates_and_states_the_proposals_and_the_limitations_only_there(journey):
    text = journey["text_complete"]
    assert f"REVIEW COMPLETE · {len(SCENARIOS)} / {len(SCENARIOS)}" in text
    assert "Written as (proposal)" in text
    for entry in LOADED["limitations"]:
        assert entry["text"] in text, entry["id"]
    assert journey["modes_after"] == ["Review mode"], "the other review modes open once the twentieth is submitted"


def test_p7_the_engine_comparison_waits_for_the_lock_and_the_blind_pass_shows_the_whole_patient(journey, world):  # noqa: F811
    """FD-E4-01: a blind first impression is of the PATIENT. The two engines side by side are a technical
    difference, and reading it first would decide the impression instead of informing the judgment."""
    blind = {name for table in journey["landing"]["tables"] for row in table for name in row}
    # the whole patient, consciousness included, as ONE reading
    assert "Consciousness" in blind and "Minute" in blind, sorted(blind)
    # and nothing of the two engines before the lock
    assert "Room" not in blind and "Shared mechanism" not in blind, sorted(blind)
    assert not [name for name in blind if name.endswith("· room") or name.endswith("· model")], sorted(blind)
    assert "Technical differences" not in journey["text_landing"]
    # after the lock, on the same trajectory, the comparison is there in full
    credentials = page._faculty(world)
    at = _open(world, credentials)
    _answer(at)
    _button(at, gui.LOCK_LABEL).click().run()
    _check(at)
    after = {name for table in _snap(at)["tables"] for row in table for name in row}
    assert {"Minute", "Room", "Shared mechanism"} <= after, sorted(after)
    assert any(name.endswith("· room") for name in after) and any(name.endswith("· model") for name in after), \
        sorted(after)
    assert "Technical differences" in _everything(at)


def test_p8_a_resident_account_cannot_reach_this_review(world):  # noqa: F811
    at = page._open(world, page.RESIDENT, mode="stage3b")
    text = _everything(at)
    assert "Faculty Trajectory Review" not in text and "3B-M-A" not in text
    assert not old._charts(at)


def test_p9_every_turn_shows_what_the_model_expects_of_it_and_the_text_is_the_stored_one(journey):
    """The expected response is on the screen beside what was done; the observed one is the figure. Neither is a
    category, a priority or a provenance word: the expected line is the trace's own sentence, nothing else."""
    item = ITEMS[SCENARIOS[0]]
    text = journey["text_landing"]
    assert gui.EXPECTED_NOTE in text
    for row in item["timeline"]:
        assert row["expected"], row["n"]
    columns = {name for table in journey["landing"]["tables"] for line in table for name in line}
    assert "What the model expects of it" in columns, sorted(columns)
    shown = {line.get("What the model expects of it") for table in journey["landing"]["tables"] for line in table}
    for row in item["timeline"]:
        assert row["expected"] in shown, (row["n"], row["expected"][:60])
    for token in ("priority", "provenance", "MODEL_DERIVED", "AUTHORED", "OBSERVED", "Reasonable", "Temporizing"):
        assert token not in " ".join(row["expected"] for row in item["timeline"]), token


def test_p10_the_completion_screen_shows_the_limitations_and_nothing_of_the_mechanism(journey):
    """The summary is the ONLY screen that draws the limitations and the proposed categories, and it is the screen no
    earlier review scanned. Its fixed texts are checked for equality; everything else on it is scanned."""
    text = journey["text_complete"]
    for entry in LOADED["limitations"]:
        assert entry["text"] in text, entry["id"]
    assert _leaks(journey["complete"], FORBIDDEN_AT_THE_END) == []
    assert set(FORBIDDEN) - set(FORBIDDEN_AT_THE_END) == set(BY_DESIGN_AT_THE_END), "the exclusions are exactly the three declared above"


def test_p10_a_plan_whose_vasopressor_step_never_happened_says_so_on_the_real_page_before_the_lock(world):  # noqa: F811
    """FD-E4-05/06: the ten paths are conditional, so on the 72-year-old woman four plans never reach their
    vasopressor step and record a course identical to 3B-F-A's. A reviewer must read that WITH the actions and
    BEFORE locking a first impression, or they answer seven questions about an order the patient never received."""
    target = "3B-F-B"
    credentials = page._faculty(world)
    for scenario_id in SCENARIOS[:SCENARIOS.index(target)]:             # walk the sequence up to it, as a reviewer would
        log = _log_of(world, credentials, scenario_id)
        for question, value in ANSWERS.items():
            assert log.answer(question, value)["ok"]
        assert log.lock()["ok"] and log.set_overall("ACCEPT")["ok"] and log.submit()["ok"]
    at = _open(world, credentials)
    text = _everything(at)
    assert target in text, "the review did not land on the trajectory under test"
    item = ITEMS[target]
    # the order it never gave is on the screen, in the words of the order, with the reason
    assert "What the plan called for and never happened" in text
    assert item["not_reached"][0]["order"] in text and item["not_reached"][0]["why"] in text
    assert "3B-F-A" in text, "the screen does not name the course this one repeats"
    # and it is there BEFORE the lock, not among the technical differences
    assert "Technical differences" not in text
    assert text.index("What the plan called for and never happened") < text.index("Your first impression")
    # the trajectory that gave every step of its plan says nothing of the kind
    assert ITEMS["3B-M-B"]["not_reached"] == [] and ITEMS["3B-M-B"]["same_course_as"] is None
