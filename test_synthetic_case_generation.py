"""Las pruebas de ``test_synthetic_case_generation_analysis``: el caso candidato sintético, con sus controles.

Cada compuerta se mide en las dos direcciones: rechaza lo que tiene que rechazar y **no** rechaza lo que no. Una
compuerta que nunca dispara no demuestra nada, y una que dispara siempre tampoco.
"""
from __future__ import annotations

import json

import pytest

import curricular_registry as cr
import curricular_sources as cs
import test_synthetic_case_generation_analysis as sg


@pytest.fixture(scope="module")
def case():
    return sg.build_case(sg.CANDIDATE_CONFIGURATION)


@pytest.fixture(scope="module")
def plurality(case):
    return sg.not_a_single_sequence(case)


# == 0 · la compuerta de autorización ==============================================================================
def test_only_the_framework_with_the_development_decision_may_derive_a_synthetic_case():
    found = sg.authorization()
    assert found["use_scope"] == cr.DEVELOPMENT_FORMATIVE_USE
    assert found["use_decision"]["decision_id"] == "FD-CURR4-01"
    assert found["may_be_used_for_synthetic_cases"] is True
    # y lo que esa misma decisión NO autoriza, medido y no prometido
    assert found["what_it_does_not_authorize"]["residents"] is False
    assert found["what_it_does_not_authorize"]["formative_reading_of_an_encounter"] is False
    assert found["what_it_does_not_authorize"]["assessment_of_competence"] is False


def test_a_provisional_framework_cannot_derive_a_case_and_the_refusal_says_why():
    for program in (cr.internal_medicine(), cr.hospital_medicine()):
        assert cr.may_be_used_for_synthetic_cases(program) is False
        with pytest.raises(sg.NotAuthorized) as refused:
            sg.build_case(sg.CANDIDATE_CONFIGURATION, program=program)
        assert program["program_id"] in str(refused.value)


# == 1 · la fisiología inicial, dentro de la envolvente ============================================================
def test_the_envelope_is_measured_over_the_cases_of_the_family_and_not_estimated():
    found = sg.arrival_envelope("pneumonia")
    assert found["cases_it_is_measured_over"] == ["pneumonia_46f", "pneumonia_83m"]
    assert found["numbers"]["sbp"] == {"minimum": 92, "maximum": 96,
                                       "cases": {"pneumonia_46f": 92, "pneumonia_83m": 96}}
    assert found["categories"]["mental_status"] == ["Alert", "Drowsy"]
    with pytest.raises(sg.SyntheticCaseError):
        sg.arrival_envelope("cardiology")


def test_every_arrival_value_says_whether_it_is_copied_or_inside_the_range():
    found = sg.initial_physiology(sg.CANDIDATE_CONFIGURATION)
    assert found["outside_the_envelope"] == []
    assert set(found["copied"]) | set(found["inside_the_range"]) == set(found["values"])
    assert not set(found["copied"]) & set(found["inside_the_range"])
    for name, item in found["values"].items():
        assert item["provenance"] in (sg.COPIED, sg.INSIDE_THE_RANGE)
        if item["provenance"] == sg.COPIED:
            assert item["copied_from"]
    # el candidato elige de verdad: más de la mitad de sus valores no son copias de un caso
    assert len(found["inside_the_range"]) > len(found["copied"])


