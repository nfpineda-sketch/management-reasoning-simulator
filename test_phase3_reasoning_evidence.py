"""FD-REASON-01: la demostración de la relación TEMPORAL de las siete dimensiones, control por control.

Cada aserción de `test_reasoning_evidence.py` se mide aquí sobre un encuentro que el motor real juega, y ninguna se
afirma sin su contraprueba. Las dos que el encargo pone como reglas duras tienen cada una su control en las dos
direcciones:

* una declaración prospectiva no es evidencia de una comparación retrospectiva — `conflate` fabrica la confusión y
  la guarda la caza; y el mismo encuentro con una expectativa enunciada y ni una palabra después deja la
  interpretación **sin observar**, no heredada;
* la ausencia de información registrada no es la ausencia de razonamiento — el mismo encuentro sin el bloque de
  razonamiento cae entero en `INSUFFICIENT_INFORMATION`, y el residente callado (que sí tiene bloque) cae en
  `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`: los dos se leen distinto y ninguno dice nada de la persona.

Sin IA, sin reloj y sin azar: la semilla del arnés es fija y la lectura es una función pura del registro.
"""
from __future__ import annotations

import ast
import pathlib
import re as _re

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_view as cv
import reasoning_provenance as rp
import test_competency_e2e_chain as e2e
import test_reasoning_evidence as mre

ROOT = pathlib.Path(__file__).resolve().parent
MODULES = ("test_reasoning_evidence", "test_phase3_reasoning_evidence")

#: Se juega una vez por conjunto: el motor es lo caro de esta demostración, la lectura no.
PLAYED: dict = {}
TRACES: dict = {}
READINGS: dict = {}


def _set(set_id: str):
    return e2e.by_id(set_id)


@pytest.fixture(scope="module", autouse=True)
def played():
    for chain_set in e2e.SETS:
        PLAYED[chain_set.id] = e2e.play(chain_set.case_id, chain_set.turns)
        TRACES[chain_set.id] = e2e.trace_of(PLAYED[chain_set.id], chain_set)
        READINGS[chain_set.id] = mre.read(TRACES[chain_set.id])
    return PLAYED


IDS = [chain_set.id for chain_set in e2e.SETS]


# == las declaraciones: nada se liga a un campo que no exista =======================================================
def test_d1_the_seven_dimensions_are_declared_with_their_field_and_their_moment():
    assert len(mre.DIMENSIONS) == 7
    assert [item["id"] for item in mre.DIMENSIONS] == [
        "HYPOTHESIS", "DECISION", "EXPECTATION", "RESPONSE", "REASSESSMENT", "INTERPRETATION", "NEW_DECISION"]
    for item in mre.DIMENSIONS:
        assert item["moment"] in mre.MOMENTS, item
        assert item["es"], "cada dimensión lleva la palabra del encargo"
        for path in item["reads"]:
            assert path in cv.STEP_PATHS, f"{item['id']}: {path!r} no es un campo de un paso del registro"
    # el momento que ninguna capa anterior distinguía está declarado y es el de dos de las siete
    assert [item["id"] for item in mre.DIMENSIONS if item["moment"] == "AT_A_LATER_DECISION"] == [
        "INTERPRETATION", "NEW_DECISION"]


def test_d1_control_a_path_that_is_not_a_field_of_a_step_is_not_readable():
    """La contraprueba de la de arriba: que `STEP_PATHS` rechace algo, o comprobarlo no significaría nada."""
    assert "reasoning.what_they_really_thought" not in cv.STEP_PATHS
    assert "interpretation_of_the_response" not in cv.STEP_PATHS


def test_d2_every_canonical_slot_path_is_a_real_field_and_each_slot_has_exactly_one():
    assert set(mre.SLOT_PATH) == set(rp.SLOTS), "las seis casillas son las del propio encuentro"
    for slot, path in mre.SLOT_PATH.items():
        assert path in cv.STEP_PATHS, f"{slot}: {path!r} no es un campo de un paso"
    assert len(set(mre.SLOT_PATH.values())) == 6, "una casilla, una ruta: nada se cuenta dos veces"
    # el registro lleva DOS rutas para la expectativa y para la reevaluación; se elige una y sólo una
    assert "reasoning.expected_effect" in cv.STEP_PATHS and "expected_by_resident" in cv.STEP_PATHS
    assert "reasoning.expected_effect" not in set(mre.SLOT_PATH.values())


def test_d3_each_lexicon_phrase_binds_exactly_one_variable():
    """Medido frase por frase, como el léxico de los comportamientos: ninguna frase amplía otra."""
    seen = {}
    for words, field in mre.VARIABLE_LEXICON:
        for word in words:
            assert word not in seen, f"{word!r} está en dos entradas: {seen.get(word)} y {field}"
            seen[word] = field
            bound = mre.variables_named(word)
            assert bound["fields"] == [field], f"{word!r} liga {bound['fields']} y debería ligar sólo {field}"
    import trace_phase0
    assert set(field for _, field in mre.VARIABLE_LEXICON) <= set(trace_phase0._VISIBLE), \
        "el léxico sólo nombra campos que el encuentro muestra"


def test_d3_control_a_phrase_the_lexicon_does_not_have_binds_nothing():
    bound = mre.variables_named("whether the patient looks any better to me")
    assert bound["fields"] == [] and bound["nothing_bound"] is True
    assert bound["approval"] == mre.PROPOSED


def test_d4_the_generic_pressure_is_flagged_only_when_no_specific_one_was_named():
    assert mre.variables_named("the pressure")["named_without_saying_which"] == ["pressure"]
    assert mre.variables_named("the mean arterial pressure")["named_without_saying_which"] == []
    assert mre.variables_named("the mean arterial pressure")["fields"] == ["map"]
    assert mre.variables_named("la presión sistólica")["named_without_saying_which"] == []
    assert mre.variables_named("heart rate")["named_without_saying_which"] == []


