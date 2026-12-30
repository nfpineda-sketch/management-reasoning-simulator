"""LAS CASILLAS DE ENCUADRE, EN EL ENCUENTRO REAL (decisión docente del 2026-12-28, punto 3).

QUÉ AUTORIZÓ. «Autorizo su activación experimental en la rama de desarrollo. Integra el texto candidato dentro del
flujo existente, únicamente cuando el encuentro haya proporcionado ese contexto. El propósito es identificar si el
residente utilizó, cuestionó o reinterpretó la información recibida, no obligarlo a justificar retrospectivamente
cada acción. Evalúa la carga cognitiva, la duplicación de preguntas y la utilidad educativa mediante encuentros
completos.»

CÓMO SE EVALÚAN LAS TRES COSAS QUE PIDIÓ, SOBRE ENCUENTROS COMPLETOS Y NO EN ABSTRACTO.
  * **carga cognitiva** · cuántas casillas aparecen de verdad en un encuentro entero, y en cuántos casos del banco
    aparece alguna. Medido, no supuesto: con la compuerta abierta, el encuentro de `acs_54m_inferior` ofrece **una**
    y el de `gi_bleed_57m` **ninguna**; en el banco congelado, 6 de 31 ofrecen una y **0** ofrecen la segunda;
  * **duplicación de preguntas** · ninguna de las dos casillas pregunta lo que ya pregunta otra cosa: se comparan
    contra las seis ranuras del razonamiento del encuentro, las cuatro preguntas de la revisión posterior y la
    pregunta de la captura retrospectiva, campo por campo y no por impresión;
  * **utilidad educativa** · lo que el residente escribe llega a la lectura como **conducta suya**, bajo su propia
    procedencia, y el texto del material **nunca** aparece bajo esa conducta. Lo que no llega también se dice: la
    casilla cierra la mitad de `R1-07·b1` y `R2-03·b2` que faltaba, y la otra mitad es decisión curricular.

CONTROL NEGATIVO EN TODO. Con la compuerta cerrada la aplicación es la de siempre: ninguna casilla, nada escrito y
el mismo texto en pantalla. Con la compuerta abierta y un caso que no entrega el elemento, tampoco.

LO QUE NO HACE. No puntúa, no retiene ninguna orden, no toca el motor ni el lector, no añade pregunta a la revisión
posterior y no decide si las casillas se ofrecen a residentes: eso es decisión docente.

POR QUÉ ESTE MÓDULO NOMBRA `MRS_TEST_POSTGRES_URL`. *[2026-12-30, `TD-853`]* El arnés importado de
`test_e2e_encounter_through_the_screens.py` parametriza cada prueba suya sobre los DOS motores de la tienda, SQLite y
PostgreSQL, y el ejecutor escalonado decide a qué archivo le levanta un cluster desechable **leyendo el texto de cada
archivo** en busca de ese nombre. Un archivo que necesita PostgreSQL a través de un arnés importado es, para esa
heurística, invisible: en el nivel 3 del candidato `93d0a100` este módulo omitió sus variantes de PostgreSQL **«por
configuración»**, que es la clase de omisión que impide el verde aunque el cluster esté levantado. Nombrarlo aquí es
la declaración que el ejecutor lee, igual que en `test_phase5_case_workshop_screen.py`; el límite de la heurística
queda en `TD-482`.
"""
from __future__ import annotations

from copy import deepcopy

import pytest

import encounter_framing as ef
import framing_capture as fc
from test_e2e_encounter_through_the_screens import (  # el arnés de punta a punta, reutilizado tal cual
    CASE, CASO_DEL_RETO_DEL_CURRICULO, close_and_review, no_language_model, open_app, program,
    programa_con_el_reto_real, send, text_of, three_decisions, widget)

__all__ = ["no_language_model", "program", "programa_con_el_reto_real"]

CON_IMPRESION = CASO_DEL_RETO_DEL_CURRICULO          # `acs_54m_inferior`: uno de los seis que la entregan
SIN_NINGUNA = CASE                                    # `gi_bleed_57m`: ninguno de los dos elementos
RESPUESTA = "The handover called it a STEMI; I treated it as an undifferentiated chest pain until the ECG."


def begin(at):
    """Lo mismo que el arnés de punta a punta, sin fijar el caso: aquí el caso lo elige la fixture, y las dos
    fixtures abren casos distintos a propósito -- uno que entrega el elemento y otro que no."""
    widget(at.button, "Begin Encounter").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    return at.session_state["_attempt_id"]


def _abre_la_compuerta(monkeypatch):
    monkeypatch.setenv(fc.GATE_VARIABLE, fc.GATE_ON)


def _casillas(at) -> list:
    textos = [str(item.label) for item in at.expander]
    return [elemento for elemento in fc.QUESTIONS
            if any(fc.question_text(elemento, "en") in texto for texto in textos)]


# -- A · carga cognitiva, medida sobre el encuentro entero --------------------------------------------------------

