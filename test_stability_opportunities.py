"""Pruebas del punto 10: los seis tipos de oportunidad, y las tres que la estabilidad hace declarables.

Cada prueba fija una afirmación del informe. Ninguna relaja una guarda anterior y ninguna escribe nada.
"""

from __future__ import annotations

import pytest

import curricular_behaviors as cb
import test_stability_opportunities_analysis as h
from curricular_chain import bank_opportunities as bank
from curricular_chain import opportunity
from curricular_chain import stability_opportunities as so


# == A · la medición no tiene defectos =============================================================================
def test_a1_la_medicion_no_tiene_defectos():
    assert h.problems() == []


def test_a2_sin_ia_sin_red_y_sin_gasto():
    cost = h.deterministic_and_free()
    assert cost["forbidden_imports_found"] == {}
    assert cost["free_of_models_and_network"] is True
    assert (cost["model_calls"], cost["network_calls"], cost["paid_calls"]) == (0, 0, 0)


def test_a3_ningun_puntaje_en_ninguna_salida():
    clean = h.no_score_anywhere()
    assert clean["judgment_words_in_the_declarations"] == []
    assert clean["no_state_is_a_judgment"] is True


# == B · la respuesta central ======================================================================================
def test_b1_uno_de_los_seis_tipos_no_tiene_declaracion_en_ninguna_parte():
    answer = h.the_central_answer()
    assert answer["of_six_types"] == 6
    assert answer["with_no_declaration_anywhere"] == ("interpretacion_de_ausencia_de_respuesta",)
    assert answer["declared_today"] == 5


def test_b2_dos_de_los_cinco_declarados_exigen_un_observable_fuera_de_su_mejor_valor():
    answer = h.the_central_answer()
    assert set(answer["require_an_observable_away_from_its_best"]) == {"reconocimiento_de_estabilidad",
                                                                      "anticipacion_de_complicaciones"}
    best = h.at_their_best()
    # La paradoja que importa: el tipo cuyo sentido es que el paciente NO empeore es uno de los dos que exigen que
    # algo esté peor. Su predicado publicado lee la banda de ambigüedad de la gravedad, no la estabilidad.
    assert best["reconocimiento_de_estabilidad"]["present_at_their_best"] is False
    assert "gravedad todavía es ambigua" in best["reconocimiento_de_estabilidad"]["reads"]


def test_b3_el_mejor_estado_no_trae_ningun_numero_nuevo():
    favourable = h.the_most_favourable_state()
    seen = set()
    for row in h.every_case()[0]:
        for reading in h.course(row["family"], row["case"]):
            seen |= {(key, float(value)) for key, value in reading.items()
                     if isinstance(value, (int, float))}
    for key, value in favourable["state"].items():
        assert (key, float(value)) in seen, f"{key} no sale de ninguna trayectoria real"


def test_b4_la_frecuencia_respiratoria_queda_fuera_y_se_dice_por_que():
    assert h.NOT_COUNTED == ("respiratory_rate",)
    assert "no tiene dirección favorable única" in h.WHY_RR_IS_NOT_COUNTED
    assert "respiratory_rate" not in h.BETTER_WHEN_HIGHER + h.BETTER_WHEN_LOWER


# == C · el hallazgo que cambia la respuesta =======================================================================
def test_c1_el_banco_no_tiene_un_paciente_que_pudiera_empeorar_y_no_lo_haga():
    answer = h.could_have_deteriorated_and_did_not()
    assert answer["cases_that_hold_without_treatment"] == 13
    assert answer["of_those_that_can_worsen_at_all"] == 0
    assert answer["answer"] is False


def test_c2_la_particion_es_estricta_y_se_mide_a_240_minutos():
    split = h.who_deteriorates()
    assert split["measured"] == 25
    assert (split["deteriorating_count"], split["holding_count"]) == (12, 13)
    assert split["holding_that_worsen_in_240"] == ()
    assert split["the_partition_is_strict"] is True


def test_c3_el_caso_que_no_ancla_se_declara_y_no_se_esconde():
    refused = h.who_deteriorates()["refused"]
    assert len(refused) == 1
    assert refused[0]["case"] == h.NOT_ANCHORABLE
    assert refused[0]["refusal"] == "ArrivalNotAnchorable"


