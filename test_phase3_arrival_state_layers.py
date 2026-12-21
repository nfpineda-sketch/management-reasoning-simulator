"""D0: las siete capas del estado de llegada, y la robustez del candidato elegido."""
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

import runtime_arrival_state as st
import test_gi_arrival_snapshot_compare as compare


def _anchors(case_id):
    return compare.anchors_for(case_id, declared=True)


# -- A. las siete capas, con campos reales del núcleo ----------------------------------------------------------------
def test_a1_son_las_siete_capas_que_la_decision_nombro_y_en_su_orden():
    assert list(st.LAYERS) == ["1_basal_physiological_state", "2_blood_loss_and_volume_deficit",
                                "3_oxygen_delivery_and_demand", "4_accumulated_debt",
                                "5_lactate_production_and_clearance",
                                "6_compensatory_mechanisms_already_active",
                                "7_individual_patient_characteristics"]
    for row in st.LAYERS.values():
        assert row["means"] and row["fields"]


def test_a2_cada_campo_existe_de_verdad_en_las_anclas_del_nucleo():
    """Si un campo dejara de existir, esto falla al leerlo: la capa no puede nombrar algo que el núcleo no tiene."""
    anchors = _anchors("gi_bleed_57m")
    for row in st.LAYERS.values():
        for name in row["fields"]:
            getattr(anchors, name)


def test_a3_el_estado_de_cada_campo_distingue_declarado_de_neutro_de_no_declarado():
    r = st.layered(_anchors("gi_bleed_57m"))
    capa = r["layers"]["4_accumulated_debt"]["fields"]["arrival_oxygen_debt"]
    assert capa["value"] == 120.0 and capa["status"].startswith("DECLARED")
    neutro = r["layers"]["7_individual_patient_characteristics"]["fields"]["beta_blockade"]
    assert neutro["status"] == "AT_ITS_NEUTRAL_VALUE"
    sin_declarar = r["layers"]["1_basal_physiological_state"]["fields"]["intrinsic_respiratory_rate"]
    assert sin_declarar["status"].startswith("NOT_DECLARED")


# -- B. lo que el núcleo tiene y el caso no declara --------------------------------------------------------------------
@pytest.mark.parametrize("case", compare.CASES)
def test_b1_son_cinco_y_entre_ellos_estan_el_impulso_basal_y_el_par_acido_base(case):
    faltan = st.layered(_anchors(case))["not_declared"]
    assert faltan == ["arrival_bicarbonate", "arrival_paco2", "intrinsic_respiratory_rate",
                      "preload_fraction", "reference_preload_fraction"]


def test_b2_el_deficit_de_volumen_no_esta_declarado_en_absoluto():
    """La capa 2 de D0 —pérdida sanguínea y déficit de volumen— está representada SÓLO por la hemoglobina: la
    fracción de precarga, que es el déficit de volumen propiamente dicho, no se declara."""
    campos = st.layered(_anchors("gi_bleed_57m"))["layers"]["2_blood_loss_and_volume_deficit"]["fields"]
    assert campos["hb"]["value"] == 6.7 and campos["hb"]["status"] == "FROM_THE_AUTHORED_CASE"
    assert campos["preload_fraction"]["value"] is None


def test_b3_cada_campo_sin_declarar_dice_que_representaria():
    significados = st.what_the_core_could_represent_and_this_case_does_not(_anchors("gi_bleed_57m"))
    assert "BASAL ventilatory drive" in significados["intrinsic_respiratory_rate"]
    assert "buffering" in significados["arrival_bicarbonate"]
    assert "volume deficit" in significados["preload_fraction"]


# -- C. la robustez del candidato elegido -------------------------------------------------------------------------------
def test_c1_el_candidato_es_robusto_en_la_deuda_el_exceso_y_la_frecuencia_intrinseca():
    r = compare.robustness("gi_bleed_57m")
    deuda = {f["how"]: f["change"] for f in r["varied"]["arrival_oxygen_debt"]}
    assert all(abs(deuda[h]["hr"]) <= 3.0 for h in deuda)
    exceso = {f["how"]: f["change"] for f in r["varied"]["arrival_lactate_excess"]}
    assert all(exceso[h]["hr"] == 0.0 for h in exceso), "el exceso de lactato no determina la frecuencia"
    intrinseca = {f["how"]: f["change"] for f in r["varied"]["intrinsic_sinus_rate"]}
    assert intrinseca["-10"]["hr"] == -10.0 and intrinseca["+10"]["hr"] == 10.0
    assert intrinseca["-10"]["lactate"] == 0.0


def test_c2_y_es_fragil_hacia_el_extremo_bajo_de_la_razon_de_entrega():
    """El hallazgo de robustez: el punto elegido está sobre un borde empinado y asimétrico. Moverse al extremo BAJO
    de la propia banda de entrega salta 21 /min y 3,3 mmol/L; moverse al alto, 3 /min."""
    for case, salto in (("gi_bleed_57m", 20.0), ("gi_bleed_72f", 15.0)):
        filas = {f["how"]: f["change"] for f in compare.robustness(case)["varied"]["arrival_delivery_ratio"]}
        assert filas["lower"]["hr"] >= salto
        assert abs(filas["upper"]["hr"]) <= 3.5
        assert filas["lower"]["hr"] > 4 * abs(filas["upper"]["hr"]), "asimétrico, no un error de signo"


def test_c3_el_relleno_capilar_no_se_mueve_con_ninguna_perturbacion_de_la_llegada():
    for case in compare.CASES:
        r = compare.robustness(case)
        assert r["largest_absolute_change"]["crt_s"] == 0.0
