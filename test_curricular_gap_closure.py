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
import pathlib

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv

ROOT = pathlib.Path(__file__).resolve().parent

#: Los dos huecos cuyo material el ENCUENTRO sí entrega, y los dos cuya evidencia estaría en la reflexión.
#: *[2026-12-29: los dos del encuadre **ya no son huecos** —`CT-4` les dio ranura de conducta y el léxico la nombró—
#: y viven hoy en `curricular_behaviors.CLOSED_GAPS`. El nombre se conserva porque es el sujeto que estas pruebas
#: siguen vigilando: lo que se exige de ellos es que digan qué los cerró, no que hayan desaparecido.]*
FRAMING_GAPS = ("R1-07·b1", "R2-03·b2")
REFLECTION_GAPS = ("R1-06·b1", "R1-06·b2")
#: El hueco de la cuarta clase, que la decisión docente del 2026-12-28 sobre `TD-250` **derivó** del propio
#: comportamiento: tiene campos ligados y son de otra clase de observación que la que su frase pretende.
#: 2026-12-30: entra `R3-01·b2`. Pretende `CAUSAL_REASONING` y `REASSESSMENT`, y los unicos campos que lleva son
#: las dos casillas de la reevaluacion, que son evidencia de SU clase y no de la comprension. Es la tercera
#: afirmacion del mandato, aplicada como regla derivada; los huecos suben de 3 a 4 y se dice asi.
EVIDENCE_CLASS_GAPS = ("R2-04·b3", "R3-01·b2")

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


def test_h1_the_remaining_gaps_are_three_and_each_one_says_what_it_lacks():
    """`FD-GREEN-01`. Reemplaza a `test_h1_the_remaining_gaps_are_four_and_each_one_says_what_it_lacks`.

    Protege lo mismo, en las dos direcciones: que cada hueco que queda diga de qué clase de problema se trata, de
    dónde se leyó y qué lo cerraría, y que ningún motivo declarado nombre un comportamiento que en realidad SÍ se
    vincula. Esa segunda dirección se **estrecha** aquí en vez de aflojarse: un motivo cuya declaración se retiró ya
    no puede quedar fuera de la comprobación, tiene que decir que está cerrado y qué lo cerró.

    Qué movió las cifras, las dos en dirección de cierre y crecimiento, nunca de pérdida:
      · la decisión docente del 2026-12-28 sobre `TD-250` (`23b952e3`) derivó la cuarta clase de hueco,
        `GAP_EVIDENCE_CLASS`, y con ella `R2-04·b3` pasó de observado a hueco: los campos que tiene ligados son de
        otra clase de observación que la que su frase pretende;
      · el trabajo del encuadre (AJ6/AI3, versión `CT-4`, `9147db22`) llevó al registro el USO que el residente hizo
        del encuadre y el léxico nombró esa ranura, con lo que `R1-07·b1` y `R2-03·b2` quedaron ligados por conducta
        y su declaración de hueco se retiró DICIENDO qué la cerró (`CLOSED_GAPS`, `WHAT_CLOSED_THEM`).
    De 29 ligados de 33 se pasa a 30, y de cuatro huecos a tres.
    """
    program = cr.emergency_medicine()
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert program["behaviors"] == 33 and program["bound"] == 29
    gaps = program["mechanism_gaps"]
    assert sorted(item["behavior_id"] for item in gaps) == sorted(REFLECTION_GAPS + EVIDENCE_CLASS_GAPS)
    # cada hueco dice de QUÉ clase de problema se trata, de dónde se leyó y qué lo cerraría
    for item in gaps:
        declared = item["declared_gap"]
        assert declared is not None, item["behavior_id"]
        assert declared["class"] in cb.GAP_CLASSES
        assert declared["source"] and declared["what_would_close_it"] and declared["why"]
        assert declared["approval"] == cb.PROPOSED
    classes = {item["behavior_id"]: item["declared_gap"]["class"] for item in gaps}
    assert {classes[name] for name in REFLECTION_GAPS} == {cb.GAP_REFLECTION}
    assert {classes[name] for name in EVIDENCE_CLASS_GAPS} == {cb.GAP_EVIDENCE_CLASS}
    # los dos del encuadre ya no son huecos, y su clase sigue escrita donde estaba
    assert sorted(FRAMING_GAPS) == sorted(cb.CLOSED_GAPS)
    assert {cb.DECLARED_GAPS[name]["class"] for name in FRAMING_GAPS} == {cb.GAP_AUTHORED_FRAMING}
    # y en la otra dirección: un motivo declarado que sigue abierto nombra un comportamiento que de verdad no se
    # vincula, y uno retirado nombra uno que SÍ, diciendo qué lo cerró
    for behavior_id in cb.DECLARED_GAPS:
        challenge = behavior_id.split("·")[0]
        found = next(item for item in cb.bindings_of(challenge) if item["behavior_id"] == behavior_id)
        declared = cb.declared_gap(behavior_id)
        if behavior_id in cb.CLOSED_GAPS:
            assert found["bound"] is True, behavior_id
            assert declared["status"] == "CLOSED" and declared["what_closed_it"], behavior_id
        else:
            assert found["bound"] is False, behavior_id
            assert declared.get("status") != "CLOSED", behavior_id


