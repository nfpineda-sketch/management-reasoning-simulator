"""Enmienda 5 · lo que el agregador multifactorial garantiza, medido causa por causa y en combinación.

Lo que protege: las cuatro cosas que el mandato pide evitar —doble contabilización, enmascaramiento, aritmética de
ordinales e irreversibilidad por omisión— y que cada una de las causas mueva la carga por sí sola y junto a otra.

Lo que NO protege: ninguna ganancia está calibrada, la regla inicial es un candidato de comparación y nada de esto
escribe el nivel de consciencia de nadie.
"""
from __future__ import annotations

import dataclasses
import math

import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import test_core_multifactor_consciousness as multi      # noqa: E402
import test_gi_consciousness_candidate as consciousness   # noqa: E402


def neutral():
    """El arribo neutro sintético del núcleo, con la consciencia sistémica declarada."""
    from clinical_core import Anchors
    from clinical_core import derived as dv
    from clinical_core.bands import ARRIVAL
    # Llega con oxígeno suplementario para que retirárselo sea una causa respiratoria medible, y nada más.
    anchors = Anchors(**{**ARRIVAL, "fio2": 1.0, "declared": {}})
    profile = consciousness.with_consciousness(dv.DEFAULT_PROFILE)
    return dv.arrival_state(anchors), anchors, profile


def only(cause, state, anchors):
    """El mismo paciente con UNA sola causa activa, para medir cada mecanismo por separado."""
    aux = state.aux
    if cause == multi.HAEMODYNAMIC:
        # Medido: sobre el arribo neutro, -200 mL deja entrega 0,729 y -400 ya satura la vía en 1,0. Se usa el
        # primero a propósito: una carga saturada no deja ver cómo se reparte ni cómo se combina.
        return dataclasses.replace(state, V=state.V - 200.0)
    if cause == multi.HAEMATOLOGIC:
        return dataclasses.replace(state, hb=state.hb * 0.55)
    if cause == multi.RESPIRATORY:
        return dataclasses.replace(state, fio2=0.21)          # le retiraron el oxígeno con el que llegó
    if cause == multi.METABOLIC:
        return dataclasses.replace(state, glucose=32.0)
    if cause == multi.PHARMACOLOGIC:
        return dataclasses.replace(state, aux=dataclasses.replace(aux, central_availability=0.25))
    if cause == multi.NEUROLOGIC:
        return dataclasses.replace(state, N=0.9)
    raise AssertionError(cause)


# -- A. qué es -----------------------------------------------------------------------------------------------
def test_a1_declara_las_seis_causas_la_via_comun_y_lo_que_evita():
    said = multi.statement()
    assert said["edits_the_core"] is False and said["writes_the_core_level"] is False
    assert said["initial_rule"] == "MAXIMUM", "la regla que la decisión docente adoptó como candidato inicial"
    assert set(said["rules_available"]) == {"MAXIMUM", "BOUNDED_SUM", "OXYGEN_PRIORITY"}
    assert len(said["causes"]) == 6 and said["irreversible"] == ["NEUROLOGIC"]
    assert said["delivery_pathway"] == ["HAEMODYNAMIC", "HAEMATOLOGIC", "RESPIRATORY"]
    assert set(said["avoids"]) == {"double_counting", "masking", "ordinal_arithmetic", "irreversible_by_default"}


# -- B. sin doble contabilización --------------------------------------------------------------------------------
def test_b1_la_via_de_entrega_es_una_carga_repartida_y_no_tres_sumadas():
    """La entrega es un PRODUCTO, así que su déficit se reparte por la suma de los logaritmos: exacto y sin contar
    ningún factor dos veces. Las tres partes suman 1 cuando hay déficit, y la vía aporta UNA carga."""
    state, anchors, profile = neutral()
    herido = dataclasses.replace(state, V=state.V - 200.0, hb=state.hb * 0.7)
    said = multi.burdens(herido, anchors, profile)
    partes = said["attribution"]["share"]
    assert sum(partes.values()) == pytest.approx(1.0)
    assert partes["HAEMODYNAMIC"] > 0.0 and partes["HAEMATOLOGIC"] > 0.0
    via = sum(said["burden"][name] for name in multi.DELIVERY_PATHWAY)
    assert via == pytest.approx(said["delivery_pathway_burden"], abs=1e-6), "el reparto suma la carga, no la duplica"
    carga = multi.reversible_load(said)
    assert carga["delivery_pathway"] == pytest.approx(said["delivery_pathway_burden"], abs=1e-6)


