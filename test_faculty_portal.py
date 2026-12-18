"""Real form behavior: AI is optional, private and never auto-submits credit."""
from copy import deepcopy
import json

import pytest
from streamlit.testing.v1 import AppTest

from account_store import AccountError
from faculty_analysis import FacultyAnalysisError
from faculty_analysis_store import FacultyBriefStore
from progress_store import ProgressStore
from test_faculty_analysis_store import cohort, completed_attempt, brief


APP = """
import streamlit as st
from account_store import AccountStore
from faculty_portal import render_faculty_analysis
from progress_portal import render_attempt_assessment
store = AccountStore(st.session_state['database_url'], allow_sqlite=True)
token = st.session_state['test_token']
context = {'store': store, 'token': token, 'user': store.get_user(token)}
record = store.get_attempt(token, st.session_state['test_attempt'])
render_faculty_analysis(context, record)
render_attempt_assessment(context, record)
"""


def page(cohort, attempt_id, actor="faculty"):
    accounts, _, users = cohort
    app = AppTest.from_string(APP, default_timeout=15)
    app.session_state["database_url"] = accounts._url
    app.session_state["test_token"] = users[actor]["token"]
    app.session_state["test_attempt"] = attempt_id
    app.run()
    assert not app.exception
    return app


def widget(app, kind, label):
    return next(item for item in getattr(app, kind) if item.label == label)


def setup_brief(cohort, recommendation="satisfactory", assistance="guided"):
    accounts, storage, users = cohort
    attempt_id = completed_attempt(accounts, users["resident"]["token"])
    record = accounts.get_attempt(users["faculty"]["token"], attempt_id)
    report = brief(record, assistance)
    row = report["analysis"]["objectives"][0]
    row.update(recommendation=recommendation, evidence_refs=["trace:0"])
    if recommendation != "insufficient_evidence":
        row.update(depth="integrated", autonomy=None if assistance == "unknown" else assistance)
    report = storage.save(users["faculty"]["token"], attempt_id, report)
    return attempt_id, report


def count(cohort, objective_id="TD1"):
    accounts, _, users = cohort
    result = ProgressStore(accounts).get_progress(users["resident"]["token"])
    return next(row["count"] for row in result["objectives"] if row["objective_id"] == objective_id)


def test_loading_rerunning_and_pdf_never_grant_credit_then_faculty_edit_is_saved(cohort):
    attempt_id, report = setup_brief(cohort)
    app = page(cohort, attempt_id)
    assert count(cohort) == 0
    widget(app, "button", "Load AI suggestion into editable form").click().run()
    assert not app.exception
    assert widget(app, "selectbox", "Observed depth").value == "integrated"
    assert widget(app, "selectbox", "Observed autonomy").value == "guided"
    assert widget(app, "selectbox", "Faculty assessment decision").value == "Satisfactory"
    app.run()
    assert count(cohort) == 0
    widget(app, "button", "Record objective assessment").click().run()
    assert any("confirm your review" in item.value for item in app.error)
    assert count(cohort) == 0
    widget(app, "text_area", "Faculty rationale and feedback").set_value("Faculty independently reviewed the selected evidence and amended this feedback.")
    widget(app, "checkbox", "I reviewed the AI draft and confirmed the assessment fields").set_value(True)
    widget(app, "button", "Record objective assessment").click().run()
    assert not app.exception
    assert count(cohort) == 1
    accounts, _, users = cohort
    goal = ProgressStore(accounts).get_progress(users["resident"]["token"])["objectives"][0]
    assert goal["observations"][0]["notes"].startswith("Faculty independently")
    with accounts._transaction() as connection:
        row = accounts._execute(connection, "SELECT details_json FROM mrs_progress_audit WHERE action = 'credited'").fetchone()
    assert json.loads(row["details_json"])["ai_brief_id"] == report["brief_id"]


def test_insufficient_evidence_is_unanswered_not_an_automatic_failed_assessment(cohort):
    attempt_id, _ = setup_brief(cohort, "insufficient_evidence", "unknown")
    app = page(cohort, attempt_id)
    widget(app, "button", "Load AI suggestion into editable form").click().run()
    for label in ("Faculty assessment decision", "Observed depth", "Observed autonomy"):
        assert widget(app, "selectbox", label).value is None
    widget(app, "checkbox", "I reviewed the AI draft and confirmed the assessment fields").set_value(True)
    widget(app, "button", "Record objective assessment").click().run()
    assert not app.exception
    assert count(cohort) == 0
    accounts, _, users = cohort
    assert ProgressStore(accounts).get_progress(users["resident"]["token"])["objectives"][0]["assessed_count"] == 0


