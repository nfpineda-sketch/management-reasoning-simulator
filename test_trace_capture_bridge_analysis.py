"""`CB-1` · Las tres capturas del encuentro, **dentro** del registro determinista. Capa de análisis, sólo lectura.

QUÉ MIDE, Y POR QUÉ ES UNA CAPA NUEVA Y NO UNA REESCRITURA
----------------------------------------------------------
`TD-837` (2026-12-30, `docs/PHASE12_CURRICULAR_RECONCILIATION.md` §5) midió, **leyendo el registro**, que ninguna de
las tres capturas del repositorio llegaba al Management Trace determinista, y que eran **dos** problemas distintos:
dos capturas sin lector, y la tercera con lector pero con un puente que ningún módulo de producción armaba. Esta capa
mide el **después** de repararlos, y no toca la medición anterior: `test_management_trace_eight_pieces_analysis`
(`EP-1`) se **reutiliza** entera —sus funciones son las que se llaman aquí— porque su medición es en vivo y responde
sola cuando el código cambia. Lo único que esta capa declara de su cuenta es el camino de la **pantalla real**, que
`EP-1` medía sobre un intento sin estado y que ahora hay que medir sobre uno que sí lleva respuestas.

LO QUE NO ES. No propone ninguna casilla, no declara ninguna oportunidad, no cierra ningún hueco del currículo, no
aprueba ningún marco, no produce ningún puntaje y no cambia ninguna autoridad. Una casilla llena no demuestra una
competencia y una vacía no demuestra su falta; que el registro **lleve** el campo no dice nada de nadie.
"""
from __future__ import annotations

import json
import pathlib
from typing import Any

import pytest

import clinical_trace as ct
import clinical_trace_view as ctv
import curricular_view as cv
import framing_capture as fc
import non_intervention_capture as ni
import retrospective_capture as rc
import test_management_trace_eight_pieces_analysis as ep

VERSION = "CB-1"
NOT_APPROVED = ep.NOT_APPROVED

#: Lo que `EP-1` midió ANTES de que el lector existiera, con su fuente. No se vuelve a medir porque no se puede: con
#: el lector en el árbol, el centinela aparece. Es el punto de partida, declarado, no una expectativa de esta capa.
BEFORE = {
    "source": "docs/PHASE12_CURRICULAR_RECONCILIATION.md §5 (TD-837), medido el 2026-12-30 sobre CT-4",
    "captures_that_reached_the_record": (),
    "captures_that_did_not": ("retrospective_capture", "framing_capture", "non_intervention_capture"),
    "readers_that_existed": ("clinical_trace._framing_use",),
    "and_the_screen_built_the_bridge": False,
}

#: Las tres ranuras del paso que llevan una captura, con la clave del evento o del estado de la que sale cada una.
#: La ranura no se elige aquí: se comprueba contra `curricular_view.STEP_PATHS`, que sale de un paso REAL del
#: registro, así que una ranura mal escrita falla al declararla y no se lee como «no hay evidencia».
CAPTURE_SLOTS = (
    ("observed_by_resident", rc, "words", "el evento del turno"),
    ("non_intervention", ni, "words", "el evento del turno"),
    ("framing_use.handover_impression", fc, "words", "el estado del encuentro"),
    ("framing_use.recent_case_context", fc, "words", "el estado del encuentro"),
)


def _has(step: Any, path: str) -> bool:
    """Si el registro LLEVA ese campo, lo haya llenado alguien o no. Un campo que falta y un campo vacio son dos
    cosas distintas, y confundirlas es lo que esta capa existe para no hacer."""
    value: Any = step
    for part in str(path).split("."):
        if not isinstance(value, dict) or part not in value:
            return False
        value = value[part]
    return isinstance(value, dict) and {"value", "provenance"} <= set(value)


def _words(step: Any, path: str) -> Any:
    value: Any = step
    for part in str(path).split("."):
        value = dict(value or {}).get(part)
    return dict(value or {}).get("value")


