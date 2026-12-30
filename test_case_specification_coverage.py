"""FD-CURR-04: the whole deterministic road from a competency to a case, MEASURED over every combination.

WHAT IS MEASURED, and what each number is for. ``case_specification.coverage`` walks every competency of a
programme, at the training year the curriculum assigns it, in every clinical context this simulator models, and
reports what the two validations of ``case_pipeline`` would each be given. The numbers below are this repository's
own, asserted so that a change in the curriculum, in the case bank or in the case constructor shows up here
instead of being discovered later.

THE MATERIAL FINDING, measured rather than assumed: **no case of the bank declares an opportunity for any of the
eleven decision competencies.** The bank declares opportunities under its own objective codes (C1, C3, C4, C14,
F1, TD1) and the programme's competencies are the curriculum's challenge ids, and the two sets do not meet
anywhere. Only a declared opportunity is what ``observation_opportunities.resolve`` reads, so every one of the 132
combinations needs a case nobody has written. That is a faculty decision nobody has taken -- declaring an
opportunity is made case by case -- and not a defect of any case.

NOTHING HERE GENERATES, REVIEWS, VALIDATES OR APPROVES, and no number of it is a score.
"""
from __future__ import annotations

import pytest

import case_pipeline as pipe
import case_specification as csp
import curricular_program as cp
import curricular_registry as cr


@pytest.fixture(scope="module")
def measured():
    return csp.coverage(cr.emergency_medicine())


def test_v1_the_matrix_covers_every_competency_in_every_clinical_context(measured):
    import clinical_cases
    program = cr.emergency_medicine()
    assert measured["competencies"] == 11 and measured["clinical_contexts"] == 12
    assert measured["combinations"] == 11 * 12 == 132
    assert measured["refused"] == []
    assert len(measured["cells"]) == 132
    assert {item["family"] for item in measured["cells"]} == set(clinical_cases.FAMILIES)
    assert {item["competency"] for item in measured["cells"]} == {entry["code"] for entry
                                                                  in program["competencies"]}
    # each competency is specified at the training year the CURRICULUM assigns it, not at one chosen here
    years = {entry["code"]: entry["training_year"] for entry in program["competencies"]}
    assert all(item["training_level"] == years[item["competency"]] for item in measured["cells"])
    assert sorted({item["training_level"] for item in measured["cells"]}) == [1, 2, 3]


def test_v2_the_numbers_of_this_repository_today(measured):
    """The measurement itself. A change in the curriculum, the bank or the constructor lands here."""
    assert measured["totals"] == {
        "specifications_built": 132,
        "specifications_complete": 132,
        "specifications_incomplete": 0,
        "combinations_an_existing_case_could_satisfy": 0,
        "combinations_needing_a_new_case": 132,
        "contexts_whose_physiology_exists": 12,
        "behaviors_declared": 33,
        # 2026-12-30: 23 y 10 eran las cifras del ciclo en que se escribió esta capa. Entre medias, otro ciclo las
        # llevó a 30 y 3 sin pasar por aquí --esta prueba llevaba fallando desde entonces-- y hoy la tercera
        # afirmación del mandato sobre la reevaluación deja `R3-01·b2` sin evidencia exigible y las fija en 29 y 4
        # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md` §3, `TD-836`). Se pone lo MEDIDO, nunca al revés.
        "behaviors_bound": 29,
        "behaviors_that_are_gaps": 4,
        "distinct_specification_digests": 132,
    }


def test_v3_no_existing_case_declares_an_opportunity_for_any_decision_competency(measured):
    """The material finding, with the two vocabularies in front of the reader."""
    found = measured["declared_opportunities"]
    assert found["cases_in_the_bank"] == 31
    assert found["objective_codes_the_bank_declares"] == ["C1", "C14", "C3", "C4", "F1", "TD1"]
    assert found["codes_both_vocabularies_share"] == []
    assert found["verdict"] == "NO_CASE_OF_THE_BANK_DECLARES_AN_OPPORTUNITY_FOR_ANY_COMPETENCY_OF_THIS_PROGRAMME"
    assert "not a defect of any case" in found["what_it_means"]
    # and therefore no cell claims an existing case could satisfy it
    assert not any(item["an_existing_case_could_satisfy_it"] for item in measured["cells"])


def test_v4_the_clinical_authorship_a_case_still_needs_is_a_property_of_the_constructor(measured):
    """Twelve fields, the same for every combination, read from the real constructor's signature."""
    spread = measured["clinical_authorship"]
    assert spread["fields_needing_clinical_authorship"] == [12] and spread["same_for_every_combination"] is True
    contract = csp.executable_case_requirements()
    assert contract["constructor"] == "clinical_cases._case"
    assert len(contract["required"]) == 15
    classes = {item["argument"]: item["class"] for item in
               csp.executable_case_gap(csp.bridge(cr.emergency_medicine(), "R1-05", training_level=1,
                                                  family="gi_bleed")["specification"])["fields"]}
    assert len([k for k, v in classes.items() if v == csp.NEEDS_AUTHORSHIP]) == 12
    assert classes["family"] == csp.SUPPLIED
    assert {k for k, v in classes.items() if v == csp.CONSTRAINED} == {"identifier", "actions"}


def test_v5_the_matrix_is_deterministic_to_the_byte():
    """Two runs, the same bytes. No model, no randomness, no clock."""
    import json
    program = cr.emergency_medicine()
    one = json.dumps(csp.coverage(program), sort_keys=True, ensure_ascii=False, default=str)
    other = json.dumps(csp.coverage(cr.emergency_medicine()), sort_keys=True, ensure_ascii=False, default=str)
    assert one == other
    assert csp.coverage(program)["deterministic"] == {"model_calls": 0, "random": False, "clock": False}
    # every cell carries its own specification digest, and two cells never share one
    cells = csp.coverage(program)["cells"]
    assert len({item["specification_digest"] for item in cells}) == len(cells)


