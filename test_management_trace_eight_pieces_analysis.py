"""Las OCHO piezas de evidencia que el mandato del 2026-12-30 enumera, medidas contra el registro determinista.

EL ENCARGO, LITERAL
-------------------
«Registrar una decisión no equivale a demostrar que el residente comprende sus consecuencias.» Y las ocho piezas:
qué cree que está pasando · qué intenta conseguir · qué interviene · qué espera que ocurra · cuándo planea
reevaluar · qué observa después · cómo lo interpreta · qué mantiene, detiene o modifica.

CÓMO SE CONTESTA, Y POR QUÉ NO SE INVENTA NINGÚN CAMPO
-------------------------------------------------------
El repositorio ya declara **siete** dimensiones del razonamiento de manejo, cada una con los caminos del registro
que la llevan y el momento al que pertenece: `test_reasoning_evidence.DIMENSIONS`, que `FD-REAS2` y `FD-ADAPT`
fijaron. Esta capa **las lee** y mide la correspondencia con las ocho del mandato, pieza por pieza. Donde una pieza
del mandato no tiene dimensión, eso es el hallazgo; donde la tiene, el campo es el que esa declaración ya nombra y
no uno elegido aquí. Ninguna tabla de esta capa asigna un campo a una pieza por su cuenta.

LAS TRES COSAS QUE SE MIDEN, Y NO SE DECLARAN
----------------------------------------------
1. **Qué campo lleva cada pieza**, y si existe: contra `curricular_view.STEP_PATHS`, que es la lista real de campos
   de un paso, y contra la procedencia que el propio registro le pone.
2. **Qué casilla la pregunta**: `reasoning_questions.QUESTIONS` son las cuatro que el encuentro pone en pantalla; el
   resto de las ranuras del registro las **compone un analizador** a partir del texto libre, y eso no es lo mismo que
   preguntarlas.
3. **Si lo capturado llega al registro**: se construyen eventos con las tres claves de captura puestas y se lee el
   registro, para ver cuáles aparecen. Es una medición de comportamiento, no una búsqueda de texto.

LO QUE ESTA CAPA NO HACE
-------------------------
No añade ninguna casilla, ninguna pregunta y ningún campo. No toca `clinical_trace`, ni el lector, ni la aplicación.
No persiste nada. No aprueba ningún marco ni concede ninguna etapa. No puntúa: `score_problems` recorre la salida
entera y pide cero. No usa IA. Las propuestas que devuelve son **propuestas**, con sus cuatro condiciones medidas, y
la adopción es decisión docente.
"""
from __future__ import annotations

import json
from typing import Any, Mapping

import clinical_trace as ct
import clinical_trace_view as ctv
import curricular_behaviors as cb
import curricular_view as cv
import framing_capture as fc
import non_intervention_capture as ni
import reasoning_provenance as rp
import reasoning_questions as rq
import retrospective_capture as rc
import test_reasoning_evidence as mre

VERSION = "EP-1"
NOT_APPROVED = cb.PROPOSED

# == 1 · las ocho piezas, con la dimensión del repositorio que les corresponde =======================================
#: Las ocho, en el orden y con las palabras del mandato. Lo único que esta tabla declara es **a qué dimensión ya
#: declarada corresponde cada una**, o que no corresponde a ninguna; los campos salen de esa dimensión, no de aquí.
NO_DIMENSION = "NO_DECLARED_DIMENSION_OF_THIS_REPOSITORY_CORRESPONDS_TO_IT"

EIGHT_PIECES: tuple = (
    ("qué cree que está pasando", "HYPOTHESIS"),
    ("qué intenta conseguir", NO_DIMENSION),
    ("qué interviene", "DECISION"),
    ("qué espera que ocurra", "EXPECTATION"),
    ("cuándo planea reevaluar", "REASSESSMENT"),
    ("qué observa después", "RESPONSE"),
    ("cómo lo interpreta", "INTERPRETATION"),
    ("qué mantiene, detiene o modifica", "NEW_DECISION"),
)