def test_d5_the_four_limitation_classes_are_declared_and_the_fifth_answer_is_not_one_of_them():
    assert len(mre.LIMITATION_CLASSES) == 4
    assert set(mre.LIMITATION_PRECEDENCE) == set(mre.LIMITATION_CLASSES)
    assert len(mre.LIMITATION_PRECEDENCE) == 4, "el orden cubre las cuatro y ninguna más"
    for name in mre.LIMITATION_CLASSES:
        assert mre.LIMITATION_MEANING[name] and mre.LIMITATION_WOULD_CLOSE_IT[name]
    assert mre.NONE_OF_THE_FOUR not in mre.LIMITATION_CLASSES
    assert mre.NONE_OF_THE_FOUR_ANSWER["is_one_of_the_four_classes"] is False


# == el ciclo y el reloj ===========================================================================================
@pytest.mark.parametrize("set_id", IDS)
def test_c1_the_cycles_of_a_real_encounter_follow_the_clock(set_id):
    reading = READINGS[set_id]
    cycles = reading["cycles"]
    assert len(cycles) == reading["trace"]["turns"] == 2
    for index, cycle in enumerate(cycles):
        assert cycle["anchor_step"] == index + 1
        assert cycle["decision_minute"] is not None and cycle["response_minute"] is not None
        assert cycle["response_minute"] >= cycle["decision_minute"]
        assert cycle["a_result_followed"] is True
        assert cycle["steps_that_cannot_be_placed_in_time"] == []
    # el primero liga el segundo; el último no liga nada, porque no hay paso posterior
    assert [item["step"] for item in cycles[0]["later_steps"]] == [2]
    assert cycles[1]["later_steps"] == []


@pytest.mark.parametrize("set_id", IDS)
def test_c2_control_a_step_that_does_not_advance_the_clock_opens_no_later_side(set_id):
    """La contraprueba del reloj: sin avance no hay respuesta, y sin respuesta no hay lado posterior."""
    measured = mre.where_the_simulator_decided(_set(set_id))
    cycle = measured["reading"]["cycles"][0]
    assert measured["advance_minutes"] == 0
    assert cycle["a_result_followed"] is False
    assert cycle["later_steps"] == [] and cycle["retrospective_evidence"] == []


@pytest.mark.parametrize("set_id", IDS)
def test_c3_the_same_field_is_prospective_in_one_cycle_and_later_in_another(set_id):
    """EL hallazgo de esta capa, medido: el nombre del campo no distingue los dos momentos; el reloj sí."""
    both = mre.the_same_field_on_both_sides(READINGS[set_id])
    assert both["how_many"] >= 3, both
    assert both["how_many_written_at_that_minute"] == 3, both
    for item in both["fields_that_appear_on_both_sides"]:
        assert item["prospective_in_cycle"] != item["retrospective_in_cycle"]
        assert item["step"] == item["prospective_in_cycle"]
    paths = {item["path"] for item in both["fields_that_appear_on_both_sides"]}
    assert {"priority", "reasoning.problem_representation", "reassessment.resident"} <= paths
    # y sólo en el edema la casilla de la EXPECTATIVA está en los dos lados: es el conjunto donde el residente
    # escribió una expectativa en la segunda decisión y la hemorragia no
    assert ("expected_by_resident" in paths) is (set_id == e2e.EDEMA.id)


def test_c4_the_posterior_window_of_a_cycle_is_every_later_step_and_not_only_the_next():
    """Con tres turnos: el ciclo 1 liga los pasos 2 **y** 3, el 2 liga el 3 y el 3 no liga nada.

    Importa porque la interpretación de una respuesta puede llegar dos decisiones después, y una ventana que
    fuera «el paso siguiente» la perdería. La adaptación, en cambio, mira la PRIMERA decisión posterior, que es
    otra pregunta.
    """
    turns = e2e.EDEMA.turns + (e2e.ResidentTurn(
        text="Continue the nitroglycerin infusion at 20 mcg/min. Reassess in 10 minutes.",
        slots={"management_priority": "Hold the current plan", "problem_representation": "Still improving"},
        how={"management_priority": rp.STATED, "problem_representation": rp.STATED}),)
    played = e2e.play(e2e.EDEMA.case_id, turns)
    reading = mre.read(e2e.trace_of(played, e2e.EDEMA))
    assert [[item["step"] for item in cycle["later_steps"]] for cycle in reading["cycles"]] == [[2, 3], [3], []]
    steps = [sorted({item["step"] for item in cycle["interpretation_after_the_findings"].get("evidence") or ()})
             for cycle in reading["cycles"]]
    assert steps == [[2, 3], [3], []]
    assert [cycle["management_after_the_response"].get("next_step") for cycle in reading["cycles"]] == [2, 3, None]
    assert mre.temporal_problems(reading) == [] and mre.absence_problems(reading) == []
    assert mre.temporal_problems(mre.conflate(reading)), "la guarda sigue cazando la confusión con tres turnos"
    assert mre.says_problems(mre.formative_reading(reading)) == []


# == las seis distinciones =========================================================================================
@pytest.mark.parametrize("set_id", IDS)
def test_s1_a_decision_with_a_hypothesis_is_read_as_such(set_id):
    for cycle in READINGS[set_id]["cycles"]:
        shape = cycle["decision_shape"]
        assert shape["shape"] == mre.ORDER_WITH_HYPOTHESIS
        assert shape["orders"] and shape["hypothesis"]
        for item in shape["hypothesis"]:
            assert item["step"] == cycle["anchor_step"] and item["minute"] == cycle["decision_minute"]
            assert item["provenance"] == ct.RESIDENT_EXPRESSED


