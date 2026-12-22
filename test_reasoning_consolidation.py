"""FD-REAS2-01: la demostración de la secuencia consolidada, control por control.

Cada afirmación de `test_reasoning_consolidation_analysis.py` se mide aquí sobre MATERIAL REAL y nunca se afirma sin
su contraprueba. El material es el mismo que midió la capa anterior, y es escaso, así que se dice con su número:

* el encuentro de desarrollo publicado, con el texto que una persona escribió en la página: 2 pasos, **1** tramo;
* los dos encuentros del banco que el motor real juega con decisiones autoradas: 2 pasos cada uno, **1** tramo cada
  uno;
* en total, **3** tramos consecutivos con palabras de alguien, de los cuales **1** está escrito por una persona en
  la página real. Las sondas construidas a propósito se nombran como sondas en el nombre de su prueba y **nunca** se
  presentan como evidencia de que alguien razonara o dejara de hacerlo: miden la capa de lectura.

Las tres reglas duras del encargo tienen cada una su control en las dos direcciones:

* una declaración prospectiva no es una comparación retrospectiva — `conflate_the_comparison` pone la frase de
  comparación REAL del material dentro de la casilla de la entrada que decidió y la compuerta la rechaza igual;
* una reflexión escrita después del encuentro no es conducta dentro de él — `conflate_the_reflection` la ofrece como
  tal y la segunda compuerta la rechaza por lo que es, no por casualidad;
* la ausencia de información registrada no es ausencia de razonamiento — cada eslabón que falta lleva una de las
  cuatro clases de limitación, y el paso sin bloque de razonamiento cae en `INSUFFICIENT_INFORMATION`.

Sin IA, sin reloj y sin azar: la lectura es una función pura del registro y su digesto se repite.
"""
from __future__ import annotations

import ast
import json
import pathlib
import re as _re
from copy import deepcopy

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_registry as cr
import test_competency_e2e_chain as e2e
import test_reasoning_adaptation_analysis as mra
import test_reasoning_consolidation_analysis as mrc
import test_reasoning_evidence as mre

ROOT = pathlib.Path(__file__).resolve().parent
MODULES = ("test_reasoning_consolidation_analysis", "test_reasoning_consolidation")

#: El encuentro REAL publicado: el único material con texto que una persona escribió en la página.
PAGE_EVENTS = json.loads(mra.PAGE_ENCOUNTER.read_text(encoding="utf-8"))["events"]

#: La revisión posterior de un intento, con una respuesta a la pregunta que mira atrás, una a la que mira adelante
#: y una a la que pide las dos cosas. Es una sonda de INTENTO: las preguntas son las de la aplicación y el texto de
#: abajo no es de ningún residente.
REVIEW_PROBE: dict = {"payload": {"session": {"precomparison_decision_review": {
    "decision-2": {"working_model_update": "the refill stayed long after the pressure rose",
                   "alternative_action": "I would call gastroenterology sooner"},
    "decisions-1-2": {"priority_trigger": "a refill that does not shorten"}}}}}

PLAYED: dict = {}
TRACES: dict = {}
READINGS: dict = {}

#: Los dos tramos que nombran los hallazgos, nombrados una vez. El del edema es el único del material real donde una
#: comparación está ESCRITA en una casilla que la regla estructural no cuenta; el de la hemorragia, el único donde
#: la regla estructural sí cuenta una pieza del lado posterior.
EDEMA = "E2E-R1-04-PULMONARY-EDEMA"
GI = "E2E-R2-01-GI-BLEED"
IDS = ["PAGE"] + [chain_set.id for chain_set in e2e.SETS]


@pytest.fixture(scope="module", autouse=True)
def material():
    TRACES["PAGE"] = ct.read(PAGE_EVENTS)
    for chain_set in e2e.SETS:
        PLAYED[chain_set.id] = e2e.play(chain_set.case_id, chain_set.turns)
        TRACES[chain_set.id] = e2e.trace_of(PLAYED[chain_set.id], chain_set)
    for name, trace in TRACES.items():
        READINGS[name] = mrc.read(trace, record=REVIEW_PROBE)
    return TRACES


def _stretch(set_id: str, index: int = 0) -> dict:
    return READINGS[set_id]["sequence_by_pair"][index]


def _comparison(set_id: str, index: int = 0) -> dict:
    return _stretch(set_id, index)["links"]["INTERPRETATION"]["the_written_comparison"]


def _corpus() -> dict:
    """Las frases del material REAL, separadas por el momento en que se escribieron. Para medir frase por frase."""
    found = {"written_in_the_entry_that_decided": [], "written_in_a_later_entry": []}
    for trace in TRACES.values():
        for step in trace["steps"]:
            where = ("written_in_the_entry_that_decided" if step["n"] == 1 else "written_in_a_later_entry")
            for slot in mre.SLOT_PATH:
                said = mre._said(step, slot)
                if said:
                    found[where] += mrc.sentences(said["quoted"])
    return found


# == las declaraciones =============================================================================================
def test_a1_the_seven_links_are_the_declared_dimensions_and_each_one_says_which_reading_answers_it():
    found = mrc.sequence()
    assert [item["id"] for item in found] == [item["id"] for item in mre.DIMENSIONS]
    assert [item["es"] for item in found] == ["hipótesis fisiopatológica", "decisión", "expectativa",
                                             "respuesta fisiológica", "reevaluación", "interpretación",
                                             "nueva decisión"]
    for item in found:
        assert item["answered_by"] and item["what_that_reading_says"]
        assert item["moment_means"] == mre.MOMENTS[item["moment"]]
        assert item["approval"] == mrc.PROPOSED
    assert set(mrc.ANSWERED_BY) == {item["id"] for item in mre.DIMENSIONS}
    assert mrc.score_problems(found) == []