def test_unknown_autonomy_requires_faculty_input_and_draft_does_not_bleed_between_objectives(cohort):
    attempt_id, _ = setup_brief(cohort, assistance="unknown")
    app = page(cohort, attempt_id)
    widget(app, "button", "Load AI suggestion into editable form").click().run()
    assert widget(app, "selectbox", "Observed autonomy").value is None
    widget(app, "text_area", "Faculty rationale and feedback").set_value("Unsaved TD1-specific edit")
    widget(app, "selectbox", "Objective observed in this encounter").set_value("C4").run()
    assert widget(app, "text_area", "Faculty rationale and feedback").value != "Unsaved TD1-specific edit"
    # The TD1 draft does not bleed into C4: its decision starts unanswered.
    assert widget(app, "selectbox", "Faculty assessment decision").value is None
    assert count(cohort) == 0


def test_resident_never_receives_private_brief_or_draft_controls(cohort):
    attempt_id, _ = setup_brief(cohort)
    app = page(cohort, attempt_id, "resident")
    assert not app.button and not app.selectbox and not app.dataframe
    assert not app.get("download_button")


def test_concise_and_full_downloads_reuse_saved_analysis_without_credit(cohort):
    attempt_id, report = setup_brief(cohort)
    app = page(cohort, attempt_id)
    labels = [item.label for item in app.get("download_button")]
    assert "Download 2-page faculty brief (PDF)" in labels
    assert "Download full faculty analysis (PDF)" in labels
    app.run()
    assert count(cohort) == 0
    accounts, storage, users = cohort
    assert storage.get_latest(users["faculty"]["token"], attempt_id)["brief_id"] == report["brief_id"]


def test_compact_layout_failure_preserves_full_report_and_manual_assessment(cohort, monkeypatch):
    import faculty_portal
    render = faculty_portal.render_faculty_brief_pdf
    def oversized(report, record, *, compact=True, app_url=None, assessment=None, language=None,
                  translate=None):
        if compact:
            raise ValueError("Content exceeds compact page budget")
        return render(report, record, compact=False, app_url=app_url, assessment=assessment,
                      language=language, translate=translate)
    monkeypatch.setattr(faculty_portal, "render_faculty_brief_pdf", oversized)
    attempt_id, _ = setup_brief(cohort)
    app = page(cohort, attempt_id)
    assert any("could not be fitted" in item.value for item in app.warning)
    assert any(item.label == "Download full faculty analysis (PDF)" for item in app.get("download_button"))
    assert widget(app, "button", "Record objective assessment")
    assert count(cohort) == 0


@pytest.mark.parametrize("url", ["https://user:password@example.org/", "https://example.org/?token=private", "javascript:alert(1)", "https://example.org/#secret", "https://[invalid/"])
def test_public_pdf_url_rejects_credentials_and_private_query_parameters(monkeypatch, url):
    import faculty_portal
    monkeypatch.setattr(faculty_portal, "_secret", lambda *args: url)
    assert faculty_portal._public_app_url() is None


def test_a_newer_brief_invalidates_the_loaded_draft_and_its_acknowledgement(cohort):
    """The draft came from one brief. A brief written later -- for instance under a
    newer assistance declaration -- makes it stale; the earlier brief stays on record."""
    accounts, storage, users = cohort
    attempt_id, first = setup_brief(cohort, assistance="independent")
    app = page(cohort, attempt_id)
    widget(app, "button", "Load AI suggestion into editable form").click().run()
    widget(app, "checkbox", "I reviewed the AI draft and confirmed the assessment fields").set_value(True).run()
    assert widget(app, "selectbox", "Observed autonomy").value == "independent"
    record = accounts.get_attempt(users["faculty"]["token"], attempt_id)
    later = storage.save(users["faculty"]["token"], attempt_id, brief(record, "guided"))
    app.run()
    assert not app.exception
    assert widget(app, "selectbox", "Observed autonomy").value != "independent"
    assert not any(item.label == "I reviewed the AI draft and confirmed the assessment fields" for item in app.checkbox)
    assert later["brief_id"] != first["brief_id"]
    assert count(cohort) == 0