def test_c4_once_de_los_doce_empeoran_ya_en_el_primer_minuto_y_el_doceavo_espera():
    split = h.who_deteriorates()
    # El deterioro no es un evento que el residente pueda anticipar: en once de los doce ya está en marcha al
    # llegar. El doceavo es la anafilaxia, cuyo mecanismo tarda: en el primer minuto no se mueve ningún observable.
    assert len(split["deteriorating_from_the_first_minute"]) == 11
    assert split["deteriorating_count"] == 12
    waits = {entry["case"] for entry in split["deteriorating"]} - set(split["deteriorating_from_the_first_minute"])
    assert waits == {"anaphylaxis_29f"}
    arrival, after = h.course("anaphylaxis", "anaphylaxis_29f", 1)
    for key in h.BETTER_WHEN_HIGHER + h.BETTER_WHEN_LOWER:
        if key in arrival:
            assert float(after[key]) == float(arrival[key]), f"la anafilaxia movió {key} en el primer minuto"


# == D · el conjunto sucesor, y que no reescribe el anterior =======================================================
def test_d1_es_un_sucesor_que_nombra_al_anterior_y_no_lo_edita():
    assert so.SUCCEEDS == bank.VERSION
    assert so.VERSION != bank.VERSION
    # El conjunto anterior conserva exactamente sus ocho clases y sus cuatro casos publicados.
    assert len(bank.CLASSES) == 8 and set(bank.DECLARATIONS) == set(bank.CLASSES)
    assert {row["case"] for row in bank.DECLARATIONS.values()} == {"gi_bleed_57m", "asthma_49m", "opioid_35m",
                                                                   "acs_54m_inferior"}


def test_d2_las_tres_declaraciones_y_ninguna_exige_deterioro():
    assert set(so.DECLARATIONS) == set(so.CLASSES) and len(so.CLASSES) == 3
    for name, row in so.DECLARATIONS.items():
        assert row["declaration"].requires_deterioration is False, name


def test_d3_ninguna_es_un_guion_y_la_guarda_muerde():
    for name, row in so.DECLARATIONS.items():
        declaration = row["declaration"]
        assert len(declaration.management_alternatives) >= 2, name
        assert len(declaration.observable_evidence) >= 2, name
        assert len(declaration.observation_limitations) >= 1, name
    with pytest.raises(opportunity.OpportunityError):
        opportunity.declare(competency="x", situation="y", management_alternatives=("una sola",),
                            observable_evidence=("a", "b"), physiological_capabilities=("c",),
                            observation_limitations=("d",))


def test_d4_ninguna_firma_docente_se_escribe_desde_el_codigo():
    assert so.REVIEWED is None
    assert "ninguna persona docente ha revisado" in so.NOT_REVIEWED
    for row in so.declared().values():
        assert row["reviewed"] is None


def test_d5_ninguna_orden_abre_ni_cierra_ninguna_de_las_tres():
    checked = h.the_opportunity_layer_does_not_attribute_either()
    assert checked["offenders"] == {}
    assert checked["clean"] is True
    assert "nunca de que se comprendió" in checked["statement"]


# == E · la dinámica es real, y se mide contra un contrafáctico ====================================================
def test_e1_la_situacion_necesita_dos_series_y_falla_cerrado_sin_ellas():
    with pytest.raises(so.StabilityOpportunityError):
        so.evaluate("recognising_stability", (), ())
    with pytest.raises(so.StabilityOpportunityError):
        so.evaluate("recognising_stability", [{"crt_s": 3.0, "hr": 100, "sbp": 90, "consciousness": "Alert"}], [])


def test_e2_dos_de_las_tres_aparecen_durante_el_curso_y_ninguna_estaba_al_principio():
    dynamics = h.successor_dynamics()
    assert dynamics["recognising_stability"]["appeared_at"] == (1,)
    assert dynamics["preventing_deterioration"]["appeared_at"] == (4,)
    assert opportunity.ABSENT in dynamics["recognising_stability"]["states_seen"]
    assert opportunity.ABSENT in dynamics["preventing_deterioration"]["states_seen"]
    # Nadie las movió: las mueve el curso del control sin intervención.
    assert h.what_closes_them_is_not_demonstrated_here()["appear_during_the_course"] == (
        "preventing_deterioration", "recognising_stability")


def test_e3_el_cierre_no_se_demuestra_y_se_dice_en_vez_de_afirmarse():
    closure = h.what_closes_them_is_not_demonstrated_here()
    assert closure["disappear_during_the_course"] == ()
    assert "**no** se ha observado" in closure["why_no_closure_is_shown"]