def test_a2_the_cells_are_declared_with_their_meaning_and_nothing_is_a_grade():
    assert set(mrc.COMPARISON_STATE_MEANING) == set(mrc.COMPARISON_STATES)
    assert set(mrc.ADAPTATION_CELL_MEANING) == set(mrc.ADAPTATION_CELLS) and len(mrc.ADAPTATION_CELLS) == 7
    for text in list(mrc.COMPARISON_STATE_MEANING.values()) + list(mrc.ADAPTATION_CELL_MEANING.values()):
        assert mrc.score_problems(text) == []
    assert "no siete grados" in mrc.ADAPTATION_IS_NOT_A_LADDER
    assert set(mrc.LINK_TITLES) == {item["id"] for item in mre.DIMENSIONS}


def test_a3_the_reading_adds_no_question_to_the_encounter():
    """«No añadas cuestionarios redundantes ni construyas un sistema educativo paralelo.»"""
    text = (ROOT / "test_reasoning_consolidation_analysis.py").read_text(encoding="utf-8")
    for question in {item["question"] for item in mra.review_fields()["fields"]}:
        assert question not in text, "la pregunta se lee de la aplicación, no se copia aquí"
    assert "¿" not in text, "ninguna pregunta propia, ni en una frase de la retroalimentación"
    assert [item["field"] for item in mra.review_fields()["fields"]] == [
        "working_model_update", "priority_trigger", "alternative_action", "expected_response_reassessment"]


# == la secuencia, consolidada =====================================================================================
def test_b1_every_stretch_carries_the_seven_links_in_order_and_each_one_reads_the_record():
    for set_id in IDS:
        reading = READINGS[set_id]
        assert reading["consecutive_pairs"] == 1, "el material real da un tramo por encuentro"
        for stretch in reading["sequence_by_pair"]:
            assert list(stretch["links"]) == [item["id"] for item in mre.DIMENSIONS]
            assert stretch["from_step"] + 1 == stretch["to_step"]
            assert stretch["minutes"]["decided_at"] < stretch["minutes"]["saw_the_result_at"]
            assert stretch["caveat"] == mra.PAIR_CAVEAT


def test_b2_the_four_links_with_a_state_use_the_repositorys_four_states_and_never_another_word():
    for set_id in IDS:
        for stretch in READINGS[set_id]["sequence_by_pair"]:
            for name in ("EXPECTATION", "REASSESSMENT", "INTERPRETATION"):
                found = stretch["links"][name]
                assert found["state"] in cb.STATES
                assert found["meaning"] == cb.STATE_MEANING[found["state"]]
            # la hipótesis y la decisión son FORMAS del registro y no estados de desempeño: no llevan estado
            assert "state" not in stretch["links"]["HYPOTHESIS"]
            assert stretch["links"]["HYPOTHESIS"]["shape"] in mre.SHAPES


def test_b3_the_consolidated_reading_does_not_restate_either_layer_it_joins_them():
    """Los dos lados y la celda del par son los de `mra`; los tres del ciclo son los de `mre`. No se recalculan."""
    for set_id in IDS:
        trace = TRACES[set_id]
        pair = mra.read(trace)["pairs"][0]
        cycle = mre.read(trace)["cycles"][0]
        stretch = _stretch(set_id)
        assert stretch["links"]["INTERPRETATION"]["cell"] == pair["cell"]
        assert stretch["links"]["INTERPRETATION"]["retrospective_evidence"] == pair["retrospective_evidence"]
        assert stretch["links"]["EXPECTATION"]["state"] == cycle["expectation_before_the_result"]["state"]
        assert stretch["links"]["REASSESSMENT"]["state"] == cycle["reassessment_plan"]["state"]
        assert stretch["links"]["RESPONSE"]["changes"] == cycle["the_response"]["changes"]
        assert READINGS[set_id]["the_structural_adaptation_by_cell"] == mra.read(trace)["adaptation_by_cell"]


# == TD-280 · la reflexión posterior, ligada a su decisión =========================================================
def test_c1_each_answer_is_linked_to_the_decision_its_identifier_names_with_that_decisions_minute():
    for set_id in IDS:
        found = READINGS[set_id]["the_reflection_after_the_encounter"]
        assert found["source"] == cb.AFTER_THE_ENCOUNTER and found["present"] is True
        by_field = {row["field"]: row for row in found["answers"]}
        assert set(by_field) == {"working_model_update", "alternative_action", "priority_trigger"}
        where = by_field["working_model_update"]["where_in_the_record"]
        assert by_field["working_model_update"]["about_decision"] == 2
        assert where["step"] == 2
        assert where["decided_at_minute"] == _stretch(set_id)["minutes"]["saw_the_result_at"]
        assert by_field["working_model_update"]["link"] == mrc.LINKED
        # el identificador longitudinal liga un RANGO, y se dice que es un rango
        assert by_field["priority_trigger"]["about_decision"] == [1, 2]
        assert by_field["priority_trigger"]["link"] == mrc.LINKED_RANGE
        assert [item["step"] for item in by_field["priority_trigger"]["where_in_the_record"]["range"]] == [1, 2]
        # y nada de esto es conducta del encuentro
        for row in found["answers"]:
            assert row["counts_as_conduct_in_the_encounter"] is False
            assert row["counts_as_retrospective_evidence_of_a_pair"] is False
        assert "no el minuto en que escribió estas palabras" in found["caveat"]


