"""Tres cosas distintas que un registro no puede confundir (2026-12-21, línea curricular).

El encargo de esta línea pide **verificar** que el Management Trace mantiene separadas tres cosas, y que la capa
curricular no las junta al leerlas:

1. **lo que decidió el residente** — sus palabras y sus órdenes;
2. **lo que hizo el simulador por su cuenta** — un evento guionado, un tratamiento que el motor ejecuta sin que
   nadie lo pida, una orden que el motor registra y no modela;
3. **un fenómeno fisiológico** — el estado que se mueve solo, sin que nadie ordene nada.

La separación ya existe. Lo que faltaba era medirla con las tres en el **mismo** encuentro, que es donde se
confunden, y en la capa que las lee comportamiento por comportamiento.

Ninguna de estas pruebas juzga conducta, y ninguna convierte un conteo en un puntaje.
"""
import json
import re

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_view as cv
import curriculum

#: 1 · el residente: dice algo suyo y ordena algo que el motor ejecuta.
RESIDENT_TURN = {
    "trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
    "learner_input": "Give 250 mL of crystalloid now and reassess the refill in five minutes.",
    "execution_status": "executed",
    "reasoning": {"problem_representation": "Hypoperfusion after blood loss, integrating the refill and the rate.",
                  "management_priority": "Restore circulating volume first.",
                  "rationale": "The refill and the rate move together, which the pressure alone does not explain.",
                  "expected_effect": "I expect the refill to shorten.",
                  "reassessment_target": "Refill and heart rate in five minutes.",
                  "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                      "rationale": "stated", "expected_effect": "stated",
                                      "reassessment_target": "stated"}},
    "orders": [{"order_id": "t0:0", "canonical": "fluid normal saline 250 mL", "class": "fluid",
                "fate": "EXECUTED", "written_at_min": 0, "executed_at_min": 0}],
    "events": [{"kind": "fluid_infused", "minute": 2, "label": "250 mL infused", "source": "engine",
                "follows_orders": ["t0:0"]}],
    "observation_snapshot": {"minute": 5, "visible": {"sbp": 96, "hr": 112, "crt": 3},
                             "static_results_reported": [], "inconsistencies": []},
    "limitations": [], "results_pending": [],
    "state_before": {"observable": {"sbp": 88, "hr": 124, "crt": 4}},
    "state_after": {"observable": {"sbp": 96, "hr": 112, "crt": 3}},
}

#: 2 · el simulador: un evento guionado y una orden que el motor registra sin modelarla. El residente no dice nada.
SYSTEM_TURN = {
    "trace_schema": "management_trace_v1", "decision_time_min": 5, "response_time_min": 20,
    "learner_input": "Ask the nurse to keep an eye on him.", "execution_status": "executed",
    "reasoning": {},
    "orders": [{"order_id": "t1:0", "canonical": "nursing observation", "class": "nursing",
                "fate": "RECORDED_NOT_MODELLED", "written_at_min": 5, "executed_at_min": None}],
    "events": [{"kind": "rebleed", "minute": 12, "label": "A further bleed", "source": "engine",
                "follows_orders": []}],
    "observation_snapshot": {"minute": 20, "visible": {"sbp": 78, "hr": 132, "crt": 4},
                             "static_results_reported": [], "inconsistencies": []},
    "limitations": [{"kind": "scripted_event", "event": "rebleed", "minute": 12, "preventability": "not_modelled"},
                    {"kind": "recorded_not_modelled", "order_id": "t1:0", "span": "nursing observation"}],
    "results_pending": [],
    "state_before": {"observable": {"sbp": 96, "hr": 112, "crt": 3}},
    "state_after": {"observable": {"sbp": 78, "hr": 132, "crt": 4}},
}

#: 3 · la fisiología sola: nadie ordena nada, nadie dice nada, y el estado se mueve.
PHYSIOLOGY_TURN = {
    "trace_schema": "management_trace_v1", "decision_time_min": 20, "response_time_min": 35,
    "reasoning": {}, "orders": [], "events": [],
    "observation_snapshot": {"minute": 35, "visible": {"sbp": 70, "hr": 138, "crt": 5},
                             "static_results_reported": [], "inconsistencies": []},
    "limitations": [], "results_pending": [],
    "state_before": {"observable": {"sbp": 78, "hr": 132, "crt": 4}},
    "state_after": {"observable": {"sbp": 70, "hr": 138, "crt": 5}},
}

