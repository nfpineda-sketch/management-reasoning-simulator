"""FD-REAS3-12: la casilla de «qué viste» en la PÁGINA REAL, con la compuerta cerrada y con la compuerta abierta.

LADO DE PRUEBA. La aplicación se conduce con el `AppTest` de Streamlit, igual que la conduce un residente y con el
mismo arnés que ya usan las pruebas de página de este repositorio (`test_phase3_pair_page`): sin autoridad, sin
instantánea aprobada, sin almacén y sin red. Nada se inyecta: la orden se escribe, la compuerta del razonamiento se
contesta y el reloj avanza, y lo que se mide es lo que la pantalla muestra y lo que el registro guarda.

Dos afirmaciones, que son dos cosas distintas:

* **Con la compuerta cerrada la pantalla es la de siempre.** La variable `MRS_RETROSPECTIVE_COMPARISON` no está, y
  entonces la pregunta no existe: ni el desplegable, ni el botón, ni la casilla. Se compara el texto visible
  completo, turno por turno, por sha256.
* **Con la compuerta abierta aparece UNA pregunta, y sólo donde hay una respuesta que mirar.** No aparece en la
  llegada, porque no hay ninguna decisión anterior; aparece después de la primera orden cuyo minuto de respuesta ya
  pasó; y lo que el residente escribe queda en el evento de ESA decisión, con el minuto en que lo escribió, el
  número con el que la revisión la nombra y el origen `retrospective`. Nada más se mueve: ni el estado clínico, ni
  los eventos, ni el libro de órdenes, ni el razonamiento de la decisión.

La equivalencia ANTES/DESPUÉS del árbol entero (16 pasos del perfil del encuentro clínico, texto visible por
sha256) se corrió aparte con la skill `ux-antes-despues` y vive en el informe del ciclo. Esto es el control
focalizado de la casilla, y corre con la suite.
"""
from __future__ import annotations

import hashlib
from copy import deepcopy

import pytest

import clinical_trace as ct
import reasoning_provenance as rp
import retrospective_capture as rc
import test_phase3_pair_page as page

CASE = "gi_bleed_57m"
ORDER = ("Give 1 L of crystalloid now. I think this is haemorrhagic shock from an upper gastrointestinal bleed; I "
         "am addressing the circulating volume first; I expect the capillary refill to shorten and the heart rate "
         "to fall; reassess capillary refill, heart rate and blood pressure in 15 minutes.")
SECOND_ORDER = "Transfuse 1 unit of packed red cells now. Reassess in 15 minutes."
ANSWER = ("The pressure came up but the capillary refill stayed at four seconds, which is less than I had said "
          "would happen.")


def _digest(text: str) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


def _visible(at) -> str:
    """Todo lo que un residente puede LEER, incluidas las etiquetas de las casillas de texto.

    `page._screen` reúne markdown, avisos, métricas y rótulos de botón, y no las etiquetas de los `text_area`: la
    pregunta de la captura ES la etiqueta de su casilla, así que aquí se añaden, sin quitar nada de lo que aquella
    reúne. Es la misma idea que en `reasoning_questions`: la pregunta es el rótulo.
    """
    parts = [page._screen(at)]
    parts += [f"{item.label}={item.value}" for item in at.text_area]
    parts += [f"{item.label}={item.value}" for item in at.text_input]
    return "\n".join(parts)


def _boxes(at) -> list:
    """Las casillas de texto cuya etiqueta es la pregunta de la captura. Cero o una; nunca dos."""
    return [item for item in at.text_area if str(item.label) == rc.QUESTION]


def _save_button(at) -> list:
    return [item for item in at.button if str(item.label) == "Save what you saw"]


def _wait(at, minutes: int = 15):
    """El reloj avanza por la ruta que el residente usa para esperar: una orden de reevaluación."""
    page._mode(at, "Treat")
    next(item for item in at.text_area
         if str(item.label) == "Enter your clinical reasoning and/or actions").set_value(
             f"Reassess in {minutes} minutes.")
    next(item for item in at.button if item.label == "Send").click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]


