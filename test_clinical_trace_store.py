"""FD-CT-17: the persistence of the three layers, and what each one may never do to another.

What these tests protect.

* A representation is stored ONCE per (attempt, version), and storing it again returns the stored one: idempotent,
  never a second row, never an edit.
* **A code update does not overwrite.** A newer version writes a NEW row that names the previous one, and the
  previous one is still readable afterwards, byte for byte.
* The same events under the same version must give the same bytes: a write that would differ is refused as the
  defect it is, not applied.
* An interpretation is bound to the representation it read, cannot be stored without it, and never enters it.
* An incomplete or abandoned encounter stores nothing, and says why.
* A historical encounter -- stored before this contract existed -- gets its first representation when asked, with
  no change to the attempt.
* Reading or writing any of this records no assessment, no credit and no objective.
"""
import json
import time
import uuid

import pytest

import clinical_trace as ct
import clinical_trace_store as store_module
import clinical_trace_view as view
import curricular_sources as cs
import curricular_view as cv
from account_store import AccountError, AccountStore
from clinical_trace_store import ClinicalTraceStore, TraceStoreError
from progress_store import ProgressStore

EVENTS = [
    {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
     "learner_input": "Give 250 mL of crystalloid and reassess perfusion in five minutes.",
     "reasoning": {"problem_representation": "Hypoperfusion with a tachycardia the findings explain.",
                   "management_priority": "Restore perfusion first.",
                   "expected_effect": "I expect the heart rate to fall.",
                   "reassessment_target": "Refill and heart rate in five minutes.",
                   "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                       "expected_effect": "stated", "reassessment_target": "stated"}},
     "execution_status": "executed",
     "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
     "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}}},
]


def _payload(*, review_completed=True, events=None):
    return {"schema_version": "mrs_attempt_v1",
            "session": {"review_completed": review_completed,
                        # an EXPLICIT empty list is an encounter with no decision, not "use the default"
                        "management_trace": [dict(event) for event in
                                             (EVENTS if events is None else events)]}}


@pytest.fixture
def cohort(tmp_path):
    accounts = AccountStore(f"sqlite:///{tmp_path / 'accounts.sqlite3'}", allow_sqlite=True)
    users = {}
    with accounts._transaction(write=True) as connection:
        for username, role, year in (("admin", "admin", None), ("faculty", "faculty", None),
                                     ("resident", "resident", 2), ("other", "resident", 2)):
            user_id = uuid.uuid4().hex
            accounts._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                              (user_id, username, "unused-fixture-password-hash", role, year, int(time.time())))
            users[username] = {"id": user_id, "token": accounts._new_session(connection, user_id)}
    return accounts, ClinicalTraceStore(accounts), users


def _attempt(accounts, token, *, status="completed", review_completed=True, events=None):
    attempt_id = accounts.create_attempt(token, "R1-03", {"presentation": "Synthetic encounter"})
    accounts.save_attempt(token, attempt_id, _payload(review_completed=review_completed, events=events),
                          status=status)
    return attempt_id


# -- layer B -----------------------------------------------------------------------------------------------------
def test_s1_a_representation_is_stored_once_and_storing_it_again_returns_the_stored_one(cohort):
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = _attempt(accounts, token)
    first = store.record(token, attempt_id)
    again = store.record(token, attempt_id)
    assert first["trace_digest"] == again["trace_digest"] and first["created_at"] == again["created_at"]
    assert len(store.representations(token, attempt_id)) == 1, "idempotent: one reading, one row"
    assert first["version"] == ct.VERSION and first["schema"] == ct.SCHEMA
    assert first["supersedes"] is None
    # and it is the reading of THESE events
    record = accounts.get_attempt(token, attempt_id)
    assert first["events_digest"] == ct.digest(view.events_of(record))
    assert ct.reads_the_same_events(first["record"], view.events_of(record))
    assert ct.problems(first["record"]) == []


def test_s2_a_newer_version_writes_a_successor_and_never_touches_the_one_before(cohort, monkeypatch):
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = _attempt(accounts, token)
    before = store.record(token, attempt_id)
    monkeypatch.setattr(ct, "VERSION", "CT-TEST-NEXT")
    after = store.record(token, attempt_id)
    assert after["version"] == "CT-TEST-NEXT" and after["trace_digest"] != before["trace_digest"]
    assert after["supersedes"] == {"version": before["version"], "trace_digest": before["trace_digest"]}
    # the same evidence, two readings, both kept
    assert after["events_digest"] == before["events_digest"]
    kept = store.representations(token, attempt_id)
    assert [item["version"] for item in kept] == [before["version"], "CT-TEST-NEXT"]
    assert kept[0]["record"] == before["record"], "the earlier reading is still there, byte for byte"


def test_s3_the_same_events_under_the_same_version_must_give_the_same_bytes(cohort, monkeypatch):
    """A second write that would differ under the same version is a defect of the reader, not an update."""
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = _attempt(accounts, token)
    store.record(token, attempt_id)
    monkeypatch.setattr(ct, "RECORD_TYPE", "SOMETHING_ELSE")      # same version, other content
    with pytest.raises(TraceStoreError) as refused:
        store.record(token, attempt_id)
    assert "defect, not an update" in str(refused.value)
    assert len(store.representations(token, attempt_id)) == 1


def test_s4_an_unfinished_or_empty_encounter_stores_nothing_and_says_why(cohort):
    accounts, store, users = cohort
    token = users["resident"]["token"]
    unfinished = _attempt(accounts, token, status="active")
    with pytest.raises(TraceStoreError) as refused:
        store.record(token, unfinished)
    assert "not finalized" in str(refused.value)
    unlocked = _attempt(accounts, token, review_completed=False)
    with pytest.raises(TraceStoreError):
        store.record(token, unlocked)
    abandoned = _attempt(accounts, token, status="abandoned")
    with pytest.raises(TraceStoreError):
        store.record(token, abandoned)
    empty = _attempt(accounts, token, events=[])
    with pytest.raises(TraceStoreError) as refused:
        store.record(token, empty)
    assert "recorded no decision" in str(refused.value)
    assert store.representations(token, unfinished) == [] and store.representations(token, empty) == []


def test_s5_a_stored_reading_is_shown_only_beside_the_evidence_it_read(cohort):
    """The binding that makes the whole contract work -- and the reason it cannot be broken from above: the
    attempt store itself refuses to change a closed encounter, so stored evidence never moves under a reading."""
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = _attempt(accounts, token)
    kept = store.record(token, attempt_id)
    assert store.for_this_encounter(token, attempt_id)["trace_digest"] == kept["trace_digest"]
    with pytest.raises(AccountError) as refused:          # the evidence of a closed encounter is read-only
        accounts.save_attempt(token, attempt_id, _payload(events=EVENTS + [
            dict(EVENTS[0], decision_time_min=5, response_time_min=10)]), status="completed")
    assert "read-only" in str(refused.value)
    # a reading of OTHER evidence is simply not this encounter's: the digest says so, whatever else it says
    other = _attempt(accounts, token, events=[dict(EVENTS[0], decision_time_min=7, response_time_min=12)])
    assert store.for_this_encounter(token, other) is None
    assert store.record(token, other)["events_digest"] != kept["events_digest"]
    live = store_module.stored_or_live(store, token, accounts.get_attempt(token, attempt_id))
    assert live["stored"]["trace_digest"] == kept["trace_digest"] and live["successor"] is False


def test_s6_a_historical_encounter_gets_its_first_representation_without_changing_the_attempt(cohort):
    """An attempt stored before this contract existed: no representation, and nothing about it changes when one
    is finally written."""
    accounts, store, users = cohort
    token = users["resident"]["token"]
    older = [{"decision_time_min": 0, "response_time_min": 3, "learner_input": "Reassess in three minutes.",
              "reasoning": {}, "state_before": {"observable": {"sbp": 100}},
              "state_after": {"observable": {"sbp": 102}}}]           # no Phase-0 fields at all
    attempt_id = _attempt(accounts, token, events=older)
    assert store.for_this_encounter(token, attempt_id) is None
    before = accounts.get_attempt(token, attempt_id)
    kept = store.record(token, attempt_id)
    after = accounts.get_attempt(token, attempt_id)
    assert json.dumps(after["payload"], sort_keys=True) == json.dumps(before["payload"], sort_keys=True)
    assert after["revision"] == before["revision"], "writing a representation is not a change of the attempt"
    assert kept["record"]["steps"][0]["action"]["orders"]["provenance"] == ct.UNKNOWN
    assert store_module.stored_or_live(store, token, after)["stored"]["trace_digest"] == kept["trace_digest"]


def test_s7_a_resident_reaches_no_other_resident_s_record(cohort):
    accounts, store, users = cohort
    attempt_id = _attempt(accounts, users["resident"]["token"])
    store.record(users["resident"]["token"], attempt_id)
    with pytest.raises(AccountError):
        store.record(users["other"]["token"], attempt_id)
    with pytest.raises(AccountError):
        store.representations(users["other"]["token"], attempt_id)
    assert store.representations(users["faculty"]["token"], attempt_id)      # faculty may read it


# -- layer C -----------------------------------------------------------------------------------------------------
def test_s8_an_interpretation_is_bound_to_the_representation_it_read(cohort):
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = _attempt(accounts, token)
    framework = cs.framework_from_challenge("R1-03")
    with pytest.raises(TraceStoreError) as refused:
        store.interpret(token, attempt_id, framework)
    assert "Store the representation" in str(refused.value)
    kept = store.record(token, attempt_id)
    reading = store.interpret(token, attempt_id, framework, framework_version="1.1.0")
    assert reading["trace_digest"] == kept["trace_digest"]
    assert reading["framework_id"] == framework.id and reading["framework_version"] == "1.1.0"
    assert store.interpret(token, attempt_id, framework, framework_version="1.1.0")["created_at"] == \
        reading["created_at"], "idempotent"
    assert len(store.interpretations(token, attempt_id)) == 1
    # another version of the same framework is another reading, beside it
    store.interpret(token, attempt_id, framework, framework_version="1.2.0")
    assert {item["framework_version"] for item in store.interpretations(token, attempt_id)} == {"1.1.0", "1.2.0"}


def test_s9_an_interpretation_never_enters_the_representation(cohort):
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = _attempt(accounts, token)
    kept = store.record(token, attempt_id)
    store.interpret(token, attempt_id, cs.framework_from_challenge("R1-03"), framework_version="1.1.0")
    again = store.representations(token, attempt_id)[0]
    assert again["record"] == kept["record"], "the stored record did not move"
    assert ct.problems(again["record"]) == []
    # the record's own closing legend NAMES what it excludes ("a criterion is read onto it by a curricular
    # layer that never writes it"), so what is scanned is the body, not that sentence
    said = json.dumps({key: value for key, value in again["record"].items() if key != "what_it_is_not"})
    assert "criterion" not in said and "framework" not in said and cs.NOT_APPROVED not in said


def test_s10_storing_any_of_this_records_no_assessment_and_no_credit(cohort):
    accounts, store, users = cohort
    token, faculty = users["resident"]["token"], users["faculty"]["token"]
    attempt_id = _attempt(accounts, token)
    progress = ProgressStore(accounts)
    before = progress.get_progress(faculty, users["resident"]["id"])["objectives"]
    store.record(token, attempt_id)
    store.interpret(faculty, attempt_id, cs.framework_from_challenge("R1-03"), framework_version="1.1.0")
    after = progress.get_progress(faculty, users["resident"]["id"])["objectives"]
    assert json.dumps(after, sort_keys=True) == json.dumps(before, sort_keys=True)
    for row in after:
        assert not row.get("observations"), "no observation was recorded by storing a reading"


def test_s11_retention_is_not_implemented_because_it_is_a_policy(cohort):
    """Said in code, not only in a document: nothing here deletes, and nothing here expires."""
    import ast
    from pathlib import Path
    source = (Path(__file__).resolve().parent / "clinical_trace_store.py").read_text(encoding="utf-8")
    assert "DELETE" not in source.upper().replace("DELETED", ""), "this store deletes nothing"
    tree = ast.parse(source)
    names = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    assert not {"purge", "prune", "expire", "delete"} & names
    assert "institutional policy" in source


# -- the write where the evidence becomes final ------------------------------------------------------------------
PAGE = """
import streamlit as st
from account_store import AccountStore
import curriculum_runtime
store = AccountStore(st.session_state['database_url'], allow_sqlite=True)
token = st.session_state['test_token']
context = {'store': store, 'token': token, 'user': store.get_user(token)}
st.session_state['_attempt_id'] = st.session_state['test_attempt']
st.session_state['_attempt_revision'] = st.session_state['test_revision']
st.session_state['review_completed'] = True
st.session_state['management_trace'] = st.session_state['test_events']
st.session_state['_written'] = curriculum_runtime.write_session(context, 'completed')
"""


def test_s12_closing_an_encounter_keeps_its_representation_and_a_failure_never_blocks_the_close(cohort, monkeypatch):
    """The write happens where the evidence becomes final -- and only there. A read never writes, and a store that
    cannot write must not stop an encounter from closing."""
    from streamlit.testing.v1 import AppTest
    accounts, store, users = cohort
    token = users["resident"]["token"]
    attempt_id = accounts.create_attempt(token, "R1-03", {"presentation": "Synthetic encounter"})
    record = accounts.get_attempt(token, attempt_id)
    at = AppTest.from_string(PAGE, default_timeout=60)
    at.session_state["database_url"] = accounts._url
    at.session_state["test_token"] = token
    at.session_state["test_attempt"] = attempt_id
    at.session_state["test_revision"] = record["revision"]
    at.session_state["test_events"] = [dict(event) for event in EVENTS]
    at.run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    assert at.session_state["_written"] is None, "the encounter was saved"
    kept = store.representations(token, attempt_id)
    assert len(kept) == 1 and kept[0]["version"] == ct.VERSION
    assert kept[0]["events_digest"] == ct.digest([dict(event) for event in EVENTS])
    # and when the store cannot write, the encounter still closes
    second = accounts.create_attempt(token, "R1-03", {"presentation": "Synthetic encounter"})
    monkeypatch.setattr(store_module.ClinicalTraceStore, "record",
                        lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("no store today")))
    other = AppTest.from_string(PAGE, default_timeout=60)
    other.session_state["database_url"] = accounts._url
    other.session_state["test_token"] = token
    other.session_state["test_attempt"] = second
    other.session_state["test_revision"] = accounts.get_attempt(token, second)["revision"]
    other.session_state["test_events"] = [dict(event) for event in EVENTS]
    other.run()
    assert not other.exception
    assert other.session_state["_written"] is None, "the save succeeded even though the reading could not be kept"
    assert accounts.get_attempt(token, second)["status"] == "completed"
