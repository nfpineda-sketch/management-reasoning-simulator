"""FD-IM2: the Internal / Hospital Medicine framework, measured -- and the barrier measured in both directions.

WHAT THIS FILE IS FOR. ``test_curricular_internal_medicine_analysis`` makes three measurements and declares no curriculum. Every
one of them is checked here against the live declarations, and every assertion that something is REFUSED carries
its own control showing that the same thing, with the one missing piece supplied, is allowed. A refusal nobody can
lift is not a barrier, it is a wall; a barrier is what refuses one thing and permits its twin.

THE BARRIER, and why ``test_c3`` exists. Asserting that a provisional framework raises would still pass if the
framework could not read for some unrelated reason -- a broken trace, an empty criterion list. So the gate is
NEUTRALIZED in one test and the same framework is read again: it reports evidence on every criterion. That is the
breach, measured. Remove the gate and ``test_c1`` and ``test_c2`` fail; make the gate vacuous and ``test_c3``
fails. ``test_c4`` isolates it further: two frameworks identical down to their criterion ids, differing only in
whether anybody verified the document, and only one of them reads.

NOTHING HERE APPROVES, PROMOTES OR VERIFIES ANYTHING, and no test opens a document, reaches a network or calls a
model.
"""
from __future__ import annotations

import ast
import json
import pathlib

import pytest

import clinical_trace_example as example
import curricular_behaviors as cb
import test_curricular_internal_medicine_analysis as im
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv

ROOT = pathlib.Path(__file__).resolve().parent


def _trace():
    return example.build()["trace"]


def _criteria():
    return [{"id": "X1", "label": "priority", "question": "What came first?", "reads": ["priority"]}]


# == A · what exactly is missing, measured with the repository's own validator ======================================
def test_a1_the_five_candidates_are_read_from_the_published_collection_and_none_is_a_source():
    found = im.candidates()
    assert len(found) == 5
    assert [item["n"] for item in found] == [1, 2, 3, 4, 5]
    assert {item["organization"] for item in found} == {
        "ACGME", "Royal College of Physicians and Surgeons of Canada", "Society of Hospital Medicine"}
    for item in found:
        assert item["document_state"] == cp.NOT_VERIFIED
        assert item["may_read_evidence"] is False
        assert item["nobody_opened_it"] is True
        assert item["version_from_the_cover_page"] is None
        # 2026-12-22 (FD-CURR4-02): cada candidato lleva la especialidad de SU programa, no la clave combinada
        assert item["specialty"] in (im.INTERNAL_MEDICINE_SPECIALTY, im.HOSPITAL_MEDICINE_SPECIALTY)
        assert item["specialty_key_before_the_split"] == im.SPECIALTY
    assert [item["specialty"] for item in found] == [im.INTERNAL_MEDICINE_SPECIALTY] * 4 + [
        im.HOSPITAL_MEDICINE_SPECIALTY]
    # and they are READ, not copied: no title, version or link of any candidate is a literal of this module
    source = (ROOT / "test_curricular_internal_medicine_analysis.py").read_text(encoding="utf-8")
    for item in found:
        for field in ("document", "version_as_the_public_source_states_it", "url"):
            assert item[field] not in source, (item["n"], field)


def test_a2_the_missing_fields_are_the_validator_s_answer_and_match_what_the_collection_claims():
    """The three that are missing, measured -- and the same three the published collection states in words."""
    report = im.document_readiness()
    assert report["candidates_declared"] == 5
    assert report["candidates_that_could_be_declared_today"] == 0
    for item in report["candidates"]:
        assert item["missing"] == ["verified_on", "verified_by", "page_convention"]
    # the published collection says exactly this, in prose, in its §2; the measurement reproduces it
    text = (ROOT / im.COLLECTION_DOC).read_text(encoding="utf-8")
    claim = text.split("## 2. Qué falta")[1].split("## 3.")[0]
    assert "quién lo verificó" in claim and "cuándo" in claim and "convención de\npáginas" in claim