@pytest.mark.parametrize("set_id", IDS)
def test_s1_control_the_same_encounter_with_no_words_is_an_order_alone(set_id):
    """El control de la primera distinción: el motor hace lo mismo y la forma del registro es otra."""
    measured = mre.an_order_with_no_words(_set(set_id))
    assert measured["shapes"][mre.ORDER_WITHOUT_REASONING] == 2
    assert measured["shapes"][mre.ORDER_WITH_HYPOTHESIS] == 0
    assert all(orders for orders in measured["the_orders_are_still_there"]), \
        "las órdenes siguen ahí: una orden también es conducta registrada"
    # y no se lee como que el runtime no guardó nada: el bloque está, vacío
    assert measured["shapes"][mre.SHAPE_UNKNOWN] == 0


def test_s2_a_carried_hypothesis_is_not_read_as_restated_in_this_entry():
    """El edema arrastra la interpretación al segundo turno (`carried`); la hemorragia la vuelve a enunciar."""
    edema = READINGS[e2e.EDEMA.id]["cycles"][1]["decision_shape"]
    assert edema["carried_from_an_earlier_entry"] == ["problem_representation"]
    assert edema["restated_in_this_entry"] is None
    gi = READINGS[e2e.GI.id]["cycles"][1]["decision_shape"]
    assert gi["restated_in_this_entry"] == ["problem_representation"]
    assert gi["carried_from_an_earlier_entry"] is None


@pytest.mark.parametrize("set_id", IDS)
def test_s3_an_expectation_is_read_as_before_the_result_only_when_a_result_followed(set_id):
    found = READINGS[set_id]["cycles"][0]["expectation_before_the_result"]
    assert found["state"] == cb.OBSERVED
    assert found["written_before_the_result"] is True
    assert found["in_their_own_words"] is True
    assert found["the_result_it_preceded"]["from_minute"] == 0
    assert found["evidence"][0]["side"] == "PROSPECTIVE" and found["evidence"][0]["step"] == 1


@pytest.mark.parametrize("set_id", IDS)
def test_s3_control_an_expectation_with_no_result_after_it_is_not_one(set_id):
    """La contraprueba: las mismas palabras, en un turno que no mueve el reloj, no preceden a ningún resultado."""
    found = mre.where_the_simulator_decided(_set(set_id))["the_expectation"]
    assert found["state"] == cb.NOT_ASSESSABLE
    assert "el reloj no avanzó" in found["why"]


def test_s3_control_a_slot_written_after_the_order_ran_is_not_an_expectation_before_the_result():
    """El origen `retrospective` del propio repositorio: «written after an urgent decision had already run»."""
    event = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 10,
             "learner_input": "Push adrenaline now.", "text_source": ct.PAGE_TEXT,
             "submission": {"entry_point": "free_text", "id": "t0", "written_at_min": 0},
             "reasoning": {"expected_effect": "I expected the pressure to come back up",
                           "slot_provenance": {"expected_effect": rp.RETROSPECTIVE}},
             "state_before": {"observable": {"sbp": 60}}, "state_after": {"observable": {"sbp": 90}}}
    found = mre.read(ct.read([event]))["cycles"][0]["expectation_before_the_result"]
    assert found["state"] == cb.NOT_ASSESSABLE
    assert found["written_before_the_result"] is False
    assert found["evidence"] and found["evidence"][0]["how"] == rp.RETROSPECTIVE
    assert found["limitation"]["class"] == mre.CAPTURE
    # y el mismo evento con el origen `stated` sí es una expectativa previa: el control en la otra dirección
    event["reasoning"]["slot_provenance"] = {"expected_effect": rp.STATED}
    again = mre.read(ct.read([event]))["cycles"][0]["expectation_before_the_result"]
    assert again["state"] == cb.OBSERVED and again["written_before_the_result"] is True


def test_s3_control_an_origin_the_encounter_did_not_record_is_not_read_as_before_the_result():
    """El registro se niega a leer un origen ausente como `stated`; esta capa no lo lee como «antes del resultado»."""
    event = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 10,
             "learner_input": "Give oxygen.", "text_source": ct.PAGE_TEXT,
             "submission": {"entry_point": "free_text", "id": "t0", "written_at_min": 0},
             "reasoning": {"expected_effect": "I expect the saturation to rise"},
             "state_before": {"observable": {"spo2": 88}}, "state_after": {"observable": {"spo2": 95}}}
    found = mre.read(ct.read([event]))["cycles"][0]["expectation_before_the_result"]
    assert found["state"] == cb.INSUFFICIENT
    assert found["written_before_the_result"] is None
    assert found["evidence"] and found["evidence"][0]["how"] == ct.NOT_RECORDED
    assert found["limitation"]["class"] == mre.CAPTURE


def test_s3_control_an_origin_outside_the_declared_list_is_not_before_the_result():
    """`carried` no es uno de los orígenes con los que una expectativa precede al resultado, y se dice cuál era."""
    event = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 10,
             "learner_input": "Give oxygen.", "text_source": ct.PAGE_TEXT,
             "submission": {"entry_point": "free_text", "id": "t0", "written_at_min": 0},
             "reasoning": {"expected_effect": "I expect the saturation to rise",
                           "slot_provenance": {"expected_effect": rp.CARRIED}},
             "state_before": {"observable": {"spo2": 88}}, "state_after": {"observable": {"spo2": 95}}}
    found = mre.read(ct.read([event]))["cycles"][0]["expectation_before_the_result"]
    assert found["state"] == cb.NOT_ASSESSABLE
    assert found["written_before_the_result"] is False
    assert repr(rp.CARRIED) in found["why"]
    assert rp.CARRIED not in mre.BEFORE_THE_RESULT and rp.RETROSPECTIVE not in mre.BEFORE_THE_RESULT
    assert set(mre.BEFORE_THE_RESULT) == {rp.STATED, rp.COMPLETED, rp.SHARED, rp.COMPOSED}


