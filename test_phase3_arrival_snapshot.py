"""La instantánea de llegada elegida para desarrollo: qué declara, qué cambia y qué no arregla.

Fija lo MEDIDO, no lo deseado. Si una de estas cifras se mueve, se movió la física o el vector, y el informe de la
comparación deja de describir el repositorio.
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
import test_gi_arrival_snapshot_compare as compare


# -- A. lo que la instantánea declara, y lo que no se atribuye --------------------------------------------------
def test_a1_declara_un_vector_por_caso_y_nada_mas():
    assert snapshot.CASES == ("gi_bleed_57m", "gi_bleed_72f")
    assert sorted(snapshot.CHOSEN) == sorted(snapshot.CASES)
    for case in snapshot.CASES:
        assert sorted(snapshot.severity_of(case)) == sorted(snapshot.SEVERITY_FIELDS)
    with pytest.raises(snapshot.NotInTheSnapshot):
        snapshot.severity_of("acs_70f_left_main")
    with pytest.raises(snapshot.NotInTheSnapshot):
        snapshot.reserve_of("gi_bleed_57m ")


def test_a2_no_es_calibracion_ni_autoridad_y_nada_registrado_la_lee():
    assert snapshot.CLINICALLY_APPROVED is False and snapshot.READ_BY_ANY_REGISTERED_ADAPTER is False
    assert snapshot.STATUS == "CHOSEN_FOR_DEVELOPMENT_EXPERIMENTS"
    dicho = " ".join(snapshot.NOT_CLAIMED)
    for frase in ("no clinical calibration", "no authority", "NOT regenerated"):
        assert frase in dicho


def test_a3_el_vector_es_del_punto_medio_de_cada_banda_libre():
    """La regla declarada: la menor diferencia con la frecuencia de llegada escrita y, después, el punto medio."""
    for case in snapshot.CASES:
        valores = snapshot.severity_of(case)
        assert valores["arrival_lactate_excess"] == "midpoint" and valores["arrival_delivery_ratio"] == "midpoint"
        assert valores["intrinsic_sinus_rate"] == 100.0
    assert snapshot.severity_of("gi_bleed_57m")["arrival_oxygen_debt"] == 120.0
    assert snapshot.severity_of("gi_bleed_72f")["arrival_oxygen_debt"] == 60.0


def test_a4_la_reserva_individual_es_la_del_techo_por_edad_y_se_declara_como_decision_de_modelado():
    for case, edad, reserva in (("gi_bleed_57m", 57, 63.0), ("gi_bleed_72f", 72, 48.0)):
        datos = snapshot.CHOSEN[case]
        assert datos["age_years"] == edad and snapshot.reserve_of(case) == reserva
        assert datos["sinus_rate_ceiling_implied_bpm"] == 220.0 - edad
        assert datos["sinus_rate_ceiling_implied_bpm"] - datos["intrinsic_sinus_rate"] == reserva
    assert snapshot.FAMILY_RESERVE_TODAY_BPM == 75.0 > snapshot.reserve_of("gi_bleed_57m")
    assert "modelling decision" in snapshot.PROVENANCE["reserve"]


# -- B. lo que cambia, medido ------------------------------------------------------------------------------------
@pytest.mark.parametrize("case", snapshot.CASES)
def test_b1_las_cuatro_variables_se_mueven_bajo_la_instantanea(case):
    r = compare.comparison(case)
    assert r["moves_under_the_snapshot"] == ["crt_s", "hr", "lactate", "respiratory_rate"]
    tratado = r["courses"]["volume_and_blood"]
    # bajo la llegada certificada, en el curso TRATADO, tres de las cuatro no se movian en absoluto
    assert [name for name in compare.VARIABLES if not tratado["certified"][name]["moves"]] == [
        "hr", "respiratory_rate", "lactate"]
    assert all(tratado["declared"][name]["moves"] for name in compare.VARIABLES)


def test_b2_la_frecuencia_baja_tratada_y_sube_sin_tratar():
    hombre = compare.comparison("gi_bleed_57m")
    assert hombre["courses"]["volume_and_blood"]["declared"]["hr"]["last"] == 108.46
    assert hombre["courses"]["untreated"]["declared"]["hr"]["last"] == 134.10
    assert hombre["separation_at_120_min"]["hr"] == 25.64
    mujer = compare.comparison("gi_bleed_72f")
    assert mujer["courses"]["volume_and_blood"]["declared"]["hr"]["last"] == 101.95
    assert mujer["courses"]["untreated"]["declared"]["hr"]["last"] == 123.47
    assert mujer["separation_at_120_min"]["hr"] == 21.52


def test_b3_el_lactato_declarado_queda_dentro_de_la_cota_publicada_a_la_llegada():
    for case in snapshot.CASES:
        llegada = compare.series(case, "untreated", declared=True)[0]["lactate"]
        assert 3.0 <= llegada <= 10.0, (case, llegada)


def test_b4_la_frecuencia_respiratoria_se_dispara_y_es_el_hallazgo_abierto():
    """Lo que la instantánea NO arregla: con el lactato real, el término metabólico lleva la FR a 33–40, muy por
    encima de los 17 que muestra la sala. Es la pregunta que D2 dejó abierta, ahora con número."""
    for case, tratada in (("gi_bleed_57m", 36.47), ("gi_bleed_72f", 33.38)):
        assert compare.comparison(case)["courses"]["volume_and_blood"]["declared"]["respiratory_rate"]["last"] == tratada


def test_b5_el_relleno_capilar_no_cambia_con_la_instantanea():
    """Depende del gasto, no de la deuda: la instantánea no lo toca, y eso es coherente con su mecanismo."""
    for case in snapshot.CASES:
        bloque = compare.comparison(case)["courses"]["volume_and_blood"]
        assert bloque["certified"]["crt_s"]["last"] == bloque["declared"]["crt_s"]["last"]


# -- C. la reserva, aislada ----------------------------------------------------------------------------------------
@pytest.mark.parametrize("case,esperado", [("gi_bleed_57m", -1.08), ("gi_bleed_72f", -1.24)])
def test_c1_la_reserva_elegida_apenas_mueve_la_frecuencia_a_las_dos_horas(case, esperado):
    """El hallazgo material de D1: a estas severidades, la reserva individual no produce una diferencia clínicamente
    apreciable entre un paciente de 57 y uno de 72 años. El incremento simpático vale reserva * tanh(impulso /
    reserva), y mientras el impulso quede muy por debajo de la reserva la tangente es casi lineal."""
    assert compare.reserve_effect(case)["difference_bpm"] == esperado


def test_c2_la_reserva_muerde_por_debajo_de_cuarenta_y_ahi_rompe_la_llegada():
    """Dónde empieza a importar, medido: y el precio es que la lectura de llegada tambien baja."""
    barrido = {f["reserve_bpm"]: f for f in compare.reserve_sweep("gi_bleed_57m")}
    assert barrido[75.0]["untreated_hr_at_120"] == 135.18 and barrido[40.0]["untreated_hr_at_120"] == 129.67
    assert barrido[20.0]["untreated_hr_at_120"] == 119.14 and barrido[10.0]["untreated_hr_at_120"] == 109.99
    # y la llegada se aleja de la escrita: a 20 ya son mas de 5 /min de diferencia
    assert abs(barrido[30.0]["arrival_hr"] - 124.0) <= 5.0
    assert abs(barrido[20.0]["arrival_hr"] - 124.0) > 5.0


def test_c3_la_comparacion_dice_que_no_regenero_las_veinte_pantallas():
    f = compare.findings()
    assert "twenty review screens" in f["not_regenerated"]
    assert f["regenerated"].startswith("the two canonical courses")