def test_a2b_control_supplying_those_three_is_accepted_and_is_still_not_a_verification():
    """The control: the refusal is about those three fields and nothing else, and lifting it verifies nothing."""
    candidate = im.candidates()[0]
    document = cp.declare_document(
        organization=candidate["organization"], document=candidate["document"],
        version=candidate["version_as_the_public_source_states_it"], url=candidate["url"],
        specialty=candidate["specialty"], page_convention="1-based PDF page",
        verified_on="2026-12-21", verified_by="a person who opened it")
    assert document["stage"] == "document"
    # accepted as a DECLARATION, and still not verified: the state is its own field and defaults to no
    assert document["document_state"] == cp.NOT_VERIFIED
    assert document["may_read_evidence"] is False


def test_a3_no_missing_field_of_any_candidate_can_be_supplied_by_a_machine():
    report = im.document_readiness()
    assert report["fields_a_machine_could_supply"] == []
    for item in report["candidates"]:
        assert item["a_machine_could_supply"] == []
        assert set(item["who_can_supply_each"].values()) == {im.BY_A_PERSON_WITH_THE_DOCUMENT}
    # control: the classification is not "everything needs a person" -- one field is the repository's own key
    assert im.FIELD_SUPPLIER["specialty"] == im.BY_A_MACHINE
    assert set(im.FIELD_SUPPLIER) == set(cp.DOCUMENT_FIELDS)


def test_a4_a_version_from_a_public_page_passes_the_validator_which_is_why_c2_is_not_measured_by_it():
    """Measured, not supposed: ``declare_document`` cannot tell a cover page from an organization's web page."""
    candidate = im.candidates()[0]
    assert "page_convention" in im.missing_fields(candidate)
    assert "version" not in im.missing_fields(candidate)      # a non-empty string is all it asks of a version
    assert candidate["version_as_the_public_source_states_it"]
    assert candidate["version_from_the_cover_page"] is None


# == B · the structure, completed to the record side only ===========================================================
def test_b1_the_record_side_is_complete_and_every_slot_is_a_real_field_of_a_trace_step():
    slots = im.record_slots()
    # 2026-12-28: 13. Las DOS rutas nuevas son el material del encuadre que `CT-2` y `CT-3` trajeron al registro, y
    # el modulo ya las distingue por si mismo: llevan `is_context_not_conduct` en True. Se fija eso, que es lo que
    # importa, y no solo el numero.
    # 2026-12-29 (`FD-GREEN-07`), conteo actualizado: 13 -> **15**. Lo movió el trabajo del encuadre (AJ6/AI3,
    # versión `CT-4`, `9147db22`): el léxico ganó DOS entradas nuevas, `framing_use.handover_impression.words` y
    # `framing_use.recent_case_context.words`, que son la respuesta del RESIDENTE y por tanto conducta. La
    # estructura se deriva del léxico (`test_b2`), así que crecer con él es su comportamiento correcto. Lo que esta
    # prueba protege sigue protegido y se exige entero más abajo: cada ranura es un campo real de un paso, el
    # contexto sigue siendo exactamente las mismas cinco rutas, y ninguna celda de competencia se rellena.
    assert len(slots) == 15
    contexto = [slot for slot in slots if slot["is_context_not_conduct"]]
    assert sorted(slot["records_in"] for slot in contexto) == [
        "available_information.visible_at_the_decision", "context.handover.interpretation",
        "context.recent_cases", "observed.changes", "observed.events"], contexto
    assert [item["records_in"] for item in slots] == sorted(item["records_in"] for item in slots)
    for item in slots:
        assert item["records_in"] in cv.STEP_PATHS
        assert item["lexicon_phrases"]
        assert item["competency"] is None and item["locator"] is None
        assert item["state"] == im.AWAITING
        assert "not yet obtained or verified" in item["pending_source"]
    structure = im.structure()
    # 2026-12-29 (`FD-GREEN-07`): las casillas de CONDUCTA pasan de 8 a **10**, y las dos que entran son justo las
    # del encuadre, que `CT-4` separó del material. Las de CONTEXTO siguen siendo cinco, sin moverse, que es la
    # comprobación de que la separación se mantuvo: el material no se convirtió en conducta, se le puso al lado una
    # casilla distinta para lo que el residente hizo con él.
    assert len(structure["conduct_slots"]) == 10
    assert sorted(structure["conduct_slots"])[2:4] == ["framing_use.handover_impression.words",
                                                       "framing_use.recent_case_context.words"]
    # 2026-12-28: las dos rutas del encuadre entran como CONTEXTO, no como conducta. Las casillas de conducta siguen
    # siendo ocho: `CT-2` y `CT-3` no anadieron ninguna, que es justo lo que separa material de conducta.
    assert structure["context_slots"] == ["available_information.visible_at_the_decision",
                                          "context.handover.interpretation", "context.recent_cases",
                                          "observed.changes", "observed.events"]