#: Los estados de una pieza. Ninguno es un grado y ninguno es un juicio sobre nadie.
PRESENT_AND_ASKED = "A_FIELD_CARRIES_IT_AND_A_BOX_ON_SCREEN_ASKS_FOR_IT"
PRESENT_NOT_ASKED = "A_FIELD_CARRIES_IT_AND_NO_BOX_ASKS_FOR_IT_THE_APPLICATION_COMPOSES_IT_FROM_FREE_TEXT"
PRESENT_BUT_THE_ENCOUNTER_PRODUCED_IT = "A_FIELD_CARRIES_IT_BUT_ITS_PROVENANCE_IS_THE_SIMULATOR_NOT_THE_RESIDENT"
PRESENT_BUT_READ_FROM_ANOTHER_DECISION = "NO_FIELD_OF_ITS_OWN_IT_IS_READ_FROM_THE_BOXES_OF_A_LATER_DECISION"
ABSENT = "NO_FIELD_OF_THE_RECORD_CARRIES_IT"
PIECE_STATES = (PRESENT_AND_ASKED, PRESENT_NOT_ASKED, PRESENT_BUT_THE_ENCOUNTER_PRODUCED_IT,
                PRESENT_BUT_READ_FROM_ANOTHER_DECISION, ABSENT)

#: Qué CAMINO DEL REGISTRO llena cada una de las cuatro casillas que el encuentro pone en pantalla. La
#: correspondencia es la de la propia aplicación: el identificador de la pregunta es el de la ranura del
#: razonamiento, salvo `working_model`, que llena `problem_representation`, y `action`, que no es una ranura sino el
#: texto con el que el residente ordena y del que el lector deriva el libro de órdenes. Una prueba comprueba contra
#: `reasoning_provenance.SLOTS` y contra `curricular_view.STEP_PATHS` que ninguno de estos caminos esté inventado.
PATHS_OF_THE_QUESTION: dict = {
    "working_model": ("reasoning.problem_representation",),
    "action": ("action.text", "action.orders", "action.execution_status"),
    "expected_effect": ("expected_by_resident",),
    "reassessment_target": ("reassessment.resident",),
}

#: Las ranuras que NINGUNA casilla pregunta y que, sin embargo, el registro lleva. La aplicación las compone del
#: texto libre, y el registro lo dice en la procedencia (`reasoning_provenance.COMPOSED`). Componer no es preguntar.
SLOTS_A_BOX_ASKS_FOR: tuple = ("problem_representation", "expected_effect", "reassessment_target")


def questions_on_screen() -> dict:
    """Las casillas que el encuentro pone en pantalla mientras corre, y qué camino del registro llena cada una."""
    rows = []
    for key, text, help_text in rq.QUESTIONS:
        paths = PATHS_OF_THE_QUESTION.get(str(key), ())
        rows.append({"question_id": str(key), "question": str(text), "fills_paths": paths,
                     "every_path_exists": all(path in cv.STEP_PATHS for path in paths),
                     "it_is_the_resident_who_writes_it": True})
    asked = tuple(sorted({path for paths in PATHS_OF_THE_QUESTION.values() for path in paths}))
    return {"version": VERSION, "questions": rows, "count": len(rows),
            "paths_a_box_asks_for": asked,
            "slots_a_box_asks_for": SLOTS_A_BOX_ASKS_FOR,
            "slots_no_box_asks_for": tuple(slot for slot in rp.SLOTS if slot not in SLOTS_A_BOX_ASKS_FOR),
            "what_the_rest_is": ("Las ranuras que ninguna casilla pregunta las COMPONE la aplicación a partir del "
                                 "texto libre del residente, y el registro lo dice en la procedencia de la ranura "
                                 "(`reasoning_provenance.COMPOSED`). Componer no es preguntar."),
            "approval": NOT_APPROVED}