def test_a_value_outside_the_envelope_refuses_the_case_and_a_value_inside_does_not():
    outside = {**sg.CANDIDATE_CONFIGURATION,
               "arrival": {**sg.CANDIDATE_CONFIGURATION["arrival"], "sbp": 120}}
    with pytest.raises(sg.PhysiologyOutsideTheEnvelope) as refused:
        sg.initial_physiology(outside)
    assert "92" in str(refused.value) and "96" in str(refused.value)
    assert "no inventa parámetros" in str(refused.value)
    # una categoría que la familia no usa también se rechaza
    with pytest.raises(sg.PhysiologyOutsideTheEnvelope):
        sg.initial_physiology({**sg.CANDIDATE_CONFIGURATION,
                               "arrival": {**sg.CANDIDATE_CONFIGURATION["arrival"],
                                           "mental_status": "Unresponsive"}})
    # control: en el borde exacto de la envolvente no se rechaza
    edge = {**sg.CANDIDATE_CONFIGURATION, "arrival": {**sg.CANDIDATE_CONFIGURATION["arrival"], "sbp": 96}}
    assert sg.initial_physiology(edge)["values"]["sbp"]["provenance"] == sg.COPIED


def test_a_configuration_that_omits_a_field_of_the_arrival_is_refused():
    short = {**sg.CANDIDATE_CONFIGURATION,
             "arrival": {key: value for key, value in sg.CANDIDATE_CONFIGURATION["arrival"].items()
                         if key != "crt"}}
    with pytest.raises(sg.SyntheticCaseError) as refused:
        sg.initial_physiology(short)
    assert "crt" in str(refused.value) and "nadie eligió" in str(refused.value)


# == 2 · la narrativa, compuesta y con procedencia =================================================================
def test_every_element_of_the_narrative_carries_its_provenance():
    found = sg.narrative(sg.CANDIDATE_CONFIGURATION)
    assert found["model_calls"] == 0
    assert found["elements_total"] == found["reused_verbatim"] + found["recomposed_by_a_template"]
    assert found["recomposed_by_a_template"] == 1, "sólo la presentación se recompone"
    for element in found["elements"]:
        assert element["provenance"] in sg.PROVENANCES
        assert element["text"]
        if element["provenance"] == sg.REUSED_VERBATIM:
            assert element["reused_from"]["case"] and element["reused_from"]["section"]
    # y reusa material de los dos casos de la familia, no de uno
    assert found["cases_it_reuses"] == ["pneumonia_46f", "pneumonia_83m"]


def test_every_reused_sentence_is_literal_in_the_case_it_says_it_comes_from():
    import clinical_cases as cc
    variants = {item["id"]: item for item in cc.FAMILIES["pneumonia"]["variants"]}
    for element in sg.narrative(sg.CANDIDATE_CONFIGURATION)["elements"]:
        if element["provenance"] != sg.REUSED_VERBATIM:
            continue
        said = element["reused_from"]
        found = sg._sentences_of(variants[said["case"]], said["section"], said["key"])
        assert element["text"] == found[said["index"]], said


def test_the_template_only_touches_the_patient_and_keeps_every_clinical_word():
    import clinical_cases as cc
    anchor = cc.variant_by_id("pneumonia_46f")["presentation"]
    found = sg.narrative(sg.CANDIDATE_CONFIGURATION)
    assert found["presentation"].startswith("A 61-year-old woman presents")
    # el resto de la frase es literal del caso reusado: cambia la edad, y nada más
    assert found["presentation"].split("woman", 1)[1] == anchor.split("woman", 1)[1]
    assert "46-year-old" not in found["presentation"]


def test_a_presentation_the_template_cannot_recompose_is_refused_and_not_guessed():
    import clinical_cases as cc
    # el otro caso de la familia empieza por «An 83-year-old man is brought by his daughter»: la plantilla sí sabe
    # recomponer esa forma, así que el control usa una frase que no tiene la forma de ninguna
    with pytest.raises(sg.SyntheticCaseError) as refused:
        sg._recompose_presentation("The patient feels unwell.", age=61, sex="female")
    assert "no inventa otra" in str(refused.value)
    # control en la otra dirección: con la forma que sí sabe, recompone y conserva el resto
    found = sg._recompose_presentation(cc.variant_by_id("pneumonia_83m")["presentation"], age=61, sex="female")
    assert found["text"].startswith("A 61-year-old woman is brought by her daughter")
    assert "his daughter" not in found["text"]