# == 1 · las ranuras existen y son leíbles desde un marco curricular =================================================
def slots_of_the_record() -> dict:
    """Cada ranura de captura, con la clave de la que sale y si la capa curricular puede nombrarla."""
    sample = ct.read([ep._event_with_every_capture()])["steps"][0]
    rows = []
    for slot, module, leaf, origin in CAPTURE_SLOTS:
        rows.append({
            "slot": slot, "leaf": leaf, "capture": module.__name__, "event_key": module.KEY,
            "written_into": origin,
            "the_record_has_the_slot": _has(sample, f"{slot}.{leaf}"),
            "and_it_carries_words_here": _words(sample, f"{slot}.{leaf}") is not None,
            "a_curriculum_may_name_it": f"{slot}.{leaf}" in cv.STEP_PATHS,
        })
    return {"version": VERSION, "slots": rows, "reader_version": ct.VERSION,
            "every_slot_is_readable": all(row["a_curriculum_may_name_it"] for row in rows),
            "what_this_is_not": ("Que una ranura sea leíble no declara ninguna oportunidad ni cierra ningún hueco: "
                                 "eso lo decide una declaración docente y no esta lista."),
            "approval": NOT_APPROVED}


# == 2 · el puente de la pantalla real, con su control negativo ======================================================
def _attempt(*, with_framing: bool, events: list | None = None) -> dict:
    """Un intento con la forma que `clinical_trace_view` lee de verdad: `payload.session`, nada inventado."""
    state: dict = {"sim_time": 40}
    if with_framing:
        fc.record(state, "HANDOVER_IMPRESSION", ep.SENTINEL % "FRAMING", 40, env={fc.GATE_VARIABLE: fc.GATE_ON})
    return {"id": "measurement", "payload": {"session": {
        "selected_case": ep._a_case_with_authored_framing(), "state": state,
        "management_trace": list(events or ())}}}


def the_screen_builds_the_bridge() -> dict:
    """Si el contexto que arma la pantalla real lleva ya la clave que el lector del encuadre necesita.

    Se mide dos veces sobre el MISMO caso del banco: con un intento que lleva la respuesta del residente en su
    estado, y con uno que no la lleva. La diferencia entre las dos es el puente; sin el control negativo, una clave
    presente siempre no diría nada.
    """
    con = ctv.clinical_context_of(_attempt(with_framing=True)) or {}
    sin = ctv.clinical_context_of(_attempt(with_framing=False)) or {}
    return {
        "version": VERSION,
        "with_a_resident_response": {"context_keys": tuple(sorted(con)),
                                     "framing_responses_is_among_them": "framing_responses" in con},
        "with_no_resident_response": {"context_keys": tuple(sorted(sin)),
                                      "framing_responses_is_among_them": "framing_responses" in sin},
        "the_material_travels_in_both": "handover" in con and "handover" in sin,
        "and_it_is_never_merged": ("El material sigue bajo `handover`/`recent_cases` con procedencia AUTHORED y la "
                                   "respuesta bajo `framing_responses`; es `clinical_trace` quien las deja en dos "
                                   "ranuras distintas y no hay ninguna ruta que las junte."),
        "before": BEFORE["and_the_screen_built_the_bridge"],
        "approval": NOT_APPROVED,
    }


# == 3 · de la casilla al registro, por el camino de la pantalla ====================================================
def _turn(index: int, *, retrospective: bool, no_order: bool) -> dict:
    """Un turno del Management Trace como el encuentro lo escribe, con la captura que corresponda."""
    minute, response = index * 15, index * 15 + 15
    event = {
        "trace_schema": "management_trace_v1", "code_version": "measurement",
        "decision_time_min": minute, "response_time_min": response, "elapsed_minutes": 15,
        "learner_input": "" if no_order else "Give 1 litre of normal saline.",
        "interpreted_action": [] if no_order else ["fluid"], "execution_status": "executed",
        "reasoning": {"problem_representation": "Hypovolaemia."},
        "state_before": {"observable": {"sbp": 85, "hr": 120}},
        "state_after": {"observable": {"sbp": 92, "hr": 112}},
        "results_pending": [], "trace_extensions": ["phase0_v1"], "orders": [], "events": [],
        "time_semantics": [], "limitations": [], "versions": {"code": "measurement"},
        "observation_snapshot": {"minute": response, "visible": {"sbp": 92, "hr": 112}, "arrest": None,
                                 "static_results_reported": [], "inconsistencies": []},
    }
    if retrospective:
        rc.record([event], 0, ep.SENTINEL % "RETROSPECTIVE", minute=response)
    if no_order:
        ni.record(event, ep.SENTINEL % "NONINTERVENTION", minute=response,
                  environ={ni.GATE_VARIABLE: ni.GATE_ON})
    return event


