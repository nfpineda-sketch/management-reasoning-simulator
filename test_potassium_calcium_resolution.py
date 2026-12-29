"""Las dos formulaciones del potasio, resueltas por fundamento y sin ninguna magnitud elegida."""

from __future__ import annotations

import pytest

import phase6_mechanisms.bradycardia as ramp
import phase6_mechanisms.membrane_excitability as membrane
import test_potassium_calcium_resolution_analysis as res


def test_a1_el_analisis_cuadra_con_el_arbol():
    assert res.resolution_problems() == []


def test_a2_el_repositorio_sigue_sin_elegir():
    """El veredicto es sobre el mecanismo; la elección de magnitud sigue siendo decisión clínica."""
    declared = res.the_two_formulations()
    assert declared["chosen"] is None
    assert declared["this_layer_does_not_choose"] is True


# == el fundamento dimensional: el calcio sólo cabe en una de las dos ==============================================
def test_b1_solo_la_membrana_tiene_una_cantidad_en_milivoltios():
    assert res.has_a_millivolt_quantity(res.MEMBRANE) is True
    assert res.has_a_millivolt_quantity(res.RAMP) is False


def test_b2_el_calcio_solo_tiene_donde_actuar_en_la_membrana():
    """La razón es física y no de gusto: el calcio no cambia el potasio sérico, actúa sobre la membrana."""
    assert res.where_calcium_can_act(res.MEMBRANE) is not None
    assert res.where_calcium_can_act(res.RAMP) is None
    assert res.dimensional_verdict()["can_hold_calcium"] == [res.MEMBRANE]


def test_b3_la_rampa_no_sabe_nada_del_calcio_y_la_membrana_si():
    """Medido sobre la fuente de cada una, no supuesto."""
    assert res.calcium_is_mentioned_in(res.RAMP) is False
    assert res.calcium_is_mentioned_in(res.MEMBRANE) is True


# == el fundamento fisiológico =====================================================================================
def test_c1_la_membrana_nombra_las_dos_cantidades_que_la_literatura_nombra():
    verdict = res.physiological_verdict()
    assert verdict["describes_the_mechanism"] == res.MEMBRANE
    assert verdict["rows"][res.MEMBRANE]["count"] == 2      # reposo y umbral
    assert verdict["rows"][res.RAMP]["count"] == 0


def test_c2_el_potasio_mueve_el_reposo_y_el_calcio_mueve_el_umbral_por_separado():
    """El corazón del veredicto, medido: son dos cantidades con dos dueños distintos.

    El potasio desplaza el potencial de REPOSO y no toca el umbral. El calcio desplaza el UMBRAL y no toca el
    potasio ni el reposo. Por eso la membrana tiene dónde poner el calcio y la rampa no: en la rampa sólo existe
    la concentración, y el calcio no la cambia.
    """
    # el potasio sólo mueve el reposo
    reposo_normal = membrane.resting_potential_mv(4.0)
    reposo_alto = membrane.resting_potential_mv(6.5)
    assert reposo_normal == pytest.approx(membrane.REFERENCE_RESTING_MV, abs=1e-9)
    assert reposo_alto > reposo_normal, "un potasio alto despolariza: el reposo se hace menos negativo"

    # el umbral NO depende del potasio: su parámetro es el efecto del calcio
    sin_calcio = membrane.threshold_potential_mv(0.0)
    con_calcio = membrane.threshold_potential_mv(1.0)
    assert sin_calcio == pytest.approx(membrane.REFERENCE_THRESHOLD_MV, abs=1e-9)
    assert con_calcio > sin_calcio, "el calcio aleja el umbral, restaurando la distancia"
    assert con_calcio - sin_calcio == pytest.approx(
        membrane.THRESHOLD_SHIFT_MV[membrane.DEFAULT_WITNESS], abs=1e-9)

    # y la lectura compuesta nombra a cada dueño, que es el argumento dimensional hecho dato
    reading = membrane.excitability_gap(6.5)
    assert reading["resting_moved_by"] == "potassium"
    assert reading["threshold_moved_by"] == "calcium"
    assert reading["resting_mv"] == pytest.approx(reposo_alto, abs=1e-9)
    assert reading["threshold_mv"] - reading["resting_mv"] == pytest.approx(reading["gap_mv"], abs=1e-9)
    assert reading["gap_mv"] < membrane.REFERENCE_GAP_MV, "con el potasio alto la distancia al umbral se acorta"