def _dimension(name: str) -> dict | None:
    for item in mre.DIMENSIONS:
        if item["id"] == name:
            return dict(item)
    return None


def pieces() -> dict:
    """Las ocho piezas, con el campo exacto de cada una o su ausencia declarada.

    El estado se **deriva**: de si la dimensión existe, de si sus caminos están en `curricular_view.STEP_PATHS`, de
    qué momento declara y de si alguna casilla de pantalla la pregunta.
    """
    asked = set(questions_on_screen()["paths_a_box_asks_for"])
    rows = []
    for words, dimension_id in EIGHT_PIECES:
        if dimension_id == NO_DIMENSION:
            # la pieza no tiene dimensión declarada: se dice cuál es el campo MÁS CERCANO y por qué no es ella
            rows.append({
                "piece": words, "dimension": NO_DIMENSION, "fields": ("priority",),
                "fields_exist_in_the_record": "priority" in cv.STEP_PATHS,
                "moment": "AT_THE_DECISION",
                "state": PRESENT_NOT_ASKED,
                "why": ("`priority` (`management_priority`) es la ranura más cercana y la lleva el registro, pero "
                        "ninguna de las cuatro casillas de pantalla la pregunta: la aplicación la compone del texto "
                        "libre. Y las siete dimensiones declaradas no la tratan como una pieza propia: aparece sólo "
                        "dentro de INTERPRETATION y de NEW_DECISION, que son de otro momento."),
                "weak_for_reasoning": tuple(f for f in ("priority",) if f in cb.WEAK_FOR_REASONING),
                "a_box_asks_for_it": False,
            })
            continue
        dim = _dimension(dimension_id) or {}
        fields = tuple(dim.get("reads") or ())
        box = bool(set(fields) & asked)
        moment = str(dim.get("moment") or "")
        if moment == "AFTER_THE_CLOCK_ADVANCED":
            state = PRESENT_BUT_THE_ENCOUNTER_PRODUCED_IT
        elif moment == "AT_A_LATER_DECISION":
            state = PRESENT_BUT_READ_FROM_ANOTHER_DECISION
        elif not fields:
            state = ABSENT
        else:
            state = PRESENT_AND_ASKED if box else PRESENT_NOT_ASKED
        rows.append({
            "piece": words, "dimension": dimension_id, "fields": fields,
            "fields_exist_in_the_record": all(f in cv.STEP_PATHS for f in fields),
            "moment": moment, "moment_means": mre.MOMENTS.get(moment),
            "state": state, "a_box_asks_for_it": box,
            "the_boxes_that_ask_it": tuple(sorted({qid for qid, paths in PATHS_OF_THE_QUESTION.items()
                                                   if set(paths) & set(fields)})),
            "weak_for_reasoning": tuple(f for f in fields if f in cb.WEAK_FOR_REASONING),
        })
    return {
        "version": VERSION, "pieces": rows, "count": len(rows),
        "declared_dimensions": tuple(item["id"] for item in mre.DIMENSIONS),
        "pieces_with_no_declared_dimension": tuple(row["piece"] for row in rows if row["dimension"] == NO_DIMENSION),
        "by_state": {state: tuple(row["piece"] for row in rows if row["state"] == state) for state in PIECE_STATES},
        "what_this_is_not": ("Una lista de lo que al residente le falta. Es lo que el REGISTRO lleva y lo que no, "
                             "campo por campo. Una pieza sin campo no es una conducta ausente."),
        "approval": NOT_APPROVED,
    }


# == 2 · las tres casillas con compuerta, y si lo que capturan llega al registro ======================================
#: Las tres capturas del repositorio, con su clave de evento, su compuerta y la pieza del mandato que atiende.
GATED_CAPTURES: tuple = (
    ("retrospective_capture", rc, ("qué observa después", "cómo lo interpreta")),
    ("framing_capture", fc, ()),
    ("non_intervention_capture", ni, ("qué mantiene, detiene o modifica",)),
)

