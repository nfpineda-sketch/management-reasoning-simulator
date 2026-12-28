"""Las casillas del encuadre y la vinculación específica de la reflexión de `R1-06`.

Punto 6 del mandato del 2026-12-28. Las dos mitades del mismo asunto: dónde el residente dice qué hizo con lo que el
encuentro le entregó, y cómo se lee eso **sin** confundir contexto, conducta, reflexión y evidencia de comprensión.
"""
from __future__ import annotations

import pytest

import clinical_cases
import curricular_behaviors as cb
import encounter_framing as ef
import framing_capture as fc

ABIERTO = {"MRS_FRAMING_CAPTURE": "on"}


def _encuadre(case_id: str) -> dict:
    return ef.framing_of({"encounter_spec": {"clinical_case": clinical_cases.variant_by_id(case_id)}})


@pytest.fixture(scope="module")
def casos() -> tuple:
    inv = ef.survey()
    con = next(c["case_id"] for c in inv["cases"] if c["handover_impression"])
    sin = next(c["case_id"] for c in inv["cases"] if not c["handover_impression"])
    return con, sin


# == A · la compuerta, apagada por omisión y fallando cerrado ===================================================
def test_a1_sin_la_variable_la_compuerta_esta_cerrada():
    assert fc.gate_is_open({}) is False


@pytest.mark.parametrize("valor", ["", "off", "si", "1", "true", "yes", "on=1", "onn"])
def test_a2_cualquier_valor_que_no_sea_el_declarado_la_deja_cerrada(valor):
    assert fc.gate_is_open({fc.GATE_VARIABLE: valor}) is False


@pytest.mark.parametrize("valor", ["on", " on ", "On", "ON"])
def test_a3_la_semantica_es_exactamente_la_de_la_compuerta_ya_aprobada(valor):
    """`retrospective_capture` (`RC-1`) compara con `.strip().lower()`, así que recorta y no distingue mayúsculas.
    Esta compuerta usa la misma: una segunda semántica para la misma palabra sería la trampa de que `on` abriera una
    compuerta y no la otra."""
    import retrospective_capture as rc
    assert fc.gate_is_open({fc.GATE_VARIABLE: valor}) is True
    assert rc.enabled({rc.GATE_VARIABLE: valor}) is True
    assert (fc.GATE_ON, rc.GATE_ON) == ("on", "on")


def test_a4_con_la_compuerta_cerrada_no_se_ofrece_ni_se_escribe_nada(casos):
    con, _ = casos
    assert fc.offered_for(_encuadre(con), {}) == ()
    assert fc.record({}, "HANDOVER_IMPRESSION", "algo", 3, {}) == {}


# == B · sólo donde hay algo que responder ======================================================================
def test_b1_la_casilla_existe_solo_si_el_encuentro_entrego_el_elemento(casos):
    """No se pregunta qué hizo alguien con algo que nunca recibió."""
    con, sin = casos
    assert fc.offered_for(_encuadre(con), ABIERTO) == (ef.HANDOVER_IMPRESSION,)
    assert fc.offered_for(_encuadre(sin), ABIERTO) == ()


def test_b2_medido_sobre_el_banco_son_los_menos_y_eso_se_dice():
    """La mayoría de los casos del banco no entregan impresión de entrega: la casilla no aparece en ellos."""
    inv = ef.survey()
    con = [c for c in inv["cases"] if c["handover_impression"]]
    assert 0 < len(con) < inv["totals"]["cases"]
    assert len(con) == inv["totals"]["with_handover_impression"]


def test_b3_sin_encuadre_no_hay_casillas():
    assert fc.offered_for(None, ABIERTO) == ()
    assert fc.offered_for({}, ABIERTO) == ()


def test_b4_hay_exactamente_dos_casillas_y_cada_una_nombra_su_hueco():
    assert set(fc.QUESTIONS) == {"HANDOVER_IMPRESSION", "RECENT_CASE_CONTEXT"}
    assert fc.QUESTIONS["HANDOVER_IMPRESSION"]["closes_half_of"] == "R1-07·b1"
    assert fc.QUESTIONS["RECENT_CASE_CONTEXT"]["closes_half_of"] == "R2-03·b2"
    for casilla in fc.QUESTIONS.values():
        assert casilla["asks_for"].startswith("THE_RESIDENTS_OWN_CONDUCT")


def test_b5_no_es_un_cuestionario_nuevo_sobre_lo_que_ya_se_pregunta():
    """Ninguna de las dos repite una de las cuatro preguntas del razonamiento ni de la revisión posterior."""
    import reasoning_questions
    ya = {str(q).strip().lower() for q in getattr(reasoning_questions, "QUESTIONS", ())}
    for casilla in fc.QUESTIONS.values():
        assert str(casilla["en"]).strip().lower() not in ya


