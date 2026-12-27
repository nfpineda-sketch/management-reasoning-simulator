"""Las pruebas de ``test_curricular_chain_analysis`` y del paquete ``curricular_chain``: la cadena, con sus controles.

Cada compuerta se mide en las dos direcciones: rechaza lo que tiene que rechazar y **no** rechaza lo que no. Y cada
eslabón se mide con su contraste: que la cadena salga entera con un encuentro que ofrece la competencia no dice
nada si no sale rota cuando falta algo.
"""
from __future__ import annotations

import json
import pathlib

import pytest

import clinical_cases
import curricular_behaviors as cb
import curricular_chain as chain
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curriculum
from curricular_chain import candidates as candidates_module
from curricular_chain import ui as candidate_ui
from curricular_chain import verification as verification_module
import test_curricular_chain_analysis as h

ROOT = pathlib.Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def run():
    return h.chain_run()


@pytest.fixture(scope="module")
def built():
    return h.new_candidates()


@pytest.fixture(scope="module")
def sheet():
    return verification_module.worksheet()


# == 1 · los seis eslabones ========================================================================================
def test_the_six_links_are_the_commissions_six_in_its_own_order():
    assert chain.LINKS == (chain.DOCUMENT, chain.COMPETENCY, chain.BEHAVIOR, chain.OPPORTUNITY, chain.EVIDENCE,
                           chain.FEEDBACK)
    # cada uno dice QUÉ MÓDULO lo posee y QUIÉN lo suministra: un eslabón sin dueño no se puede resolver ni exigir
    assert sorted(chain.OWNED_BY) == sorted(chain.LINKS) == sorted(chain.SUPPLIED_BY)
    assert all(str(chain.OWNED_BY[name]).strip() and str(chain.SUPPLIED_BY[name]).strip() for name in chain.LINKS)
    # y sólo el último lo añade este paquete: los cinco anteriores se leen de donde ya están
    owners = [chain.OWNED_BY[name] for name in chain.LINKS]
    assert len([name for name in owners if "curricular_chain" in name]) == 1


def test_the_three_link_states_are_three_different_things_and_not_degrees():
    assert chain.LINK_STATES == (chain.PRESENT, chain.MISSING, chain.REFUSED)
    assert sorted(chain.LINK_STATE_MEANING) == sorted(chain.LINK_STATES)
    assert len({chain.LINK_STATE_MEANING[name] for name in chain.LINK_STATES}) == 3


# == 2 · la cadena corrida, y sus contrastes =======================================================================
def test_the_chain_resolves_end_to_end_for_a_competency_the_encounter_really_offers(run):
    assert run["complete"]["complete"] is True
    assert set(run["complete"]["by_link"].values()) == {chain.PRESENT}
    # la oportunidad es la del repositorio, no una de esta capa: la regla es la del encuentro generado para ella
    opportunity = next(item for item in h.chain.chain(
        cr.emergency_medicine(), run["complete"]["competency"],
        record=h.encounter()["record"])["links"] if item["link"] == chain.OPPORTUNITY)
    assert opportunity["opportunity"]["rule"] == "generation_target"
    assert opportunity["opportunity"]["eligible"] is True


def test_the_same_call_gives_four_different_answers_according_to_what_is_missing(run):
    assert run["the_four_answers_differ"] is True
    contrasts = run["contrasts"]
    # la competencia que ESTE encuentro no ofrece: el cuarto eslabón se rechaza y los anteriores no
    first = contrasts["the_encounter_does_not_offer_this_competency"]
    assert first["first_link_not_resolved"] == chain.OPPORTUNITY
    assert first["by_link"][chain.DOCUMENT] == chain.PRESENT
    assert first["by_link"][chain.OPPORTUNITY] == chain.REFUSED
    # los dos marcos cuyo documento nadie verificó: se rechaza el PRIMERO y con él los tres que leerían un encuentro
    for name in ("internal_medicine_document_is_not_verified", "hospital_medicine_document_is_not_verified"):
        found = contrasts[name]
        assert found["first_link_not_resolved"] == chain.DOCUMENT
        assert [found["by_link"][part] for part in (chain.OPPORTUNITY, chain.EVIDENCE, chain.FEEDBACK)] == \
               [chain.REFUSED] * 3
        # y los dos que NO leen un encuentro siguen resolviéndose: la declaración se puede leer, el encuentro no
        assert found["by_link"][chain.COMPETENCY] == chain.PRESENT
        assert found["by_link"][chain.BEHAVIOR] == chain.PRESENT
    # y sin encuentro no se supone nada en ninguna dirección
    assert contrasts["no_encounter_was_named"]["first_link_not_resolved"] == chain.OPPORTUNITY


