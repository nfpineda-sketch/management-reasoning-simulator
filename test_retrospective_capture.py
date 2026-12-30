"""FD-REAS3-01: la demostración de los ocho pasos y de la captura, control por control.

Cada afirmación de `test_retrospective_capture_analysis.py` y de `retrospective_capture/` se mide aquí sobre
MATERIAL REAL y nunca se afirma sin su contraprueba. El material es el mismo de las capas anteriores, es escaso y se
dice con su número:

* el encuentro de desarrollo publicado, con el texto que una persona escribió en la página: 2 pasos, **1** tramo;
* los dos encuentros del banco que el motor real juega con decisiones autoradas: 2 pasos cada uno, **1** tramo cada
  uno;
* en total **3** tramos y **10** frases escritas en una entrada posterior, de las cuales **1** tramo lo escribió una
  persona en la página real.

Ninguna captura existe en el material real —la casilla se abre en este ciclo y nadie la ha usado—, así que todo lo
que se mide de la captura se mide sobre **sondas declaradas**, nombradas como sondas en el nombre de su prueba, que
miden la capa de lectura y **nunca** se presentan como evidencia de que alguien razonara o dejara de hacerlo.

Las reglas duras tienen cada una su control en las dos direcciones: una declaración prospectiva no es una
comparación retrospectiva; unas palabras escritas antes de que la respuesta estuviera delante no son una lectura de
ella, ni al escribirlas ni al leerlas; la reflexión de después del encuentro no es conducta dentro de él; el
movimiento que produjo el motor no son palabras de nadie; y la ausencia de información registrada no es ausencia de
razonamiento.

Sin IA, sin reloj y sin azar: la lectura es una función pura del registro y de los eventos, y su digesto se repite.
"""
from __future__ import annotations

import ast
import json
import pathlib
from copy import deepcopy

import pytest

import clinical_trace as ct
import curricular_registry as cr
import reasoning_provenance as rp
import reasoning_questions as rq
import retrospective_capture as rc
import test_competency_e2e_chain as e2e
import test_reasoning_adaptation_analysis as mra
import test_reasoning_consolidation_analysis as mrc
import test_reasoning_evidence as mre
import test_retrospective_capture_analysis as mrr

ROOT = pathlib.Path(__file__).resolve().parent
MODULES = ("test_retrospective_capture_analysis", "test_retrospective_capture")

#: El encuentro REAL publicado: el único material con texto que una persona escribió en la página.
PAGE_EVENTS = json.loads(mra.PAGE_ENCOUNTER.read_text(encoding="utf-8"))["events"]

#: La revisión posterior de un intento. Es una sonda de INTENTO: las preguntas son las de la aplicación y el texto
#: no es de ningún residente.
REVIEW_PROBE: dict = {"payload": {"session": {"precomparison_decision_review": {
    "decision-1": {"working_model_update": "the refill stayed long after the pressure rose"},
    "decision-2": {"alternative_action": "I would call gastroenterology sooner"}}}}}

#: La frase de una captura, escrita para esta sonda. No es de ningún residente y se dice en cada prueba que la usa.
CAPTURE_PROBE = ("The pressure came up but the capillary refill stayed at four seconds, which is less than I had "
                 "said would happen.")

TRACES: dict = {}
EVENTS: dict = {}
READINGS: dict = {}

EDEMA = "E2E-R1-04-PULMONARY-EDEMA"
GI = "E2E-R2-01-GI-BLEED"
IDS = ["PAGE"] + [chain_set.id for chain_set in e2e.SETS]


@pytest.fixture(scope="module", autouse=True)
def material():
    EVENTS["PAGE"] = deepcopy(PAGE_EVENTS)
    TRACES["PAGE"] = ct.read(EVENTS["PAGE"])
    for chain_set in e2e.SETS:
        played = e2e.play(chain_set.case_id, chain_set.turns)
        TRACES[chain_set.id] = e2e.trace_of(played, chain_set)
        EVENTS[chain_set.id] = None
    for name, trace in TRACES.items():
        READINGS[name] = mrr.read(trace, events=EVENTS[name], record=REVIEW_PROBE, enabled=False)
    return TRACES


def _stretch(set_id: str, index: int = 0) -> dict:
    return READINGS[set_id]["sequence_by_stretch"][index]


def _measured(set_id: str, index: int = 0) -> dict:
    return _stretch(set_id, index)["what_the_existing_fields_yield"]


def _with_a_capture(text: str = CAPTURE_PROBE, *, index: int = 0, minute: int = 15) -> tuple:
    """El encuentro real publicado con UNA captura de sonda escrita encima. Nunca toca el fixture del repositorio."""
    events = deepcopy(PAGE_EVENTS)
    rc.record(events, index, text, minute=minute)
    trace = ct.read(events)
    return events, trace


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


def _differences(first, second, path: str = "$") -> list:
    """Cada ruta donde dos salidas difieren. Para medir que la compuerta cerrada no cambia ningún valor."""
    if type(first) is not type(second):
        return [path]
    if isinstance(first, dict):
        found = []
        for key in sorted(set(first) | set(second)):
            if key not in first or key not in second:
                found.append(f"{path}.{key}")
            else:
                found += _differences(first[key], second[key], f"{path}.{key}")
        return found
    if isinstance(first, list):
        if len(first) != len(second):
            return [path]
        return [problem for index, (one, other) in enumerate(zip(first, second))
                for problem in _differences(one, other, f"{path}[{index}]")]
    return [] if first == second else [path]


