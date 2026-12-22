"""FD-ADAPT-01: la demostración de la relación temporal entre pasos, control por control.

Cada afirmación de `test_reasoning_adaptation_analysis.py` se mide aquí sobre MATERIAL REAL y nunca se afirma sin su
contraprueba. El material es, en este orden y sin mezclarse:

* el encuentro de desarrollo publicado, con el texto que una persona escribió en la página (dos pasos, un par);
* los dos encuentros del banco que el motor real juega con decisiones autoradas (dos pasos cada uno, un par);
* los dos conjuntos sellados de caminos guionados, leídos sólo para contar el material (80 y 160 pasos).

Las sondas construidas a propósito —el encuentro truncado, el paso sin bloque de razonamiento y las piezas sueltas de
la compuerta— se nombran como sondas en el nombre de su prueba y **nunca** se presentan como evidencia de que alguien
razonara o dejara de hacerlo: miden la capa de lectura.

Las dos reglas duras del encargo tienen cada una su control en las dos direcciones:

* una declaración prospectiva no es evidencia de una comparación retrospectiva — `conflate` la ofrece, la guarda la
  rechaza, y `conflate_the_same_indicator` la ofrece en el caso peor, el del mismo indicador en los dos lados;
* la ausencia de información registrada no es la ausencia de razonamiento — el mismo par con sólo la expectativa
  queda SIN OBSERVAR, y el paso sin bloque de razonamiento cae en `INSUFFICIENT_INFORMATION`: dos estados
  distintos y ninguno un hallazgo sobre la persona.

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
import reasoning_provenance as rp
import test_competency_e2e_chain as e2e
import test_reasoning_adaptation_analysis as mra
import test_reasoning_evidence as mre

ROOT = pathlib.Path(__file__).resolve().parent
MODULES = ("test_reasoning_adaptation_analysis", "test_reasoning_adaptation")

#: El encuentro REAL publicado: el único material con texto que una persona escribió en la página.
PAGE_EVENTS = json.loads(mra.PAGE_ENCOUNTER.read_text(encoding="utf-8"))["events"]

#: Se juega una vez por conjunto: el motor es lo caro, la lectura no.
PLAYED: dict = {}
TRACES: dict = {}
READINGS: dict = {}


@pytest.fixture(scope="module", autouse=True)
def material():
    TRACES["PAGE"] = ct.read(PAGE_EVENTS)
    for chain_set in e2e.SETS:
        PLAYED[chain_set.id] = e2e.play(chain_set.case_id, chain_set.turns)
        TRACES[chain_set.id] = e2e.trace_of(PLAYED[chain_set.id], chain_set)
    for name, trace in TRACES.items():
        READINGS[name] = mra.read(trace)
    return TRACES


IDS = ["PAGE"] + [chain_set.id for chain_set in e2e.SETS]
#: El par del conjunto de la hemorragia digestiva es el único del material real con los dos lados: se nombra una vez.
GI = "E2E-R2-01-GI-BLEED"


def _pair(set_id: str, index: int = 0) -> dict:
    return READINGS[set_id]["pairs"][index]


# == las declaraciones ==============================================================================================
def test_a1_the_cells_are_declared_with_their_meaning_and_nothing_is_a_grade():
    assert mra.PAIR_CELLS == (mra.BOTH_SIDES, mra.ONLY_BEFORE, mra.ONLY_AFTER, mra.NEITHER)
    assert set(mra.PAIR_CELL_MEANING) == set(mra.PAIR_CELLS)
    assert len(mra.ADAPTATION_CELLS) == 5
    assert set(mra.ADAPTATION_CELL_MEANING) == set(mra.ADAPTATION_CELLS)
    for text in list(mra.PAIR_CELL_MEANING.values()) + list(mra.ADAPTATION_CELL_MEANING.values()):
        assert mra.score_problems(text) == []
    assert "no cuatro grados" in mra.ADAPTATION_IS_NOT_A_LADDER


def test_a2_every_reasoning_slot_has_a_declared_direction_and_an_unknown_one_raises():
    """La dirección de la casilla es lo que sostiene la compuerta, así que cubre las seis y ni una más."""
    assert set(mra.BACKWARD_FACING_SLOTS) | set(mra.NEW_DECISION_SLOTS) | set(mra.FORWARD_FACING_SLOTS) \
        == set(rp.SLOTS)
    assert not (set(mra.BACKWARD_FACING_SLOTS) & set(mra.FORWARD_FACING_SLOTS))
    for name in rp.SLOTS:
        assert mra.slot_direction(name) in mra.SLOT_DIRECTION
    # y la expectativa y la reevaluación miran adelante por la misma razón que el propio repositorio no las arrastra
    assert set(mra.FORWARD_FACING_SLOTS) - set(rp.CARRYABLE) == set(mra.FORWARD_FACING_SLOTS)
    with pytest.raises(mra.AdaptationError):
        mra.slot_direction("what_i_saw")


# == la compuerta, que es la regla dura hecha código ================================================================
def test_b1_a_prospective_statement_offered_as_a_retrospective_comparison_is_refused():
    for set_id in IDS:
        found = mra.conflate(_pair(set_id))
        assert found["the_guard_refused"] is True
        assert found["reason"] == mra.SAME_SIDE
        assert found["what_was_offered"]["side"] == mra.PROSPECTIVE


def test_b2_the_same_indicator_on_both_sides_does_not_soften_the_gate():
    """El caso PEOR: la expectativa y las palabras posteriores hablan del mismo indicador, y aun así se rechaza."""
    pair = _pair(GI)
    shared = pair["about_the_same_indicator"]["the_same_indicator_and_the_encounter_moved_it"]
    assert shared, "este control necesita un indicador compartido y movido"
    found = mra.conflate_the_same_indicator(pair)
    assert found["the_guard_refused"] is True and found["reason"] == mra.SAME_SIDE
    assert found["the_indicator_they_share"] == shared


def test_b3_the_two_sides_of_a_pair_never_share_a_piece():
    for set_id in IDS:
        assert mra.the_two_sides_are_disjoint(READINGS[set_id]["pairs"]) == []


@pytest.mark.parametrize("piece, reason", [
    ({"side": mra.PROSPECTIVE, "step": 2, "minute": 15, "slot": "problem_representation",
      "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True}, mra.SAME_SIDE),
    ({"side": mra.RETROSPECTIVE, "step": 1, "minute": 15, "slot": "problem_representation",
      "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True}, mra.SAME_STEP),
    ({"side": mra.RETROSPECTIVE, "step": 2, "minute": 5, "slot": "problem_representation",
      "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True}, mra.TOO_EARLY),
    ({"side": mra.RETROSPECTIVE, "step": 2, "minute": None, "slot": "problem_representation",
      "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True}, mra.NOT_PLACEABLE),
    ({"side": mra.RETROSPECTIVE, "step": 2, "minute": 15, "slot": "problem_representation",
      "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": False}, mra.NOT_NEW),
    ({"side": mra.RETROSPECTIVE, "step": 2, "minute": 15, "slot": "expected_effect",
      "provenance": ct.RESIDENT_EXPRESSED, "words_are_new_at_this_minute": True}, mra.FORWARD_SLOT),
    ({"side": mra.RETROSPECTIVE, "step": 2, "minute": 15, "slot": "problem_representation",
      "provenance": ct.MODEL_DERIVED, "words_are_new_at_this_minute": True}, mra.NOT_THE_RESIDENT),
])
def test_b4_a_probe_piece_is_refused_for_the_reason_it_was_built_to_trigger(piece, reason):
    """Una sonda por razón. No es evidencia de nada de nadie: comprueba que cada negativa es la suya."""
    with pytest.raises(mra.AdaptationError) as caught:
        mra.as_retrospective(piece, anchor_step=1, response_minute=15)
    assert str(caught.value).startswith(reason)


def test_b5_a_piece_that_passes_the_gate_keeps_its_step_its_minute_and_its_direction():
    pair = _pair(GI)
    assert pair["retrospective_evidence"], "este control necesita una pieza admitida"
    for item in pair["retrospective_evidence"]:
        assert item["step"] == pair["to_step"] and item["step"] != pair["from_step"]
        assert item["minute"] >= pair["response_minute"]
        assert item["slot_direction"] == "BACKWARD"
        assert item["words_are_new_at_this_minute"] is True
        assert item["provenance"] == ct.RESIDENT_EXPRESSED


# == los dos controles positivos que el encargo pide ================================================================
def test_c1_the_expectation_and_the_later_words_of_the_same_indicator_are_counted_separately():
    """Mismo indicador, dos actos: dos piezas, dos pasos, dos minutos, y ninguna cuenta por la otra."""
    pair = _pair(GI)
    assert pair["cell"] == mra.BOTH_SIDES
    cross = pair["about_the_same_indicator"]
    assert cross["state"] == "THE_SAME_INDICATOR_ON_BOTH_SIDES_AND_IT_MOVED"
    assert cross["the_same_indicator_and_the_encounter_moved_it"]
    before = pair["prospective_evidence"]
    after = pair["retrospective_evidence"]
    assert before and after
    assert {item["step"] for item in before} == {pair["from_step"]}
    assert {item["step"] for item in after} == {pair["to_step"]}
    assert {item["minute"] for item in before} != {item["minute"] for item in after}
    # la expectativa no aparece del lado posterior, ni con el mismo indicador encima
    assert {str(item["quoted"]) for item in before} & {str(item["quoted"]) for item in after} == set()
    assert READINGS[GI]["pairs_with_an_expectation_before_and_an_interpretation_after_of_the_same_indicator"] == 1


def test_c2_with_only_an_expectation_the_later_side_is_not_observed_and_never_a_failure():
    """El encuentro REAL publicado: expectativa enunciada y ni una palabra posterior que la compuerta admita."""
    pair = _pair("PAGE")
    assert pair["cell"] == mra.ONLY_BEFORE
    assert pair["expectation_before_the_result"]["written_before_the_result"] is True
    assert pair["retrospective_evidence"] == []
    assert READINGS["PAGE"]["pairs_with_an_expectation_before_and_an_interpretation_after_of_the_same_indicator"] == 0
    # el estado es uno de los cuatro del repositorio y su significado dice que no habla de la persona
    answer = pair["interpretation_of_the_response"]
    assert answer["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY
    assert answer["limitation"]["class"] == mre.CAPTURE
    assert "not a finding about the resident" in cb.STATE_MEANING[answer["state"]]
    assert answer["words_the_gate_did_not_count"]
    assert mra.score_problems(pair) == []
    # y lo que el paso siguiente sí lleva queda citado, con la clase de limitación que le corresponde
    not_counted = pair["words_the_later_entry_carries_that_are_not_counted"]
    assert not_counted["words_in_a_forward_facing_slot_of_the_later_entry"]
    assert not_counted["which_class_of_limitation_that_is"] == mre.CAPTURE


def test_c3_the_narrower_count_of_this_layer_is_declared_and_corrects_nobody():
    """Donde esta capa cuenta menos que la anterior, lo dice: dos lecturas ciertas, ninguna corrige a la otra."""
    narrower = [set_id for set_id in IDS if _pair(set_id)["the_wider_reading_of_the_previous_layer"]
                ["this_layer_counts_fewer"]]
    assert narrower, "el material real tiene al menos un par donde la ventana estrecha cuenta menos"
    for set_id in narrower:
        found = _pair(set_id)["the_wider_reading_of_the_previous_layer"]
        assert found["its_state"] == cb.OBSERVED and found["this_layer_admitted"] == 0
        assert found["neither_reading_corrects_the_other"] is True
        assert "ninguna corrige a la otra" in found["why"]


# == la adaptación: el cruce, y las dos mitades por separado ========================================================
def test_d1_a_change_of_decision_that_cites_an_observed_response_is_told_apart_from_one_that_does_not():
    citing = _pair(GI)
    adapted = {name: READINGS[name]["adaptation"][0] for name in IDS}
    assert adapted[GI]["cell"] == mra.CHANGED_CITING
    assert adapted[GI]["citation"]["cites_an_observed_response"] is True
    assert adapted[GI]["orders"]["the_decision_changed"] is True
    assert adapted[GI]["citation"]["evidence"][0]["indicators_it_names_that_moved"]
    # el encuentro real publicado cambió la decisión y el registro no lleva la cita
    assert adapted["PAGE"]["cell"] == mra.CHANGED_NOT_CITING
    assert adapted["PAGE"]["orders"]["the_decision_changed"] is True
    assert adapted["PAGE"]["citation"]["cites_an_observed_response"] is False
    assert adapted["PAGE"]["limitation"]["class"] in mre.LIMITATION_CLASSES
    assert citing["to_step"] == adapted[GI]["to_step"]


def test_d2_the_citation_is_measured_against_what_the_encounter_moved_and_not_against_a_direction():
    for set_id in IDS:
        for item in READINGS[set_id]["adaptation"]:
            moved = set(item["citation"]["fields_the_encounter_moved"])
            for cited in item["citation"]["evidence"]:
                assert set(cited["indicators_it_names_that_moved"]) <= moved
            assert "a dirección es la que esperaba" in item["citation"]["what_a_citation_is"]


def test_d3_a_decision_with_no_later_step_is_not_assessable_and_not_a_finding():
    """Sonda: el mismo encuentro sin su segundo turno. Mismo texto, otro material."""
    trace = ct.read(deepcopy(PAGE_EVENTS[:1]))
    reading = mra.read(trace)
    assert reading["pairs"] == [] and reading["adaptation"] == []
    assert reading["pairs_by_cell"] == {cell: 0 for cell in mra.PAIR_CELLS}


# == las cuatro clases de limitación ================================================================================
def test_e1_every_absence_carries_one_of_the_four_classes_with_a_measured_reason():
    seen = set()
    for set_id in IDS:
        reading = READINGS[set_id]
        for pair in reading["pairs"]:
            for place in ("expectation_before_the_result", "interpretation_of_the_response"):
                answer = pair[place]
                if answer["state"] == cb.OBSERVED:
                    continue
                found = answer["limitation"]
                assert found["class"] in tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,)
                assert found["why"] and found["meaning"] and found["what_would_close_it"]
                seen.add(found["class"])
            cross = pair["about_the_same_indicator"]
            if not cross["the_same_indicator_and_the_encounter_moved_it"]:
                assert cross["limitation"]["class"] in tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,)
                seen.add(cross["limitation"]["class"])
        for item in reading["adaptation"]:
            if item["cell"] in (mra.CHANGED_NOT_CITING, mra.CONTINUED_NOT_CITING, mra.NO_LATER_DECISION):
                assert item["limitation"]["class"] in tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,)
                seen.add(item["limitation"]["class"])
    assert seen, "el material real deja al menos una ausencia que clasificar"
    assert seen <= set(tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,))


def test_e2_which_of_the_four_classes_the_real_material_exercises_and_which_it_does_not():
    """Lo que el material real alcanza a mostrar, dicho con su número y sin rellenarlo con sondas."""
    counted = {name: 0 for name in tuple(mre.LIMITATION_CLASSES) + (mre.NONE_OF_THE_FOUR,)}
    for set_id in IDS:
        for name, value in READINGS[set_id]["limitations_by_class"].items():
            counted[name] += value
    # medido, no supuesto: el mecanismo de captura y la interpretación del lenguaje sí salen del material real
    assert counted[mre.CAPTURE] > 0
    assert counted[mre.LANGUAGE] > 0
    # y el diseño del caso NO sale: ninguno de estos pasos lleva una limitación que el simulador decidiera
    assert counted[mre.CASE_DESIGN] == 0
    for set_id in IDS:
        for step in TRACES[set_id]["steps"]:
            assert mre._limitation_kinds(step) == []
    # la oportunidad ofrecida tampoco, porque los tres encuentros avanzaron el reloj en cada paso
    assert counted[mre.OPPORTUNITY] == 0
    for set_id in IDS:
        for pair in READINGS[set_id]["pairs"]:
            assert pair["advance_minutes"] and pair["advance_minutes"] > 0


def test_e3_the_opportunity_class_is_the_one_a_truncated_probe_shows():
    """Sonda: un paso cuyo reloj no avanza. Es la única forma de ver la cuarta clase en este material."""
    events = deepcopy(PAGE_EVENTS)
    events[0]["elapsed_minutes"] = 0
    events[0]["response_time_min"] = 0
    events[1]["decision_time_min"] = 0
    reading = mra.read(ct.read(events))
    pair = reading["pairs"][0]
    assert pair["advance_minutes"] == 0
    assert reading["adaptation"][0]["cell"] == mra.NO_LATER_DECISION
    assert reading["adaptation"][0]["limitation"]["class"] == mre.OPPORTUNITY


def test_e4_a_step_with_no_reasoning_block_is_insufficient_information_and_not_an_absence_of_reasoning():
    """Sonda: el encuentro real sin su bloque de razonamiento. Dos ausencias distintas, dos estados distintos."""
    events = deepcopy(PAGE_EVENTS)
    for event in events:
        event.pop("reasoning", None)
    reading = mra.read(ct.read(events))
    pair = reading["pairs"][0]
    assert pair["cell"] == mra.NEITHER
    assert pair["expectation_before_the_result"]["state"] == cb.INSUFFICIENT
    assert pair["expectation_before_the_result"]["limitation"]["class"] == mre.CAPTURE
    # y el silencio CON bloque de razonamiento se lee distinto: no es el mismo estado
    silent = deepcopy(PAGE_EVENTS)
    for event in silent:
        event["reasoning"] = {"slot_provenance": {}}
    other = mra.read(ct.read(silent))["pairs"][0]
    assert other["expectation_before_the_result"]["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY
    assert other["expectation_before_the_result"]["state"] != pair["expectation_before_the_result"]["state"]


# == ningún puntaje =================================================================================================
def test_f1_no_output_of_this_layer_carries_a_word_of_score_or_of_judgment():
    for set_id in IDS:
        assert mra.score_problems(READINGS[set_id]) == []
    assert mra.score_problems(mra.material()) == []
    assert mra.score_problems(mra.review_fields()) == []
    assert mra.score_problems(list(mra.WHAT_THIS_IS_NOT)) == []
    assert mra.score_problems(mra.SLOT_DIRECTION) == []


def test_f2_the_count_follows_the_material_and_not_the_person():
    """Las mismas palabras del residente, dos materiales: el conteo cambia, así que no mide a la persona."""
    whole = READINGS["PAGE"]
    truncated = mra.read(ct.read(deepcopy(PAGE_EVENTS[:1])))
    found = mra.the_count_follows_the_material(whole, truncated)
    assert found["the_same_words"] is True and found["the_counts_differ"] is True
    assert found["pairs"] == {"first": 1, "second": 0}
    assert "no ordena a dos personas" in found["what_follows"]


def test_f3_every_count_is_a_whole_number_and_nothing_is_divided():
    for set_id in IDS:
        reading = READINGS[set_id]
        for counted in (reading["pairs_by_cell"], reading["adaptation_by_cell"], reading["limitations_by_class"]):
            for value in counted.values():
                assert isinstance(value, int) and not isinstance(value, bool)
        assert isinstance(
            reading["pairs_with_an_expectation_before_and_an_interpretation_after_of_the_same_indicator"], int)
        assert sum(reading["pairs_by_cell"].values()) == len(reading["pairs"])


# == el mecanismo de exteriorización que ya existe ==================================================================
def test_g1_the_review_fields_are_read_from_the_application_and_classified_one_by_one():
    found = mra.review_fields()
    assert [item["field"] for item in found["fields"]] == [
        "working_model_update", "priority_trigger", "alternative_action", "expected_response_reassessment"]
    tenses = {item["field"]: item["tense"] for item in found["fields"]}
    assert tenses["working_model_update"] == mra.ASKS_ABOUT_WHAT_HAPPENED
    assert tenses["priority_trigger"] == mra.ASKS_BOTH
    assert tenses["alternative_action"] == mra.ASKS_ABOUT_WHAT_COMES_NEXT
    assert tenses["expected_response_reassessment"] == mra.ASKS_ABOUT_WHAT_COMES_NEXT
    assert found["questions_by_tense"][mra.ASKS_UNCLASSIFIED] == 0
    for item in found["fields"]:
        assert item["past_markers"] or item["future_markers"]


def test_g2_the_block_flag_of_the_attempt_is_never_the_evidence():
    """El intento marca el bloque entero `retrospective: True` y tres de sus cuatro preguntas no miran atrás."""
    found = mra.review_fields()
    assert all(item["declared_in_the_attempt"] for item in found["the_block_flags"].values())
    assert found["questions_by_tense"][mra.ASKS_ABOUT_WHAT_HAPPENED] == 1
    assert found["questions_by_tense"][mra.ASKS_ABOUT_WHAT_COMES_NEXT] == 2
    assert found["questions_by_tense"][mra.ASKS_BOTH] == 1
    assert "nunca la marca del bloque" in found["what_the_flag_does_not_settle"]


def test_g3_a_review_answer_travels_under_its_own_source_and_linked_to_its_decision():
    """Sonda de intento: dos respuestas, una a la pregunta que mira atrás y otra a la que mira adelante."""
    record = {"payload": {"session": {"precomparison_decision_review": {
        "decision-2": {"working_model_update": "the refill stayed long after the pressure rose",
                       "alternative_action": "I would call gastroenterology sooner"},
        "decisions-1-2": {"priority_trigger": "a refill that does not shorten"}}}}}
    found = mra.answers_of(record)
    assert found["present"] is True and found["source"] == cb.AFTER_THE_ENCOUNTER
    by_field = {item["field"]: item for item in found["answers"]}
    assert by_field["working_model_update"]["about_decision"] == 2
    assert by_field["working_model_update"]["the_question_asks_about"] == mra.ASKS_ABOUT_WHAT_HAPPENED
    assert by_field["alternative_action"]["the_question_asks_about"] == mra.ASKS_ABOUT_WHAT_COMES_NEXT
    assert by_field["priority_trigger"]["about_decision"] == [1, 2]
    assert found["answers_by_tense"][mra.ASKS_ABOUT_WHAT_HAPPENED] == 1
    assert found["answers_by_tense"][mra.ASKS_ABOUT_WHAT_COMES_NEXT] == 1
    assert "no cierra ningún eslabón de un paso" in found["what_this_is_not"]
    # un identificador de otra forma no se adivina
    unknown = mra.answers_of({"payload": {"session": {"decision_review": {
        "whatever": {"working_model_update": "x"}}}}})
    assert unknown["answers"][0]["about_decision"] is None


def test_g4_the_prompt_and_the_expert_model_are_not_the_residents_words():
    """La segunda compuerta: la frase que compone la aplicación («You expected X. Instead, Y») no es suya."""
    for piece in ({"provenance": ct.MODEL_DERIVED, "quoted": "You expected a higher pressure. Instead, ..."},
                  {"provenance": ct.AUTHORED, "quoted": "one defensible expert approach"}):
        with pytest.raises(mra.AdaptationError) as caught:
            mra.as_the_residents_words(piece)
        assert str(caught.value).startswith(mra.NOT_THE_RESIDENT)
    assert mra.as_the_residents_words({"provenance": ct.RESIDENT_EXPRESSED, "source": cb.AFTER_THE_ENCOUNTER,
                                       "quoted": "the refill stayed long"})["quoted"] == "the refill stayed long"


def test_g5_the_reading_adds_no_question_to_the_encounter():
    """«No construyas un sistema educativo paralelo ni añadas cuestionarios redundantes.»"""
    text = (ROOT / "test_reasoning_adaptation_analysis.py").read_text(encoding="utf-8")
    declared = {item["question"] for item in mra.review_fields()["fields"]}
    for question in declared:
        assert question not in text, "la pregunta se lee de la aplicación, no se copia aquí"
    assert "?" not in "".join(item["field"] for item in mra.review_fields()["fields"])


# == el material real, con su número ================================================================================
def test_h1_the_material_is_counted_by_source_and_never_summed_blindly():
    found = mra.material()
    by_source = {item["source"]: item for item in found["sources"]}
    page = by_source["test_data/clinical_trace_example_events.json"]
    assert (page["steps"], page["consecutive_pairs"]) == (2, 1)
    assert page["steps_where_the_runtime_recorded_reasoning"] == [1, 2]
    gi = by_source["docs/revision/PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET.json"]
    assert (gi["encounters"], gi["steps"], gi["consecutive_pairs"]) == (10, 80, 70)
    stage = by_source["docs/revision/PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"]
    assert (stage["encounters"], stage["steps"], stage["consecutive_pairs"]) == (20, 160, 140)
    assert len(stage["trajectories_that_repeat_another_course"]) == 4
    assert found["steps_with_text_a_resident_wrote_on_the_page"] == 2
    assert found["consecutive_pairs_with_text_a_resident_wrote_on_the_page"] == 1
    assert "no se suman" in found["the_overlap"]


def test_h2_the_scripted_material_is_all_prospective_and_carries_no_residents_word():
    """80 pasos con expectativa del MODELO y cero con expectativa del residente: el material de la confusión."""
    found = mra.material()
    gi = next(item for item in found["sources"]
              if item["source"] == "docs/revision/PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET.json")
    assert gi["steps_with_a_resident_expectation"] == 0
    assert gi["steps_with_a_model_expectation"] == gi["steps"] == 80
    assert "no lleva una sola palabra de un residente" in found["what_the_scripted_material_can_and_cannot_show"]


def test_h3_the_engine_played_material_is_counted_apart_from_the_page():
    found = mra.played_material({name: TRACES[name] for name in IDS if name != "PAGE"})
    assert found["tier"] == mra.TIER_ENGINE
    assert found["encounters"] and found["steps"] == 4 and found["consecutive_pairs"] == 2
    assert "no son de ningún residente" in found["tier_means"]


# == reproducibilidad, sin IA y sin pantalla ========================================================================
def test_i1_the_reading_is_a_pure_function_of_the_record():
    for set_id in IDS:
        again = mra.read(deepcopy(TRACES[set_id]))
        assert again["reading_digest"] == READINGS[set_id]["reading_digest"]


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


def test_i4_the_line_claims_nothing_it_did_not_measure():
    for set_id in IDS:
        reading = READINGS[set_id]
        assert reading["approval"] == mra.PROPOSED
        assert set(reading["limitation_classes"]) == set(mre.LIMITATION_CLASSES)
        assert reading["cells_are_not_grades"] == mra.ADAPTATION_IS_NOT_A_LADDER
        assert "ninguno mide a nadie" in reading["the_counts_are_of_the_record"]
        for pair in reading["pairs"]:
            assert pair["caveat"] == mra.PAIR_CAVEAT and pair["approval"] == mra.PROPOSED