def test_expired_staff_session_is_handled_before_private_report_access(cohort):
    from faculty_portal import _staff_record
    accounts, _, users = cohort
    attempt_id, _ = setup_brief(cohort)
    token = users["faculty"]["token"]
    context = {"store": accounts, "token": token, "user": accounts.get_user(token)}
    record = accounts.get_attempt(token, attempt_id)
    accounts.logout(token)
    with pytest.raises(AccountError, match="Faculty analysis"):
        _staff_record(context, record)


def test_private_pdf_download_rechecks_role_even_with_cached_bytes(cohort, monkeypatch):
    import faculty_portal
    accounts, _, users = cohort
    attempt_id, report = setup_brief(cohort)
    token = users["faculty"]["token"]
    context = {"store": accounts, "token": token, "user": accounts.get_user(token)}
    record = accounts.get_attempt(token, attempt_id)
    cache = {}
    downloads = []
    monkeypatch.setattr(faculty_portal.st, "session_state", cache)
    monkeypatch.setattr(faculty_portal, "render_faculty_brief_pdf", lambda *args, **kwargs: b"%PDF-fixture")
    monkeypatch.setattr(faculty_portal.st, "download_button", lambda *args, **kwargs: downloads.append(args))
    faculty_portal._pdf_download(context, report, record, compact=True)
    assert len(downloads) == 1 and cache
    accounts.logout(token)
    with pytest.raises(AccountError):
        faculty_portal._pdf_download(context, report, record, compact=True)
    owner_context = {"store": accounts, "token": users["resident"]["token"], "user": context["user"]}
    with pytest.raises(AccountError):
        faculty_portal._pdf_download(owner_context, report, record, compact=True)
    assert len(downloads) == 1


def test_brief_reload_error_does_not_relabel_loaded_ai_fields_as_manual(cohort, monkeypatch):
    import faculty_portal
    attempt_id, _ = setup_brief(cohort)
    app = page(cohort, attempt_id)
    widget(app, "button", "Load AI suggestion into editable form").click().run()
    def fail(*args, **kwargs):
        raise AccountError("The saved faculty analysis could not be read.")
    monkeypatch.setattr(faculty_portal, "_current_report", fail)
    app.run()
    assert not app.exception
    assert widget(app, "selectbox", "Faculty assessment decision").value == "Satisfactory"
    assert not widget(app, "checkbox", "I reviewed the AI draft and confirmed the assessment fields").value
    widget(app, "button", "Record objective assessment").click().run()
    assert count(cohort) == 0
    assert any("confirm your review" in item.value for item in app.error)


def test_generation_is_explicit_saved_once_and_rerun_uses_saved_result(cohort, monkeypatch):
    import faculty_portal
    accounts, storage, users = cohort
    attempt_id = completed_attempt(accounts, users["resident"]["token"])
    calls = []
    monkeypatch.setattr(faculty_portal, "_secret", lambda name, default="": "fixture-key" if name == "OPENAI_API_KEY" else "fixture-model")
    def generate(record, **kwargs):
        calls.append(record["id"])
        # The declared context arrives as a snapshot, never as an autonomy level.
        assert kwargs["context"]["assistance"]["value"] == "not_reported"
        assert "assistance_context" not in kwargs
        return brief(record)
    monkeypatch.setattr(faculty_portal, "generate_faculty_brief", generate)
    app = page(cohort, attempt_id)
    assert calls == []
    widget(app, "button", "Generate AI faculty brief").click().run()
    assert not app.exception and calls == [attempt_id]
    assert storage.get_latest(users["faculty"]["token"], attempt_id)
    assert app.get("download_button")
    app.run()
    assert calls == [attempt_id] and count(cohort) == 0


def test_provider_failure_keeps_manual_evaluation_available(cohort, monkeypatch):
    import faculty_portal
    accounts, storage, users = cohort
    attempt_id = completed_attempt(accounts, users["resident"]["token"])
    monkeypatch.setattr(faculty_portal, "_secret", lambda name, default="": "fixture-value")
    def fail(*args, **kwargs):
        raise FacultyAnalysisError("Faculty analysis could not be generated. No assessment was recorded.")
    monkeypatch.setattr(faculty_portal, "generate_faculty_brief", fail)
    app = page(cohort, attempt_id)
    widget(app, "button", "Generate AI faculty brief").click().run()
    assert not app.exception
    assert app.error
    assert widget(app, "button", "Record objective assessment")
    assert storage.get_latest(users["faculty"]["token"], attempt_id) is None