def test_b2_the_structure_is_derived_from_the_shared_lexicon_and_not_hand_written(monkeypatch):
    derived = {item["records_in"] for item in im.record_slots()}
    assert derived == {path for _, paths in cb.BEHAVIOR_LEXICON for path in paths}
    # control one: add an entry to the lexicon and the structure follows it, so it is not a hand-written list
    monkeypatch.setattr(cb, "BEHAVIOR_LEXICON", cb.BEHAVIOR_LEXICON + ((("probe",), ("action.text",)),))
    assert "action.text" in {item["records_in"] for item in im.record_slots()}
    # control two: a lexicon slot that is NOT a field of a trace step fails loudly instead of becoming a slot
    monkeypatch.setattr(cb, "BEHAVIOR_LEXICON", cb.BEHAVIOR_LEXICON + ((("probe",), ("not.a.field",)),))
    with pytest.raises(im.InternalMedicineError) as refused:
        im.record_slots()
    assert "not a field of a trace step" in str(refused.value)


def test_b3_this_line_declares_no_competency_of_this_specialty_because_no_verified_document_has_one():
    declarable = im.competencies_declarable_today()
    assert declarable["verified_documents_of_this_specialty"] == []
    assert declarable["competencies_declarable_today"] == 0
    assert len(declarable["verified_documents_of_this_repository"]) == 3
    assert all(not item["is_internal_or_hospital_medicine"]
               for item in declarable["verified_documents_of_this_repository"])
    structure = im.structure()
    assert structure["competencies_declared_by_this_line"] == 0
    # and no behavior text of any specialty travels in the structure: only the lexicon's own phrases
    phrases = {phrase for item in structure["record_slots"] for phrase in item["lexicon_phrases"]}
    assert phrases <= {word for words, _ in cb.BEHAVIOR_LEXICON for word in words}


def test_b4_the_published_reverse_mapping_table_omits_four_fields_the_record_already_carries():
    delta = im.slot_delta()
    # 2026-12-28: la tabla publicada no se reescribe --es un registro fechado--, asi que las dos rutas del encuadre
    # se suman a lo que el registro lleva y la tabla no nombra.
    # 2026-12-29 (`FD-GREEN-08`), conteo actualizado: de seis rutas a **ocho**, por las dos entradas de léxico que
    # `CT-4` añadió (`9147db22`). La dirección es la que esta prueba protege y no cambia: lo que crece es lo que el
    # registro lleva y la tabla publicada no nombra, nunca al revés --la segunda aserción, intacta, lo exige-- y la
    # tabla publicada **no se reescribe**, porque es un registro fechado.
    assert delta["in_the_record_and_not_in_the_table"] == [
        "available_information.visible_at_the_decision", "context.handover.interpretation",
        "context.recent_cases", "framing_use.handover_impression.words",
        "framing_use.recent_case_context.words", "observed.events",
        "reasoning.preservation_goal", "reasoning.rationale"]
    assert delta["in_the_table_and_not_in_the_lexicon"] == []
    assert len(delta["named_in_the_published_table"]) == 7


def test_b5_the_competency_columns_of_that_table_are_still_empty_unless_the_document_was_verified():
    """The guard: filling that table is the human review, and it may not happen before the verification."""
    text = (ROOT / im.COLLECTION_DOC).read_text(encoding="utf-8")
    section = text.split("## 3. Propuesta de mapeo")[1].split("### 3.1")[0]
    rows = [line for line in section.splitlines() if line.startswith("| `")]
    assert len(rows) == 6
    filled = [line for line in rows if "a completar" not in line or "página / sección" not in line]
    if filled:
        assert cr.may_read_evidence(cr.internal_hospital_medicine()), \
            f"the competency column was filled in for {len(filled)} rows and no document was verified"


