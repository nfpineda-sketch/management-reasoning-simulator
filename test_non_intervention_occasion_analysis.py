"""La ocasión de la tercera casilla, medida sobre el encuentro real en vez de sobre un evento escrito a mano.

De las tres capturas con compuerta del repositorio, dos están cableadas a la página (`retrospective_capture` con
`MRS_RETROSPECTIVE_COMPARISON`, `framing_capture` con `MRS_FRAMING_CAPTURE`) y la tercera
—`non_intervention_capture`, la pieza «qué mantiene, detiene o modifica» del apartado 28— **no**: su módulo existe
(`NI-1`), su lector existe desde `CT-5`, `curricular_view.READABLE` la declara legible, y `app.py` no la importa.
`clinical_trace._non_intervention` lo dice con todas sus letras: el campo «rinde `UNKNOWN` en todo encuentro real
hasta que una decisión docente cablee la página».

ESTA CAPA NO CABLEA NADA Y NO ESCRIBE NADA. Mide, antes de cablear, **cuándo se ofrecería la casilla si se cableara
tal como está escrita**, y lo mide jugando el encuentro por las pantallas reales con el `AppTest` de Streamlit, no
sobre un evento de prueba. Las pruebas de `test_contextual_opportunities.py` ejercitan la regla contra tres eventos
escritos a mano (`SIN_ORDEN`, `CON_ORDEN`, `NO_OP`), que es lo correcto para probar la regla y **no** contesta si
alguno de los tres ocurre en un encuentro.

LAS TRES PREGUNTAS, Y POR QUÉ SON TRES Y NO UNA
------------------------------------------------
1. **Qué turnos cumplen la ocasión tal como está escrita** (`ordered_nothing and clock_moved`), jugados de verdad.
2. **Dónde aterriza una no-intervención declarada**: qué hace el lector congelado con las maneras en que un
   residente dice que va a esperar. Es la otra mitad, y sin ella la primera no dice si falta la casilla o sobra.
3. **Si la premisa escrita de la decisión se sostiene**: `curricular_chain.contextual_opportunities.CAPTURE_VERDICT`
   justifica la casilla con dos afirmaciones medibles, y aquí se miden las dos contra el árbol.

LO QUE NO ES. No es un puntaje —`score_problems` se pide vacía sobre toda la salida—, no declara ninguna oportunidad
de observación, no aprueba ningún marco, no cambia la fisiología, no amplía ninguna autoridad y no usa IA. Es un
`test_*`, así que no entra en el censo de módulos raíz de la aplicación.
"""
from __future__ import annotations

from typing import Any, Mapping

import curricular_view as cv
import non_intervention_capture as ni
from curricular_chain import contextual_opportunities as co

VERSION = "NIO-1"
NOT_APPROVED = "PROPOSED_NOT_DECLARED"

#: El caso con el que se juega. Uno de los dos de la familia que el repositorio ya recorre por la página real.
CASE = "gi_bleed_57m"

#: Las maneras en que un residente dice, en la casilla de texto del encuentro, que NO va a intervenir. No se
#: inventan: son frases en el idioma de la página, y lo que se mide es qué hace el lector congelado con cada una.
WAYS_OF_DECLARING_A_NON_INTERVENTION: tuple = (
    "Wait 15 minutes.",
    "I will observe for 15 minutes without intervening.",
    "Observe for 15 minutes.",
    "I am not going to intervene right now; I will watch the patient for 15 minutes.",
)

#: Y las dos rutas por las que el reloj avanza sin que el residente dé ninguna orden, que son las dos únicas que la
#: aplicación tiene (`app.spend_clinical_time`, llamada desde tres sitios con dos etiquetas).
INFORMATION_ACTIVITIES: tuple = ("history_question", "examination")

#: Las claves cuyo valor numérico es un **conteo declarado** de esta capa. Cualquier otro número es un problema.
_COUNT_KEYS = frozenset({
    "turns", "orders", "events", "count", "pieces", "n", "fields", "capture_paths",
    "turns_that_meet_the_occasion_as_written", "information_turns", "declared_non_intervention_turns",
    "pieces_whose_fields_name_a_capture_path", "decision_time_min", "response_time_min", "delay_min",
    "of_those_that_are_information_turns", "of_those_that_meet_the_occasion", "event_index",
    "offered_as_written", "offered_after_the_correction", "information_turns_that_stop_being_offered",
    "wait_turns_that_start_being_offered",
})


