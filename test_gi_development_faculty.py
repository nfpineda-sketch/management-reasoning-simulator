"""The successor can be exercised in the actual faculty lab presentation."""
import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture  # noqa: F401 (explicit preview fixture)
from pathlib import Path
from copy import deepcopy

import candidate_lab
from laboratory_route.faculty import FacultySession
from test_gi_development_source_control import VOLUME, CONSULT, LABS


def configure(monkeypatch, tmp_path):
    for name in (*candidate_lab.AUTHORITY_FLAGS, *candidate_lab.PILOT_FLAGS,
                 *candidate_lab.OTHER_ENVIRONMENTS, candidate_lab.CERTIFICATION_PREVIEW_FLAG):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv(candidate_lab.FLAG, "on")
    monkeypatch.setenv(candidate_lab.SHADOW_FLAG, candidate_lab.SHADOW_MODE)
    monkeypatch.setenv("MRS_OFFLINE_CASES", "1")
    monkeypatch.setenv(candidate_lab.STORE_FLAG, str(tmp_path))


def test_faculty_session_exposes_only_released_specimens_and_replays_source(monkeypatch, tmp_path):
    configure(monkeypatch, tmp_path)
    session = FacultySession("gi_bleed_72f")
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS):
        result = session.order(text)
        assert result["executed"] and not result["clock_problems"]
    evidence = session.route_evidence()
    assert session.minute == 75
    assert evidence["source_checks"][0]["completed_at"] == 75
    assert len(evidence["specimens"]) == 2
    assert all(item["released_at_min"] is not None for item in evidence["specimens"].values())
    assert session.dossier()["development_gi_route"] == evidence
    assert evidence["knowledge_not_inferred"]
    monkeypatch.setenv(candidate_lab.AUTHORITY_FLAGS[0], "on")
    with pytest.raises(candidate_lab.LabRefused):
        session.order("Reassess in 15 minutes.")


def test_standalone_page_shows_real_results_at_release(monkeypatch, tmp_path):
    from streamlit.testing.v1 import AppTest
    configure(monkeypatch, tmp_path)
    app = AppTest.from_file(str(Path(__file__).parent / "laboratory_route" / "launch.py"), default_timeout=180)
    app.run()
    assert not app.exception
    app.radio[0].set_value("gi_bleed_72f")
    app.button[0].click().run()
    assert not app.exception
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS):
        app.text_area[0].set_value(text)
        next(button for button in app.button if button.label == "Send").click().run()
        assert not app.exception, text
    assert any("actual specimens and source decisions" in s.value for s in app.subheader)
    session = app.session_state["_candidate_lab_session"]
    assert session.route_evidence()["source_checks"][0]["completed_at"] == 75
    assert session.minute == 75


def _application(monkeypatch, tmp_path, role="faculty"):
    """Use app.py and its real faculty/process gate. Stub only the external
    account provider: this test creates no real accounts or credentials."""
    from streamlit.testing.v1 import AppTest
    import account_portal
    configure(monkeypatch, tmp_path)
    monkeypatch.setenv(candidate_lab.FLAG, candidate_lab.MODE_GI_CORE)
    monkeypatch.setattr(account_portal, "accounts_enabled", lambda: True)
    monkeypatch.setattr(account_portal, "require_account_access",
                        lambda: {"user": {"id": "synthetic-account", "role": role}})
    monkeypatch.setattr(account_portal, "_on_streamlit_cloud", lambda: False)
    return AppTest.from_file(str(Path(__file__).parent / "app.py"), default_timeout=180)


def _send(app, text):
    app.text_area[0].set_value(text)
    next(button for button in app.button if button.label == "Send").click().run()
    assert not app.exception, text