def test_b6_every_gap_names_a_pending_source_and_who_can_close_it():
    gaps = im.gaps()
    # 2026-12-28: 16 = el documento, 13 casillas del registro (11 + las dos del encuadre), los niveles y la reflexion.
    # 2026-12-29 (`FD-GREEN-09`), conteo actualizado: **18** = el documento, **15** casillas del registro (las 13 más
    # las dos de `framing_use` que `CT-4` añadió al léxico), los niveles y la reflexión. Un hueco por casilla es
    # precisamente lo que esta prueba protege: cada casilla nueva llega sin competencia y con su fuente pendiente
    # declarada, que es lo que se exige en el bucle de abajo y no se tocó.
    assert len(gaps) == 18
    assert gaps[0]["gap"] == "THE_OFFICIAL_DOCUMENT"
    assert [item["gap"] for item in gaps].count("THE_TRAINING_LEVELS") == 1
    for item in gaps:
        assert item["pending_source"] and item["what_is_missing"]
        assert item["who_can_close_it"] in (im.BY_A_PERSON_WITH_THE_DOCUMENT, im.BY_A_FACULTY_DECISION)
    # the three context slots say that their evidence is never the resident's conduct
    context = [item for item in gaps if "never as the resident's conduct" in item["what_is_missing"]]
    # 2026-12-28: 5. Las dos de mas son las rutas del encuadre, y entran como CONTEXTO, que es exactamente lo que
    # esta prueba protege: material del encuentro que nunca se lee como conducta de la persona.
    assert len(context) == 5
    assert {"COMPETENCY_FOR::context.handover.interpretation",
            "COMPETENCY_FOR::context.recent_cases"} <= {item["gap"] for item in context}


# == C · the barrier, in both directions, with the gate neutralized as the control ==================================
def _provisional_framework():
    return cp.framework_of(cr.internal_hospital_medicine())


def test_c1_the_provisional_programme_is_refused_at_the_registry_and_at_the_gate():
    program = cr.internal_hospital_medicine()
    assert program["document_state"] == cr.PROVISIONAL and cr.may_read_evidence(program) is False
    with pytest.raises(cp.ProgramError):
        cr.framework_for(program)
    framework = _provisional_framework()
    assert framework.source["may_read_evidence"] is False
    assert cs.may_read_evidence(framework) is False
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.read(_trace(), framework)
    assert "not verified" in str(refused.value)


def test_c2_the_store_refuses_before_it_writes_and_goes_through_the_same_gate():
    """Where a reading becomes persisted evidence beside an attempt, the refusal is the first thing that happens."""
    import inspect
    body = inspect.getsource(__import__("clinical_trace_store").ClinicalTraceStore.interpret)
    assert "cs.may_read_evidence(framework)" in body
    assert body.index("may_read_evidence") < body.index("_transaction")
    assert "cs.read(trace, framework)" in body


def test_c3_each_barrier_protects_on_its_own_for_a_framework_that_declares_the_negative(monkeypatch):
    """Measured: neutralizing the gate does NOT breach, because the reading layer refuses the same framework.

    ``framework_of`` always emits ``may_read_evidence: False`` for a provisional programme, and
    ``curricular_view.interpret`` refuses an explicit ``False``. So for THIS shape there are two independent
    barriers and each one holds alone -- which is why the test below has to use the other shape to measure the
    breach at all.
    """
    framework = _provisional_framework()
    assert framework.criteria                                 # it has criteria to report on
    assert framework.source["may_read_evidence"] is False
    monkeypatch.setattr(cs, "may_read_evidence", lambda _framework: True)
    with pytest.raises(cv.CurricularViewError) as refused:
        cs.read(_trace(), framework)
    assert "was not verified" in str(refused.value)