def test_a_refused_document_refuses_the_reading_links_BY_IT_and_not_behind_its_back():
    found = chain.chain(cr.internal_medicine(), "SAMPLE-IM1")
    refused = [item for item in found["links"] if item["state"] == chain.REFUSED]
    assert {item["link"] for item in refused} == {chain.DOCUMENT, chain.OPPORTUNITY, chain.EVIDENCE, chain.FEEDBACK}
    assert all(item.get("refused_by") == chain.DOCUMENT for item in refused if item["link"] != chain.DOCUMENT)


def test_the_chain_refuses_a_competency_that_is_not_of_that_programme():
    with pytest.raises(chain.ChainError):
        chain.chain(cr.emergency_medicine(), "SAMPLE-IM1")


# == 3 · la retroalimentación formativa: compuesta, nunca redactada, y mostrada a nadie ============================
def test_every_formative_line_is_composed_from_the_declared_phrase_book(run):
    feedback = run["feedback"]
    assert feedback["lines"], "la cadena entera tiene que traer líneas"
    assert sorted(feedback["phrase_book"]) == sorted(cb.STATES)
    for line in feedback["lines"]:
        assert line["state"] in cb.STATES
        assert line["composed_from"]["sentence"] == line["state"]
        # el texto es la frase declarada de su estado, con las palabras del comportamiento y los campos dentro
        assert str(line["behavior"]) in line["note"]
        assert line["note"] != chain.FEEDBACK_SENTENCES[line["state"]]


def test_the_feedback_carries_no_forbidden_claim_and_the_guard_bites_when_one_is_put_there(run):
    assert run["feedback_problems"] == []
    forged = {"lines": [{"behavior_id": "x", "note": "The resident should have reassessed sooner."}]}
    assert [item["forbidden"] for item in chain.feedback_problems(forged)] == ["should have"]
    # y el control en la otra dirección: una línea limpia no se marca
    assert chain.feedback_problems({"lines": [{"behavior_id": "x", "note": "The record carries their words."}]}) == []


def test_the_feedback_is_shown_to_nobody_because_no_framework_is_approved(run):
    assert run["nothing_is_shown_to_anybody"] is True
    assert run["why_nothing_is_shown"] == chain.NOT_SHOWN
    for program in cr.programs().values():
        assert cr.may_be_read_formatively(program) is False
        assert cr.may_assess_competence(program) is False


def test_the_states_do_not_add_up_to_anything_and_no_line_carries_a_number(run):
    feedback = run["feedback"]
    assert "total" not in feedback and "score" not in feedback
    assert sorted(feedback["states"]) == sorted(cb.STATES)
    assert all("score" not in line and "level" not in line for line in feedback["lines"])


def test_the_feedback_refuses_a_state_it_has_no_declared_sentence_for():
    with pytest.raises(chain.ChainError):
        chain.formative_feedback({"behaviors": [{"behavior_id": "x", "behavior": "y", "state": "INVENTED"}]})


def test_the_reflection_after_the_encounter_travels_as_its_own_source(run):
    reflection = run["feedback"]["reflection_is_a_separate_source"]
    assert reflection is not None and reflection["source"] == cb.AFTER_THE_ENCOUNTER
    assert "not conduct during the encounter" in str(reflection["what_it_is_not"])


# == 4 · el tercer eslabón lee las vinculaciones del programa, y coinciden con el léxico ===========================
def test_the_programmes_bindings_and_the_lexicons_are_the_same_list_for_the_reference():
    found = h.bindings_agree()
    assert found["all_agree"] is True and found["disagree"] == [] and found["competencies"] == 11
    # y la muestra provisional, que el léxico NO conoce, llega igualmente al tercer eslabón
    link = chain.behavior_link(cr.internal_medicine(), "SAMPLE-IM1")
    assert link["state"] == chain.PRESENT and link["bound"] == 3
    with pytest.raises(cb.BehaviorBindingError):
        cb.bindings_of("SAMPLE-IM1")