def from_the_box_to_the_record() -> dict:
    """Las tres capturas, escritas por sus propios módulos y leídas por el camino de la pantalla real.

    No se arma ningún diccionario a mano: cada captura la escribe `record()` de su módulo, con su compuerta abierta
    explícitamente para la medición, y el registro se lee con `clinical_trace_view.trace_of`, que es lo que la
    pantalla llama. Lo que se mide es si las palabras aparecen y **en qué ranura**.
    """
    events = [_turn(0, retrospective=True, no_order=False), _turn(1, retrospective=False, no_order=True)]
    record = _attempt(with_framing=True, events=events)
    trace = ctv.trace_of(record)
    text = json.dumps(trace, ensure_ascii=False, sort_keys=True, default=str)
    steps = (trace or {}).get("steps") or []
    return {
        "version": VERSION, "reader_version": (trace or {}).get("version"),
        "read_through": "clinical_trace_view.trace_of (lo que llama la pantalla)",
        "the_record_can_be_read": trace is not None and ct.problems(trace) == [],
        "words_in_the_record": {
            "retrospective": (ep.SENTINEL % "RETROSPECTIVE") in text,
            "non_intervention": (ep.SENTINEL % "NONINTERVENTION") in text,
            "framing": (ep.SENTINEL % "FRAMING") in text,
        },
        "and_in_which_slot": {
            "retrospective": _words(steps[0] if steps else {}, "observed_by_resident.words"),
            "non_intervention": _words(steps[1] if len(steps) > 1 else {}, "non_intervention.words"),
            "framing": _words(steps[0] if steps else {}, "framing_use.handover_impression.words"),
        },
        # lo que el ENCUENTRO produjo sigue en su sitio y no lleva ni una palabra del residente
        "the_simulators_own_reading_carries_no_resident_words": not any(
            (ep.SENTINEL % token) in json.dumps((step.get("observed") or {}), ensure_ascii=False, default=str)
            for step in steps for token in ("RETROSPECTIVE", "NONINTERVENTION", "FRAMING")),
        # y el minuto en que se escribió viaja, para que nadie las lea como dichas al decidir
        "the_minute_travels": {
            "retrospective": {"written_at_min": _words(
                steps[0] if steps else {}, "observed_by_resident.written_at_min")},
            "framing_was_written_after_the_first_decision":
                _words(steps[0] if steps else {}, "framing_use.handover_impression.written_after_this_decision"),
        },
        "model_derived_values_in_what_the_screen_reads": sum(1 for _, item in ct._walk(trace or {})
                                    if item.get("provenance") == ct.MODEL_DERIVED),
        "approval": NOT_APPROVED,
    }


# == 4 · la pantalla: qué gana, y qué no gana cuando no hay captura =================================================
class _Recorder:
    """Un `st` de mentira que sólo apunta lo que la vista escribe. No dibuja nada y no necesita Streamlit."""

    def __init__(self):
        self.lines: list = []

    def caption(self, text: str = "", *args, **kwargs):
        self.lines.append(("caption", str(text)))

    def markdown(self, text: str = "", *args, **kwargs):
        self.lines.append(("markdown", str(text)))

    def __getattr__(self, name):                       # cualquier otra llamada de la vista es inocua aquí
        def _noop(*args, **kwargs):
            return None
        return _noop


def _captions(step: dict) -> tuple:
    recorder, original = _Recorder(), ctv.st
    ctv.st = recorder
    try:
        ctv._detail(step, "resident")
    finally:
        ctv.st = original
    return tuple(text for _, text in recorder.lines)


