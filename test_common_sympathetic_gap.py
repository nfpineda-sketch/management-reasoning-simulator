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


# -- el tamaño de lo que habría que declarar ------------------------------------------------------------------
def test_todos_los_casos_son_alcanzables_y_el_techo_lo_explica():
    """Lo contrario del candidato del asma: aquí ningún objetivo queda prohibido."""
    found = gap.the_size_of_what_must_be_declared()
    assert found["every_case_is_reachable"] is True
    assert found["unreachable"] == ()
    assert found["cases"] == 22
    for case, row in found["per_case"].items():
        assert row["ceiling_hr"] > row["observed"], case


def test_el_producto_necesario_se_dispersa_por_un_factor_de_ocho():
    found = gap.the_size_of_what_must_be_declared()
    low, high = found["product_range"]
    assert 0.0 < low < high
    assert 8.0 < found["spread_factor"] < 9.0
    assert "por paciente" in found["what_the_spread_means"]


def test_casi_ningun_caso_cabe_en_la_envolvente_de_sonda_del_nucleo():
    """La magnitud queda fuera de lo que sugieren las constantes del propio núcleo: hueco declarado, no elección."""
    found = gap.the_size_of_what_must_be_declared()
    assert found["inside_the_core_probe_envelope"] == 1
    assert found["core_probe_envelope"] == 0.5


def test_la_envolvente_se_lee_del_nucleo_y_no_se_escribe_a_mano():
    from clinical_core import respiratory_distress as probes
    expected = max(probes.SYMPATHETIC_GAIN, probes.OTHER_GAINS[1]) * max(probes.DISTRESS_GRID)
    assert gap.the_size_of_what_must_be_declared()["core_probe_envelope"] == round(expected, 6)


# -- el orden -------------------------------------------------------------------------------------------------
def test_ninguna_cantidad_ya_declarada_ordena_como_el_estimulo_necesario():
    found = gap.nothing_already_declared_orders_it()
    assert found["none_reaches_full_agreement"] is True
    assert found["best"] == "lactate"
    assert abs(found["best_agreement"]) < 0.6


def test_cinco_candidatas_son_constantes_y_por_eso_no_ordenan_nada():
    found = gap.nothing_already_declared_orders_it()
    assert len(found["quantities_constant_across_the_cases"]) == 5
    assert "arrival_oxygen_debt" in found["quantities_constant_across_the_cases"]
    for name in found["quantities_constant_across_the_cases"]:
        assert found["per_quantity"][name]["comparable_pairs"] == 0, name
        assert found["per_quantity"][name]["agreement"] is None, name


def test_el_acuerdo_de_orden_es_aritmetica_declarada_y_se_comprueba():
    """El estadístico se comprueba contra dos casos construidos, no contra una biblioteca."""
    assert gap._kendall([1.0, 2.0, 3.0], [10.0, 20.0, 30.0]) == (1.0, 3)
    assert gap._kendall([1.0, 2.0, 3.0], [30.0, 20.0, 10.0]) == (-1.0, 3)
    assert gap._kendall([1.0, 2.0, 3.0], [5.0, 5.0, 5.0]) == (None, 0)


def test_la_medicion_del_orden_declara_que_no_autoriza_derivar():
    found = gap.nothing_already_declared_orders_it()
    assert "calibrar contra la respuesta del banco" in found["what_it_would_not_license"]
    assert "el orden no fija la escala" in found["the_caveat"]


# -- LA GUARDA: la intrínseca y el impulso son una sola decisión ------------------------------------------------
def test_el_impulso_de_llegada_depende_del_perfil_y_el_censo_dice_su_alcance():
    """Corrige el alcance: «el impulso vale 0 en los 29» es cierto SÓLO en la configuración del banco."""
    found = gap.the_two_configurations()
    assert found["the_drive_depends_on_the_profile"] is True
    assert len(found["nonzero_drive_under_the_committed_profile"]) == 6
    for case in found["nonzero_drive_under_the_committed_profile"]:
        per = found["per_case"][case]["per_configuration"]
        assert per["banco+DEFAULT"]["arrival_drive"] == 0.0, case
        assert per["adaptador+comprometido"]["arrival_drive"] > 0.0, case
    assert "arrival_of" in found["the_scope_correction"]


