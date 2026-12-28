"""Los huecos que quedan en Medicina de Urgencia, y por qué hoy no se pueden cerrar — medido, no afirmado.

Qué encontró este ciclo (2026-12-21).

1. **El conteo**. El encargo hablaba de 8 comportamientos sin vincular. En la base `966d50a` ya son **4**: la
   consolidación anterior cerró cuatro contra ranuras del registro que ya existían. Estas pruebas miden el estado
   real del programa, no el número de un encargo, y lo exigen en las dos direcciones.

2. **El costo de cerrar los cuatro que quedan**, con nombres de campo y de módulo y en tres patas que se
   comprueban por separado: la aplicación nunca llena el `arrival` que el registro reserva; ningún campo de un
   paso es una ruta de encuadre; y un criterio que nombra una **se rechaza al declararse**. Por eso los dos huecos
   de encuadre exigen una versión nueva del registro, y no «un vínculo más».

3. **Un agujero real en la negativa del marco provisional**, hallado al probar la ruta y ya reparado aquí. La
   negativa a leer evidencia real dependía de `document_state`, y **sólo `curricular_registry` lo ponía**: un
   programa declarado derecho por `curricular_program` —con `verified_by` diciendo «nobody has verified this»—
   no llevaba estado, `framework_of` no emitía `may_read_evidence` y `curricular_view.interpret`, que sólo
   rechaza un `False` explícito, **leía un encuentro real contra un currículo que nadie verificó**. Ahora el
   estado se declara con el documento, su valor por omisión es «no verificado» y `framework_of` emite siempre la
   respuesta: la negativa viaja **dentro** del marco, no en el llamador.

Ninguna de estas pruebas aprueba un marco, declara una oportunidad ni puntúa nada.
"""
import json

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv

#: Los dos huecos cuyo material el ENCUENTRO sí entrega, y los dos cuya evidencia estaría en la reflexión.
FRAMING_GAPS = ("R1-07·b1", "R2-03·b2")
REFLECTION_GAPS = ("R1-06·b1", "R1-06·b2")

EVENT = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
         "learner_input": "Give 250 mL of crystalloid and reassess in five minutes.",
         "execution_status": "executed",
         "reasoning": {"problem_representation": "Hypoperfusion after blood loss.",
                       "management_priority": "Restore circulating volume.",
                       "expected_effect": "I expect the pressure to rise.",
                       "slot_provenance": {"problem_representation": "stated", "management_priority": "stated",
                                           "expected_effect": "stated"}},
         "state_before": {"observable": {"sbp": 88, "hr": 124}},
         "state_after": {"observable": {"sbp": 96, "hr": 112}}}


def test_h1_the_remaining_gaps_are_four_and_each_one_says_what_it_lacks():
    program = cr.emergency_medicine()
    assert program["behaviors"] == 33 and program["bound"] == 29
    gaps = program["mechanism_gaps"]
    assert sorted(item["behavior_id"] for item in gaps) == sorted(FRAMING_GAPS + REFLECTION_GAPS)
    # cada hueco dice de QUÉ clase de problema se trata, de dónde se leyó y qué lo cerraría
    for item in gaps:
        declared = item["declared_gap"]
        assert declared is not None, item["behavior_id"]
        assert declared["class"] in cb.GAP_CLASSES
        assert declared["source"] and declared["what_would_close_it"] and declared["why"]
        assert declared["approval"] == cb.PROPOSED
    classes = {item["behavior_id"]: item["declared_gap"]["class"] for item in gaps}
    assert {classes[name] for name in FRAMING_GAPS} == {cb.GAP_AUTHORED_FRAMING}
    assert {classes[name] for name in REFLECTION_GAPS} == {cb.GAP_REFLECTION}
    # y en la otra dirección: cada motivo declarado nombra un comportamiento que de verdad no se vincula
    for behavior_id in cb.DECLARED_GAPS:
        challenge = behavior_id.split("·")[0]
        found = next(item for item in cb.bindings_of(challenge) if item["behavior_id"] == behavior_id)
        assert found["bound"] is False, behavior_id


