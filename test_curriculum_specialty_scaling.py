"""Las pruebas de ``test_curriculum_specialty_scaling_analysis``: tres especialidades, un motor, con controles."""
from __future__ import annotations

import json

import pytest

import curricular_registry as cr
import curricular_sources as cs
import test_curriculum_specialty_scaling_analysis as sp


def test_the_candidate_documents_belong_to_two_different_specialties():
    found = sp.document_partition()
    assert sorted(found["specialties_among_the_candidates"]) == [sp.HOSPITAL, sp.INTERNAL]
    assert found["by_specialty"][sp.INTERNAL] == [1, 2, 3, 4]
    assert found["by_specialty"][sp.HOSPITAL] == [5]
    # 2026-12-22 (FD-CURR4-02, cierra `TD-252`): ya NO comparten declaración, y cada una tiene su estado
    assert found["two_specialties_share_one_declaration"] is False
    assert found["separated_on"] == cr.SPLIT_ON
    assert sorted(found["candidates_per_declaration"].values()) == [[1, 2], [5]]
    assert found["superseded_declaration"]["superseded_by"] == list(cr.SUPERSEDED_BY_THE_SPLIT)
    for item in found["declaration_per_specialty"].values():
        assert item["may_read_evidence"] is False
    # control negativo: la atribución sale de la organización y el título, no de abrir el documento
    assert all(row["nobody_opened_it"] for row in found["candidates"])
    assert all(row["document_state"] != "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT" for row in found["candidates"])


def test_nothing_is_verified_or_promoted_here():
    found = sp.report()
    assert found["verified_here"] == [] and found["promoted_here"] == []
    assert found["approval"] == cs.NOT_APPROVED
    # y el estado del repositorio no cambió
    assert cr.may_read_evidence(cr.internal_hospital_medicine()) is False


def test_the_three_specialties_of_the_commission_and_what_each_one_has_today():
    found = sp.specialty_states()
    # las tres tienen hoy programa propio: Urgencia desde siempre, las otras dos desde el 2026-12-22
    assert found["specialties_with_their_own_program"] == sorted([sp.EMERGENCY, sp.HOSPITAL, sp.INTERNAL])
    assert found["specialties_sharing_a_program"] == []
    assert found["specialties"][sp.EMERGENCY]["competencies"] == 11
    assert found["specialties"][sp.EMERGENCY]["may_read_evidence"] is True
    for key in (sp.INTERNAL, sp.HOSPITAL):
        assert found["specialties"][key]["may_read_evidence"] is False
    assert found["stages_granted_anywhere"] == []


def test_the_engine_and_the_observation_system_are_one_for_every_specialty():
    found = sp.shared_chain()
    assert found["verdict"] == "ONE_ENGINE_AND_ONE_OBSERVATION_SYSTEM_FOR_EVERY_SPECIALTY"
    assert found["modules_that_branch_on_the_specialty"] == []
    assert found["modules_that_exist"] == found["modules_total"] >= 10
    # control negativo: el detector reconoce que dos módulos NOMBRAN una especialidad, y lo separa de ramificar
    assert sorted(found["modules_that_merely_name_a_specialty"]) == ["curricular_registry.py",
                                                                     "curricular_view.py"]


def test_the_chain_covers_the_engine_the_observation_and_the_bridge():
    assert set(sp.SHARED_CHAIN) == {"physiological_engine", "reasoning_observation", "curricular_bridge",
                                    "opportunity", "persistence"}
    assert sp.SHARED_CHAIN["physiological_engine"] == ("family_engine.py",)
    assert "clinical_trace.py" in sp.SHARED_CHAIN["reasoning_observation"]


def test_a_specialty_costs_one_declaration_and_the_control_holds_in_both_directions():
    found = sp.cost_of_a_specialty()
    assert found["both_directions_hold"] is True
    assert found["without_a_verification"]["may_read_evidence"] is False
    assert found["with_a_signed_and_dated_verification"]["may_read_evidence"] is True
    assert found["modules_changed"] == 0
    assert found["declaration_lines"] == 1


def test_the_report_is_deterministic():
    assert json.dumps(sp.report(), sort_keys=True, default=str) == json.dumps(sp.report(), sort_keys=True,
                                                                              default=str)
    assert sp.report()["deterministic"] == {"model_calls": 0, "random": False, "clock": False}
