"""El trabajo respiratorio y sus observables. Punto 4 del mandato del 2026-12-29 (`TD-600`).

Ninguna prueba aquí declara una ganancia, publica un observable ni edita el núcleo.
"""

from __future__ import annotations

import pytest

import test_respiratory_work_connection_analysis as r


def test_a1_la_medicion_no_tiene_defectos():
    assert r.connection_problems() == []


def test_b1_el_trabajo_respiratorio_SI_llega_a_un_observable_clinico():
    """**Corrige `TD-600`:** la eficiencia mecánica tiene destino, y es la PaCO2."""
    work = r.where_the_work_lands()
    assert work["it_lands_on_the_paco2"]
    assert work["paco2_effect_per_case"] == {"asthma_49m": 10.07, "asthma_24f": 5.66}
    rows = r.measured()
    assert rows["asthma_49m"]["with_the_writer"]["analytic_paco2"] == 105.69
    assert rows["asthma_49m"]["without_any_writer"]["analytic_paco2"] == 95.62


def test_b2_que_no_mueva_la_frecuencia_es_diseno_declarado_y_no_un_defecto():
    """La semántica única de `W` dice «no W → RR»: la eficiencia no debe mover la frecuencia."""
    work = r.where_the_work_lands()
    assert work["it_does_not_land_on_the_respiratory_rate"]
    assert "no W -> RR" in r.DECLARED_CHAIN
    assert "decisión de diseño" in work["why_not_the_rate"] or "por diseño declarado" in work["why_not_the_rate"]
    import clinical_core.respiratory_mechanics as rm
    assert "no W -> RR" in rm.DECISIONS["UNIQUE_W_SEMANTICS"], "citado del propio núcleo, no de mi memoria"


def test_b3_la_fisica_es_clinicamente_coherente_y_no_hizo_falta_constante_nueva():
    """Una PaCO2 de 105,7 en un asma severa es insuficiencia hipercápnica: lo que un asma severa produce."""
    work = r.where_the_work_lands()
    assert work["no_new_constant_was_needed"] is True
    assert "hipercápnica" in work["the_physics_is_clinically_coherent"]
    rows = r.measured()
    severe = rows["asthma_49m"]["with_the_writer"]["analytic_paco2"]
    mild = rows["asthma_24f"]["with_the_writer"]["analytic_paco2"]
    assert severe > mild, "el caso severo debe retener más CO2 que el leve"


def test_c1_el_hueco_real_es_que_la_PaCO2_no_se_publica():
    """No que nadie lea la eficiencia: que su destino clínico no está entre los observables publicados."""
    gap = r.the_real_gap()
    assert gap["the_paco2_is_not_a_published_observable"] is True
    assert "no lleva la PaCO2" in gap["how_we_know"]
    assert "no una constante nueva" in gap["what_would_close_it"]
    import clinical_core.derived as dv
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS["asthma"]
    anchors = adapter.anchors("asthma_49m", "midpoint")
    profile = adapter.profile("midpoint")
    import clinical_core.integration as integration
    state = integration.run(anchors, list(adapter.writers("asthma_49m", "midpoint")), 2, profile).states[0]
    published = set(dv.derive(state, anchors, profile).to_dict())
    assert not {"paco2", "analytic_paco2", "abg_paco2"} & published, \
        "si el derivado publica la PaCO2, este hueco se cerró y hay que rehacer la medición"


def test_d1_el_distress_es_una_segunda_cantidad_con_tres_ausencias():
    distress = r.the_distress_is_a_second_quantity()
    assert distress["the_case_declares_no_arrival_distress"]
    assert distress["the_writer_has_no_distress_field"]
    assert distress["both_readers_are_unset"]
    for row in r.measured().values():
        assert row["with_the_writer"]["respiratory_distress"] == 0.0
        assert row["effects"]["respiratory_distress"] == 0.0


def test_d2_la_mecanica_comun_ya_esta_encendida_asi_que_el_invariante_se_cumpliria():
    distress = r.the_distress_is_a_second_quantity()
    assert distress["but_the_common_mechanics_is_on"] is True
    assert "P2T-1A" in distress["so_the_invariant_would_hold"]


def test_e1_las_seis_relaciones_estan_comprobadas_y_el_agotamiento_se_declara_no_medido():
    """«Comprueba sus relaciones con ventilación, mecánica respiratoria, intercambio gaseoso, impulso
    respiratorio, compensación y agotamiento.»"""
    checked = r.relations_checked()
    for name in r.RELATIONS:
        assert name in checked, name
        assert checked[name]["finding"], name
    assert checked["exhaustion"]["measured"] is False
    assert "prohíbe inventarla" in checked["exhaustion"]["finding"], \
        "el agotamiento exigiría una constante de tiempo, y no se inventa para conseguir un cambio visible"


def test_f1_no_se_eligio_ninguna_constante():
    """«Reutiliza la física existente y no introduzcas constantes arbitrarias.»"""
    nots = r.what_this_does_not_do()
    assert any("sería elegir una constante" in text for text in nots)
    assert any("no publica la PaCO2" in text for text in nots)
    assert any("no edita `clinical_core/`" in text for text in nots)
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
