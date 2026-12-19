"""FD-CT-12: the deterministic Management Trace on the REAL screens, with no AI.

What these tests protect.

* The resident opens "My encounters" and reads the record of that encounter -- in a program with **no API key**,
  which is the configuration where the interpretive synthesis does not exist (FD-MANDATE-06).
* The faculty member reads the SAME record on the attempt they are assessing, and reading it records nothing: no
  credit, no assessment, no change to the attempt.
* An older encounter -- stored before the Phase-0 fields existed -- still renders, and says what it does not have
  instead of inventing it.
* The screen says nothing a score would say, names no competency, and never presents the record as an analysis.
* A Spanish reader reads Spanish, and the resident's OWN words are never translated.
"""
import json
import re

import pytest

import clinical_trace as ct
import clinical_trace_view as view
from account_store import AccountStore
from progress_store import ProgressStore
from test_resident_pages import navigate, program, text_of          # noqa: F401  (the real program fixture)
from test_curriculum_app import open_app

JUDGEMENT = re.compile(r"\b(score|grade|satisfactory|insufficient|milestone|competenc|percentile|rank)\w*\b", re.I)


def _encounters(program):
    """The resident's own 'My encounters' page, in a program with no API key."""
    store, _, _, people, attempt_id = program
    at = open_app(people["resident-one"]["token"])
    navigate(at, "My encounters")
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    return at, store, people, attempt_id