def test_c3b_the_breach_the_gate_alone_prevents_measured_with_the_gate_neutralized(monkeypatch):
    """THE control that makes test_c1 mean something, on the one shape only the gate covers.

    A framework that claims a curricular document and says NOTHING about verification is what every declaration
    looked like before FD-CURR-01. ``curricular_view.interpret`` still lets it through -- that is the declared
    residual of ``TD-195``, and it is measured here rather than assumed -- and the gate is what refuses it. With
    the gate neutralized the same framework reads a real encounter and reports evidence, which is the breach.
    """
    program = cr.internal_hospital_medicine()
    silent = cv.Framework(id="SAYS_NOTHING", label="Says nothing about verification",
                          criteria=cp.framework_of(program).criteria,
                          source={"document": dict(program["document"])["document"], "version": "none"})
    assert "may_read_evidence" not in silent.source      # the shape: the question is not answered at all
    assert cs.claims_a_curricular_document(silent) and cs.may_read_evidence(silent) is False
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.read(_trace(), silent)
    assert "does not say whether that document was verified" in str(refused.value)
    # the residual, measured: the reading layer on its own does not refuse this shape
    assert cv.interpret(_trace(), silent)["criteria"]
    # and with the gate neutralized, a real encounter is read against a curriculum nobody verified
    monkeypatch.setattr(cs, "may_read_evidence", lambda _framework: True)
    breached = cs.read(_trace(), silent)
    assert len(breached["criteria"]) == len(silent.criteria)
    assert any(item["status"] == cv.EVIDENCE_PRESENT for item in breached["criteria"])
    assert breached["trace"]["trace_digest"] == _trace()["trace_digest"]


def test_c4_two_frameworks_alike_down_to_their_criterion_ids_differ_only_in_the_verification():
    declared = {"id": "TWINS", "label": "Twins", "criteria": _criteria(),
                "source": {"document": "The same document title", "version": "1"}}
    unverified = cs.framework_from_declaration(declared)
    verified = cs.framework_from_declaration(
        {**declared, "document_state": cs.VERIFIED,
         "source": {**declared["source"], "verified_on": "2026-12-21", "verified_by": "a person"}})
    assert [item.id for item in unverified.criteria] == [item.id for item in verified.criteria]
    assert [item.reads for item in unverified.criteria] == [item.reads for item in verified.criteria]
    assert cs.may_read_evidence(verified) is True and cs.may_read_evidence(unverified) is False
    assert len(cs.read(_trace(), verified)["criteria"]) == 1
    with pytest.raises(cs.CurricularSourceError):
        cs.read(_trace(), unverified)


def test_c5_the_reference_programme_reads_at_every_level_it_declares():
    program = cr.emergency_medicine()
    assert cr.may_read_evidence(program) is True
    assert program["training_levels"] == [1, 2, 3]
    assert len(program["competencies"]) == 11 and program["behaviors"] == 33
    # 2026-12-29 (`FD-GREEN-10`), conteo actualizado: 29 ligados y 4 huecos -> **30 y 3**. Lo movieron dos cambios
    # publicados, los dos de cierre y ninguno de pérdida: la decisión docente del 2026-12-28 sobre `TD-250`
    # (`23b952e3`), que convirtió `R2-04·b3` en hueco de la cuarta clase, y el trabajo del encuadre (AJ6/AI3,
    # `CT-4`, `9147db22`), que cerró los dos huecos del encuadre ligando la respuesta del residente. El censo
    # completo, con su clase y en las dos direcciones, se exige en `test_curricular_gap_closure.test_h1`. Lo que
    # esta prueba protege es otra cosa y no se movió: que el programa de referencia **lea en todos los niveles que
    # declara**, que es el bucle de abajo.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert program["bound"] == 29 and len(program["mechanism_gaps"]) == 4
    for level in program["training_levels"]:
        framework = cr.framework_for(program, level=level)
        assert framework.source["may_read_evidence"] is True
        assert cs.read(_trace(), framework)["criteria"]


# == D · what a specialty costs, measured ===========================================================================
def test_d1_a_third_specialty_declared_through_the_same_path_is_refused_until_it_is_verified():
    refused = im.third_specialty_probe(verified=False)
    assert refused["declaration_lines"] == 1
    assert refused["document_state"] == cp.NOT_VERIFIED
    assert refused["may_read_evidence"] is False
    assert refused["read_criteria"] is None and "not verified" in refused["refusal"]
    permitted = im.third_specialty_probe(verified=True)
    assert permitted["document_state"] == cp.VERIFIED
    assert permitted["may_read_evidence"] is True
    assert permitted["read_criteria"] == 1 and permitted["refusal"] is None
    # and both bound through the SHARED lexicon, which is what "no second lexicon" means
    assert refused["bound"] == refused["behaviors"] == 1