# == 2 bis · la coherencia de la composición =======================================================================
def test_the_candidates_composition_is_coherent_on_all_five_checks():
    found = sg.coherence(sg.CANDIDATE_CONFIGURATION)
    assert found["coherent"] is True and found["problems"] == []
    assert list(found["checks"]) == list(sg.COHERENCE_CHECKS)
    assert found["sides_in_the_reused_material"] == ["right"]
    assert found["comorbidities_named_in_the_narrative"] == found["comorbidities_declared"]
    assert found["what_it_cannot_check"]


@pytest.mark.parametrize(("broken", "check"), [
    # la historia del otro caso la cuenta su hija: mezclarla cambiaría de narrador a media frase
    ({"narrative": {**sg.CANDIDATE_CONFIGURATION["narrative"],
                    "history": {**sg.CANDIDATE_CONFIGURATION["narrative"]["history"],
                                "onset": ({"case": "pneumonia_83m", "index": 0},)}}}, sg.VOICE),
    # su examen respiratorio es del lado izquierdo y la radiografía de este candidato es del derecho
    ({"narrative": {**sg.CANDIDATE_CONFIGURATION["narrative"],
                    "examination": {**sg.CANDIDATE_CONFIGURATION["narrative"]["examination"],
                                    "Respiratory": {"case": "pneumonia_83m"}}}}, sg.LATERALITY),
    # y su examen neurológico describe a un paciente somnoliento, no a uno alerta
    ({"narrative": {**sg.CANDIDATE_CONFIGURATION["narrative"],
                    "examination": {**sg.CANDIDATE_CONFIGURATION["narrative"]["examination"],
                                    "Neurological": {"case": "pneumonia_83m"}}}}, sg.CONSCIOUSNESS),
    # un antecedente que la narrativa no nombra
    ({"patient": {**sg.CANDIDATE_CONFIGURATION["patient"], "comorbidities": ("hypertension",)}},
     sg.COMORBIDITIES),
])
def test_an_incoherent_composition_is_refused_and_the_refusal_names_the_rule(broken, check):
    with pytest.raises(sg.IncoherentComposition) as refused:
        sg.coherence({**sg.CANDIDATE_CONFIGURATION, **broken})
    assert check in str(refused.value)


def test_the_pronoun_check_bites_on_a_sentence_of_the_other_patient():
    # el examen neurológico del otro caso no lleva pronombre; su historia sí, y por eso la voz y el pronombre son
    # dos compuertas distintas: ésta se mide sobre una frase que lleva «his»
    with pytest.raises(sg.IncoherentComposition) as refused:
        sg.coherence({**sg.CANDIDATE_CONFIGURATION, "history_source": "Daughter",
                      "narrative": {**sg.CANDIDATE_CONFIGURATION["narrative"],
                                    "history": {**sg.CANDIDATE_CONFIGURATION["narrative"]["history"],
                                                "medications": ({"case": "pneumonia_83m", "index": 0},)}}})
    assert sg.PRONOUN in str(refused.value)


# == 3 · el caso, con el constructor real y marcado como sintético =================================================
def test_the_case_has_the_shape_of_a_bank_case_and_says_it_is_synthetic(case):
    import clinical_cases as cc
    anchor = cc.variant_by_id("pneumonia_46f")
    assert set(case) == set(anchor) | {"synthetic"}
    assert case["engine"]["family"] == "pneumonia"
    assert case["engine"]["definitive_actions"] == ["antibiotics", "oxygen", "fluid"]
    assert case["engine"]["baseline_hemoglobin"] == 12.6 and case["engine"]["baseline_lactate"] == 3.5
    assert case["patient"]["age_years"] == 61 and case["patient"]["pronouns"] == "she/her"
    assert case["patient"]["body"]["weight_kg"] == 68
    said = case["synthetic"]
    assert said["state"] == sg.SYNTHETIC_CANDIDATE
    assert said["model_calls"] == 0
    assert said["registered_in_the_bank"] is False and said["clinically_validated"] is False
    assert said["usable_with_residents"] is False
    assert said["generated_from"]["use_decision"] == "FD-CURR4-01"
    assert list(said["coherence_checks"]) == list(sg.COHERENCE_CHECKS)