def test_the_chain_is_independent_of_the_specialty_and_no_module_of_it_names_one():
    found = h.specialty_independence()
    assert found["one_call_resolves_every_programme"] is True
    assert sorted(found["specialty_keys"]) == ["emergency_medicine", "hospital_medicine", "internal_medicine"]
    # la misma llamada responde por los tres, cada uno con su especialidad, sin una rama propia
    assert {item["specialty"] for item in found["resolved"].values()} == set(found["specialty_keys"])
    assert found["no_module_of_the_package_names_a_specialty"] is True
    assert found["specialty_literals_in_the_package"] == {}


# == 5 · los dos ejes de nivel, que no son el mismo eje ============================================================
def test_the_training_year_and_the_document_level_are_two_axes_and_neither_is_assigned():
    found = h.level_axes()
    assert found["axes"] == list(chain.LEVEL_AXES)
    reference = found["programs"][cr.EMERGENCY_MEDICINE]
    assert reference["training_year_levels"] == [1, 2, 3]
    assert reference["document_levels"], "el marco verificado sí trae niveles descritos por su documento"
    # y seleccionar por año es acumulativo, como el currículo ya lo define
    assert reference["selects_at_a_level"] == sorted(
        code for code, year in ((item["code"], item.get("training_year"))
                                for item in cr.emergency_medicine()["competencies"]) if year == 1)
    # los dos marcos provisionales no vinculan ninguno de los dos ejes
    for program_id in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE):
        item = found["programs"][program_id]
        assert item["training_year_levels"] == [] and item["document_levels"] == []
        assert item["competencies_with_no_training_year"]
    assert found["only_the_reference_binds_either"] == [cr.EMERGENCY_MEDICINE]


def test_the_only_competencies_that_record_a_document_level_are_the_three_no_resident_reaches():
    """Hallazgo material: el eje del documento existe, y existe donde ningún residente llega."""
    found = h.level_axes()
    reference = found["programs"][cr.EMERGENCY_MEDICINE]
    assert reference["competencies_with_a_document_level"] == sorted(curriculum.LEGACY_ENGINE_CHALLENGES)
    assert len(reference["competencies_without_a_document_level"]) == 8
    assert found["and_the_only_ones_that_record_it_are_the_unreachable_three"] is True
    # y son las mismas tres que no declaran contexto clínico: una coincidencia medida, no supuesta
    assert candidates_module.needs()["with_no_declared_clinical_context"] == \
        reference["competencies_with_a_document_level"]


def test_no_level_of_a_document_is_ever_assigned_to_anybody():
    axes = chain.level_axis(cr.emergency_medicine())
    assert axes[chain.DOCUMENT_LEVEL]["assigned_to_anybody"] is False
    assert "not PGY years" in axes["they_are_not_the_same"]


# == 6 · la lista de verificación humana ===========================================================================
def test_the_worksheet_names_the_four_columns_the_commission_asked_for(sheet):
    assert sheet["columns"] == ["pdf", "version", "page", "competency"]
    assert sheet["candidates"] == 5
    assert sheet["candidates_declarable_today"] == 0 and sheet["fields_a_machine_can_supply"] == 0
    assert sheet["nothing_was_opened"] is True
    for row in sheet["rows"]:
        assert row["state"] == verification_module.AWAITING
        assert row["pdf"]["file"] and row["pdf"]["url"]
        assert row["page"]["page_convention"] is None and row["competency"]["code"] is None
        assert row["signature"] == {"verified_on": None, "verified_by": None}
        assert "page_convention" in row["fields_still_missing"]
        assert row["traps_the_collection_left_open"]


def test_the_required_fields_come_from_the_validator_and_not_from_the_worksheet(sheet):
    assert sheet["required_fields"]["document"] == list(cp.DOCUMENT_FIELDS)
    # y el validador sigue rechazando lo que falta, que es por lo que la lista pide eso y no otra cosa
    with pytest.raises(cp.ProgramError) as error:
        cp.declare_document(organization="x", document="y", version="z", url="u", specialty="s")
    for name in ("verified_on", "verified_by", "page_convention"):
        assert name in str(error.value)


