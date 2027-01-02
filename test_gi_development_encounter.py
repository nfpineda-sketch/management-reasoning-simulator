"""The actual order/settle pipeline, with a single scoped collection seam."""
from copy import deepcopy
import json

import pytest

import family_engine as fe
import pilot_acceptance
from laboratory_route import AVAILABILITY, KNOWN, PHYSIOLOGICAL_TRUTH
from laboratory_route.collection import CollectionRefused
from laboratory_route.encounter import DevelopmentEncounter, _bind_collection

CASES = ("gi_bleed_57m", "gi_bleed_72f")


@pytest.mark.parametrize("case", CASES)
def test_sample_releases_at_its_own_clock_and_survives_treatment(case):
    original = fe._diagnostic
    development = DevelopmentEncounter(case, generation=case)
    legacy = pilot_acceptance.Encounter(case)
    commands = (
        "Reassess in 20 minutes.",
        "Send a hemoglobin. Transfuse 2 units of packed red cells. Reassess in 1 minute.",
        "Reassess in 35 minutes.",
        "Send a hemoglobin. Reassess in 10 minutes.",
        "Reassess in 1 minute.",
    )
    actual = []
    for command in commands:
        new = development.order(command)
        old = legacy.order(command)
        assert new["executed"] and old["executed"]
        assert new["decision_time_min"] == old["decision_time_min"]
        assert new["response_time_min"] == old["response_time_min"]
        # The candidate does not transfer any other physiological quantity.
        assert new["observable"] == old["observable"]
        assert fe._diagnostic is original
        actual.append(new)
    first, second = development.specimens.values()
    first_id, second_id = development.specimens
    assert actual[1]["development_laboratory"]["collected"] == [first_id]
    assert actual[1]["development_laboratory"]["available_after_response"] == []
    assert actual[2]["development_laboratory"]["current_results_before_decision"] == {}
    assert actual[3]["development_laboratory"]["current_results_before_decision"] == {"hemoglobin": first_id}
    assert actual[4]["development_laboratory"]["current_results_before_decision"] == {"hemoglobin": second_id}
    assert first["sample_result"]["collected_at_min"] == 20
    assert first["released_result"]["time_min"] == first["released_at_min"] == 25
    assert first["sample_result"]["hemoglobin_g_dl"] != second["sample_result"]["hemoglobin_g_dl"]
    for record in (first, second):
        reading = record["collection"]["reading"]
        assert reading[PHYSIOLOGICAL_TRUTH]["value"] == record["released_result"]["hemoglobin_g_dl"]
        assert reading[AVAILABILITY]["minute"] == record["released_at_min"]
        assert reading[KNOWN]["minute"] is None
        assert record["collection"]["status"] == "DEVELOPMENT_SPECIMEN_NOT_A_RUNTIME_GRANT"
    assert not development.encounter.shadow.failures and not development.encounter.shadow.gaps
    json.dumps(development.specimens)
    assert "development_laboratory" not in legacy.entries[-1]


def test_collector_is_scoped_and_independent_between_encounters():
    original = fe._diagnostic
    a = DevelopmentEncounter(CASES[0], generation="attempt-a")
    b = DevelopmentEncounter(CASES[0], generation="attempt-b")
    for enc in (a, b):
        enc.order("Send a hemoglobin. Reassess in 1 minute.")
    assert set(a.specimens).isdisjoint(b.specimens)
    a.order("Reassess in 10 minutes.")
    assert next(iter(a.specimens.values()))["released_at_min"] == 5
    assert next(iter(b.specimens.values()))["released_at_min"] is None
    assert fe._diagnostic is original
    assert not hasattr(a.encounter, "_development_bundle_executor")


def test_refusal_is_atomic_for_entire_encounter():
    develop = DevelopmentEncounter(CASES[0])
    develop.order("Reassess in 20 minutes.")
    fe.advance_clinical_time(develop.state, 1)  # Deliberately out of sync.
    before = deepcopy(develop.state)
    ledger = deepcopy(develop.encounter.ledger)
    entries = deepcopy(develop.encounter.entries)
    turns = develop.encounter._turns
    shadow = develop.encounter.shadow
    journal = deepcopy(develop.specimens)
    with pytest.raises(CollectionRefused, match="CORE_NOT_AT_COLLECTION_MINUTE"):
        develop.order("Send a hemoglobin. Transfuse 2 units of packed red cells. Reassess in 1 minute.")
    assert develop.state == before and develop.specimens == journal
    assert develop.encounter.ledger == ledger and develop.encounter.entries == entries
    assert develop.encounter._turns == turns and develop.encounter.shadow is shadow
    with pytest.raises(CollectionRefused, match="DEVELOPMENT_ENCOUNTER_HALTED"):
        develop.order("Reassess in 1 minute.")


def test_two_owned_studies_have_separate_specimens():
    develop = DevelopmentEncounter(CASES[0])
    one = develop.order("Send a hemoglobin and lactate. Reassess in 1 minute.")
    assert one["executed"]
    assert {r["diagnostic_type"] for r in develop.specimens.values()} == {"hemoglobin", "lactate"}
    develop.order("Reassess in 20 minutes.")
    assert all(r["released_at_min"] is not None for r in develop.specimens.values())
    assert len(develop.state["diagnostic_history"]) == 2


def test_changed_collection_source_is_refused(monkeypatch):
    import laboratory_route.encounter as candidate
    monkeypatch.setattr(candidate, "SEALED_SOURCE", "wrong")
    with pytest.raises(CollectionRefused, match="SEALED_COLLECTION_BOUNDARY_CHANGED"):
        _bind_collection(lambda *args: None)


def test_non_gi_encounter_is_refused():
    with pytest.raises(CollectionRefused, match="NOT_A_GI_ENCOUNTER"):
        DevelopmentEncounter("acs_54m_inferior")


@pytest.mark.parametrize("case", CASES)
def test_both_core_readings_reach_the_real_result_slot(case):
    development, legacy = DevelopmentEncounter(case), pilot_acceptance.Encounter(case)
    for text in ("Reassess in 20 minutes.",
                 "Send a hemoglobin and lactate. Transfuse 2 units of packed red cells. Reassess in 1 minute.",
                 "Reassess in 35 minutes.",
                 "Send a hemoglobin and lactate. Reassess in 10 minutes."):
        new, old = development.order(text), legacy.order(text)
        assert new["executed"] and old["executed"]
        assert new["observable"] == old["observable"]
    latest = {r["diagnostic_type"]: r for r in development.specimens.values()}
    assert len(development.specimens) == 4
    for diagnostic, field in (("hemoglobin", "hemoglobin_g_dl"), ("lactate", "lactate_mmol_l")):
        core_result = development.state["diagnostics"][diagnostic]
        assert core_result == latest[diagnostic]["released_result"]
        assert core_result[field] != legacy.state["diagnostics"][diagnostic][field]
        assert core_result["collected_at_min"] == 56 and core_result["time_min"] == 61
        assert latest[diagnostic]["collection"]["reading"][KNOWN]["minute"] is None
