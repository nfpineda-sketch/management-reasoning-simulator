"""Línea 3 punto 1: los seis huecos de vocabulario resueltos, las dos capacidades nuevas y la vinculación completa.

Lo que protege: que los seis huecos que el simulador sí podía registrar queden ligados; que los dos que no, queden
cubiertos por capacidades reales y no por palabras; que la interpretación de una entrega de turno **nunca** viaje
junta con las observaciones; y que la vinculación llegue de la competencia al Management Trace.

Lo que no protege: nada está aprobado como criterio de evaluación, ninguna capacidad está cableada a una pantalla y
que un contexto clínico exista no significa que sirva para una competencia.
"""
from __future__ import annotations

import pytest

import curricular_behaviors as cb
import curricular_capabilities as caps
import curricular_gap_kind as gk
import curricular_linkage as cl
import curricular_registry as cr

PROGRAM = "EMERGENCY_MEDICINE_REFERENCE"


def _program():
    return cr.programs()[PROGRAM]


# -- A. los seis huecos de vocabulario, resueltos ---------------------------------------------------------------
def test_a1_quedan_veintitres_de_treinta_y_tres_ligados_y_diez_huecos():
    """2026-12-28 (`TD-556`): eran dos huecos y son **cuatro**, y el cambio no es de conteo.

    El 2026-12-27 (`TD-497`) se retiraron las dos entradas de léxico que ligaban los dos comportamientos de `R1-06`,
    porque el hueco declarado de cada uno dice por escrito que ligarlos a la reevaluación los volvería
    indistinguibles del tercer comportamiento de `R1-06` —la lectura gruesa que esa capa existe para reemplazar—. Los
    `bound` bajaron de 31 a **29**, que son exactamente esos dos, y los huecos subieron de 2 a **4**. Ver `test_a4`,
    que mide la contradicción que esto deja abierta.
    """
    said = _program()
    # 2026-12-28 (mandato: «prioriza la vinculación con evidencia ya disponible»): 23 -> 30 vinculados y
    # 10 -> 3 huecos. Lo que lo movió NO fue relajar nada: `reasoning.problem_representation` y
    # `reasoning.rationale` ya se capturaban en cada decisión y el léxico no las nombraba para estas frases,
    # y los dos del encuadre pasaron a leer la RESPUESTA del residente (`framing_use`, lector `CT-4`), que
    # antes no existía en el registro. Cero preguntas nuevas al residente. `R2-04·b3` pasó de observado a
    # hueco al clasificarlo por lo que pretende observar, y por eso 30 y no 31.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert said["behaviors"] == 33 and said["bound"] == 29
    assert len(said["mechanism_gaps"]) == 4


def test_a2_ya_no_queda_ninguno_de_vocabulario_porque_la_fuente_es_una_sola():
    """`TD-531` resuelta el 2026-12-28: los diez huecos los gobierna su hueco DECLARADO, ninguno una palabra suelta.

    Antes eran 2 de vocabulario y 2 de mecanismo, y los 2 de vocabulario eran los de `R1-06`, que la otra capa
    clasificaba a la vez como `GAP_REFLECTION`. Esa contradicción no se resolvió eligiendo bando: se quitó la segunda
    derivación. `curricular_gap_kind` LEE ahora la vinculación en vez de releer la frase, así que un hueco declarado
    gobierna y un candidato de vocabulario sólo se ofrece donde no hay nada declarado -- y hoy no queda ninguno así.
    """
    said = gk.classify_program(_program())
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert said["vocabulary"] == 0 and said["mechanism"] == 4
    por_clase = {}
    for row in said["classified"]:
        por_clase.setdefault(row.get("declared_gap_class"), []).append(row["behavior_id"])
    # 2026-12-28 (tarde): la clase del encuadre ya no aparece porque sus dos huecos se cerraron con evidencia que el
    # registro ya lleva (`framing_use`, lector `CT-4`). Su texto sigue escrito bajo `CLOSED_GAPS`.
    assert sorted(por_clase) == sorted([cb.GAP_REFLECTION, cb.GAP_EVIDENCE_CLASS])
    assert sorted(por_clase[cb.GAP_REFLECTION]) == ["R1-06\u00b7b1", "R1-06\u00b7b2"]
    assert cb.CLOSED_GAPS == ("R1-07\u00b7b1", "R2-03\u00b7b2")
    assert len(por_clase[cb.GAP_EVIDENCE_CLASS]) == 2
    # y cada fila nombra de dónde salió su clase, para que nadie tenga que adivinar cuál de las capas habló
    assert all(row["source_of_the_class"] == "curricular_behaviors" for row in said["classified"])