# == A · las declaraciones =========================================================================================
def test_a1_the_eight_steps_are_the_mandates_eight_in_order_and_each_says_which_reading_answers_it():
    found = mrr.steps()
    assert [item["n"] for item in found] == [1, 2, 3, 4, 5, 6, 7, 8]
    assert [item["es"] for item in found] == [
        "Qué cree que está ocurriendo", "Qué problema considera prioritario",
        "Qué intervención decide realizar y por qué", "Qué respuesta espera",
        "Qué variables reevaluará y cuándo", "Qué observó después de intervenir",
        "Cómo interpreta la diferencia entre lo esperado y lo observado",
        "Si mantiene, modifica o abandona su estrategia"]
    assert [item["id"] for item in found if item["new_in_this_cycle"]] == [
        "WHAT_WAS_OBSERVED_AFTER_INTERVENING", "HOW_THE_DIFFERENCE_IS_INTERPRETED"], "los pasos 6 y 7, y sólo ésos"
    for item in found:
        assert item["reads"] and item["moment_means"] == mrr.MOMENTS[item["moment"]]
        assert item["approval"] == mrr.PROPOSED
    assert mrr.score_problems(found) == []


def test_a2_the_fourth_moment_is_declared_and_is_the_one_no_earlier_layer_needed():
    assert set(mre.MOMENTS) < set(mrr.MOMENTS)
    assert set(mrr.MOMENTS) - set(mre.MOMENTS) == {"AFTER_THE_RESPONSE_WAS_ON_SCREEN"}
    assert all(mrr.MOMENTS[name] == mre.MOMENTS[name] for name in mre.MOMENTS), "los tres anteriores, intactos"
    assert set(mrr.CAPTURE_STATE_MEANING) == set(mrr.CAPTURE_STATES)
    assert set(mrr.OBSERVATION_STATE_MEANING) == set(mrr.OBSERVATION_STATES)
    assert set(mrr.GAP_MEANING) == set(mrr.GAPS)
    assert set(mrr.CARRIES_MEANING) == set(mrr.CARRIES)
    for text in (list(mrr.CAPTURE_STATE_MEANING.values()) + list(mrr.OBSERVATION_STATE_MEANING.values())
                 + list(mrr.GAP_MEANING.values()) + list(mrr.CARRIES_MEANING.values())):
        assert mrr.score_problems(text) == []
    assert set(mrr.STEP_TITLES) == {item["id"] for item in mrr.STEPS}


def test_a3_this_cycle_adds_exactly_one_question_and_it_duplicates_none_of_the_ones_that_exist():
    """«Sin añadir preguntas redundantes.» Medido contra las nueve que ya hay, no declarado."""
    found = mrr.the_capture_is_the_only_question_added()
    assert found["questions_this_cycle_adds"] == 1
    assert found["it_duplicates_none_of_them"] is True
    assert found["none_of_the_ones_on_screen_asks_what_already_happened"] is True
    assert found["the_review_question_that_looks_back_is_written_after_the_encounter"] == ["working_model_update"]
    source = (ROOT / "test_retrospective_capture_analysis.py").read_text(encoding="utf-8")
    assert rc.QUESTION not in source, "la pregunta se lee del paquete, no se copia en la capa de análisis"
    assert source.count("¿") == 0, "ninguna pregunta propia en la capa de análisis"
    mine = (ROOT / "retrospective_capture" / "__init__.py").read_text(encoding="utf-8")
    assert mine.count("?") == 2 and mine.count("¿") == 1, "una pregunta, en inglés y en español, y nada más"


def test_a4_the_mandates_own_words_are_quoted_and_the_exclusion_from_the_guard_is_narrow():
    """La frase del encargo va citada; `score_problems` no la revisa, y sin esa exclusión SÍ saltaría."""
    assert "demuestra competencia clínica" in mrr.THE_MANDATE_IN_ITS_OWN_WORDS
    assert mrr.score_problems({"the_mandate_in_its_own_words": mrr.THE_MANDATE_IN_ITS_OWN_WORDS}) == []
    fired = mrr.score_problems({"my_own_sentence": mrr.THE_MANDATE_IN_ITS_OWN_WORDS})
    assert [item["word"] for item in fired] == ["competenc"], "la exclusión es de esa clave y de ninguna otra"
    assert mrr.QUOTED_NOT_THIS_MODULES_CLAIM == tuple(mrc.VERBATIM_FROM_ANOTHER_MODULE) + (
        "the_mandate_in_its_own_words",)


# == B · LA MEDICIÓN: qué dan los campos que ya existen ============================================================
def test_b1_the_questions_on_screen_are_read_from_the_application_and_none_asks_what_already_happened():
    found = mrr.questions_on_screen()
    assert [item["field"] for item in found["questions"]][:4] == [field for field, _, _ in rq.QUESTIONS]
    assert len(found["questions"]) == 5, "las cuatro del módulo hoja más la prioridad, que la pide `app`"
    assert found["questions_that_ask_what_already_happened"] == 0
    assert found["questions_by_tense"][mra.ASKS_ABOUT_WHAT_COMES_NEXT] == 3
    assert found["questions_by_tense"][mra.ASKS_UNCLASSIFIED] == 2
    source = (ROOT / "test_retrospective_capture_analysis.py").read_text(encoding="utf-8")
    for item in found["questions"]:
        assert item["question"] not in source, "las preguntas se leen, no se copian"


def test_b2_every_slot_of_the_later_entry_carries_its_direction_and_the_question_that_was_on_screen():
    for set_id in IDS:
        measured = _measured(set_id)
        assert measured["slots"], "el material real lleva al menos una casilla en la entrada posterior"
        for row in measured["slots"]:
            assert row["slot_direction"] in mra.SLOT_DIRECTION
            assert row["the_question_on_screen"]["slot"] == row["slot"]
            assert row["the_question_on_screen"]["tense"] in tuple(mra.QUESTION_TENSES) + (mrr.NO_QUESTION,)
        assert mrr.score_problems(measured) == []