def test_a1_con_la_compuerta_abierta_un_encuentro_entero_ofrece_UNA_casilla(programa_con_el_reto_real, monkeypatch):
    """Una casilla, una vez, y no por acción: es lo que la decisión pidió y es lo que se mide."""
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = programa_con_el_reto_real
    at = open_app(people["resident"]["token"])
    begin(at)
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == CON_IMPRESION
    ofrecidas = _casillas(at)
    assert ofrecidas == ["HANDOVER_IMPRESSION"], ofrecidas
    # y sigue siendo UNA después de tres decisiones: no se repite por orden
    three_decisions(at)
    assert _casillas(at) == ["HANDOVER_IMPRESSION"]


def test_a2_en_un_caso_que_no_entrega_el_elemento_no_hay_ninguna_casilla(program, monkeypatch):
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = program
    at = open_app(people["resident"]["token"])
    begin(at)
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == SIN_NINGUNA
    assert _casillas(at) == []
    three_decisions(at)
    assert _casillas(at) == []


def test_a3_el_banco_congelado_dice_cuanta_carga_es_en_total():
    """6 de 31 ofrecen la primera casilla. **Ninguno** ofrece la segunda: medido, y es un hallazgo, no un detalle."""
    totales = ef.survey()["totals"]
    assert totales["cases"] == 31
    assert totales["with_handover_impression"] == 6
    assert totales["with_recent_case_context"] == 0, (
        "la casilla de `RECENT_CASE_CONTEXT` no puede aparecer en ningún caso del banco de hoy")


# -- B · control negativo: con la compuerta cerrada la aplicación es la de siempre ---------------------------------

def test_b1_con_la_compuerta_cerrada_no_hay_casilla_ni_en_el_caso_que_si_entrega(programa_con_el_reto_real,
                                                                                 monkeypatch):
    monkeypatch.delenv(fc.GATE_VARIABLE, raising=False)
    store, people, _motor = programa_con_el_reto_real
    at = open_app(people["resident"]["token"])
    begin(at)
    assert at.session_state["state"]["encounter_spec"]["variant_id"] == CON_IMPRESION
    assert _casillas(at) == []
    assert fc.responses_of(at.session_state["state"]) == {}


def test_b2_la_compuerta_solo_se_abre_con_el_valor_exacto(monkeypatch):
    for valor, abierta in (("on", True), ("ON", True), (" on ", True), ("1", False), ("true", False),
                           ("", False), ("off", False)):
        monkeypatch.setenv(fc.GATE_VARIABLE, valor)
        assert fc.gate_is_open() is abierta, valor
    monkeypatch.delenv(fc.GATE_VARIABLE, raising=False)
    assert fc.gate_is_open() is False


# -- C · duplicación de preguntas, campo por campo -----------------------------------------------------------------

def test_c1_ninguna_casilla_pregunta_lo_que_ya_pregunta_otra_cosa():
    """Se compara contra las TRES cosas que ya preguntan algo, no contra una impresión de que «suena parecido»."""
    import app
    import retrospective_capture as rc
    ranuras = {"problem_representation", "management_priority", "rationale", "expected_effect",
               "preservation_goal", "reassessment_target"}
    revision = {campo for campo, _texto in app.REVIEW_RESPONSE_FIELDS}
    # 1 · ninguna casilla escribe en una ranura del razonamiento ni en un campo de la revisión
    assert fc.KEY not in ranuras and fc.KEY not in revision
    for elemento in fc.QUESTIONS:
        assert elemento not in ranuras and elemento not in revision
    # 2 · y ninguna pregunta repite el texto de otra: las tres fuentes preguntan cosas distintas
    textos_otros = {str(texto).lower() for _campo, texto in app.REVIEW_RESPONSE_FIELDS}
    textos_otros.add(str(rc.QUESTION.get("en", rc.QUESTION) if isinstance(rc.QUESTION, dict)
                         else rc.QUESTION).lower())
    for elemento in fc.QUESTIONS:
        mio = fc.question_text(elemento, "en").lower()
        assert mio not in textos_otros
        assert not any(mio in otro or otro in mio for otro in textos_otros if otro)


def test_c2_la_casilla_pregunta_por_la_conducta_y_no_por_una_justificacion_retrospectiva():
    """«…no obligarlo a justificar retrospectivamente cada acción». Las dos preguntan por el MATERIAL, no por la
    acción, y ninguna usa el porqué."""
    for elemento, pregunta in fc.QUESTIONS.items():
        assert pregunta["asks_for"] == "THE_RESIDENTS_OWN_CONDUCT_NOT_THE_MATERIAL_THEY_WERE_GIVEN"
        for idioma in ("en", "es"):
            texto = fc.question_text(elemento, idioma).lower()
            assert "why" not in texto and "por qué" not in texto and "porque" not in texto
            assert "justif" not in texto


# -- D · utilidad educativa: lo escrito llega como conducta, y el material nunca ------------------------------------