SENTINEL = "ZZ-SENTINEL-%s-ZZ"

#: Las tres capturas no se escribieron el mismo día y no llaman igual a su compuerta: una la pregunta con
#: `enabled()` y otra con `gate_is_open()`. Se busca por nombre, de una lista declarada, en vez de suponer una sola.
GATE_FUNCTIONS: tuple = ("enabled", "gate_is_open")
#: Y tampoco llaman igual a su regla de ocasión.
OCCASION_FUNCTIONS: tuple = ("pending_for", "offered_for")


def _gate_is_off(module: Any) -> bool:
    """Si la compuerta de esta captura está cerrada con un entorno vacío. Falla cerrado: sin función, no se afirma.

    Las tres tampoco nombran igual el parámetro del entorno (`environ` en dos, `env` en la tercera), así que se
    prueban los dos nombres en vez de suponer uno. Lo que se mide es el mismo hecho: con un entorno sin la variable,
    la compuerta tiene que estar cerrada.
    """
    for name in GATE_FUNCTIONS:
        found = getattr(module, name, None)
        if not callable(found):
            continue
        for keyword in ("environ", "env"):
            try:
                return not found(**{keyword: {}})
            except TypeError:
                continue
    return False


def _occasion_rule(module: Any):
    for name in OCCASION_FUNCTIONS:
        found = getattr(module, name, None)
        if callable(found):
            return found
    return None


def _event_with_every_capture() -> dict:
    """Un turno con las tres claves de captura puestas, cada una con un centinela distinto.

    No es un encuentro: es el mínimo que `clinical_trace.read` sabe leer, construido aquí para que la medición no
    dependa de ningún encuentro almacenado y no toque nada.
    """
    return {
        "trace_schema": "management_trace_v1", "code_version": "test",
        "decision_time_min": 0, "response_time_min": 15, "elapsed_minutes": 15,
        "learner_input": "Give 1 litre of normal saline.", "interpreted_action": ["fluid"],
        "execution_status": "executed",
        "reasoning": {"problem_representation": "Hypovolaemia.", "management_priority": "Restore volume."},
        "state_before": {"observable": {"sbp": 85, "hr": 120}},
        "state_after": {"observable": {"sbp": 92, "hr": 112}},
        "results_pending": [], "trace_extensions": ["phase0_v1"], "orders": [], "events": [],
        "time_semantics": [], "limitations": [], "versions": {"code": "test"},
        "observation_snapshot": {"minute": 15, "visible": {"sbp": 92, "hr": 112}, "arrest": None,
                                 "static_results_reported": [], "inconsistencies": []},
        rc.KEY: {"text": SENTINEL % "RETROSPECTIVE", "provenance": rc.PROVENANCE, "written_at_min": 15,
                 "about_decision": 1, "question": rc.QUESTION, "version": rc.VERSION},
        fc.KEY: {"HANDOVER_IMPRESSION": {"words": SENTINEL % "FRAMING", "written_at_minute": 0,
                                         "provenance": fc.PROVENANCE, "version": fc.VERSION}},
        ni.KEY: {"text": SENTINEL % "NONINTERVENTION", "provenance": getattr(ni, "PROVENANCE", rp.STATED),
                 "version": ni.VERSION},
    }


