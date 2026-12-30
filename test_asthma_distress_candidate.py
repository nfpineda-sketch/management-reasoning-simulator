"""Arnés del candidato de impulso respiratorio por distrés del asma (sólo lectura).

Fija lo medido: que sólo el producto es identificable, que el error de la PaCO₂ es entero un error de la frecuencia,
los tres umbrales de la región, qué hace cada testigo con el signo y con la compuerta, que los testigos de `TD-606` no
corrigen ninguno de los dos signos, que se mueve **un** solo observable y que el núcleo no se toca.

Ninguna prueba de aquí elige una magnitud: cada aserción es sobre una cifra que la capa **mide**.
"""

from __future__ import annotations

import pytest

import test_asthma_distress_candidate_analysis as ad


# -- la gobernanza, primero --------------------------------------------------------------------------------------
def test_el_candidato_no_esta_elegido():
    found = ad.the_core_is_not_edited()
    assert found["the_committed_profile_still_has_the_reader_unset"] is True
    assert found["the_committed_cases_still_declare_no_distress"] is True


def test_el_candidato_no_anade_fisica_al_nucleo():
    found = ad.the_core_is_not_edited()
    assert found["the_reader_is_a_field_the_core_already_has"] is True
    assert found["the_anchor_is_a_field_the_core_already_has"] is True
    assert found["no_amendment_is_opened"] is True


def test_el_perfil_del_asma_ya_cumple_los_dos_requisitos_del_nucleo():
    met = ad.the_core_is_not_edited()["the_core_requirements_are_met"]
    assert met["respiratory_mechanics"] is True
    assert met["acid_to_drive_gain"] is not None
    assert met["both_are_already_declared"] is True


def test_los_extremos_de_la_region_son_del_nucleo_y_no_de_esta_capa():
    ends = ad.core_ends()
    assert ends["gain_bounds"] == (1.0, 2.0)
    assert ends["distress_grid"] == (0.0, 2.5, 5.0, 10.0)
    assert ends["max_product"] == 20.0
    assert "clinical_core.respiratory_distress" in ends["gain_source"]
    assert "clinical_core.respiratory_distress" in ends["distress_source"]


def test_la_capa_declara_lo_que_no_hace():
    assert len(ad.THIS_LAYER_DOES_NOT) >= 6
    assert ad.candidate_problems() == []


# -- la identificabilidad ----------------------------------------------------------------------------------------
def test_solo_el_producto_es_identificable():
    found = ad.only_the_product_is_identifiable()
    assert found["identical_in_every_case"] is True
    assert len(found["pairs_compared"]) >= 3
    assert all(row["all_identical"] for row in found["per_case"].values())


def test_la_consecuencia_de_la_identificabilidad_esta_declarada():
    assert "PRODUCTO" in ad.only_the_product_is_identifiable()["consequence"]


# -- la causa: el error es de la frecuencia ------------------------------------------------------------------------
def test_la_paco2_en_la_frecuencia_autorizada_reproduce_la_declarada_exacto():
    found = ad.the_error_is_a_respiratory_rate_error()
    assert found["exact_in_every_case"] is True
    for case_id, row in found["per_case"].items():
        assert abs(row["error_at_the_authored_rr"]) < 1e-9, case_id


def test_el_modelo_expresa_una_frecuencia_menor_que_la_autorizada_en_los_dos_casos():
    for case_id, row in ad.the_error_is_a_respiratory_rate_error()["per_case"].items():
        assert row["model_rr"] < row["authored_rr"], case_id


# -- la región ------------------------------------------------------------------------------------------------------
def test_la_region_da_los_tres_umbrales_de_cada_caso():
    region = ad.the_region()
    for case_id, row in region["per_case"].items():
        assert row["product_that_crosses_40"] > 0.0, case_id
        assert row["displayed_digit_window"][0] < row["displayed_digit_window"][1], case_id
        assert row["product_for_exact_reproduction"] > 0.0, case_id


def test_el_signo_del_caso_compensado_se_corrige_dentro_de_la_envolvente():
    row = ad.the_region()["per_case"]["asthma_24f"]
    assert row["authored_side_of_40"] == "hipocápnico"
    assert row["product_that_crosses_40"] < ad.core_ends()["max_product"]
    assert row["sign_is_safe_in_the_envelope"] is True