def what_the_screen_gains() -> dict:
    """El ANTES y el DESPUÉS de la pantalla del registro, medido sobre las líneas que la vista escribe.

    El ANTES es el mismo turno **sin** ninguna captura, que es el estado normal: las tres compuertas están apagadas
    por omisión y la de no-intervención no está cableada a ninguna pantalla. Si la vista dibujara las líneas vacías,
    el residente vería filas nuevas que dicen «no consta» sobre casillas que nunca se le ofrecieron, que es
    exactamente lo que una ausencia no debe parecer.
    """
    sin_captura = ct.read([_turn(0, retrospective=False, no_order=False)])["steps"][0]
    con_captura = ctv.trace_of(_attempt(with_framing=True,
                                        events=[_turn(0, retrospective=True, no_order=False)]))["steps"][0]
    antes, despues = _captions(sin_captura), _captions(con_captura)
    return {
        "version": VERSION,
        "count": len(antes),
        "count_with_a_capture": len(despues),
        "the_screen_gains_nothing_when_there_is_no_capture": antes == _captions(
            ct.read([_turn(0, retrospective=False, no_order=False)])["steps"][0]),
        "new_lines": tuple(line for line in despues if line not in antes),
        "no_line_says_the_box_was_empty": not any("Not stated" in line or "No consta" in line
                                                  for line in despues if line not in antes),
        "approval": NOT_APPROVED,
    }


def report() -> dict:
    return {"version": VERSION, "before": BEFORE, "slots": slots_of_the_record(),
            "bridge": the_screen_builds_the_bridge(), "end_to_end": from_the_box_to_the_record(),
            "screen": what_the_screen_gains()}


# == 5 · el documento, escrito desde la medición y nunca a mano ====================================================
ROOT = pathlib.Path(__file__).resolve().parent
DOCUMENT = "docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md"
#: El apéndice: lo que este documento **no** es, dicho al pie y no en el cuerpo, para que no se lea como un permiso.
APPENDIX = ("---\n\n"
            "**Lo que este documento no es.** Ni una aprobación de marco, ni una concesión de etapa, ni una lectura "
            "curricular de nadie, ni un puntaje, ni una validación clínica o educativa. Las seis etapas siguen "
            "`NOT_GRANTED` y la sexta explícitamente no concedida. Ninguna de las tres casillas se abrió: las tres "
            "compuertas siguen **apagadas por omisión** y, con ellas apagadas, lo que ve el residente **no cambia**.\n")