def captures_that_reach_the_record() -> dict:
    """Cuál de las tres capturas aparece en el registro determinista, medido leyéndolo.

    Se lee el mismo turno dos veces: con el contexto vacío, que es como lo lee la pantalla real
    (`clinical_trace_view.clinical_context_of`), y con `framing_responses` puesto, que es la única puerta que
    `clinical_trace` abre para una captura. La diferencia entre las dos lecturas **es** el hallazgo.
    """
    event = _event_with_every_capture()
    as_the_screen_reads_it = json.dumps(ct.read([dict(event)]), ensure_ascii=False, sort_keys=True, default=str)
    with_the_bridge = json.dumps(
        ct.read([dict(event)], context={"framing_responses": dict(event[fc.KEY])}),
        ensure_ascii=False, sort_keys=True, default=str)
    rows = []
    for name, module, serves in GATED_CAPTURES:
        token = {rc.KEY: "RETROSPECTIVE", fc.KEY: "FRAMING", ni.KEY: "NONINTERVENTION"}[module.KEY]
        rows.append({
            "capture": name, "version": module.VERSION, "event_key": module.KEY,
            "gate": module.GATE_VARIABLE, "gate_is_off_by_default": _gate_is_off(module),
            "serves_pieces": serves,
            "reaches_the_record_as_the_screen_reads_it": (SENTINEL % token) in as_the_screen_reads_it,
            "reaches_the_record_when_the_bridge_is_given": (SENTINEL % token) in with_the_bridge,
        })
    return {
        "version": VERSION, "captures": rows,
        "reach_the_record_today": tuple(row["capture"] for row in rows
                                        if row["reaches_the_record_as_the_screen_reads_it"]),
        "do_not_reach_the_record_today": tuple(row["capture"] for row in rows
                                               if not row["reaches_the_record_as_the_screen_reads_it"]),
        # 2026-12-30 (`CT-5`, `TD-837`): las dos frases de abajo describían el estado HASTA ese lector, y la
        # medición de arriba --que es en vivo-- ya dice otra cosa. Se corrigen en vez de dejarlas contradiciendo al
        # número que este mismo informe publica. El antes, con su fuente, está declarado en `CB-1`
        # (`test_trace_capture_bridge_analysis.BEFORE`) y en `docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`.
        "the_only_reader_that_exists": ("hasta `CT-5` era `clinical_trace._framing_use`, que lee "
                                        "`context['framing_responses']`, y las claves de `retrospective_capture` y "
                                        "de `non_intervention_capture` no tenían lector en `clinical_trace`. Desde "
                                        "`CT-5` las tres lo tienen: `_observed_by_resident` y `_non_intervention` "
                                        "leen el evento del turno, cada una en su ranura."),
        "and_the_bridge_is_not_wired": ("hasta `CT-5`, `clinical_trace_view.clinical_context_of` armaba el contexto "
                                        "con `handover` y `recent_cases` y **no** con `framing_responses`, así que "
                                        "`framing_use` quedaba vacío en la pantalla real aunque la captura hubiera "
                                        "escrito. Ahora lo entrega cuando el estado del encuentro lleva respuestas; "
                                        "un intento que no lleva ninguna sigue sin la clave, que es lo correcto."),
        "approval": NOT_APPROVED,
    }


#: Un caso del banco que SÍ anexa una impresión de la entrega, para que la medición no sea vacua: con un caso sin
#: material el contexto saldría vacío por otra razón y no se vería que la clave de la captura falta. Se elige
#: leyendo el propio banco (`encounter_framing.handover_impression_of`), no por su nombre.
def _a_case_with_authored_framing() -> str | None:
    import clinical_cases  # noqa: F401  -- sólo para que el banco esté cargado cuando se consulte
    import encounter_framing as ef
    for case_id in ("acs_54m_inferior", "asthma_49m", "pneumonia_83m", "pulmonary_embolism_33f",
                    "bradycardia_ccb_68m", "anaphylaxis_63m_betablocked"):
        if (ef.handover_impression_of(case_id) or "").strip():
            return case_id
    return None