def test_the_case_is_registered_nowhere_the_application_can_reach(case):
    found = sg.nothing_was_registered(case)
    assert found["registered_anywhere"] is False
    assert found["in_clinical_cases_families"] is False
    assert found["in_review_candidates"] is False
    assert found["in_the_assessment_bank"] is False
    assert found["variant_by_id_refuses_it"] is True
    # control en la otra dirección: la misma medición encuentra un caso que SÍ está en el banco
    import clinical_cases as cc
    assert sg._variant_by_id_refuses("pneumonia_46f") is False
    assert sg.nothing_was_registered(cc.variant_by_id("pneumonia_46f"))["registered_anywhere"] is True


def test_the_case_is_deterministic_byte_for_byte():
    first = sg.build_case(sg.CANDIDATE_CONFIGURATION)
    assert sg.case_digest(first) == sg.case_digest(sg.build_case(sg.CANDIDATE_CONFIGURATION))
    assert json.dumps(first, sort_keys=True, default=str) == json.dumps(
        sg.build_case(sg.CANDIDATE_CONFIGURATION), sort_keys=True, default=str)


def test_the_resident_never_reads_the_diagnosis_in_what_the_case_shows(case):
    """Lo que el residente lee no trae el diagnóstico: está en el bloque docente, como en los casos del banco."""
    shown = " ".join([case["presentation"],
                      *[item for value in case["history"].values() for item in value],
                      *case["examination"].values()]).lower()
    assert "pneumonia" not in shown and "hypoperfusion" not in shown
    assert case["faculty"]["diagnosis"]


# == 4 · las oportunidades, derivadas y no declaradas ==============================================================
def test_the_opportunities_come_from_the_competency_and_are_proposed_not_declared(case):
    found = sg.opportunities(sg.CANDIDATE_CONFIGURATION)
    assert found["competency"]["code"] == "R1-04"
    assert found["behaviors_bound"] == 3 and found["behaviors_no_field_can_carry_yet"] == []
    assert found["minimum_turns_the_encounter_must_allow"] == 2
    said = found["proposed_declaration"]
    assert said["opportunity"] is None, "nadie la declaró"
    assert found["state"] == sg.PROPOSED_NOT_DECLARED
    # los tres campos del vocabulario del repositorio están, y las palabras vienen del documento
    for name in found["the_vocabulary_it_would_have_to_use"]["when_yes"]:
        assert name in said
    assert "Reassessing the patient" in said["observable_component"]
    assert said["expected_evidence"] and all("·b" in item for item in said["expected_evidence"])
    assert found["approval"] == cs.NOT_APPROVED


def test_no_opportunity_of_this_case_is_readable_by_the_repositorys_own_gate(case):
    """La prueba de que «propuesta» no es un adorno: el banco de evaluación no tiene este caso, así que nada que
    lea oportunidades declaradas encuentra una."""
    import case_assessment_bank
    assert case["id"] not in case_assessment_bank.CASES


# == 5 · las trayectorias alternativas, corridas ===================================================================
def test_the_substitution_into_a_real_encounter_is_faithful_byte_for_byte():
    found = sg.substitution_is_faithful("pneumonia", "pneumonia_46f")
    assert found["identical"] is True and found["fields_that_differ"] == []