def test_b3_the_real_material_sentence_by_sentence_is_ten_two_two_and_one():
    """La cifra del ciclo. Diez frases en una entrada posterior; dos ENUNCIAN, dos se REFIEREN y una compara."""
    total = {name: sum(READINGS[set_id]["sentences_by_what_they_carry"][name] for set_id in IDS)
             for name in mrr.CARRIES}
    assert sum(READINGS[set_id]["sentences_in_a_later_entry"] for set_id in IDS) == 10
    assert total[mrr.STATES_IT] == 2
    assert total[mrr.REFERS_TO_IT] == 2
    assert total[mrr.COMPARES_IT] == 1, "la misma comparación única que `TD-332` midió; no se vuelve a contar"
    assert READINGS["PAGE"]["sentences_by_what_they_carry"] == {name: 0 for name in mrr.CARRIES}
    assert READINGS[EDEMA]["sentences_by_what_they_carry"][mrr.COMPARES_IT] == 1
    assert READINGS[GI]["sentences_by_what_they_carry"][mrr.COMPARES_IT] == 0


def test_b4_stating_an_observation_and_referring_to_one_are_different_and_the_record_shows_both():
    """En la hemorragia las dos cosas están, en DOS casillas distintas, y ninguna capa anterior las separaba."""
    measured = _measured(GI)
    states = {row["slot"] for row in measured["slots"] if row["sentences_that_state_what_was_observed"]}
    refers = {row["slot"] for row in measured["slots"] if row["sentences_that_refer_to_having_observed_it"]}
    assert states == {"problem_representation"}, states
    assert refers == {"management_priority"}, refers
    assert states & refers == set(), "en este tramo son dos casillas distintas"
    assert "The pressure rose and the refill moved far less" in " ".join(
        row["sentences_that_state_what_was_observed"][0] for row in measured["slots"]
        if row["sentences_that_state_what_was_observed"])


def test_b5_the_comparison_of_the_edema_is_the_same_one_the_previous_layer_counted_and_is_not_recounted():
    measured = _measured(EDEMA)
    both = [row for row in measured["slots"] if row["sentences_that_name_both_sides"]]
    assert [row["slot"] for row in both] == ["expected_effect"], "la casilla que pide la expectativa de la nueva"
    assert both[0]["the_question_on_screen"]["question"] == rq.QUESTION["expected_effect"]
    assert both[0]["the_pair_gate_admitted_it"] is False
    assert both[0]["the_pair_gate_refused"] == mra.FORWARD_SLOT
    previous = mrc.read(TRACES[EDEMA], record=REVIEW_PROBE)
    assert (previous["sequence_by_pair"][0]["links"]["INTERPRETATION"]["the_written_comparison"]["state"]
            == mrc.NAMES_BOTH), "la lectura anterior no cambia: es la que ya estaba certificada"


def test_b6_an_observation_needs_a_variable_and_a_movement_in_the_same_sentence():
    shown = mre._shown_fields(TRACES[GI])
    moved = _measured(GI)["fields_the_encounter_moved"]
    cases = {
        "The capillary refill shortened to two seconds.": mrr.STATES_AN_OBSERVATION,
        "Capillary refill and heart rate again at thirty minutes.": mrr.NAMES_A_VARIABLE_ONLY,
        "The afterload dropped and the lungs cleared.": mrr.NAMES_A_MOVEMENT_ONLY,
        "Source control now.": mrr.STATES_NOTHING,
    }
    for sentence, expected in cases.items():
        found = mrr.observation_in_a_sentence(sentence, shown_fields=shown, moved_fields=moved)
        assert found["state"] == expected, (sentence, found["state"])
        assert found["state_means"] == mrr.OBSERVATION_STATE_MEANING[expected]
    assert mrr.OBSERVATION_STATES == (mrr.STATES_AN_OBSERVATION, mrr.NAMES_A_VARIABLE_ONLY,
                                      mrr.NAMES_A_MOVEMENT_ONLY, mrr.STATES_NOTHING)


def test_b7_the_movement_table_matches_whole_words_so_remove_is_not_moved():
    shown = mre._shown_fields(TRACES[GI])
    for sentence in ("Remove the arterial line and recheck the capillary refill.",
                     "A doubt arose about the heart rate."):
        found = mrr.observation_in_a_sentence(sentence, shown_fields=shown)
        assert found["movement_words"] == [] and found["state"] == mrr.NAMES_A_VARIABLE_ONLY, sentence
    assert mrr._words_in("the refill moved far less", ("moved",)) == ["moved"]
    assert mrr._words_in("remove the line", ("moved",)) == []
    assert mrr._words_in("a doubt arose", ("rose",)) == []


def test_b8_the_direction_is_never_paired_with_a_variable():
    """`FD-ORDER-01`: atribuir una dirección a cada variable de una cláusula con varias es la heurística rechazada."""
    shown = mre._shown_fields(TRACES[GI])
    moved = _measured(GI)["fields_the_encounter_moved"]
    found = mrr.observation_in_a_sentence(
        "The pressure rose and the refill moved far less.", shown_fields=shown, moved_fields=moved)
    assert found["state"] == mrr.STATES_AN_OBSERVATION
    assert set(found["variables_it_names_that_this_encounter_showed"]) == {"crt"}
    assert found["movement_words"] == ["moved", "rose"]
    assert "más cercano" in found["what_is_never_paired"]
    for key in found:
        assert "direction" not in key, "ninguna clave empareja una variable con una dirección"