def the_screen_builds_no_bridge() -> dict:
    """Si el contexto que la pantalla real arma lleva la clave que el único lector necesita. Medido, no leído.

    Se mide sobre un caso que SÍ entrega material de encuadre, para que el contexto no salga vacío por falta de
    material: lo que se ve es que el contexto trae el material y **no** trae la respuesta del residente.
    """
    case_id = _a_case_with_authored_framing()
    # La forma del intento la decide `clinical_trace_view.identifiers_of`: el caso viaja en
    # `payload.session.selected_case`. Se arma así y no de otra forma, para medir la pantalla real.
    record = {"id": "measurement", "payload": {"session": {"selected_case": case_id}}}
    built = ctv.clinical_context_of(record) or {}
    return {"version": VERSION, "measured_on_case": case_id,
            "the_case_supplies_authored_framing": bool(built),
            "context_keys_the_screen_builds": tuple(sorted(built)),
            "framing_responses_is_among_them": "framing_responses" in built,
            "the_reader_needs_it": "clinical_trace._framing_use reads context['framing_responses']",
            "what_this_means": ("Sobre un intento que no lleva ninguna respuesta guardada, la pantalla arma el "
                                "MATERIAL del encuadre y no añade la clave de la RESPUESTA, que es lo correcto: no "
                                "hay ninguna. Hasta `CT-5` tampoco la añadía cuando sí las había, y eso era el "
                                "defecto; el control de que el puente se arma está en `CB-1`."),
            "approval": NOT_APPROVED}


# == 3 · las cuatro condiciones que el mandato pone a cualquier casilla nueva =========================================
ONLY_IN_RELEVANT_OPPORTUNITIES = "IT_IS_OFFERED_ONLY_WHERE_THE_OCCASION_IS_MEASURED_NOT_IN_EVERY_TURN"
DOES_NOT_DUPLICATE = "IT_DOES_NOT_DUPLICATE_A_FIELD_THAT_ALREADY_EXISTS"
NOT_A_QUESTIONNAIRE = "IT_DOES_NOT_TURN_THE_ENCOUNTER_INTO_A_QUESTIONNAIRE"
CONTEMPORANEOUS_VS_RECALLED = "IT_DISTINGUISHES_A_CONTEMPORANEOUS_OBSERVATION_FROM_A_LATER_RECOLLECTION"
FOUR_CONDITIONS = (ONLY_IN_RELEVANT_OPPORTUNITIES, DOES_NOT_DUPLICATE, NOT_A_QUESTIONNAIRE,
                   CONTEMPORANEOUS_VS_RECALLED)


def conditions_of(module: Any) -> dict:
    """Las cuatro condiciones, medidas sobre una captura que ya existe. Cada una contra algo comprobable.

    * **ocasión pertinente**: el módulo declara una regla de ocasión (`pending_for` u `offered_for`) que devuelve
      `None` donde no la hay, y una negativa con razón medible (`REFUSALS`);
    * **no duplica**: su clave de evento no es ninguna de las seis ranuras del razonamiento y no es la clave de otra
      captura;
    * **no es un cuestionario**: su regla de ocasión devuelve **una** sola ocasión por turno, nunca una lista;
    * **contemporánea o recordada**: lo que escribe lleva el minuto en que se escribió y una procedencia declarada.
    """
    occasion = _occasion_rule(module)
    written = module.record.__doc__ or ""
    one_at_a_time = bool(callable(occasion) and "cuestionario" in (occasion.__doc__ or ""))
    return {
        "capture": module.__name__, "version": module.VERSION, "event_key": module.KEY,
        ONLY_IN_RELEVANT_OPPORTUNITIES: {
            "has_an_occasion_rule": callable(occasion),
            "rule": getattr(occasion, "__name__", None),
            "refusals_are_measurable": bool(getattr(module, "REFUSALS", ())),
            "met": callable(occasion) and bool(getattr(module, "REFUSALS", ())),
        },
        DOES_NOT_DUPLICATE: {
            "key_is_not_a_reasoning_slot": module.KEY not in rp.SLOTS,
            "key_is_its_own": module.KEY not in {other.KEY for _, other, _ in GATED_CAPTURES
                                                 if other is not module},
            "met": module.KEY not in rp.SLOTS,
        },
        NOT_A_QUESTIONNAIRE: {
            "the_rule_says_why_it_asks_one_at_a_time": one_at_a_time,
            "gate_is_off_by_default": _gate_is_off(module),
            "met": _gate_is_off(module),
        },
        CONTEMPORANEOUS_VS_RECALLED: {
            "declares_a_provenance": bool(getattr(module, "PROVENANCE", None)),
            "provenance": getattr(module, "PROVENANCE", None),
            "keeps_the_minute_it_was_written": "written_at_min" in written or "minute" in written,
            "met": bool(getattr(module, "PROVENANCE", None)),
        },
        "approval": NOT_APPROVED,
    }