def test_every_declared_trajectory_runs_through_the_real_reader_and_the_legacy_engine(plurality):
    assert plurality["trajectories_run"] == ["A", "B", "C"]
    assert plurality["every_turn_executed"] is True
    # la autoridad es la del motor heredado, dicha en cada corrida y no supuesta
    run = sg.run_trajectory(sg.build_case(sg.CANDIDATE_CONFIGURATION), "A")
    assert "COMMON_CORE_RUNTIME_AUTHORITY = False" in run["authority"]
    assert all(turn["fates"] == ["EXECUTED"] for turn in run["turns"])
    for name, sequence in plurality["order_class_sequences"].items():
        assert sequence, name
    # las clases las leyó el lector real: una orden de antibiótico se lee como `antibiotics`, no como una etiqueta
    assert plurality["order_class_sets"]["A"] == ["antibiotics", "fluid", "oxygen"]
    assert plurality["order_class_sets"]["C"] == ["oxygen"]


def test_the_case_does_not_resolve_by_one_predetermined_sequence(plurality):
    """La prohibición literal del encargo, medida sobre lo que el motor hizo: dos secuencias distintas llegan a un
    estado comparable y una tercera, incompleta, se separa."""
    assert plurality["the_two_reasonable_managements_differ"] is True
    assert plurality["and_they_give_the_same_orders_in_a_different_order"] is True
    assert plurality["order_class_sequences"]["A"] != plurality["order_class_sequences"]["B"]
    # llegan a un estado comparable: ninguna variable comparada se separa más de lo que se separa la incompleta
    comparable = plurality["they_reach_a_comparable_state"]["distance"]
    separated = plurality["the_incomplete_management_separates"]["C"]
    assert comparable["sbp"] < separated["sbp"] and comparable["crt"] < separated["crt"]
    # y el motor distingue de verdad: la incompleta no mejora la perfusión
    spread = plurality["final_spread"]
    assert spread["crt"]["C"] > spread["crt"]["A"] and spread["crt"]["C"] > spread["crt"]["B"]
    assert spread["sbp"]["C"] < spread["sbp"]["A"] and spread["sbp"]["C"] < spread["sbp"]["B"]


def test_the_trajectories_are_run_and_not_reviewed(plurality):
    assert plurality["state"] == sg.RUN_NOT_REVIEWED
    assert "ninguna persona docente" in plurality["what_this_is_not"]
    for name in plurality["trajectories_run"]:
        assert sg.TRAJECTORIES["pneumonia"][name]["expected"]


def test_a_case_with_fewer_than_two_definitive_interventions_is_refused(case):
    one = {**case, "engine": {**case["engine"], "definitive_actions": ["oxygen"]}}
    with pytest.raises(sg.SingleSequenceRefused) as refused:
        sg.not_a_single_sequence(one)
    assert "una sola secuencia" in str(refused.value)
    # control: con las tres que el caso declara, no se rechaza
    assert sg.not_a_single_sequence(case)["definitive_interventions_the_case_declares"]


# == 6 · sin modelo, sin red, sin gasto ============================================================================
def test_no_route_of_this_line_calls_a_model_or_the_network():
    found = sg.deterministic_and_free()
    assert found["free_of_models_and_network"] is True
    assert found["forbidden_imports_found"] == []
    assert found["model_calls"] == found["network_calls"] == found["paid_calls"] == 0
    # control negativo: el detector sabe qué buscar
    assert {"openai", "requests"} <= set(sg.FORBIDDEN_IMPORTS)


def test_the_candidate_report_is_deterministic_and_authorizes_nothing():
    first = sg.report(run=False)
    assert json.dumps(first, sort_keys=True, default=str) == json.dumps(sg.report(run=False), sort_keys=True,
                                                                        default=str)
    assert first["state"] == sg.SYNTHETIC_CANDIDATE
    assert first["usable_with_residents"] is False and first["clinically_validated"] is False
    assert first["approval"] == cs.NOT_APPROVED
    assert first["stages_advanced"] == [] and first["cases_registered"] == []
    assert first["opportunities_declared"] == []
    assert first["deterministic"] == {"model_calls": 0, "random": False, "clock": False, "network_calls": 0}
