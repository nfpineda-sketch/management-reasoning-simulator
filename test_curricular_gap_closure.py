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


def test_h2_CT2_closed_the_material_half_of_the_framing_and_not_the_conduct_half():
    """Lo que las versiones `CT-2` y `CT-3` cerraron, lo que dejaron abierto, y en que se parecen los dos huecos.

    Reemplaza a `test_h2_the_two_framing_gaps_cannot_be_closed_with_what_exists_today`, cuya premisa quedo a medias
    el 2026-12-28. Protege lo mismo: que un criterio no pueda nombrar lo que el registro no lleva, que el material
    del encuentro nunca se cuente como conducta de la persona, que una ausencia no se lea como desempeno y que una
    representacion almacenada no se reescriba. Y repara de paso una afirmacion que era FALSA desde antes de este
    cambio y hacia fallar la prueba: decia que ningun campo de un paso es una ruta de encuadre, cuando
    `context.handover.*` y `context.recent_cases` han sido siempre campos de un paso (la ranura existia, vacia).
    """
    # 1 · el traspaso YA llega al registro, y llega como de otra persona, no como del residente
    import clinical_trace_view as view
    import inspect
    source = inspect.getsource(view.trace_of)
    assert "ct.read(" in source and "context=" in source and "arrival" not in source
    with_handover = ct.read([EVENT], encounter={"case_id": "pneumonia_83m"},
                            context=view.clinical_context_of(
                                {"id": "a", "payload": {"session": {"selected_case": "pneumonia_83m"}}}))
    said = ((with_handover["steps"][0].get("context") or {}).get("handover") or {}).get("interpretation") or {}
    assert said["value"], "el traspaso no llego al registro"
    assert said["provenance"] == ct.AUTHORED, "el traspaso es del caso, no del residente"
    # 2 · un caso SIN traspaso sigue en UNKNOWN, y eso no es una ausencia de desempeno
    live = ct.read([EVENT], encounter={"case_id": "synthetic"})
    none_said = ((live["steps"][0].get("context") or {}).get("handover") or {}).get("interpretation") or {}
    assert none_said["value"] is None and none_said["provenance"] == ct.UNKNOWN
    # 3 · la ranura del arribo sigue reservada y sin llenar: cerrar la mitad material no la llenó
    assert live["encounter"]["arrival"]["value"] is None
    assert live["encounter"]["arrival"]["provenance"] == ct.UNKNOWN
    # 4 · y el traspaso entra como CONTEXTO: el comportamiento NO quedó observado por material del encuentro
    binding = next(item for item in cb.bindings_of("R1-07") if item["behavior_id"] == "R1-07·b1")
    assert binding["context"] == ["context.handover.interpretation"]
    assert binding["reads"] == [] and binding["bound"] is False, "material del encuentro no es conducta"
    assert binding["matched_phrases"] == ["handover"]
    assert cb._is_context("context.handover.interpretation") is True
    # 5 · un criterio puede nombrarlo, y sigue sin poder nombrar lo que no es campo de un paso
    assert "context.handover.interpretation" in cv.STEP_PATHS
    with pytest.raises(cv.CurricularViewError) as refused:
        cs.framework_from_declaration({"id": "X", "label": "x", "criteria": [
            {"id": "c1", "label": "l", "question": "q", "reads": ["arrival.handover_impression"]}]})
    assert "is not a field of a trace step" in str(refused.value)
    # 6 · el cierre de la mitad material fue una VERSION NUEVA, y nada almacenado se reescribio.
    # 2026-12-28: `CT-3` hizo con el contexto de caso reciente lo que `CT-2` hizo con el traspaso, y por la misma
    # via: recuperarlo de un identificador que el intento ya guarda. Lo que esta prueba protege es que cerrar la
    # mitad material sea una VERSION NUEVA, nunca una correccion de lo almacenado.
    assert ct.VERSION == "CT-3"
    import clinical_trace_store
    assert "under this version is already stored with other content" in clinical_trace_store.CONFLICT
    # 7 · los DOS huecos siguen declarados, y cada uno dice que le falta algo DISTINTO de una version
    traspaso = cb.declared_gap("R1-07·b1")
    assert "CT-2" in traspaso["why"] and "NEW FIELD" in traspaso["what_would_close_it"]
    reciente = cb.declared_gap("R2-03·b2")
    # 2026-12-28: este hueco ya NO dice que haga falta retener nada, porque esa razon suya resulto falsa al
    # medirla: el sesgo lo declara el desafio y el `challenge_id` es justo lo que el intento guarda. Lo que las
    # dos mitades siguen teniendo en comun, y es lo que importa, es que ninguna de conducta esta cerrada.
    assert "CT-3" in reciente["why"] and "MEASURABLY WRONG" in reciente["why"]
    assert "NEW FIELD" in reciente["what_would_close_it"], "la mitad de conducta sigue abierta"
    # 8 · y el encuadre se sigue leyendo AL LADO, sin cambiar ningun estado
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
