"""Las cinco capas y las ocho formas. Punto 6 del mandato del 2026-12-29.

Ninguna prueba aquí declara una oportunidad, aprueba un marco ni juzga a nadie.
"""

from __future__ import annotations

import pytest

import test_educational_opportunity_layers_analysis as L


def test_a1_las_cinco_capas_estan_separadas_y_ninguna_se_deduce_de_la_anterior():
    assert L.layer_problems() == []
    names = [name for name, _, _ in L.LAYERS]
    assert names == ["1_physiological_capability", "2_educational_opportunity", "3_recorded_evidence",
                     "4_reasoning_interpretation", "5_faculty_assessment"]
    layers = {name: (question, how) for name, question, how in L.LAYERS}
    assert "no se deduce de la capacidad" in layers["2_educational_opportunity"][1]
    assert "nunca se infiere" in layers["3_recorded_evidence"][1]
    assert "nunca un juicio ni un puntaje" in layers["4_reasoning_interpretation"][1]
    assert "La IA nunca asigna" in layers["5_faculty_assessment"][1]


def test_b1_cinco_de_las_ocho_formas_no_necesitan_un_observable_en_movimiento():
    """**La corrección del punto 6.** El criterio de ayer pedía algo que la mayoría de las formas no necesita."""
    assert len(L.FORMS) == 8
    assert len(L.forms_that_a_moving_observable_does_not_require()) == 5


def test_b2_y_en_tres_un_observable_que_se_mueve_CONTRADICE_la_oportunidad():
    """No es una cuestión de grado: para estas tres el criterio de ayer apuntaba al revés.

    Reconocer estabilidad se ejercita cuando el paciente no se deteriora; prevenir el deterioro se demuestra en que
    no ocurre; interpretar la ausencia de respuesta necesita que la intervención no cambie nada.
    """
    contradicted = L.forms_that_a_moving_observable_would_contradict()
    assert contradicted == ("interpreting_absence_of_response", "preventing_deterioration", "recognising_stability")
    assert "DESTRUYE" in L.FORMS["recognising_stability"]["a_moving_observable"]
    assert L.FORMS["preventing_deterioration"]["needs_from_the_patient"] == "que el deterioro **no** ocurra"


def test_b3_cada_forma_dice_donde_vive_su_evidencia():
    """Porque si no, la segunda capa no se puede distinguir de la tercera."""
    for name, row in L.FORMS.items():
        assert row["evidence_lives_in"].strip(), name
    assert "test_reasoning_adaptation" in L.FORMS["adapting_to_new_information"]["evidence_lives_in"], \
        "la adaptación ya tiene su medición y no se rehace"
    assert "la ausencia de orden" in L.FORMS["deciding_not_to_intervene"]["evidence_lives_in"]


def test_c1_el_cero_de_asma_y_opioide_tiene_las_tres_causas_separadas():
    """«Determina si corresponden a una limitación fisiológica, una limitación del diseño del caso o una
    definición demasiado restrictiva de oportunidad educativa.»"""
    rows = L.why_asthma_and_opioid_scored_zero()
    assert set(rows) == {"asthma", "opioid"}
    for family, row in rows.items():
        assert row["the_dominant_cause"] == "AN_OVER_RESTRICTIVE_DEFINITION_OF_OPPORTUNITY", family
        assert row["a_case_design_limit"] is False, family
    assert rows["asthma"]["a_physiological_limit"] is True, "y además su escritor no llega a ningún observable"
    assert "TD-600" in rows["asthma"]["note"]
    assert rows["opioid"]["a_physiological_limit"] is False
    assert "frecuencia respiratoria" in rows["opioid"]["note"]


def test_c2_las_dos_cosas_pueden_ser_ciertas_a_la_vez_y_no_se_sustituyen():
    """En el asma hay un límite fisiológico real **y** un criterio demasiado estrecho. Decir sólo uno engañaría."""
    row = L.why_asthma_and_opioid_scored_zero()["asthma"]
    assert row["a_physiological_limit"] is True
    assert row["an_over_restrictive_definition_of_opportunity"] is True
    assert "no se sustituyen" in row["note"]


def test_d1_no_se_fuerza_ninguna_puntuacion():
    """«No fuerces una puntuación mayor. Mejora la validez de la representación.»"""
    nots = L.what_this_does_not_do()
    assert any("no sube ninguna puntuación" in text for text in nots)
    assert any("no declara ninguna oportunidad" in text for text in nots)
    assert any("la fisiología no la excluye" in text for text in nots)
    for row in L.opportunity_without_a_moving_observable().values():
        assert row["still_a_faculty_decision"] == "que el caso la ofrezca de verdad"


def test_d2_el_puente_de_observables_queda_acotado_no_borrado():
    """Sigue siendo correcto para las formas que sí dependen de que algo se mueva; no se tira, se acota."""
    import test_curricular_physiology_matrix_analysis as bridge
    assert bridge.coverage_by_family()["per_family"]["asthma"] == 0, "la medición de ayer sigue donde estaba"
    nots = L.what_this_does_not_do()
    assert any("lo acota a las tres formas" in text for text in nots)