def test_c2_the_identifier_counts_executed_decisions_and_a_probe_shows_it_is_not_the_step_number():
    """Sonda: el mismo encuentro con su primer turno no ejecutado. `decision-1` deja de ser el paso 1."""
    events = deepcopy(PAGE_EVENTS)
    events[0]["execution_status"] = "clarification_requested"
    trace = ct.read(events)
    reading = mrc.read(trace, record={"payload": {"session": {"precomparison_decision_review": {
        "decision-1": {"working_model_update": "the pressure rose and the refill did not"}}}}})
    found = reading["the_reflection_after_the_encounter"]
    assert found["the_executed_decisions_of_this_record"] == [2]
    row = found["answers"][0]
    assert row["about_decision"] == 1 and row["where_in_the_record"]["step"] == 2
    assert row["where_in_the_record"]["in_this_record_the_executed_number_and_the_step_number_coincide"] is False
    assert "execution_status" in row["how_the_identifier_was_resolved"]
    # y en el material real sí coinciden, que es por lo que suponerlo habría pasado inadvertido
    for set_id in IDS:
        for other in READINGS[set_id]["the_reflection_after_the_encounter"]["answers"]:
            where = other["where_in_the_record"] or {}
            if where.get("step"):
                assert where["in_this_record_the_executed_number_and_the_step_number_coincide"] is True


@pytest.mark.parametrize("review_id, state", [
    ("decision-9", mrc.NO_SUCH_DECISION),
    ("whatever", mrc.SHAPE_NOT_DECLARED),
    ("decisions-1-9", mrc.LINKED_RANGE),
])
def test_c3_an_identifier_that_does_not_resolve_is_not_guessed(review_id, state):
    """Sonda de intento: tres identificadores, tres respuestas distintas y ninguna adivinada."""
    reading = mrc.read(TRACES["PAGE"], record={"payload": {"session": {"precomparison_decision_review": {
        review_id: {"working_model_update": "the refill stayed long"}}}}})
    row = reading["the_reflection_after_the_encounter"]["answers"][0]
    assert row["link"] == state
    if state in (mrc.NO_SUCH_DECISION, mrc.SHAPE_NOT_DECLARED):
        assert row["where_in_the_record"] is None
        assert row["limitation"]["class"] == mre.CAPTURE
        assert "sería adivinar" in row["limitation"]["why"]


def test_c4_the_reflection_is_never_on_either_side_of_a_stretch_and_the_guard_catches_the_conflation():
    for set_id in IDS:
        assert mrc.the_reflection_is_never_in_a_pair(READINGS[set_id]) == []
        found = mrc.conflate_the_reflection(TRACES[set_id], REVIEW_PROBE)
        assert found["the_guard_refused"] is True and found["reason"] == mrc.AFTER_THE_ENCOUNTER
        assert "mira de qué fuente es" in found["why_the_words_do_not_matter"]


def test_c5_the_prompt_the_application_composes_is_never_the_residents_words():
    """La frase que compone la aplicación («You expected X. Instead, Y») lleva las dos mitades y no es suya."""
    for piece in ({"provenance": ct.MODEL_DERIVED, "quoted": "You expected a higher pressure. Instead, I observed"},
                  {"provenance": ct.AUTHORED, "quoted": "what I expected is what I observed"}):
        with pytest.raises(mra.AdaptationError):
            mra.as_the_residents_words(piece)
    # y la misma frase, de ella, nombraría los dos lados: lo que la deja fuera es de quién es, no lo que dice
    assert mrc.comparison_in_a_sentence("what I expected is what I observed")["state"] == mrc.NAMES_BOTH


def test_c6_an_answer_the_attempt_stored_without_naming_a_question_is_not_guessed():
    """El defecto que esta línea halló en la capa anterior, y su reparación.

    El almacén no siempre guarda las respuestas por campo: un intento del propio repositorio las lleva como una
    sola cadena bajo el identificador. La lectura anterior hacía `dict(...)` de esa cadena y reventaba. Ahora la
    conserva citada y SIN pregunta, que es lo único que el registro sostiene.
    """
    record = {"payload": {"session": {"precomparison_decision_review": {
        "q1": "The response explained the volume loss and left the source unresolved."}}}}
    reading = mrc.read(TRACES["PAGE"], record=record)
    row = reading["the_reflection_after_the_encounter"]["answers"][0]
    assert row["field"] is None and row["the_attempt_did_not_name_the_question"] is True
    assert row["quoted"].startswith("The response explained")
    assert row["the_question_asks_about"] == mra.ASKS_UNCLASSIFIED
    assert row["reads_what_happened"] is False and row["the_gate_refused"] == mrc.QUESTION_NOT_DECLARED
    assert row["limitation"]["class"] == mre.CAPTURE and "sería adivinarlo" in row["limitation"]["why"]
    # y la lectura del propio repositorio cuenta esa respuesta aparte, sin atribuirle una pregunta
    said = cb.reflection_of(record)
    assert said["answers"] == 1 and said["answers_by_question"] == {}
    assert said["answers_the_attempt_stored_without_naming_a_question"] == 1


