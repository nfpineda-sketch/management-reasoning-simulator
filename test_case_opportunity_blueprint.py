"""Las pruebas de ``test_case_opportunity_blueprint_analysis``: las dos prohibiciones, con sus controles.

* «No diseñes casos cuya resolución dependa de una única secuencia de respuestas predeterminadas.»
* «La fisiología debe responder coherentemente a las decisiones, dentro de las capacidades y limitaciones
  explícitas del modelo.»
"""
from __future__ import annotations

import json

import pytest

import curricular_registry as cr
import curricular_sources as cs
import test_case_opportunity_blueprint_analysis as bp


@pytest.fixture(scope="module")
def program():
    return cr.emergency_medicine()


# -- lo que el motor soporta se MIDE sobre el motor --------------------------------------------------------------
def test_the_supported_interventions_are_measured_on_the_legacy_engine():
    found = bp.engine_action_kinds()
    import family_engine as fe
    assert set(fe._MEDICINES) <= set(found["kinds_the_engine_names"])
    assert sorted(fe._TIMED_FIELD) == found["with_a_modelled_time_course"]
    # las que no son intervenciones del residente se separan y no se cuentan como soportadas
    for name in bp.NOT_AN_INTERVENTION:
        assert name not in found["interventions"]
    assert "family_engine" in found["measured_from"]


def test_an_intervention_the_engine_does_not_name_is_not_supported():
    assert bp.engine_supports("blood") is True
    assert bp.engine_supports("ecmo") is False
    assert bp.engine_supports("") is False


def test_the_shadow_inventory_travels_as_shadow_and_without_authority():
    found = bp.shadow_mechanisms()
    # las tres partes del inventario del núcleo, no una sola
    assert sorted(found["declared_by_the_common_core"]) == ["auxiliary_with_a_source", "coupling",
                                                            "reversible_coordinate"]
    assert found["couplings"] == 17 and found["count"] == 29
    assert found["authority"].startswith("NINGUNA")
    # control negativo: el plano no construye sobre él
    import curricular_registry as registry
    plan = bp.blueprint(registry.emergency_medicine(), "R1-04", family="gi_bleed")
    assert plan["available_physiological_mechanisms"]["runtime_authority"] == "family_engine (legacy)"


# -- prohibición 1: ninguna secuencia única ----------------------------------------------------------------------
def test_a_context_with_fewer_than_two_supported_interventions_is_refused():
    assert bp._refusal_probe([])["refused"] is True
    assert bp._refusal_probe(["blood"])["refused"] is True
    # control negativo: con dos, no se rechaza
    assert bp._refusal_probe(["blood", "ppi"])["refused"] is False


def test_every_modelled_family_passes_the_gate_and_the_gate_is_still_real():
    import clinical_cases
    for family in sorted(clinical_cases.FAMILIES):
        found = bp.alternative_trajectories(family)
        assert found["state"] in bp.ALTERNATIVE_STATES
        assert len(found["supported_definitive_interventions"]) >= bp.MINIMUM_DEFINITIVE_INTERVENTIONS
    # y la compuerta no es decorativa: con un inventario de una sola intervención, rechaza
    assert bp._refusal_probe(["consult"])["refused"]


def test_only_the_family_with_reviewed_paths_has_demonstrated_alternatives():
    assert bp.alternative_trajectories("gi_bleed")["state"] == bp.ALTERNATIVES_DEMONSTRATED
    others = {family: bp.alternative_trajectories(family)["state"]
              for family in ("acs", "asthma", "pulmonary_edema", "trauma")}
    assert set(others.values()) == {bp.ALTERNATIVES_POSSIBLE}
    # y el hueco se dice, no se calla
    assert "hueco declarado" in bp.declared_trajectories("acs")["why"]


# -- prohibición 2: dentro de los límites explícitos del modelo --------------------------------------------------
def test_a_blueprint_that_asks_for_an_unsupported_intervention_is_refused(program):
    with pytest.raises(bp.UnsupportedMechanism) as refused:
        bp.blueprint(program, "R1-04", family="gi_bleed", requires_interventions=["ecmo"])
    assert "ecmo" in str(refused.value)
    # control negativo: una intervención que el motor sí nombra se acepta
    found = bp.blueprint(program, "R1-04", family="gi_bleed", requires_interventions=["blood"])
    assert found["required_interventions_checked"]["every_one_is_supported"]


def test_an_intervention_the_engine_supports_but_this_context_does_not_declare_leaves_it_incomplete(program):
    found = bp.blueprint(program, "R1-04", family="gi_bleed", requires_interventions=["naloxone"])
    assert found["state"] == bp.INCOMPLETE
    assert found["required_interventions_checked"]["not_declared_definitive_in_this_context"] == ["naloxone"]
    assert any("no declara como definitivas" in reason for reason in found["incomplete_because"])


