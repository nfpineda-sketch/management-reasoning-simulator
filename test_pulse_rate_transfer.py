"""La transferencia de `pulse_rate_bpm`. Punto 3 del mandato del 2026-12-29.

Ninguna prueba aquí transfiere el observable, abre una concesión ni toca `COMMON_VIEW_READERS`.
"""

from __future__ import annotations

import pytest

import test_pulse_rate_transfer_analysis as t


def test_a1_la_medicion_no_tiene_defectos():
    assert t.transfer_problems() == []
    assert len(t.measured()) == 8


def test_b1_el_nucleo_SI_calcula_el_pulso_y_lo_mueve():
    """Segunda comprobación: «que el observable utiliza el mecanismo correspondiente»."""
    rows = t.measured()
    # *[2026-12-29: la primera sonda citó 5,34, que es el minuto 59; el arnés mide el minuto 60 y da 5,45. Se
    #   fija el valor que el arnés mide, no el de la sonda.]*
    assert rows["gi_bleed_57m"]["moves_during_the_course"] == pytest.approx(5.45, abs=0.05)
    assert rows["pulmonary_embolism_61m"]["moves_during_the_course"] > 8.5
    assert t.the_six_checks()["2_the_observable_uses_its_mechanism"]["met"] is True


def test_b2_pero_arranca_en_un_valor_distinto_del_que_el_caso_declara():
    """**El hallazgo que decide esta etapa**: transferir el pulso hoy haría saltar al asma de 132 a 80."""
    rows = t.measured()
    assert rows["asthma_49m"]["declared_by_the_case"] == 132.0
    assert rows["asthma_49m"]["core_at_minute_zero"] == 80.0
    assert rows["asthma_49m"]["arrival_jump"] == -52.0
    assert rows["pulmonary_embolism_61m"]["arrival_jump"] == pytest.approx(-36.36, abs=0.01)
    assert rows["acs_70f_left_main"]["arrival_jump"] == pytest.approx(-28.85, abs=0.01)


def test_b3_los_dos_casos_de_GI_dan_salto_exactamente_cero():
    """Y son justamente los dos que ya tienen autoridad viva de presión."""
    ready = t.transferable_today()
    assert ready["ready"] == ("gi_bleed_57m", "gi_bleed_72f")
    assert ready["families_ready"] == ("gi_bleed",)
    assert len(ready["blocked_by_an_arrival_jump"]) == 6
    for case in ready["ready"]:
        assert t.measured()[case]["arrival_jump"] == 0.0
    import runtime_pressure_grant as grant
    assert set(dict(grant.LIVE_GRANT)["cases"]) == {"gi_bleed_57m", "gi_bleed_72f"}


def test_b4_el_defecto_del_salto_es_preexistente_y_no_lo_introdujo_el_punto_2():
    """Medido sobre el árbol anterior (`085cfd78`): asma y embolia dan el **mismo** salto.

    En el ACS ya existía, de --20,16, y el punto 2 lo movió a --28,85 al pasar de una referencia fija al arribo
    real del caso: no lo creó, lo hizo más visible, igual que destapó el `sbp`.
    """
    before = t.JUMP_BEFORE_THE_CHANGES
    now = t.measured()
    assert before["asthma_49m"] == now["asthma_49m"]["arrival_jump"] == -52.0
    assert before["pulmonary_embolism_61m"] == now["pulmonary_embolism_61m"]["arrival_jump"]
    assert before["acs_70f_left_main"] == -20.16
    assert now["acs_70f_left_main"]["arrival_jump"] == pytest.approx(-28.85, abs=0.01)
    assert abs(now["acs_70f_left_main"]["arrival_jump"]) > abs(before["acs_70f_left_main"])


def test_c1_el_pulso_responde_a_las_intervenciones_en_el_orden_clinico_esperable():
    """Tercera comprobación: sangre antes que cristaloide, y el oxígeno casi nada en una hemorragia."""
    response = t.the_response_is_coherent()
    assert response["every_effect_lowers_the_pulse"]
    assert response["blood_beats_crystalloid_beats_oxygen"]
    rows = t.intervention_response()
    assert rows["gi_bleed_57m"]["one_unit_of_blood"]["effect"] == pytest.approx(-5.45, abs=0.05)
    assert rows["gi_bleed_57m"]["one_litre_of_crystalloid"]["effect"] == pytest.approx(-2.84, abs=0.05)
    assert rows["gi_bleed_57m"]["oxygen_at_40_percent"]["effect"] == pytest.approx(-0.30, abs=0.05)


def test_c2_los_dos_pacientes_concuerdan_y_eso_indica_mecanismo_comun():
    """Un mecanismo común da el mismo efecto a dos pacientes distintos; un ajuste por caso no."""
    response = t.the_response_is_coherent()
    assert response["the_two_cases_agree_within_bpm"] <= 0.1


def test_d1_tres_de_las_seis_comprobaciones_se_cumplen_y_las_otras_tres_no_se_disfrazan():
    checks = t.the_six_checks()
    assert len(checks) == 6
    assert sum(1 for c in checks.values() if c["met"] is True) == 3
    assert checks["4_the_app_actually_shows_its_result"]["met"] is False, "COMMON_VIEW_READERS está vacío"
    assert checks["5_no_double_update_or_contradiction"]["met"] is False, "el salto de llegada es la contradicción"
    assert checks["6_a_verifiable_retirement_procedure"]["met"] is None, \
        "el procedimiento existe en forma y no está probado: no se declara verificable"
    import observable_view
    assert observable_view.COMMON_VIEW_READERS == frozenset()


def test_d2_transferir_el_pulso_de_GI_no_sustituye_el_motor_de_GI():
    """«No confundas la transferencia de un observable con la sustitución completa del motor de una familia.»"""
    why = t.transferable_today()["why_this_is_not_a_whole_family_substitution"]
    assert "no sustituye el motor de GI" in why
    assert "motor heredado" in why
    nots = t.what_this_does_not_do()
    assert any("no sustituye el motor de ninguna familia" in text for text in nots)
    assert any("no abre concesión" in text for text in nots)


def test_e1_nada_se_transfirio():
    import runtime_pressure_grant as grant
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert set(dict(grant.LIVE_GRANT)["domain"]) == {"sbp", "dbp", "map"}, \
        "la concesión viva sigue sin nombrar el pulso"
