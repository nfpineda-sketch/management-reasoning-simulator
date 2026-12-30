"""FD-CT-21: Emergency Medicine as the reference programme, Internal / Hospital Medicine as the adaptability test.

What these tests protect.

* The Emergency Medicine programme is **assembled** from what this repository already verified -- its documents,
  codes, behaviors, training years and standing limitation -- and this module writes none of it.
* Training levels come from the curriculum, and a level includes the levels before it.
* The programme reads a real Management Trace at a chosen level, and judges nothing.
* The Internal / Hospital Medicine programme is PROVISIONAL: its document was never verified, so it **cannot read
  a real encounter's evidence** -- refused by the registry AND by the reading layer, so no other route buys it.
* Adding a second specialty cost one declaration and no change to any module, and that is measured, not claimed.
* A case proposal is a SPECIFICATION: it says what to observe, where it is recorded, what the family already
  models and what the case must declare -- and it stops before writing a case.
"""
import ast
import json
import re
from pathlib import Path

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv

ROOT = Path(__file__).resolve().parent
EVENT = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
         "learner_input": "Give 250 mL of crystalloid and reassess perfusion in five minutes.",
         "execution_status": "executed",
         "reasoning": {"problem_representation": "Hypoperfusion after blood loss.",
                       "management_priority": "Restore circulating volume.",
                       "expected_effect": "I expect the pressure to rise and the refill to shorten.",
                       "reassessment_target": "Refill and heart rate in five minutes.",
                       "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                           "expected_effect": "stated", "reassessment_target": "stated"}},
         "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
         "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}}}


def test_e1_emergency_medicine_is_assembled_from_what_this_repository_verified():
    import competency_mapping
    import curriculum
    program = cr.emergency_medicine()
    assert program["document_state"] == cr.VERIFIED and cr.may_read_evidence(program)
    assert set(program["documents"]) == set(competency_mapping.SOURCES)
    assert program["document"]["organization"] == competency_mapping.SOURCES["acgme_em_2021"]["organization"]
    assert program["document"]["verified_on"] == competency_mapping.SOURCES["acgme_em_2021"]["verified_on"]
    assert program["mapping_version"] == competency_mapping.MAPPING_VERSION
    # every behavior is the one the mapping already holds, word for word
    for entry in program["competencies"]:
        said = competency_mapping.CHALLENGE_MAPPINGS[entry["code"]]["observable_behaviors"]
        assert [item["behavior"] for item in entry["behaviors"]] == list(said)
        assert entry["training_year"] == curriculum.CHALLENGES[entry["code"]]["year"]
        assert entry["assessment_limitation"] == competency_mapping.ASSESSMENT_LIMITATION
    assert len(program["competencies"]) == len(curriculum.CHALLENGES)
    # 2026-12-21: four of the eight gaps closed against slots of the record that already existed; the four that
    # remain each carry their DECLARED reason, its class and what would close it -- never a blanket sentence.
    # 2026-12-28 (`TD-250` resuelta): seis MÁS, por la razón nueva. Un comportamiento que pretende observar
    # razonamiento ya no queda ligado por `priority` ni por `action.orders`: la orden dice que la acción se indicó,
    # no que el residente comprendiera su indicación. La cobertura BAJA a propósito de 29 a 23, y los seis huecos
    # nuevos **no están escritos a mano**: se derivan del propio comportamiento, que es lo que hace que la regla no
    # necesite ninguna excepción por desafío.
    # 2026-12-28 (mandato: «prioriza la vinculación con evidencia ya disponible»): 23 -> 30 vinculados y
    # 10 -> 3 huecos. Lo que lo movió NO fue relajar nada: `reasoning.problem_representation` y
    # `reasoning.rationale` ya se capturaban en cada decisión y el léxico no las nombraba para estas frases,
    # y los dos del encuadre pasaron a leer la RESPUESTA del residente (`framing_use`, lector `CT-4`), que
    # antes no existía en el registro. Cero preguntas nuevas al residente. `R2-04·b3` pasó de observado a
    # hueco al clasificarlo por lo que pretende observar, y por eso 30 y no 31.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert program["behaviors"] == 33 and program["bound"] == 29 and len(program["mechanism_gaps"]) == 4
    gaps = {item["behavior_id"]: item for item in program["mechanism_gaps"]}
    # 2026-12-28 (tarde): las declaraciones escritas que siguen ABIERTAS son las que deben estar; las dos cerradas
    # conservan su texto fuera de la lista de huecos, declaradas cerradas y con qué las cerró.
    assert (set(cb.DECLARED_GAPS) - set(cb.CLOSED_GAPS)) <= set(gaps), gaps
    assert not (set(cb.CLOSED_GAPS) & set(gaps))
    derivados = set(gaps) - set(cb.DECLARED_GAPS)
    # 2026-12-30: los derivados son dos, `R2-04.b3` y `R3-01.b2`, y los dos por la misma razon: los campos que
    # llevan son de otra clase de observacion que la que su frase pretende.
    assert len(derivados) == 2 and all(gaps[bid]["declared_gap"]["class"] == cb.GAP_EVIDENCE_CLASS
                                      for bid in derivados), derivados
    for behavior_id, gap in gaps.items():
        assert gap["declared_gap"]["class"] in cb.GAP_CLASSES
        assert gap["declared_gap"]["source"] and gap["declared_gap"]["what_would_close_it"]
        if behavior_id in cb.DECLARED_GAPS:
            assert gap["why"] == cb.DECLARED_GAPS[behavior_id]["why"], "the reason is the declared one"
        else:
            # el hueco derivado dice QUÉ clase de observación se quedó sin evidencia y DÓNDE se leería
            assert gap["missing_evidence_for"] and gap["would_carry_it"]
            assert set(gap["missing_evidence_for"]) <= set(cb.REQUIRES_REASONING)
    # and every declared gap is a behavior that really is unbound, so the table cannot rot in either direction
    bound = {item["behavior_id"] for entry in program["competencies"] for item in entry["bindings"]
             if item["bound"]}
    # 2026-12-28 (tarde): the two framing behaviors now bind, and their declaration is RETIRED rather than deleted:
    # `CLOSED_GAPS` names them and `declared_gap` returns them marked CLOSED with what closed them. So the table
    # cannot rot in either direction -- what binds has no OPEN gap, and what closed says so.
    assert not (bound & (set(cb.DECLARED_GAPS) - set(cb.CLOSED_GAPS))), "a behavior that binds has no open gap"
    assert set(cb.CLOSED_GAPS) <= bound, "a gap declared closed must actually bind"
    assert all(cb.declared_gap(bid)["status"] == "CLOSED" for bid in cb.CLOSED_GAPS)


def test_e2_the_training_levels_are_the_curriculum_s_and_a_level_includes_the_ones_before_it():
    program = cr.emergency_medicine()
    levels = cr.levels(program)
    assert sorted(levels) == [1, 2, 3] and program["training_levels"] == [1, 2, 3]
    assert "R3-01" in levels[3] and "R3-01" not in levels[1] + levels[2]
    first = {item["code"] for item in cr.select(program, level=1)}
    second = {item["code"] for item in cr.select(program, level=2)}
    third = {item["code"] for item in cr.select(program, level=3)}
    assert first < second < third, (len(first), len(second), len(third))
    assert len(third) == len(program["competencies"])
    assert [item["code"] for item in cr.select(program, competency="R2-05")] == ["R2-05"]


def test_e3_the_reference_programme_reads_a_real_trace_at_a_level_and_judges_nothing():
    program = cr.emergency_medicine()
    framework = cr.framework_for(program, level=1, rotation="emergency department")
    trace = ct.read([EVENT], encounter={"case_id": "synthetic"})
    view = cv.interpret(trace, framework)
    assert view["trace"]["trace_digest"] == trace["trace_digest"]
    assert view["framework"]["source"]["approval"] == cs.NOT_APPROVED
    assert view["framework"]["source"]["training_stage"] == "year 1"
    assert {item["criterion_id"].split("·")[0] for item in view["criteria"]} <= set(cr.levels(program)[1])
    present = [item for item in view["criteria"] if item["status"] == cv.EVIDENCE_PRESENT]
    assert present, "this encounter said enough for at least one behavior to have evidence"
    said = json.dumps({key: value for key, value in view.items() if key != "what_this_is_not"})
    for word in ("score", "grade", "satisfactory", "percentile", "rank"):
        assert not re.search(rf"\b{word}\w*\b", said, re.I), word


def test_e4_an_unverified_curriculum_cannot_read_a_real_encounter_by_any_route():
    """The line that may not be crossed: the registry refuses it, and so does the reading layer itself."""
    program = cr.internal_hospital_medicine()
    assert program["document_state"] == cr.PROVISIONAL and not cr.may_read_evidence(program)
    assert "may not be used to read any real encounter" in program["provisional_note"]
    with pytest.raises(cp.ProgramError) as refused:
        cr.framework_for(program)
    assert "provisional" in str(refused.value)
    # and going around the registry does not help: the framework carries its own state
    framework = cp.framework_of(program)
    assert framework.source["may_read_evidence"] is False
    with pytest.raises(cv.CurricularViewError) as denied:
        cv.interpret(ct.read([EVENT]), framework)
    assert "was not verified" in str(denied.value)
    # the sample says what it is, everywhere a reader would look
    assert "sample" in program["document"]["document"].lower() or "NOT yet obtained" in program["document"]["document"]
    assert program["document"]["verified_by"].startswith("nobody")


def test_e5_a_second_specialty_cost_one_declaration_and_no_code():
    report = cr.adaptability()
    # 2026-12-22: the combined declaration was split, so the live programmes are three (FD-CURR4-02, TD-252)
    assert set(report["programs"]) == {cr.EMERGENCY_MEDICINE, cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE}
    assert report["programs"][cr.EMERGENCY_MEDICINE]["may_read_evidence"] is True
    for key in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE):
        assert report["programs"][key]["may_read_evidence"] is False
    # and the superseded combined declaration is readable, out of the live set, and names its successors
    assert set(report["superseded"]) == {cr.INTERNAL_HOSPITAL_MEDICINE}
    assert report["superseded"][cr.INTERNAL_HOSPITAL_MEDICINE]["superseded_by"] == list(
        cr.SUPERSEDED_BY_THE_SPLIT)
    assert report["shared"]["binding"].endswith("BEHAVIOR_LEXICON")
    assert "One declaration" in report["what_a_second_specialty_cost"]
    assert "One more declaration" in report["what_the_split_cost"]
    assert report["approval"] == cs.NOT_APPROVED
    # measured, not claimed: both programmes go through the same four things
    for program in (cr.emergency_medicine(), cr.internal_hospital_medicine()):
        assert program["schema"] == "curricular_program_v1"
        for entry in program["competencies"]:
            for item in entry["bindings"]:
                assert item["matched_phrases"] or not item["bound"]
                assert set(item["reads"]) <= cv.STEP_PATHS
    # and this module writes no curriculum: no ACGME code, no behavior of its own outside the labelled sample
    source = (ROOT / "curricular_registry.py").read_text(encoding="utf-8")
    samples = (*cr._IM_SAMPLE, *cr._HM_SAMPLE)
    sample = {item["behavior"] for entry in samples for item in entry["behaviors"]}
    import competency_mapping
    for behaviors in competency_mapping.CHALLENGE_MAPPINGS.values():
        for text in behaviors["observable_behaviors"]:
            assert text not in source, text
    labels = " ".join(entry["label"] for entry in samples).lower()
    for text in sample:
        assert text in source, "the sample is written here, and only the sample"
    assert "sample" in labels, "and it says so in its own label"


