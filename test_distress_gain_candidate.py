"""La ganancia del distress: fundamento y testigos. Punto 4 del mandato nocturno (`TD-606`)."""

from __future__ import annotations

import pytest

import test_distress_gain_candidate_analysis as r


def test_a1_el_candidato_no_tiene_defectos():
    assert r.candidate_problems() == []


def test_b1_los_dos_lectores_siguen_sin_declarar_en_todas_las_familias():
    unset = r.readers_are_unset()
    assert unset["all_unset"] is True
    assert unset["families_checked"] == 6
    for family, row in unset["per_family"].items():
        for name, value in row.items():
            assert value is None, f"{family}.{name} ya está declarado"


def test_b2_ninguna_de_las_dos_ganancias_puede_introducir_una_unidad_nueva():
    analysis = r.dimensional_analysis()
    assert analysis["both_are_dimensionless"] is True
    assert analysis["the_sympathetic_one_is_capped"] is True
    assert analysis["the_respiratory_one_is_guarded"] is True
    assert analysis["so_no_new_unit_enters"] is True
    assert "decisión docente" in analysis["what_is_still_needed"]


def test_c1_la_calidad_de_las_fuentes_se_declara_debil_y_no_se_suaviza():
    assert "DÉBIL" in r.LITERATURE["source_quality"]
    assert "fuentes primarias o GINA" in r.LITERATURE["source_quality"]
    assert r.LITERATURE["citable_anchor"].startswith("FC > 110")


def test_c2_la_literatura_prohibe_la_forma_mas_comoda_de_la_ganancia():
    """Un estudio de urgencias no halló correlación entre la frecuencia y la obstrucción."""
    limitation = r.the_limitation()
    assert limitation["name"] == "ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION"
    assert "ninguna correlación" in limitation["evidence"]
    assert "mechanics_efficiency" in limitation["what_it_forbids"]
    assert limitation["status"] == "ABIERTA_A_DECISION_DOCENTE"


def test_d1_los_tres_testigos_existen_y_ninguno_esta_elegido():
    assert set(r.WITNESSES) == {"LOW", "CENTER_REFERENCE", "HIGH"}
    assert r.WITNESSES["LOW"]["sympathetic"] < r.WITNESSES["CENTER_REFERENCE"]["sympathetic"] \
        < r.WITNESSES["HIGH"]["sympathetic"]
    assert "NO por calibración" in r.WITNESSES["CENTER_REFERENCE"]["rationale"]
    assert "ninguno de los tres testigos está elegido" in r.NOTHING_CHOSEN


def test_e1_la_recomendacion_es_reversible_por_construccion():
    recommendation = r.recommendation()
    assert "rama independiente" in recommendation["do"]
    assert "elegir un testigo" in recommendation["do_not"]
    assert "poniendo los dos lectores en None" in recommendation["why_reversible"]
    assert "revisión docente de trayectorias" in recommendation["what_would_validate_it"]


def test_e2_nada_se_aprueba_aqui():
    nots = r.what_this_does_not_do()
    assert any("siguen UNSET" in text for text in nots)
    assert any("no elige ni calibra" in text for text in nots)
    assert any("que la literatura no respalda" in text for text in nots)
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
