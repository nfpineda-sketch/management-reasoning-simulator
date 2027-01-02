"""The successor can be exercised in the actual faculty lab presentation."""
import pytest
from pathlib import Path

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