def test_progress_rejects_attribution_to_another_encounter(cohort):
    attempt_id, report = setup_brief(cohort)
    accounts, _, users = cohort
    second = completed_attempt(accounts, users["resident"]["token"])
    with pytest.raises(AccountError, match="does not match"):
        ProgressStore(accounts).assess(users["faculty"]["token"], second, "TD1", {
            "satisfactory": True, "depth": "integrated", "autonomy": "guided",
            "context": "Synthetic test", "evidence_refs": ["trace:0"], "notes": "Faculty reviewed.",
            "ai_brief_id": report["brief_id"],
        })
    assert count(cohort) == 0


def test_an_objective_the_brief_does_not_cover_is_assessed_by_hand_and_never_crashes(cohort):
    """The brief covers the objectives of the prompt that WROTE it; the screen offers every objective this encounter
    is eligible for. Choosing one the brief does not cover used to raise StopIteration and take the page down
    (observed on the development app). It must simply say there is nothing to load."""
    attempt_id, report = setup_brief(cohort)
    covered = {row["objective_id"] for row in report["analysis"]["objectives"]}
    app = page(cohort, attempt_id)
    chooser = widget(app, "selectbox", "Objective observed in this encounter")
    # The selector's options are the LABELS it shows; its value is the objective's own id.
    offered = [str(label).split(" \u00b7 ")[0] for label in chooser.options]
    uncovered = [item for item in offered if item not in covered]
    assert uncovered, "this encounter offers only objectives the brief covers: the case under test cannot arise"
    chooser.set_value(uncovered[0]).run()
    assert widget(app, "selectbox", "Objective observed in this encounter").value == uncovered[0]
    assert not app.exception, [str(item.value)[:300] for item in app.exception]
    text = " ".join(item.value for item in app.caption)
    assert "does not cover this objective" in text, text
    # ...and nothing of an AI draft is offered or loaded for it.
    assert not any(item.label == "Load AI suggestion into editable form" for item in app.button)
    assert not any("AI draft loaded" in item.value for item in app.info)


def test_every_objective_of_every_assigned_challenge_opens_without_taking_the_page_down(cohort):
    """The screen is swept as a reviewer uses it: each challenge a resident of this cohort can attempt, with an
    OLD brief on record (the one a deployment carries, written before the dynamic objective list), and every
    objective the screen offers chosen in turn. Nothing may raise: the page going down is what a reviewer loses."""
    import curriculum
    from test_faculty_analysis_store import add_resident, brief as _brief
    accounts, storage, users = cohort
    add_resident(accounts, users, "third_year", 3)   # R3-01 belongs to the third year: without one it is never swept
    payload = {"schema_version": "mrs_attempt_v1",
               "session": {"review_completed": True, "management_trace": [
                   {"execution_status": "executed", "learner_input": "Reassess the patient in three minutes.",
                    "decision_time_min": 0, "response_time_min": 3,
                    "reasoning": {"problem_representation": "A synthetic working model"},
                    "state_before": {"observable": {"mental_status": "alert"}},
                    "state_after": {"observable": {"mental_status": "alert"}}}]}}
    swept, failures = [], []
    for challenge_id in list(curriculum.CHALLENGES):
        attempt_id = None
        for who in ("resident", "other", "third_year"):         # the three stages: PGY-1, PGY-2 and PGY-3
            try:
                attempt_id = accounts.create_attempt(users[who]["token"], challenge_id, {"presentation": "Synthetic test encounter"})
            except AccountError:
                continue
            accounts.save_attempt(users[who]["token"], attempt_id, payload, status="completed")
            break
        if attempt_id is None:
            continue                                            # no resident of this cohort is assigned that challenge
        record = accounts.get_attempt(users["faculty"]["token"], attempt_id)
        storage.save(users["faculty"]["token"], attempt_id, _brief(record, "guided"))
        app = page(cohort, attempt_id)
        chooser = widget(app, "selectbox", "Objective observed in this encounter")
        for objective_id in [str(label).split(" \u00b7 ")[0] for label in chooser.options]:
            widget(app, "selectbox", "Objective observed in this encounter").set_value(objective_id).run()
            swept.append((challenge_id, objective_id))
            if app.exception:
                failures.append((challenge_id, objective_id, str(app.exception[0].value)[:200]))
    assert len(swept) >= 60, swept                               # the sweep really ran
    assert {challenge for challenge, _ in swept} == set(curriculum.CHALLENGES), (
        "every assigned challenge is reached, R3-01 included")
    assert [objective for challenge, objective in swept if challenge == "R3-01"], "R3-01 was swept"
    assert failures == [], failures