def test_h2_the_two_framing_gaps_cannot_be_closed_with_what_exists_today():
    """Tres patas, cada una comprobada por separado. Ninguna se puede saltar con un vínculo más."""
    # 1 · el registro RESERVA la ranura del arribo, y la aplicación nunca la llena: la única lectura real del
    #     simulador es `clinical_trace_view.trace_of`, y no pasa `arrival`
    import clinical_trace_view
    import inspect
    source = inspect.getsource(clinical_trace_view.trace_of)
    assert "ct.read(" in source and "arrival" not in source
    live = ct.read([EVENT], encounter={"case_id": "synthetic"})
    assert live["encounter"]["arrival"]["value"] is None
    assert live["encounter"]["arrival"]["provenance"] == ct.UNKNOWN
    # 2 · lo que un criterio puede nombrar es un campo de un PASO, y el encuadre no llega a ninguno de los que
    #     llevan la evidencia de la persona. Antes esta linea decia que ninguna ruta de un paso contiene «handover»,
    #     y era FALSO: el bloque `context` del paso existe desde que existe el registro, con sus ranuras vacias. Lo
    #     que hace al hueco un hueco no es que falte la ruta, sino que NADA la llena; y una ruta de `context` es
    #     material del encuentro, que nunca cuenta como conducta de la persona.
    encuadre = sorted(path for path in cv.STEP_PATHS
                      if any(word in path for word in ("arrival", "framing", "handover", "prime")))
    assert encuadre and all(path.startswith("context.") for path in encuadre), encuadre
    assert all(cb._is_context(path) or path.startswith("context.") for path in encuadre), encuadre
    vacio = ct.read([EVENT], encounter={"case_id": "synthetic"})["steps"][0]
    traido = ((vacio.get("context") or {}).get("handover") or {}).get("interpretation") or {}
    assert traido["value"] is None and traido["provenance"] == ct.UNKNOWN, "la ranura existe y nadie la llena"
    # 3 · y declarar un criterio que la nombre se rechaza AL DECLARARSE, no al leerse
    with pytest.raises(cv.CurricularViewError) as refused:
        cs.framework_from_declaration({"id": "X", "label": "x", "criteria": [
            {"id": "c1", "label": "l", "question": "q", "reads": ["arrival.handover_impression"]}]})
    assert "is not a field of a trace step" in str(refused.value)
    # por eso lo que cerraría los dos es una VERSIÓN NUEVA del registro, y el propio hueco lo dice
    assert ct.VERSION == "CT-1"
    for behavior_id in FRAMING_GAPS:
        said = cb.declared_gap(behavior_id)["what_would_close_it"]
        assert "record" in said.lower() or "version" in said.lower()
    import clinical_trace_store
    assert "under this version is already stored with other content" in clinical_trace_store.CONFLICT
    # y mientras tanto el encuadre se lee AL LADO, sin cambiar ningún estado
    import encounter_framing as ef
    import clinical_cases
    state = {"encounter_spec": {"clinical_case": clinical_cases.variant_by_id("acs_54m_inferior")}}
    reading = cb.read(live, "R1-07", framing=ef.framing_of(state))
    found = next(item for item in reading["behaviors"] if item["behavior_id"] == "R1-07·b1")
    assert found["state"] == cb.NOT_ASSESSABLE
    assert found["encounter_framing"], "dice si ESTE encuentro entregó el material"
    assert found["gap_class"] == cb.GAP_AUTHORED_FRAMING


