"""La cadena completa: competencia → comportamiento observable → oportunidad de observación → especificación.

Lo que faltaba (2026-12-21). La especificación decía **qué** observar y **dónde** quedaría registrado, y nombraba
el vocabulario con el que un caso declara su oportunidad; no decía nada de las **oportunidades que ya existen**.
Ese era el eslabón que faltaba entre un comportamiento y un caso, y `curricular_program.observation_requirements`
lo cierra con tres cosas que ya vivían en el repositorio:

* por qué regla un encuentro puede tener la oportunidad (`observation_opportunities`);
* qué declara hoy cada caso de ese contexto clínico para esa competencia (`case_assessment_bank`);
* qué parte del encuadre entregado nombra la propia oportunidad, y qué casos lo entregan (`encounter_framing`).

Qué protegen estas pruebas.

* La cadena entera corre sobre el programa de referencia y es **determinista**: dos veces, los mismos bytes.
* La especificación **se detiene** antes de escribir un caso, y ningún estado la vuelve usable con residentes.
* El eslabón nuevo **no declara** ninguna oportunidad: entrega la evidencia para decidirla.
* Un hueco declarado viaja hasta la especificación con su motivo, y una revisión no lo convierte en observable.
* Nada de esto puntúa.
"""
import json
import re

import pytest

import case_pipeline as pipe
import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_view as cv
import encounter_framing as ef

#: Una competencia cuyos tres comportamientos se vinculan, y otra con un hueco declarado.
WHOLE = "R2-05"
WITH_A_GAP = "R1-07"
#: 2026-12-29 (`FD-GREEN-40`): `R1-07` **dejo de tener un hueco**. El trabajo del encuadre (AJ6/AI3, version `CT-4`,
#: `9147db22`) cerro sus dos huecos abriendo en el registro una ranura aparte para la respuesta del residente, que es
#: justo lo que el texto del hueco pedia. `WITH_A_GAP` se conserva donde lo que se mide no es el hueco --las dos
#: pruebas que lo usan siguen verdes-- y la que SI necesita un hueco vivo pasa a esta, medida: hoy los unicos huecos
#: declarados vivos son `R1-06.b1` y `R1-06.b2`.
STILL_WITH_A_GAP = "R1-06"


def _program():
    return cr.emergency_medicine()


def test_g1_the_chain_runs_end_to_end_from_one_competency_and_is_deterministic():
    program = _program()
    spec = cp.propose(program, WHOLE, training_level=2, family="gi_bleed")
    # 1 · la competencia, con dónde está en el documento oficial y su nivel de formación
    assert spec["competency"]["code"] == WHOLE and spec["competency"]["locator"]
    assert spec["document"]["verified_on"], "el documento de origen viaja con la especificación"
    # 2 · los comportamientos observables, cada uno con el campo del registro donde aparecería
    assert [item["behavior_id"] for item in spec["behaviors_to_observe"]] == [f"{WHOLE}·b{n}" for n in (1, 2, 3)]
    assert all(set(item["records_in"]) <= cv.STEP_PATHS for item in spec["behaviors_to_observe"])
    # 3 · la oportunidad de observación: la regla, lo que declara cada caso y el encuadre que la propia
    #     oportunidad nombra -- el eslabón que faltaba
    needed = spec["observation_opportunity"]
    assert needed["schema"] == "observation_requirements_v1"
    assert {item["rule"] for item in needed["how_an_encounter_can_get_it"]} == {
        "generation_target", "declared", "transition_fallback"}
    assert needed["opportunity_as_the_curriculum_states_it"]
    assert needed["existing_cases"] and all(item["id"] for item in needed["existing_cases"])
    # 4 · y la especificación completa es una función determinista de esas entradas
    assert json.dumps(spec, sort_keys=True) == json.dumps(
        cp.propose(program, WHOLE, training_level=2, family="gi_bleed"), sort_keys=True)


def test_g2_the_new_link_reports_what_exists_and_declares_no_opportunity():
    program = _program()
    needed = cp.observation_requirements(program, WITH_A_GAP, family="acs")
    # ningún caso del banco declara hoy una oportunidad para un desafío de decisión: se dice, no se supone
    assert all(item["declares"] == cp.NOT_DECLARED for item in needed["existing_cases"])
    # la oportunidad de R1-07 nombra la impresión de entrega, y el inventario dice qué casos la entregan
    assert needed["framing_the_opportunity_names"] == ef.HANDOVER_IMPRESSION
    supplying = [item["id"] for item in needed["existing_cases"] if item["supplies_the_framing"]]
    assert len(supplying) == 1, supplying
    # y lo que un caso tendría que declarar es el vocabulario del propio repositorio, sin reescribir
    import observation_opportunities
    assert needed["the_case_must_declare"]["opportunity"] == list(observation_opportunities.STATES)
    assert needed["the_case_must_declare"]["when_yes"] == list(observation_opportunities._NEEDS["yes"])
    assert "declara no opportunity" not in json.dumps(needed), "no se inventa un estado nuevo"
    assert needed["approval"] == cp.NOT_APPROVED
    assert "declares no opportunity" in needed["what_this_is_not"]
    # una competencia que no es objetivo de este repositorio no rompe nada: lo dice y sigue
    document = cp.declare_document(organization="A College", document="Sample competencies", version="v1",
                                  url="https://example.org/x.pdf", verified_on="2026-12-21",
                                  verified_by="declared for this test", specialty="internal_hospital_medicine",
                                  page_convention="1-based")
    sample = cp.build(document, [cp.declare_competency(
        "SAMPLE-1", "Something observable", "p. 1",
        [{"behavior": "Names the management priority and what they expect of it."}])])
    other = cp.observation_requirements(sample, "SAMPLE-1", family="gi_bleed")
    assert other["opportunity_as_the_curriculum_states_it"] is None
    assert other["framing_the_opportunity_names"] is None
    assert all(item["supplies_the_framing"] is None for item in other["existing_cases"])
    for wrong in (("SAMPLE-9", "gi_bleed"), ("SAMPLE-1", "not_a_family")):
        with pytest.raises(cp.ProgramError):
            cp.observation_requirements(sample, wrong[0], family=wrong[1])