def test_b2_el_reparto_reproduce_la_entrega_que_el_nucleo_calculo():
    """La comprobación aritmética del reparto: el producto de los factores es la entrega del núcleo."""
    state, anchors, profile = neutral()
    herido = dataclasses.replace(state, V=state.V - 200.0, hb=state.hb * 0.8, fio2=0.21)
    said = multi.delivery_attribution(herido, anchors, profile)
    producto = 1.0
    for value in said["factors"].values():
        producto *= value
    assert producto == pytest.approx(said["delivery_rel"], rel=1e-6)
    # y el déficit repartido es exactamente el de los factores por debajo de 1
    esperado = -sum(math.log(max(1e-9, v)) for v in said["factors"].values() if v < 1.0)
    assert sum(said["log_shortfall"].values()) == pytest.approx(esperado, abs=1e-6)  # el módulo redondea a 6


def test_b3_un_factor_por_encima_del_arribo_se_declara_en_vez_de_repartirse_como_culpa():
    """Una transfusión sube la hemoglobina por encima de la de llegada: eso compensa, no es un déficit."""
    state, anchors, profile = neutral()
    transfundido = dataclasses.replace(state, hb=state.hb * 1.25, V=state.V - 200.0)
    said = multi.delivery_attribution(transfundido, anchors, profile)
    assert said["compensating"] == ["HAEMATOLOGIC"]
    assert said["log_shortfall"]["HAEMATOLOGIC"] == 0.0
    assert said["share"]["HAEMODYNAMIC"] == pytest.approx(1.0), "el déficit que queda es del flujo, entero"


# -- C. sin enmascaramiento ---------------------------------------------------------------------------------------
def test_c1_dos_causas_concurrentes_quedan_las_dos_registradas_y_se_dice_cual_mando():
    state, anchors, profile = neutral()
    doble = dataclasses.replace(state, V=state.V - 200.0, glucose=38.0)
    said = multi.burdens(doble, anchors, profile)
    assert multi.METABOLIC in said["active"] and multi.HAEMODYNAMIC in said["active"]
    carga = multi.reversible_load(said)
    assert carga["others"][multi.METABOLIC] > 0.0, "la hipoglucemia no desaparece del registro"
    assert carga["delivery_pathway"] > 0.0, "ni la hipoperfusión"
    assert carga["set_by"] in ("DELIVERY", multi.METABOLIC)
    # y con MAXIMUM la carga es la de la que más empuja, con la otra visible al lado
    assert carga["reversible_load"] == pytest.approx(max(carga["delivery_pathway"],
                                                         carga["others"][multi.METABOLIC]), abs=1e-6)


@pytest.mark.parametrize("cause", [c for c in multi.CAUSES if c != multi.RESPIRATORY])
def test_c2_cada_causa_mueve_la_carga_por_si_sola(cause):
    """Cinco de las seis, una por una: cada mecanismo produce carga sin ayuda de los demás. La respiratoria tiene su
    propia prueba porque lo que se midió de ella es un hallazgo, no una comprobación."""
    state, anchors, profile = neutral()
    said = multi.burdens(only(cause, state, anchors), anchors, profile)
    assert said["burden"][cause] > 0.0, (cause, said["burden"])
    if cause in multi.DELIVERY_PATHWAY:
        assert said["delivery_pathway_burden"] > 0.0
        assert said["attribution"]["share"][cause] == pytest.approx(1.0, abs=0.05), "el déficit es suyo"


def test_c3_la_causa_respiratoria_pura_mueve_la_entrega_y_NO_mueve_la_consciencia():
    """HALLAZGO del 2026-12-21, declarado y no tapado: retirarle el oxígeno a un paciente que llegó con FiO2 1,0 baja
    la saturación de 97 a 73 % y la entrega relativa a **0,756** —y la carga de consciencia sigue en **cero**, porque
    la rampa de fallo de entrega del núcleo no empieza a pesar hasta más abajo.

    El agregador hace su trabajo: atribuye el déficit entero al factor respiratorio. Quien no lo cuenta es la rampa
    del núcleo, y si una SpO2 de 73 % debe alterar la consciencia es una **decisión clínica** sobre dónde empieza esa
    rampa, no un arreglo de esta capa. Se mide y se dice; no se mueve ningún corte para taparlo.
    """
    state, anchors, profile = neutral()
    sin_oxigeno = only(multi.RESPIRATORY, state, anchors)
    said = multi.burdens(sin_oxigeno, anchors, profile)
    assert said["attribution"]["factors"][multi.RESPIRATORY] == pytest.approx(0.7557, abs=0.001)
    assert said["attribution"]["share"][multi.RESPIRATORY] == pytest.approx(1.0), "el déficit es suyo, entero"
    assert said["delivery_pathway_burden"] == 0.0, "y la rampa del núcleo no lo cuenta: ése es el hallazgo"
    assert said["burden"][multi.RESPIRATORY] == 0.0
    # con una caída mayor sí pesa: la rampa existe, sólo empieza más abajo
    peor = dataclasses.replace(sin_oxigeno, hb=sin_oxigeno.hb * 0.6)
    assert multi.burdens(peor, anchors, profile)["delivery_pathway_burden"] > 0.0