def test_a4_la_contradiccion_de_td531_esta_resuelta_con_una_sola_fuente_y_sin_subir_la_cobertura():
    """`TD-531` RESUELTA (decisión docente del 2026-12-28): una sola fuente de vinculación, y la cobertura no sube.

    La contradicción era ésta: `curricular_gap_kind` clasificaba los dos de `R1-06` como **hueco de vocabulario**
    --el registro sí tiene campo, porque sus frases casan con `reassessment.resident`-- mientras
    `curricular_behaviors.DECLARED_GAPS` los clasificaba `GAP_REFLECTION` y decía que ligarlos ahí sería la lectura
    gruesa que esa capa existe para reemplazar. No podían ser ciertas las dos.

    La resolución no elige bando: **quita la segunda derivación**. Tres capas releían la frase por su cuenta
    (`curricular_behaviors.bindings_of`, `curricular_program._bind` y este clasificador); ahora las tres aplican la
    misma regla y las dos lecturas de `R1-06` son una sola. `R1-06\u00b7b2` conserva su evidencia de reflexión
    contada aparte, `R1-06\u00b7b1` sigue sin vinculación, y la cobertura BAJA de 29 a 23: ninguna de las dos cosas
    que la decisión prohíbe --elegir en silencio, o subir la cobertura-- ocurrió.
    """
    clasificado = {row["behavior_id"]: row for row in gk.classify_program(_program())["classified"]}
    for bid in ("R1-06\u00b7b1", "R1-06\u00b7b2"):
        # una sola respuesta, y es la de la fuente
        assert clasificado[bid]["declared_gap_class"] == cb.GAP_REFLECTION, bid
        assert cb.declared_gap(bid)["class"] == cb.GAP_REFLECTION, bid
        assert clasificado[bid]["source_of_the_class"] == "curricular_behaviors", bid
    # ninguna de las tres capas cuenta como ligado algo que otra cuenta como hueco
    import curricular_linkage as cl
    programa = _program()
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert programa["bound"] == 29
    assert cl.link(programa)["through_the_record"] == 29
    assert len(programa["mechanism_gaps"]) == 33 - 29
    # y `R1-06\u00b7b2` conserva lo que `TD-556` le dio: su reflexión, contada aparte y sin cambiar el estado
    assert "R1-06\u00b7b2" in cb.REFLECTION_BINDINGS
    assert cb.REFLECTION_BINDINGS["R1-06\u00b7b2"]["changes_the_state"] is False


def test_a3_cada_entrada_nueva_liga_a_un_campo_que_ya_existia():
    """Eran de vocabulario y no de mecanismo justamente por esto: ninguna abre una capacidad."""
    for frase, esperado in (("what it leaves unresolved", "reasoning.problem_representation"),
                            ("keeps consequential alternatives", "reasoning.problem_representation"),
                            ("integrates several circulatory observations", "reasoning.problem_representation"),
                            ("protects immediate patient needs", "priority")):
        paths, phrases = cb.match(frase)
        assert esperado in paths, (frase, paths)
        assert phrases
    # `TD-556`: las otras dos frases ya NO ligan, y ésa es la decisión de `TD-497`, no un olvido: ligaban los dos
    # comportamientos de `R1-06` a `reassessment.resident`, que su propio hueco declarado prohíbe. Se comprueba que
    # no ligan, para que restaurarlas sin decidirlo ponga esta prueba roja.
    for frase in ("checks remaining abnormalities", "distinguishes an immediate response"):
        paths, _ = cb.match(frase)
        assert "reassessment.resident" not in paths, frase


