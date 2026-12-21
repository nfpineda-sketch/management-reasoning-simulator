"""W4: la maldistribución regional, comprobada sobre los cursos que el núcleo ya corre.

Lo que protege: que la fracción nutritiva separe de verdad presión, gasto, perfusión periférica y entrega a los
órganos; que responda al tono y al cortocircuito y a nada más; que tenga suelo; y que la privación regional conteste
la pregunta de D5 que la deuda global no contesta.

Lo que NO protege: ninguna ganancia está elegida ni aprobada, y nada de esto cambia la deuda, el lactato, la
consciencia, el relleno capilar ni lo que ve el residente.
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

import test_core_regional_perfusion as rp


# -- A. el término, por sí mismo --------------------------------------------------------------------------------
def test_a1_la_fraccion_es_uno_en_la_llegada_y_solo_baja_con_el_tono_o_el_cortocircuito():
    assert rp.fraction(1.0, gain=0.35) == 1.0
    assert rp.fraction(0.5, gain=0.35) == 1.0, "la vasodilatación no mejora la distribución por esta entrada"
    assert rp.fraction(1.5, gain=0.35) < 1.0 and rp.fraction(2.0, gain=0.35) < rp.fraction(1.5, gain=0.35)
    assert rp.fraction(1.0, gain=0.0) == 1.0, "ganancia 0 es el término apagado"
    assert rp.fraction(1.0, gain=0.35, shunt=0.25) == pytest.approx(0.75)


def test_a2_tiene_suelo_y_falla_cerrado_ante_una_ganancia_o_un_cortocircuito_imposibles():
    assert rp.fraction(1000.0, gain=0.6) == rp.NUTRITIVE_FLOOR
    for bad in (-0.1, True, "0.35", None):
        with pytest.raises(rp.NotPartOfThisStudy):
            rp.fraction(1.2, gain=bad)
    for bad in (-0.01, 1.0, 1.5, True, "0.2"):
        with pytest.raises(rp.NotPartOfThisStudy):
            rp.fraction(1.2, gain=0.35, shunt=bad)


def test_a3_nada_esta_elegido_ni_aprobado():
    said = rp.statement()
    assert said["chosen"] is None and said["clinically_approved"] is False and said["edits_the_core"] is False
    assert set(said["witnesses"]["redistribution"]) == {"LOW", "CENTER_REFERENCE", "HIGH"}
    assert said["witnesses"]["shunt"]["NONE"] == 0.0


# -- B. las cuatro cantidades, separadas por construcción --------------------------------------------------------
@pytest.mark.parametrize("witness", sorted(rp.REDISTRIBUTION_WITNESSES))
def test_b1_el_vasopresor_sube_la_presion_y_baja_la_perfusion_periferica(witness):
    """La separación que el encargo pidió, medida: la presión sube mientras el lecho periférico recibe menos."""
    said = rp.the_four_stay_distinct(gain=rp.REDISTRIBUTION_WITNESSES[witness])
    assert said["pressure_rises"], witness
    assert said["peripheral_perfusion_falls"], witness
    assert said["with_vasopressor"]["nutritive_fraction"] < 1.0


def test_b2_el_nucleo_ya_cobra_la_vasoconstriccion_por_la_poscarga_y_esto_va_encima():
    """Corrección de lo que la sonda suponía: el núcleo **sí** cobra la vasoconstricción en el relleno capilar, por
    la poscarga que baja el gasto. Lo que no tiene es un costo de DISTRIBUCIÓN independiente del gasto."""
    said = rp.the_four_stay_distinct(gain=0.35)
    assert said["the_core_already_has_a_peripheral_cost_through_afterload"] is True
    assert said["the_distribution_cost_is_on_top_of_it"] is True
    assert "el relleno" in rp.what_promoting_it_would_require()["the_capillary_refill_would_have_to_read_it"]


def test_b3_el_termino_no_toca_la_presion_ni_el_gasto():
    """Lo que la fracción NO hace, comprobado sobre dos ganancias distintas del mismo curso."""
    uno = rp.regional("gi_bleed_57m", "midpoint", "vasopressor", gain=0.15, minutes=(0, 120))["minutes"][120]
    otro = rp.regional("gi_bleed_57m", "midpoint", "vasopressor", gain=0.60, minutes=(0, 120))["minutes"][120]
    assert uno["map"] == otro["map"] and uno["output_rel"] == otro["output_rel"]
    assert uno["delivery_rel"] == otro["delivery_rel"], "la entrega GLOBAL tampoco cambia: sólo la regional"
    assert otro["peripheral_perfusion"] < uno["peripheral_perfusion"]
    assert otro["organ_delivery"] < uno["organ_delivery"]


# -- C. la pregunta de D5, y la respuesta que la medición dio --------------------------------------------------
@pytest.mark.parametrize("witness", sorted(rp.REDISTRIBUTION_WITNESSES))
def test_c1_el_termino_regional_NO_cierra_la_inversion_y_eso_es_el_hallazgo(witness):
    """La hipótesis de D5 era que la maldistribución cerraría la inversión. **Medida, es falsa**: el término escala
    la privación y conserva su orden. La prueba fija el resultado real, no el esperado."""
    said = rp.what_the_regional_term_does_to_the_inversion(gain=rp.REDISTRIBUTION_WITNESSES[witness])
    assert said["the_core_debt_is_inverted"] is True, "la observación de D5 sigue en pie: no se tocó el núcleo"
    assert said["the_regional_cost_keeps_the_same_order"] is True, (witness, said["regional_cost"])
    assert said["the_regional_cost_only_scales"] is True
    # y la presión que el mismo tono compra SÍ depende del volumen: esa mitad el modelo ya la hace bien
    assert said["map_gain"]["lower"] < said["map_gain"]["upper"]


@pytest.mark.parametrize("witness", sorted(rp.REDISTRIBUTION_WITNESSES))
def test_c1b_la_causa_esta_aguas_arriba_el_tono_del_vasopresor_no_depende_del_llenado(witness):
    """La observación material de W4, medida: el mismo tono en las tres posiciones de volumen."""
    said = rp.why_the_term_cannot_fix_it(gain=rp.REDISTRIBUTION_WITNESSES[witness])
    assert said["the_tone_is_the_same_everywhere"] is True, said["tone"]
    assert said["so_the_fraction_is_too"] is True, said["nutritive_fraction"]
    assert said["and_the_pressure_it_buys_is_not"] is True, said["map"]
    assert "fixed increment" in said["what_this_means"]
    assert "floor-limited" in said["what_would_change_the_order"]


def test_c2_la_ganancia_cero_deja_la_entrega_global_exactamente_como_esta():
    """El término apagado es la identidad: la fracción vale 1 y las cuatro cantidades colapsan en las dos del núcleo.
    (La privación con ganancia 0 NO es cero: es el déficit de entrega GLOBAL que el núcleo ya integra.)"""
    apagado = rp.regional("gi_bleed_57m", "midpoint", "vasopressor", gain=0.0, minutes=(120,))["minutes"][120]
    assert apagado["nutritive_fraction"] == 1.0
    assert apagado["peripheral_perfusion"] == apagado["output_rel"]
    assert apagado["organ_delivery"] == apagado["delivery_rel"]
    said = rp.what_the_regional_term_does_to_the_inversion(gain=0.0)
    assert said["regional_cost"]["lower"] > 0.0 and said["regional_cost"]["upper"] > 0.0
    con = rp.what_the_regional_term_does_to_the_inversion(gain=rp.REDISTRIBUTION_WITNESSES["HIGH"])
    assert con["regional_cost"]["lower"] > said["regional_cost"]["lower"], "el término sólo puede escalar hacia arriba"


def test_c3_promover_esto_es_una_enmienda_del_nucleo_y_se_dice_cual():
    said = rp.what_promoting_it_would_require()
    assert "enmienda del núcleo común" in said["a_core_amendment"]
    assert "PROVISIONAL" in said["two_parameters_with_a_status"]
    assert "anafilaxia" in said["a_distributive_family_would_test_the_other_input"]
    assert "ningún mecanismo específico de familia" in said["what_is_not_required"]
    assert "FD-P2X-6" in said["still_future_research_debt"]