def test_c3_el_calcio_recupera_distancia_sin_cambiar_el_potasio():
    """La consecuencia clínica del argumento: dar calcio recupera excitabilidad con el potasio igual de alto."""
    k = 6.5
    sin_calcio = membrane.excitability_gap(k)
    con_calcio = membrane.excitability_gap(k, calcium_effect=1.0)
    assert con_calcio["potassium_mmol_l"] == sin_calcio["potassium_mmol_l"] == k, "el potasio no cambió"
    assert con_calcio["resting_mv"] == pytest.approx(sin_calcio["resting_mv"], abs=1e-9), "ni el reposo"
    assert con_calcio["gap_mv"] > sin_calcio["gap_mv"], "y aun así la distancia al umbral se recuperó"


# == el fundamento bibliográfico: ninguna gana limpio ==============================================================
def test_d1_el_umbral_compartido_de_5_5_si_esta_respaldado():
    agreement = res.threshold_agreement()
    assert agreement["shared_threshold_mmol_l"] == 5.5
    assert agreement["agrees"] is True


def test_d2_el_testigo_central_del_calcio_excede_lo_que_la_fuente_reporta():
    """Hallazgo bibliográfico: la fuente dice 20 a 30 minutos; CENTER son 35 y HIGH 60.

    No se cambia ninguno de los tres —elegir es decisión clínica—; se mide y se nombra.
    """
    duration = res.calcium_duration_against_the_literature()
    assert duration["within"] == ["LOW"]
    assert duration["outside"] == ["CENTER_REFERENCE", "HIGH"]
    assert duration["reported_range_min"] == (20.0, 30.0)


def test_d3_ninguna_formulacion_gana_el_fundamento_bibliografico():
    assert res.the_resolution()["bibliographic"]["winner"] is None


def test_d4_cada_cita_tiene_una_fuente_verificable_y_dice_de_que_clase_es():
    for key, entry in res.LITERATURE.items():
        assert entry["source"].startswith("https://"), key
        assert entry["kind"] in ("PUBLISHED_STATEMENT",), key
        assert entry["says"].strip(), key


# == la incertidumbre del potasio no declarado =====================================================================
def test_e1_un_potasio_desconocido_no_es_un_potasio_normal():
    """El mandato lo pide expresamente. Tres estados, no dos: desconocido, declarado y candidato."""
    uncertainty = res.uncertainty_is_preserved()
    assert uncertainty["count"] == 3
    assert uncertainty["unknown_is_its_own_state"] is True
    assert uncertainty["unknown_is_not_declared"] is True
    assert uncertainty["candidate_is_not_declared"] is True


def test_e2_el_analisis_no_lee_el_potasio_de_ningun_caso_del_banco():
    """La incertidumbre se conserva como estado; no se rellena con el valor de un caso."""
    import inspect

    source = inspect.getsource(res)
    assert "clinical_cases" not in source
    assert "potassium_mmol_l" not in source


# == lo que queda sin resolver, dicho y contado ====================================================================
def test_f1_lo_que_sigue_sin_resolverse_esta_enumerado_y_no_es_vacio():
    unresolved = res.the_resolution()["still_unresolved"]
    assert len(unresolved) >= 5
    assert any("NINGUNO elegido" in item for item in unresolved)
    assert any("UNSET" in item for item in unresolved)


def test_f2_la_regla_de_conduccion_sigue_sin_declarar():
    """Resolver cuál formulación describe el mecanismo no enciende nada."""
    from clinical_core.derived import CoreProfile

    assert CoreProfile().conduction_block_rule is None


def test_f3_ningun_testigo_quedo_elegido_por_este_analisis():
    """Los tres testigos de cada magnitud siguen los tres, con sus valores intactos."""
    assert sorted(membrane.CALCIUM_DURATION_MIN) == ["CENTER_REFERENCE", "HIGH", "LOW"]
    assert sorted(membrane.THRESHOLD_SHIFT_MV) == ["CENTER_REFERENCE", "HIGH", "LOW"]
    assert sorted(membrane.RESTING_SHIFT_MV_PER_MMOL) == ["CENTER_REFERENCE", "HIGH", "LOW"]
    assert membrane.PROVISIONAL.startswith("PROVISIONAL")


def test_f4_el_analisis_declara_lo_que_no_hace():
    assert len(res.what_this_analysis_does_not_do()) >= 6


def test_g1_las_dos_formulaciones_siguen_discrepando_donde_el_repositorio_dice():
    """La discrepancia del extremo alto es real y se mide, no se da por buena desde el texto."""
    high = 9.0
    from_the_ramp = ramp.potassium_signals(high)
    from_the_membrane = membrane.conduction_impairment_from_membrane(high)
    assert isinstance(from_the_membrane, (int, float))
    assert 0.0 <= float(from_the_membrane) < 1.0, "ningún testigo de la membrana llega a bloqueo completo a 9,0"
    assert from_the_ramp, "la rampa sí emite algo a 9,0"