def test_e4_ninguna_existe_sobre_el_control_sin_intervencion():
    discriminated = h.the_situation_discriminates()
    assert discriminated["none_is_present_on_the_untreated_control"] is True
    assert discriminated["present_on_its_own_arm"] is True


def test_e5_la_prevencion_esta_en_los_dos_brazos_tratados_y_eso_es_correcto():
    discriminated = h.the_situation_discriminates()
    assert set(discriminated["present_ONLY_on_its_own_arm"]) == {"recognising_stability",
                                                                "interpreting_absence_of_response"}
    assert discriminated["present_on_more_than_one_arm"] == ("preventing_deterioration",)
    assert "forzar un único curso correcto" in discriminated["why_prevention_is_on_two_arms"]


def test_e6_la_ausencia_de_respuesta_es_exacta_en_las_dieciseis_lecturas():
    exact = h.the_absence_of_response_is_exact()
    assert exact["identical_readings"] == exact["total_readings"] == 16
    for row in exact["rows"]:
        assert row["all_three_identical_in"] == row["readings"]
        assert row["perfusion_still_worsens"] is True
        assert min(row["pressure_gain_mmhg"]) >= 10.0


def test_e7_la_limitacion_de_los_dos_motores_viaja_dentro_de_la_declaracion():
    limitations = " ".join(so.DECLARATIONS["interpreting_absence_of_response"]["declaration"].observation_limitations)
    assert "TD-350" in limitations
    assert "no responden distinto" in limitations


# == F · una orden no es comprensión, medido donde vive ============================================================
def test_f1_td250_esta_resuelta_y_el_residuo_es_exactamente_uno():
    found = h.an_order_is_not_understanding()
    assert found["behaviors"] == 33
    assert found["count"] == 1
    only = found["observed_by_the_order_alone"][0]
    assert (only["competency"], only["behavior"]) == ("R1-07", "b2")
    assert only["kinds"] == (cb.EXECUTION,) == ("EXECUTION_OF_AN_ACTION",)


def test_f2_el_residuo_es_el_unico_cuya_intencion_declarada_es_ejecutar():
    found = h.an_order_is_not_understanding()
    assert found["weak_fields"] == ("priority", "action.orders")
    assert "EJECUCIÓN de una acción" in found["the_residue_and_why_it_is_correct"]
    assert "tercera versión" in found["what_this_measurement_does_not_do"]


def test_f3_el_otro_vinculado_a_campos_debiles_ya_no_queda_observado_por_la_orden():
    found = h.an_order_is_not_understanding()
    weak = {f"{row['competency']}.{row['behavior']}": row for row in found["bound_only_to_weak_fields"]}
    assert set(weak) == {"R1-07.b2", "R2-04.b3"}
    assert weak["R2-04.b3"]["required"] == ()
    assert weak["R2-04.b3"]["missing_for"] == (cb.CAUSAL_REASONING,)


# == G · lo que no se declara, y por qué ===========================================================================
def test_g1_lo_que_necesita_un_mecanismo_inexistente_no_se_declara():
    missing = so.not_declared()
    assert len(missing) == 4
    for entry in missing:
        assert entry["type"] in h.POINT_10
        assert entry["why_not"] and entry["what_it_would_need"] and entry["roadmap"]
    kinds = {entry["roadmap"] for entry in missing}
    assert kinds == {"necesidad de mecanismo", "necesidad de diseño de caso, no de parámetro"}


def test_g2_la_segunda_familia_y_lo_que_le_falta():
    second = h.the_second_family()
    assert second["case"] == "opioid_35m"
    assert second["respiratory_rate"][1] < second["respiratory_rate"][0] / 3
    assert set(second["observables_that_do_not_move_at_all"]) == {"consciousness_level", "crt_s", "sbp", "spo2"}
    assert second["lactate"][1] < second["lactate"][0]
    assert "consecuencia aguas abajo" in second["what_is_missing"]


def test_g3_los_seis_tipos_tienen_su_procedencia_dicha():
    assert set(so.WHERE_EACH_TYPE_IS_DECLARED) == set(h.POINT_10) == set(so.POINT_10_TYPES)
    assert so.WHERE_EACH_TYPE_IS_DECLARED["interpretacion_de_ausencia_de_respuesta"] == (
        "sólo aquí: el conjunto anterior no la declara")


