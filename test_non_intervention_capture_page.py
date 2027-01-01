"""`TD-2700`: la tercera casilla en la PÁGINA REAL, con la compuerta cerrada y con la compuerta abierta.

LADO DE PRUEBA. La aplicación se conduce con el `AppTest` de Streamlit, igual que la conduce un residente y con el
mismo arnés que ya usan las pruebas de página de este repositorio (`test_phase3_pair_page`, y la de la casilla
anterior, `test_retrospective_capture_page`): sin autoridad, sin instantánea aprobada, sin almacén y sin red. Nada se
inyecta.

Tres afirmaciones, que son tres cosas distintas:

* **Con la compuerta cerrada la pantalla es la de siempre.** La variable `MRS_NON_INTERVENTION_CAPTURE` no está, y
  entonces la pregunta no existe: ni el desplegable, ni el botón, ni la casilla, ni nada escrito en el registro.
* **Con la compuerta abierta aparece UNA pregunta, y sólo donde hay una no-intervención de la que hablar.** No
  aparece tras una pregunta de historia ni tras una exploración —esos turnos obtuvieron información, y preguntar ahí
  atribuiría una decisión que el residente no tomó (`TD-2700`)—, y sí aparece tras el turno cuya única orden es una
  espera.
* **Lo que el residente escribe queda en el evento de ESE turno**, con el minuto en que lo escribió, su clase de
  ocasión y el origen de lo expresado al decidir. Nada más se mueve: ni el estado clínico, ni los eventos, ni el
  libro de órdenes, ni el razonamiento del turno.
"""
from __future__ import annotations

import hashlib
from copy import deepcopy

import non_intervention_capture as ni
import reasoning_provenance as rp
import test_phase3_pair_page as page

CASE = "gi_bleed_57m"
WAIT = "Wait 15 minutes."
ORDER = ("Give 1 L of crystalloid now. I think this is haemorrhagic shock from an upper gastrointestinal bleed; I "
         "am addressing the circulating volume first; I expect the capillary refill to shorten and the heart rate "
         "to fall; reassess capillary refill, heart rate and blood pressure in 15 minutes.")
ANSWER = "I decided to hold off on more fluid and watch the refill before transfusing."


def _digest(text: str) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


def _visible(at) -> str:
    """Todo lo que un residente puede LEER, incluidas las etiquetas de las casillas de texto: la pregunta ES una."""
    parts = [page._screen(at)]
    parts += [f"{item.label}={item.value}" for item in at.text_area]
    parts += [f"{item.label}={item.value}" for item in at.text_input]
    return "\n".join(parts)


def _boxes(at) -> list:
    return [item for item in at.text_area if str(item.label) == ni.QUESTION]


def _save_button(at) -> list:
    return [item for item in at.button if str(item.label) == "Save what you decided"]


def _send(at, text: str) -> None:
    page._mode(at, "Treat")
    next(item for item in at.text_area
         if str(item.label) == "Enter your clinical reasoning and/or actions").set_value(text)
    next(item for item in at.button if item.label == "Send").click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    if at.session_state["pending_reasoning"]:
        page._answer_the_gate(at)


def _play(monkeypatch, *, gate: bool) -> dict:
    """El mismo encuentro con la compuerta abierta o cerrada: una pregunta, una exploración y una espera."""
    if gate:
        monkeypatch.setenv(ni.GATE_VARIABLE, ni.GATE_ON)
    else:
        monkeypatch.delenv(ni.GATE_VARIABLE, raising=False)
    at = page._open(monkeypatch, CASE, shadow=False, dry=False)
    shots = {"arrival": _visible(at), "boxes_on_arrival": len(_boxes(at))}
    page._ask(at)
    shots["after_the_question"] = _visible(at)
    shots["boxes_after_the_question"] = len(_boxes(at))
    page._examine(at)
    shots["after_the_examination"] = _visible(at)
    shots["boxes_after_the_examination"] = len(_boxes(at))
    _send(at, WAIT)
    shots["after_the_wait"] = _visible(at)
    shots["boxes_after_the_wait"] = len(_boxes(at))
    shots["buttons_after_the_wait"] = len(_save_button(at))
    shots["at"] = at
    return shots


SHOTS = ("arrival", "after_the_question", "after_the_examination", "after_the_wait")


# == la compuerta cerrada ==========================================================================================
def test_p1_with_the_gate_closed_the_question_does_not_exist_on_the_page(monkeypatch):
    found = _play(monkeypatch, gate=False)
    assert found["boxes_on_arrival"] == 0
    assert found["boxes_after_the_question"] == 0
    assert found["boxes_after_the_examination"] == 0
    assert found["boxes_after_the_wait"] == 0
    assert found["buttons_after_the_wait"] == 0
    for shot in SHOTS:
        assert ni.QUESTION not in found[shot], shot
        assert "Save what you decided" not in found[shot], shot
    trace = found["at"].session_state["management_trace"]
    assert ni.captures(trace) == [], "con la compuerta cerrada no se escribe nada, ni aunque hubiera dónde"