@pytest.mark.parametrize("set_id", IDS)
def test_s4_the_reassessment_plan_has_two_halves_and_the_moment_is_the_residents_own_order(set_id):
    """Hallazgo medido: el momento que el residente nombró llega al registro como una ORDEN suya, con su `timing`."""
    found = READINGS[set_id]["cycles"][0]["reassessment_plan"]
    assert found["state"] == cb.OBSERVED
    assert found["variables"]["fields"], "la primera mitad son sus palabras, ligadas por el léxico declarado"
    moment = found["moment"]
    assert moment["stated"] is True
    assert moment["source"] == "action.orders[class=reassessment].timing"
    assert moment["source_is_the_resident"] is True
    assert moment["the_clock_matched_what_was_asked"] is True
    assert moment["delay_min"] == float(found["moment"]["the_clock_advanced"])
    # y la otra lectura del tiempo, la de la capa de semántica, sigue vacía: es lo que `TD-204` registra
    step = TRACES[set_id]["steps"][0]
    assert ((step["reassessment"] or {}).get("timing") or {}).get("value") in (None, [], {})


def test_s4_control_without_a_reassessment_order_the_moment_is_not_the_clock():
    """La contraprueba: que el reloj avanzara no es el plan de nadie, y la lectura lo dice en vez de llenarlo."""
    played = e2e.play("pulmonary_edema_58m", (e2e.ResidentTurn(
        text="Give 1 litre of normal saline over 15 minutes.",
        slots={"reassessment_target": "the oxygen saturation"}),))
    found = mre.read(e2e.trace_of(played, e2e.EDEMA))["cycles"][0]["reassessment_plan"]
    assert found["state"] == cb.OBSERVED, "sus palabras están"
    assert found["moment"]["stated"] is False and found["moment"]["source"] is None
    assert found["moment"]["the_clock_advanced"] == 10, "el reloj avanzó igual, y eso no es su plan"


@pytest.mark.parametrize("set_id", IDS)
def test_s5_the_interpretation_cites_only_later_steps_with_the_response_on_screen(set_id):
    found = READINGS[set_id]["cycles"][0]["interpretation_after_the_findings"]
    assert found["state"] == cb.OBSERVED
    assert found["evidence"], "el registro conserva palabras suyas escritas después"
    for item in found["evidence"]:
        assert item["step"] == 2 and item["side"] == "RETROSPECTIVE"
        assert item["words_are_new_at_this_minute"] is True
        assert item["minute"] >= READINGS[set_id]["cycles"][0]["response_minute"]
        assert item["minutes_after_the_anchor_response"] == 0
        assert item["the_anchor_response_was_on_screen"] is True
    assert found["caveat"] == mre.INTERPRETATION_CAVEAT
    # la frase que acompaña SIEMPRE a esta lectura dice lo que no dice
    assert "lo decide quien las lee" in found["caveat"]


def test_s5_control_a_carried_slot_is_not_words_written_with_the_response_on_screen():
    """Un defecto que esta línea halló en sí misma: `carried` son las palabras de ANTES, vueltas a adjuntar.

    En el edema el residente **arrastra** su interpretación al segundo turno y la hemorragia la **reenuncia**. La
    arrastrada se conserva en el lado posterior —esconderla sería esconder lo que el registro lleva— y **no** cuenta
    como algo que escribiera con la respuesta delante: citarla así sería la misma confusión de momentos.
    """
    found = READINGS[e2e.EDEMA.id]["cycles"][0]["interpretation_after_the_findings"]
    carried = found["words_carried_from_an_earlier_entry"]
    assert [item["slot"] for item in carried] == ["problem_representation"]
    assert carried[0]["how"] == rp.CARRIED and carried[0]["words_are_new_at_this_minute"] is False
    assert "problem_representation" not in found["the_slots_they_landed_in"]
    assert all(item["slot"] != "problem_representation" for item in found["evidence"])
    assert "no cuentan como algo que escribiera" in found["carried_is_not_written_here"]
    # y el control: la hemorragia la reenuncia, así que ahí sí es una palabra escrita en ese minuto
    other = READINGS[e2e.GI.id]["cycles"][0]["interpretation_after_the_findings"]
    assert other["words_carried_from_an_earlier_entry"] is None
    assert "problem_representation" in other["the_slots_they_landed_in"]


def test_s5_control_the_guard_catches_a_carried_slot_cited_as_written_here():
    """La guarda temporal, probada contra ese defecto: citar una palabra arrastrada se caza."""
    reading = {**READINGS[e2e.EDEMA.id]}
    import copy
    reading = copy.deepcopy(reading)
    cycle = reading["cycles"][0]
    carried = cycle["interpretation_after_the_findings"]["words_carried_from_an_earlier_entry"]
    cycle["interpretation_after_the_findings"]["evidence"] += [dict(item) for item in carried]
    problems = mre.temporal_problems(reading)
    assert any("no escribió en ese minuto" in item["problem"] for item in problems), problems
    assert mre.temporal_problems(READINGS[e2e.EDEMA.id]) == [], "la lectura original sigue limpia"


