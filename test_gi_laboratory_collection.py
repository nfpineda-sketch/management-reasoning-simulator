"""Development seam: exercise the existing turn, not a second engine."""
from copy import deepcopy
from functools import partial

import pytest

import family_engine as fe
import family_parser
import pilot_acceptance
import runtime_shadow as rs
from laboratory_route import collection as candidate


CASES = ("gi_bleed_57m", "gi_bleed_72f")
ATTEMPT = "synthetic-lab-collection-test"


def fresh(case, minute=0):
    state = pilot_acceptance.Encounter(case).state
    session = rs.ShadowSession.start(state, environ={rs.FLAG: rs.MODE_SHADOW_COMPARE}, generation=ATTEMPT)
    assert session is not None and not session.failures
    if minute:
        before = session.capture(state)
        result = fe.advance_clinical_time(state, minute)
        session.observe_time(before, state, result)
        assert not session.failures and not session.gaps
    return state, session


def refused(*args, **kwargs):
    pytest.fail("the legacy collector was called for a transferred measurement")


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("minute", (0, 20))
def test_owned_fields_are_sampled_from_the_same_core_minute(case, minute):
    state, session = fresh(case, minute)
    trajectory, _, _ = session.replay_primitive()(session.runner.replay_input().to_dict()["scenario"])
    expected = {"hemoglobin_g_dl": round(trajectory.states[minute].hb, 1),
                "lactate_mmol_l": round(trajectory.derived()[minute].lactate, 1)}
    # Poison BOTH legacy inputs. The candidate must not call their collector,
    # and the direct collection may change only the record of what was seen.
    state["family_state"].update(hemoglobin=99.9, lactate=99.9)
    for diagnostic, field in candidate.OWNED.items():
        before = deepcopy(state)
        actual = candidate.collect(state, diagnostic, 5, session=session, generation=ATTEMPT, original=refused)
        assert actual["result"][field] == expected[field] != 99.9
        assert actual["result"]["collected_at_min"] == minute
        audit = actual["common_core_collection"]
        assert audit["state_digest"] == trajectory.states[minute].digest()
        assert audit["reading"]["RESULT_AVAILABLE"]["minute"] == minute + 5
        assert audit["reading"]["KNOWN_BY_THE_RESIDENT"]["minute"] is None
        assert {k for k in state if state[k] != before[k]} <= {"diagnostics", "diagnostic_history"}


@pytest.mark.parametrize("case", CASES)
def test_real_pending_queue_releases_original_specimen_after_treatment(case, monkeypatch):
    state, session = fresh(case, 20)
    original = fe._diagnostic
    collector = partial(candidate.collect, session=session, generation=ATTEMPT, original=original)
    expected = collector(deepcopy(state), "hemoglobin", 5)["result"]["hemoglobin_g_dl"]
    # Test-only injection at the single call site; production and sealed input
    # files stay unmodified. The actual parser, pending queue, release and
    # treatment code all execute as before.
    before = session.capture(state)
    order = family_parser.parse_family_actions("Send a hemoglobin. Transfuse 2 units of packed red cells. Reassess in 1 minute.")
    with monkeypatch.context() as scope:
        scope.setattr(fe, "_diagnostic", collector)
        turn = fe.execute_family_bundle(state, order)
    assert turn["executed"]
    # The accepted blood receipt, not the mere request, licenses mirroring.
    assert any(item.get("type") == "blood" for item in turn["action_summaries"])
    session.observe(before, state, parsed=order, result=turn, ran=order["actions"])
    pending = [item for item in state["family_state"]["pending_diagnostics"]
               if item["summary"]["diagnostic_type"] == "hemoglobin"]
    assert len(pending) == 1
    assert pending[0]["summary"]["result"]["hemoglobin_g_dl"] == expected
    assert "hemoglobin" not in [item.get("diagnostic_type") for item in turn["action_summaries"]]
    due = pending[0]["due_min"]
    before = session.capture(state)
    later = fe.advance_clinical_time(state, due - state["sim_time"] + 30)
    session.observe_time(before, state, later)
    assert not session.failures and not session.gaps
    result = state["diagnostics"]["hemoglobin"]
    assert result["collected_at_min"] == 20
    assert result["time_min"] == due
    assert result["hemoglobin_g_dl"] == expected
    # The patient did not remain frozen at the minute of the sample.
    current = candidate.collect(deepcopy(state), "hemoglobin", 5, session=session,
                                generation=ATTEMPT, original=refused)
    assert current["result"]["hemoglobin_g_dl"] != expected


def test_wrong_attempt_fails_before_any_write():
    state, session = fresh(CASES[0], 20)
    before = deepcopy(state)
    with pytest.raises(candidate.CollectionRefused, match="ANOTHER_ENCOUNTER"):
        candidate.collect(state, "hemoglobin", 5, session=session, generation="other", original=refused)
    assert state == before


def test_stale_core_fails_without_fallback():
    state, session = fresh(CASES[0], 20)
    fe.advance_clinical_time(state, 1)
    before = deepcopy(state)
    with pytest.raises(candidate.CollectionRefused, match="CORE_NOT_AT_COLLECTION_MINUTE"):
        candidate.collect(state, "lactate", 5, session=session, generation=ATTEMPT, original=refused)
    assert state == before


def test_missing_session_fails_without_fallback():
    state, _ = fresh(CASES[0])
    before = deepcopy(state)
    with pytest.raises(candidate.CollectionRefused, match="NO_GI_CORE_SESSION"):
        candidate.collect(state, "hemoglobin", 5, session=None, generation=ATTEMPT, original=refused)
    assert state == before


def test_gas_is_not_claimed_and_other_studies_remain_unchanged():
    state, session = fresh(CASES[0], 1)
    seen = []
    for study in ("vbg", "ecg"):
        if study not in state["encounter_spec"]["clinical_case"]["investigations"]:
            continue
        seen.append(study)
        original = fe._diagnostic(deepcopy(state), study, 5)
        proposed = candidate.collect(deepcopy(state), study, 5, session=session, generation=ATTEMPT, original=fe._diagnostic)
        if study == "vbg":
            assert proposed.pop("common_core_collection")["status"] == "NOT_TRANSFERRED_COUPLED_GAS_PANEL"
        assert original == proposed
    assert "vbg" in seen


def test_refused_collection_discards_entire_real_bundle(monkeypatch):
    state, session = fresh(CASES[0], 20)
    fe.advance_clinical_time(state, 1)  # leave the core deliberately stale
    original = fe._diagnostic
    before = deepcopy(state)
    with monkeypatch.context() as scope:
        scope.setattr(fe, "_diagnostic", partial(candidate.collect, session=session,
                                                generation=ATTEMPT, original=original))
        with pytest.raises(candidate.CollectionRefused, match="CORE_NOT_AT_COLLECTION_MINUTE"):
            fe.execute_family_bundle(state, family_parser.parse_family_actions(
                "Transfuse 2 units of packed red cells. Send a hemoglobin. Reassess in 10 minutes."))
    assert state == before


def test_replay_digest_disagreement_refuses_collection():
    from dataclasses import replace
    state, session = fresh(CASES[0], 20)
    session.runner.results[-1] = replace(session.runner.results[-1], state_digest="wrong")
    before = deepcopy(state)
    with pytest.raises(candidate.CollectionRefused, match="CORE_REPLAY_DISAGREES"):
        candidate.collect(state, "hemoglobin", 5, session=session, generation=ATTEMPT, original=refused)
    assert state == before