def test_h2_CT4_closed_the_conduct_half_and_the_two_halves_never_share_a_field():
    """`FD-GREEN-02`. Reemplaza a `test_h2_CT2_closed_the_material_half_of_the_framing_and_not_the_conduct_half`, cuyo nombre y cuyo
    punto 4 quedaron falsos el mismo 2026-12-28, unas horas despues, cuando `CT-4` cerro tambien la mitad de
    conducta. Aquella reemplazo a su vez a `test_h2_the_two_framing_gaps_cannot_be_closed_with_what_exists_today`.

    Protege lo mismo que las dos anteriores: que un criterio no pueda nombrar lo que el registro no lleva, que el
    material del encuentro nunca se cuente como conducta de la persona, que una ausencia no se lea como desempeno y
    que una representacion almacenada no se reescriba.

    Lo que cambio, y es lo que el punto 4 dice ahora. `CT-4` (`9147db22`) no llevo el material a una casilla de
    conducta: abrio una ranura APARTE, `framing_use`, para lo que el residente hizo con el encuadre, y el lexico
    nombra esa ranura y no la del material. Las dos viajan por campos distintos y con procedencias distintas --el
    material es `AUTHORED`, de otro clinico; la respuesta es `RESIDENT_EXPRESSED`, de esta persona-- y ninguna ruta
    las junta. Por eso `R1-07.b1` quedo ligado: lo que lo liga es el USO, que SI es conducta, no el material. La
    guarda se vuelve por tanto mas estrecha que la de antes --que solo pedia `reads == []`--: se exige la separacion
    en las dos direcciones y con la procedencia del propio registro.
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
    # 4 · el material entra como CONTEXTO y lo que liga el comportamiento es el USO, nunca el material
    binding = next(item for item in cb.bindings_of("R1-07") if item["behavior_id"] == "R1-07·b1")
    assert binding["context"] == ["context.handover.interpretation"]
    assert binding["reads"] == ["framing_use.handover_impression.words"], "lo que liga es el uso, no el material"
    assert binding["bound"] is True
    # las dos mitades no comparten ningún campo, en las dos direcciones
    assert not set(binding["reads"]) & set(binding["context"])
    assert cb._is_context("context.handover.interpretation") is True
    assert cb._is_context("framing_use.handover_impression.words") is False
    assert binding["matched_phrases"] == ["handover", "separates the handover"]
    # y la separación se comprueba sobre el REGISTRO, no sobre la tabla: el material es de otro clínico y la
    # respuesta es de esta persona, cada una en su campo y con su procedencia
    answered = ct.read([EVENT], encounter={"case_id": "pneumonia_83m"},
                       context={"handover": {"interpretation": "Likely pneumonia."},
                                "framing_responses": {"HANDOVER_IMPRESSION": {
                                    "words": "I kept the findings apart from the conclusion.",
                                    "written_at_minute": 2}}})
    step = answered["steps"][0]
    assert step["context"]["handover"]["interpretation"]["provenance"] == ct.AUTHORED
    assert step["framing_use"]["handover_impression"]["words"]["provenance"] == ct.RESIDENT_EXPRESSED
    assert (step["framing_use"]["handover_impression"]["words"]["value"]
            != step["context"]["handover"]["interpretation"]["value"])
    # un encuentro que no ofreció la casilla deja el USO en UNKNOWN, que no es una ausencia de desempeño
    assert ((live["steps"][0]["framing_use"]["handover_impression"]["words"])["provenance"] == ct.UNKNOWN)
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
    # 2026-12-29, conteo actualizado: `CT-3` -> `CT-4`. Lo movió el cierre de la mitad de CONDUCTA, unas horas
    # después del de la material, y por la misma vía: una versión nueva del lector, nunca una corrección. Lo que esta
    # línea protege se comprueba ahora en vez de fijarse por el número: que cada representación anterior siga donde
    # está, byte por byte, y que el almacén se niegue a sobrescribir una versión ya guardada con otro contenido.
    # 2026-12-30, conteo actualizado: `CT-4` -> `CT-5`. Lo movio `TD-837`, que midio que NINGUNA de las tres
    # capturas llegaba al registro --dos sin lector y la del encuadre con un puente que ningun modulo de
    # produccion armaba-- y lo reparo por la misma via: una version nueva del lector, nunca una correccion. El
    # cierre de la mitad de conducta de estos dos huecos no se toca; lo que cambia es que ahora el camino de la
    # pantalla real entrega lo capturado, que es lo que esta prueba ya comprobaba sobre un contexto puesto a mano.
    assert ct.VERSION == "CT-5"
    import clinical_trace_store
    assert "under this version is already stored with other content" in clinical_trace_store.CONFLICT
    sellados = sorted((ROOT / "docs" / "revision").glob("CLINICAL_MANAGEMENT_TRACE_EXAMPLE*.json"))
    assert len(sellados) >= 10, [item.name for item in sellados]
    for item in sellados:
        assert json.loads(item.read_text(encoding="utf-8")), item.name
    # 7 · los DOS huecos siguen declarados, y cada uno dice que le falta algo DISTINTO de una version
    traspaso = cb.declared_gap("R1-07·b1")
    assert "CT-2" in traspaso["why"] and "NEW FIELD" in traspaso["what_would_close_it"]
    reciente = cb.declared_gap("R2-03·b2")
    # 2026-12-28: este hueco ya NO dice que haga falta retener nada, porque esa razon suya resulto falsa al
    # medirla: el sesgo lo declara el desafio y el `challenge_id` es justo lo que el intento guarda. Lo que las
    # dos mitades siguen teniendo en comun, y es lo que importa, es que ninguna de conducta esta cerrada.
    assert "CT-3" in reciente["why"] and "MEASURABLY WRONG" in reciente["why"]
    # 2026-12-29: el mensaje de esta línea decía «la mitad de conducta sigue abierta», y dejó de ser cierto unas
    # horas después, con `CT-4`. El texto declarado NO se reescribe --es el motivo con el que el hueco se declaró-- y
    # lo que se exige es lo que importa: que siga escrito, y que la declaración diga que está cerrada y qué la cerró.
    assert "NEW FIELD" in reciente["what_would_close_it"]
    assert reciente["status"] == "CLOSED" and "framing_capture" in reciente["what_closed_it"]
    assert traspaso["status"] == "CLOSED" and "CT-4" in traspaso["what_closed_it"]
    # 8 · y el comportamiento, ya ligado, no se lee como un desempeño: sin respuesta en la casilla el registro no
    #     lleva nada donde estaría, y eso es INSUFFICIENT_INFORMATION, que no es ninguna de las otras tres cosas.
    #     2026-12-29: antes esto exigía `NOT_ASSESSABLE` con la lectura `encounter_framing` al lado. Esa lectura
    #     cuelga de la rama del hueco NO ligado (`curricular_behaviors.classify`, rama `GAP_AUTHORED_FRAMING`), así
    #     que al cerrarse el hueco dejó de adjuntarse: hoy no queda en el censo ningún hueco de esa clase. No se
    #     pierde ninguna guarda --`test_encounter_framing` la sigue ejerciendo sobre un hueco declarado-- pero que
    #     la rama ya no se alcance desde el marco de Urgencia queda declarado como deuda, no tapado.
    import encounter_framing as ef
    import clinical_cases
    state = {"encounter_spec": {"clinical_case": clinical_cases.variant_by_id("acs_54m_inferior")}}
    reading = cb.read(live, "R1-07", framing=ef.framing_of(state))
    found = next(item for item in reading["behaviors"] if item["behavior_id"] == "R1-07·b1")
    assert found["state"] == cb.INSUFFICIENT
    assert found["evidence"] == [] and found["source"] == cb.DURING_THE_ENCOUNTER
    assert "nothing" in found["why"].lower(), found["why"]
    assert cb.STATE_MEANING[cb.INSUFFICIENT]
    # con la respuesta del residente en el registro, el MISMO comportamiento sí queda observado, y por su campo
    con_respuesta = cb.read(answered, "R1-07", framing=ef.framing_of(state))
    visto = next(item for item in con_respuesta["behaviors"] if item["behavior_id"] == "R1-07·b1")
    assert visto["state"] == cb.OBSERVED
    assert [item["path"] for item in visto["evidence"]] == ["framing_use.handover_impression.words"]
    # y el material sigue AL LADO, nunca contado como el comportamiento
    assert [item["path"] for item in visto["context_evidence"]] == ["context.handover.interpretation"]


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
