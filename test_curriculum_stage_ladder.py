"""Las pruebas de ``test_curriculum_stage_ladder_analysis``: que las seis etapas no se infieren, con sus controles.

Las cuatro reglas, cada una con la medición que la demuestra y la que demuestra que la medición discrimina.
"""
from __future__ import annotations

import json

import pytest

import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import test_curriculum_stage_ladder_analysis as sl


# -- regla 1: nada está concedido por omisión --------------------------------------------------------------------
def test_a_new_ladder_answers_no_to_all_six():
    ladder = sl.Ladder()
    assert ladder.granted() == ()
    for stage in sl.STAGES:
        assert ladder.open(stage) is False and ladder.state(stage) == sl.NOT_GRANTED
    assert sl.may_read_formatively(ladder) is False and sl.may_assess_competence(ladder) is False


def test_no_stage_is_granted_for_any_declared_program():
    found = sl.stages_of_the_declared_programs()
    assert found["verdict"] == "NO_STAGE_IS_GRANTED_FOR_ANY_DECLARED_PROGRAM"
    assert found["stages_granted_anywhere"] == []
    # control negativo: los programas existen, así que la respuesta no es «no hay nada que medir»
    assert len(found["programs"]) >= 2


def test_asking_for_a_stage_that_is_not_one_of_the_six_is_refused():
    with pytest.raises(sl.StageError):
        sl.Ladder().open("S7_SOMETHING_ELSE")


# -- regla 2: una declaración no compra una etapa ----------------------------------------------------------------
def test_a_forged_declaration_opens_nothing_in_the_ladder():
    found = sl.a_declaration_cannot_buy_a_stage()
    assert found["ladder_opens_nothing"]
    assert set(found["ladder_stages"].values()) == {sl.NOT_GRANTED}
    # 2026-12-22 (FD-CURR4-05, cierra `TD-251`): el registro tampoco se lo cree, y es la misma exigencia
    assert found["registry_may_assess_competence"] is False
    assert found["registry_approval_of_the_forged_dict"] == cr.NOT_APPROVED
    assert "not a field of a dictionary" in found["registry_refusal"]
    assert found["finding"] == "BOTH_ROUTES_AGREE"
    # control en la otra dirección: con la decisión COMPLETA el registro sí concede, y la escalera sigue cerrada.
    # Sin esta mitad, «las dos rutas coinciden» podría querer decir que el registro no concede nunca nada.
    control = found["with_a_well_formed_decision"]
    assert control["registry_approval"] == cr.APPROVED_AS_ASSESSMENT_INSTRUMENT
    assert control["registry_may_assess_competence"] is True
    assert control["ladder_opens_nothing"] is True


def test_the_development_use_decision_opens_no_stage_and_refuses_the_sixth():
    """La autorización del 2026-12-22 es un alcance de uso, no una etapa: ninguna de las seis se abre."""
    found = sl.the_development_scope_is_not_a_stage()
    assert found["use_scope"] == cr.DEVELOPMENT_FORMATIVE_USE
    assert found["use_decision"]["decision_id"] == "FD-CURR4-01"
    assert found["stages_granted"] == []
    assert set(found["stages"].values()) == {sl.NOT_GRANTED}
    assert found["what_stage_four_would_still_need"]["stages_missing_before_it"] == list(sl.STAGES[:3])
    assert found["assessment_instrument"]["may_assess_competence"] is False
    assert "no constituye aprobación como instrumento de evaluación sumativa" in (
        found["assessment_instrument"]["refused_in_the_decisions_own_words"])
    assert found["granted_by_this_module"] == []


def test_the_two_vocabularies_ask_for_the_same_evidence_where_they_correspond():
    found = sl.registry_evidence_matches_the_ladder()
    assert found["every_correspondence_agrees"] is True
    assert sorted(found["stages"]) == sorted([sl.FORMATIVE_USE, sl.ASSESSMENT_INSTRUMENT])
    # control negativo: las listas no son iguales palabra por palabra, se corresponden quitando los campos que en
    # el registro ya son campos de la decisión
    for item in found["stages"].values():
        assert item["ladder_evidence"] != item["registry_evidence"]


def test_a_decision_without_its_own_evidence_is_refused():
    # falta `decided_by`
    with pytest.raises(sl.StageError):
        sl.Decision(stage=sl.TECHNICAL_BINDING, decision_id="X", decided_on="2026-12-22", decided_by="",
                    scope="PROBE", evidence={"program_id": "PROBE", "behaviors_bound": "1",
                                             "behaviors_declared": "1", "gaps_declared": "0"})
    # falta una de las evidencias que la etapa exige
    with pytest.raises(sl.StageError):
        sl.Decision(stage=sl.TECHNICAL_BINDING, decision_id="X", decided_on="2026-12-22", decided_by="alguien",
                    scope="PROBE", evidence={"program_id": "PROBE"})
    # y la fecha tiene forma
    with pytest.raises(sl.StageError):
        sl.Decision(stage=sl.TECHNICAL_BINDING, decision_id="X", decided_on="ayer", decided_by="alguien",
                    scope="PROBE", evidence={"program_id": "PROBE", "behaviors_bound": "1",
                                             "behaviors_declared": "1", "gaps_declared": "0"})
    # control negativo: con todo lo que exige, se construye
    assert sl._probe_decision(sl.TECHNICAL_BINDING).stage == sl.TECHNICAL_BINDING