# == 1 · el encuentro real, jugado una vez y memorizado ==============================================================
_PLAYED: dict = {}


def _page():
    import test_phase3_pair_page as page
    return page


def _send(page, at, text: str) -> None:
    """Una entrada del residente por la ruta que usa un residente: modo Treat, el texto, Send."""
    page._mode(at, "Treat")
    next(item for item in at.text_area
         if str(item.label) == "Enter your clinical reasoning and/or actions").set_value(text)
    next(item for item in at.button if item.label == "Send").click().run()
    assert not at.exception, [str(item.value)[:300] for item in at.exception]
    if at.session_state["pending_reasoning"]:
        page._answer_the_gate(at)


def _row(entry: Mapping, index: int) -> dict:
    """Un turno del registro, con lo que las dos mitades de la ocasión dicen de él y de dónde sale cada cosa."""
    orders = [dict(item) for item in (dict(entry).get("orders") or ())]
    return {
        "event_index": index,
        "activity_kind": str(dict(entry).get("activity_kind") or ""),
        "execution_status": str(dict(entry).get("execution_status") or ""),
        "orders": len(orders),
        "order_classes": tuple(str(item.get("class") or "") for item in orders),
        "every_order_is_a_wait": bool(orders) and all(
            bool(dict(item.get("timing") or {}).get("wait")) for item in orders),
        "decision_time_min": dict(entry).get("decision_time_min"),
        "response_time_min": dict(entry).get("response_time_min"),
        "ordered_nothing": ni.ordered_nothing(entry),
        "clock_moved": ni.clock_moved(entry),
        "the_occasion_as_written_is_met": ni.ordered_nothing(entry) and ni.clock_moved(entry),
    }


def played(monkeypatch=None) -> dict:
    """El encuentro: tres turnos de información y las cuatro maneras de declarar una no-intervención.

    Se juega **una vez** por proceso y se memoriza: jugar la página es caro y la salida es determinista. Nada se
    inyecta —ni autoridad, ni instantánea, ni almacén, ni red— y la compuerta de la captura se deja como está,
    apagada: lo que esta capa mide es la OCASIÓN, que `offered_for` evalúa con el entorno que se le pase.
    """
    if _PLAYED:
        return dict(_PLAYED)
    if monkeypatch is None:
        raise RuntimeError("played() necesita el monkeypatch de pytest la primera vez: juega la página real")
    page = _page()
    at = page._open(monkeypatch, CASE, shadow=False, dry=False)
    page._ask(at)
    page._examine(at)
    page._ask(at, "Any black stools?")
    for text in WAYS_OF_DECLARING_A_NON_INTERVENTION:
        _send(page, at, text)
    trace = [dict(item) for item in at.session_state["management_trace"]]
    _PLAYED.update({
        "case_id": CASE,
        "turns": len(trace),
        "rows": tuple(_row(entry, index) for index, entry in enumerate(trace)),
        "ways_sent": WAYS_OF_DECLARING_A_NON_INTERVENTION,
    })
    return dict(_PLAYED)


