"""Línea 2: la segunda familia clínica sobre el mismo núcleo, y lo que su migración reveló.

Lo que protege: que la familia corra de extremo a extremo —presentación, deterioro, intervención apropiada,
insuficiente, tardía y dañina por omisión—; que **no haya un segundo motor**; que la hemorragia digestiva y las
demás familias no cambien; y que los huecos que esta migración encontró queden **declarados y medidos**.

Lo que no protege: nada está aprobado ni validado clínicamente, y las tasas son `SYNTHETIC_ONLY` de la propia
migración P2U-1.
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

import test_opioid_family_candidate as op


# -- A. la familia corre, y no hay un segundo motor ------------------------------------------------------------
def test_a1_la_fisica_es_la_del_nucleo_y_lo_especifico_son_dos_escritores():
    assert op.SECOND_ENGINE is False
    assert len(op.DISEASE_SPECIFIC) == 2
    assert all("availability" in item for item in op.DISEASE_SPECIFIC)
    assert len(op.SHARED_WITH_THE_HAEMORRHAGE) >= 6
    texto = " ".join(op.SHARED_WITH_THE_HAEMORRHAGE)
    assert "integrator" in texto and "debt" in texto and "consciousness" in texto


def test_a2_necesita_la_cadena_que_D3_dejo_fuera_de_la_hemorragia():
    """La prueba de que la cadena del núcleo es general: esta familia enciende justo lo que D3 cerró para GI."""
    profile = op.profile()
    assert profile.respiratory_mechanics is True
    assert profile.respiratory_quotient is not None
    assert profile.acid_to_drive_gain is not None
    assert profile.amendment_2 is not None                 # la misma consciencia que D4 encendió
    assert len(op.NEEDS_WHAT_THE_HAEMORRHAGE_DOES_NOT) == 2


def test_a3_un_caso_o_una_trayectoria_ajena_falla_cerrado():
    with pytest.raises(op.NotPartOfThisFamily):
        op.anchors_for("gi_bleed_57m")
    with pytest.raises(op.NotPartOfThisFamily):
        op.contributors("flumazenil")


# -- B. las trayectorias que el encargo pidió -------------------------------------------------------------------
def test_b1_la_presentacion_y_el_deterioro_sin_tratamiento():
    said = op.trajectory("opioid_35m", "presentation_and_deterioration")
    primera, ultima = said["series"][0], said["series"][-1]
    assert primera["respiratory_rate"] == pytest.approx(6.0, abs=0.1)     # llega con 6 respiraciones
    assert ultima["respiratory_rate"] < primera["respiratory_rate"]       # y respira menos
    assert ultima["paco2"] > primera["paco2"] + 20                        # con la PaCO2 subiendo
    assert ultima["spo2"] < 30                                            # y la saturación cayendo
    assert ultima["consciousness_level"] > primera["consciousness_level"]  # y el nivel empeorando
    assert said["outcome"] == "DETERIORATED"


def test_b2_la_intervencion_apropiada_recupera_y_la_recuperacion_es_fisiologica():
    said = op.trajectory("opioid_35m", "naloxone_appropriate")
    primera, ultima = said["series"][0], said["series"][-1]
    assert said["outcome"] == "RECOVERED"
    assert ultima["respiratory_rate"] > 14 and ultima["spo2"] > 95 and ultima["paco2"] < 35
    # Y viene del escritor, no de un valor fijado: la disponibilidad central sube de 0,375 a casi 1.
    assert primera["central_availability"] < 0.4 < 0.9 < ultima["central_availability"]
    assert ultima["debt"] == 0.0


def test_b3_la_insuficiente_recupera_menos_que_la_apropiada():
    poca = op.trajectory("opioid_35m", "naloxone_insufficient")["series"][-1]
    bien = op.trajectory("opioid_35m", "naloxone_appropriate")["series"][-1]
    assert poca["respiratory_rate"] < bien["respiratory_rate"]
    assert poca["paco2"] > bien["paco2"]


def test_b4_la_danina_por_omision_es_la_resedacion():
    """El punto de enseñanza central: la naloxona revierte, deja de actuar y la depresión vuelve, peor."""
    said = op.trajectory("opioid_35m", "naloxone_then_recurrence")
    assert said["category"] == "HARMFUL_BY_OMISSION" and said["outcome"] == "DETERIORATED"
    picos = [row["spo2"] for row in said["series"]]
    assert max(picos) > 90, "la naloxona sí llegó a revertirla"
    assert picos[-1] < 10, "y al dejar de actuar vuelve a caer"
    assert said["series"][-1]["consciousness_level"] == 3


def test_b5_las_diez_variables_y_las_tres_respiratorias_estan_en_cada_minuto():
    said = op.trajectory("opioid_67f", "naloxone_appropriate")
    for row in said["series"]:
        for name in op.VARIABLES + op.RESPIRATORY:
            assert name in row and row[name] is not None


# -- C. no altera a las demás familias ---------------------------------------------------------------------------
def test_c1_la_hemorragia_digestiva_no_cambia():
    said = op.the_haemorrhage_is_untouched()
    assert said["identical"] is True, said["says"]


def test_c2_ningun_adaptador_registrado_declara_las_piezas_de_desarrollo():
    said = op.the_other_families_are_untouched()
    assert said["none_declares_the_development_pieces"] is True
    assert op.READ_BY_ANY_REGISTERED_ADAPTER is False


# -- D. lo que esta migración reveló del NÚCLEO COMÚN ---------------------------------------------------------------
def test_d1_la_consciencia_comun_empeora_pero_no_se_recupera():
    """El hallazgo más importante de migrar una segunda familia, y es del núcleo, no del opioide: un paciente cuya
    ventilación y saturación se restauran del todo sigue en el nivel con el que llegó. La hemorragia digestiva no
    podía mostrarlo porque nunca empieza obnubilada."""
    said = op.what_the_migration_revealed()["consciousness_does_not_recover"]
    assert said["arrival_level"] == 2 and said["level_after_full_reversal"] == 2
    assert said["saturation_after_full_reversal"] > 95
    assert said["holds"] is True and "that is wrong" in said["says"]


def test_d2_la_tardanza_no_cuesta_nada_todavia():
    said = op.what_the_migration_revealed()["late_costs_nothing"]
    assert said["same_endpoint"] is True
    assert "not represented" in said["says"]


def test_d3_la_saturacion_no_tiene_piso_y_se_declara():
    said = op.what_the_migration_revealed()["saturation_has_no_floor"]
    assert said["reaches_zero"] is True and "boundary of the link" in said["says"]


def test_d4_el_oxigeno_suplementario_no_tiene_representacion_y_se_declara():
    said = op.what_is_not_representable()
    assert said["oxygen_changes_the_saturation"] is False
    assert said["saturation"]["room air"] == said["saturation"]["40 % oxygen"]
    assert "declared gap" in said["says"]