def _play(monkeypatch, *, gate: bool) -> dict:
    """El mismo encuentro, con la compuerta abierta o cerrada, y lo que la pantalla muestra en cada turno."""
    if gate:
        monkeypatch.setenv(rc.GATE_VARIABLE, rc.GATE_ON)
    else:
        monkeypatch.delenv(rc.GATE_VARIABLE, raising=False)
    at = page._open(monkeypatch, CASE, shadow=False, dry=False)
    shots = {"arrival": _visible(at), "boxes_on_arrival": len(_boxes(at))}
    page._order(at, ORDER)
    shots["after_the_order"] = _visible(at)
    shots["boxes_after_the_order"] = len(_boxes(at))
    _wait(at)
    shots["after_the_clock_moved"] = _visible(at)
    shots["boxes_after_the_clock_moved"] = len(_boxes(at))
    shots["buttons_after_the_clock_moved"] = len(_save_button(at))
    shots["at"] = at
    return shots


# == la compuerta cerrada ==========================================================================================
def test_p1_with_the_gate_closed_the_question_does_not_exist_on_the_page(monkeypatch):
    found = _play(monkeypatch, gate=False)
    assert found["boxes_on_arrival"] == 0
    assert found["boxes_after_the_order"] == 0
    assert found["boxes_after_the_clock_moved"] == 0
    assert found["buttons_after_the_clock_moved"] == 0
    for shot in ("arrival", "after_the_order", "after_the_clock_moved"):
        assert rc.QUESTION not in found[shot], shot
        assert "Save what you saw" not in found[shot], shot
    trace = found["at"].session_state["management_trace"]
    assert rc.captures(trace) == [], "con la compuerta cerrada no se escribe nada, ni aunque hubiera dónde"


# == la compuerta abierta ==========================================================================================
def test_p2_with_the_gate_open_the_question_appears_once_and_only_after_a_response_to_look_at(monkeypatch):
    found = _play(monkeypatch, gate=True)
    assert found["boxes_on_arrival"] == 0, "en la llegada no hay ninguna decisión anterior sobre la que mirar atrás"
    assert found["boxes_after_the_clock_moved"] == 1, "una, y sólo una"
    assert found["buttons_after_the_clock_moved"] == 1
    assert rc.QUESTION in found["after_the_clock_moved"]
    assert found["after_the_clock_moved"].count(rc.QUESTION) == 1
    assert rc.QUESTION not in found["arrival"]


def test_p3_the_only_difference_the_gate_makes_is_that_one_question(monkeypatch):
    """El texto visible, turno por turno y por sha256: idéntico salvo donde la pregunta aparece."""
    off = _play(monkeypatch, gate=False)
    on = _play(monkeypatch, gate=True)
    shots = ("arrival", "after_the_order", "after_the_clock_moved")
    digests = {shot: (_digest(off[shot]), _digest(on[shot])) for shot in shots}
    assert digests["arrival"][0] == digests["arrival"][1], "la llegada es byte a byte la misma"
    changed = [shot for shot in shots if digests[shot][0] != digests[shot][1]]
    # La orden de este perfil lleva su propia reevaluación, así que el reloj ya avanzó al ejecutarla: desde ese
    # turno hay una respuesta que mirar y la pregunta está. Lo que se mide no es CUÁNTOS turnos cambian, sino que
    # en cada turno que cambia lo único añadido es esa pregunta y lo suyo, y que no deja de verse nada.
    assert changed and "arrival" not in changed, changed
    for shot in changed:
        added = set(on[shot].splitlines()) - set(off[shot].splitlines())
        assert added, shot
        for line in added:
            assert ("Save what you saw" in line or "recorded as written now" in line
                    or "Say what you saw" in line or rc.QUESTION in line), (shot, line)
        assert not (set(off[shot].splitlines()) - set(on[shot].splitlines())), f"nada deja de verse en {shot}"


