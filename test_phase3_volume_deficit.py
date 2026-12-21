"""D0 y D5: el déficit de volumen declarado, el criterio que eligió el candidato y lo que quedó resuelto.

Lo que protege: que declarar el déficit **no cambie la presentación de llegada**; que el candidato elegido sea el
único que cumple los cinco criterios de aceptación en los dos pacientes; y que el cristaloide deje de ser inerte y
el costo del vasopresor dependa del estado del paciente y no de una relación universal.

Lo que no protege: ningún valor está aprobado ni validado clínicamente. Las posiciones son las de la banda
candidata que la propia familia publica.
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

import runtime_arrival_snapshot as snapshot
import test_gi_volume_deficit as d0


# -- A. el registro sucesor -----------------------------------------------------------------------------------
def test_a1_v2_es_un_sucesor_y_no_una_correccion_de_v1():
    assert snapshot.SNAPSHOT_ID_V2 != snapshot.SNAPSHOT_ID
    assert snapshot.SUPERSEDES == snapshot.SNAPSHOT_ID
    # V1 sigue legible y entera: los cuatro valores de severidad y la reserva no se tocaron.
    for case in snapshot.CASES:
        assert set(snapshot.severity_of(case)) == set(snapshot.SEVERITY_FIELDS)
        assert snapshot.vector_of(case, snapshot.SNAPSHOT_ID) == snapshot.severity_of(case)


def test_a2_v2_agrega_exactamente_los_dos_campos_que_faltaban():
    for case in snapshot.CASES:
        assert set(snapshot.volume_of(case)) == {"preload_fraction", "reference_preload_fraction"}
        assert snapshot.vector_of(case) == {**snapshot.severity_of(case), **snapshot.volume_of(case)}


def test_a3_una_version_o_un_caso_que_no_existe_falla_cerrado():
    with pytest.raises(snapshot.NotInTheSnapshot):
        snapshot.vector_of("gi_bleed_57m", "GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V9")
    with pytest.raises(snapshot.NotInTheSnapshot):
        snapshot.volume_of("acs_61m")


# -- B. la presentación original se preserva -------------------------------------------------------------------
def test_b1_declarar_el_deficit_no_cambia_la_llegada_en_ninguna_posicion():
    """La condición que el encargo puso primero: preservar las presentaciones originales de los casos."""
    for case in d0.CASES:
        base = d0.reading(case, None, "untreated")["arrival"]
        for position in ("lower", "midpoint", "upper"):
            assert d0.reading(case, position, "untreated")["arrival"] == base, (case, position)


# -- C. el criterio que eligió el candidato ---------------------------------------------------------------------
def test_c1_el_punto_medio_es_el_unico_que_cumple_los_cinco_criterios_en_los_dos_pacientes():
    cumplen = {position for position in d0.POSITIONS
               if all(d0.criteria_for(case, position)["all_met"] for case in d0.CASES)}
    assert cumplen == {"midpoint"}, cumplen


def test_c2_cada_posicion_rechazada_dice_por_que_con_su_numero():
    # V1, sin declarar: el cristaloide inerte.
    for case in d0.CASES:
        criterios = d0.criteria_for(case, None)["criteria"]
        assert criterios["crystalloid_is_not_inert"]["met"] is False
        assert criterios["crystalloid_is_not_inert"]["measured"]["debt_against_untreated"] == pytest.approx(-0.8)
    # El punto bajo: presión hipertensa con la fuente sin controlar, en los dos.
    for case in d0.CASES:
        criterios = d0.criteria_for(case, "lower")["criteria"]
        assert criterios["treated_is_not_hypertensive"]["met"] is False
        assert criterios["treated_is_not_hypertensive"]["measured"]["combined_map"] > 110
    # El punto alto: pasa en el varón y falla en la mujer, cuyo litro de salino sigue casi inerte.
    assert d0.criteria_for("gi_bleed_57m", "upper")["all_met"] is True
    alto = d0.criteria_for("gi_bleed_72f", "upper")["criteria"]
    assert alto["crystalloid_is_not_inert"]["met"] is False
    assert alto["crystalloid_is_not_inert"]["measured"]["debt_against_untreated"] == pytest.approx(-2.93, abs=0.05)
    assert "72-year-old woman" in snapshot.V2_REJECTED["upper"]


# -- D. lo que quedó resuelto ------------------------------------------------------------------------------------
def test_d1_el_cristaloide_deja_de_ser_inerte_y_por_cuanto():
    """El defecto medido: −0,8 de 165 puntos de deuda. Con el déficit declarado, −13,6 en el varón y −7,9 en la
    mujer: diecisiete y diez veces más."""
    for case, esperado in (("gi_bleed_57m", -13.6), ("gi_bleed_72f", -7.91)):
        antes = d0.criteria_for(case, None)["criteria"]["crystalloid_is_not_inert"]["measured"]
        ahora = d0.criteria_for(case, "midpoint")["criteria"]["crystalloid_is_not_inert"]["measured"]
        assert antes["debt_against_untreated"] == pytest.approx(-0.8)
        assert ahora["debt_against_untreated"] == pytest.approx(esperado, abs=0.05)


def test_d2_el_curso_sin_tratar_ahora_se_deteriora_de_verdad():
    """Antes la presión caía 4,9 mmHg en dos horas de hemorragia no controlada. Ahora cae 21,5 en el varón."""
    antes = d0.criteria_for("gi_bleed_57m", None)["criteria"]["untreated_deteriorates"]["measured"]
    ahora = d0.criteria_for("gi_bleed_57m", "midpoint")["criteria"]["untreated_deteriorates"]["measured"]
    assert antes["map"] == pytest.approx(-4.9, abs=0.05) and ahora["map"] == pytest.approx(-21.5, abs=0.05)
    assert ahora["crt_s"] > antes["crt_s"]


def test_d3_el_costo_del_vasopresor_depende_del_estado_y_no_es_una_relacion_universal():
    """D5 pidió no imponer relaciones universales. Añadir el vasopresor a la reanimación cuesta 12,09 puntos de
    deuda sin declarar el déficit, 1,23 en el punto medio y 0,05 en el punto bajo: el costo cae a medida que queda
    más volumen por reclutar, y la ganancia de presión sube."""
    costos = {str(position): d0.vasopressor_cost("gi_bleed_57m", position) for position in d0.POSITIONS}
    assert costos["None"]["debt_cost_of_adding_the_vasopressor"] == pytest.approx(12.09, abs=0.05)
    assert costos["midpoint"]["debt_cost_of_adding_the_vasopressor"] == pytest.approx(1.23, abs=0.05)
    assert costos["lower"]["debt_cost_of_adding_the_vasopressor"] < costos["upper"]["debt_cost_of_adding_the_vasopressor"]
    assert costos["lower"]["map_gain_of_adding_the_vasopressor"] > costos["upper"]["map_gain_of_adding_the_vasopressor"]


def test_d4_el_vasopresor_solo_sigue_siendo_peor_que_no_hacer_nada_en_toda_posicion():
    """Lo que no cambió, y está bien que no cambie: el vasopresor sin volumen ni transporte sigue empeorando la
    deuda y el relleno capilar respecto de no hacer nada, en las cuatro posiciones y en los dos pacientes."""
    for case in d0.CASES:
        for position in d0.POSITIONS:
            costo = d0.vasopressor_cost(case, position)
            assert costo["debt_cost_of_the_vasopressor_alone"] > 10
            assert costo["crt_cost_of_the_vasopressor_alone"] > 0


def test_d5_el_deficit_se_puede_decir_en_mililitros_y_antes_no():
    """Para eso sirve la referencia euvolémica, que no entra en la dinámica: sin ella el déficit existe y no se
    puede expresar."""
    for case in d0.CASES:
        assert d0.millilitres_of_deficit(case, None) is None
        mililitros = d0.millilitres_of_deficit(case, "midpoint")
        assert 400 < mililitros < 800
    assert (d0.millilitres_of_deficit("gi_bleed_57m", "midpoint")
            > d0.millilitres_of_deficit("gi_bleed_72f", "midpoint")), "el varón llega con más déficit que la mujer"


def test_d6_lo_que_el_estudio_no_reclama():
    said = d0.findings()
    assert said["snapshot"] == snapshot.SNAPSHOT_ID_V2 and said["supersedes"] == snapshot.SNAPSHOT_ID
    assert "no approved parameter" in said["not_claimed"] and "no authority" in said["not_claimed"]
