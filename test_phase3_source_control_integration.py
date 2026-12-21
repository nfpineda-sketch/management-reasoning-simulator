"""D6 y D7: el control de la fuente integrado, y la regla logística heredada que decide si llega a ocurrir.

Lo que protege: que la hemostasia modifique la pérdida sanguínea por el canal por el que puede moverla, que el
paciente se recupere cuando las demás condiciones lo permiten, y que quede medida la dependencia de la regla
heredada —incluida la circularidad que deja a una paciente sin control definitivo para siempre—.

Lo que no protege: no se cambió `family_engine`, que es la autoridad viva, y sus umbrales son parámetros clínicos
que este mandato no autoriza a cambiar. D7 conserva su limitación declarada.
"""
from __future__ import annotations

# Esta familia de pruebas sólo tiene sentido con el núcleo activo aceptado por la compuerta de linaje: mientras
# un sucesor está en certificación el núcleo activo es un CANDIDATE, la compuerta lo rechaza —y hace bien— y
# nada de esto puede correr. Se SALTAN en vez de fallar, para no ensuciar una certificación de nivel 3 con un
# fallo que no es un defecto sino el estado declarado de la enmienda.
#
# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada: 219
# pruebas que no corrían sin que nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier
# corrida, con o sin el complemento de vista previa, y vuelven a saltarse solas en la certificación siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import pytest

import test_gi_source_control_integration as d6


# -- A. la hemostasia modifica la pérdida sanguínea ------------------------------------------------------------
def test_a1_la_hemostasia_corta_la_perdida_de_volumen_por_un_factor_de_diez():
    """«Modifica la pérdida sanguínea», medido: con hemostasia al minuto 60 el paciente pierde 30 mL en las dos
    horas siguientes y sin ella 300. Es exactamente la fracción residual que la familia declara (0,10)."""
    import family_engine
    residual = family_engine.GI_BLEED["bleeding_after_hemostasis"]
    for case in d6.CASES:
        said = d6.recovery(case, 60)
        assert said["volume_loss_after_haemostasis"] == pytest.approx(
            said["volume_loss_without_haemostasis"] * residual, rel=0.02)


def test_a2_cuanto_antes_la_hemostasia_mas_presion_a_las_tres_horas():
    """La magnitud y no sólo la dirección: 22,2 mmHg ganados con hemostasia al minuto 30, 18,2 al 60 y 14,0 al 90."""
    ganancias = [d6.recovery("gi_bleed_57m", minute)["map_gain_against_no_haemostasis"] for minute in (30, 60, 90)]
    assert ganancias == sorted(ganancias, reverse=True)
    assert ganancias[0] == pytest.approx(22.2, abs=0.2) and ganancias[-1] == pytest.approx(14.0, abs=0.2)


def test_a3_el_paciente_se_recupera_cuando_las_demas_condiciones_lo_permiten():
    """«Recuperación fisiológica»: la deuda termina por debajo de la de llegada, el lactato deja de subir y la
    consciencia se preserva, en los dos pacientes y en los tres minutos de hemostasia."""
    for case in d6.CASES:
        for minute in (30, 60, 90):
            said = d6.recovery(case, minute)
            assert said["debt_below_arrival"] is True
            assert said["lactate_falling"] is True
            assert said["consciousness_preserved"] is True


def test_a4_el_canal_de_la_hemoglobina_no_se_mueve_y_eso_es_D7():
    """D7 se conserva declarada y no bloquea el resto: a 2,5 mL/min la pérdida apenas mueve la hemoglobina, así que
    la hemostasia no puede mostrarse por ese canal. No es un fallo de la hemostasia."""
    said = d6.recovery("gi_bleed_57m", 60)
    assert said["hb_loss_after_haemostasis"] == said["hb_loss_without_haemostasis"] == 0.0
    assert "D7's declared limitation" in d6.findings()["which_channel_moves"]


# -- B. la dependencia de la regla logística heredada ------------------------------------------------------------
def test_b1_la_regla_se_lee_del_motor_y_no_se_escribe_aqui():
    import family_engine
    assert d6.legacy_rule() == {name: family_engine.GI_BLEED[name] for name in d6.LEGACY_RULE_FIELDS}
    assert d6.legacy_rule()["endoscopy_min_hemoglobin"] == 7.0


def test_b2_en_el_varon_la_endoscopia_ocurre_y_en_la_mujer_nunca():
    assert d6.the_dependence("gi_bleed_57m")["happened"] is True
    assert d6.the_dependence("gi_bleed_57m")["endoscopy_at"] == 60
    assert d6.the_dependence("gi_bleed_72f")["happened"] is False


def test_b3_la_mujer_falla_por_cuatro_centesimas_y_la_regla_se_traba_a_si_misma():
    """El hallazgo material de D6: su presión cumple de sobra (126 contra 90) y su hemoglobina queda 0,04 g/dL por
    debajo del umbral justo cuando la sangre termina de pasar. Como el sangrado sigue, cada reintento la encuentra
    peor, y no puede volver a cumplir nunca."""
    said = d6.the_dependence("gi_bleed_72f")
    assert said["haemoglobin_margin_at_the_first_check"] == pytest.approx(-0.04, abs=0.005)
    assert said["first_check"]["sbp_ok"] is True and said["first_check"]["hb_ok"] is False
    assert said["circular_when_it_fails"] is True
    # Y los reintentos siguientes la encuentran con menos hemoglobina, no con más.
    hemoglobinas = [check["hemoglobin"] for check in d6.legacy_attempt("gi_bleed_72f")["checks"]]
    assert hemoglobinas == sorted(hemoglobinas, reverse=True)


def test_b4_quien_decide_es_el_motor_heredado_y_no_el_nucleo_comun():
    for case in d6.CASES:
        assert "legacy engine's own" in d6.the_dependence(case)["decided_by"]


def test_b5_no_se_modifico_la_autoridad_viva():
    assert "NOT modified" in d6.findings()["what_was_not_changed"]


def test_b6_lo_que_el_estudio_no_corre_falla_cerrado():
    with pytest.raises(d6.NotPartOfThisStudy):
        d6.series("gi_bleed_57m", 45)
    with pytest.raises(d6.NotPartOfThisStudy):
        d6.series("acs_61m", 60)