def test_g4_nada_de_esto_esta_registrado_ni_cableado():
    assert so.STATUS == "CANDIDATE_VERSIONS_NOT_REGISTERED_IN_THE_BANK"
    nots = so.what_this_does_not_do()
    assert any("no registra ninguna oportunidad en el banco" in text for text in nots)
    assert any("ninguna pantalla la importa" in text for text in nots)
    assert any("no puntúa" in text for text in nots)


# == H · «no intervenir» no se lee en el libro de órdenes, y se mide ===============================================
def test_h1_un_libro_de_ordenes_vacio_es_una_ausencia_y_no_una_decision():
    found = h.an_empty_order_book_reads_as()
    silence = found["how_the_empty_book_reads"]["no_orders_and_nothing_said"]
    assert silence["evidence"] is False
    assert silence["absence"] == "THE_ENCOUNTER_RECORDED_IT_AND_IT_IS_EMPTY"
    assert found["a_decision_and_a_silence_read_the_same"] is True


def test_h2_vaciar_el_libro_de_ordenes_no_cambia_ningun_estado():
    found = h.an_empty_order_book_reads_as()
    assert found["emptying_the_order_book_changes_no_state"] is True
    assert found["emptying_what_was_said_does_change_states"] is True


def test_h3_la_no_intervencion_no_se_lee_como_desempeno_insuficiente():
    found = h.an_empty_order_book_reads_as()
    published = found["states_by_challenge"]["as_published"]
    without = found["states_by_challenge"]["no_orders_but_the_reasoning_is_there"]
    for challenge, states in published.items():
        assert without[challenge][cb.NOT_OBSERVED_WITH_OPPORTUNITY] == states[cb.NOT_OBSERVED_WITH_OPPORTUNITY]
    assert "no se lee en absoluto" in found["what_it_is_not"]


def test_h4_la_limitacion_publicada_dice_lo_mismo_que_esta_medicion():
    limitations = bank.DECLARATIONS["deciding_not_to_intervene"]["declaration"].observation_limitations
    assert any("no distingue no intervenir de no haber pensado en intervenir" in text for text in limitations)


# == I · el detector dispara: control positivo ====================================================================
def _with_a_control(closes_when: str):
    """Añade una declaración de control al conjunto y la retira después. No persiste nada."""
    bad = opportunity.declare(
        competency="control positivo", situation="control positivo",
        management_alternatives=("a", "b"), observable_evidence=("c", "d"),
        physiological_capabilities=("e",), observation_limitations=("f",),
        appears_when="desde el arribo", closes_when=closes_when)
    so.DECLARATIONS["__control__"] = {"case": "x", "arm": "y", "control": "z", "declaration": bad,
                                      "present": lambda arm, control: True, "the_predicate_reads": "-",
                                      "what_the_control_proves": "-"}
    try:
        return so.an_order_is_never_the_situation()
    finally:
        del so.DECLARATIONS["__control__"]


def test_i1_el_detector_dispara_cuando_una_orden_si_cierra_la_oportunidad():
    found = _with_a_control("cuando el residente da la orden de transfundir")
    assert found["offenders"] == {"__control__.closes_when": ["orden"]}
    assert found["clean"] is False


def test_i2_la_negacion_declarada_no_sirve_de_escondite():
    # Una declaración que dice «no la cierra ninguna orden» Y ADEMÁS se cierra por una: el descuento de la negación
    # no puede tapar la condición real. Si lo tapara, el detector sería inútil justo donde importa.
    found = _with_a_control("**No** la cierra ninguna orden, salvo que el residente la administre")
    assert "__control__.closes_when" in found["offenders"]
    assert found["clean"] is False


def test_i3_y_el_conjunto_real_sigue_limpio_despues_del_control():
    assert so.an_order_is_never_the_situation()["offenders"] == {}
    assert set(so.DECLARATIONS) == set(so.CLASSES)


def test_i4_la_raiz_ambigua_queda_fuera_a_proposito_y_se_dice_por_que():
    found = so.an_order_is_never_the_situation()
    assert found["searched_for"] == ("orden", "administr", "prescrib", "order")
    assert set(found["left_out_on_purpose"]) == {"indic"}
    # Y la razón es comprobable sobre el conjunto publicado: su `closes_when` legítimo usa esa raíz en su sentido
    # clínico, así que buscarla haría saltar al detector justo donde no hay ninguna orden.
    assert "indicada" in bank.DECLARATIONS["deciding_not_to_intervene"]["declaration"].closes_when