def test_the_worked_example_is_a_source_somebody_verified_and_carries_both_page_answers(sheet):
    example = sheet["worked_example"]
    import competency_mapping
    source = competency_mapping.SOURCES["acgme_em_2021"]
    assert example["version"]["version"] == source["version"]
    assert example["page"]["page_convention"] == source["page_convention"]
    assert example["signature"]["verified_on"] == source["verified_on"]
    # las dos respuestas de «la página»: la del PDF y la impresa, que no son el mismo número
    assert example["page"]["page_under_that_convention"] == 7
    assert "printed worksheet page 1" in example["page"]["locator_as_the_repository_writes_it"]
    assert example["competency"]["element_in_the_documents_own_words"]


def test_the_worksheet_narrows_to_one_specialty_and_refuses_one_it_has_no_candidate_for():
    assert verification_module.worksheet(specialty="hospital_medicine")["candidates"] == 1
    assert verification_module.worksheet(specialty="internal_medicine")["candidates"] == 4
    with pytest.raises(verification_module.VerificationWorksheetError):
        verification_module.worksheet(specialty="emergency_medicine")


def test_the_published_checklist_is_the_one_render_all_produces():
    published = (ROOT / h.DOCUMENT).read_text(encoding="utf-8")
    assert published == h.render_all(), "el documento publicado no es el que genera `render_all()`"
    assert h.render_all() == h.render_all(), "el documento tiene que ser determinista"


# == 7 · los candidatos ============================================================================================
def test_the_catalogue_holds_the_three_kinds_and_the_previous_cycles_candidate_is_untouched():
    found = candidates_module.catalogue()
    assert sorted(item["kind"] for item in found["candidates"]) == sorted(candidates_module.KINDS)
    previous = found["built"][candidates_module.SYNTHETIC_COMPOSITION]
    assert previous["identifier"] == "synthetic_pneumonia_61f_candidate_v1"
    assert previous["digest"]["digest"].startswith("f59977bda44354b8")
    assert found["none_is_registered"] is True and found["none_is_reviewed"] is True


def test_no_candidate_is_anywhere_the_application_can_reach_it():
    found = candidates_module.catalogue()
    for item in found["built"].values():
        registration = item["registration"]
        assert registration["registered_anywhere"] is False
        assert registration["in_clinical_cases_families"] is False
        assert registration["in_review_candidates"] is False
        assert registration["in_the_assessment_bank"] is False
        # la puerta por la que la aplicación resuelve un identificador LEVANTA para éste
        assert registration["variant_by_id_refuses_it"] is True
        with pytest.raises(KeyError):
            clinical_cases.variant_by_id(item["identifier"])
    # y el control en la otra dirección: un caso del banco sí se resuelve
    assert clinical_cases.variant_by_id("gi_bleed_57m")["id"] == "gi_bleed_57m"


def test_every_candidate_says_of_itself_what_it_is_and_carries_what_needs_reviewing():
    found = candidates_module.catalogue()
    for item in found["built"].values():
        assert item["state"] == candidates_module.SYNTHETIC_CANDIDATE
        assert item["usable_with_residents"] is False and item["clinically_validated"] is False
        assert item["approval"] == cs.NOT_APPROVED
        assert item["requires_review"], "un candidato sin nada que revisar no es un candidato"
        assert all(part["item"] in candidates_module.REVIEW_ITEMS for part in item["requires_review"])
        # el diagnóstico no está en lo que un residente leería
        text = " ".join([item["case"]["presentation"], json.dumps(item["case"]["history"], ensure_ascii=False),
                         json.dumps(item["case"]["examination"], ensure_ascii=False)]).lower()
        assert item["case"]["faculty"]["diagnosis"].lower() not in text


def test_the_clinical_variant_keeps_every_sentence_of_its_source_and_changes_only_the_arrival(built):
    assert built["the_variants_presentation_is_identical_to_its_source"] is True
    variant = built["candidates"][candidates_module.CLINICAL_VARIANT]
    assert variant["narrative"]["cases_it_reuses"] == ["gi_bleed_72f"]
    assert variant["coherence_problems"] == 0
    source = clinical_cases.variant_by_id("gi_bleed_72f")
    changed = {name for name in ("sbp", "dbp", "hr", "crt")
               if source["observable"][name] != candidates_module.CLINICAL_VARIANT_CONFIGURATION["arrival"][name]}
    assert changed == {"sbp", "dbp", "hr", "crt"}