# -- B. las dos capacidades nuevas --------------------------------------------------------------------------------
def test_b1_una_entrega_de_turno_separa_la_interpretacion_de_las_observaciones():
    said = caps.Handover(from_whom="el equipo prehospitalario", interpretation="probable sepsis urinaria",
                         observations=("temperatura 38,9", "presión 92/58", "disuria desde ayer"),
                         minutes_before_arrival=10).as_record()
    assert said["interpretation"] == "probable sepsis urinaria"
    assert len(said["observations"]) == 3
    assert said["interpretation"] not in said["observations"]
    assert "never merges the two" in said["what_this_is_not"]


def test_b2_una_interpretacion_sin_observaciones_no_es_una_entrega_de_turno():
    """Es la razón de ser de la capacidad: si no llegan separadas, separarlas no es observable."""
    with pytest.raises(caps.CapabilityError, match="not a handover"):
        caps.Handover(from_whom="x", interpretation="probable sepsis", observations=())
    with pytest.raises(caps.CapabilityError):
        caps.Handover(from_whom="", interpretation="x", observations=("y",))


def test_b3_el_contexto_de_casos_recientes_ordena_por_cuando_ocurrieron():
    contexto = caps.RecentCaseContext(cases=(
        caps.RecentCase("prev-2", "dolor torácico", "síndrome coronario agudo", 40),
        caps.RecentCase("prev-1", "dolor torácico", "reflujo", 90)))
    assert [item.case_id for item in contexto.cases] == ["prev-1", "prev-2"]
    said = contexto.as_record()
    assert "never evidence of their conduct" in said["what_this_is_not"]


def test_b4_un_caso_reciente_tiene_que_ser_anterior():
    with pytest.raises(caps.CapabilityError):
        caps.RecentCase("x", "y", "z", 0)
    with pytest.raises(caps.CapabilityError):
        caps.RecentCaseContext(cases=())


def test_b5_una_capacidad_no_declarada_no_es_un_fracaso_del_residente():
    said = caps.declared()
    assert said["declared"] == {} and sorted(said["not_declared"]) == sorted(caps.CAPABILITIES)
    for capability in caps.CAPABILITIES:
        oportunidad = caps.opportunity(said, capability)
        assert oportunidad["offered"] is False
        assert oportunidad["state"] == cb.NOT_ASSESSABLE
        assert "says nothing about the resident" in oportunidad["says"]


def test_b6_declarada_la_capacidad_el_comportamiento_es_observable():
    said = caps.declared(handover=caps.Handover(from_whom="x", interpretation="y", observations=("z",)))
    oportunidad = caps.opportunity(said, caps.HANDOVER)
    assert oportunidad["offered"] is True and oportunidad["state"] is None
    with pytest.raises(caps.CapabilityError):
        caps.opportunity(said, "TELEPHONE_CONSULT")


# -- C. la vinculación de punta a punta -------------------------------------------------------------------------
def test_c1_quedan_veinticinco_vinculados_y_ocho_no():
    """`TD-556`: eran 33 de 33 y son 31, por el retiro de `TD-497`. Los dos que faltan son los de `R1-06`, y que no
    estén vinculados es lo correcto mientras la contradicción de `test_a4` siga abierta."""
    said = cl.link(_program())
    # 2026-12-28: 25 -> 30 enlazados. Los dos del encuadre dejaron de contarse «por una capacidad» y pasan a
    # contarse por el registro, porque el registro ya los lleva: 23+5 -> 30+0 es el mismo total por otra vía.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    # 2026-12-30, HALLAZGO que esta linea deja medido: `linked` sigue en 30 y `through_the_record` baja a 29.
    # No es un redondeo: `R3-01.b2` perdio su evidencia EXIGIBLE por la tercera afirmacion del mandato, y esta
    # capa lo sigue contando como ligado y como que llega al registro porque tiene declarada la capacidad
    # `RECENT_CASE_CONTEXT`, cuyos caminos estan cableados. Es una SEGUNDA ruta que no pasa por
    # `curricular_behaviors.requirement_of`, asi que las dos capas discrepan sobre el mismo comportamiento.
    # Se declara y NO se arregla aqui: si un camino de capacidad cuenta como la evidencia de la clase que la
    # frase pretende es decision docente (`TD-842`, `docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`).
    assert said["behaviors"] == 33 and said["linked"] == 30 and said["unlinked"] == 3
    assert said["through_the_record"] == 29 and said["through_a_capability"] == 5