# == TD-281 · la dirección de cada PREGUNTA, hecha cumplir por el código ===========================================
def test_d1_an_answer_is_admitted_by_the_question_it_answers_and_never_by_the_blocks_flag():
    found = READINGS[GI]["the_reflection_after_the_encounter"]
    assert found["answers_the_gate_admits_as_a_reading_of_what_happened"] == 1
    assert found["refused_by_reason"][mrc.FORWARD_QUESTION] == 1
    assert found["refused_by_reason"][mrc.BOTH_AT_ONCE] == 1
    by_field = {row["field"]: row for row in found["answers"]}
    assert by_field["working_model_update"]["reads_what_happened"] is True
    assert by_field["alternative_action"]["the_gate_refused"] == mrc.FORWARD_QUESTION
    assert by_field["priority_trigger"]["the_gate_refused"] == mrc.BOTH_AT_ONCE
    # la marca del bloque sigue diciendo que todo él es retrospectivo, y no es lo que decide
    assert all(item["declared_in_the_attempt"] for item in mra.review_fields()["the_block_flags"].values())
    assert mra.review_fields()["questions_by_tense"][mra.ASKS_ABOUT_WHAT_HAPPENED] == 1


def test_d2_the_repositorys_own_reading_now_says_which_question_each_answer_answers():
    """`TD-281`: `reflection_of` contaba respuestas sin distinguir a qué pregunta contestan. Ya las distingue."""
    said = cb.reflection_of(REVIEW_PROBE)
    assert said["answers"] == 2, "sigue contando los PROMPTS que llevan algo, que es lo que siempre contó"
    assert said["answers_by_question"] == {"alternative_action": 1, "priority_trigger": 1,
                                           "working_model_update": 1}
    assert "not of each question" in said["the_block_flag_is_not_the_evidence"]
    # el campo es el único vínculo que el intento guarda: esta capa no clasifica lo que el residente escribió
    assert "working_model_update" in said["answers_by_question"]
    for set_id in IDS:
        found = READINGS[set_id]["the_reflection_after_the_encounter"]
        assert found["the_repositorys_own_reading"]["answers_by_question"] == said["answers_by_question"]
        assert found["answers_by_question"]["expected_response_reassessment"] == 0


@pytest.mark.parametrize("answer, reason", [
    ({"provenance": ct.RESIDENT_EXPRESSED, "source": cb.AFTER_THE_ENCOUNTER, "field": "alternative_action",
      "the_question_asks_about": mra.ASKS_ABOUT_WHAT_COMES_NEXT}, mrc.FORWARD_QUESTION),
    ({"provenance": ct.RESIDENT_EXPRESSED, "source": cb.AFTER_THE_ENCOUNTER, "field": "priority_trigger",
      "the_question_asks_about": mra.ASKS_BOTH}, mrc.BOTH_AT_ONCE),
    ({"provenance": ct.RESIDENT_EXPRESSED, "source": cb.AFTER_THE_ENCOUNTER, "field": "x",
      "the_question_asks_about": mra.ASKS_UNCLASSIFIED}, mrc.QUESTION_NOT_DECLARED),
    ({"provenance": ct.MODEL_DERIVED, "source": cb.AFTER_THE_ENCOUNTER, "field": "working_model_update",
      "the_question_asks_about": mra.ASKS_ABOUT_WHAT_HAPPENED}, mra.NOT_THE_RESIDENT),
    ({"provenance": ct.RESIDENT_EXPRESSED, "source": cb.DURING_THE_ENCOUNTER, "field": "working_model_update",
      "the_question_asks_about": mra.ASKS_ABOUT_WHAT_HAPPENED}, mra.NOT_THE_RESIDENT),
])
def test_d3_a_probe_answer_is_refused_for_the_reason_it_was_built_to_trigger(answer, reason):
    """Una sonda por razón. No es evidencia de nada de nadie: comprueba que cada negativa es la suya."""
    with pytest.raises(mrc.ConsolidationError) as caught:
        mrc.as_a_reading_of_what_happened(answer)
    assert str(caught.value).startswith(reason)