def test_the_comorbidity_gate_refuses_the_source_cases_own_list_and_passes_with_none(built):
    gate = built["comorbidity_gate"]
    assert gate["the_gate_refuses_the_source_cases_own_list"] is True
    assert gate["and_with_an_empty_list_the_same_composition_passes"] is True
    assert "previous peptic ulcer" in gate["it_declares"]
    assert "EVERY_COMORBIDITY_NAMED_IN_THE_NARRATIVE" in str(gate["why"])


def test_the_original_proposal_answers_a_need_this_repository_already_wrote_down(built):
    needs = built["needs"]
    assert needs["with_no_declared_clinical_context"] == sorted(curriculum.LEGACY_ENGINE_CHALLENGES)
    assert needs["and_they_are_the_legacy_engine_challenges"] is True
    assert needs["competencies_a_bank_case_declares_an_opportunity_for"] == []
    proposal = built["candidates"][candidates_module.ORIGINAL_PROPOSAL]
    assert proposal["competency"] in needs["with_no_declared_clinical_context"]
    # compone de los DOS casos de la familia, que la familia de neumonía no permitía
    assert proposal["narrative"]["cases_it_reuses"] == ["gi_bleed_57m", "gi_bleed_72f"]
    # y la propuesta dice que un caso no cierra la necesidad por sí solo
    item = candidates_module.build(candidates_module.ORIGINAL_PROPOSAL)
    assert any("faculty decision" in str(part.get("for_this_candidate") or "")
               for part in item["requires_review"])


def test_neither_new_candidate_is_resolved_by_one_predetermined_sequence(built):
    for item in built["candidates"].values():
        found = item["plurality"]
        assert found["and_they_give_the_same_orders_in_a_different_order"] is True
        assert found["every_turn_executed"] is True
        # los dos razonables llegan cerca y el incompleto se separa MÁS que ellos entre sí
        close = found["they_reach_a_comparable_state"]["distance"]
        apart = found["the_incomplete_management_separates"]["C"]
        assert apart["sbp"] > close["sbp"] and apart["crt"] > close["crt"]
        assert found["state"].startswith("RUN_ON_THIS_CANDIDATE_AND_NOT_REVIEWED")


def test_a_candidate_cannot_be_derived_from_a_framework_without_the_development_decision():
    for program in (cr.internal_medicine(), cr.hospital_medicine()):
        with pytest.raises(Exception) as error:
            candidates_module.build(candidates_module.CLINICAL_VARIANT, program=program)
        assert program["program_id"] in str(error.value)
    with pytest.raises(candidates_module.CandidateError):
        candidates_module.build("SOMETHING_ELSE")


# == 8 · la superficie docente =====================================================================================
def test_the_gate_is_off_by_default_and_an_absent_flag_evaluates_nothing():
    found = h.gate_matrix()
    assert found["an_absent_flag_evaluates_nothing"] is True
    assert found["rows"]["not_requested"] == {"requested": False, "enabled": False,
                                              "access": "NOT_REQUESTED", "problems": []}


def test_only_the_complete_configuration_opens_the_page_and_every_other_one_fails_closed():
    found = h.gate_matrix()
    assert found["only_the_complete_configuration_is_enabled"] is True
    for name in ("flag_is_not_on", "flag_came_from_secrets", "another_environment", "shared_password",
                 "resident_account", "no_account", "streamlit_cloud"):
        assert found["rows"][name]["enabled"] is False
        assert found["rows"][name]["problems"], f"{name} tiene que decir por qué"


def test_a_resident_is_refused_with_one_sentence_and_no_configuration_is_named_to_them():
    found = h.refusal_text("resident")
    assert found["stopped"] is True
    assert found["errors"] == ["CURRICULAR CANDIDATE REVIEW UNAVAILABLE"]
    assert candidate_ui.GENERIC_REFUSAL in found["text"]
    assert found["names_a_condition"] is False
    # y a una cuenta docente con la configuración incompleta sí se le dan las razones
    staff = h.refusal_text("faculty", incomplete=True)
    assert staff["names_a_condition"] is True and staff["stopped"] is True


def test_the_page_says_what_it_is_and_never_shows_a_reading_of_anybodys_encounter():
    found = h.page_text()
    assert found["banner"] is True and found["says_reading_records_nothing"] is True
    assert found["says_it_is_not_authorized_for_residents"] is True
    # nada de lo que dibuja es una lectura de un encuentro: la página no corre ninguno
    assert "trace_digest" not in found["text"] and "RESIDENT_EXPRESSED" not in found["text"]
    assert found["elements"] > 50