def test_d2_the_cost_report_names_the_same_shared_pieces_and_the_qualifier_the_counts_need():
    cost = im.adaptability_cost()
    registry = cost["as_the_registry_measures_it"]
    assert set(registry["shared"]) == {"declaration", "binding", "reading", "record"}
    assert cost["shared_pieces"] == registry["shared"]
    assert "One declaration" in cost["what_a_third_specialty_cost"]
    counts = {key: item["counts_are_of"] for key, item in registry["programs"].items()}
    assert counts[cr.EMERGENCY_MEDICINE] == cr.COUNTS_OF_A_DOCUMENT
    for key in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE):
        assert counts[key] == cr.COUNTS_OF_A_SAMPLE
        assert counts[cr.EMERGENCY_MEDICINE] != counts[key]


def test_d3_the_probe_is_a_probe_and_leaves_nothing_behind():
    assert im.PROBE_SPECIALTY == "adaptability_probe_not_a_curriculum"
    before = {key: dict(item) for key, item in cr.programs().items()}
    im.third_specialty_probe(verified=True)
    assert set(cr.programs()) == set(before)
    for key in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE):
        assert cr.programs()[key]["document_state"] == cr.PROVISIONAL


# == E · what is missing before the provisional state lifts, and that this line lifts none of it ====================
def test_e1_seven_of_the_eight_conditions_block_and_none_of_them_is_machine_work():
    found = im.provisional_until()
    assert found["document_state_today"] == cr.PROVISIONAL
    assert len(found["conditions"]) == 8
    assert found["blocking"] == ["C1_A_DOCUMENT_IS_CHOSEN", "C2_THE_COVER_PAGE_IS_READ",
                                 "C3_THE_PAGE_CONVENTION_IS_RECORDED",
                                 "C4_THE_VERIFICATION_IS_SIGNED_AND_DATED",
                                 "C5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED",
                                 "C6_THE_DOCUMENT_STATE_IS_DECLARED_VERIFIED",
                                 "C8_A_FACULTY_DECISION_APPROVES_A_READING"]
    assert found["blocking_that_a_machine_could_close"] == []
    assert found["by_who"][im.BY_A_MACHINE] == []
    assert len(found["by_who"][im.BY_A_PERSON_WITH_THE_DOCUMENT]) == 4
    assert len(found["by_who"][im.BY_A_FACULTY_DECISION]) == 2
    # the one condition a machine can satisfy is satisfied, and needed nothing built
    satisfied = [item["id"] for item in found["conditions"] if item["satisfied_today"]]
    assert satisfied == ["C7_THE_BEHAVIORS_BIND_OR_BECOME_DECLARED_GAPS"]


def test_e2_control_the_conditions_read_live_data_and_are_not_hardwired_to_false():
    """If a verified programme ever is declared, these same checks flip. Measured on a stand-in, which is
    deliberately NOT a declaration of Internal Medicine: it is this test's own, and it never leaves this test."""
    program = cr.internal_medicine()
    stand_in = {**program, "document_state": cr.VERIFIED,
                "documents": {"chosen": {"organization": "x"}},
                "document": {**dict(program["document"]), "verified_on": "2026-12-21",
                             "verified_by": "a person who opened it", "document_state": cr.VERIFIED},
                "competencies": [{**dict(entry), "locator": "page 14, section 3"}
                                 for entry in program["competencies"]],
                # 2026-12-22 (FD-CURR4-05): una aprobación se honra sólo CON su decisión, así que el sustituto la
                # lleva; sin ella, C8 seguiría bloqueando y la medición no diría lo que quiere decir
                "approval": cr.APPROVED_FOR_FORMATIVE_READING,
                "approval_decision": {
                    "decision_id": "STAND-IN", "decided_on": "2026-12-21", "decided_by": "this test",
                    "scope": program["program_id"], "grants": cr.APPROVED_FOR_FORMATIVE_READING,
                    "evidence": {"program_id": program["program_id"], "audience": "nobody: a stand-in",
                                 "when_it_is_shown": "never"}}}
    flipped = im.provisional_until(stand_in)
    assert flipped["blocking"] == ["C2_THE_COVER_PAGE_IS_READ", "C3_THE_PAGE_CONVENTION_IS_RECORDED"]
    assert "C4_THE_VERIFICATION_IS_SIGNED_AND_DATED" not in flipped["blocking"]
    assert "C5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED" not in flipped["blocking"]
    assert "C6_THE_DOCUMENT_STATE_IS_DECLARED_VERIFIED" not in flipped["blocking"]
    assert "C8_A_FACULTY_DECISION_APPROVES_A_READING" not in flipped["blocking"]