@pytest.mark.parametrize("case_id,completed_at", [
    ("gi_bleed_72f", 75), ("gi_bleed_57m", None)
])
def test_real_application_gi_core_mode_reaches_240_and_stores_evidence(monkeypatch, tmp_path, case_id, completed_at):
    from candidate_lab import evidence
    from laboratory_route import SPECIMEN, successor
    import family_engine
    def old_minute(*args, **kwargs):
        raise AssertionError("strict application route ran legacy minute")
    monkeypatch.setattr(successor, "_minute", old_minute)
    monkeypatch.setattr(family_engine, "_minute", old_minute)
    monkeypatch.setattr(successor, "_surface", old_minute)
    monkeypatch.setattr(family_engine, "_surface", old_minute)
    app = _application(monkeypatch, tmp_path)
    app.run()
    assert not app.exception
    assert any("GI CORE ROUTE" in x.value for x in app.warning)
    app.radio[0].set_value(case_id)
    app.button[0].click().run()
    assert not app.exception
    session = app.session_state["_candidate_lab_session"]
    assert isinstance(session, FacultySession)
    # In the simulated clinical reader, no continuously changing lab truth
    # is shown as an available test result, even at arrival.
    assert not {"Haemoglobin", "Lactate"} & set(app.table[0].value["Field"])
    for text in (VOLUME, CONSULT, "Reassess in 30 minutes.", LABS):
        _send(app, text)
    assert session.minute == 75
    assert session.route_evidence()["source_checks"][0]["completed_at"] == completed_at
    assert all(record["released_at_min"] >= record["collection"]["reading"][SPECIMEN]["minute"]
               for record in session.route_evidence()["specimens"].values())
    while session.minute < 240:
        _send(app, f"Reassess in {min(30, 240 - session.minute)} minutes.")
    assert session.minute == 240 and not session.clock_problems()
    assert session.enc.state["family_state"].get("endoscopy_at") == completed_at
    checks = session.route_evidence()["source_checks"]
    if completed_at is None:
        assert checks and all(check["completed_at"] is None for check in checks)
        assert all(check["retry_at"] is not None for check in checks)
    else:
        assert [check["completed_at"] for check in checks if check["completed_at"] is not None] == [completed_at]
    assert any("actual specimens and source decisions" in s.value for s in app.subheader)
    next(button for button in app.button if button.label == "Store this trajectory").click().run()
    assert not app.exception
    saved = evidence.read(app.session_state["_candidate_lab_saved"]["path"])
    assert saved["development_gi_route"]["source_checks"][0]["completed_at"] == completed_at
    assert saved["development_gi_route"]["knowledge_not_inferred"] is True
    assert len(saved["development_gi_route"]["decision_information"]) == len(session.enc.entries)
    assert saved["minutes"][-1]["minute"] == 240
    receipts = saved["development_gi_route"]["hemoglobin_minutes"]
    assert [r["end_minute"] for r in receipts] == list(range(1, 241))
    assert all(not r["legacy_hb_calculated"] for r in receipts)
    assert receipts[-1]["end_hb"] == session.enc.state["family_state"]["hemoglobin"]
    by_minute = {m["minute"]: m["state_digest"] for m in saved["minutes"]}
    assert all(by_minute[r["end_minute"]] == r["end_digest"] for r in receipts)
    surfaces = saved["development_gi_route"]["core_surface_minutes"]
    assert [r["minute"] for r in surfaces] == list(range(1, 241))
    assert all(by_minute[r["minute"]] == r["state_digest"] for r in surfaces)
    from laboratory_route.surface import OBSERVABLE_FIELDS
    assert {k: session.enc.state["observable"][k] for k in OBSERVABLE_FIELDS} == {
        k: surfaces[-1]["fields"][v] for k,v in OBSERVABLE_FIELDS.items()}


def test_real_application_denies_resident_and_substitution_flag(monkeypatch, tmp_path):
    app = _application(monkeypatch, tmp_path, role="resident")
    app.run()
    assert not app.exception
    assert any("UNAVAILABLE" in x.value for x in app.error)
    assert "_candidate_lab_session" not in app.session_state
    assert not app.radio
    # The other authority mode is refused even if the role is faculty.
    app = _application(monkeypatch, tmp_path)
    monkeypatch.setenv("MRS_PHASE14_SUBSTITUTION", "substitute")
    app.run()
    assert not app.exception and not app.radio
    assert any("UNAVAILABLE" in x.value for x in app.error)


def test_real_application_pauses_without_publishing_new_state(monkeypatch, tmp_path):
    import pilot_acceptance
    app = _application(monkeypatch, tmp_path)
    app.run()
    app.button[0].click().run()
    assert not app.exception
    session = app.session_state["_candidate_lab_session"]
    _send(app, "Reassess in 5 minutes.")
    before = deepcopy(session.enc.state)
    before_entries = deepcopy(session.enc.entries)
    monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", lambda: {"ok": False})
    _send(app, "Send a hemoglobin. Reassess in 5 minutes.")
    assert app.session_state["_candidate_lab_gi_halt"]
    assert app.session_state["_candidate_lab_session"] is session
    assert session.enc.state == before and session.enc.entries == before_entries
    assert session.enc.halted
    app.run()
    assert not app.exception
    assert any("PAUSED" in error.value for error in app.error)
    assert not any(button.label == "Send" for button in app.button)
    from candidate_lab.session import panel_problems
    assert any("technical refusal" in p for p in panel_problems(session.dossier()))