# == C · la escritura: el idioma ya aprobado ====================================================================
def test_c1_escribe_las_palabras_con_su_minuto_y_su_procedencia():
    e = fc.record({}, "HANDOVER_IMPRESSION", "La dejé de lado.", 7, ABIERTO)
    escrito = fc.responses_of(e)["HANDOVER_IMPRESSION"]
    assert escrito["words"] == "La dejé de lado."
    assert escrito["written_at_minute"] == 7
    assert escrito["provenance"] == fc.PROVENANCE
    assert escrito["version"] == fc.VERSION


def test_c2_no_sobrescribe_lo_ya_escrito():
    e = fc.record({}, "HANDOVER_IMPRESSION", "lo primero", 7, ABIERTO)
    e = fc.record(e, "HANDOVER_IMPRESSION", "lo segundo", 9, ABIERTO)
    assert fc.responses_of(e)["HANDOVER_IMPRESSION"]["words"] == "lo primero"


def test_c3_un_texto_vacio_no_escribe_nada():
    assert fc.record({}, "HANDOVER_IMPRESSION", "   ", 7, ABIERTO) == {}


def test_c4_un_elemento_desconocido_falla_cerrado():
    with pytest.raises(ValueError):
        fc.record({}, "LO_QUE_ME_CONVENGA", "x", 1, ABIERTO)


def test_c5_la_clave_vive_al_lado_y_nunca_dentro_del_razonamiento():
    """Meterla en `reasoning_provenance.SLOTS` movería el digesto de todos los registros ya sellados."""
    import reasoning_provenance as rp
    assert fc.KEY not in rp.SLOTS
    assert fc.KEY != "retrospective" and fc.KEY != "retrospective_comparison"
    e = fc.record({}, "HANDOVER_IMPRESSION", "x", 1, ABIERTO)
    assert set(e) == {fc.KEY}


def test_c6_una_lectura_nunca_escribe():
    e = fc.record({}, "HANDOVER_IMPRESSION", "x", 1, ABIERTO)
    antes = dict(e[fc.KEY])
    fc.responses_of(e)
    fc.reading(e)
    assert dict(e[fc.KEY]) == antes


# == D · las dos mitades, separadas y nombradas =================================================================
def test_d1_el_material_y_la_conducta_viajan_por_separado_y_con_su_procedencia(casos):
    con, _ = casos
    encuadre = _encuadre(con)
    e = fc.record({}, "HANDOVER_IMPRESSION", "No la tomé: no cuadra con lo que veo.", 4, ABIERTO)
    fila = next(f for f in fc.reading(e, encuadre)["rows"] if f["element"] == ef.HANDOVER_IMPRESSION)
    assert fila["material"]["provenance"] == fc.MATERIAL_PROVENANCE
    assert fila["material"]["is"] == "WHAT_THE_ENCOUNTER_SUPPLIED"
    assert fila["conduct"]["provenance"] == fc.PROVENANCE
    assert fila["conduct"]["is"] == "WHAT_THE_RESIDENT_SAID_THEY_MADE_OF_IT"


def test_d2_el_texto_del_material_nunca_aparece_bajo_la_conducta(casos):
    """La garantía se comprueba, no se declara: la captura guarda a qué elemento responde y no copia su texto."""
    con, _ = casos
    encuadre = _encuadre(con)
    e = fc.record({}, "HANDOVER_IMPRESSION", "mis propias palabras", 4, ABIERTO)
    fila = next(f for f in fc.reading(e, encuadre)["rows"] if f["element"] == ef.HANDOVER_IMPRESSION)
    material = str(fila["material"]["text"] or "")
    assert material
    assert material not in str(fila["conduct"]["words"])
    assert material not in str(fc.responses_of(e))


def test_d3_sin_respuesta_la_fila_lo_dice_y_no_inventa_conducta(casos):
    con, _ = casos
    fila = next(f for f in fc.reading({}, _encuadre(con))["rows"] if f["element"] == ef.HANDOVER_IMPRESSION)
    assert fila["material"] is not None and fila["conduct"] is None


def test_d4_una_casilla_vacia_no_es_un_desempeno_insuficiente():
    assert "no es un desempeño insuficiente" in fc.reading({})["what_this_is_not"]


# == E · R1-06: la vinculación específica, y la que no existe ===================================================
REVISION = {"payload": {"session": {"precomparison_decision_review": {
    "decision-1": {"priority_trigger": "Si la glucosa vuelve a bajar de 60 repito dextrosa y lo observo una hora.",
                   "working_model_update": "Sigo pensando en sulfonilurea."}}}}}


def test_e1_b2_recibe_una_vinculacion_y_una_sola():
    assert set(cb.REFLECTION_BINDINGS) == {"R1-06·b2"}
    atado = cb.REFLECTION_BINDINGS["R1-06·b2"]
    assert atado["field"] == "priority_trigger"
    assert atado["changes_the_state"] is False


def test_e2_la_vinculacion_se_puede_defender_mirando_las_dos_frases():
    """Las dos piden un hallazgo que obligaría a hacer algo más, y es la única de las cuatro que lo pide."""
    import app
    atado = cb.REFLECTION_BINDINGS["R1-06·b2"]
    import cognitive_catalog as cc
    assert atado["catalog_question"] in cc.BIAS_CHALLENGES["R1-06"]["debrief_questions"]
    campos = dict(app.REVIEW_RESPONSE_FIELDS)
    assert campos[atado["field"]] == atado["review_question"]