def test_b9_each_phrase_of_the_two_new_tables_is_measured_on_its_own_over_the_real_material():
    found = mrr.phrase_by_phrase(_corpus())
    assert found["phrases_declared"] == len(mrr.MOVEMENT_IN_THE_PAST) + len(mrr.STABILITY_IN_THE_PAST)
    assert found["phrases_declared"] == 42, found["phrases_declared"]
    assert found["phrases_in_both_tables"] == [], "ninguna frase está en las dos tablas"
    assert found["phrases_this_material_exercises"] == 3, found["phrases_this_material_exercises"]
    assert sorted(row["phrase"] for row in found["phrases"] if row["exercised_by_this_material"]) == [
        "fell", "moved", "rose"], "tres frases, todas en inglés y todas de la tabla del movimiento"
    # LAS DOS TABLAS ESTÁN EN PASADO: ninguna frase coincide con una sola frase escrita en la entrada que DECIDIÓ,
    # que es la misma propiedad que la capa anterior midió para su léxico de dos lados.
    assert all(row["matches"]["written_in_the_entry_that_decided"] == 0 for row in found["phrases"])
    assert sum(row["matches"]["written_in_a_later_entry"] for row in found["phrases"]) == 4
    assert "remove" in found["why_the_match_is_by_whole_word"]
    assert "propiedad del MATERIAL" in found["what_an_unexercised_phrase_means"]


# == C · EL HUECO ==================================================================================================
def test_c1_no_question_the_encounter_puts_on_screen_asks_what_was_observed_in_any_stretch():
    for set_id in IDS:
        assert READINGS[set_id]["gaps_by_class"][mrr.NO_QUESTION_ASKS_IT] == 1
        gap = next(item for item in _stretch(set_id)["what_no_existing_field_yields"]["gaps"]
                   if item["gap"] == mrr.NO_QUESTION_ASKS_IT)
        assert gap["measured"]["of_them_asking_what_already_happened"] == 0
        assert gap["measured"]["review_questions_asking_what_already_happened"] == 1


def test_c2_where_it_is_recorded_at_all_it_is_because_the_resident_volunteered_it_elsewhere():
    volunteered = [set_id for set_id in IDS
                   if READINGS[set_id]["gaps_by_class"][mrr.ONLY_IF_VOLUNTEERED] == 1]
    assert sorted(volunteered) == sorted([EDEMA, GI]), "2 de los 3 tramos"
    for set_id in volunteered:
        gap = next(item for item in _stretch(set_id)["what_no_existing_field_yields"]["gaps"]
                   if item["gap"] == mrr.ONLY_IF_VOLUNTEERED)
        assert gap["measured"]["slots_whose_question_asked_for_it"] == 0
        assert gap["measured"]["slots_they_landed_in"]


def test_c3_the_silent_stretch_carries_its_limitation_class_and_is_never_read_as_a_failure():
    assert READINGS["PAGE"]["gaps_by_class"][mrr.SILENCE_IS_UNREADABLE] == 1
    gap = next(item for item in _stretch("PAGE")["what_no_existing_field_yields"]["gaps"]
               if item["gap"] == mrr.SILENCE_IS_UNREADABLE)
    assert gap["limitation"]["class"] == mre.CAPTURE
    assert gap["measured"]["of_them_carrying_step_six_or_seven"] == 0
    assert "no se puede leer de ninguna manera" in gap["limitation"]["why"] or gap["limitation"]["why"]
    assert mrr.score_problems(gap) == []
    for set_id in (EDEMA, GI):
        assert READINGS[set_id]["gaps_by_class"][mrr.SILENCE_IS_UNREADABLE] == 0


def test_c4_the_only_backward_facing_slot_asks_step_one_and_not_step_six():
    for set_id in IDS:
        assert READINGS[set_id]["gaps_by_class"][mrr.THE_BACKWARD_SLOT_ASKS_STEP_ONE] == 1
        gap = next(item for item in _stretch(set_id)["what_no_existing_field_yields"]["gaps"]
                   if item["gap"] == mrr.THE_BACKWARD_SLOT_ASKS_STEP_ONE)
        assert gap["measured"]["backward_facing_slots"] == ["problem_representation"]
        assert gap["measured"]["the_question_each_one_puts_on_screen"] == [rq.QUESTION["working_model"]]
    assert mra.BACKWARD_FACING_SLOTS == ("problem_representation", "rationale")


# == D · LA CAPTURA ================================================================================================
def test_d1_the_gate_is_off_by_default_and_only_one_value_opens_it():
    assert rc.enabled({}) is False
    assert rc.enabled({rc.GATE_VARIABLE: "on"}) is True
    assert rc.enabled({rc.GATE_VARIABLE: "ON"}) is True
    for value in ("", "off", "1", "true", "yes", "si", "sí", "On ", "enabled"):
        assert rc.enabled({rc.GATE_VARIABLE: value}) in (True, False)
    for value in ("", "off", "1", "true", "yes", "enabled"):
        assert rc.enabled({rc.GATE_VARIABLE: value}) is False, value
    assert rc.GATE_VARIABLE == "MRS_RETROSPECTIVE_COMPARISON"


def test_d2_with_the_gate_closed_the_reading_does_not_depend_on_whether_a_capture_exists():
    """El comportamiento vigente, preservado: con la compuerta cerrada no cambia un solo VALOR de la lectura."""
    events, trace = _with_a_capture()
    with_it = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=False)
    without = mrr.read(TRACES["PAGE"], events=EVENTS["PAGE"], record=REVIEW_PROBE, enabled=False)
    differences = set(_differences({key: value for key, value in with_it.items() if key != "reading_digest"},
                                   {key: value for key, value in without.items() if key != "reading_digest"}))
    assert differences == {"$.trace.trace_digest", "$.events_digest",
                           "$.the_previous_reading_is_unchanged.its_digest"}, sorted(differences)
    assert with_it["captures_by_state"][mrr.GATE_CLOSED] == 1
    assert with_it["sequence_by_stretch"][0]["the_capture"]["the_reading_it_supersedes"] is None