def test_faculty_does_not_commit_if_reader_fails_after_the_turn(monkeypatch, tmp_path):
    configure(monkeypatch, tmp_path)
    monkeypatch.setenv(candidate_lab.FLAG, candidate_lab.MODE_GI_CORE)
    session = FacultySession("gi_bleed_57m")
    before = deepcopy(session.enc.state)
    monkeypatch.setattr(session, "panel", lambda *args: (_ for _ in ()).throw(RuntimeError("broken reader")))
    with pytest.raises(candidate_lab.LabRefused, match="GI_DEVELOPMENT_TECHNICAL_FAILURE"):
        session.order("Send a hemoglobin. Reassess in 10 minutes.")
    assert session.enc.state == before and session.minute == 0 and not session.enc.entries
    assert session.route_evidence()["halted"] is True
    assert not session.route_evidence()["specimens"]


def test_guard_reads_the_real_certification_status_not_a_preview_wrapper(monkeypatch):
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    member = rs.CORE_LINEAGE[-1]
    monkeypatch.setattr(ev, "core_lineage_verdict", lambda: {
        "ok": True, "active_core": member.version_id, "live_digest": member.digest,
        "status": rs.CERTIFIED,
    })

    def previewed(entry):
        return rs.CERTIFIED

    previewed.real = lambda entry: rs.CANDIDATE
    monkeypatch.setattr(ev, "successor_status", previewed)
    refused = rs.gi_development_lineage()
    assert refused["real_certification_status"] == rs.CANDIDATE
    assert refused["ok"] is False
    previewed.real = lambda entry: rs.CERTIFIED
    assert rs.gi_development_lineage()["ok"] is True


def test_application_treatment_waits_for_identified_fresh_sample_not_legacy_result(monkeypatch, tmp_path):
    import family_engine
    from laboratory_route.collection import OWNED
    original = family_engine._diagnostic
    legacy_calls = []

    def poison(state, diagnostic, duration):
        if diagnostic in OWNED:
            legacy_calls.append(diagnostic)
            raise AssertionError("owned study must not use the legacy diagnostic")
        return original(state, diagnostic, duration)

    app = _application(monkeypatch, tmp_path)
    app.run()
    app.button[0].click().run()
    assert not app.exception and "_candidate_lab_session" in app.session_state, [x.value for x in app.error]
    session = app.session_state["_candidate_lab_session"]
    monkeypatch.setattr(family_engine, "_diagnostic", poison)
    _send(app, "Send a hemoglobin. Reassess in 5 minutes.")
    assert "_candidate_lab_gi_halt" not in app.session_state, [x.value for x in app.error]
    _send(app, "Send a lactate. Reassess in 1 minute.")
    assert "_candidate_lab_gi_halt" not in app.session_state, [x.value for x in app.error]
    _send(app, "Order a hemoglobin and wait for the result, then transfuse 2 units of packed red cells.")
    evidence = session.route_evidence()
    held, = evidence["specimen_linked_pending"]
    identity = held["specimen_id"]
    assert held["available_at_min"] == 11 and held["status"] == "HELD_FOR_SPECIMEN"
    assert evidence["specimens"][identity]["released_result"] is None
    assert not evidence["specimen_linked_execution"]
    assert any("Specimen-linked treatment status" == s.value for s in app.subheader)
    table = next(t.value for t in app.table if "Status" in t.value.columns and "Specimen" in t.value.columns)
    assert table.iloc[0]["Status"] == "HELD_FOR_SPECIMEN"
    _send(app, "Reassess in 3 minutes.")
    assert session.route_evidence()["specimen_linked_pending"][0]["specimen_id"] == identity
    _send(app, "Reassess in 1 minute.")
    evidence = session.route_evidence()
    assert not evidence["specimen_linked_pending"] and not legacy_calls
    receipt, = evidence["specimen_linked_execution"]
    assert receipt["specimen_id"] == identity
    assert receipt["executed_at_min"] == receipt["available_at_min"] == 11
    table = next(t.value for t in app.table if "Status" in t.value.columns and "Specimen" in t.value.columns)
    assert table.iloc[0]["Status"] == "EXECUTED" and table.iloc[0]["Executed at"] == 11
    blood = [c for c in session.enc.shadow.runner.replay_input().to_dict()["scenario"]["contributors"]
             if c["type"] == "packed_red_cells"]
    assert len(blood) == 1 and blood[0]["start_minute"] == 11