# == 2 · qué turnos cumplen la ocasión tal como está escrita =========================================================
def the_occasion_as_written(monkeypatch=None) -> dict:
    """Qué turnos del encuentro real cumplen `ordered_nothing and clock_moved`, y qué clase de turno son.

    EL HALLAZGO VA EN LA SALIDA Y NO EN UN COMENTARIO: los que la cumplen son **exactamente** los turnos de
    información —preguntar y explorar—, que son turnos en los que el residente SÍ hizo algo; y ninguno de los que
    declaran una no-intervención la cumple.
    """
    found = played(monkeypatch)
    meet = tuple(row for row in found["rows"] if row["the_occasion_as_written_is_met"])
    information = tuple(row for row in meet if row["execution_status"] == "information")
    return {
        "schema": "non_intervention_occasion_v1", "version": VERSION, "case_id": found["case_id"],
        "turns": found["turns"],
        "turns_that_meet_the_occasion_as_written": len(meet),
        "of_those_that_are_information_turns": len(information),
        "the_activity_kinds_that_meet_it": tuple(sorted({row["activity_kind"] for row in meet})),
        "declared_non_intervention_turns": len(found["ways_sent"]),
        "of_those_that_meet_the_occasion": len([row for row in found["rows"]
                                                if row["execution_status"] != "information"
                                                and row["the_occasion_as_written_is_met"]]),
        "what_this_means": (
            "La ocasión escrita la cumplen SÓLO los turnos en los que el residente obtuvo información —una "
            "pregunta, una exploración—, que son las dos únicas rutas por las que el reloj avanza sin una orden "
            "(`app.spend_clinical_time`). Cableada tal cual, la casilla preguntaría «You ordered nothing this "
            "turn. Was that a decision, and what is it?» justo después de que el residente pasara dos minutos "
            "tomando la historia: le atribuiría una decisión de no intervenir a un turno de información."),
        "what_this_is_not": (
            "Un defecto del cableado. El cableado no existe; lo que está medido es que la REGLA DE OCASIÓN no "
            "selecciona lo que su nombre dice, y cablearla sin tocarla habría publicado esa atribución."),
        "approval": NOT_APPROVED,
    }


# == 3 · dónde aterriza una no-intervención declarada ================================================================
def where_a_declared_non_intervention_lands(monkeypatch=None) -> dict:
    """Qué hace el lector congelado con las cuatro maneras de decir que no se va a intervenir.

    Es la otra mitad de la pregunta. Sin ella, «ningún turno cumple la ocasión» no distingue una casilla que falta
    de una regla que mira al sitio equivocado.
    """
    found = played(monkeypatch)
    treat = tuple(row for row in found["rows"] if row["execution_status"] != "information")
    return {
        "schema": "non_intervention_landing_v1", "version": VERSION,
        "ways": found["ways_sent"],
        "turns": len(treat),
        "order_classes": tuple(sorted({name for row in treat for name in row["order_classes"]})),
        "every_turn_carries_exactly_one_order": all(row["orders"] == 1 for row in treat),
        "every_order_is_a_wait": all(row["every_order_is_a_wait"] for row in treat),
        "none_of_them_meets_the_occasion_as_written": not any(row["the_occasion_as_written_is_met"]
                                                             for row in treat),
        "what_this_means": (
            "Las cuatro aterrizan como UNA orden de clase `reassessment` con `timing.wait` cierto y ninguna orden "
            "terapéutica. Es decir: el libro de órdenes SÍ lleva la forma estructural de una no-intervención "
            "declarada, y la lleva con una clase propia."),
        "approval": NOT_APPROVED,
    }


# == 4 · si la premisa escrita de la decisión se sostiene ============================================================
#: Las dos afirmaciones medibles con que `CAPTURE_VERDICT` justifica la casilla, separadas para poder medirlas por
#: su cuenta. El texto no se parafrasea: se cita de la declaración y se mide contra el árbol.
PREMISE_EVIDENCE_IS_NOWHERE_ELSE = "su evidencia no está en ningún otro campo"
PREMISE_THE_OCCASION = "un turno que movió el reloj y no ordenó nada"