@pytest.mark.parametrize("set_id", IDS)
def test_s5_control_the_last_cycle_has_no_later_step_and_says_so_with_its_class(set_id):
    found = READINGS[set_id]["cycles"][1]["interpretation_after_the_findings"]
    assert found["state"] == cb.NOT_ASSESSABLE
    assert found["evidence"] == []
    assert found["limitation"]["class"] == mre.OPPORTUNITY
    assert found["caveat"] == mre.INTERPRETATION_CAVEAT


@pytest.mark.parametrize("set_id", IDS)
def test_s6_the_adaptation_reports_what_was_repeated_added_and_dropped(set_id):
    found = READINGS[set_id]["cycles"][0]["management_after_the_response"]
    assert found["state"] == cb.OBSERVED and found["next_step"] == 2
    orders = found["orders"]
    assert set(orders) >= {"repeated", "added", "dropped", "note"}
    assert "reassessment" in orders["repeated"], "las clases van sin filtrar ninguna"
    assert found["stated_priority"]["at_the_anchor"] and found["stated_priority"]["at_the_next_decision"]
    assert found["stated_priority"]["textually_identical"] is False
    assert found["evidence"] and all(item["step"] == 2 for item in found["evidence"])


def test_s6_the_two_sets_adapt_differently_and_the_record_says_how():
    """El edema retira la ventilación no invasiva y repite el vasodilatador; la hemorragia añade otra clase."""
    edema = READINGS[e2e.EDEMA.id]["cycles"][0]["management_after_the_response"]["orders"]
    assert edema["dropped"] == ["niv"] and "nitroglycerin" in edema["repeated"] and edema["added"] == []
    gi = READINGS[e2e.GI.id]["cycles"][0]["management_after_the_response"]["orders"]
    assert gi["added"] and gi["dropped"], gi


@pytest.mark.parametrize("set_id", IDS)
def test_s7_the_named_variables_are_paired_with_what_the_record_shows_them_do(set_id):
    paired = READINGS[set_id]["cycles"][0]["named_variables_and_the_response"]
    assert paired["named_by_the_resident"]
    assert paired["named_and_the_record_shows_it_moved"]
    for item in paired["named_and_the_record_shows_it_moved"]:
        assert item["direction"] in ("rose", "fell", "changed")
        assert item["field"] in paired["named_by_the_resident"]
    assert paired["moved_and_not_named"], "lo que se movió y no nombró también se dice"
    assert paired["what_they_said_they_expected"], "y sus propias palabras van citadas al lado"
    assert "una persona" in paired["what_is_not_decided_here"]


def test_s7_a_variable_that_did_not_move_is_reported_and_is_not_a_shortcoming():
    """La «ausencia de respuesta» es una respuesta: el edema la tiene medida en su segundo ciclo."""
    paired = READINGS[e2e.EDEMA.id]["cycles"][1]["named_variables_and_the_response"]
    assert paired["named_and_the_record_shows_it_did_not_move"] == ["spo2"]
    assert paired["named_and_this_case_does_not_show_it"] == []
    sentence = READINGS[e2e.EDEMA.id]["cycles"][1]["the_response"]["what_no_movement_is_not"]
    assert "no es un hallazgo sobre el residente" in sentence


# == las dos reglas duras ==========================================================================================
@pytest.mark.parametrize("set_id", IDS)
def test_h1_a_prospective_statement_is_never_evidence_of_a_retrospective_comparison(set_id):
    """La regla dura, hecha cumplir por el código: la lectura honesta pasa y la confusión fabricada no."""
    reading = READINGS[set_id]
    assert mre.temporal_problems(reading) == []
    conflated = mre.temporal_problems(mre.conflate(reading))
    assert conflated, "la guarda no caza la confusión que existe para cazar"
    kinds = {item["problem"] for item in conflated}
    assert any("PROSPECTIVA" in kind for kind in kinds), kinds
    # y la confusión no tocó la lectura original
    assert mre.temporal_problems(reading) == []