def test_d4_the_gate_of_the_pair_is_not_relaxed_by_this_layer():
    """Las siete razones de la capa anterior siguen siendo las suyas, y la nueva se añade ANTES, no en su lugar."""
    assert mra.GATE_REASONS == (mra.SAME_SIDE, mra.SAME_STEP, mra.TOO_EARLY, mra.NOT_NEW, mra.NOT_PLACEABLE,
                                mra.NOT_THE_RESIDENT, mra.FORWARD_SLOT)
    for piece, reason in (
            ({"side": mra.PROSPECTIVE, "step": 2, "minute": 15, "slot": "problem_representation",
              "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True}, mra.SAME_SIDE),
            ({"side": mra.RETROSPECTIVE, "step": 2, "minute": 15, "slot": "problem_representation",
              "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": False}, mra.NOT_NEW),
            ({"side": mra.RETROSPECTIVE, "step": 2, "minute": 15, "slot": "problem_representation",
              "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True,
              "source": cb.AFTER_THE_ENCOUNTER}, mrc.AFTER_THE_ENCOUNTER)):
        with pytest.raises(mrc.ConsolidationError) as caught:
            mrc.as_retrospective_conduct(piece, anchor_step=1, response_minute=15)
        assert str(caught.value).startswith(reason)


# == TD-282 · la comparación escrita, medida frase por frase =======================================================
def test_e1_the_one_written_comparison_of_the_real_material_is_counted_with_its_sentence_and_its_slot():
    """El edema: «What I expected is what I observed…», escrito DENTRO de la casilla de la expectativa nueva."""
    found = _comparison(EDEMA)
    assert found["state"] == mrc.NAMES_BOTH
    counted = found["counted_in_a_slot_the_structural_rule_does_not_count"]
    assert len(counted) == 1
    assert counted[0]["slot"] == "expected_effect" and counted[0]["slot_direction"] == "FORWARD"
    assert counted[0]["the_difference_it_states"] == [mrc.SAYS_IT_MATCHED]
    piece = found["the_comparisons_this_reading_counts"][0]
    sentence = piece["the_sentences_that_name_both_sides"][0]
    assert sentence["names_their_own_earlier_statement"] and sentence["names_what_the_encounter_showed"]
    assert "What I expected is what I observed" in sentence["sentence"]
    # la regla estructural NO cambia: el tramo sigue siendo «sólo expectativa antes»
    assert found["the_structural_reading_is_unchanged"]["its_cell"] == mra.ONLY_BEFORE
    assert found["the_structural_reading_is_unchanged"]["its_admitted_pieces"] == 0
    assert "ninguna corrige a la otra" in found["the_structural_reading_is_unchanged"]["why"]
    assert READINGS[EDEMA]["comparisons_counted_in_a_slot_the_structural_rule_does_not_count"] == 1


def test_e2_naming_what_was_shown_is_not_a_comparison_and_the_record_says_which_of_the_two_it_is():
    """La hemorragia: «…which is what the response just told me» nombra la respuesta y no la expectativa."""
    found = _comparison(GI)
    assert found["state"] == mrc.NAMES_WHAT_WAS_SEEN
    assert found["the_comparisons_this_reading_counts"] == []
    seen = found["words_that_only_name_what_the_encounter_showed"]
    assert [item["names_what_the_encounter_showed"] for item in seen] == [["told me"]]
    assert "told me" in seen[0]["sentence"]
    assert found["limitation"]["class"] == mre.LANGUAGE
    # y el encuentro publicado no lleva ninguna de las dos
    assert _comparison("PAGE")["state"] == mrc.NAMES_NEITHER
    assert _comparison("PAGE")["limitation"]["class"] in tuple(mre.LIMITATION_CLASSES)
    assert READINGS["PAGE"]["comparisons_by_state"][mrc.NAMES_BOTH] == 0


def test_e3_the_same_sentence_in_the_entry_that_decided_is_refused_however_it_reads():
    """EL control positivo de `TD-282`: la frase real, movida al paso que decidió, y la compuerta igual de dura."""
    sentence = _comparison(EDEMA)["counted_in_a_slot_the_structural_rule_does_not_count"][0]["quoted"]
    pair = mra.read(TRACES[EDEMA])["pairs"][0]
    found = mrc.conflate_the_comparison(TRACES[EDEMA], pair, sentence=sentence)
    assert found["the_guard_refused"] is True and found["reason"] == mra.SAME_SIDE
    assert found["the_sentence_does_name_both_sides"] is True
    assert "el léxico corre DESPUÉS de la compuerta" in found["why_the_words_do_not_matter"]
    # y una pieza ARRASTRADA con la misma frase dentro tampoco llega al léxico
    carried = {"step": 2, "minute": 10, "side": mra.RETROSPECTIVE, "slot": "problem_representation",
               "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": False, "quoted": sentence}
    with pytest.raises(mrc.ConsolidationError) as caught:
        mrc.as_a_written_comparison(carried, anchor_step=1, response_minute=10)
    assert str(caught.value).startswith(mra.NOT_NEW)


def test_e4_the_lexicon_is_measured_phrase_by_phrase_over_the_real_material():
    """Cada frase, sola, contra las frases del material real: ninguna se dispara sobre una declaración prospectiva."""
    measured = mrc.phrase_by_phrase(_corpus())
    assert measured["phrases_in_both_sides"] == [], "una frase ambigua entre los dos lados rompería la lectura"
    assert [item["phrase"] for item in measured["phrases_a_difference_table_shares_with_a_side"]] == [
        "as i expected", "como esperaba"]
    firing_before = [row for row in measured["phrases"]
                     if row["matches"]["written_in_the_entry_that_decided"]]
    assert firing_before == [], "ninguna frase del léxico coincide con nada escrito al decidir"
    exercised = [(row["table"], row["phrase"]) for row in measured["phrases"] if row["exercised_by_this_material"]]
    assert exercised == [
        ("THEIR_OWN_EARLIER_STATEMENT", "what i expected"), ("THEIR_OWN_EARLIER_STATEMENT", "i expected"),
        ("THEIR_OWN_EARLIER_STATEMENT", "i said i would"), ("WHAT_THE_ENCOUNTER_SHOWED", "what i observed"),
        ("WHAT_THE_ENCOUNTER_SHOWED", "i observed"), ("WHAT_THE_ENCOUNTER_SHOWED", "told me"),
        ("SAYS_IT_MATCHED_PHRASES", "is what i observed")]
    assert measured["phrases_declared"] == 52 and measured["phrases_this_material_exercises"] == 7
    assert "propiedad del MATERIAL" in measured["what_an_unexercised_phrase_means"]


@pytest.mark.parametrize("sentence, state", [
    ("I expect the oxygen saturation to rise and the respiratory rate to fall", mrc.NAMES_NEITHER),
    ("The saturation rose and the respiratory rate fell", mrc.NAMES_NEITHER),
    ("What I expected is what I observed", mrc.NAMES_BOTH),
    ("I observed a shorter refill", mrc.NAMES_WHAT_WAS_SEEN),
    ("This is not what I expected", mrc.NAMES_THE_STATEMENT),
    ("I saw a pressure that did not move, and it is not what I expected", mrc.NAMES_BOTH),
])
def test_e5_a_probe_sentence_is_classified_by_the_declared_phrases_and_nothing_else(sentence, state):
    """Sondas de frase, una por celda. Miden el léxico; no son palabras de ningún residente."""
    found = mrc.comparison_in_a_sentence(sentence)
    assert found["state"] == state
    if state == mrc.NAMES_BOTH:
        assert found["the_difference_the_sentence_states"]["state"] in mrc.DIFFERENCE_STATES
    else:
        assert "the_difference_the_sentence_states" not in found


def test_e6_the_difference_is_of_the_sentence_and_the_reading_declares_what_it_leaves_out():
    matched = mrc.comparison_in_a_sentence("What I expected is what I observed: the saturation rose")
    differed = mrc.comparison_in_a_sentence("I observed a pressure that is not what I expected")
    neither = mrc.comparison_in_a_sentence("I observed the response and what I expected, side by side")
    assert matched["the_difference_the_sentence_states"]["state"] == mrc.SAYS_IT_MATCHED
    assert differed["the_difference_the_sentence_states"]["state"] == mrc.SAYS_IT_DIFFERED
    assert neither["the_difference_the_sentence_states"]["state"] == mrc.SAYS_NEITHER
    for found in (matched, differed, neither):
        assert "clasifica la FRASE y nunca el hecho" in found["the_difference_the_sentence_states"][
            "what_it_classifies"]
    assert len(mrc.WHAT_IT_LEAVES_OUT) == 9
    for text in mrc.WHAT_IT_LEAVES_OUT:
        assert mrc.score_problems(text) == []
    assert _comparison(EDEMA)["what_it_leaves_out"] == list(mrc.WHAT_IT_LEAVES_OUT)


def test_e7_a_sentence_is_cut_by_its_terminator_and_never_by_a_colon():
    """El corte es lo que decide si los dos lados están en la MISMA frase, así que se mide."""
    assert mrc.sentences("What I expected is what I observed: the saturation rose") == [
        "What I expected is what I observed: the saturation rose"]
    assert mrc.sentences("I observed a rise. What I expected was a fall.") == [
        "I observed a rise.", "What I expected was a fall."]
    # y por eso la frase real del material cuenta como una sola
    sentence = _comparison(EDEMA)["counted_in_a_slot_the_structural_rule_does_not_count"][0]["quoted"]
    assert len(mrc.sentences(sentence)) == 1


# == la adaptación =================================================================================================
def test_f1_a_change_of_decision_is_crossed_with_what_his_later_words_say_about_the_difference():
    """Tres tramos, tres celdas distintas, y la mitad estructural intacta al lado de la del lenguaje."""
    cells = {set_id: _stretch(set_id)["links"]["NEW_DECISION"] for set_id in IDS}
    assert cells[EDEMA]["cell"] == mrc.CHANGED_SAYING_IT_MATCHED
    assert cells[GI]["cell"] == mrc.CHANGED_NAMING_THE_RESPONSE
    assert cells["PAGE"]["cell"] == mrc.CHANGED_SAYING_NOTHING
    for set_id in IDS:
        found = cells[set_id]
        assert found["the_structural_reading"]["orders"]["the_decision_changed"] is True
        assert found["the_structural_reading"]["cell"] == mra.read(TRACES[set_id])["adaptation"][0]["cell"]
        assert "no se suman" in found["the_two_readings_are_independent"]
    # la estructural y la del lenguaje NO coinciden, y por eso las dos viajan: el edema cita por el texto y no
    # por la casilla; la hemorragia, al revés
    assert cells[EDEMA]["the_structural_reading"]["citation"]["cites_an_observed_response"] is False
    assert cells[GI]["the_structural_reading"]["citation"]["cites_an_observed_response"] is True


def test_f2_the_cell_never_says_the_result_was_unexpected_only_what_his_words_say():
    for set_id in IDS:
        found = _stretch(set_id)["links"]["NEW_DECISION"]
        assert "clasifica la FRASE y nunca el hecho" in found["what_his_later_words_say"]["what_it_classifies"]
        assert found["is_not_a_ladder"] == mrc.ADAPTATION_IS_NOT_A_LADDER
        assert mrc.score_problems(found) == []
    assert READINGS[EDEMA]["adaptation_by_cell"][mrc.CHANGED_SAYING_IT_DIFFERED] == 0, \
        "ningún tramo del material real dice que el resultado no fuera el que esperaba"


def test_f3_a_probe_whose_words_say_it_differed_lands_in_its_own_cell():
    """Sonda: el mismo encuentro real con una frase que dice que no fue lo esperado. Mide la celda, no a nadie."""
    turns = (e2e.SETS[0].turns[0],
             e2e.ResidentTurn(text=e2e.SETS[0].turns[1].text,
                              slots={**dict(e2e.SETS[0].turns[1].slots),
                                     "expected_effect": ("I observed a saturation that is not what I expected, so "
                                                         "the next ten minutes need another drug")},
                              how=dict(e2e.SETS[0].turns[1].how)))
    played = e2e.play(e2e.SETS[0].case_id, turns)
    reading = mrc.read(e2e.trace_of(played, e2e.SETS[0]))
    found = reading["sequence_by_pair"][0]["links"]["NEW_DECISION"]
    assert found["cell"] == mrc.CHANGED_SAYING_IT_DIFFERED
    assert found["what_his_later_words_say"]["the_difference_they_state"] == [mrc.SAYS_IT_DIFFERED]
    assert reading["adaptation_by_cell"][mrc.CHANGED_SAYING_IT_DIFFERED] == 1
    # y la mitad estructural sigue sin citar nada: la casilla sigue siendo la de la expectativa nueva
    assert found["the_structural_reading"]["citation"]["cites_an_observed_response"] is False


def test_f4_a_decision_with_no_later_step_is_not_assessable_and_not_a_finding():
    """Sonda: el encuentro publicado sin su segundo turno. Mismo texto, otro material."""
    reading = mrc.read(ct.read(deepcopy(PAGE_EVENTS[:1])))
    assert reading["sequence_by_pair"] == [] and reading["consecutive_pairs"] == 0
    assert reading["adaptation_by_cell"] == {cell: 0 for cell in mrc.ADAPTATION_CELLS}
    assert reading["comparisons_by_state"] == {state: 0 for state in mrc.COMPARISON_STATES}


# == las cuatro clases de limitación ===============================================================================
def test_g1_every_absence_carries_one_of_the_four_classes_with_a_measured_reason():
    seen = set()
    for set_id in IDS:
        for stretch in READINGS[set_id]["sequence_by_pair"]:
            for name in ("EXPECTATION", "REASSESSMENT", "INTERPRETATION"):
                found = stretch["links"][name]
                if found["state"] == cb.OBSERVED:
                    continue
                assert found["limitation"]["class"] in tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,)
                assert found["limitation"]["why"] and found["limitation"]["what_would_close_it"]
                seen.add(found["limitation"]["class"])
            comparison = stretch["links"]["INTERPRETATION"]["the_written_comparison"]
            if comparison["state"] != mrc.NAMES_BOTH:
                assert comparison["limitation"]["class"] in tuple(mre.LIMITATION_CLASSES)
                seen.add(comparison["limitation"]["class"])
    assert seen and seen <= set(tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,))