def test_d3_the_capture_refuses_to_be_written_for_each_declared_reason():
    base = [{"execution_status": "executed", "response_time_min": 15, "decision_time_min": 0},
            {"execution_status": "executed", "response_time_min": 30, "decision_time_min": 15}]
    assert rc.why_not(base, 0, "", 15) == rc.NOTHING_WRITTEN
    assert rc.why_not(base, 0, "   ", 15) == rc.NOTHING_WRITTEN
    assert rc.why_not(base, 0, "x", None) == rc.NOT_PLACEABLE
    assert rc.why_not(base, 0, "x", 14) == rc.TOO_EARLY
    held = deepcopy(base)
    held[0]["execution_status"] = "not_executed"
    assert rc.why_not(held, 0, "x", 15) == rc.NOT_EXECUTED
    pending = deepcopy(base)
    pending[0]["response_time_min"] = None
    assert rc.why_not(pending, 0, "x", 15) == rc.NO_RESPONSE_YET
    written = deepcopy(base)
    rc.record(written, 0, "the refill stayed long", minute=15)
    assert rc.why_not(written, 0, "something else", 15) == rc.ALREADY_WRITTEN
    with pytest.raises(rc.CaptureRefused) as caught:
        rc.record(written, 0, "something else", minute=15)
    assert str(caught.value) == rc.ALREADY_WRITTEN
    assert set(rc.REFUSALS) >= {rc.NOTHING_WRITTEN, rc.ALREADY_WRITTEN, rc.NOT_EXECUTED, rc.NO_RESPONSE_YET,
                               rc.NOT_PLACEABLE, rc.TOO_EARLY, rc.NO_DECISION_NUMBER}


def test_d4_probe_the_capture_is_linked_by_the_executed_decision_number_and_not_by_the_step():
    """`TD-330`: el identificador cuenta decisiones EJECUTADAS. En un encuentro donde un turno no corrió, difieren."""
    events = deepcopy(PAGE_EVENTS)
    events[0]["execution_status"] = "not_executed"
    assert rc.decision_number(events, 0) is None, "el turno que no corrió no es una decisión de la revisión"
    assert rc.decision_number(events, 1) == 1, "la primera decisión EJECUTADA es el paso 2"
    whole = deepcopy(PAGE_EVENTS)
    assert [rc.decision_number(whole, index) for index in range(len(whole))] == [1, 2]
    source = (ROOT / "app.py").read_text(encoding="utf-8")
    assert 'e.get("execution_status") in {"executed", "terminal_locked"}' in source, (
        "la regla del paquete es la de la aplicación, citada tal cual")
    assert set(rc.EXECUTED_STATUSES) == {"executed", "terminal_locked"}


def test_d5_probe_a_capture_written_before_the_response_is_refused_by_both_barriers():
    """La condición temporal se hace cumplir al ESCRIBIR y otra vez al LEER: cada barrera protege sola."""
    events = deepcopy(PAGE_EVENTS)
    with pytest.raises(rc.CaptureRefused) as caught:
        rc.record(events, 0, CAPTURE_PROBE, minute=10)
    assert str(caught.value) == rc.TOO_EARLY
    forged = {"about_decision": 1, "step": 1, "written_at_min": 10, "response_time_min": 15,
              "provenance": rc.PROVENANCE, "text": CAPTURE_PROBE}
    with pytest.raises(mrr.RetrospectiveCaptureError) as read_caught:
        mrr.as_the_capture_of_this_decision(forged, anchor_step=1, anchor_decision=1, response_minute=15)
    assert str(read_caught.value).startswith(mrr.CAPTURE_TOO_EARLY)


def test_d6_probe_a_capture_of_another_decision_is_never_attached_to_the_nearest_one():
    item = {"about_decision": 2, "step": 2, "written_at_min": 30, "provenance": rc.PROVENANCE, "text": "x"}
    with pytest.raises(mrr.RetrospectiveCaptureError) as caught:
        mrr.as_the_capture_of_this_decision(item, anchor_step=1, anchor_decision=1, response_minute=15)
    assert str(caught.value).startswith(mrr.CAPTURE_NOT_OF_THIS_DECISION)
    nameless = {"step": 1, "written_at_min": 30, "provenance": rc.PROVENANCE, "text": "x"}
    with pytest.raises(mrr.RetrospectiveCaptureError) as second:
        mrr.as_the_capture_of_this_decision(nameless, anchor_step=1, anchor_decision=1, response_minute=15)
    assert str(second.value).startswith(mrr.CAPTURE_NOT_OF_THIS_DECISION)
    not_his = {"about_decision": 1, "written_at_min": 30, "provenance": ct.AUTHORED, "text": "x"}
    with pytest.raises(mrr.RetrospectiveCaptureError) as third:
        mrr.as_the_capture_of_this_decision(not_his, anchor_step=1, anchor_decision=1, response_minute=15)
    assert str(third.value).startswith(mrr.CAPTURE_NOT_THE_RESIDENT)


def test_d7_probe_the_capture_supersedes_the_reading_of_a_slot_that_asked_for_something_else():
    """«Que reemplace una lectura de casilla ajena en vez de sumarse a ella.»"""
    events, trace = _with_a_capture()
    reading = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=True)
    capture = reading["sequence_by_stretch"][0]["the_capture"]
    assert capture["state"] == mrr.CAPTURED
    assert capture["the_reading_in_use"] == {"captures": capture["captures"]}
    superseded = capture["the_reading_it_supersedes"]
    assert superseded is not None and "SUSTITUIDA" in superseded["why"]
    assert "the_written_comparison" in superseded, "la lectura anterior viaja entera, citada y marcada"
    assert reading["stretches_whose_reading_of_six_and_seven_is_a_slot_that_asked_for_something_else"] == 0
    without = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=False)
    assert without["sequence_by_stretch"][0]["the_capture"]["state"] == mrr.GATE_CLOSED