@pytest.mark.parametrize("set_id", IDS)
def test_h1_control_an_expectation_without_a_later_word_leaves_the_comparison_unobserved(set_id):
    """El mismo encuentro real: dice exactamente lo que espera y después no dice nada. No se hereda."""
    measured = mre.expectation_without_a_later_word(_set(set_id))
    assert measured["the_expectation"]["state"] == cb.OBSERVED
    assert measured["the_expectation"]["written_before_the_result"] is True
    assert measured["the_expectation"]["quoted"][0], "sus palabras están citadas"
    assert measured["the_interpretation"]["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY
    assert measured["the_interpretation"]["evidence"] == 0
    assert measured["temporal_problems"] == []
    # y la ausencia no queda sin respuesta: ninguna de las cuatro limitaciones la explica, y se dice
    assert measured["the_interpretation"]["limitation"] == mre.NONE_OF_THE_FOUR


@pytest.mark.parametrize("set_id", IDS)
def test_h2_a_runtime_that_recorded_no_reasoning_is_not_read_as_a_silent_resident(set_id):
    """La segunda regla dura: lo que el runtime no guardó nunca se lee como una ausencia de conducta."""
    measured = mre.an_encounter_that_recorded_no_reasoning(_set(set_id))
    assert measured["states"][cb.NOT_OBSERVED_WITH_OPPORTUNITY] == 0, \
        "un límite del registro leído como una ausencia de conducta"
    assert measured["states"][cb.INSUFFICIENT] == 5
    assert measured["shapes"][mre.SHAPE_UNKNOWN] == 2
    assert mre.CAPTURE in measured["limitation_classes_found"]


@pytest.mark.parametrize("set_id", IDS)
def test_h2_control_a_silent_resident_is_read_the_other_way_round(set_id):
    """El espejo: el bloque está y está vacío, así que es `NOT_OBSERVED`, nunca `INSUFFICIENT`."""
    measured = mre.an_order_with_no_words(_set(set_id))
    assert measured["states"][cb.INSUFFICIENT] == 0
    assert measured["states"][cb.NOT_OBSERVED_WITH_OPPORTUNITY] == 5
    assert measured["shapes"][mre.SHAPE_UNKNOWN] == 0


@pytest.mark.parametrize("set_id", IDS)
def test_h2_in_both_readings_one_thing_stays_observed_and_it_is_the_order_ledger(set_id):
    """Consecuencia que se dice en vez de dejarse descubrir: una orden es conducta aunque no haya una palabra."""
    for measured in (mre.an_order_with_no_words(_set(set_id)),
                     mre.an_encounter_that_recorded_no_reasoning(_set(set_id))):
        assert measured["states"][cb.OBSERVED] == 1
        observed = [key for cycle in measured["reading"]["cycles"] for key in mre.DISTINCTION_KEYS
                    if cycle[key]["state"] == cb.OBSERVED]
        assert observed == ["management_after_the_response"], observed


# == la clasificación de la limitación =============================================================================
@pytest.mark.parametrize("set_id", IDS)
def test_l1_every_reading_without_evidence_carries_a_measured_classification(set_id):
    for reading in (READINGS[set_id], mre.an_order_with_no_words(_set(set_id))["reading"],
                    mre.an_encounter_that_recorded_no_reasoning(_set(set_id))["reading"]):
        for cycle in reading["cycles"]:
            for key in mre.DISTINCTION_KEYS:
                found = cycle[key]
                if found["state"] == cb.OBSERVED:
                    continue
                limitation = found.get("limitation")
                assert limitation, f"{key} sin clasificar en el ciclo {cycle['anchor_step']}"
                assert limitation["class"] in (*mre.LIMITATION_CLASSES, mre.NONE_OF_THE_FOUR)
                assert limitation["why"] and limitation["meaning"] and limitation["what_would_close_it"]


def test_l2_the_classifier_answers_each_of_the_four_classes_on_a_measured_input():
    """Cada criterio, por separado y con su entrada medida: cuatro clases, cuatro respuestas distintas."""
    assert mre.limitation(offered=False)["class"] == mre.OPPORTUNITY
    assert mre.limitation(offered=True, simulator_decided=["scripted_event"])["class"] == mre.CASE_DESIGN
    assert mre.limitation(offered=True, fields_not_shown=["glucose_mg_dl"])["class"] == mre.CASE_DESIGN
    assert mre.limitation(offered=True, runtime_recorded_nothing=True)["class"] == mre.CAPTURE
    assert mre.limitation(offered=True, record_has_no_field="no hay campo")["class"] == mre.CAPTURE
    assert mre.limitation(offered=True, words_present_but_unbound={"why": "x"})["class"] == mre.LANGUAGE
    # y la contraprueba: sin ninguno de los seis criterios no hay clase que inventar
    assert mre.limitation(offered=True) == {}


def test_l3_the_precedence_is_declared_and_the_other_classes_travel_beside_it():
    found = mre.limitation(offered=False, simulator_decided=["unrecognized_order"],
                           runtime_recorded_nothing=True, words_present_but_unbound={"why": "x"})
    assert found["class"] == mre.OPPORTUNITY
    assert [item["class"] for item in found["also_holds"]] == [mre.CASE_DESIGN, mre.CAPTURE, mre.LANGUAGE]
    assert "declarado" in found["precedence_is_declared"]


@pytest.mark.parametrize("set_id", IDS)
def test_l3_measured_on_a_real_turn_two_classes_hold_at_once(set_id):
    """La orden que el lector congelado no reconoce: no hubo ocasión y el simulador decidió. Las dos se dicen."""
    found = mre.where_the_simulator_decided(_set(set_id))["limitation"]
    assert found["class"] == mre.OPPORTUNITY
    assert found["also_holds"] == [mre.CASE_DESIGN]


def test_l4_the_language_class_fires_on_a_real_encounter_and_says_what_was_not_bound():
    """La hemorragia nombra «pressure» sin decir cuál: elegir la sistólica por él sería elegir por él."""
    found = READINGS[e2e.GI.id]["cycles"][0]["reassessment_plan"]
    assert found["state"] == cb.OBSERVED, "sus palabras están y la clase convive con la evidencia"
    assert found["limitation"]["class"] == mre.LANGUAGE
    paired = READINGS[e2e.GI.id]["cycles"][0]["named_variables_and_the_response"]
    assert paired["pressure_named_without_saying_which"] == ["pressure"]
    # el control: el edema nombra tres variables concretas y no dispara la clase
    assert READINGS[e2e.EDEMA.id]["cycles"][0]["reassessment_plan"].get("limitation") is None


@pytest.mark.parametrize("set_id", IDS)
def test_l5_no_encounter_of_these_sets_reaches_the_case_design_class_by_a_hidden_variable(set_id):
    """Se declara en vez de dejarse descubrir: ese criterio existe y estos dos encuentros no lo alcanzan."""
    import trace_phase0
    assert mre._shown_fields(TRACES[set_id]) == sorted(trace_phase0._VISIBLE), \
        "estos casos muestran los catorce campos, así que ninguna variable del léxico les falta"
    for cycle in READINGS[set_id]["cycles"]:
        assert cycle["reassessment_plan"].get("variables_this_case_does_not_show") is None
        assert cycle["named_variables_and_the_response"]["named_and_this_case_does_not_show_it"] == []


# == ni juicio, ni puntaje, ni pantalla ============================================================================
@pytest.mark.parametrize("set_id", IDS)
def test_j1_the_reading_carries_no_judgment_word_in_its_own_sentences(set_id):
    assert mre.absence_problems(READINGS[set_id]) == []
    assert len(mre.own_sentences(READINGS[set_id])) > 20, "y hay frases propias que revisar"


def test_j1_control_the_guard_bites_on_a_judgment_and_never_on_the_resident(monkeypatch):
    """En las dos direcciones: una frase propia con juicio se caza; las palabras del residente, nunca."""
    reading = READINGS[e2e.EDEMA.id]
    monkeypatch.setitem(mre.SHAPE_MEANING, mre.NO_ORDER, "la conducta fue incorrecta y el desempeño insatisfactorio")
    assert mre.absence_problems(reading), "la guarda no caza una frase propia con juicio"
    monkeypatch.undo()
    assert mre.absence_problems(reading) == []
    # lo citado del residente no se vigila: unas palabras suyas que digan «mi lectura fue incorrecta» son suyas
    event = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 10,
             "learner_input": "Give oxygen.", "text_source": ct.PAGE_TEXT,
             "submission": {"entry_point": "free_text", "id": "t0", "written_at_min": 0},
             "reasoning": {"problem_representation": "mi lectura inicial fue incorrecta y el manejo, inadecuado",
                           "slot_provenance": {"problem_representation": rp.STATED}},
             "state_before": {"observable": {"sbp": 100}}, "state_after": {"observable": {"sbp": 110}}}
    assert mre.absence_problems(mre.read(ct.read([event]))) == []