# -- D. sin aritmética de ordinales -------------------------------------------------------------------------------
def test_d1_la_categoria_se_deriva_una_vez_al_final_y_no_se_suman_niveles():
    """Si se sumaran las categorías de dos causas se obtendría otra cosa, y esa otra cosa no significa nada. La
    diferencia se mide aquí para que quede dicho con números."""
    from clinical_core import systemic_consciousness as sc
    state, anchors, profile = neutral()
    doble = dataclasses.replace(state, V=state.V - 200.0, glucose=38.0)
    said = multi.burdens(doble, anchors, profile)
    carga = multi.reversible_load(said)
    nivel = multi.level_of(carga["reversible_load"], carga["floor"])
    por_separado = [sc.category_index(carga["delivery_pathway"]), sc.category_index(carga["others"][multi.METABOLIC])]
    assert nivel == sc.category_index(carga["reversible_load"]), "una sola traducción, al final"
    assert nivel <= sum(por_separado), "sumar ordinales exagera, y por eso no se hace"
    assert nivel == max(por_separado), "con MAXIMUM, la categoría es la de la carga que manda"


# -- E. lo reversible se recupera y el piso no ---------------------------------------------------------------------
def test_e1_una_causa_reversible_baja_la_carga_a_cero_y_el_nivel_vuelve():
    state, anchors, profile = neutral()
    hipoglucemico = only(multi.METABOLIC, state, anchors)   # glucosa 32 -> carga 0,760, nivel 2
    caido = multi.reversible_load(multi.burdens(hipoglucemico, anchors, profile))
    assert multi.level_of(caido["reversible_load"], caido["floor"]) >= 2
    corregido = multi.reversible_load(multi.burdens(dataclasses.replace(hipoglucemico, glucose=105.0),
                                                   anchors, profile))
    assert corregido["reversible_load"] == 0.0 and multi.level_of(corregido["reversible_load"],
                                                                  corregido["floor"]) == 0


def test_e2_la_lesion_estructural_es_un_piso_y_no_se_va_corrigiendo_lo_demas():
    state, anchors, profile = neutral()
    lesionado = dataclasses.replace(only(multi.NEUROLOGIC, state, anchors), glucose=105.0)
    said = multi.burdens(lesionado, anchors, profile)
    carga = multi.reversible_load(said)
    assert carga["reversible_load"] == 0.0, "no queda nada reversible"
    assert carga["floor"] > 0.0 and multi.level_of(carga["reversible_load"], carga["floor"]) >= 2
    assert said["burden"][multi.NEUROLOGIC] == carga["floor"]


# -- F. las tres reglas sobre el mismo paciente --------------------------------------------------------------------
def test_f1_las_tres_reglas_siguen_dando_lecturas_distintas_y_la_inicial_es_maximum():
    state, anchors, profile = neutral()
    doble = dataclasses.replace(state, V=state.V - 200.0, glucose=38.0)
    said = multi.burdens(doble, anchors, profile)
    cargas = {rule: multi.reversible_load(said, rule=rule)["reversible_load"]
              for rule in ("OXYGEN_PRIORITY", "MAXIMUM", "BOUNDED_SUM")}
    assert cargas["OXYGEN_PRIORITY"] <= cargas["MAXIMUM"] <= cargas["BOUNDED_SUM"]
    assert len(set(cargas.values())) > 1, "si todas dieran lo mismo, la elección no sería una decisión"
    assert multi.INITIAL_RULE == "MAXIMUM"
    with pytest.raises(multi.NotPartOfThisCandidate):
        multi.reversible_load(said, rule="AVERAGE")