def test_the_page_keeps_the_reviewers_notes_in_the_session_and_nowhere_else():
    found = h.page_text()
    assert found["session_state_keys"] == [candidate_ui.NOTES_KEY]
    # el acta sólo se dibuja cuando se pide, y dice de sí misma que no se guarda
    pressed = h.page_text(press=True)
    assert pressed["minute_drawn"] is True
    assert "not stored anywhere" in pressed["text"]
    assert found["minute_drawn"] is False


def test_the_page_draws_each_of_the_three_candidates_and_each_one_is_marked_synthetic():
    for item in candidates_module.catalogue()["candidates"]:
        found = h.page_text(choose=item["identifier"])
        assert item["identifier"] in found["text"]
        assert candidates_module.SYNTHETIC_CANDIDATE in found["text"]


def test_the_page_renders_in_a_REAL_streamlit_without_an_exception():
    """Un Streamlit de mentira no encuentra esto, y por eso hace falta el de verdad.

    Streamlit dibuja una tabla a través de pyarrow, que **rechaza** una columna que mezcle un número con una
    palabra o que lleve una lista. Esta página muestra una llegada cuyos valores son las dos cosas y una fila de la
    lista de verificación cuyos campos que faltan son una lista: dibujada sobre un Streamlit anotador pasaba, y en
    el real levantaba `ArrowInvalid`. Por eso cada celda se convierte a texto antes de entregarla (``ui._cell``), y
    por eso esta prueba existe.
    """
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_string(
        "import streamlit as st\n"
        "import curricular_chain.ui as ui\n"
        "ui.page(st, ui.decide({ui.FLAG: ui.MODE_ON}, accounts=True, role='faculty'))\n",
        default_timeout=300)
    at.run()
    assert not list(at.exception), [str(item.value) for item in at.exception]
    # `TD-509`: los botones se comprueban POR SU RÓTULO y no por su número, que es más fuerte: antes un botón
    # distinto del de la minuta habría pasado igual. Son dos desde que la página corre los tres manejos.
    assert len(at.radio) == 1 and len(at.text_area) >= 6
    assert sorted(str(item.label) for item in at.button) == ['Compose the minute', 'Run the three managements']
    assert list(at.radio[0].options) == [item["identifier"]
                                         for item in candidates_module.catalogue()["candidates"]]
    text = " ".join(str(getattr(item, "value", "")) for kind in
                    ("title", "subheader", "markdown", "caption", "warning", "error")
                    for item in getattr(at, kind))
    assert candidate_ui.BANNER in text
    assert candidates_module.SYNTHETIC_CANDIDATE in text
    # y nada de lo que dibuja es una lectura del encuentro de nadie
    assert "RESIDENT_EXPRESSED" not in text and "trace_digest" not in text


def test_every_cell_of_every_table_is_text_and_the_converter_handles_each_kind():
    assert candidate_ui._cell(94) == "94"
    assert candidate_ui._cell("Cool") == "Cool"
    assert candidate_ui._cell([88, 98]) == "88, 98"
    assert candidate_ui._cell(None) == "—" and candidate_ui._cell(()) == "—"
    assert candidate_ui._cell(True) == "yes" and candidate_ui._cell(False) == "no"


# == 9 · sin modelo, sin red, sin gasto, y sin aprobación ==========================================================
def test_no_module_of_this_line_imports_a_model_a_network_client_or_a_store():
    found = h.deterministic_and_free()
    assert found["free_of_models_and_network"] is True and found["forbidden_imports_found"] == {}
    assert found["model_calls"] == 0 and found["network_calls"] == 0 and found["paid_calls"] == 0
    # ningún módulo del paquete importa un almacén: nada de esta línea persiste nada
    for name, item in found["modules"].items():
        if name.startswith("curricular_chain/"):
            assert not [part for part in item["imports"] if part.endswith("_store")], name


def test_nothing_in_this_line_carries_an_approval(run, built, sheet):
    for found in (run, built, sheet, h.level_axes(), candidates_module.catalogue(), candidates_module.needs()):
        assert found["approval"] == cs.NOT_APPROVED
    report = h.report(run=False)
    assert report["usable_with_residents"] is False
    assert report["clinically_validated"] is False and report["educationally_validated"] is False


