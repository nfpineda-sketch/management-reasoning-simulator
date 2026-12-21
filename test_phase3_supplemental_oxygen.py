"""W2: el oxígeno suplementario, la distinción entre oxigenación y ventilación, y el límite de la saturación.

Lo que protege: que el oxígeno suplementario se represente y suba la saturación; que **no toque la ventilación**;
que la trampa clásica —una saturación que mejora mientras la PaCO₂ empeora— quede medible; y que el extremo de la
saturación salga de la relación de disociación y no de un recorte.

Lo que no protege: ninguna fracción inspirada está aprobada y no se cambió ninguna constante del núcleo.
"""
from __future__ import annotations

# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada, sin que
# nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier corrida, con o sin el complemento
# de vista previa, y vuelven a saltarse solas en la certificación del sucesor siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import test_core_supplemental_oxygen as ox
import test_opioid_family_candidate as op


def _run(*extra, trajectory: str = "presentation_and_deterioration", horizon: int = 120):
    from clinical_core import opioid_migration as om
    anchors, profile = op.anchors_for("opioid_35m"), op.profile()
    states, _ = om.course(op.contributors(trajectory) + tuple(extra), anchors, profile, horizon)
    return ox.oxygenation_against_ventilation(states, anchors, profile)


# -- A. la corrección del informe anterior -----------------------------------------------------------------------
def test_a1_el_nucleo_siempre_tuvo_el_canal_y_la_sonda_anterior_estaba_mal():
    """La FiO₂ entra como BENEFICIO SOBRE LA DE LLEGADA, así que cambiar las dos a la vez da cero por construcción:
    eso es lo que midió el informe anterior, y por eso concluyó mal."""
    from clinical_core.provenance import SETTINGS
    assert "fio2" in SETTINGS
    from clinical_core.derived import DEFAULT_PROFILE
    assert DEFAULT_PROFILE.spo2_per_fio2 > 0
    assert "the probe's error, not the core's" in ox.statement()["the_correction"]


def test_a2_un_dispositivo_que_no_existe_o_un_minuto_imposible_fallan_cerrado():
    with pytest.raises(ox.NotPartOfThisCandidate):
        ox.contributor("venturi_60")
    with pytest.raises(ox.NotPartOfThisCandidate):
        ox.contributor(from_minute=-1)


# -- B. oxigenación y ventilación son dos cosas --------------------------------------------------------------------
def test_b1_el_oxigeno_sube_la_saturacion():
    aire = _run()
    oxigeno = _run(ox.contributor(from_minute=10))
    assert aire[0] == oxigeno[0], "la llegada es la misma: el oxígeno empieza después"
    assert oxigeno[1]["fio2"] > aire[1]["fio2"]
    assert oxigeno[1]["spo2"] > aire[1]["spo2"] + 30


def test_b2_el_oxigeno_no_toca_la_ventilacion_por_construccion():
    """El contribuidor emite UN cambio de ajuste y nada más: ni mecánica, ni distrés, ni disponibilidad central."""
    made = ox.contributor()
    from clinical_core.integration import Contribution
    said = made.contribute(None, 50, {}, None, None)
    assert said.settings and said.settings[0].setting == "fio2"
    assert said.mechanics == () and said.distress == () and said.availability == ()
    assert said.deltas == () and said.demand == () and said.blood == ()
    assert "nothing else" in ox.statement()["oxygen_writes_only_the_setting"]


def test_b3_la_trampa_clasica_queda_medible():
    """Lo que el informe anterior declaró como hueco y no lo era: con el no-reinhalación la saturación se queda
    casi normal (94 %) mientras la PaCO₂ sube a 125,9 —treinta y dos milímetros MÁS que en aire ambiente— y la
    respiración se enlentece todavía más."""
    aire = _run()[-1]
    oxigeno = _run(ox.contributor(from_minute=10))[-1]
    assert oxigeno["spo2"] > 90 > aire["spo2"]                       # la saturación engaña
    assert oxigeno["paco2"] > aire["paco2"] + 25                     # y la PaCO₂ empeora de verdad
    assert oxigeno["respiratory_rate"] < aire["respiratory_rate"]    # y la ventilación va a peor
    assert oxigeno["ventilation"] < aire["ventilation"]


def test_b4_la_entrega_mejora_aunque_la_ventilacion_empeore():
    """Las dos cosas a la vez, que es lo que hace la trampa peligrosa: el transporte de oxígeno sí mejora."""
    aire = _run()[-1]
    oxigeno = _run(ox.contributor(from_minute=10))[-1]
    assert oxigeno["delivery_rel"] > 1.0 > aire["delivery_rel"]


