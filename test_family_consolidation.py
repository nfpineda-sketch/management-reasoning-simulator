"""Las nueve dimensiones y los seis casos. Punto 5 del mandato nocturno del 2026-12-29."""

from __future__ import annotations

import pytest

import test_family_consolidation_analysis as r


def test_a1_la_medicion_no_tiene_defectos():
    assert r.consolidation_problems() == []


def test_b1_los_seis_casos_tienen_TRES_causas_distintas_y_solo_una_es_un_adaptador():
    grouped = r.causes()
    assert grouped[r.NO_ADAPTER] == ("obstructive_pyelonephritis_58f", "renal_colic_34m", "trauma_hemothorax_41m",
                                     "trauma_limb_hemorrhage_27m")
    assert grouped[r.OUTSIDE_THE_ADAPTER] == ("pulmonary_edema_75f",)
    assert grouped[r.REFUSED_BY_THE_ARRIVAL_RULE] == ("anaphylaxis_63m_betablocked",)
    assert sum(len(v) for v in grouped.values()) == 6


def test_b2_el_caso_de_anafilaxia_lo_rechaza_la_regla_de_llegada_y_eso_es_correcto():
    """Betabloqueado y en fibrilación auricular: anclarlo exige la arquitectura de ritmo, no un adaptador."""
    row = r.the_six()["anaphylaxis_63m_betablocked"]
    assert row["cause"] == r.REFUSED_BY_THE_ARRIVAL_RULE
    assert "only a sinus arrival is anchored" in row["detail"]
    assert "AF" in row["detail"]
    nots = r.what_this_does_not_do()
    assert any("exige la Enmienda 8" in text for text in nots)


def test_c1_las_nueve_dimensiones_estan_y_cuatro_se_declaran_NO_medidas():
    checked = r.what_is_missing_per_dimension()
    assert len(r.DIMENSIONS) == 9
    measured = tuple(n for n in r.DIMENSIONS if checked[n]["measured"])
    unmeasured = tuple(n for n in r.DIMENSIONS if not checked[n]["measured"])
    assert len(measured) == 5 and len(unmeasured) == 4
    assert unmeasured == ("interactions_between_treatments", "complications", "recovery", "relapse")
    for name in unmeasured:
        assert checked[name]["why"], f"{name} debe decir por qué no se midió"


def test_c2_las_cuatro_no_medidas_lo_estan_por_una_razon_estructural_no_por_pereza():
    checked = r.what_is_missing_per_dimension()
    assert "no hay dos intervenciones que interactuar" in checked["interactions_between_treatments"]["why"]
    assert "ninguna familia declara una complicación" in checked["complications"]["why"]
    assert "sólo GI tiene el control de la fuente" in checked["recovery"]["why"]
    assert "sin recuperación no hay recaída" in checked["relapse"]["why"]


def test_d1_ninguna_familia_se_queda_completamente_quieta_en_sesenta_minutos():
    checked = r.what_is_missing_per_dimension()
    assert checked["deterioration_without_treatment"]["families_that_do_not_move_at_all"] == ()
    assert checked["deterioration_without_treatment"]["families_that_deteriorate"] >= 6


def test_d2_la_respuesta_al_oxigeno_es_graduada_en_seis_familias():
    """Parcial (FiO2 0,28) < completa (0,60): la dosis importa."""
    checked = r.what_is_missing_per_dimension()
    graded = checked["partial_and_full_response"]["families_with_a_graded_response"]
    assert graded == ("acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism")
    rows = r.dimensions_measured()
    spo2 = rows["asthma"]["partial_and_full_response"]["spo2"]
    assert spo2["none"] < spo2["partial_28"] < spo2["full_60"]


def test_e1_solo_tres_observables_llegan_a_la_aplicacion():
    checked = r.what_is_missing_per_dimension()
    assert "tres" in checked["observables_reaching_the_app"]["detail"]
    assert "sólo en los dos casos de GI" in checked["observables_reaching_the_app"]["detail"]


def test_e2_no_se_sumo_ningun_adaptador():
    """«No te limites a sumar adaptadores.»"""
    nots = r.what_this_does_not_do()
    assert any("sumarlos era justo lo que el punto 5 dice que no basta" in text for text in nots)
    assert any("no mapea ninguna intervención nueva" in text for text in nots)
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