def test_g2_which_of_the_four_classes_the_real_material_exercises_and_which_it_does_not():
    """Lo que el material real alcanza a mostrar, con su número y sin rellenarlo con sondas."""
    counted = {name: 0 for name in tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,)}
    for set_id in IDS:
        for name, value in READINGS[set_id]["limitations_by_class"].items():
            counted[name] += value
    assert counted[mre.CAPTURE] > 0 and counted[mre.LANGUAGE] > 0
    assert counted[mre.CASE_DESIGN] == 0 and counted[mre.OPPORTUNITY] == 0
    for set_id in IDS:
        for step in TRACES[set_id]["steps"]:
            assert mre._limitation_kinds(step) == []
        for stretch in READINGS[set_id]["sequence_by_pair"]:
            assert stretch["minutes"]["the_clock_advanced"] > 0


def test_g3_the_opportunity_class_is_the_one_a_truncated_probe_shows():
    """Sonda: un paso cuyo reloj no avanza. Es la única forma de ver la cuarta clase en este material."""
    events = deepcopy(PAGE_EVENTS)
    events[0]["elapsed_minutes"] = 0
    events[0]["response_time_min"] = 0
    events[1]["decision_time_min"] = 0
    reading = mrc.read(ct.read(events))
    stretch = reading["sequence_by_pair"][0]
    assert stretch["minutes"]["the_clock_advanced"] == 0
    assert stretch["links"]["NEW_DECISION"]["cell"] == mrc.NO_LATER_DECISION
    comparison = stretch["links"]["INTERPRETATION"]["the_written_comparison"]
    assert comparison["limitation"]["class"] == mre.OPPORTUNITY