def test_v6_a_provisional_programme_builds_no_complete_cell():
    """The adaptability test can be MEASURED and specifies nothing: its document was never verified."""
    # 2026-12-28 (`TD-556`): dos cifras de aquí quedaron obsoletas cuando `TD-529` devolvió la declaración superada a
    # sus seis competencias candidatas: era UNA competencia y un código `SAMPLE-HM1` que ya no existe. Con seis, las
    # combinaciones son 72 y no 12. Lo que la prueba protege --que un programa provisional no especifique ningún
    # caso-- no cambia, y con un código real la negativa viene de `document_state` y no de un código inexistente.
    program = cr.internal_hospital_medicine()
    codigos = [item["code"] for item in program["competencies"]]
    assert codigos == [f"IM-CANDIDATE-{index}" for index in range(1, 7)]
    found = csp.coverage(program)
    assert found["document_state"] == cp.PROVISIONAL
    assert found["combinations"] == 6 * 12 == 72
    assert found["totals"]["specifications_built"] == 72
    assert found["totals"]["specifications_complete"] == 0
    assert found["totals"]["specifications_incomplete"] == 72
    assert found["totals"]["combinations_needing_a_new_case"] == 0
    assert all(item["specification_state"] == csp.INCOMPLETE for item in found["cells"])
    # and not one of those cells can start a pipeline
    for family in ("gi_bleed", "acs"):
        with pytest.raises(pipe.PipelineError):
            pipe.start(cp.propose(program, "IM-CANDIDATE-1", training_level=None, family=family))


def test_v7_the_matrix_approves_nothing_and_reaches_no_resident(measured):
    assert measured["usable_with_residents"] is False
    assert measured["approval"] == csp.NOT_APPROVED_FOR_ASSESSMENT
    assert "not a plan and not a judgment" in measured["what_this_is_not"]
    forbidden = ("score", "scores", "rank", "ranking", "grade", "points", "percent", "verdict_level")
    found = []

    def walk(value, path=""):
        if isinstance(value, dict):
            for key, item in value.items():
                if str(key).lower() in forbidden:
                    found.append(f"{path}.{key}")
                walk(item, f"{path}.{key}")
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value):
                walk(item, f"{path}[{index}]")

    walk(measured)
    assert found == []


# -- the document says what the code measured ----------------------------------------------------------------------
DOCUMENT = "docs/PHASE3_CURRICULAR_CASE_HARDENING.md"


def test_v8_the_document_quotes_the_numbers_this_code_measures(measured):
    """A document that states a measurement is bound to it: the numbers come from here, not from memory."""
    import pathlib
    text = " ".join(pathlib.Path(DOCUMENT).read_text(encoding="utf-8").split())
    totals = measured["totals"]
    opportunities = measured["declared_opportunities"]
    for quoted in (f"**{totals['specifications_built']}**",
                   f"**{totals['combinations_an_existing_case_could_satisfy']}**",
                   f"**{totals['contexts_whose_physiology_exists']} de 12**",
                   f"**{totals['behaviors_declared']} · {totals['behaviors_bound']} · "
                   f"{totals['behaviors_that_are_gaps']}**",
                   f"**{totals['distinct_specification_digests']}**",
                   f"({opportunities['cases_in_the_bank']} casos)"):
        assert quoted in text, f"the document does not quote {quoted}"
    # the six objective codes of the bank, exactly as measured
    for code in opportunities["objective_codes_the_bank_declares"]:
        assert f"`{code}`" in text
    # the constructor's own numbers
    contract = csp.executable_case_requirements()
    assert f"{len(contract['required'])} argumentos obligatorios" in text
    # and the digest of the sealed-record measurement that decided where the gate went.
    #
    # `TD-498`, 2026-12-27: esto exigia el digesto de la representacion VIGENTE, y la consolidacion lo rompio con
    # razon. Este documento es del 2026-12-21 y se escribio en la linea phase-5: cita `c7a69e65`, que es la gemela
    # `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL` --medido-- y NO un digesto inventado. La cadena
    # de v0.13 llego a su quinta representacion, asi que pedir la vigente obligaria a reescribir un documento fechado
    # cada vez que nace un sucesor, que es lo contrario del contrato de versionado. Lo que la prueba protege --que el
    # documento este atado a una medicion real y no a la memoria-- se comprueba mejor contra TODAS las
    # representaciones que este repositorio conserva: la cadena mas la gemela. Ninguna se sobrescribio.
    import json
    import clinical_trace_example as example
    conservadas = {json.loads(ruta.read_text(encoding="utf-8"))["record_digest"][:8]: rid
                   for ruta, rid in example.RECORDS}
    gemela = example.ROOT / "docs" / "revision" / "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL.json"
    if gemela.exists():
        conservadas[json.loads(gemela.read_text(encoding="utf-8"))["record_digest"][:8]] = (
            "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL")
    citadas = sorted(prefijo for prefijo in conservadas if prefijo in text)
    assert citadas, ("el documento no cita ninguna representacion que este repositorio conserve; "
                     f"las conservadas son {sorted(conservadas.values())}")


def test_v9_the_document_states_what_this_line_did_not_do():
    import pathlib
    text = pathlib.Path(DOCUMENT).read_text(encoding="utf-8")
    for claim in ("sin aprobar ningún\nmarco", "sin promover", "sin generar ningún caso",
                  "COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`", "piloto con residentes sigue pospuesto"):
        assert claim.replace("\n", " ") in " ".join(text.split()), f"the document does not state: {claim}"
