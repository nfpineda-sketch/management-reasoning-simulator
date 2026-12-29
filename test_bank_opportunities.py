"""Las ocho oportunidades, evaluadas contra el curso real. Punto 6 del mandato nocturno del 2026-12-29."""

from __future__ import annotations

import pytest

import test_bank_opportunities_analysis as r
from curricular_chain import bank_opportunities as bank, opportunity


def test_a1_la_medicion_no_tiene_defectos():
    assert r.opportunity_problems() == []


def test_b1_las_ocho_clases_del_punto_6_estan_declaradas():
    assert set(bank.DECLARATIONS) == set(bank.CLASSES) and len(bank.CLASSES) == 8
    cases = {row["case"] for row in bank.DECLARATIONS.values()}
    assert cases == {"gi_bleed_57m", "asthma_49m", "opioid_35m", "acs_54m_inferior"}


def test_b2_ninguna_es_un_guion_y_la_guarda_lo_hace_cumplir():
    """Dos alternativas y dos formas de evidencia como mínimo, comprobado por la estructura."""
    for name, row in bank.DECLARATIONS.items():
        declaration = row["declaration"]
        assert len(declaration.management_alternatives) >= 2, name
        assert len(declaration.observable_evidence) >= 2, name
    with pytest.raises(opportunity.OpportunityError, match="una única trayectoria"):
        opportunity.declare(competency="c", situation="s", management_alternatives=("sólo una",),
                            observable_evidence=("a", "b"), physiological_capabilities=("x",),
                            observation_limitations=("y",))


def test_b3_ninguna_se_cierra_por_una_orden_sino_por_una_situacion():
    """«No confundas una orden correcta con comprensión clínica.»"""
    for name, row in bank.DECLARATIONS.items():
        closes = row["declaration"].closes_when
        assert closes, name
        assert "orden" not in closes.lower() or "no** la cierra ninguna orden" in closes, name
    nots = bank.what_this_does_not_do()
    assert any("lo que la cierra es siempre una situación" in text for text in nots)


def test_c1_cinco_de_las_ocho_no_dependen_de_ningun_deterioro():
    """«No debe depender necesariamente de un deterioro fisiológico.»"""
    without = [n for n, row in bank.DECLARATIONS.items() if not row["declaration"].requires_deterioration]
    assert len(without) == 5
    for name in bank.WITHOUT_DETERIORATION:
        assert not bank.DECLARATIONS[name]["declaration"].requires_deterioration, name


def test_d1_la_dinamica_es_REAL_y_no_solo_declarativa():
    """Corrido el curso: al menos una aparece y al menos una desaparece **sin que nadie la mueva**."""
    moved = r.dynamics()
    assert moved["at_least_one_appears_and_one_disappears"] is True
    assert "severity_and_stability_recognition" in moved["disappear_during_the_course"]
    assert "deciding_not_to_intervene" in moved["disappear_during_the_course"]
    detail = moved["detail"]
    assert detail["severity_and_stability_recognition"]["disappeared_at"] == (12,)
    assert detail["severity_and_stability_recognition"]["present_in"] == 12
    assert detail["deciding_not_to_intervene"]["disappeared_at"] == (1,)


def test_d2_lo_que_las_cierra_es_el_curso_y_no_una_orden_del_residente():
    finding = r.the_finding()
    assert finding["the_dynamics_are_real"] is True
    assert "el deterioro del propio paciente" in finding["what_closes_them_without_any_order"]
    assert "ninguna orden del residente intervino" in finding["why_that_matters"]


def test_d3_dos_estan_presentes_todo_el_encuentro_porque_son_relaciones_entre_pasos():
    moved = r.dynamics()
    assert "reassessment" in moved["present_throughout"]
    assert "adaptation" in moved["present_throughout"]
    assert "relaciones entre pasos" in r.the_finding()["and_why"]


def test_e1_una_oportunidad_declarada_puede_NO_EXISTIR_en_el_caso_elegido():
    """Hallazgo: `opioid_35m` llega con SpO₂ 80,0, así que no hay deterioro que prevenir."""
    assert r.dynamics()["never_present"] == ("preventing_deterioration",)
    row = r.DOES_NOT_EXIST["preventing_deterioration"]
    assert row["case"] == "opioid_35m"
    assert "llega ya deteriorado" in row["cause"]
    assert "gi_bleed_57m" in row["where_it_would_exist"]


def test_e2_no_se_baja_el_umbral_para_obtener_verde():
    """«No reduzcas el rigor de las pruebas (…) para acelerar el desarrollo.»"""
    row = r.DOES_NOT_EXIST["preventing_deterioration"]
    assert "sería fabricar la oportunidad" in row["why_it_is_not_a_threshold_problem"]
    assert "diseño de caso" in row["the_decision_it_raises"]
    assert r.the_opportunity_that_does_not_exist()["it_is_a_case_design_decision"] is True


def test_e3_segundo_hallazgo_la_saturacion_no_se_mueve_en_ninguno_de_los_cuatro():
    assert "no se mueve en 60 minutos" in r.SPO2_IS_FLAT
    for case, family in r.CASE_FAMILY.items():
        course = r._course(family, case)
        assert abs(float(course[0]["spo2"]) - float(course[60]["spo2"])) < 1e-6, case


def test_f1_nada_se_registro_en_el_banco_y_nadie_lo_reviso():
    assert bank.STATUS == "CANDIDATE_VERSIONS_NOT_REGISTERED_IN_THE_BANK"
    assert "ninguna persona docente ha revisado" in bank.NOT_REVIEWED
    nots = r.what_this_does_not_do()
    assert any("no registra ninguna oportunidad en el banco" in text for text in nots)
    assert any("ningún juicio docente" in text for text in nots)
    assert opportunity.declared_for_the_bank()["count"] == 0