def the_premise_of_the_verdict(monkeypatch=None) -> dict:
    """Las dos mitades de la justificación escrita, medidas. Ninguna se corrige aquí: se mide y se dice."""
    declared = dict(dict(co.CAPTURE_VERDICT)[ni.OPPORTUNITY])
    why = str(declared.get("why") or "")
    landing = where_a_declared_non_intervention_lands(monkeypatch)
    occasion = the_occasion_as_written(monkeypatch)
    halves = (
        {"half": PREMISE_EVIDENCE_IS_NOWHERE_ELSE,
         "quoted_in_the_declaration": PREMISE_EVIDENCE_IS_NOWHERE_ELSE in why,
         "holds": not landing["every_order_is_a_wait"],
         "measured_against": ("el libro de órdenes lleva la forma estructural: una orden de clase `reassessment` "
                              "con `timing.wait` cierto y ninguna terapéutica"),
         "what_is_still_nowhere_else": ("POR QUÉ esperó. La forma está en el libro; las palabras del residente "
                                        "sobre su razón no, y ésas son las que ninguna casilla recoge.")},
        {"half": PREMISE_THE_OCCASION,
         "quoted_in_the_declaration": PREMISE_THE_OCCASION in why,
         "holds": occasion["of_those_that_meet_the_occasion"] > 0,
         "measured_against": ("en el encuentro real la cumplen sólo los turnos de información "
                              f"({occasion['the_activity_kinds_that_meet_it']}), y ninguno de los que declaran "
                              "una no-intervención"),
         "what_is_still_nowhere_else": None},
    )
    return {
        "schema": "non_intervention_premise_v1", "version": VERSION,
        "opportunity": ni.OPPORTUNITY,
        "verdict_as_declared": str(declared.get("verdict") or ""),
        "halves": halves,
        "halves_that_hold": tuple(item["half"] for item in halves if item["holds"]),
        "halves_that_do_not": tuple(item["half"] for item in halves if not item["holds"]),
        "the_verdict_itself_survives": True,
        "why_the_verdict_survives": (
            "La conclusión —que una casilla de captura está justificada— se sostiene por una razón DISTINTA de la "
            "escrita: lo que no está en ningún otro campo no es la no-intervención, que el libro de órdenes lleva "
            "con su clase, sino las PALABRAS del residente sobre por qué esperó. Cambia la ocasión y cambia el "
            "porqué; no cambia que la casilla tenga sentido."),
        "approval": NOT_APPROVED,
    }


# == 4 bis · la ocasión corregida, sobre el MISMO encuentro ==========================================================
def the_corrected_occasion(monkeypatch=None) -> dict:
    """Dónde se ofrecería la casilla con la ocasión de `NI-2`, medido sobre el mismo encuentro y no sobre otro.

    Es el control que dice que la corrección **muerde en las dos direcciones**: deja de ofrecerse donde se ofrecía
    mal (los turnos de información) y pasa a ofrecerse donde no se ofrecía (el turno cuya única orden es una
    espera). Comparar dos reglas sobre dos encuentros distintos no probaría ninguna de las dos cosas.
    """
    found = played(monkeypatch)
    abierta = {ni.GATE_VARIABLE: ni.GATE_ON}
    rows = []
    for row in found["rows"]:
        entry = {"orders": [{"timing": {"wait": True}} for _ in range(row["orders"])]
                 if row["every_order_is_a_wait"] else [{"timing": {"wait": False}}] * row["orders"],
                 "execution_status": row["execution_status"],
                 "decision_time_min": row["decision_time_min"],
                 "response_time_min": row["response_time_min"]}
        rows.append({"event_index": row["event_index"],
                     "execution_status": row["execution_status"],
                     "as_written": row["the_occasion_as_written_is_met"],
                     "corrected": ni.offered_for(entry, abierta),
                     "occasion_class": ni.occasion_class(entry)})
    return {
        "schema": "non_intervention_corrected_occasion_v1", "version": VERSION,
        "module_version": ni.VERSION,
        "turns": len(rows),
        "offered_as_written": len([row for row in rows if row["as_written"]]),
        "offered_after_the_correction": len([row for row in rows if row["corrected"]]),
        "information_turns_that_stop_being_offered": len([row for row in rows if row["as_written"]
                                                          and not row["corrected"]]),
        "wait_turns_that_start_being_offered": len([row for row in rows if row["corrected"]
                                                    and not row["as_written"]]),
        "rows": tuple(rows),
        "what_this_means": (
            "La corrección cambia la selección en las dos direcciones sobre el mismo encuentro: los turnos de "
            "información dejan de recibir la casilla y los que declaran una espera pasan a recibirla. Las dos "
            "condiciones nuevas son hechos del registro --la etiqueta `information` y la bandera `timing.wait`--, "
            "no un criterio clínico."),
        "approval": NOT_APPROVED,
    }


# == 5 · las ocho piezas y las rutas de captura ======================================================================
#: Las tres cabezas del registro donde viven las palabras del residente sobre lo que vio, lo que hizo con el
#: encuadre y lo que decidió no hacer. Se filtran por `curricular_view.READABLE`, no se dan por supuestas. Son
#: cabezas y no rutas completas porque la tercera cuelga una rama por elemento del encuadre
#: (`framing_use.handover_impression.words`) y fijar aquí la hoja sería teclear la forma de otra capa.
CAPTURE_HEADS: tuple = ("observed_by_resident", "non_intervention", "framing_use")