def test_h3_the_two_reflection_gaps_are_not_closed_by_reading_the_reflection():
    trace = ct.read([EVENT], encounter={"case_id": "synthetic"})
    record = {"payload": {"session": {"precomparison_decision_review": {
        "q1": "The response explained the volume loss and left the source unresolved."}}}}
    reading = cb.read(trace, "R1-06", record=record)
    # la reflexión se reporta bajo su PROPIA fuente, y nunca vuelve observado un comportamiento
    assert reading["reflection"]["source"] == cb.AFTER_THE_ENCOUNTER
    assert reading["reflection"]["present"] is True and reading["reflection"]["answers"] == 1
    for behavior_id in REFLECTION_GAPS:
        found = next(item for item in reading["behaviors"] if item["behavior_id"] == behavior_id)
        assert found["state"] == cb.NOT_ASSESSABLE, behavior_id
        assert found["source"] == cb.DURING_THE_ENCOUNTER
        assert found["evidence"] == []
    # ninguno de los 33 lleva la reflexión como fuente de conducta
    assert all(item["source"] == cb.DURING_THE_ENCOUNTER for item in reading["behaviors"])


def test_h4_an_unverified_document_cannot_read_evidence_by_any_route_and_the_refusal_is_inside_the_framework():
    """El agujero que halló este ciclo, y su reparación. La negativa no vive en el llamador."""
    fields = {"organization": "Somebody", "document": "Sample curriculum NOT yet obtained", "version": "0",
              "url": "https://example.invalid", "verified_on": "never",
              "verified_by": "nobody has verified this", "specialty": "internal_medicine",
              "page_convention": "n/a"}
    # 1 · el estado se declara con el DOCUMENTO, y por omisión es «no verificado»
    document = cp.declare_document(**fields)
    assert document["document_state"] == cp.NOT_VERIFIED and document["may_read_evidence"] is False
    assert cp.may_read_evidence(None) is False and cp.may_read_evidence("") is False
    assert cp.may_read_evidence(cp.VERIFIED) is True
    assert cp.may_read_evidence(cp.PROVISIONAL) is False
    with pytest.raises(cp.ProgramError):
        cp.declare_document(**fields, document_state="SOMETHING_ELSE")
    # 2 · el programa lo hereda sin que nadie se acuerde de ponerlo
    program = cp.build(document, [cp.declare_competency(
        "X-01", "A sample competency", "p.1",
        [{"behavior": "States the working model and what it explains", "locator": "p.1"}])])
    assert program["document_state"] == cp.NOT_VERIFIED
    # 3 · y el marco lo lleva DENTRO: la capa de lectura lo rechaza sin preguntarle a nadie
    framework = cp.framework_of(program)
    assert framework.source["document_state"] == cp.NOT_VERIFIED
    assert framework.source["may_read_evidence"] is False
    with pytest.raises(cv.CurricularViewError) as denied:
        cv.interpret(ct.read([EVENT]), framework)
    assert "was not verified" in str(denied.value)
    # 4 · el programa provisional del registro sigue rechazado por las dos rutas que ya se exigían
    provisional = cr.internal_hospital_medicine()
    assert provisional["document_state"] == cr.PROVISIONAL and not cr.may_read_evidence(provisional)
    with pytest.raises(cp.ProgramError):
        cr.framework_for(provisional)
    with pytest.raises(cv.CurricularViewError):
        cv.interpret(ct.read([EVENT]), cp.framework_of(provisional))
    # 5 · y el de Urgencia, que SÍ declara su verificación, sigue leyendo
    reference = cr.emergency_medicine()
    assert reference["document_state"] == cr.VERIFIED and cr.may_read_evidence(reference)
    view = cv.interpret(ct.read([EVENT]), cr.framework_for(reference, level=1))
    assert view["criteria"] and cs.NOT_APPROVED in view["framework"]["source"]["approval"]
    # la única frase donde esas palabras PUEDEN aparecer es la que dice que nada se puntúa
    said = json.dumps({key: value for key, value in view.items() if key != "what_this_is_not"})
    for word in ("score", "grade", "percentile", "rank"):
        assert word not in said.lower(), word
    assert "nothing is scored" in view["what_this_is_not"].lower()