def test_a_decision_for_another_program_is_refused():
    ladder = sl.ladder_for("PROGRAM_A")
    with pytest.raises(sl.StageError):
        sl.grant(ladder, sl._probe_decision(sl.TECHNICAL_BINDING, program_id="PROGRAM_B"))
    # control negativo: la misma decisión para su propio programa se concede
    assert sl.grant(ladder, sl._probe_decision(sl.TECHNICAL_BINDING, "PROGRAM_A")).open(sl.TECHNICAL_BINDING)


# -- regla 3: no se salta ninguna -------------------------------------------------------------------------------
def test_skipping_a_stage_is_refused_and_says_which_ones_are_missing():
    found = sl.skipping_is_refused()
    assert found["every_skip_refused"]
    assert len(found["attempts"]) == len(sl.STAGES) - 1
    for attempt in found["attempts"]:
        assert "no se puede conceder mientras falten" in attempt["reason"]


# -- regla 4: tener las anteriores no concede la siguiente -------------------------------------------------------
def test_no_stage_follows_from_the_previous_ones():
    found = sl.no_stage_follows_from_the_previous()
    assert found["no_stage_opened_without_its_decision"]
    # y la otra mitad: cada etapa SÍ se abre con su propia decisión, o la medición no diría nada
    assert found["every_stage_opens_with_its_own_decision"]


def test_the_assessment_stage_stays_closed_with_the_five_before_it_granted():
    ladder = sl.ladder_for("PROBE")
    for stage in sl.STAGES[:-1]:
        ladder = sl.grant(ladder, sl._probe_decision(stage))
    assert list(ladder.granted()) == list(sl.STAGES[:-1])
    assert sl.may_read_formatively(ladder) is True            # la 4 está concedida
    assert sl.may_assess_competence(ladder) is False          # y la 6 sigue cerrada
    # control negativo: con su propia decisión, se abre
    assert sl.may_assess_competence(sl.grant(ladder, sl._probe_decision(sl.ASSESSMENT_INSTRUMENT)))


def test_granting_the_same_stage_twice_is_refused_and_the_ladder_is_immutable():
    ladder = sl.ladder_for("PROBE")
    once = sl.grant(ladder, sl._probe_decision(sl.TECHNICAL_BINDING))
    assert ladder.granted() == () and once.granted() == (sl.TECHNICAL_BINDING,)
    with pytest.raises(sl.StageError):
        sl.grant(once, sl._probe_decision(sl.TECHNICAL_BINDING))


# -- las seis son seis preguntas, no seis grados -----------------------------------------------------------------
def test_every_stage_says_what_it_does_not_imply_and_who_answers_it():
    for stage in sl.STAGES:
        meaning = sl.STAGE_MEANING[stage]
        assert meaning["label"] and meaning["question"] and meaning["who_answers"]
        assert meaning["does_not_imply"] and meaning["evidence_required"]
    # la 6 dice que no se sigue de la 5 ni de las cinco juntas
    assert "ni de las cinco anteriores juntas" in sl.STAGE_MEANING[sl.ASSESSMENT_INSTRUMENT]["does_not_imply"]


def test_the_registry_three_levels_cover_only_two_of_the_six():
    found = sl.report()["registry_correspondence"]
    assert sorted(found["mapping"]) == sorted([sl.FORMATIVE_USE, sl.ASSESSMENT_INSTRUMENT])
    assert len(found["stages_the_registry_has_no_level_for"]) == 4
    # control negativo: los dos niveles que sí existen son los del registro, no nombres nuevos
    assert found["mapping"][sl.FORMATIVE_USE] == cr.APPROVED_FOR_FORMATIVE_READING
    assert found["mapping"][sl.ASSESSMENT_INSTRUMENT] == cr.APPROVED_AS_ASSESSMENT_INSTRUMENT


# -- la etapa 2 hoy ---------------------------------------------------------------------------------------------
def test_stage_two_is_measured_on_the_case_bank_and_is_at_zero():
    found = sl.stage_two_today()
    assert found["stage_two_state"] == sl.NOT_GRANTED
    declared = found["declared_opportunities"]
    assert declared["verdict"] == "NO_CASE_OF_THE_BANK_DECLARES_AN_OPPORTUNITY_FOR_ANY_COMPETENCY_OF_THIS_PROGRAMME"
    # control negativo: el banco sí declara oportunidades, con otro vocabulario
    assert declared["objective_codes_the_bank_declares"] and declared["cases_in_the_bank"] >= 1


# -- el informe -----------------------------------------------------------------------------------------------
def test_the_report_is_deterministic_and_grants_nothing():
    first = json.dumps(sl.report(), sort_keys=True, default=str)
    assert first == json.dumps(sl.report(), sort_keys=True, default=str)
    found = sl.report()
    assert found["granted_by_this_module"] == []
    assert found["usable_with_residents"] is False
    assert found["approval"] == cs.NOT_APPROVED
    assert found["deterministic"] == {"model_calls": 0, "random": False, "clock": False}


def test_the_ladder_is_not_read_from_the_program_dictionary():
    program = cr.emergency_medicine()
    assert cr.may_read_evidence(program) is True             # su documento sí está verificado
    ladder = sl.ladder_for(program)
    assert ladder.granted() == ()                            # y aun así ninguna etapa está concedida
    assert ladder.program_id == program["program_id"]
    # control negativo: el provisional tampoco abre nada, por otra razón
    assert sl.ladder_for(cr.internal_hospital_medicine()).granted() == ()
    assert cp.may_read_evidence(cr.internal_hospital_medicine()["document_state"]) is False