def test_p4_what_the_resident_writes_lands_in_the_event_of_that_decision_and_nothing_else_moves(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    before_state = deepcopy(at.session_state["state"])
    before_events = len(at.session_state["events"])
    before_trace = deepcopy(at.session_state["management_trace"])
    minute = at.session_state["state"].get("sim_time")
    _boxes(at)[0].set_value(ANSWER)
    _save_button(at)[0].click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    captures = rc.captures(at.session_state["management_trace"])
    assert len(captures) == 1
    found_capture = captures[0]
    assert found_capture["text"] == ANSWER
    assert found_capture["provenance"] == rp.RETROSPECTIVE
    assert found_capture["written_at_min"] == minute
    assert found_capture["about_decision"] == rc.decision_number(at.session_state["management_trace"],
                                                                 found_capture["event_index"])
    assert found_capture["question"] == rc.QUESTION
    # nada más se movió
    assert at.session_state["state"] == before_state, "el estado clínico no se toca"
    assert len(at.session_state["events"]) == before_events, "no se añade ningún evento del curso"
    entry = at.session_state["management_trace"][found_capture["event_index"]]
    assert entry["reasoning"] == before_trace[found_capture["event_index"]]["reasoning"], (
        "el razonamiento de la decisión queda como estaba: la captura no rellena ninguna de las seis casillas")
    assert entry.get("orders") == before_trace[found_capture["event_index"]].get("orders")


def test_p5_the_question_is_asked_once_per_decision_and_the_first_hand_stands(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    _boxes(at)[0].set_value(ANSWER)
    _save_button(at)[0].click().run()
    first = rc.captures(at.session_state["management_trace"])
    assert len(first) == 1 and first[0]["text"] == ANSWER
    answered = first[0]["event_index"]
    assert all(box.form_id != f"retrospective_comparison_{answered}" for box in _boxes(at)), (
        "contestada esa decisión, la pregunta no se vuelve a hacer sobre ella")
    page._order(at, SECOND_ORDER)
    _wait(at)
    boxes = _boxes(at)
    assert len(boxes) == 1, "una sola a la vez: pedir varias convertiría el encuentro en un cuestionario"
    second = "The refill shortened to two seconds this time."
    boxes[0].set_value(second)
    _save_button(at)[0].click().run()
    captures = rc.captures(at.session_state["management_trace"])
    assert [item["text"] for item in captures] == [ANSWER, second]
    assert len({item["about_decision"] for item in captures}) == 2, "cada una habla de SU decisión"
    assert [item["about_decision"] for item in captures] == sorted(item["about_decision"] for item in captures)


def test_p6_an_empty_box_records_nothing_and_says_nothing(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    _save_button(at)[0].click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    assert rc.captures(at.session_state["management_trace"]) == []
    screen = _visible(at)
    for word in ("missing", "required", "omitted", "must", "incomplete"):
        assert word not in screen.lower(), word
    assert len(_boxes(at)) == 1, "la pregunta sigue ahí, sin reproche"


def test_p7_the_page_with_the_capture_says_nothing_of_a_score_and_leaks_nothing_of_the_core(monkeypatch):
    found = _play(monkeypatch, gate=True)
    screen = found["after_the_clock_moved"]
    for word in ("score", "grade", "milestone", "competenc", "correct", "incorrect", "satisfactory",
                 "GI_DEVELOPMENT_SNAPSHOT", "grant", "overlay", "common core"):
        assert word.lower() not in screen.lower(), word
    assert "no right answer" in screen.lower() or "nothing here goes into any count" in screen.lower()


def test_p8_the_capture_is_readable_by_the_record_and_the_trace_itself_is_unchanged(monkeypatch):
    found = _play(monkeypatch, gate=True)
    at = found["at"]
    before = ct.read(deepcopy(at.session_state["management_trace"]))
    _boxes(at)[0].set_value(ANSWER)
    _save_button(at)[0].click().run()
    events = deepcopy(at.session_state["management_trace"])
    after = ct.read(events)
    assert [step["n"] for step in after["steps"]] == [step["n"] for step in before["steps"]]
    for one, other in zip(before["steps"], after["steps"]):
        assert one["reasoning"] == other["reasoning"], "`clinical_trace` lee exactamente lo que leía"
    assert rc.KEY not in ct.canonical(after), "la clave de la captura no entra en el registro determinista"
    assert after["encounter"]["events_digest"]["value"] != before["encounter"]["events_digest"]["value"], (
        "los eventos SÍ cambiaron, y el digesto que los nombra lo dice: la lectura queda ligada a su evidencia")
    import test_retrospective_capture_analysis as mrr
    reading = mrr.read(after, events=events, enabled=True)
    assert mrr.sources_are_never_mixed(reading) == []
    assert mrr.score_problems(reading) == []
    # HALLAZGO: la captura se ofrece tras la decisión más reciente cuya respuesta llegó, que aquí es la ÚLTIMA del
    # encuentro, y un tramo necesita una decisión POSTERIOR para su paso 8. La lectura por tramos no la puede
    # situar, y lo DICE en vez de dejarla caer.
    uncovered = reading["captures_no_stretch_covers"]
    assert uncovered["count"] == 1 and uncovered["captures"][0]["text"] == ANSWER
    assert uncovered["captures"][0]["no_stretch_covers_it"] == mrr.NO_LATER_DECISION_FOR_THIS_CAPTURE
    assert reading["captures_by_state"][mrr.CAPTURED] == 0, (
        "ningún tramo la cubre, y el estado del tramo dice eso y no otra cosa")