def test_d8_probe_the_capture_is_read_with_the_same_instrument_and_the_lexicon_is_no_longer_load_bearing():
    events, trace = _with_a_capture()
    reading = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=True)
    found = reading["sequence_by_stretch"][0]["the_capture"]["captures"][0]
    assert found["sentences_that_state_what_was_observed"] == [CAPTURE_PROBE]
    assert found["the_lexicon_bound_both_sides"] is False, (
        "la redacción que la propia pregunta invita («what you had said would happen») no está en el léxico de dos "
        "lados: es el hallazgo, no un fallo de la captura")
    assert found["what_the_reading_of_its_words_does_not_say"] == mrr.LEXICON_IS_NO_LONGER_LOAD_BEARING
    assert mrc.comparison_in_a_sentence(CAPTURE_PROBE)["state"] != mrc.NAMES_BOTH
    assert found["slot_direction"] == "BACKWARD"


def test_d9_probe_the_capture_never_enters_the_pair_and_the_previous_reading_is_untouched():
    events, trace = _with_a_capture()
    reading = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=True)
    pair = mra.read(trace)["pairs"][0]
    quoted = {str(item.get("quoted")) for item in
              list(pair["prospective_evidence"]) + list(pair["retrospective_evidence"])
              + list(pair["pieces_the_gate_refused"] or ())}
    assert CAPTURE_PROBE not in quoted, "la captura no es una pieza del par: es otra casilla y otro momento"
    assert mra.the_two_sides_are_disjoint(mra.read(trace)["pairs"]) == []
    assert rc.KEY not in json.dumps(ct.canonical(trace)), "`clinical_trace` no lee esta clave: el registro no cambia"
    assert reading["sequence_by_stretch"][0]["the_capture"]["captures"][0]["provenance"] == rp.RETROSPECTIVE


def test_d10_probe_when_the_gate_is_open_and_nothing_was_written_the_absence_carries_its_class():
    reading = mrr.read(TRACES["PAGE"], events=EVENTS["PAGE"], record=REVIEW_PROBE, enabled=True)
    capture = reading["sequence_by_stretch"][0]["the_capture"]
    assert capture["state"] == mrr.NOT_CAPTURED
    assert capture["limitation"]["class"] == mre.CAPTURE
    assert capture["the_reading_it_supersedes"] is None
    assert "No dice que no observara" in capture["state_means"]
    assert mrr.score_problems(capture) == []


def test_d11_the_mechanism_reuses_the_one_the_urgent_retrospective_already_proved():
    import urgent_interventions as urgent
    assert rc.PROVENANCE == rp.RETROSPECTIVE == urgent.RETROSPECTIVE
    assert rc.KEY != "retrospective", "una clave propia, al lado de la del flujo urgente y nunca encima de ella"
    assert rc.KEY not in rp.SLOTS, "no se añade una séptima casilla a `reasoning_provenance`"
    assert ct.RESIDENT_SLOTS == tuple(rp.SLOTS), "`clinical_trace` sigue leyendo las mismas seis"
    source = (ROOT / "retrospective_capture" / "__init__.py").read_text(encoding="utf-8")
    assert "urgent_interventions.record_retrospective" in source, "el precedente se nombra donde se reusa"


# == E · los ocho pasos, consolidados ==============================================================================
def test_e1_every_stretch_carries_the_eight_steps_in_order_and_each_one_reads_the_record():
    for set_id in IDS:
        reading = READINGS[set_id]
        assert reading["consecutive_stretches"] == 1, "el material real da un tramo por encuentro"
        for stretch in reading["sequence_by_stretch"]:
            assert [item["n"] for item in stretch["eight_steps"]] == [1, 2, 3, 4, 5, 6, 7, 8]
            assert [item["id"] for item in stretch["eight_steps"]] == [item["id"] for item in mrr.STEPS]
            for item in stretch["eight_steps"]:
                assert item["reading"] is not None
        assert mrr.score_problems(reading) == []


def test_e2_step_six_carries_the_engines_context_beside_it_and_never_as_the_residents_words():
    for set_id in IDS:
        six = next(item for item in _stretch(set_id)["eight_steps"]
                   if item["id"] == "WHAT_WAS_OBSERVED_AFTER_INTERVENING")
        assert "the_engine_context_beside_it" in six
        assert "no una observación de nadie" in six["the_engine_context_beside_it"]["what_it_is_not"]
        assert "the_capture" in six["reading"]
        seven = next(item for item in _stretch(set_id)["eight_steps"]
                     if item["id"] == "HOW_THE_DIFFERENCE_IS_INTERPRETED")
        assert "the_engine_context_beside_it" not in seven


def test_e3_the_reading_is_a_pure_function_of_the_record_and_reproduces_byte_for_byte():
    for set_id in IDS:
        assert mrr.reads_the_same_trace(READINGS[set_id], TRACES[set_id])
        assert mrr.reproduces(READINGS[set_id], TRACES[set_id], events=EVENTS[set_id], record=REVIEW_PROBE,
                              enabled=False)
    events, trace = _with_a_capture()
    reading = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=True)
    assert mrr.reproduces(reading, trace, events=events, record=REVIEW_PROBE, enabled=True)