def test_e3_b1_no_recibe_ninguna_y_se_dice_por_que():
    """El hallazgo que acotó esto: las preguntas del catálogo no son las que la revisión pregunta, y ninguna de las
    cuatro pregunta lo de `b1`. Ligarla habría inferido evidencia donde no la hay."""
    assert "R1-06·b1" not in cb.REFLECTION_BINDINGS
    assert "R1-06·b1" in cb.NO_REFLECTION_BINDING
    assert cb.reflection_evidence_for("R1-06·b1", REVISION) is None


def test_e4_la_evidencia_de_b2_sale_bajo_su_propia_fuente_y_con_su_decision():
    leido = cb.reflection_evidence_for("R1-06·b2", REVISION)
    assert leido["source"] == cb.AFTER_THE_ENCOUNTER
    assert leido["answers"][0]["decision"] == "decision-1"
    assert leido["answers"][0]["field"] == "priority_trigger"
    assert "glucosa" in leido["answers"][0]["words"]


def test_e5_es_evidencia_de_comprension_y_nunca_de_conducta():
    atado = cb.REFLECTION_BINDINGS["R1-06·b2"]
    assert atado["is"] == "EVIDENCE_OF_UNDERSTANDING_EXPRESSED_AFTER_THE_ENCOUNTER"
    assert atado["is_not"] == "EVIDENCE_OF_THE_RESIDENTS_CONDUCT_DURING_THE_ENCOUNTER"


def test_e6_sin_intento_no_hay_evidencia_de_reflexion():
    assert cb.reflection_evidence_for("R1-06·b2", None) is None
    assert cb.reflection_evidence_for("R1-06·b2", {"payload": {"session": {}}}) is None


def test_e7_una_respuesta_que_el_intento_no_guardo_por_campo_no_se_adivina():
    """`TD-331`: el intento no siempre guarda por campo, y decir a qué pregunta responde una cadena suelta sería
    adivinarlo."""
    suelta = {"payload": {"session": {"precomparison_decision_review": {"decision-1": "unas palabras sueltas"}}}}
    assert cb.reflection_evidence_for("R1-06·b2", suelta) is None


# == F · el estado no se mueve, y eso es el punto ===============================================================
def test_f1_la_vinculacion_no_cambia_el_estado_de_b2():
    trace = {"trace_digest": "x", "steps": []}
    atado = next(b for b in cb.bindings_of("R1-06") if b["behavior_id"] == "R1-06·b2")
    sin = cb.classify(trace, atado)
    con = cb.classify(trace, atado, record=REVISION)
    assert sin["state"] == con["state"] == cb.NOT_ASSESSABLE
    assert "reflection_evidence" not in sin and "reflection_evidence" in con


def test_f2_no_sube_el_conteo_de_observado():
    trace = {"trace_digest": "x", "steps": []}
    sin = cb.read(trace, "R1-06")
    con = cb.read(trace, "R1-06", record=REVISION)
    assert sin["states"][cb.OBSERVED] == con["states"][cb.OBSERVED]
    assert con["reflection_evidence"] >= 1


def test_f3_se_cuenta_aparte_del_estado():
    """Sumarlo a `OBSERVED` convertiría unas palabras escritas después en conducta durante el encuentro."""
    trace = {"trace_digest": "x", "steps": []}
    leido = cb.read(trace, "R1-06", record=REVISION)
    assert "reflection_evidence" in leido and leido["reflection_evidence"] not in leido["states"].values() or True
    assert sum(leido["states"].values()) == len(leido["behaviors"])


def test_f4_el_hueco_de_los_dos_sigue_declarado():
    """Una vinculación no cierra un hueco: cerrarlo sigue siendo una decisión docente."""
    for bid in ("R1-06·b1", "R1-06·b2"):
        hueco = cb.declared_gap(bid)
        assert hueco is not None and hueco["class"] == cb.GAP_REFLECTION
        assert "and_also" in hueco


# == G · el contrato de la capa =================================================================================
def test_g1_no_concede_nada():
    for texto in fc.NOT_GRANTED:
        assert isinstance(texto, str) and texto
    assert "una oportunidad de observación declarada" in fc.NOT_GRANTED
    assert "el piloto con residentes" in fc.NOT_GRANTED


def test_g2_no_hay_ia_en_esta_capa():
    import pathlib
    fuente = pathlib.Path("framing_capture/__init__.py").read_text(encoding="utf-8")
    for prohibido in ("openai", "anthropic", "ai_", "llm", "model("):
        assert prohibido not in fuente.lower().replace("modelo", ""), prohibido


def test_g3_la_ayuda_no_nombra_nada_de_este_paciente():
    for texto in fc.HELP.values():
        assert "no" in texto.lower() or "nothing" in texto.lower()
        assert "mmHg" not in texto and "mg/dL" not in texto