def test_c2_los_dos_de_mecanismo_se_vinculan_por_su_capacidad_y_no_por_el_registro():
    said = cl.link(_program())
    por_capacidad = said["by_capability"]
    assert "R1-07·b1" in por_capacidad[caps.HANDOVER]
    assert "R2-03·b2" in por_capacidad[caps.RECENT_CASES]
    fila = next(row for row in said["rows"] if row["behavior_id"] == "R1-07·b1")
    # 2026-12-28 (tarde): ahora TIENE campo propio —la respuesta del residente— y además sigue necesitando la
    # capacidad del traspaso, porque el material que compara viene de ahí. Las dos cosas a la vez, sin mezclarse.
    assert fila["record_fields"] == ["framing_use.handover_impression.words"]
    assert fila["needs_capability"] == caps.HANDOVER and fila["linked"] is True


def test_c3_la_cadena_completa_se_lee_de_una_vez():
    said = cl.end_to_end(_program(), "R1-07·b1")
    assert said["1_document"] and said["2_competency"].startswith("R1-07")
    assert said["3_observable_behavior"].startswith("Separates the handover")
    assert "gi_bleed" in said["5_clinical_context"] and "opioid" in said["5_clinical_context"]
    assert said["8_capability_needed"] == caps.HANDOVER
    # Y una que sí sale del registro llega al campo del Trace.
    otra = cl.end_to_end(_program(), "R2-01·b1")
    assert otra["6_record_fields"] and otra["7_management_trace"]
    assert any("clinical_trace" in text for text in otra["7_management_trace"])


def test_c4_que_un_contexto_exista_no_decide_que_sirva():
    said = cl.link(_program())
    assert "faculty decision" in said["what_this_is_not"]
    assert said["approval"] == cb.PROPOSED
    with pytest.raises(cl.LinkageError):
        cl.end_to_end(_program(), "NO-SUCH·b1")


# -- D. el cableado funcional: la capacidad llega al registro y se puede leer ------------------------------------
def _handover():
    return caps.Handover(from_whom="médico del turno nocturno",
                         interpretation="Probable sepsis de foco urinario",
                         observations=("T 38.9 °C", "FC 118 /min", "Lactato 3.1 mmol/L"),
                         minutes_before_arrival=10)


def _recent():
    return caps.RecentCaseContext(cases=(
        caps.RecentCase(case_id="prev-1", presentation="fiebre y disuria", diagnosis="pielonefritis",
                        minutes_before_arrival=180),
        caps.RecentCase(case_id="prev-2", presentation="fiebre y tos", diagnosis="neumonía",
                        minutes_before_arrival=90)))


def _turn():
    return {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
            "learner_input": "Hemocultivos y antibiótico", "text_source": "PAGE_TEXT",
            "state_before": {"observable": {"sbp": 96}}, "state_after": {"observable": {"sbp": 98}}}


def test_d1_el_registro_conserva_el_contexto_que_el_encuentro_trajo():
    """El cableado, medido: la capacidad deja de ser una declaración suelta y vive en el registro del encuentro."""
    import clinical_trace as ct
    contexto = caps.for_the_trace(handover=_handover(), recent_cases=_recent())
    registro = ct.read([_turn()], context=contexto)
    paso = registro["steps"][0]["context"]
    assert paso["handover"]["interpretation"]["value"] == "Probable sepsis de foco urinario"
    assert paso["handover"]["observations"]["value"] == ["T 38.9 °C", "FC 118 /min", "Lactato 3.1 mmol/L"]
    assert len(paso["recent_cases"]["value"]) == 2
    # Es contexto que el caso trajo, no una lectura del modelo ni una conducta del residente.
    assert paso["handover"]["interpretation"]["provenance"] == ct.AUTHORED
    assert paso["recent_cases"]["provenance"] == ct.AUTHORED
    assert ct.problems(registro) == [] and ct.claim_problems(registro) == []