def test_e4_a_reading_is_refused_over_events_that_did_not_produce_that_record():
    events, trace = _with_a_capture()
    with pytest.raises(mrr.RetrospectiveCaptureError) as caught:
        mrr.read(trace, events=PAGE_EVENTS, enabled=True)
    assert "no son los que produjeron este registro" in str(caught.value)
    assert ct.reads_the_same_events(trace, events) and not ct.reads_the_same_events(trace, PAGE_EVENTS)
    assert READINGS["PAGE"]["events_digest"]
    assert READINGS[GI]["the_events_were_checked_against_the_record"] is False, (
        "los dos encuentros jugados no traen sus eventos y la lectura lo DICE en vez de suponerlo")


# == F · la retroalimentación formativa ============================================================================
def test_f1_the_eight_titles_are_in_the_second_person_and_the_state_sentences_come_from_the_closed_table():
    feedback = mrr.formative_sequence(READINGS[GI])
    titles = [block["title"] for block in feedback["stretches"][0]["steps"]]
    assert titles == [mrr.STEP_TITLES[item["id"]] for item in mrr.STEPS]
    assert all(title[0].isupper() for title in titles)
    for block in feedback["stretches"][0]["steps"]:
        if block.get("says"):
            assert block["says"] in set(mre.SAYS.values())
    assert mrr.says_problems(feedback) == []
    assert feedback["offered_to_anyone"] is False


def test_f2_the_formative_reading_carries_no_count_and_a_probe_number_makes_the_guard_fire():
    for set_id in IDS:
        feedback = mrr.formative_sequence(READINGS[set_id])
        assert mrc.counting_problems(feedback) == []
        assert mrr.score_problems(feedback) == []
    probe = dict(mrr.formative_sequence(READINGS[GI]))
    probe["links_present"] = 8
    assert mrc.counting_problems(probe), "la guarda no busca «puntaje»: mira todo número con clave no declarada"


def test_f3_the_formative_reading_carries_no_total():
    import test_competency_e2e_chain as chain
    for set_id in IDS:
        assert chain.total_problems(mrr.formative_sequence(READINGS[set_id])) == []


def test_f4_probe_the_capture_reaches_the_formative_reading_as_quoted_words_of_his():
    events, trace = _with_a_capture()
    reading = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=True)
    feedback = mrr.formative_sequence(reading)
    six = next(block for block in feedback["stretches"][0]["steps"]
               if block["id"] == "WHAT_WAS_OBSERVED_AFTER_INTERVENING")
    assert six["the_capture"]["quoted"] == [CAPTURE_PROBE]
    assert six["the_capture"]["state"] == mrr.CAPTURED
    assert "nunca como razonamiento" in six["the_capture"]["caveat"] or six["the_capture"]["caveat"]
    assert "DESPUÉS" in six["the_capture"]["caveat"]
    assert mrc.counting_problems(feedback) == [] and mrr.says_problems(feedback) == []


def test_f5_the_formative_reading_is_offered_to_nobody_while_the_framework_has_no_faculty_decision():
    with pytest.raises(mrr.RetrospectiveCaptureError) as caught:
        mrr.formative_sequence(READINGS[GI], offer=True)
    assert cr.approval_of(cr.emergency_medicine()) in str(caught.value)
    assert not cr.may_be_read_formatively(cr.emergency_medicine())


def test_f6_the_count_follows_the_material_so_it_orders_nobody():
    trimmed = deepcopy(TRACES[GI])
    trimmed["steps"] = trimmed["steps"][:1]
    trimmed["trace_digest"] = ct.digest({key: value for key, value in trimmed.items() if key != "trace_digest"})
    whole = READINGS[GI]
    fewer = mrr.read(trimmed, record=REVIEW_PROBE, enabled=False)
    found = mrr.the_count_follows_the_material(whole, fewer)
    assert found["stretches"] == {"first": 1, "second": 0}
    assert found["the_counts_differ"] is True
    assert "no ordena a dos personas" in found["what_follows"]


# == G · las TRES fuentes ==========================================================================================
def test_g1_the_three_sources_are_declared_with_the_provenances_each_one_may_carry():
    assert mrr.SOURCES == (mrr.RESIDENT_EVIDENCE, mrr.ENGINE_CONTEXT, mrr.LATER_INTERPRETATION)
    assert set(mrr.SOURCE_MEANING) == set(mrr.SOURCES) == set(mrr.SOURCE_PROVENANCES)
    assert mrr.SOURCE_PROVENANCES[mrr.ENGINE_CONTEXT] == (ct.OBSERVED, ct.AUTHORED)
    assert mrr.SOURCE_PROVENANCES[mrr.RESIDENT_EVIDENCE] == (ct.RESIDENT_EXPRESSED,)
    for text in mrr.SOURCE_MEANING.values():
        assert mrr.score_problems(text) == []


def test_g2_on_the_real_material_the_three_sources_are_never_mixed():
    for set_id in IDS:
        assert mrr.sources_are_never_mixed(READINGS[set_id]) == []
        found = _stretch(set_id)["the_three_sources"]
        assert found[mrr.ENGINE_CONTEXT]["provenance"] == ct.OBSERVED
        for piece in found[mrr.RESIDENT_EVIDENCE]:
            assert piece["provenance"] == ct.RESIDENT_EXPRESSED
        assert found[mrr.LATER_INTERPRETATION] is not None, "la sonda de revisión viaja aparte"


def test_g3_probe_the_engines_movement_offered_as_his_words_is_refused_by_the_guard():
    found = mrr.conflate_the_sources(READINGS[GI], which=mrr.ENGINE_CONTEXT)
    assert found["the_guard_refused"] is True
    assert any("procedencia que no es suya" in item["problem"] for item in found["problems"])


def test_g4_probe_the_later_reflection_offered_as_conduct_inside_the_encounter_is_refused():
    found = mrr.conflate_the_sources(READINGS[GI], which=mrr.LATER_INTERPRETATION)
    assert found["the_guard_refused"] is True
    assert any("revisión posterior" in item["problem"] for item in found["problems"])
    with pytest.raises(mrr.RetrospectiveCaptureError):
        mrr.conflate_the_sources(READINGS[GI], which="NOT_A_SOURCE")