def test_g4_a_step_with_no_reasoning_block_is_insufficient_information_and_not_an_absence_of_reasoning():
    """Sonda: el encuentro publicado sin su bloque de razonamiento. Dos ausencias distintas, dos estados distintos."""
    events = deepcopy(PAGE_EVENTS)
    for event in events:
        event.pop("reasoning", None)
    reading = mrc.read(ct.read(events))
    stretch = reading["sequence_by_pair"][0]
    assert stretch["links"]["EXPECTATION"]["state"] == cb.INSUFFICIENT
    assert stretch["links"]["EXPECTATION"]["limitation"]["class"] == mre.CAPTURE
    assert stretch["links"]["INTERPRETATION"]["the_written_comparison"]["limitation"]["class"] == mre.CAPTURE
    silent = deepcopy(PAGE_EVENTS)
    for event in silent:
        event["reasoning"] = {"slot_provenance": {}}
    other = mrc.read(ct.read(silent))["sequence_by_pair"][0]
    assert other["links"]["EXPECTATION"]["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY
    assert other["links"]["EXPECTATION"]["state"] != stretch["links"]["EXPECTATION"]["state"]


# == la retroalimentación formativa, sin un solo puntaje ===========================================================
def test_h1_the_formative_reading_gives_back_the_seven_links_with_his_own_words_and_no_number():
    for set_id in IDS:
        found = mrc.formative_sequence(READINGS[set_id])
        assert found["reading_digest"] == READINGS[set_id]["reading_digest"]
        assert len(found["stretches"]) == 1
        blocks = {block["link"]: block for block in found["stretches"][0]["links"]}
        assert list(blocks) == [item["id"] for item in mre.DIMENSIONS]
        for name, block in blocks.items():
            assert block["title"] == mrc.LINK_TITLES[name]
            if block.get("state"):
                assert block["says"] == mre.SAYS[block["state"]]
        # sin total, sin conteo y sin una sola palabra de juicio
        assert e2e.total_problems(found) == []
        assert mrc.counting_problems(found) == []
        assert mrc.says_problems(found) == []
        assert mrc.score_problems(found) == []


def test_h2_the_only_numbers_of_the_formative_reading_are_minutes_and_places_in_the_record():
    """La guarda no busca la palabra «puntaje»: mira TODO número y exige que su clave esté declarada."""
    found = mrc.formative_sequence(READINGS[GI])
    tampered = deepcopy(found)
    tampered["stretches"][0]["links"][0]["links_observed"] = 3
    assert mrc.counting_problems(tampered) == [{"path": "$.stretches[0].links[0].links_observed",
                                                "key": "links_observed", "value": 3}]
    with pytest.raises(mrc.ConsolidationError):
        mrc.formative_sequence({**READINGS[GI], "sequence_by_pair": [
            {**READINGS[GI]["sequence_by_pair"][0],
             "minutes": {**READINGS[GI]["sequence_by_pair"][0]["minutes"], "observed_links": 7}}]})


def test_h3_the_reflection_travels_in_its_own_block_and_says_it_is_another_moment():
    found = mrc.formative_sequence(READINGS[GI])
    block = found["what_you_wrote_after_the_encounter"]
    assert block["source"] == cb.AFTER_THE_ENCOUNTER
    assert sorted(repr(row["about_decision"]) for row in block["answers"]) == ["2", "2", "[1, 2]"]
    assert any(row["about_decision"] == [1, 2] for row in block["answers"])
    assert "no el minuto en que escribió estas palabras" in block["caveat"]
    # y nunca dentro de un eslabón del encuentro
    quoted = {str(piece["quoted"]) for stretch in found["stretches"] for item in stretch["links"]
              for piece in item["quoted"]}
    assert {str(row["quoted"]) for row in block["answers"]} & quoted == set()


def test_h4_offering_the_reading_fails_closed_while_the_framework_has_no_faculty_decision():
    programme = cr.emergency_medicine()
    assert cr.may_be_read_formatively(programme) is False
    with pytest.raises(mrc.ConsolidationError) as caught:
        mrc.formative_sequence(READINGS[GI], programme=programme, offer=True)
    assert cr.approval_of(programme) in str(caught.value)
    assert mrc.formative_sequence(READINGS[GI])["offered_to_anyone"] is False


def test_h5_the_count_follows_the_material_and_not_the_person():
    """Las mismas palabras, dos materiales: el conteo cambia, así que no mide a la persona."""
    truncated = mrc.read(ct.read(deepcopy(PAGE_EVENTS[:1])))
    found = mrc.the_count_follows_the_material(READINGS["PAGE"], truncated)
    assert found["the_same_words"] is True and found["the_counts_differ"] is True
    assert found["pairs"] == {"first": 1, "second": 0}
    assert "no ordena a dos personas" in found["what_follows"]


def test_h6_every_count_of_the_reading_is_a_whole_number_and_nothing_is_divided():
    for set_id in IDS:
        reading = READINGS[set_id]
        for counted in (reading["comparisons_by_state"], reading["adaptation_by_cell"],
                        reading["limitations_by_class"], reading["pairs_by_cell"]):
            for value in counted.values():
                assert isinstance(value, int) and not isinstance(value, bool)
        assert sum(reading["adaptation_by_cell"].values()) == reading["consecutive_pairs"]
        assert sum(reading["comparisons_by_state"].values()) == reading["consecutive_pairs"]
        assert mrc.score_problems(reading) == []


# == el material real, con su número ===============================================================================
def test_i1_the_material_is_counted_by_source_and_the_scarcity_is_said_with_its_figure():
    found = mra.material()
    assert found["steps_with_text_a_resident_wrote_on_the_page"] == 2
    assert found["consecutive_pairs_with_text_a_resident_wrote_on_the_page"] == 1
    engine = mra.played_material({name: TRACES[name] for name in IDS if name != "PAGE"})
    assert engine["steps"] == 4 and engine["consecutive_pairs"] == 2
    # tres tramos en total, y uno solo escrito por una persona en la página
    assert sum(READINGS[set_id]["consecutive_pairs"] for set_id in IDS) == 3
    assert len(_corpus()["written_in_a_later_entry"]) == 10


def test_i2_no_model_is_called_and_the_common_core_is_not_imported():
    for name in MODULES:
        tree = ast.parse((ROOT / f"{name}.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        assert not [item for item in imported if item.split(".")[0] == "clinical_core"]
        for forbidden in ("anthropic", "openai", "ai_client", "ai_analysis", "ai_interpreter", "llm"):
            assert not [item for item in imported if forbidden in item.lower()]
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_i3_no_module_of_the_application_imports_this_line():
    importers = []
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        if any(_re.search(rf"\b(?:import|from)\s+{name}\b", text) for name in MODULES):
            importers.append(path.name)
    assert importers == []
    import test_tone_pathway_analysis as tp
    modules = tp.application_modules()
    for name in MODULES:
        assert f"{name}.py" not in modules


def test_i4_the_reading_is_a_pure_function_of_the_record_and_never_writes_it():
    for set_id in IDS:
        before = ct.canonical(TRACES[set_id])
        again = mrc.read(deepcopy(TRACES[set_id]), record=deepcopy(REVIEW_PROBE))
        assert again["reading_digest"] == READINGS[set_id]["reading_digest"]
        assert mrc.reproduces(READINGS[set_id], TRACES[set_id], record=REVIEW_PROBE)
        assert mrc.reads_the_same_trace(READINGS[set_id], TRACES[set_id])
        assert ct.canonical(TRACES[set_id]) == before


def test_i5_the_line_claims_nothing_it_did_not_measure():
    for set_id in IDS:
        reading = READINGS[set_id]
        assert reading["approval"] == mrc.PROPOSED
        assert set(reading["limitation_classes"]) == set(mre.LIMITATION_CLASSES)
        assert reading["cells_are_not_grades"] == mrc.ADAPTATION_IS_NOT_A_LADDER
        assert "ninguno mide a nadie" in reading["the_counts_are_of_the_record"]
        for stretch in reading["sequence_by_pair"]:
            assert stretch["approval"] == mrc.PROPOSED
        found = mrc.report(TRACES[set_id], record=REVIEW_PROBE)
        assert found["score_problems"] == [] and found["the_reflection_is_never_in_a_pair"] == []