def test_g3_a_declared_gap_travels_to_the_specification_with_its_reason():
    # 2026-12-29 (`FD-GREEN-40`): la competencia de sonda cambia de `R1-07` a `R1-06`, porque la primera dejo de
    # tener un hueco. Lo que esta prueba protege no es cual es: es que un hueco declarado viaje a la especificacion
    # con su motivo y que una revision curricular NO lo convierta en observable, y eso se exige entero mas abajo,
    # sin tocar nada. Se comprueba primero que la sonda sea de verdad un hueco vivo, para que la prueba no se quede
    # midiendo una lista vacia.
    vivos = [item for item in cb.DECLARED_GAPS if item not in cb.CLOSED_GAPS]
    assert [item for item in vivos if item.startswith(STILL_WITH_A_GAP)], vivos
    spec = cp.propose(_program(), STILL_WITH_A_GAP, training_level=1, family="acs")
    missing = spec["behaviors_that_cannot_be_observed_yet"]
    assert [item["behavior_id"] for item in missing] == [f"{STILL_WITH_A_GAP}·b1",
                                                         f"{STILL_WITH_A_GAP}·b2"]
    gap = missing[0]["declared_gap"]
    assert gap["class"] in cb.GAP_CLASSES and gap["source"] and gap["what_would_close_it"]
    assert gap["approval"] == cb.PROPOSED
    # y una revisión curricular no lo convierte en observable: confirma **exactamente** lo que la especificación
    # pidió, de modo que el hueco no puede colarse como un comportamiento confirmado
    pipeline = pipe.start(spec)
    assert [item["behavior_id"] for item in pipeline["specification"]
            ["behaviors_that_cannot_be_observed_yet"]] == [f"{STILL_WITH_A_GAP}·b1",
                                                            f"{STILL_WITH_A_GAP}·b2"]
    drafted = pipe.advance(pipeline, pipe.DRAFTED, {"origin": "ai_proposal", "draft_id": "d1"})
    asked = [item["behavior_id"] for item in pipeline["specification"]["behaviors_to_observe"]]
    declared = {"rationale": "The handover impression can be checked against the findings.",
                "observable_component": "The resident's stated priority.",
                "expected_evidence": "A priority and an independent assessment in the record."}
    with pytest.raises(pipe.PipelineError) as refused:
        pipe.advance(drafted, pipe.CURRICULAR_REVIEWED,
                     {"reviewer": "faculty-one", "decision": "approved", "opportunity_declared": declared,
                      "behaviors_confirmed": asked + [f"{STILL_WITH_A_GAP}·b1"]})
    assert "exactly the behaviors" in str(refused.value)
    passed = pipe.advance(drafted, pipe.CURRICULAR_REVIEWED,
                          {"reviewer": "faculty-one", "decision": "approved",
                           "opportunity_declared": declared, "behaviors_confirmed": asked})
    assert passed["state"] == pipe.CURRICULAR_REVIEWED and passed["usable_with_residents"] is False


def test_g4_the_specification_stops_before_a_case_and_before_a_resident():
    spec = cp.propose(_program(), WHOLE, training_level=2, family="gi_bleed")
    assert "NOT PERFORMED HERE" in spec["generation"] and "language model" in spec["generation"]
    assert "not a case" in spec["what_this_is_not"]
    # ni narrativa, ni hallazgos, ni fisiología: la especificación nombra los casos que existen y no copia uno
    import clinical_cases
    said = json.dumps(spec, ensure_ascii=False)
    for variant in clinical_cases.FAMILIES["gi_bleed"]["variants"]:
        assert variant["id"] in said, "los casos que ya existen se nombran"
        assert variant["presentation"] not in said, "y ninguno se copia"
        for text in variant["examination"].values():
            assert str(text) not in said
    pipeline = pipe.start(spec)
    assert pipe.usable_with_residents(pipeline) is False
    for state in pipe.STATES:
        assert pipe.usable_with_residents({**pipeline, "state": state}) is False
    assert [item["state"] for item in pipe.blocked_by(pipeline)] == list(pipe.STATES[1:]) + [pipe.PILOT_DECISION]


def test_g5_nothing_in_the_chain_scores():
    program = _program()
    payloads = (cp.observation_requirements(program, WITH_A_GAP, family="acs"),
                cp.propose(program, WHOLE, training_level=2, family="gi_bleed"))
    for payload in payloads:
        said = json.dumps({key: value for key, value in payload.items()
                           if key not in ("what_this_is_not", "generation")})
        for word in ("score", "grade", "percentile", "rank", "satisfactory", "entrustab", "proficien"):
            assert not re.search(rf"\b{word}\w*\b", said, re.I), (word, payload["schema"])
        assert payload["approval"] == cp.NOT_APPROVED