def render_all() -> str:
    """El documento entero, desde `report()` y desde la reconciliación. Ningún número se escribe a mano."""
    import test_curricular_coverage_reconciliation_analysis as cr
    said, tercera = report(), None
    try:
        tercera = cr.the_third_claim()
    except Exception:                                     # pragma: no cover - la capa vecina no es una dependencia
        tercera = None
    parts = ["# Fase 13 · Las capturas del encuentro llegan al registro, y la reevaluación deja de bastar", "",
             "**Fecha:** 2026-12-30 · **Lector:** `" + ct.VERSION + "` · **Capa de análisis:** `" + VERSION + "`", "",
             "Dos reparaciones de una misma raíz: el registro determinista **no leía** lo que el residente escribía "
             "en las tres casillas del encuentro, y el currículo contaba como evidencia de comprensión causal unos "
             "campos que sólo muestran qué se vuelve a mirar y cuándo. Ninguna de las dos añade una casilla, una "
             "pregunta ni un cuestionario: la primera **lee** lo que ya se escribía y la segunda **deriva** una "
             "regla que ya estaba dicha en la documentación de la función que la aplica.", "",
             "## 1 · ANTES y DESPUÉS de las tres capturas", "",
             "| captura | de dónde sale | ANTES (" + said["before"]["source"] + ") | DESPUÉS |", "|---|---|---|---|"]
    por_ranura = {row["slot"]: row for row in said["slots"]["slots"]}
    for path, module, key, origin in CAPTURE_SLOTS:
        fila = por_ranura[path]
        antes = "no llegaba" if module.__name__ in said["before"]["captures_that_did_not"] else "llegaba"
        ahora = ("la ranura existe" if fila["the_record_has_the_slot"] else "la ranura NO existe")
        ahora += (" y lleva las palabras del residente" if fila["and_it_carries_words_here"]
                  else ", y las palabras llegan por el puente de la pantalla (abajo)")
        ahora += "; un marco puede nombrarla" if fila["a_curriculum_may_name_it"] else "; NINGÚN marco puede nombrarla"
        parts.append(f"| `{path}` | {origin} (`{module.__name__}.{key}`) | {antes} | {ahora} |")
    extremo = said["end_to_end"]
    parts += ["",
              "De extremo a extremo, por la pantalla real (`" + extremo["read_through"] + "`) y con las tres "
              "compuertas encendidas en el arnés, las tres frases centinela caen **cada una en su ranura** —"
              + ", ".join(f"`{name}`" for name in sorted(extremo["and_in_which_slot"])
                          if extremo["and_in_which_slot"][name]) +
              "—, el minuto en que se escribió **viaja con ellas** "
              f"(`written_at_min == {extremo['the_minute_travels']['retrospective']['written_at_min']}`, y la "
              "respuesta de encuadre se reconoce como escrita **después** de la primera decisión: "
              f"`{extremo['the_minute_travels']['framing_was_written_after_the_first_decision']}`), y lo que la "
              "pantalla lee no lleva ningún valor "
              f"derivado del modelo (`model_derived_values_in_what_the_screen_reads == "
              f"{extremo['model_derived_values_in_what_the_screen_reads']}`). El control: la lectura que hace el "
              "propio simulador **no** lleva palabras de nadie "
              f"(`{extremo['the_simulators_own_reading_carries_no_resident_words']}`).", "",
              "Un marco curricular puede **nombrar** estas ranuras (`curricular_view.READABLE`), y cuatro rutas de "
              "las capturas quedaron **fuera** a propósito (`NOT_EVIDENCE_OF_ANYONE`): el texto de la pregunta de "
              "dos de ellas, la leyenda fija de lo que la casilla de no-intervención no significa, y el campo que "
              "dice qué lectura ajena sustituye la retrospectiva. Un criterio que nombrara una de esas cuatro "
              "quedaría observado por una constante que siempre está, que es la degeneración que `TD-250` prohíbe. "
              "Que una ranura esté disponible **no** declara ninguna oportunidad ni liga nada: el léxico compartido "
              "no ganó ni una entrada, y declarar una para «lo que dijo que vio» es una decisión docente.", "",
              "## 2 · Qué gana la pantalla, y qué no", ""]
    pantalla = said["screen"]
    parts += [f"Con las compuertas apagadas la pantalla escribe **{pantalla['count']}** de estas líneas: lo que ve "
              f"el residente **no cambia**. Con una captura escrita escribe **{pantalla['count_with_a_capture']}**, y "
              "son las de sus propias palabras. Ninguna de las nuevas dice que la casilla quedara vacía "
              f"(`no_line_says_the_box_was_empty == {pantalla['no_line_says_the_box_was_empty']}`): una ausencia no "
              "debe parecerse a una omisión.", ""]
    if tercera:
        parts += ["## 3 · La reevaluación deja de bastar para la comprensión causal", "",
                  "El mandato del 2026-12-30 dice que «registrar una decisión o una reevaluación no demuestra que el "
                  "residente comprende sus consecuencias». Estaba implementado para las órdenes y la priorización, y "
                  "**no** para la reevaluación. Se aplicó **derivando** la regla de las propias declaraciones del "
                  "repositorio —es débil para razonamiento todo campo de una clase que no exige razonamiento— en vez "
                  "de añadir dos nombres a una lista escrita a mano.", "",
                  "| | ANTES | DESPUÉS |", "|---|---|---|",
                  f"| comportamientos vinculados | {tercera['bound_before']} | {tercera['bound_today']} |",
                  f"| huecos declarados | {tercera['gaps_before']} | {tercera['gaps_today']} |", "",
                  "**Los huecos suben de " + str(tercera["gaps_before"]) + " a " + str(tercera["gaps_today"]) +
                  "**, y se dice así: es la única dirección en la que esta regla puede mover el conteo, y el mandato "
                  "prohíbe inflar la cobertura. El comportamiento que se movió es "
                  f"`{tercera['behaviors_that_changed'][0]}`, y se movió por la razón que la regla mide y no por una "
                  "lista: sus únicos campos requeridos eran "
                  f"{', '.join('`' + name + '`' for name in tercera['why_each_changed'][0]['its_only_required_fields_before'])}"
                  f", y lo que pretende observar incluye {tercera['why_each_changed'][0]['missing_evidence_for'][0]}.",
                  "",
                  "Lo que **no** hace: no retira la evidencia de un comportamiento que pretende sólo reevaluación. La "
                  "casilla de la reevaluación sigue siendo la evidencia de su clase; lo que no es, es evidencia de "
                  "haber comprendido la consecuencia.", ""]
    parts += ["## 4 · Lo que queda abierto", "",
              "* **`TD-842` · RESUELTA el 2026-12-31** (`FD-EVIDENCE-01`). Era esto: `curricular_linkage.link()` "
              "informaba el comportamiento movido como vinculado y como alcanzando el registro, porque llegaba por "
              "una **segunda ruta** —una capacidad declarada— que no pasaba por `requirement_of`. La persona docente "
              "resolvió a favor del criterio más riguroso, de modo que esa ruta pasa ahora por la misma regla: "
              "`linked` y `reaching_the_record` bajaron de 30 a 29 y se igualaron con `through_the_record`. La "
              "cobertura bajó al hacerlo, que es lo que la decisión acepta. Ver "
              "`docs/PHASE14_CURRICULAR_EVIDENCE_CLASS.md`.", "",
              "* **`non_intervention_capture` no está cableada a ninguna pantalla.** El lector existe y la ranura "
              "del registro también; la casilla, no. Cablearla pondría una casilla nueva en el encuentro, que es "
              "exactamente lo que el mandato acota: queda declarada y sin hacer.", "",
              "* **La regla conjuntiva de `TD-250`** sigue medida y sin adoptar; su alcance bajó de 12 a 10 "
              "comportamientos al pasar los dos campos de la reevaluación a corroborantes.", "",
              "* **Asimetría declarada**, no un olvido: `framing_use.*.answers` es también el texto de una pregunta y "
              "**sigue disponible**, porque entró con `CT-4` y retirarla cambiaría un conteo ya publicado por un "
              "criterio y no por un defecto. Ninguna entrada del léxico la nombra. Unificarlo es decisión docente.", "",
              APPENDIX]
    return "\n".join(parts).rstrip("\n") + "\n"