def test_el_caso_hipercapnico_tiene_un_techo_y_no_un_piso():
    row = ad.the_region()["per_case"]["asthma_49m"]
    assert row["authored_side_of_40"] == "hipercápnico"
    assert "POR DEBAJO" in row["sign_constraint"]
    assert row["product_that_crosses_40"] > ad.core_ends()["max_product"]
    assert row["sign_is_safe_in_the_envelope"] is True


def test_la_reproduccion_exacta_queda_fuera_de_la_envolvente_en_los_dos_casos():
    for case_id, row in ad.the_region()["per_case"].items():
        assert row["exact_reach"] != "REACHABLE_INSIDE_THE_ENVELOPE", case_id


def test_el_piso_de_saturacion_existe_y_no_es_una_eleccion():
    for case_id in ad.cases():
        found = ad.paco2_floor(case_id)
        assert found["ceiling_rr"] == found["intrinsic_rr"] + found["saturation"]
        assert found["paco2_floor"] > 0.0
        assert ad.the_region()["per_case"][case_id]["paco2_floor"] == found["paco2_floor"]


def test_hay_un_objetivo_que_ningun_producto_alcanza_y_el_piso_lo_explica():
    """En el punto `lower`, `asthma_49m` no puede volverse hipocápnico con NINGÚN producto: el piso lo impide."""
    row = ad.the_region_across_the_points()["per_point"]["lower"]["asthma_49m"]
    assert row["product_that_crosses_40"] is None
    assert row["paco2_floor"] > 40.0
    assert ad.paco2_floor("asthma_49m", "lower")["paco2_floor"] == row["paco2_floor"]


def test_las_dos_clases_de_no_alcanzable_no_se_confunden():
    """`None` por el piso de saturación y «hace falta más producto» son clases distintas, y la capa las separa."""
    assert ad._reach(None, 20.0).startswith("UNREACHABLE_AT_ANY_PRODUCT")
    assert ad._reach(25.0, 20.0).startswith("NEEDS_MORE_PRODUCT")
    assert ad._reach(19.0, 20.0) == "REACHABLE_INSIDE_THE_ENVELOPE"


def test_un_producto_compartido_quedaria_fuera_de_la_envolvente():
    region = ad.the_region()
    assert region["a_shared_product_would_be_outside_the_envelope"] is True


# -- los testigos -----------------------------------------------------------------------------------------------
def test_los_tres_testigos_se_llaman_como_siempre_y_ninguno_esta_elegido():
    assert set(ad.witnesses()) == {"LOW", "CENTER_REFERENCE", "HIGH"}
    assert all(w["rationale"] for w in ad.witnesses().values())
    assert "NO una magnitud identificada" in ad.witnesses()["CENTER_REFERENCE"]["rationale"]


def test_los_testigos_estan_ordenados_por_su_producto():
    products = [ad.witnesses()[name]["product"] for name in ("LOW", "CENTER_REFERENCE", "HIGH")]
    assert products == sorted(products)
    assert products[-1] == ad.core_ends()["max_product"]


@pytest.mark.parametrize("case_id", ("asthma_49m", "asthma_24f"))
def test_la_paco2_baja_monotonamente_con_el_producto(case_id):
    rows = ad.witness_measurements()["per_case"][case_id]
    values = [rows[name]["paco2"] for name in ("UNSET", "LOW", "CENTER_REFERENCE", "HIGH")]
    assert values == sorted(values, reverse=True), values


def test_el_signo_del_caso_compensado_lo_corrigen_dos_de_los_tres_testigos():
    found = ad.witness_measurements()["sign_corrected_by"]
    assert found["asthma_24f"] == ("CENTER_REFERENCE", "HIGH")


def test_la_compuerta_acepta_un_caso_y_no_el_otro():
    found = ad.witness_measurements()["gate_accepts_with"]
    assert found["asthma_49m"] == ("HIGH",)
    assert found["asthma_24f"] == ()


def test_sin_el_candidato_la_compuerta_rechaza_los_dos():
    for case_id, per in ad.witness_measurements()["per_case"].items():
        assert per["UNSET"]["gate_accepts"] is False, case_id