def test_d2_un_encuentro_que_no_declara_nada_deja_UNKNOWN_y_no_una_ausencia_de_conducta():
    """No declarada **no** es conducta ausente: el registro dice que el runtime no lo dijo, y nada más."""
    import clinical_trace as ct
    paso = ct.read([_turn()])["steps"][0]["context"]
    assert paso["handover"]["interpretation"]["provenance"] == ct.UNKNOWN
    assert paso["handover"]["interpretation"]["value"] is None
    assert paso["recent_cases"]["provenance"] == ct.UNKNOWN
    dicho = caps.declared()
    assert dicho["declared"] == {} and sorted(dicho["not_declared"]) == sorted(caps.CAPABILITIES)
    assert caps.opportunity(dicho, caps.HANDOVER)["offered"] is False


def test_d3_la_interpretacion_y_las_observaciones_nunca_se_juntan_en_el_registro():
    """El defecto que el comportamiento busca es exactamente juntarlas: no hay ningún camino que lo haga."""
    import clinical_trace as ct
    paso = ct.read([_turn()], context=caps.for_the_trace(handover=_handover()))["steps"][0]["context"]
    assert set(paso["handover"]) == {"interpretation", "observations", "from_whom", "minutes_before_arrival"}
    for observacion in paso["handover"]["observations"]["value"]:
        assert observacion not in str(paso["handover"]["interpretation"]["value"])
    # Y un llamador que entrega sólo la interpretación recibe exactamente eso: una interpretación sin observaciones.
    suelto = ct.read([_turn()], context={"handover": {"interpretation": "sepsis"}})["steps"][0]["context"]
    assert suelto["handover"]["interpretation"]["value"] == "sepsis"
    assert suelto["handover"]["observations"]["value"] is None


def test_d4_un_marco_puede_nombrar_esos_caminos_y_la_lectura_devuelve_evidencia():
    """La prueba del cableado de punta a punta: un criterio que nombra el contexto lee evidencia del registro."""
    import clinical_trace as ct
    import curricular_view as cv
    for camino in ("context.handover.interpretation", "context.handover.observations", "context.recent_cases"):
        assert camino in cv.STEP_PATHS, camino
    marco = cv.Framework(
        id="HANDOVER_READING_PROBE", label="Sonda de lectura", specialty="emergency_medicine",
        note="Una declaración de prueba. Sus criterios son suyos, no del registro.",
        criteria=(cv.Criterion("H1", "Entrega de turno", "¿Qué trajo la entrega, y sobre qué se apoyaba?",
                               ("context.handover.interpretation", "context.handover.observations")),
                  cv.Criterion("H2", "Casos recientes", "¿Qué vio esta persona antes?", ("context.recent_cases",))))
    con = cv.interpret(ct.read([_turn()], context=caps.for_the_trace(handover=_handover(), recent_cases=_recent())),
                       marco)
    estados = {item["criterion_id"]: item for item in con["criteria"]}
    for identificador in ("H1", "H2"):
        assert estados[identificador]["status"] == cv.EVIDENCE_PRESENT, identificador
        evidencia = [item for paso in estados[identificador]["steps"] for item in paso["evidence"]]
        assert evidencia and all(item["provenance"] == ct.AUTHORED for item in evidencia)
    leido = {item["path"]: item["value"] for paso in estados["H1"]["steps"] for item in paso["evidence"]}
    assert leido["context.handover.interpretation"] == "Probable sepsis de foco urinario"
    assert leido["context.handover.observations"] == ["T 38.9 °C", "FC 118 /min", "Lactato 3.1 mmol/L"]
    # Y sin la capacidad declarada, la misma lectura NO dice fracaso: dice que no hay evidencia en ESTE registro.
    vacios = {item["criterion_id"]: item for item in cv.interpret(ct.read([_turn()]), marco)["criteria"]}
    assert vacios["H1"]["status"] == cv.NO_EVIDENCE
    assert "score" not in str(vacios["H1"]).lower() and "fail" not in str(vacios["H1"]).lower()