def test_e6_a_case_proposal_is_a_specification_and_stops_before_writing_a_case():
    import clinical_cases
    import observation_opportunities
    program = cr.emergency_medicine()
    spec = cp.propose(program, "R2-05", training_level=2, family="gi_bleed")
    assert spec["schema"] == "case_proposal_specification_v1" and spec["training_level"] == 2
    assert [item["id"] for item in spec["existing_cases"]] == \
        [variant["id"] for variant in clinical_cases.FAMILIES["gi_bleed"]["variants"]]
    assert spec["definitive_actions_modelled"] == ["blood", "consult", "ppi"]
    assert spec["the_case_must_declare"]["when_yes"] == list(observation_opportunities._NEEDS["yes"])
    assert spec["the_case_must_declare"]["opportunity"] == list(observation_opportunities.STATES)
    # R2-05's three behaviors all bind since 2026-12-21, so this competency asks for nothing unobservable
    # 2026-12-28 (`TD-250`): `R2-05·b2` («Connects persisting abnormalities to additional management needs»)
    # pretende observar razonamiento causal y su único campo era `priority`. Deja de poder observarse, y la
    # especificación lo DICE en vez de contarlo entre los que sí: ésa es la diferencia que la decisión pedía.
    # 2026-12-28 (tarde): `R2-05·b2` («Connects persisting abnormalities...») volvió a ser observable, y no por
    # relajar la regla: su frase pide que el residente CONECTE, y la justificación que escribe en cada decisión es
    # donde eso se lee. Los tres vuelven a estar, sin ninguna pregunta nueva.
    assert len(spec["behaviors_to_observe"]) == 3
    assert [item["behavior_id"] for item in spec["behaviors_that_cannot_be_observed_yet"]] == []
    assert all(set(item["records_in"]) <= cv.STEP_PATHS for item in spec["behaviors_to_observe"])
    # and a competency that still has a gap carries it into the specification, with its declared reason.
    # 2026-12-28 (`TD-250`): R1-07 lleva ahora DOS, uno de cada clase. El primero es el de la entrega de turno —el
    # encuentro lo entrega y el registro no tiene campo—; el segundo («Explains how the assessment changes or
    # supports initial priorities») sólo tenía `priority`, que no es evidencia de una explicación.
    # 2026-12-28 (tarde): R1-07 ya no lleva ninguno. `b1` se cerró con la respuesta del residente al encuadre, que
    # el registro lleva desde `CT-4`, y `b3` («Explains how the assessment changes...») con la justificación que ya
    # escribía en cada decisión. Ninguna pregunta nueva: dos ranuras que el encuentro ya llenaba.
    handover = cp.propose(program, "R1-07", training_level=1, family="acs")
    assert [item["behavior_id"] for item in handover["behaviors_that_cannot_be_observed_yet"]] == []
    assert len(handover["behaviors_to_observe"]) == 3
    assert "NOT PERFORMED HERE" in spec["generation"]
    assert "not a case" in spec["what_this_is_not"]
    assert spec["competency"]["locator"], "the competency carries where it is in the document"
    # a level the competency does not belong to, and a context the simulator does not model, are refused
    with pytest.raises(cp.ProgramError):
        cp.propose(program, "R2-05", training_level=2, family="not_a_family")