# -- los testigos de TD-606, medidos y no borrados -----------------------------------------------------------------
def test_los_testigos_de_td606_no_corrigen_el_signo_que_esta_invertido():
    found = ad.td606_witnesses_measured()
    assert found["the_cases_whose_sign_is_wrong_without_the_candidate"] == ("asthma_24f",)
    assert found["none_corrects_the_sign_that_is_wrong"] is True
    assert found["gains"] == {"LOW": 0.10, "CENTER_REFERENCE": 0.30, "HIGH": 0.60}


def test_los_testigos_de_td606_tampoco_abren_la_compuerta_en_ningun_caso():
    assert all(names == () for names in ad.td606_witnesses_measured()["gate_accepts_with"].values())


def test_los_testigos_de_td606_se_midieron_en_el_extremo_mas_favorable():
    found = ad.td606_witnesses_measured()
    assert found["measured_at_distress"] == ad.core_ends()["distress_bounds"][1]
    assert "SIMPÁTICO" in found["why"].upper()
    assert found["they_are_not_deleted"]


# -- el aislamiento ------------------------------------------------------------------------------------------------
def test_se_mueve_exactamente_un_observable_y_es_la_frecuencia_respiratoria():
    found = ad.what_else_moves()
    assert found["the_same_single_observable_in_every_case"] is True
    assert found["moved"] == ("respiratory_rate",)
    for case_id, row in found["per_case"].items():
        assert row["unchanged"] == row["observables"] - 1, case_id


def test_la_frecuencia_cardiaca_no_se_mueve_porque_el_lector_simpatico_sigue_unset():
    found = ad.what_else_moves()
    assert found["so_the_heart_rate_does_not_move"] is True
    assert found["the_sympathetic_reader_stays_unset"] is True


def test_el_arribo_si_depende_del_punto_del_tramo():
    found = ad.the_arrival_depends_on_the_point()
    assert found["identical_in_every_case"] is False
    assert len(found["points"]) == 3
    for case_id, row in found["per_case"].items():
        intrinsics = {point["intrinsic_rr"] for point in row["per_point"].values()}
        efficiencies = {point["efficiency"] for point in row["per_point"].values()}
        assert len(intrinsics) == 3, case_id
        assert len(efficiencies) == 3, case_id


def test_la_degradacion_silenciosa_del_nombre_del_punto_esta_declarada():
    assert "se degrada" in ad.the_arrival_depends_on_the_point()["the_silent_degradation"]


def test_la_compuerta_cierra_en_un_punto_que_no_es_el_comprometido():
    found = ad.the_region_across_the_points()
    assert found["points_where_both_cases_are_reachable"] == ("upper",)
    assert found["the_committed_point_is_not_one_of_them"] is True
    assert found["shared_product_window_there"]["upper"] is not None


def test_ninguno_de_los_tres_testigos_cae_en_esa_ventana_compartida():
    window = ad.the_region_across_the_points()["shared_product_window_there"]["upper"]
    products = [w["product"] for w in ad.witnesses().values()]
    assert all(not (window[0] <= product <= window[1]) for product in products), (window, products)


def test_elegir_el_punto_por_el_resultado_esta_prohibido_y_dicho():
    assert "calibrar contra la respuesta" in ad.the_region_across_the_points()["the_point_is_not_chosen"]


# -- por qué la compuerta sigue cerrada ------------------------------------------------------------------------------
def test_la_razon_del_rechazo_es_aritmetica_y_esta_dicha():
    found = ad.why_the_gate_still_refuses()
    assert found["refused_cases"] == ("asthma_24f",)
    assert found["accepted_cases"] == ("asthma_49m",)
    row = found["per_case"]["asthma_24f"]
    assert row["shortfall_factor"] > 1.0
    assert row["distress_it_would_need_at_the_top_gain"] > row["top_of_the_published_grid"]
    assert "rejilla" in row["why"]


def test_el_rechazo_deja_la_decision_abierta_y_no_la_toma():
    assert "decisión docente" in ad.why_the_gate_still_refuses()["the_decision_it_leaves_open"]


# -- la huella --------------------------------------------------------------------------------------------------
def test_la_huella_es_estable_y_cubre_lo_medido():
    first, second = ad.fingerprint(), ad.fingerprint()
    assert first == second and len(first) == 64
    body = ad.measured()
    assert set(body) >= {"the_region", "the_region_across_the_points", "witnesses", "witness_measurements",
                         "why_the_gate_still_refuses", "only_the_product_is_identifiable",
                         "td606_witnesses_measured", "the_arrival_depends_on_the_point"}