# == la compuerta abierta ==========================================================================================
def test_p2_with_the_gate_open_it_appears_only_where_there_is_a_non_intervention_to_talk_about(monkeypatch):
    found = _play(monkeypatch, gate=True)
    assert found["boxes_on_arrival"] == 0, "en la llegada no ha pasado ningún turno"
    assert found["boxes_after_the_question"] == 0, (
        "una pregunta de historia obtuvo información: el residente SÍ actuó y la casilla no se ofrece")
    assert found["boxes_after_the_examination"] == 0, (
        "una exploración obtuvo información: la casilla tampoco se ofrece")
    assert found["boxes_after_the_wait"] == 1, "una, y sólo una, tras el turno cuya única orden fue una espera"
    assert found["buttons_after_the_wait"] == 1
    assert found["after_the_wait"].count(ni.QUESTION) == 1


def test_p3_the_only_difference_the_gate_makes_is_that_one_question(monkeypatch):
    """El texto visible, turno por turno y por sha256: idéntico salvo donde la pregunta aparece."""
    off = _play(monkeypatch, gate=False)
    on = _play(monkeypatch, gate=True)
    digests = {shot: (_digest(off[shot]), _digest(on[shot])) for shot in SHOTS}
    for shot in ("arrival", "after_the_question", "after_the_examination"):
        assert digests[shot][0] == digests[shot][1], f"{shot} tiene que ser byte a byte el mismo"
    assert digests["after_the_wait"][0] != digests["after_the_wait"][1], (
        "si no cambiara nada tras la espera, el control de arriba no diría nada")
    added = set(on["after_the_wait"].splitlines()) - set(off["after_the_wait"].splitlines())
    assert added
    for line in added:
        assert ("Save what you decided" in line or "recorded as written now" in line
                or "Leaving it blank is an answer too" in line or ni.QUESTION in line), line
    assert not (set(off["after_the_wait"].splitlines()) - set(on["after_the_wait"].splitlines())), (
        "nada deja de verse")


def test_p4_what_the_resident_writes_lands_in_that_turn_and_nothing_else_moves(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    before_state = deepcopy(at.session_state["state"])
    before_events = len(at.session_state["events"])
    before_trace = deepcopy(at.session_state["management_trace"])
    minute = at.session_state["state"].get("sim_time")
    _boxes(at)[0].set_value(ANSWER)
    _save_button(at)[0].click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    captures = ni.captures(at.session_state["management_trace"])
    assert len(captures) == 1
    written = captures[0]
    assert written["text"] == ANSWER
    assert written["provenance"] == rp.STATED, "son palabras escritas al decidir, no la reflexión posterior"
    assert written["written_at_min"] == minute
    assert written["question"] == ni.QUESTION
    assert written["occasion_class"] == ni.OCCASION_THE_ONLY_ORDER_WAS_A_WAIT
    assert written["version"] == ni.VERSION
    # nada más se movió
    assert at.session_state["state"] == before_state, "el estado clínico no se toca"
    assert len(at.session_state["events"]) == before_events, "no se añade ningún evento del curso"
    entry = at.session_state["management_trace"][written["event_index"]]
    before_entry = before_trace[written["event_index"]]
    assert entry.get("reasoning") == before_entry.get("reasoning"), (
        "el razonamiento del turno queda como estaba: la captura no rellena ninguna casilla del razonamiento")
    assert entry.get("orders") == before_entry.get("orders"), "el libro de órdenes no se toca"


def test_p5_the_first_hand_stands_and_only_one_is_asked_at_a_time(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    _boxes(at)[0].set_value(ANSWER)
    _save_button(at)[0].click().run()
    assert len(ni.captures(at.session_state["management_trace"])) == 1
    assert _boxes(at) == [], "contestado ese turno, la pregunta no se vuelve a hacer sobre él"
    _send(at, WAIT)
    boxes = _boxes(at)
    assert len(boxes) == 1, "una sola a la vez: pedir varias convertiría el encuentro en un cuestionario"
    second = "Still holding off; the refill has not changed."
    boxes[0].set_value(second)
    _save_button(at)[0].click().run()
    captures = ni.captures(at.session_state["management_trace"])
    assert [item["text"] for item in captures] == [ANSWER, second]
    assert len({item["event_index"] for item in captures}) == 2, "cada una habla de SU turno"


def test_p6_an_empty_box_records_nothing_and_says_nothing(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    _save_button(at)[0].click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    assert ni.captures(at.session_state["management_trace"]) == []
    assert len(_boxes(at)) == 1, "la casilla sigue ahí: dejarla en blanco no la cierra ni deja rastro"


def test_p7_a_treatment_turn_never_draws_it(monkeypatch):
    """Control de `test_p2` por el otro lado: la puerta no se abrió para cualquier turno."""
    monkeypatch.setenv(ni.GATE_VARIABLE, ni.GATE_ON)
    at = page._open(monkeypatch, CASE, shadow=False, dry=False)
    _send(at, ORDER)
    assert _boxes(at) == [], "un turno con una orden terapéutica no tiene una no-intervención de la que hablar"
    assert ni.captures(at.session_state["management_trace"]) == []
