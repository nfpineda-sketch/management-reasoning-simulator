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
def test_a1_quedan_treinta_y_uno_de_treinta_y_tres_ligados_y_solo_dos_huecos():
    said = _program()
    assert said["behaviors"] == 33 and said["bound"] == 31
    assert len(said["mechanism_gaps"]) == 2


def test_a2_los_dos_huecos_que_quedan_son_los_de_mecanismo_y_ninguno_de_vocabulario():
    said = gk.classify_program(_program())
    assert said["vocabulary"] == 0 and said["mechanism"] == 2
    assert sorted(row["matched"] for row in said["classified"]) == ["handover", "recent-case"]


def test_a3_cada_entrada_nueva_liga_a_un_campo_que_ya_existia():
    """Eran de vocabulario y no de mecanismo justamente por esto: ninguna abre una capacidad."""
    for frase, esperado in (("what it leaves unresolved", "reasoning.problem_representation"),
                            ("keeps consequential alternatives", "reasoning.problem_representation"),
                            ("integrates several circulatory observations", "reasoning.problem_representation"),
                            ("checks remaining abnormalities", "reassessment.resident"),
                            ("distinguishes an immediate response", "reassessment.resident"),
                            ("protects immediate patient needs", "priority")):
        paths, phrases = cb.match(frase)
        assert esperado in paths, (frase, paths)
        assert phrases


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
def test_c1_los_treinta_y_tres_comportamientos_quedan_vinculados():
    said = cl.link(_program())
    assert said["behaviors"] == 33 and said["linked"] == 33 and said["unlinked"] == 0
    assert said["through_the_record"] == 31 and said["through_a_capability"] >= 2


def test_c2_los_dos_de_mecanismo_se_vinculan_por_su_capacidad_y_no_por_el_registro():
    said = cl.link(_program())
    por_capacidad = said["by_capability"]
    assert "R1-07·b1" in por_capacidad[caps.HANDOVER]
    assert "R2-03·b2" in por_capacidad[caps.RECENT_CASES]
    fila = next(row for row in said["rows"] if row["behavior_id"] == "R1-07·b1")
    assert fila["record_fields"] == [] and fila["needs_capability"] == caps.HANDOVER and fila["linked"] is True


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