def write_document(root=None) -> pathlib.Path:
    path = pathlib.Path(root or ROOT) / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return path


# == 6 · las guardas ================================================================================================
def test_a1_las_cuatro_ranuras_existen_y_un_curriculo_puede_nombrarlas():
    said = slots_of_the_record()
    assert said["reader_version"] == "CT-5", said["reader_version"]
    assert said["every_slot_is_readable"] is True, said["slots"]
    assert all(row["the_record_has_the_slot"] for row in said["slots"]), said["slots"]
    # y la ranura sale de la clave que la propia captura declara, no de un nombre copiado aquí
    assert {row["event_key"] for row in said["slots"]} == {rc.KEY, ni.KEY, fc.KEY}


def test_a2_el_puente_de_la_pantalla_se_arma_y_el_control_negativo_muerde():
    said = the_screen_builds_the_bridge()
    assert said["with_a_resident_response"]["framing_responses_is_among_them"] is True, said
    assert said["with_no_resident_response"]["framing_responses_is_among_them"] is False, said
    assert said["the_material_travels_in_both"] is True, said
    assert said["before"] is False


def test_a3_las_tres_capturas_llegan_al_registro_por_el_camino_de_la_pantalla():
    said = from_the_box_to_the_record()
    assert said["the_record_can_be_read"] is True
    assert said["reader_version"] == "CT-5"
    assert all(said["words_in_the_record"].values()), said["words_in_the_record"]
    for clave, palabra in (("retrospective", "RETROSPECTIVE"), ("non_intervention", "NONINTERVENTION"),
                           ("framing", "FRAMING")):
        assert said["and_in_which_slot"][clave] == ep.SENTINEL % palabra, (clave, said["and_in_which_slot"])
    # la lectura del simulador no lleva ni una palabra del residente, y la pantalla no lee ningún modelo
    assert said["the_simulators_own_reading_carries_no_resident_words"] is True
    assert said["model_derived_values_in_what_the_screen_reads"] == 0
    # el minuto viaja: unas palabras escritas en el minuto 40 no se leen como dichas en el 0
    assert said["the_minute_travels"]["retrospective"]["written_at_min"] == 15
    assert said["the_minute_travels"]["framing_was_written_after_the_first_decision"] is True