def test_el_estado_de_arribo_nunca_deriva_una_frecuencia_en_ninguna_configuracion():
    """Leer `arrival_state(...).hr` como propiedad del perfil confunde lo universal con lo particular."""
    found = gap.the_two_configurations()
    assert found["the_state_never_derives_an_hr"] is True
    assert "heart_rate_decomposition" in found["why_that_matters"]


def test_el_campo_de_la_intrinseca_existe_y_el_otro_nombre_no():
    """`intrinsic_heart_rate` NO es un campo de `Anchors`: leerlo con un valor por omisión devuelve None y engaña."""
    import dataclasses
    import clinical_core.derived as dv
    names = {field.name for field in dataclasses.fields(dv.Anchors)}
    assert gap.THE_INTRINSIC_FIELD in names
    assert "intrinsic_heart_rate" not in names


def test_el_impulso_vive_en_aux_y_no_en_el_estado():
    """Leerlo del estado devuelve `None` en todo caso, que es otra forma de la misma confusión."""
    import clinical_core.derived as dv
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS["acs"]
    state = dv.arrival_state(adapter.anchors("acs_54m_inferior", "midpoint"), adapter.profile("midpoint"))
    assert getattr(state, "sympathetic_drive", None) is None
    assert state.aux.sympathetic_drive > 0.0
    assert gap.THE_DRIVE_LIVES_AT.endswith("aux.sympathetic_drive")


def test_la_pareja_esta_rota_hoy_y_es_un_defecto_abierto():
    """La guarda que pidió la coordinación: es defecto abierto, no deuda preventiva."""
    found = gap.the_coupling_is_violated_today()
    assert found["it_is_an_open_defect_not_a_preventive_debt"] is True
    assert found["limitation"] == "INTRINSIC_RATE_AND_ARRIVAL_DRIVE_ARE_ONE_DECISION"
    assert found["cases_that_lost_an_exact_reproduction"] == ("acs_54m_inferior", "opioid_35m", "opioid_67f")


def test_las_excepciones_de_hoy_van_nombradas_una_a_una_para_que_una_nueva_rompa_la_construccion():
    """El corazón de la guarda: el conjunto está congelado, así que declarar una de las dos cosas la rompe."""
    found = gap.the_coupling_is_violated_today()
    assert found["overshoot_bpm"] == gap.COUPLING_VIOLATIONS_DECLARED
    for case, overshoot in found["overshoot_bpm"].items():
        assert 3.0 < overshoot < 4.0, (case, overshoot)
        assert found["per_case"][case]["was_exact_and_is_not_any_more"] is True, case


def test_en_los_otros_tres_el_impulso_acerca_en_vez_de_alejar():
    """No todo impulso rompe: donde ya había brecha, la reduce. La guarda no confunde las dos cosas."""
    found = gap.the_coupling_is_violated_today()
    assert found["cases_where_the_drive_helps"] == ("acs_70f_left_main", "pulmonary_embolism_33f",
                                                    "pulmonary_embolism_61m")
    for case in found["cases_where_the_drive_helps"]:
        row = found["per_case"][case]
        assert abs(row["mismatch_under_the_committed_profile"]) < abs(row["mismatch_under_the_bank_profile"]), case


def test_la_guarda_no_elige_la_salida_clinica():
    found = gap.the_coupling_is_violated_today()
    assert "tres salidas clínicas distintas" in found["what_it_does_not_decide"]
    assert "decisión docente" in found["what_it_does_not_decide"]


def test_la_deuda_tiene_numero_confirmado_por_la_coordinacion():
    assert gap.DEBT_ID == "TD-863"
    assert gap.the_coupling_is_violated_today()["debt_id"] == "TD-863"


def test_que_no_todo_impulso_rompa_esta_al_mismo_nivel_que_las_violaciones():
    """Tres rompen y tres reducen: leer sólo las violaciones llevaría a «apagar el canal», que no es la salida."""
    found = gap.the_coupling_is_violated_today()
    assert len(found["cases_that_lost_an_exact_reproduction"]) == 3
    assert len(found["cases_where_the_drive_helps"]) == 3
    assert "no es apagarlo" in found["not_every_drive_breaks"]


# -- la huella --------------------------------------------------------------------------------------------
def test_la_huella_es_estable_y_cubre_lo_medido():
    first, second = gap.fingerprint(), gap.fingerprint()
    assert first == second and len(first) == 64
    body = gap.measured()
    assert set(body) >= {"arrival_rate_census", "registered_adapters_leave_it_unset", "the_febrile_precedent",
                         "no_duplicated_physics", "value_and_cost"}
