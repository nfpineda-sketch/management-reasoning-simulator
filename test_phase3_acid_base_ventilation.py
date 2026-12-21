"""D2 y D3: la ventilación bajo la vía ácido-base, y el alcance que D3 cierra.

Lo que protege: que la ventilación responda a un mecanismo con dinámica propia y no a una concentración de lactato;
que la trayectoria tratada vaya en la dirección correcta; que el techo metabólico quede evaluado DESPUÉS de
integrar el mecanismo; y que el intercambio gaseoso siga fuera, como D3 decidió.

Lo que no protege: nada está aprobado ni validado clínicamente. El candidato es el que el propio núcleo validó.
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

import test_gi_acid_base_candidate as acid
import test_gi_acid_base_ventilation as d2


# -- A. el candidato y el alcance -------------------------------------------------------------------------------
def test_a1_el_candidato_se_lee_del_nucleo_y_no_se_escribe_aqui():
    from clinical_core import acid_base as ab
    gain, i57, i72, burden, tau = ab.VALIDATION_CANDIDATE
    said = acid.candidate()
    assert (said["acid_to_drive_gain"], said["acid_clearance_tau_min"]) == (gain, tau)
    assert said["deficit_to_acid_gain"] == pytest.approx(burden / tau)
    assert said["intrinsic_respiratory_rate"] == {"gi_bleed_57m": i57, "gi_bleed_72f": i72}
    # Y está dentro del conjunto compatible que el núcleo publica, no fuera de él.
    assert [gain, i57, i72] in [list(row) for row in ab.arrival_compatibility()["compatible"]]


def test_a2_d3_deja_fuera_el_intercambio_gaseoso_y_el_modulo_lo_nombra():
    assert set(acid.OUT_OF_SCOPE) == {"respiratory_mechanics", "respiratory_quotient",
                                      "distress_to_respiratory_drive_gain"}
    _, profile = d2.setup("gi_bleed_57m", "ACID_BASE")
    assert profile.respiratory_mechanics is False
    assert profile.respiratory_quotient is None
    assert profile.distress_to_respiratory_drive_gain is None


def test_a3_la_gasometria_es_la_escrita_del_caso_y_no_una_sonda():
    for case, hco3, paco2 in (("gi_bleed_57m", 17.3, 31.0), ("gi_bleed_72f", 19.8, 33.0)):
        gas = acid.authored_gas(case)
        assert (gas["arrival_bicarbonate"], gas["arrival_paco2"]) == (hco3, paco2)
        assert "clinical_cases.py" in gas["source"]


def test_a4_lo_que_no_se_enciende_falla_cerrado():
    import dataclasses
    import test_gi_integral_regeneration as regen
    ya = acid.with_acid_base(regen.profile())
    with pytest.raises(acid.NotPartOfThisCandidate):          # no se redefine una vía ya encendida
        acid.with_acid_base(ya)
    with pytest.raises(acid.NotPartOfThisCandidate):          # ni un caso que el candidato no cubre
        acid.authored_gas("acs_61m")
    with pytest.raises(d2.NotPartOfThisStudy):
        d2.setup("gi_bleed_57m", "MECHANICS")


# -- B. la ventilación responde a un mecanismo -------------------------------------------------------------------
def test_b1_la_llegada_derivada_cae_dentro_de_la_tolerancia_de_la_escrita():
    """26,37 contra 26 escrita, y 23,13 contra 24: derivadas del mecanismo, no ajustadas a la cifra."""
    for case, escrita in (("gi_bleed_57m", 26.0), ("gi_bleed_72f", 24.0)):
        derivada = d2.comparison(case)["pathways"]["ACID_BASE"]["arrival_rr"]
        assert abs(derivada - escrita) <= 3.0, (case, derivada)


def test_b2_el_tratado_ahora_SE_ASIENTA_y_antes_subia():
    """El defecto en un número y su reparación en otro: con la vía del lactato el paciente transfundido respira
    9,75 /min MÁS a las dos horas; con el mecanismo se asienta 5,81 /min por debajo de su llegada."""
    via = d2.comparison("gi_bleed_57m")["pathways"]
    assert via["LACTATE"]["treated_rr_change_from_arrival"] == pytest.approx(9.75, abs=0.05)
    assert via["ACID_BASE"]["treated_rr_change_from_arrival"] == pytest.approx(-5.81, abs=0.05)
    # Y en los dos pacientes el signo cambia: sube con el lactato, baja con el mecanismo.
    for case in d2.CASES:
        rutas = d2.comparison(case)["pathways"]
        assert rutas["LACTATE"]["treated_rr_change_from_arrival"] > 0
        assert rutas["ACID_BASE"]["treated_rr_change_from_arrival"] < 0


def test_b3_la_carga_acida_tiene_dinamica_propia_y_el_bicarbonato_se_recupera():
    filas = d2.series("gi_bleed_57m", "ACID_BASE", "transfusion")
    cargas = [row["acid_burden"] for row in filas]
    bicarbonatos = [row["bicarbonate"] for row in filas]
    assert cargas == sorted(cargas, reverse=True) and cargas[0] > 2 * cargas[-1]
    assert bicarbonatos == sorted(bicarbonatos) and bicarbonatos[-1] > bicarbonatos[0] + 3
    # La PaCO2 sube al asentarse la ventilación: la compensación respiratoria se deshace, que es lo correcto.
    assert filas[-1]["paco2"] > filas[0]["paco2"] + 5


def test_b4_la_frecuencia_ya_no_sigue_al_lactato():
    """En el curso sin tratar el lactato se duplica y la FR se queda donde está: esa es la diferencia."""
    filas = d2.series("gi_bleed_57m", "ACID_BASE", "untreated")
    assert filas[-1]["lactate"] > 2 * filas[0]["lactate"]
    assert abs(filas[-1]["respiratory_rate"] - filas[0]["respiratory_rate"]) < 1.0


# -- C. el techo metabólico, evaluado DESPUÉS de integrar el mecanismo --------------------------------------------
def test_c1_el_techo_viejo_deja_de_mover_la_frecuencia_cuando_el_mecanismo_entra():
    """La pregunta que el encargo pidió evaluar después, y la respuesta es exacta: con la vía del lactato el techo
    metabólico mueve la FR 13,84 /min; con el mecanismo encendido la mueve 0,00. Está retirado DE HECHO."""
    for case in d2.CASES:
        barrido = d2.ceiling_after_the_mechanism(case)["swept"]
        assert barrido["LACTATE"]["still_a_lever"] is True
        viejo = barrido["ACID_BASE_with_the_old_ceiling"]
        assert viejo["spread_rr"] == 0.0 and viejo["still_a_lever"] is False


def test_c2_el_techo_nuevo_tampoco_merece_calibracion():
    """La decisión concreta a la que conduce la sensibilidad: la saturación del impulso mueve la FR menos de 1 /min
    sobre un recorrido de 4,5 veces, así que no hay nada que calibrar ahí tampoco."""
    for case in d2.CASES:
        nuevo = d2.ceiling_after_the_mechanism(case)["swept"]["ACID_BASE"]
        assert nuevo["ceiling"] == "rr_drive_saturation"
        assert nuevo["spread_rr"] < 1.0, nuevo


# -- D. lo que la vía respiratoria no mueve ------------------------------------------------------------------------
def test_d1_la_hemodinamica_es_identica_en_las_dos_vias():
    """Sin la mecánica respiratoria la ventilación no retroalimenta nada, y se comprueba en vez de suponerse."""
    for case in d2.CASES:
        said = d2.untouched(case)
        assert said["identical"] is True, said["says"]