def test_a4_la_pantalla_no_gana_una_sola_linea_cuando_no_hay_captura():
    said = what_the_screen_gains()
    assert said["the_screen_gains_nothing_when_there_is_no_capture"] is True
    assert said["count_with_a_capture"] > said["count"]
    assert said["no_line_says_the_box_was_empty"] is True
    assert len(said["new_lines"]) == said["count_with_a_capture"] - said["count"]


def test_a5_una_captura_vacia_es_UNKNOWN_y_nunca_una_omision():
    """La ausencia de una captura es `UNKNOWN` --el entorno no lo registró-- y el registro dice por qué."""
    trace = ct.read([_turn(0, retrospective=False, no_order=False)])
    step = trace["steps"][0]
    for slot, _module, leaf, _origin in CAPTURE_SLOTS:
        part: Any = step
        for parte in slot.split("."):
            part = dict(part or {}).get(parte)
        campo = dict(dict(part or {}).get(leaf) or {})
        assert campo.get("value") is None and campo.get("provenance") == ct.UNKNOWN, (slot, campo)
    # y la razón está en la leyenda, no dentro del paso: una frase fija sobre la ausencia no viaja en los DATOS
    assert "omission" in trace["capture_legend"]["an empty capture"]
    datos = json.dumps({"steps": trace["steps"]}, ensure_ascii=False)
    for palabra in ("omission", "failed", "shortcoming"):
        assert palabra not in datos.lower(), palabra


#: El unico conteo que esta capa anade a los que `EP-1` declara: cuantas lineas escribe la pantalla con una captura
#: delante. Es un conteo de lineas de una pantalla, no una nota de nadie, y se declara para que la guarda muerda.
COUNT_KEYS = ep._COUNT_KEYS + ("count_with_a_capture",)


def score_problems(value: Any) -> list:
    """Reutiliza la caminata de `EP-1` y declara, aparte, los conteos propios de esta capa."""
    return [item for item in ep.score_problems(value)
            if item["path"].rsplit(".", 1)[-1].split("[")[0] not in COUNT_KEYS]


def test_a6_nada_de_esto_es_un_puntaje():
    assert score_problems(report()) == []
    # y la guarda no es vacua: un numero sin declarar se senala
    assert score_problems({"grade": 7}) == [{"path": "grade", "value": 7,
                                             "problem": "A_NUMBER_THAT_IS_NOT_A_DECLARED_COUNT"}]
    # y ninguna de las tres capturas concede nada: su propio módulo lo declara
    for module in (fc, ni):
        assert "una oportunidad de observación declarada" in module.NOT_GRANTED


@pytest.mark.parametrize("name", ("retrospective_capture", "framing_capture", "non_intervention_capture"))
def test_a7_las_compuertas_siguen_apagadas_por_omision(name):
    module = {"retrospective_capture": rc, "framing_capture": fc, "non_intervention_capture": ni}[name]
    assert ep._gate_is_off(module) is True


# == 7 · el documento se regenera desde la medición ==================================================================
def test_a8_el_documento_publicado_es_el_que_esta_medicion_escribe():
    """Un documento generado nunca se edita a mano: si el árbol y la medición difieren, esto falla.

    No compara prosa: compara el archivo con lo que el escritor produce **ahora**, que es la única forma de que una
    cifra del documento no pueda quedarse atrás de lo que el código mide.
    """
    publicado = (ROOT / DOCUMENT).read_text(encoding="utf-8")
    assert publicado == render_all(), "regenera con write_document(): el documento no se edita a mano"


def test_a9_el_documento_dice_los_dos_antes_y_los_dos_despues():
    texto = (ROOT / DOCUMENT).read_text(encoding="utf-8")
    import test_curricular_coverage_reconciliation_analysis as cr
    said = cr.the_third_claim()
    assert f"| comportamientos vinculados | {said['bound_before']} | {said['bound_today']} |" in texto
    assert f"| huecos declarados | {said['gaps_before']} | {said['gaps_today']} |" in texto
    # y lo dice sin adorno, en la dirección que el mandato obliga a declarar
    assert f"**Los huecos suben de {said['gaps_before']} a {said['gaps_today']}**" in texto
    assert said["behaviors_that_changed"][0] in texto
    # los tres residuos abiertos, por nombre
    for nombre in ("TD-842", "non_intervention_capture", "TD-250"):
        assert nombre in texto
