"""W4 resuelto: cuál de las tres reglas de cortocircuito reordena el costo del vasopresor, y por qué las otras no.

Lo que protege: que la respuesta a la pregunta de W4 quede medida y no argumentada —el tono no depende del llenado,
el desvío que ese tono produce sí—; que las dos reglas que NO funcionan queden registradas con su número, porque una
hipótesis refutada vale tanto como la que sobrevive; y que la pieza no toque nada que ya esté comprometido.

Lo que NO protege: ninguna magnitud está elegida ni aprobada, la regla no está promovida y nada de esto corre en
ninguna pantalla.
"""
from __future__ import annotations

# La condición es el ESTADO REAL del linaje, no una variable de entorno.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import test_core_filling_dependent_shunt as study      # noqa: E402

GAIN = 0.35


# -- A. qué es y qué no toca ------------------------------------------------------------------------------------
def test_a1_no_edita_el_nucleo_ni_cambia_el_tono_ni_el_relleno_capilar():
    said = study.statement()
    assert said["edits_the_core"] is False and said["clinically_approved"] is False and said["chosen"] is None
    assert any("farmacología y no volumen" in text for text in said["what_it_does_not_change"])
    assert any("ADOPTADO" in text for text in said["what_it_does_not_change"])
    assert "no for the TONE" in said["the_question_it_answers"]


def test_a2_las_tres_reglas_fallan_cerrado_ante_lo_que_no_representan():
    for bad in ("MEDIUM", "", None):
        with pytest.raises(study.NotPartOfThisStudy):
            study.shunt_from_filling(0.4, witness=bad)
        with pytest.raises(study.NotPartOfThisStudy):
            study.shunt_from_tone_and_filling(1.2, 0.4, witness=bad)
    for bad in (-0.1, 1.5, float("nan")):
        with pytest.raises(study.NotPartOfThisStudy):
            study.shunt_from_filling(bad)
    with pytest.raises(study.NotPartOfThisStudy):
        study._shunt("OTRA_COSA", 1.2, 0.4, witness="CENTER_REFERENCE")


def test_a3_con_el_lecho_lleno_ninguna_regla_cambia_el_caso_que_w4_ya_midio():
    """La base es el testigo central de W4 y se respeta: este estudio separa el vacío del lleno, no mueve el lleno."""
    assert study.shunt_from_filling(study.FULL_ENOUGH) == study.BASE_SHUNT
    assert study.shunt_from_tone_and_filling(1.2, study.FULL_ENOUGH) == study.BASE_SHUNT
    # y sin vasoconstricción la interacción no añade nada, por vacío que esté el lecho
    assert study.shunt_from_tone_and_filling(1.0, 0.1) == study.BASE_SHUNT
    assert study.shunt_from_filling(0.1) > study.BASE_SHUNT, "la suma sí añade, haya o no vasoconstricción"


# -- B. la medición que responde a W4 -----------------------------------------------------------------------------
def test_b1_la_suma_no_reordena_porque_carga_igual_a_los_dos_cursos():
    """Primera hipótesis, REFUTADA con números: leer el cortocircuito del llenado baja la entrega regional en las tres
    posiciones, pero lo hace tanto en el curso tratado como en el no tratado, así que se cancela en la comparación."""
    said = study.the_two_readings(gain=GAIN, rule=study.SUM)
    assert said["the_absolute_reading_says_the_empty_tank_loses_less"] is True
    assert said["the_relative_reading_reorders"] is False
    # y el dato que lo explica: la pérdida relativa es IDÉNTICA en las tres posiciones
    assert len(set(said["relative_loss"].values())) == 1, said["relative_loss"]


def test_b2_la_lectura_relativa_sola_tampoco_basta_y_dice_algo_del_modelo():
    """Segunda hipótesis, REFUTADA: con cortocircuito constante la pérdida relativa también es la misma en las tres
    posiciones. Eso no es un defecto de la lectura: es que el efecto del vasopresor sobre la entrega es
    **proporcional** y no distingue llenados. Ninguna forma de leerlo puede inventar una diferencia que no existe."""
    said = study.the_two_readings(gain=GAIN, rule=study.CONSTANT)
    assert len(set(said["relative_loss"].values())) == 1
    assert said["the_relative_reading_reorders"] is False


def test_b3_solo_la_interaccion_tono_por_llenado_reordena():
    """LA RESPUESTA A W4. El desvío que la vasoconstricción produce depende del llenado sobre el que actúa: entonces
    el término carga **sólo** al curso que vasoconstriñe, y el vasopresor cuesta más donde menos había."""
    said = study.the_two_readings(gain=GAIN, rule=study.INTERACTION)
    relativa = said["relative_loss"]
    assert said["the_relative_reading_reorders"] is True
    assert relativa["lower"] > relativa["midpoint"] > relativa["upper"], relativa
    assert relativa["lower"] == pytest.approx(26.84, abs=0.01)
    assert relativa["upper"] == pytest.approx(18.92, abs=0.01)
    # lo que al lecho le quedaba, que es lo que hace grave la misma pérdida
    assert said["what_was_left_to_lose"]["lower"] < said["what_was_left_to_lose"]["upper"]


def test_b4_hacen_falta_las_dos_piezas_y_eso_tambien_esta_medido():
    """La interacción sola, leída en absoluto, todavía no ordena: el suelo la limita y el punto medio sale el mayor.
    Hace falta además leer la pérdida contra lo que el lecho tenía. Las dos piezas, no una."""
    said = study.the_two_readings(gain=GAIN, rule=study.INTERACTION)
    absoluta = said["absolute_loss"]
    assert absoluta["midpoint"] > absoluta["lower"] and absoluta["midpoint"] > absoluta["upper"], absoluta
    assert said["relative_loss"]["lower"] > said["relative_loss"]["upper"], "y en relativo sí ordena"


def test_b5_el_termino_de_w4_con_cortocircuito_constante_sigue_sin_reordenar_la_deuda():
    """Que lo que W4 midió no se contradice: con el cortocircuito constante el orden de la deuda del núcleo sigue
    invertido y el término regional sólo lo escala."""
    said = study.does_it_close_the_inversion(gain=GAIN)
    assert said["the_core_debt_is_inverted"] is True
    assert said["the_constant_shunt_keeps_that_order"] is True
    assert said["chosen"] is None