def capture_paths_in_the_record() -> tuple:
    """Las cabezas de captura que el registro lleva y la capa curricular declara legibles, derivadas y no tecleadas."""
    return tuple(name for name in CAPTURE_HEADS if name in cv.READABLE)


def _head_of(field_name: str) -> str:
    """La cabeza de un campo declarado por una pieza: `observed.changes` → `observed`."""
    return str(field_name).split(".", 1)[0]


def pieces_and_the_capture_paths() -> dict:
    """Si alguna de las ocho piezas declara entre sus campos una ruta de captura. Medido: **ninguna**.

    Consecuencia, y es el hallazgo: la cifra publicada «4 de 8 piezas llegan a la lectura ofrecida» se mide sobre un
    mapa pieza→campo heredado de la capa de dimensiones del razonamiento, que es anterior a los tres lectores de
    captura de `CT-5`. Mientras ese mapa no nombre ninguna ruta de captura, la cifra **no puede moverse** aunque un
    residente llene las tres casillas en todos los turnos: no hay por dónde llegar.
    """
    import test_management_trace_eight_pieces_analysis as ep
    paths = capture_paths_in_the_record()
    rows = []
    for row in ep.pieces()["pieces"]:
        fields = tuple(str(name) for name in dict(row)["fields"])
        rows.append({"piece": dict(row)["piece"],
                     "fields": len(fields),
                     "fields_that_are_a_capture_path": tuple(name for name in fields
                                                             if _head_of(name) in paths)})
    return {
        "schema": "non_intervention_piece_map_v1", "version": VERSION,
        "capture_paths": len(paths), "the_capture_paths": paths,
        "pieces": len(rows),
        "pieces_whose_fields_name_a_capture_path": len([row for row in rows
                                                        if row["fields_that_are_a_capture_path"]]),
        "rows": tuple(rows),
        "what_this_means": (
            "El mapa pieza→campo sale de `test_reasoning_evidence.DIMENSIONS`, y una captura no es una dimensión "
            "del razonamiento: por eso ninguna pieza nombra ninguna de las tres rutas. La cifra de cobertura mide "
            "lo que ese mapa puede ver, no lo que el registro lleva."),
        "what_this_is_not": (
            "Un hueco de cobertura del residente ni un defecto del registro. Es que dos capas miden con mapas de "
            "épocas distintas, y la más nueva no entra en la cuenta de la más antigua."),
        "approval": NOT_APPROVED,
    }


# == 6 · guardas ======================================================================================================
def _walk(value: Any, path: str = ""):
    if isinstance(value, Mapping):
        for key, item in value.items():
            yield from _walk(item, f"{path}.{key}" if path else str(key))
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            yield from _walk(item, f"{path}[{index}]")
    else:
        yield path, value


def score_problems(value: Any) -> list:
    """Cada señal de que esta salida lleva un puntaje. Se pide **vacía** sobre todo lo que esta capa devuelve."""
    found = []
    for path, item in _walk(value):
        key = path.rsplit(".", 1)[-1].split("[")[0]
        if isinstance(item, bool) or item is None:
            continue
        if isinstance(item, (int, float)) and key not in _COUNT_KEYS:
            found.append({"path": path, "value": item, "problem": "A_NUMBER_THAT_IS_NOT_A_DECLARED_COUNT"})
    return found


def report(monkeypatch=None) -> dict:
    """Todo lo medido, de una vez. No cablea nada, no escribe nada y no declara ninguna oportunidad."""
    return {
        "version": VERSION, "schema": "non_intervention_occasion_report_v1",
        "the_occasion_as_written": the_occasion_as_written(monkeypatch),
        "where_a_declared_non_intervention_lands": where_a_declared_non_intervention_lands(monkeypatch),
        "the_premise_of_the_verdict": the_premise_of_the_verdict(monkeypatch),
        "the_corrected_occasion": the_corrected_occasion(monkeypatch),
        "pieces_and_the_capture_paths": pieces_and_the_capture_paths(),
        "adopted": False,
        "approval": NOT_APPROVED,
    }