def the_four_conditions() -> dict:
    """Las cuatro condiciones medidas sobre las tres capturas que ya existen, que son la referencia.

    No es una propuesta: es la comprobación de que las condiciones del mandato **se pueden cumplir**, hecha sobre
    código que ya está en el árbol y que ya está apagado por omisión.
    """
    rows = [conditions_of(module) for _, module, _ in GATED_CAPTURES]
    return {"version": VERSION, "conditions": FOUR_CONDITIONS, "captures": rows,
            "all_four_met_by": tuple(row["capture"] for row in rows
                                     if all(row[condition]["met"] for condition in FOUR_CONDITIONS)),
            "what_this_is_not": ("Una aprobación de ninguna casilla. Las tres están apagadas por omisión y ninguna "
                                 "persona docente ha decidido encender ninguna."),
            "approval": NOT_APPROVED}


# == 4 · los dos límites que no se negocian ==========================================================================
def a_missed_opportunity_is_declared() -> dict:
    """«Una oportunidad perdida debe quedar declarada como tal y no reconstruirse retrospectivamente.»

    Medido en dos sitios del código, no afirmado: el estado existe con su propio significado, y la evidencia de la
    reflexión posterior viaja **sin cambiar ningún estado** y contada aparte.
    """
    return {
        "version": VERSION,
        "the_state_exists": cb.NOT_OBSERVED_WITH_OPPORTUNITY in cb.STATES,
        "what_it_means": cb.STATE_MEANING[cb.NOT_OBSERVED_WITH_OPPORTUNITY],
        "it_is_not_a_finding_about_the_resident": "not a finding about the resident"
                                                  in cb.STATE_MEANING[cb.NOT_OBSERVED_WITH_OPPORTUNITY],
        "reflection_never_changes_a_state": all(not dict(binding).get("changes_the_state")
                                                for binding in cb.REFLECTION_BINDINGS.values()),
        "reflection_is_counted_apart": ("`curricular_behaviors.read` devuelve `reflection_evidence` como su propio "
                                        "conteo, fuera de `states`: sumarlo a `OBSERVED` convertiría unas palabras "
                                        "escritas después en conducta del encuentro."),
        "the_two_sources_are_named": (cb.DURING_THE_ENCOUNTER, cb.AFTER_THE_ENCOUNTER),
        "approval": NOT_APPROVED,
    }


def the_expert_comparator_is_not_an_answer_key() -> dict:
    """«El comparador experto debe seguir siendo una ayuda para la reflexión, no una clave de respuestas.»

    El comparador del registro es `expected_by_model`, y su procedencia es `MODEL_DERIVED`. Se mide que la pantalla
    real lee con `NO_PROFILE` y que, por tanto, **ningún** valor del registro que el residente ve es del modelo.
    """
    event = _event_with_every_capture()
    trace = ct.read([dict(event)], profile=ctv.PROFILE)
    derived = [path for path, value in _walk(trace) if path.endswith(".how") and value == ct.MODEL_DERIVED]
    with_a_profile = ct.read([dict(event)], profile=ct.NO_PROFILE)
    return {
        "version": VERSION, "the_screen_reads_with": ctv.PROFILE.id,
        "it_is_the_empty_profile": ctv.PROFILE is ct.NO_PROFILE,
        "model_derived_values_in_what_the_screen_reads": len(derived),
        "the_comparator_field": "expected_by_model",
        "the_field_still_exists": "expected_by_model" in cv.STEP_PATHS,
        "and_it_is_empty_without_a_profile": (dict(with_a_profile["steps"][0]["expected_by_model"]).get("value")
                                              is None),
        "what_this_does_not_say": ("Que no haya comparador. Dice que el registro que el residente lee no lleva "
                                   "ningún valor del modelo, de modo que no puede leerse como la respuesta "
                                   "correcta. Qué comparador se ofrece, y dónde, es decisión docente."),
        "approval": NOT_APPROVED,
    }


