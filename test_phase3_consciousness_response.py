"""D4: la consciencia común, encendida, bajo deterioro, reanimación y soporte vasopresor.

Lo que protege: que el mecanismo se mueva ante el deterioro, que la reanimación lo preserve, que bajo vasopresor
solo la consciencia empeore mientras la presión mejora, que declararlo no mueva la hemodinámica, y que la guarda
del adaptador siga rechazando la combinación por el camino registrado.

Lo que no protege: ninguna autoridad de consciencia, ninguna semántica terminal y ninguna aprobación clínica.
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

import test_gi_consciousness_candidate as cons
import test_gi_consciousness_response as d4


# -- A. lo que se enciende, y lo que sigue cerrado --------------------------------------------------------------
def test_a1_el_testigo_es_el_ya_ratificado_y_no_se_elige_otro():
    from clinical_core import systemic_consciousness as sc
    assert cons.WITNESS == "CENTER_REFERENCE"
    assert cons.witness_profile() is sc.WITNESSES[cons.WITNESS]


def test_a2_la_guarda_del_adaptador_sigue_rechazando_la_combinacion():
    """La combinación se abre en el PERFIL y sólo aquí: por el camino del adaptador registrado sigue fallando, y
    se comprueba intentándolo."""
    said = cons.the_adapter_guard_still_refuses()
    assert said["refused"] is True
    assert "has not been reviewed" in said["reason"]


def test_a3_la_ganancia_de_tono_se_lee_de_la_instantanea_ratificada():
    import runtime_tone_snapshot as snapshot
    assert cons.tone_gain() == float(dict(snapshot.BINDING)["tone_gain"]) == 0.6
    # Y la limitación que esta combinación abre se nombra tal como la instantánea la declara.
    assert "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED" in cons.OPENS
    assert "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED" in snapshot.LIMITATIONS


def test_a4_lo_que_no_se_concede_queda_dicho():
    said = cons.statement()
    texto = " ".join(said["still_not_granted"])
    assert "no consciousness authority" in texto and "does not end an encounter" in texto
    assert said["read_by_any_registered_adapter"] is False and said["clinically_approved"] is False


def test_a5_no_se_redefine_lo_ya_declarado_y_un_caso_ajeno_falla_cerrado():
    base = d4.profile(consciousness=False, tone=False, acid_base=False)
    with pytest.raises(cons.NotPartOfThisCandidate):
        cons.with_consciousness(cons.with_consciousness(base))
    with pytest.raises(cons.NotPartOfThisCandidate):
        cons.with_tone(cons.with_tone(base))
    with pytest.raises(d4.NotPartOfThisStudy):
        d4.series("gi_bleed_57m", "source_control")


# -- B. las tres condiciones ------------------------------------------------------------------------------------
def test_b1_el_deterioro_mueve_la_consciencia_y_antes_no_la_movia_nada():
    """El defecto: 0 en las 112 filas de la regeneración. Ahora el varón que no recibe nada llega obnubilado."""
    said = d4.reading("gi_bleed_57m", "untreated")
    assert said["arrival_level"] == 0 and said["level_at_120"] == 1 and said["moved"] is True


def test_b2_la_reanimacion_la_preserva():
    for condition in ("transfusion", "combined"):
        said = d4.reading("gi_bleed_57m", condition)
        assert said["worst_level"] == 0, (condition, said["rows"])


def test_b3_bajo_vasopresor_solo_la_presion_mejora_y_la_consciencia_empeora():
    """El resultado más fuerte de D4, y es la enseñanza clínica correcta: respecto de no hacer nada el vasopresor
    solo gana 4,0 mmHg de presión y pierde un nivel de consciencia."""
    said = d4.the_vasopressor_paradox("gi_bleed_57m")
    assert said["holds"] is True
    assert said["map_gain_against_untreated"] == pytest.approx(4.0, abs=0.2)
    assert said["consciousness_cost_against_untreated"] == 1
    assert said["vasopressor_level_at_120"] == 2 > said["untreated_level_at_120"] == 1


def test_b4_la_paciente_de_72_anos_no_se_mueve_en_ninguna_condicion_y_queda_declarado():
    """Limitación residual medida, no defecto del mecanismo: su deuda de llegada declarada es la mitad y su curso
    de 120 minutos nunca llega a la gravedad que el mecanismo necesita."""
    for condition in d4.CONDITIONS:
        assert d4.reading("gi_bleed_72f", condition)["worst_level"] == 0
    assert d4.the_vasopressor_paradox("gi_bleed_72f")["holds"] is False


# -- C. lo que la consciencia no mueve ----------------------------------------------------------------------------
def test_c1_declarar_la_consciencia_no_mueve_la_hemodinamica():
    for case in d4.CASES:
        assert d4.the_pressure_is_untouched(case)["identical"] is True


def test_c2_el_nivel_de_consciencia_nunca_termina_el_encuentro():
    """Sin semántica terminal: la trayectoria llega al horizonte completo aunque el nivel empeore."""
    filas = d4.series("gi_bleed_57m", "vasopressor")
    assert filas[-1]["minute"] == d4.MINUTES[-1] == 120
    assert filas[-1]["consciousness_level"] == 2