@pytest.mark.parametrize("set_id", IDS)
def test_j2_the_formative_reading_says_only_what_the_closed_table_says(set_id):
    feedback = mre.formative_reading(READINGS[set_id])
    assert mre.says_problems(feedback) == []
    assert [cycle["cycle"] for cycle in feedback["cycles"]] == [1, 2]
    for cycle in feedback["cycles"]:
        assert set(mre.VERBS) <= set(cycle), "los tres verbos del encargo son los tres bloques"
        for verb in mre.VERBS:
            for item in cycle[verb]["readings"]:
                assert item["says"] in set(mre.SAYS.values())
                assert item["meaning_in_the_repositorys_words"] in set(cb.STATE_MEANING.values())
    assert feedback["offered_to_anyone"] is False


def test_j2_control_a_sentence_outside_the_closed_table_is_caught():
    feedback = mre.formative_reading(READINGS[e2e.EDEMA.id])
    feedback["cycles"][0][mre.CHECKS]["readings"][0]["says"] = "lo hiciste bien"
    assert any(item["problem"].startswith("una frase de estado") for item in mre.says_problems(feedback))


@pytest.mark.parametrize("set_id", IDS)
def test_j3_the_formative_reading_carries_no_total(set_id):
    feedback = mre.formative_reading(READINGS[set_id])
    assert e2e.total_problems(feedback) == []
    for key in ("states", "shapes"):
        assert key not in feedback, "los conteos técnicos no viajan en la lectura que leería una persona"


def test_j3_control_a_total_is_caught_when_it_is_a_number_and_not_when_it_is_a_word():
    feedback = mre.formative_reading(READINGS[e2e.EDEMA.id])
    feedback["puntaje_del_ciclo"] = 3
    assert e2e.total_problems(feedback) == [{"path": "puntaje_del_ciclo", "value": 3}]
    del feedback["puntaje_del_ciclo"]
    feedback["nota_sobre_el_total"] = "aquí no hay ninguno"
    assert e2e.total_problems(feedback) == []


def test_j4_the_reading_is_not_offered_while_the_framework_is_not_approved():
    import curricular_registry as cr
    programme = cr.emergency_medicine()
    assert cr.may_be_read_formatively(programme) is False
    with pytest.raises(mre.ReasoningEvidenceError) as raised:
        mre.formative_reading(READINGS[e2e.EDEMA.id], programme=programme, offer=True)
    assert cr.approval_of(programme) in str(raised.value)
    # El control en la otra dirección, para que la compuerta no sea decorativa: la aprobación se construye AQUÍ,
    # en memoria, como ya hace el control del eslabón 7 de la cadena. No se aprueba ningún marco: nada se guarda.
    # 2026-12-22 (FD-CURR4-05, cierra `TD-251`): una aprobación se honra sólo CON la decisión que la concede, así
    # que el programa hipotético la lleva. El campo solo ya no basta, y eso se mide dos líneas más abajo.
    claim = {**programme, "approval": cr.APPROVED_FOR_FORMATIVE_READING}
    assert cr.approval_of(claim) == cr.NOT_APPROVED, "un campo no es una decisión"
    hypothetical = {**claim, "approval_decision": {
        "decision_id": "HYPOTHETICAL", "decided_on": "2026-12-22", "decided_by": "esta prueba",
        "scope": programme["program_id"], "grants": cr.APPROVED_FOR_FORMATIVE_READING,
        "evidence": {"program_id": programme["program_id"], "audience": "nadie: es una medición",
                     "when_it_is_shown": "nunca"}}}
    assert cr.may_be_read_formatively(hypothetical) is True
    offered = mre.formative_reading(READINGS[e2e.EDEMA.id], programme=hypothetical, offer=True)
    assert offered["offered_to_anyone"] is True
    assert offered["framework_approval"] == cr.APPROVED_FOR_FORMATIVE_READING
    assert mre.says_problems(offered) == [] and e2e.total_problems(offered) == []
    # y el marco real sigue sin aprobación después de todo esto
    assert cr.may_be_read_formatively(cr.emergency_medicine()) is False
    assert cr.may_assess_competence(cr.emergency_medicine()) is False