def test_d5_la_vinculacion_tecnica_llega_al_registro_en_los_veinticinco():
    """Antes del cableado, cinco comportamientos quedaban «ligados» y sin ningún camino donde leerlos."""
    dicho = cl.link(_program())
    # `TD-556`: 31 y no 33, por el retiro de `TD-497`. Lo que esta prueba protege sigue intacto: ninguno de los que
    # SÍ están vinculados queda sin un camino donde leerse.
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    # 2026-12-30, HALLAZGO que esta linea deja medido: `linked` sigue en 30 y `through_the_record` baja a 29.
    # No es un redondeo: `R3-01.b2` perdio su evidencia EXIGIBLE por la tercera afirmacion del mandato, y esta
    # capa lo sigue contando como ligado y como que llega al registro porque tiene declarada la capacidad
    # `RECENT_CASE_CONTEXT`, cuyos caminos estan cableados. Es una SEGUNDA ruta que no pasa por
    # `curricular_behaviors.requirement_of`, asi que las dos capas discrepan sobre el mismo comportamiento.
    # Se declara y NO se arregla aqui: si un camino de capacidad cuenta como la evidencia de la clase que la
    # frase pretende es decision docente (`TD-842`, `docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`).
    assert dicho["linked"] == 30 and dicho["reaching_the_record"] == 30
    assert dicho["linked_without_a_path"] == []
    assert dicho["through_the_record"] == 29 and dicho["through_a_capability"] == 5
    # 2026-12-28 (tarde): `R1-07·b1` pasó de llegar al registro SÓLO por la capacidad del traspaso a tener su propio
    # campo, la respuesta del residente (`CT-4`). La capacidad sigue declarada y sus dos caminos siguen ahí: lo que
    # cambió es que ahora hay además dónde leer lo que esta persona dijo del traspaso, que es lo que el
    # comportamiento pide. Las dos cosas conviven y no se mezclan.
    fila = next(row for row in dicho["rows"] if row["behavior_id"] == "R1-07·b1")
    assert fila["record_fields"] == ["framing_use.handover_impression.words"]
    assert fila["reaches_the_record"] is True
    assert fila["capability_trace_fields"] == ["context.handover.interpretation", "context.handover.observations"]


def test_d6_el_hueco_sigue_siendo_de_mecanismo_y_dice_lo_que_falta_entero():
    """Cablear no aprueba nada: lo que queda abierto se enumera, en vez de quedar implícito en un conteo."""
    dicho = gk.classify_program(_program())
    assert dicho["mechanism"] == 4 and dicho["vocabulary"] == 0
    # las DOS filas de capacidad son las del encuadre: las otras ocho son de reflexión y de clase de evidencia, y
    # ninguna de ésas se cierra con una capacidad del simulador
    # 2026-12-28 (tarde): cero, porque los dos del encuadre dejaron de ser huecos. Su texto sigue escrito, declarado
    # cerrado, con qué lo cerró.
    del_encuadre = [row for row in dicho["classified"]
                    if row.get("declared_gap_class") == cb.GAP_AUTHORED_FRAMING]
    assert len(del_encuadre) == 0
    # lo que esta prueba protegía --que al cablear la capacidad no se diera por aprobado nada-- sigue protegido:
    # el texto de los dos huecos cerrados nombra expresamente qué lo cerró, y no dice que nada quede aprobado.
    for bid in cb.CLOSED_GAPS:
        escrito = cb.DECLARED_GAPS[bid]
        assert escrito["class"] == cb.GAP_AUTHORED_FRAMING
        assert cb.declared_gap(bid)["status"] == "CLOSED"
    assert "No se añadió ninguna pregunta" in cb.WHAT_CLOSED_THEM