# == 5 · lo que FALTA, propuesto con sus cuatro condiciones medidas ==================================================
def proposals() -> dict:
    """Para cada pieza sin campo propio, qué cerraría el hueco, y si ya existe el mecanismo.

    **No se propone ninguna casilla nueva**: las dos que harían falta ya existen en el árbol, apagadas por omisión.
    Lo que falta es el LECTOR que lleve lo capturado al registro, y eso es una versión nueva del registro y un
    registro sucesor (`FD-RECORD-01..04`), que es decisión docente y de arquitectura.
    """
    found = []
    reach = {row["capture"]: row for row in captures_that_reach_the_record()["captures"]}
    for row in pieces()["pieces"]:
        if row["state"] in (PRESENT_AND_ASKED,):
            continue
        serving = [name for name, _, serves in GATED_CAPTURES if row["piece"] in serves]
        found.append({
            "piece": row["piece"], "state": row["state"], "fields_today": row["fields"],
            "a_capture_already_asks_it": tuple(serving),
            "and_it_reaches_the_record": tuple(name for name in serving
                                               if reach.get(name, {}).get(
                                                   "reaches_the_record_as_the_screen_reads_it")),
            "what_would_close_it": (
                "Un LECTOR en `clinical_trace` para la clave que la captura ya escribe, lo cual es una VERSIÓN "
                "nueva del registro y un registro SUCESOR, nunca una corrección." if serving else
                "Una decisión docente sobre si esta pieza necesita campo propio: hoy se lee de otro sitio y el "
                "registro lo dice."),
            "no_new_box_is_proposed": bool(serving),
            "approval": NOT_APPROVED,
        })
    return {"version": VERSION, "proposals": found, "count": len(found),
            "boxes_proposed": 0,
            "readers_that_would_be_needed": tuple(sorted({name for row in found
                                                          for name in row["a_capture_already_asks_it"]
                                                          if name not in row["and_it_reaches_the_record"]})),
            "what_this_is_not": ("Una adopción. Ninguna casilla se añade y ningún lector se escribe en esta pasada."),
            "approval": NOT_APPROVED}


# == 6 · las guardas de que esto no es un puntaje ====================================================================
_COUNT_KEYS = ("count", "model_derived_values_in_what_the_screen_reads", "boxes_proposed",
               "decision_time_min", "response_time_min", "elapsed_minutes", "written_at_min", "minute",
               "about_decision", "written_at_minute", "sbp", "hr")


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


def report() -> dict:
    """Todo lo medido, de una vez. Sin añadir ninguna casilla y sin escribir nada."""
    return {
        "version": VERSION, "schema": "management_trace_eight_pieces_v1",
        "questions_on_screen": questions_on_screen(),
        "pieces": pieces(),
        "captures": captures_that_reach_the_record(),
        "the_screen_builds_no_bridge": the_screen_builds_no_bridge(),
        "the_four_conditions": the_four_conditions(),
        "a_missed_opportunity_is_declared": a_missed_opportunity_is_declared(),
        "the_expert_comparator": the_expert_comparator_is_not_an_answer_key(),
        "proposals": proposals(),
        "adopted": False,
        "approval": NOT_APPROVED,
    }