def test_an_unmodelled_family_or_competency_is_refused(program):
    with pytest.raises(bp.BlueprintError):
        bp.blueprint(program, "R1-04", family="dengue")
    with pytest.raises(bp.BlueprintError):
        bp.blueprint(program, "ZZ-99", family="gi_bleed")


# -- los nueve factores del encargo -----------------------------------------------------------------------------
def test_the_blueprint_carries_the_nine_factors_with_their_source(program):
    found = bp.blueprint(program, "R1-04", family="gi_bleed")
    for key in ("training_level", "presentation_complexity", "available_physiological_mechanisms",
                "supported_interventions", "diagnostic_uncertainty", "relevant_management_decisions",
                "temporal_consequences", "reassessment_needs", "alternative_trajectories"):
        assert found[key], key
    assert found["training_level"] == 1
    assert found["supported_interventions"]["in_this_context"] == ["blood", "consult", "ppi"]
    assert found["temporal_consequences"]["interventions_with_a_modelled_time_course"] == ["blood"]
    assert found["diagnostic_uncertainty"]["distinct_diagnoses"]
    assert found["presentation_complexity"]["discriminating_findings"]


def test_a_competency_whose_evidence_is_after_an_action_needs_two_turns(program):
    plan = bp.observation_plan(program, "R1-04", family="gi_bleed")
    assert plan["minimum_turns_the_encounter_must_allow"] == 2
    assert any(item["needs_the_encounter_to_continue_after_an_action"] for item in plan["behaviors"])
    # control negativo: un comportamiento cuya evidencia está en una ranura del mismo turno no lo exige
    assert any(not item["needs_the_encounter_to_continue_after_an_action"] for item in plan["behaviors"])


def test_the_observation_plan_is_an_orientation_and_not_a_requirement_on_the_resident(program):
    plan = bp.observation_plan(program, "R2-01", family="gi_bleed")
    assert "no es una exigencia" not in plan["what_this_is_not"]
    assert "no una lista de conductas obligatorias" in plan["what_this_is_not"]
    assert "no es deficiente" in plan["what_this_is_not"]


# -- el puente con la primera mitad -------------------------------------------------------------------------
def test_an_authentic_opportunity_is_one_that_several_defensible_managements_can_take(program):
    found = bp.equifinal_opportunity(program, "R1-04")
    assert found["measured"] is True
    assert found["verdict"] == "SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS"
    assert found["behaviors_observed_in_every_management"] == found["behaviors_total"]
    assert found["the_managements_differ"]["differ_in_the_sequence"]
    # control negativo: en una familia sin trayectorias declaradas, no se mide y se dice por qué
    other = bp.equifinal_opportunity(program, "R1-04", family="acs")
    assert other["measured"] is False and other["why"]


# -- la cobertura y lo que ningún estado habilita --------------------------------------------------------------
def test_the_coverage_is_deterministic_and_nothing_reaches_a_resident(program):
    first = bp.coverage(program)
    assert json.dumps(first, sort_keys=True, default=str) == json.dumps(bp.coverage(program), sort_keys=True,
                                                                        default=str)
    assert first["totals"]["blueprints_built"] == first["competencies"] * first["clinical_contexts"]
    assert first["totals"]["complete"] == first["competencies"]          # sólo la hemorragia digestiva
    assert first["totals"]["with_demonstrated_alternatives"] == first["competencies"]
    assert first["usable_with_residents"] is False and first["approval"] == cs.NOT_APPROVED
    for cell in first["cells"]:
        assert cell["state"] in bp.BLUEPRINT_STATES


def test_no_blueprint_advances_the_case_pipeline(program):
    found = bp.blueprint(program, "R1-04", family="gi_bleed")
    assert found["pipeline_state"] is None
    assert found["usable_with_residents"] is False
    assert found["approval"] == cs.NOT_APPROVED
    assert "escribir el caso" in found["stops_before"]
    # control negativo: el repositorio sí tiene una máquina de estados, y este plano no la toca
    import case_pipeline
    assert case_pipeline.STATES[0] == "SPECIFIED_FROM_A_COMPETENCY"


def test_the_report_calls_no_model(program):
    found = bp.report()
    assert found["usable_with_residents"] is False
    assert found["coverage"]["deterministic"] == {"model_calls": 0, "random": False, "clock": False}
    assert found["single_sequence_gate"]["refused_with_one"]["refused"] is True
    assert found["single_sequence_gate"]["not_refused_with_two"]["refused"] is False