def test_e3_this_line_changed_no_state_of_the_two_declared_programmes():
    assert cr.internal_hospital_medicine()["document_state"] == cr.PROVISIONAL
    assert cr.may_read_evidence(cr.internal_hospital_medicine()) is False
    assert cr.approval_of(cr.internal_hospital_medicine()) == cr.NOT_APPROVED
    assert cr.approval_of(cr.emergency_medicine()) == cr.NOT_APPROVED
    for program in cr.programs().values():
        assert cr.may_be_read_formatively(program) is False
        assert cr.may_assess_competence(program) is False


# == F · what this must never be ====================================================================================
def _imports_of(name):
    tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
    found = {alias.name.split(".")[0] for node in ast.walk(tree)
             if isinstance(node, ast.Import) for alias in node.names}
    return found | {str(node.module).split(".")[0] for node in ast.walk(tree)
                    if isinstance(node, ast.ImportFrom) and node.module}


def test_f1_no_language_model_no_network_and_no_clinical_core_is_imported():
    name = "test_curricular_internal_medicine_analysis.py"
    imports = _imports_of(name)
    for banned in ("openai", "anthropic", "httpx", "requests", "urllib", "streamlit", "ai_interpreter",
                   "management_trace_analysis", "faculty_analysis", "app", "clinical_core", "family_engine",
                   "runtime_authority"):
        assert banned not in imports, (banned, sorted(imports))
    text = (ROOT / name).read_text(encoding="utf-8").lower()
    for word in ("prompt_version", "max_output_tokens", "llm", "gpt-", "http://", "https://"):
        assert word not in text, word


def test_f2_a_fresh_process_builds_the_whole_report_and_loads_no_provider_client():
    import subprocess
    import sys
    program = """
import json, sys
import test_curricular_internal_medicine_analysis as im
report = im.report()
assert report["structure"]["competencies_declared_by_this_line"] == 0
print(json.dumps(sorted({name.split('.')[0] for name in sys.modules})))
"""
    done = subprocess.run([sys.executable, "-c", program], cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-2000:]
    loaded = set(json.loads(done.stdout))
    for banned in ("openai", "anthropic", "httpx", "requests", "streamlit", "ai_interpreter",
                   "management_trace_analysis", "faculty_analysis", "app", "clinical_core"):
        assert banned not in loaded, (banned, sorted(loaded))


def test_f3_nothing_this_module_returns_scores_ranks_or_approves():
    report = im.report()
    forbidden = ("score", "scores", "rank", "ranking", "grade", "level_awarded", "total", "points", "percent",
                 "pass", "fail", "satisfactory")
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

    walk(report)
    assert found == [], f"the report carries {found}"
    assert report["approval"] == cs.NOT_APPROVED
    for part in ("document_readiness", "structure", "provisional_until", "adaptability_cost"):
        assert report[part]["approval"] == cs.NOT_APPROVED


def test_f4_no_sealed_record_of_this_repository_changed():
    """This line touches no record: the published example reproduces byte for byte, with its own digest."""
    # `TD-498`, 2026-12-27: el digesto iba fijado a mano, y la QUINTA representacion del ejemplo --que el contrato
    # de versionado exige, porque la consolidacion cambio el codigo generador-- lo movio. Lo que esta prueba protege
    # es que ESTA linea no toque un registro sellado, y eso se comprueba mejor contra el archivo publicado: si el
    # contenido cambiara sin sellar un sucesor, las dos cosas dejarian de coincidir. El disparador de «cambio algo»
    # vive en `ALL_ENTRIES_DIGEST`, en UN solo sitio, en vez de en una constante copiada por archivo.
    import json
    assert example.reproduce() == json.loads(example.RECORD_PATH.read_text(encoding="utf-8"))
    assert "test_curricular_internal_medicine_analysis.py" not in example.generating_code()
    assert "curricular_registry.py" not in example.generating_code()