ENCOUNTER = [RESIDENT_TURN, SYSTEM_TURN, PHYSIOLOGY_TURN]
OFFERED = {"state": "yes", "eligible": True, "rule": "generation_target",
           "note": "The encounter was generated for this challenge."}


def _trace():
    return ct.read(ENCOUNTER, encounter={"case_id": "synthetic"})


def test_s1_the_record_itself_keeps_the_three_apart_in_the_same_encounter():
    trace = _trace()
    assert ct.problems(trace) == []
    resident, system, physiology = trace["steps"]
    # 1 · lo del residente lleva su propia procedencia, y su orden lleva la suerte que el registro de órdenes le dio
    assert resident["reasoning"]["problem_representation"]["provenance"] == ct.RESIDENT_EXPRESSED
    assert resident["action"]["orders"]["value"][0]["fate"] == "EXECUTED"
    assert resident["links"]["events_follow_orders"] == ["t0:0"], "el evento de ese turno sigue a SU orden"
    assert not resident["limitations"]["value"], "nada automático decidió en este turno"
    # 2 · lo del simulador queda donde no puede leerse como conducta, y dice de qué clase es
    kinds = {item["kind"] for item in system["limitations"]["value"]}
    assert kinds == {"scripted_event", "recorded_not_modelled"}
    assert system["action"]["orders"]["value"][0]["fate"] == "RECORDED_NOT_MODELLED", "pedido, no ejecutado"
    assert system["links"]["events_follow_orders"] == [], "el sangrado no sigue a ninguna orden suya"
    assert system["observed"]["events"]["value"][0]["kind"] == "rebleed"
    assert system["observed"]["events"]["provenance"] == ct.OBSERVED
    # 3 · la fisiología sola: el estado se movió, sin orden y sin palabras, y eso es todo lo que el paso dice
    assert physiology["action"]["orders"]["value"] is None
    assert physiology["action"]["text"]["provenance"] == ct.UNKNOWN
    moved = {item["field"]: item["direction"] for item in physiology["observed"]["changes"]["value"]}
    assert moved == {"sbp": "fell", "hr": "rose", "crt": "rose"}
    assert physiology["observed"]["changes"]["provenance"] == ct.OBSERVED
    assert not physiology["limitations"]["value"], "la fisiología no es una limitación del simulador"
    # y ningún paso mezcla las tres: lo que el residente expresó nunca lleva la procedencia del runtime
    for step in trace["steps"]:
        for slot in step["reasoning"].values():
            assert slot["provenance"] in (ct.RESIDENT_EXPRESSED, ct.UNKNOWN)
        assert step["observed"]["changes"]["provenance"] in (ct.OBSERVED, ct.UNKNOWN)


def test_s2_no_behavior_of_the_curriculum_reads_what_the_encounter_produced_as_conduct():
    """La regla, medida sobre los 33 comportamientos y no sobre un ejemplo: lo que produjo el encuentro viaja como
    CONTEXTO y nunca como evidencia del residente."""
    every = [item for challenge in curriculum.CHALLENGES for item in cb.bindings_of(challenge)]
    assert len(every) == 33
    for item in every:
        assert all(not cb._is_context(path) for path in item["reads"]), item
        assert all(cb._is_context(path) for path in item["context"]), item
        assert not (set(item["reads"]) & set(item["context"])), item
    # y los prefijos de contexto son exactamente las tres clases que el encuentro produce
    # `context.` entro el 2026-12-28 con la version `CT-2` del lector: el encuadre autorizado que el encuentro
    # entrega es material del encuentro, no conducta de la persona, asi que va EXACTAMENTE aqui. Lo que este
    # guarda protege no cambio: un comportamiento ligado solo a estas rutas sigue sin quedar `bound`, y las
    # dos listas siguen siendo disjuntas (se comprueba arriba, comportamiento por comportamiento).
    assert set(cb.CONTEXT_PREFIXES) == {"observed.", "state_before", "state_after", "available_information.",
                                        "context."}


