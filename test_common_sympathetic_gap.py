"""Arnés de la brecha común de la frecuencia cardíaca (sólo lectura).

Fija lo medido: que el impulso de llegada vale cero en los 29 casos anclables, que los 7 aciertos lo son por la misma
razón, que la brecha de los 22 restantes **es** el incremento declarado, que los seis adaptadores registrados dejan
los lectores UNSET, y que la precedencia febril enciende el canal, mueve la frecuencia y **no** cierra la brecha.
"""

from __future__ import annotations

import pytest

import test_common_sympathetic_gap_analysis as gap


# -- la gobernanza -------------------------------------------------------------------------------------------
def test_la_capa_declara_lo_que_no_hace():
    assert len(gap.THIS_LAYER_DOES_NOT) >= 6
    assert any("hemorragia digestiva" in text for text in gap.THIS_LAYER_DOES_NOT)
    assert gap.gap_problems() == []


def test_los_dos_campos_ya_existen_en_el_nucleo():
    import dataclasses
    import clinical_core.derived as dv
    profile_fields = {field.name for field in dataclasses.fields(dv.CoreProfile)}
    anchor_fields = {field.name for field in dataclasses.fields(dv.Anchors)}
    assert "systemic_stress_to_sympathetic_gain" in profile_fields
    assert "arrival_systemic_stress" in anchor_fields
    for name in gap.THE_OTHER_PAIR:
        assert name in profile_fields | anchor_fields, name


def test_no_hace_falta_ninguna_enmienda_ni_ningun_campo_nuevo():
    found = gap.no_duplicated_physics()
    assert found["new_core_fields_required"] == 0
    assert found["amendments_required"] == 0


# -- el censo ----------------------------------------------------------------------------------------------
def test_el_impulso_de_llegada_vale_cero_en_todos_los_casos_anclables():
    census = gap.arrival_rate_census()
    assert census["the_drive_is_zero_everywhere"] is True
    assert census["cases"] == 29
    assert all(row["arrival_drive"] == 0.0 for row in census["per_case"].values())


def test_los_siete_aciertos_lo_son_por_la_misma_razon():
    census = gap.arrival_rate_census()
    assert len(census["exact_cases"]) == 7
    assert census["exact_because_the_observed_is_the_intrinsic"] is True
    for case in census["exact_cases"]:
        row = census["per_case"][case]
        assert row["observed"] == row["intrinsic"], case
        assert row["declared_increment"] == 0.0, case


def test_la_brecha_de_los_demas_es_exactamente_el_incremento_declarado():
    census = gap.arrival_rate_census()
    assert len(census["missed_cases"]) == 29 - 7
    assert census["the_mismatch_is_the_declared_increment"] is True
    assert census["increment_range"] == (8.0, 52.0)


def test_solo_dos_familias_tienen_todos_sus_casos_exactos():
    census = gap.arrival_rate_census()
    assert census["families_with_every_case_exact"] == ("bradycardia", "opioid")
    assert len(census["families_with_a_missed_case"]) == 10


def test_el_maximo_publicado_de_observables_se_apoya_en_un_paciente_sin_taquicardia():
    """El C4 de 8 del opioide es el máximo del banco; en este observable, su paciente no está taquicárdico."""
    census = gap.arrival_rate_census()
    for case in ("opioid_35m", "opioid_67f"):
        assert census["per_case"][case]["declared_increment"] == 0.0, case


# -- los adaptadores registrados -----------------------------------------------------------------------------
def test_los_seis_adaptadores_registrados_dejan_los_lectores_unset():
    found = gap.registered_adapters_leave_it_unset()
    assert found["adapters"] == 6
    assert found["every_reader_is_unset"] is True
    assert found["every_arrival_is_zero"] is True


# -- la precedencia ------------------------------------------------------------------------------------------
def test_la_precedencia_enciende_el_canal_y_mueve_la_frecuencia():
    found = gap.the_febrile_precedent()
    assert found["the_channel_turns_on"] is True
    assert found["it_moves_the_rate"] is True
    for case, row in found["per_case"].items():
        assert row["predicted_with_the_pair"] > row["predicted_without_the_pair"], case
        assert row["arrival_drive"] > 0.0, case


def test_la_precedencia_no_cierra_la_brecha_y_por_eso_la_magnitud_sigue_sin_identificar():
    found = gap.the_febrile_precedent()
    assert found["it_does_not_close_the_gap"] is True
    low, high = found["share_closed_range"]
    assert 0.0 < low <= high < 0.5, found["share_closed_range"]
    assert "calibrar contra la respuesta" in found["what_it_does_not_prove"]


def test_la_familia_de_la_precedencia_no_esta_registrada():
    """La ruta está demostrada y **no** integrada: el adaptador que la demuestra no está en `ADAPTERS`."""
    import runtime_shadow_families as fam
    assert gap.THE_PRECEDENT["registered"] is False
    assert gap.THE_PRECEDENT["family"] not in fam.ADAPTERS
    assert gap.no_duplicated_physics()["families_that_declare_it_and_are_registered"] == 0


# -- valor y costo como dos dimensiones ------------------------------------------------------------------------
def test_valor_y_costo_van_separados_y_ninguno_es_un_puntaje():
    found = gap.value_and_cost()
    assert set(found) == {"value", "cost", "the_two_are_independent"}
    assert found["value"]["cases_whose_rate_the_channel_addresses"] == 22
    assert found["cost"]["new_core_fields"] == 0
    assert "decisión docente" in found["cost"]["what_cannot_be_paid_with_code"]
    assert "número único" in found["the_two_are_independent"]


def test_el_limite_de_la_cuenta_de_no_duplicar_esta_dicho():
    assert "pregunta clínica" in gap.no_duplicated_physics()["the_limit"]


# -- la huella --------------------------------------------------------------------------------------------
def test_la_huella_es_estable_y_cubre_lo_medido():
    first, second = gap.fingerprint(), gap.fingerprint()
    assert first == second and len(first) == 64
    body = gap.measured()
    assert set(body) >= {"arrival_rate_census", "registered_adapters_leave_it_unset", "the_febrile_precedent",
                         "no_duplicated_physics", "value_and_cost"}