# -- C. el límite de la saturación ---------------------------------------------------------------------------------
def test_c1_la_saturacion_no_tiene_piso_impuesto():
    said = ox.the_saturation_has_no_imposed_floor()
    assert said["zero_only_at_zero"] is True
    assert said["strictly_increasing"] is True
    assert said["never_exactly_100_for_a_finite_pao2"] is True
    assert "not because" in said["says"]


def test_c2_la_hipoxemia_extrema_llega_a_valores_bajos_de_verdad():
    """Sin oxígeno, la saturación baja a 16 % en dos horas. No se recorta para que parezca normal."""
    aire = _run()
    saturaciones = [row["spo2"] for row in aire]
    assert saturaciones == sorted(saturaciones, reverse=True)
    assert saturaciones[-1] < 20
    assert all(0.0 <= value <= 100.0 for value in saturaciones)


def test_c3_el_oxigeno_no_puede_llevar_la_saturacion_por_encima_de_cien():
    oxigeno = _run(ox.contributor("non_rebreather_15l", from_minute=0))
    assert all(row["spo2"] <= 100.0 for row in oxigeno)


# -- D9: de dónde sale el efecto respiratorio, término a término -------------------------------------------------
def test_d1_el_oxigeno_no_toca_la_disponibilidad_central():
    """El artefacto más grave posible aquí sería que el oxígeno «despertara» al paciente. No ocurre: la depresión
    central del opioide es idéntica bit a bit en los dos brazos, minuto a minuto."""
    a = ox.respiratory_attribution()
    assert a["availability_is_identical"]
    for minute, air in a["air"].items():
        assert air["availability"] == a["oxygen"][minute]["availability"]


def test_d2_todo_el_descenso_de_la_fr_es_el_impulso_acido_metabolico():
    """Con oxígeno no queda NINGÚN término excitatorio: la FR es exactamente disponibilidad x FR intrínseca. El
    descenso de 4,42 a 3,29 /min es el impulso ácido metabólico que deja de producirse, y nada más."""
    a = ox.respiratory_attribution()
    assert a["the_fall_is_the_acid_drive"]
    air, oxygen = a["air"][120], a["oxygen"][120]
    assert air["acid_drive"] > 6.0 and oxygen["acid_drive"] == 0.0
    assert oxygen["respiratory_rate"] == pytest.approx(oxygen["availability"] * oxygen["intrinsic_rr"], abs=1e-9)
    assert air["respiratory_rate"] > oxygen["respiratory_rate"]


def test_d3_la_paco2_sigue_a_la_ventilacion_y_a_nada_mas():
    """La PaCO₂ no es un término aparte que el oxígeno mueva: la del brazo con oxígeno es exactamente la del brazo
    con aire por el cociente de las ventilaciones. Es consecuencia, no parámetro."""
    a = ox.respiratory_attribution()
    assert a["paco2_follows_ventilation"]
    air, oxygen = a["air"][120], a["oxygen"][120]
    assert oxygen["paco2"] == pytest.approx(air["paco2"] * air["ventilation"] / oxygen["ventilation"], abs=1e-6)
    assert oxygen["paco2"] > air["paco2"] and oxygen["spo2"] > air["spo2"]


def test_d4_la_etiologia_clasica_no_es_la_del_modelo_y_el_nucleo_lo_declara():
    """El impulso hipoxémico vale 0 en los dos brazos: el modelo NO reproduce el retiro del estímulo hipóxico. Y la
    razón no es un olvido: el núcleo rechaza por nombre el lazo que haría falta."""
    a = ox.respiratory_attribution()
    assert a["hypoxaemic_drive_is_zero_in_both"]
    gate = ox.the_hypoxic_drive_is_structurally_unavailable()
    assert gate["declared_in_the_family"] is False and gate["the_core_refuses_it_here"] is True
    assert gate["gate"] == "HYPOXEMIC_FEEDBACK_LOOP_DEFERRED" and gate["gate"] in gate["refusal"]


def test_d5_la_magnitud_descansa_en_parametros_provisionales():
    """La dirección coincide con la literatura, pero la magnitud no está aprobada: la ganancia de oxigenación es la
    ADOPTADA del motor heredado y toda la cadena del ácido es PROVISIONAL. Eso es lo que se puede afirmar."""
    from clinical_core import derived as dv
    assert dv.PARAMETERS["spo2_per_fio2"][0] == dv.ADOPTED
    for name in ("deficit_to_acid_gain", "acid_to_drive_gain", "acid_clearance_tau_min", "rr_drive_saturation",
                 "hypoxaemic_drive_mapping", "hypoxaemic_to_drive_gain"):
        assert dv.PARAMETERS[name][0] == dv.PROVISIONAL, name