def test_s3_an_automatic_intervention_is_never_the_resident_s_conduct():
    trace = _trace()
    # el comportamiento que compara la respuesta observada con la explicación: el cambio lo produjo el motor
    comparison = next(item for item in cb.bindings_of("R1-03") if item["context"])
    assert "observed.changes" in comparison["context"] and "observed.changes" not in comparison["reads"]
    # con el encuentro entero -- que SÍ lleva palabras del residente en su primer turno -- la evidencia que se
    # reporta son sólo las suyas, y el cambio del motor va aparte
    said = cb.classify(trace, comparison, opportunity=OFFERED)
    assert said["state"] == cb.OBSERVED
    assert all(not item["path"].startswith("observed.") for item in said["evidence"])
    assert said["context_evidence"], "lo que el motor mostró se enseña al lado, con su propio nombre"
    assert all(item["path"].startswith("observed.") for item in said["context_evidence"])
    # y en un encuentro donde SÓLO pasó lo automático, ningún comportamiento queda observado
    automatic = ct.read([SYSTEM_TURN], encounter={"case_id": "synthetic"})
    reading = cb.read(automatic, "R1-03")
    assert all(item["state"] != cb.OBSERVED for item in reading["behaviors"])
    # la capa de lectura marca el paso donde decidió el simulador, y no lo lee como ausencia de conducta
    framework = cv.Framework(id="T1", label="prueba", criteria=(
        cv.Criterion("T1a", "modelo", "¿qué dijo?", ("reasoning.problem_representation",)),))
    view = cv.interpret(automatic, framework)
    assert view["criteria"][0]["steps_where_the_simulator_decided"] == [1]
    absences = {item["absences"][0]["absence"] for item in view["criteria"][0]["absences"]}
    assert absences == {cv.NOT_EXPRESSED}, "no lo expresó no es el runtime no lo registró"
    assert view["criteria"][0]["absences"][0]["limitations"] == ["scripted_event", "recorded_not_modelled"]


def test_s4_a_physiological_phenomenon_is_never_the_resident_s_conduct_either():
    alone = ct.read([PHYSIOLOGY_TURN], encounter={"case_id": "synthetic"})
    assert alone["steps"][0]["observed"]["changes"]["value"], "el estado se movió"
    reading = cb.read(alone, "R2-01")
    assert all(item["state"] != cb.OBSERVED for item in reading["behaviors"]), \
        "un deterioro fisiológico no es evidencia de que nadie hiciera nada"
    # ni siquiera cuando el comportamiento habla de integrar varias observaciones: lo que se lee es lo que DIJO
    integration = next(item for item in cb.bindings_of("R2-01")
                       if item["behavior_id"] == "R2-01·b1")
    assert integration["reads"] == ["reasoning.problem_representation"]
    assert integration["context"] == ["available_information.visible_at_the_decision"]
    assert cb.classify(alone, integration, opportunity=OFFERED)["state"] != cb.OBSERVED
    # y con sus palabras delante, lo observado sigue siendo contexto y no evidencia
    whole = cb.classify(_trace(), integration, opportunity=OFFERED)
    assert whole["state"] == cb.OBSERVED
    assert [item["path"] for item in whole["evidence"]] == ["reasoning.problem_representation"] * 1
    assert all(item["path"].startswith("available_information.") for item in whole["context_evidence"])


def test_s5_the_separation_is_reported_and_never_counted():
    trace = _trace()
    reading = cb.read(trace, "R1-03")
    assert sum(reading["states"].values()) == len(reading["behaviors"]) == 3
    said = json.dumps({key: value for key, value in reading.items() if key != "what_this_is_not"})
    for word in ("score", "grade", "percentile", "rank", "satisfactory", "pass", "fail", "level"):
        assert not re.search(rf"\b{word}\w*\b", said, re.I), word
    # el registro no se escribe al leerlo, con las tres clases dentro
    fingerprint = trace["trace_digest"]
    for challenge in ("R1-03", "R2-01", "R1-07"):
        cb.read(trace, challenge)
    assert trace["trace_digest"] == fingerprint == _trace()["trace_digest"], "mismo encuentro, mismo registro"