def test_d1_lo_que_el_residente_escribe_queda_bajo_su_propia_procedencia(programa_con_el_reto_real, monkeypatch):
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = programa_con_el_reto_real
    at = open_app(people["resident"]["token"])
    begin(at)
    at.text_area(key="framing_capture_HANDOVER_IMPRESSION_text").set_value(RESPUESTA)
    widget(at.button, "Save").click().run()
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    guardado = fc.responses_of(at.session_state["state"])
    assert set(guardado) == {"HANDOVER_IMPRESSION"}
    anotado = guardado["HANDOVER_IMPRESSION"]
    assert anotado["words"] == RESPUESTA
    assert anotado["provenance"] == fc.PROVENANCE
    assert isinstance(anotado["written_at_minute"], int)
    # y la casilla ya no se vuelve a ofrecer: no es un cuestionario que insista
    assert _casillas(at) == []


def test_d2_el_texto_del_material_no_viaja_bajo_la_conducta(programa_con_el_reto_real, monkeypatch):
    """La distinción que el mandato prohíbe confundir, comprobada sobre lo guardado y no prometida."""
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = programa_con_el_reto_real
    at = open_app(people["resident"]["token"])
    begin(at)
    marco = ef.framing_of(at.session_state["state"])
    entregado = str(ef.supplied_for(marco, "HANDOVER_IMPRESSION").get("text") or "")
    at.text_area(key="framing_capture_HANDOVER_IMPRESSION_text").set_value(RESPUESTA)
    widget(at.button, "Save").click().run()
    anotado = fc.responses_of(at.session_state["state"])["HANDOVER_IMPRESSION"]
    assert entregado, "el caso sí entregó un texto, si no esta prueba no mide nada"
    assert entregado not in str(anotado), "el material del caso no se copia dentro de la conducta"
    assert anotado["answers"] == "HANDOVER_IMPRESSION", "se guarda A QUÉ responde, no el texto de lo que responde"
    assert anotado["is_not"] == "THE_MATERIAL_THE_ENCOUNTER_SUPPLIED"


def test_d3_una_casilla_vacia_no_es_una_omision(programa_con_el_reto_real, monkeypatch):
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = programa_con_el_reto_real
    at = open_app(people["resident"]["token"])
    begin(at)
    widget(at.button, "Save").click().run()                      # sin escribir nada
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert fc.responses_of(at.session_state["state"]) == {}
    assert _casillas(at) == ["HANDOVER_IMPRESSION"], "sigue ofrecida: nada escrito es nada guardado"


def test_d4_la_mitad_que_queda_abierta_se_dice_en_vez_de_darse_por_cerrada():
    """La casilla cierra la mitad material del hueco. La otra mitad es que el currículo lo lea, y no está concedida."""
    import curricular_behaviors as cb
    for bid in ("R1-07·b1", "R2-03·b2"):
        hueco = cb.declared_gap(bid)
        assert hueco["class"] == cb.GAP_AUTHORED_FRAMING
        assert hueco["what_would_close_it"]
    cerradas = {fc.QUESTIONS[e]["closes_half_of"] for e in fc.QUESTIONS}
    assert cerradas == {"R1-07·b1", "R2-03·b2"}


# -- E · el encuentro completo no cambia por la casilla ------------------------------------------------------------

def test_e1_el_encuentro_se_cierra_igual_con_la_casilla_respondida(programa_con_el_reto_real, monkeypatch):
    """Un encuentro COMPLETO, de principio a fin, con la casilla contestada: ni retiene una orden ni cambia el cierre."""
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = programa_con_el_reto_real
    token = people["resident"]["token"]
    at = open_app(token)
    attempt_id = begin(at)
    at.text_area(key="framing_capture_HANDOVER_IMPRESSION_text").set_value(RESPUESTA)
    widget(at.button, "Save").click().run()
    traza = three_decisions(at)
    assert len(traza) == 3, "las tres decisiones se ejecutaron igual"
    close_and_review(at)
    registro = store.get_attempt(token, attempt_id)
    assert registro["status"] == "completed"
    # y ninguna de las tres decisiones lleva la respuesta de la casilla dentro de su razonamiento
    for paso in traza:
        assert RESPUESTA not in str(paso.get("reasoning") or {})


def test_e2_ninguna_puntuacion_cambia_por_la_casilla(programa_con_el_reto_real, monkeypatch):
    """Lo que la casilla escribe vive fuera de todo conteo: se comprueba sobre el intento cerrado."""
    _abre_la_compuerta(monkeypatch)
    store, people, _motor = programa_con_el_reto_real
    token = people["resident"]["token"]
    at = open_app(token)
    attempt_id = begin(at)
    at.text_area(key="framing_capture_HANDOVER_IMPRESSION_text").set_value(RESPUESTA)
    widget(at.button, "Save").click().run()
    three_decisions(at)
    close_and_review(at)
    registro = store.get_attempt(token, attempt_id)
    puntajes = {clave: valor for clave, valor in registro.items()
                if "score" in str(clave).lower() or "points" in str(clave).lower()}
    for valor in puntajes.values():
        assert RESPUESTA not in str(valor)