def test_j5_the_reflection_after_the_encounter_is_a_separate_source():
    record = {"payload": {"session": {"precomparison_decision_review": {
        "decision_1": {"working_model_update": "x", "priority_trigger": "y",
                       "alternative_action": "z", "expected_response_reassessment": "w"}}}}}
    reading = mre.read(TRACES[e2e.EDEMA.id], record=record)
    assert reading["reflection"]["source"] == cb.AFTER_THE_ENCOUNTER
    assert reading["reflection"]["present"] is True
    # y no entra en ninguna evidencia del encuentro
    quoted = [item["quoted"] for cycle in reading["cycles"]
              for item in cycle["prospective_evidence"] + cycle["retrospective_evidence"]]
    assert all("working_model_update" not in str(text) for text in quoted)
    assert mre.read(TRACES[e2e.EDEMA.id])["reflection"] is None


# == determinismo, atadura a la evidencia y aislamiento ============================================================
@pytest.mark.parametrize("set_id", IDS)
def test_r1_the_reading_reproduces_byte_for_byte_and_is_bound_to_its_trace(set_id):
    reading, trace = READINGS[set_id], TRACES[set_id]
    assert mre.reproduces(reading, trace) is True
    assert mre.reads_the_same_trace(reading, trace) is True
    assert reading["reading_digest"] and reading["trace"]["events_digest"]


def test_r1_control_an_altered_event_is_no_longer_the_evidence_of_this_reading():
    chain_set = e2e.EDEMA
    events = [dict(event) for event in PLAYED[chain_set.id]["events"]]
    events[0] = {**events[0], "learner_input": events[0]["learner_input"] + " "}
    altered = e2e.trace_of({**PLAYED[chain_set.id], "events": events}, chain_set)
    assert mre.reads_the_same_trace(READINGS[chain_set.id], altered) is False
    assert mre.read(altered)["reading_digest"] != READINGS[chain_set.id]["reading_digest"]


def test_r2_the_report_covers_both_sets_and_is_deterministic():
    first, second = mre.report(), mre.report()
    assert ct.canonical(first) == ct.canonical(second)
    assert [item["set"] for item in first["sets"]] == IDS
    for measured in first["sets"]:
        guards = measured["guards"]
        assert guards["temporal_problems"] == 0
        assert guards["temporal_problems_when_conflated"] > 0
        assert guards["absence_problems"] == 0 and guards["says_problems"] == 0
        assert guards["reads_the_same_trace"] is True and guards["reproduces"] is True
        assert measured["cycles"] == 2 and measured["turns"] == 2
    assert first["approval"] == mre.PROPOSED


def test_r3_a_trace_with_a_structural_problem_is_refused_and_not_read_around():
    with pytest.raises(mre.ReasoningEvidenceError):
        mre.read({"schema": ct.SCHEMA, "steps": [{"n": 1, "priority": {"value": "x", "provenance": "INVENTED"}}]})


def test_r4_nothing_of_the_application_imports_this_line_and_no_model_is_called():
    importers = []
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        if any(_re.search(rf"\b(?:import|from)\s+{name}\b", text) for name in MODULES):
            importers.append(path.name)
    assert importers == [], f"un módulo de la aplicación importa esta línea: {importers}"
    for name in MODULES:
        tree = ast.parse((ROOT / f"{name}.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        assert not [item for item in imported if item.split(".")[0] == "clinical_core"], \
            f"{name} importa el núcleo común"
        for forbidden in ("anthropic", "openai", "ai_client", "ai_analysis", "ai_interpreter", "llm"):
            assert not [item for item in imported if forbidden in item.lower()], f"{name} importa {forbidden}"


def test_r5_neither_module_is_an_application_module():
    """Por lo mismo que la línea anterior: un módulo raíz sin prefijo movería un conteo que un registro sella."""
    import test_tone_pathway_analysis as tp
    modules = tp.application_modules()
    for name in MODULES:
        assert f"{name}.py" not in modules


def test_r6_the_reading_writes_no_physiology_of_its_own():
    """La afirmación «esta capa sólo lee» se mide: su código no nombra ni uno de los catorce campos como literal."""
    import trace_phase0
    text = (ROOT / "test_reasoning_evidence.py").read_text(encoding="utf-8")
    tree = ast.parse(text)
    literals = {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)
                and isinstance(node.value, str)}
    named = sorted(field for field in trace_phase0._VISIBLE if field in literals)
    # los únicos campos que el módulo nombra son los del LÉXICO declarado y las tres presiones concretas
    allowed = {field for _, field in mre.VARIABLE_LEXICON} | set(mre.SPECIFIC_PRESSURE_FIELDS)
    assert set(named) <= allowed, sorted(set(named) - allowed)
    numbers = {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)
               and isinstance(node.value, (int, float)) and not isinstance(node.value, bool)}
    assert numbers <= {0, 1, 2, 4, 5, 6, 7, 20, 1e-9}, sorted(numbers)


def test_r7_the_line_claims_nothing_it_did_not_measure():
    for set_id in IDS:
        reading = READINGS[set_id]
        assert reading["approval"] == mre.PROPOSED
        assert reading["what_this_is_not"] and "no llega a ninguna pantalla" in reading["what_this_is_not"]
        assert set(reading["hard_rules"]) == {
            "a_prospective_statement_is_not_a_retrospective_comparison",
            "a_missing_record_is_not_a_missing_reasoning"}
        assert "no es una medida de nada" in reading["the_counts_are_not_a_score"]
        assert set(reading["limitation_classes"]) == set(mre.LIMITATION_CLASSES)
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