# == `TD-509`: la página muestra el curso, no sólo la forma =================================================


def test_los_tres_manejos_corren_sobre_el_caso_del_candidato():
    """Lo que la página corre son los tres manejos declarados, sobre el motor real, y devuelve el curso."""
    import curricular_chain.ui as ui
    catalogue = candidates_module.catalogue()
    candidate = catalogue["built"][catalogue["candidates"][0]["kind"]]
    found = ui._courses(candidate)
    assert found["error"] is None, found["error"]
    assert len(found["runs"]) == 3, [run["trajectory"] for run in found["runs"]]
    for run in found["runs"]:
        assert run["category_proposed"] != "COULD_NOT_RUN", run
        # el curso es una serie de minutos con los observables del encuentro, no un resumen
        assert len(run["course"]) >= 2, run["course"]
        assert run["course"][0]["minute"] == 0
        assert run["course"][-1]["minute"] > 0
        assert all(isinstance(minute.get("sbp"), (int, float)) for minute in run["course"]), run["course"]


def test_el_curso_distingue_los_manejos_y_no_juzga_ninguno():
    """Dos manejos distintos llegan a un estado comparable y el incompleto se separa. Ninguno recibe un juicio."""
    import curricular_chain.ui as ui
    catalogue = candidates_module.catalogue()
    candidate = catalogue["built"][catalogue["candidates"][0]["kind"]]
    runs = {run["trajectory"]: run for run in ui._courses(candidate)["runs"]}
    finales = {name: run["course"][-1] for name, run in runs.items()}
    # Medido, no supuesto: la SpO2 **no** separa --los tres dan oxígeno y los tres llegan a 94--; lo que separa es
    # la perfusión. El manejo incompleto queda con menos presión y con el relleno capilar más largo que los dos
    # razonables, que es exactamente la afirmación que la página hace de este caso.
    assert len({minuto["spo2"] for minuto in finales.values()}) == 1, finales
    razonables = [name for name, run in runs.items() if run["category_proposed"] == "REASONABLE"]
    incompletos = [name for name, run in runs.items() if run["category_proposed"] == "INCOMPLETE"]
    assert len(razonables) == 2 and len(incompletos) == 1, (razonables, incompletos)
    peor = finales[incompletos[0]]
    for name in razonables:
        assert finales[name]["sbp"] > peor["sbp"], (name, finales[name]["sbp"], peor["sbp"])
        assert finales[name]["crt"] < peor["crt"], (name, finales[name]["crt"], peor["crt"])
    assert len({minuto["sbp"] for minuto in finales.values()}) == 3, finales
    # ni puntaje, ni juicio, ni aprobación: sólo la categoría que el manejo PROPONE de sí mismo
    prohibidas = ("score", "grade", "pass", "fail", "correct", "incorrect", "points", "rating")
    for run in runs.values():
        plano = " ".join(str(value).lower() for value in run.values() if isinstance(value, str))
        assert not [word for word in prohibidas if word in plano.split()], (run["trajectory"], plano)


def test_la_pagina_corre_los_manejos_al_pulsar_el_boton_y_no_antes():
    """Correr tres encuentros no puede pasar en cada redibujo: pasa cuando una persona lo pide."""
    from streamlit.testing.v1 import AppTest
    import curricular_chain.ui as ui
    guion = ("import streamlit as st\n"
             "import curricular_chain.ui as ui\n"
             "ui.page(st, ui.decide({ui.FLAG: ui.MODE_ON}, accounts=True, role='faculty'))\n")
    at = AppTest.from_string(guion, default_timeout=900)
    at.run()
    assert not list(at.exception), [str(item.value) for item in at.exception]
    antes = " ".join(str(getattr(item, "value", "")) for item in at.caption)
    assert "Not run yet" in antes, "la página corrió los manejos sin que nadie se lo pidiera"
    assert not at.session_state.get(ui.COURSES_KEY)

    for boton in at.button:
        if str(boton.label) == "Run the three managements":
            boton.click()
            break
    at.run()
    assert not list(at.exception), [str(item.value) for item in at.exception]
    corridas = dict(at.session_state.get(ui.COURSES_KEY) or {})
    assert corridas, "el botón no corrió nada"
    unica = next(iter(corridas.values()))
    assert len(unica["runs"]) == 3
    assert len(at.table) >= 1