def test_e7_the_emergency_medicine_package_quotes_the_registry_s_own_numbers():
    """A review package is read by a person who then decides: its numbers must be the programme's, not prose."""
    from pathlib import Path
    import competency_mapping
    package = (ROOT / "docs" / "PHASE3_EM_FRAMEWORK_REVIEW_PACKAGE.md").read_text(encoding="utf-8")
    program = cr.emergency_medicine()
    assert f"{program['behaviors']} comportamientos observables" in package
    assert f"**{program['bound']} vinculados**" in package
    assert f"**{len(program['mechanism_gaps'])} huecos**" in package
    for gap in program["mechanism_gaps"]:
        assert gap["behavior_id"] in package and gap["behavior"] in package
    for entry in program["competencies"]:
        assert f"{entry['code']} · {entry['label']}" in package
    for source in competency_mapping.SOURCES.values():
        assert source["document"] in package and source["verified_on"] in package
    # and the two approvals are separated, in the package and in the code
    assert "no se sigue de la primera" in package
    assert cr.approval_of(program) == cr.NOT_APPROVED
    assert not cr.may_be_read_formatively(program) and not cr.may_assess_competence(program)
    # 2026-12-22 (FD-CURR4-05, TD-251): a level is honoured only WITH the decision that grants it, so the
    # hypothetical carries one. The field alone grants nothing -- the next two lines measure both halves.
    claim = {**program, "approval": cr.APPROVED_FOR_FORMATIVE_READING}
    assert cr.approval_of(claim) == cr.NOT_APPROVED, "a field is not a decision"
    formative = {**claim, "approval_decision": {
        "decision_id": "HYPOTHETICAL", "decided_on": "2026-12-22", "decided_by": "nobody: a hypothetical",
        "scope": program["program_id"], "grants": cr.APPROVED_FOR_FORMATIVE_READING,
        "evidence": {"program_id": program["program_id"], "audience": "a hypothetical audience",
                     "when_it_is_shown": "never: this is a measurement"}}}
    assert cr.may_be_read_formatively(formative), "a formative approval is readable"
    assert not cr.may_assess_competence(formative), "and is NEVER an assessment instrument"
    assert cr.APPROVAL_MEANING[cr.APPROVED_AS_ASSESSMENT_INSTRUMENT].startswith("A SEPARATE faculty decision")