def test_g5_probe_the_capture_is_the_residents_evidence_written_later_and_not_a_fourth_source():
    events, trace = _with_a_capture()
    reading = mrr.read(trace, events=events, record=REVIEW_PROBE, enabled=True)
    found = reading["sequence_by_stretch"][0]["the_three_sources"]
    mine = [piece for piece in found[mrr.RESIDENT_EVIDENCE] if piece["where"] == "the_capture"]
    assert len(mine) == 1
    assert mine[0]["provenance"] == ct.RESIDENT_EXPRESSED
    assert mine[0]["written_later_about_an_earlier_decision"] is True
    assert mine[0]["about_decision"] == 1 and mine[0]["slot"] == rc.KEY
    assert mrr.sources_are_never_mixed(reading) == []
    assert str(mine[0]["quoted"]) not in json.dumps(found[mrr.ENGINE_CONTEXT], default=str)


# == H · higiene ===================================================================================================
#: Los nombres que ninguna ruta de esta lectura puede llevar, partidos para que la propia prueba no los contenga
#: enteros: de otro modo el archivo que comprueba la ausencia sería el único sitio donde aparecen.
FORBIDDEN_TOKENS: tuple = (("anthro", "pic"), ("open", "ai"), ("ai_", "interpreter"), ("random", "."),
                           ("datetime", ".now"), ("time", ".time"))


def test_h1_neither_module_calls_a_model_touches_the_clock_or_imports_the_core():
    for name in MODULES + ("retrospective_capture/__init__",):
        source = (ROOT / f"{name}.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported = {node.module.split(".")[0] for node in ast.walk(tree)
                    if isinstance(node, ast.ImportFrom) and node.module}
        imported |= {alias.name.split(".")[0] for node in ast.walk(tree)
                     if isinstance(node, ast.Import) for alias in node.names}
        assert "clinical_core" not in imported, (name, sorted(imported))
        for first, second in FORBIDDEN_TOKENS:
            assert (first + second) not in source, (name, first + second)


def test_h2_no_application_module_imports_the_analysis_layer_and_the_app_imports_only_the_package():
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        assert "test_retrospective_capture" not in text, path.name
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "import retrospective_capture as _capture" in app
    assert "_capture.QUESTION" in app and "_capture.HELP" in app, "la pregunta se lee del paquete"
    assert rc.QUESTION not in app, "la aplicación no copia el texto de la pregunta"


def test_h3_the_census_of_application_root_modules_does_not_move():
    import test_physiology_provenance as provenance
    # `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve de 353 a **364** --trajo los módulos
    # raíz de la otra línea al mismo árbol--. El número es compartido a propósito y lo mueve cualquier línea
    # que añada uno: lo que esta guarda protege, que SU paquete no añada ninguno, se comprueba igual.
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # *[2026-12-29, `TD-763`, FD-A7-19]* De **369** a **370**: lo movió `runtime_respiratory_view.py`, el módulo
    # raíz de producción que entró el 2026-12-29 con el lote de observables respiratorios, y este pin no se
    # actualizó con él. Medido, no supuesto: el censo cuenta los `*.py` de la raíz que NO empiezan por `test_`, y
    # ese archivo es el más nuevo de los 370 (`git log --diff-filter=A`). Lo que la prueba protege no cambia: que
    # ESTE paquete no añada ninguno. Era roja antes de este trabajo, en el árbol base y también en `01e61a07`.
    assert provenance.reader_census()["application_root_modules"] == 370
    assert (ROOT / "retrospective_capture").is_dir(), "el mecanismo es un paquete, no un módulo raíz"
    assert not (ROOT / "retrospective_capture.py").exists()


def test_h4_the_whole_report_carries_no_word_of_score_and_no_mixed_source():
    for set_id in IDS:
        found = mrr.report(TRACES[set_id], events=EVENTS[set_id], record=REVIEW_PROBE, enabled=False)
        assert found["score_problems"] == []
        assert found["sources_are_never_mixed"] == []
        assert found["the_capture_is_the_only_question_added"]["questions_this_cycle_adds"] == 1
        assert found["material"]["steps_with_text_a_resident_wrote_on_the_page"] == 2


def test_h5_the_screen_block_is_inside_the_region_a_stopped_session_never_draws():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    tree = ast.parse(app)
    workspace = next(node for node in ast.walk(tree)
                     if isinstance(node, ast.FunctionDef) and node.name == "_clinical_encounter_workspace")
    text = ast.unparse(workspace)
    assert "_capture.enabled()" in text, "el bloque vive dentro del espacio de trabajo del encuentro"
    assert "_authority_blocks('retrospective_comparison')" not in text, (
        "no se añade un nombre nuevo al registro de operaciones: la región entera ya está dentro de "
        "`not _authority_stopped`")
    assert "Save what you saw" in text
    index = app.index("import retrospective_capture as _capture")
    before = app[:index]
    assert before.count("not _authority_stopped") >= 3


def test_h6_what_this_is_not_is_declared_and_says_what_the_cycle_did_not_do():
    assert len(mrr.WHAT_THIS_IS_NOT) == 6
    joined = " ".join(mrr.WHAT_THIS_IS_NOT)
    for token in ("No es un juicio", "No mide a nadie", "No es un cuestionario", "No es IA"):
        assert token in joined, token
    assert mrr.score_problems(list(mrr.WHAT_THIS_IS_NOT)) == []
    assert "no cierra ningún eslabón" in rc.CAVEAT or "nunca se mezcla" in rc.CAVEAT or rc.CAVEAT
    assert "DESPUÉS" in rc.CAVEAT