def test_application_reports_treatment_minute_inside_long_reassessment(monkeypatch, tmp_path):
    app = _application(monkeypatch, tmp_path)
    app.run()
    app.button[0].click().run()
    assert not app.exception and "_candidate_lab_session" in app.session_state
    session = app.session_state["_candidate_lab_session"]
    _send(app, "Reassess in 20 minutes. Order a hemoglobin and wait for the result, "
               "then transfuse 2 units of packed red cells.")
    assert "_candidate_lab_gi_halt" not in app.session_state
    evidence = session.route_evidence()
    assert session.minute == 20
    assert evidence["legacy_comparison"] == "NOT_PERFORMED_GI_APPLICATION_ROUTE"
    assert not session.enc.shadow.runner.compared
    release, = evidence["specimen_linked_execution"]
    assert release["available_at_min"] == release["executed_at_min"] == 5
    table = next(t.value for t in app.table if "Status" in t.value.columns and "Specimen" in t.value.columns)
    assert table.iloc[0]["Status"] == "EXECUTED" and table.iloc[0]["Executed at"] == 5
    assert session.enc.state["family_state"]["blood_delivered_units"] > 0


def test_application_activity_uses_same_specimen_clock_without_creating_order(monkeypatch, tmp_path):
    import family_engine
    def forbidden(*args, **kwargs):
        raise AssertionError("GI faculty activity must not invoke the legacy clock entry point")
    app = _application(monkeypatch, tmp_path)
    app.run()
    app.button[0].click().run()
    assert not app.exception and "_candidate_lab_session" in app.session_state
    session = app.session_state["_candidate_lab_session"]
    _send(app, "Order a hemoglobin and wait for the result, then transfuse 2 units of packed red cells.")
    count = len(session.enc.entries)
    monkeypatch.setattr(family_engine, "advance_clinical_time", forbidden)
    next(x for x in app.text_input if x.label == "Describe the information activity").set_value("Review history")
    next(x for x in app.number_input if x.label == "Minutes spent").set_value(10)
    next(x for x in app.button if x.label == "Advance activity time").click().run()
    assert not app.exception and "_candidate_lab_gi_halt" not in app.session_state, [x.value for x in app.error]
    assert len(session.enc.entries) == count and session.minute == 11
    evidence = session.route_evidence()
    release, = evidence["specimen_linked_execution"]
    assert release["executed_at_min"] == release["available_at_min"] == 5
    assert len(evidence["information_activities"]) == 1
    assert len(evidence["decision_information"]) == count
    assert evidence["information_activities"][0]["not_a_resident_order"]
    assert not session.clock_problems()
    # The activity and the exact release survive the actual evidence export;
    # they do not inflate the number of resident decisions.
    from candidate_lab import evidence as archive
    next(x for x in app.button if x.label == "Store this trajectory").click().run()
    assert not app.exception
    saved = archive.read(app.session_state["_candidate_lab_saved"]["path"])
    assert saved["development_gi_route"]["information_activities"] == evidence["information_activities"]
    assert saved["development_gi_route"]["specimen_linked_execution"] == evidence["specimen_linked_execution"]
    assert len(saved["development_gi_route"]["decision_information"]) == count
    assert saved["minutes"][-1]["minute"] == 11


def test_application_monitoring_preserves_gap_and_actual_logistics(monkeypatch, tmp_path):
    app = _application(monkeypatch, tmp_path)
    app.run()
    assert not app.exception
    app.radio[0].set_value("gi_bleed_57m")
    app.button[0].click().run()
    _send(app, "Place the patient on cardiac monitor.")
    session = app.session_state["_candidate_lab_session"]
    assert session.minute == 2 and not session.clock_problems()
    assert session.enc.state["family_state"]["monitoring"]
    proof, = session.route_evidence()["observation_logistics"]
    assert proof["classification"] == "OBSERVATION_LOGISTICS_NO_PHYSIOLOGICAL_CONTRIBUTOR"
    assert session.enc.shadow.gaps
    assert any("observation logistics" in item.value for item in app.caption)
    _send(app, "Send a hemoglobin. Reassess in 10 minutes.")
    assert session.minute == 12 and len(session.enc.specimens) == 1