# -- the resident ------------------------------------------------------------------------------------------------
def test_r1_the_resident_reads_the_recorded_trace_with_no_api_key_in_the_program(program, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    at, store, people, attempt_id = _encounters(program)
    text = text_of(at)
    assert "The record of this encounter, taken from what the simulator stored" in text
    assert "It is not an AI analysis" in text
    # the decisions of the encounter are on the page, one expander each, by minute
    labels = [item.label for item in at.expander]
    assert any(label.startswith("Decision 1 · minute") for label in labels), labels
    # and the record the screen shows is the record this module produces from the same events
    record = store.get_attempt(people["resident-one"]["token"], attempt_id)
    trace = view.trace_of(record)
    assert trace is not None and ct.problems(trace) == []
    assert trace["encounter"]["turns"]["value"] == len(view.events_of(record)) >= 1


def test_r2_the_section_says_nothing_a_score_would_say_and_never_calls_the_record_an_analysis(program):
    """Scanned where it can be scanned honestly: the words THIS module can write. The page around it carries the
    rubric's own reviewed wording ("Satisfactory", "before any score"), which is not this section's."""
    import ast
    from pathlib import Path
    source = Path(__file__).resolve().parent / "clinical_trace_view.py"
    said = [node.value for node in ast.walk(ast.parse(source.read_text(encoding="utf-8")))
            if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    for text in said:
        found = JUDGEMENT.search(text)
        # the only judgement words this module may write are the ones that DENY a judgement
        assert not found or "no decision that it was right or wrong" in text \
            or "nothing here is interpreted, scored or assessed" in text \
            or "names no competency" in text, text
    at, _, _, _ = _encounters(program)
    page = text_of(at)
    assert "not an AI analysis" in page
    assert [item.label for item in at.expander if item.label.startswith("Decision ")]


def test_r3_an_older_encounter_without_the_phase_0_fields_still_reads(program):
    """The fixture's own stored encounter is the older shape: no order ledger, no observation snapshot. It reads,
    and the record says what it does not have instead of inventing it."""
    store, _, _, people, attempt_id = program
    record = store.get_attempt(people["resident-one"]["token"], attempt_id)
    events = view.events_of(record)
    assert events and not any("trace_extensions" in event for event in events), "this fixture is the older shape"
    trace = view.trace_of(record)
    assert trace is not None and ct.problems(trace) == []
    step = trace["steps"][0]
    assert step["action"]["orders"]["provenance"] == ct.UNKNOWN          # there was no ledger to read
    assert step["action"]["orders"]["value"] is None
    rows = view.summary_rows(trace)
    assert rows and all(set(row) == {"Minute", "What was ordered", "What they said they expected",
                                     "What the encounter showed",
                                     "What they said they would reassess"} for row in rows)


def test_r4_a_resident_with_no_completed_encounter_sees_no_trace_section_and_no_error(program):
    at = open_app(program[3]["resident-two"]["token"])
    navigate(at, "My encounters")
    assert not at.exception
    assert "simulator stored" not in text_of(at)


def test_r5_a_spanish_reader_reads_spanish_and_their_own_words_are_not_translated(program):
    store, _, _, people, attempt_id = program
    at = open_app(people["resident-one"]["token"])
    at.session_state["presentation_language"] = "es"
    navigate(at, "My encounters")
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    text = text_of(at)
    assert "El registro de este encuentro, tomado de lo que el simulador guardó" in text
    assert "No es un análisis de IA" in text
    assert "The record of this encounter, taken from what the simulator stored" not in text
    # what the resident typed is shown as stored, in the language they typed it in
    record = store.get_attempt(people["resident-one"]["token"], attempt_id)
    said = [str((event.get("reasoning") or {}).get("expected_effect") or "") for event in view.events_of(record)]
    for words in [item for item in said if len(item) > 20]:
        assert words[:40] in text, words[:40]


# -- the faculty member ------------------------------------------------------------------------------------------
def test_f1_the_faculty_screen_shows_the_same_record_and_reading_it_records_nothing(program):
    """The attempt screen of the faculty member: the record is there, and opening it neither assesses nor credits."""
    from streamlit.testing.v1 import AppTest
    store, _, faculty, people, attempt_id = program
    before = ProgressStore(store).get_progress(faculty, people["resident-one"]["id"])["objectives"]
    page = """
import streamlit as st
from account_store import AccountStore
from progress_portal import render_attempt_assessment
store = AccountStore(st.session_state['database_url'], allow_sqlite=True)
token = st.session_state['test_token']
context = {'store': store, 'token': token, 'user': store.get_user(token)}
record = store.get_attempt(token, st.session_state['test_attempt'])
render_attempt_assessment(context, record)
"""
    at = AppTest.from_string(page, default_timeout=60)
    at.session_state["database_url"] = store._url
    at.session_state["test_token"] = faculty
    at.session_state["test_attempt"] = attempt_id
    at.run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    assert any(item.label == "Read the recorded Management Trace" for item in at.expander), \
        [item.label for item in at.expander]
    text = text_of(at)
    assert "The same record the resident sees" in text
    assert "Where each line of this record comes from" in [item.label for item in at.expander]
    after = ProgressStore(store).get_progress(faculty, people["resident-one"]["id"])["objectives"]
    assert json.dumps(after, sort_keys=True) == json.dumps(before, sort_keys=True), "reading recorded nothing"


def test_f2_the_record_is_read_with_no_profile_so_the_screen_carries_no_model_expectation(program):
    """A profile's expected effects belong to the development environment that declares them, not to a screen."""
    store, _, _, people, attempt_id = program
    record = store.get_attempt(people["resident-one"]["token"], attempt_id)
    trace = view.trace_of(record)
    assert view.PROFILE is ct.NO_PROFILE
    assert trace["encounter"]["profile"]["value"] == "NONE"
    assert all(step["expected_by_model"]["value"] is None for step in trace["steps"])
    assert ct.claim_problems(trace) == []


def test_f3_no_language_model_is_reached_by_either_screen():
    """The same check the record itself passes, for the module that puts it on a screen."""
    import ast
    from pathlib import Path
    source = Path(__file__).resolve().parent / "clinical_trace_view.py"
    tree = ast.parse(source.read_text(encoding="utf-8"))
    imports = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
               for alias in node.names}
    imports |= {str(node.module).split(".")[0] for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom) and node.module}
    for banned in ("openai", "management_trace_analysis", "management_trace_portal", "faculty_analysis",
                   "ai_interpreter", "family_engine", "clinical_core", "runtime_authority"):
        assert banned not in imports, (banned, sorted(imports))
    text = source.read_text(encoding="utf-8").lower()
    for word in ("api_key", "prompt_version", "gpt-", "openai"):
        assert word not in text, word


# -- what is kept with the encounter, and what the code of the day reads ------------------------------------------
def test_r6_the_page_shows_the_reading_kept_with_the_encounter_and_offers_a_newer_one_beside_it(program,
                                                                                                monkeypatch):
    """FD-CT-16's reading rule, on the real page: the record kept when the encounter closed is the one shown, and
    a newer reading of the same evidence is offered BESIDE it, never in its place."""
    from clinical_trace_store import ClinicalTraceStore
    store, _, _, people, attempt_id = program
    token = people["resident-one"]["token"]
    kept = ClinicalTraceStore(store).record(token, attempt_id)
    at = open_app(token)
    navigate(at, "My encounters")
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    text = text_of(at)
    assert "This is the record kept with the encounter when it closed." in text
    assert "A newer reading of the same evidence exists" not in text        # same code, same reading
    # now the code of the day reads it differently: both readings exist, and the kept one is still the one shown
    monkeypatch.setattr(ct, "VERSION", "CT-TEST-NEXT")
    later = open_app(token)
    navigate(later, "My encounters")
    assert not later.exception
    said = text_of(later)
    assert "This is the record kept with the encounter when it closed." in said
    assert "A newer reading of the same evidence exists" in said
    assert ClinicalTraceStore(store).for_this_encounter(token, attempt_id)["trace_digest"] == kept["trace_digest"]
