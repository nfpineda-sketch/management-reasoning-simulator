"""Arnés de `D0`: la severidad fisiológica de llegada de los dos casos de hemorragia digestiva.

Lo que fija: que los candidatos existentes se comprobaron antes de usarlos y que uno de ellos **no** reproduce; que la
prohibición central del apartado 6 muerde de verdad en el adaptador registrado; que las quince cantidades están
separadas; que el orden del apartado 12 se respetó y que la reserva **no es identificable**; que una hemorragia
digestiva no tratada ahora se **deteriora** en los tres horizontes; que esta capa mide lo mismo que la anterior; y que
no cambia el adaptador registrado, no afloja ninguna guarda y no amplía ninguna autoridad.
"""
from __future__ import annotations

import dataclasses

import pytest

import runtime_shadow_families as fam
import test_gi_arrival_severity_resolution_analysis as d0
import test_gi_acid_base_mechanism_analysis as mech
from clinical_core import arrival_severity as av, derived as dv

CASES = d0.CASES


# -- A. vigencia de los candidatos: lo primero, porque un candidato que no reproduce no es un punto de partida -----

def test_a1_los_cinco_pares_de_llegada_y_la_regla_ordinal_son_los_del_nucleo():
    """No se inventa ningún par ni ninguna regla: los dos se leen de `clinical_core.arrival_severity`."""
    row = d0.candidates_currency()
    assert [list(pair) for pair in av.PAIRS] == row["existing_pairs"]
    assert row["ordering_rule"] == av.ORDERING_RULE
    assert row["admissible_count"] == len(av.admissible()) == 7


def test_a2_la_deuda_reproductora_publicada_NO_reproduce_bajo_el_perfil_comprometido():
    """El hallazgo de vigencia: 120 está por encima del techo de alcanzabilidad de 60."""
    row = d0.candidates_currency()
    assert row["the_published_reproducing_debt_still_reproduces"] is False
    assert row["reachability_ceiling_of_the_debt"] == 60.0
    assert row["published_debt_above_the_ceiling"]["gi_bleed_57m"] is True
    assert row["published_debt_above_the_ceiling"]["gi_bleed_72f"] is False
    assert "TD-680" in row["why_it_does_not"]


def test_a3_la_seleccion_es_el_superviviente_unico_de_dos_criterios_independientes():
    """No es una elección entre iguales: de los siete admisibles sobrevive **uno**, y es el seleccionado."""
    row = d0.candidates_currency()
    assert row["survivor_count"] == 1, row["admissible_case_pairs"]
    assert row["selection_is_the_unique_survivor"] is True
    survivor = row["unique_survivor_of_the_two_criteria"]
    assert survivor["both_patients_carry_a_delivery_deficit"] is True
    assert survivor["debt_inequality_is_strict"] is True
    assert survivor["delivery_inequality_is_strict"] is True
    # Y el par seleccionado es admisible para el propio núcleo, no sólo para esta capa.
    assert (d0.SELECTED_PAIR[CASES[0]], d0.SELECTED_PAIR[CASES[1]]) in av.admissible()


def test_a4_exactamente_dos_de_los_siete_dan_deficit_a_los_dos_pacientes():
    """La medición que hace única a la selección, contada: dos con déficit en ambos, uno con las dos estrictas."""
    row = d0.candidates_currency()
    both = [pair for pair in row["admissible_case_pairs"] if pair["both_patients_carry_a_delivery_deficit"]]
    assert len(both) == 2, both
    assert sum(1 for pair in both if pair["debt_inequality_is_strict"]
               and pair["delivery_inequality_is_strict"]) == 1


# -- B. la prohibición central del apartado 6, medida y no afirmada ------------------------------------------------

def test_b1_el_nucleo_convierte_la_llegada_en_basal_cuando_el_caso_no_declara_nada():
    """«Los valores de llegada no deben convertirse automáticamente en valores basales»: hoy se convierten."""
    row = d0.arrival_is_not_basal()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["undeclared_count"] == 9, entry["undeclared"]
        assert entry["the_arrival_hr_is_read_as_the_basal_sinus_rate"] is True
        assert entry["the_arrival_lactate_is_read_as_the_clearance_baseline"] is True
        assert entry["arrival_values_read_as_basal"]["intrinsic_sinus_rate"] == entry["authored_arrival_hr"]


def test_b2_declarar_la_llegada_separa_la_basal_de_la_observada():
    row = d0.arrival_is_not_basal()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["declared_count"] == 4, entry
        assert entry["after_declaring_the_basal_rate"] == d0.SELECTED_INTRINSIC_SINUS_RATE[case]
        assert entry["after_declaring_the_basal_rate"] != entry["authored_arrival_hr"]
        assert entry["no_case_parameter_is_calibrated"] is True


def test_b3_el_coste_de_la_conversion_es_que_el_paciente_deja_de_ser_taquicardico():
    """Lo más tajante que se puede decir de la conversión: con ella el incremento cronotrópico implicado es **0**."""
    row = d0.chronotropic_decomposition()
    for case in CASES:
        undeclared = row["cases"][case]["readings"]["undeclared (the arrival HR read as basal)"]
        assert undeclared["increment_the_arrival_observation_implies_bpm"] == 0.0, undeclared
        assert undeclared["intrinsic_bpm"] == row["cases"][case]["authored_arrival_hr_bpm"]


# -- C. las quince cantidades del apartado 6, separadas -------------------------------------------------------------

def test_c1_las_quince_cantidades_estan_presentes_en_los_dos_pacientes():
    row = d0.fifteen_quantities()
    assert len(d0.FIFTEEN) == 15
    assert row["every_quantity_is_present"] is True
    for case in CASES:
        for name in d0.FIFTEEN:
            assert row["cases"][case][name], (case, name)
            assert row["cases"][case][name].get("provenance"), (case, name)


def test_c2_basal_y_observada_son_dos_columnas_distintas():
    """La distinción central, comprobada sobre el dato y no sobre la prosa."""
    row = d0.fifteen_quantities()
    for case in CASES:
        basal = row["cases"][case]["baseline_physiological_state"]
        observed = row["cases"][case]["observed_arrival_values"]
        assert basal["intrinsic_sinus_rate_bpm"] != observed["hr_bpm"], (case, basal, observed)
        assert basal["intrinsic_respiratory_rate_per_min"] != observed["respiratory_rate_per_min"]
        reversible = row["cases"][case]["reversible_lactate_fraction"]
        assert reversible["irreversible_baseline_mmol_l"] < observed["lactate_mmol_l"]
        assert reversible["arrival_lactate_excess_mmol_l"] > 0.0


def test_c3_las_siete_capas_de_la_llegada_son_las_que_el_modulo_de_lectura_declara():
    import runtime_arrival_state as layers
    row = d0.fifteen_quantities()
    assert set(row["layers"]) == set(layers.LAYERS)
    assert len(row["layers"]) == 7


# -- D. apartado 12: la entrega primero, la reserva después ---------------------------------------------------------

def test_d1_la_entrega_de_llegada_es_un_nivel_de_la_banda_del_propio_paciente():
    """Ningún número nuevo: cada valor es `lower`, `midpoint` o `upper` de la banda de su caso."""
    row = d0.delivery_first()
    assert row["no_new_number"] is True
    assert row["cases"]["gi_bleed_57m"]["arrival_delivery_ratio"] == 0.6
    assert row["cases"]["gi_bleed_72f"]["arrival_delivery_ratio"] == 0.85
    for case in CASES:
        entry = row["cases"][case]
        assert entry["value_is_a_band_level"] is True
        assert entry["band"]["status"] == "CANDIDATE"
        assert entry["chosen_by_the_arrival_hr"] is False
        assert entry["arrival_delivery_deficit"] > 0.0


def test_d2_el_deficit_de_llegada_es_el_complemento_de_la_razon():
    """Con la reserva en 1 el déficit es `1 - razón` exactamente: resolver la razón resuelve el déficit."""
    row = d0.delivery_first()
    for case in CASES:
        entry = row["cases"][case]
        assert abs(entry["arrival_delivery_deficit"] - (1.0 - entry["arrival_delivery_ratio"])) < 1e-12


def test_d3_la_reserva_NO_es_identificable_desde_el_deficit_de_esta_familia():
    """El hallazgo que justifica el orden: con `reserva x razón` constante la serie entera es idéntica."""
    row = d0.reserve_second()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["the_reserve_is_identifiable_from_the_deficit"] is False
        assert len(entry["re_anchored"]) == len(d0.RESERVES) == 5
        for reading in entry["re_anchored"].values():
            assert reading["max_difference_against_reserve_1"] < 1e-9, reading
            assert abs(reading["arrival_deficit"] - entry["re_anchored"]["reserve 1"]["arrival_deficit"]) < 1e-12


def test_d4_imponer_la_reserva_de_otras_familias_elimina_el_deficit_de_entrega():
    """La prohibición del apartado 12, medida: déficit **cero** los sesenta minutos."""
    row = d0.reserve_second()
    for case in CASES:
        imposed = row["cases"][case]["imposed_reserve_without_re_anchoring"]
        assert imposed["reserve"] == 2.5
        assert imposed["the_delivery_deficit_is_artificially_eliminated"] is True
        assert imposed["max_deficit_over_the_encounter"] == 0.0
        assert imposed["minutes_with_any_deficit"] == 0
        assert row["cases"][case]["selected_reserve"] == d0.SELECTED_EXTRACTION_RESERVE == 1.0


def test_d4b_la_etiqueta_del_estado_de_oxigeno_es_degenerada_en_la_reserva_viva():
    """La segunda razón, independiente, de que la reserva no se pueda identificar: su único discriminador posible
    está degenerado en el valor vivo. Con reserva 1 la entrega crítica **es** la demanda, así que toda entrega por
    debajo de la demanda lee `CRITICAL` y la etiqueta no distingue una entrega de otra."""
    row = d0.fifteen_quantities()
    for case in CASES:
        entry = row["cases"][case]["compensatory_capacity"]
        assert entry["the_state_label_is_degenerate_at_reserve_1"] is True, entry
        assert entry["oxygen_state"] == "CRITICAL"
    reserve = d0.reserve_second()
    assert "ADEQUATE / COMPENSATED / CRITICAL" in reserve["what_would_identify_it"]


def test_d5_la_reserva_viva_del_adaptador_registrado_no_se_toca():
    registered, _, point = d0._pair()
    assert registered.profile(point).oxygen_extraction_reserve == 1.0


def test_d6_la_seleccion_no_publica_un_numero_de_familia_como_si_fuera_de_paciente():
    """La objeción de `C-D24` contra situar un punto en la banda, contestada: los dos pacientes reciben posiciones
    distintas, así que sus deudas se separan en vez de quedar idénticas con hemoglobinas distintas (`TD-790`)."""
    row = d0.the_family_number_objection()
    # El defecto que TD-790 mide se reproduce, con su cifra publicada.
    assert row["td_790_reproduces"] is True, row["td_790_published_accrued_debt"]
    midpoint = row["rows"]["the midpoint in both patients"]
    assert midpoint["their_debt_at_60_is_identical"] is True
    assert midpoint["their_haemoglobin_differs"] is True
    # Y esta selección no lo reproduce.
    mine = row["rows"]["this selection"]
    assert mine["the_two_patients_get_the_same_delivery"] is False
    assert mine["their_debt_at_60_is_identical"] is False
    assert row["this_selection_is_not_alternative_a"] is True
    # Lo que sigue abierto va dicho y no se presenta como cerrado.
    assert "stays open" in row["what_it_does_not_answer"]


# -- E. la deuda: tres reglas que no coinciden, y el desacuerdo dicho ------------------------------------------------

def test_e1_la_deuda_seleccionada_es_un_nivel_de_la_banda_y_las_tres_reglas_discrepan():
    row = d0.debt_readings()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["selected_is_a_band_level"] is True
        assert entry["the_three_rules_agree"] is False
        assert entry["steady_state_with_its_own_arrival_deficit"] != entry["selected_debt"]
        assert set(entry["steady_state_with_its_own_arrival_lactate"]) == {"lower", "midpoint", "upper"}
    assert row["cases"]["gi_bleed_57m"]["selected_debt"] == 60.0
    assert row["cases"]["gi_bleed_72f"]["selected_debt"] == 20.0


def test_e2_el_lactato_no_determina_la_deuda():
    """La prohibición del apartado 6, comprobada: la deuda seleccionada **no** es la que el lactato implicaría."""
    row = d0.debt_readings()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["selected_debt"] not in set(entry["steady_state_with_its_own_arrival_lactate"].values())
    assert "forbids determining the debt from the lactate alone" in row["lactate_is_not_the_debt"]


def test_e3_el_nivel_del_exceso_de_lactato_publica_sus_tres_alternativas_y_su_debilidad():
    """La coordenada peor fundamentada, dicha entera: los tres niveles medidos, las dos razones y la incertidumbre."""
    row = d0.lactate_excess_levels()
    for case in CASES:
        entry = row["cases"][case]
        assert set(entry["levels"]) == {"lower", "midpoint", "upper"}
        assert entry["selected"] == "lower"
        assert entry["band"]["status"] == "CANDIDATE"
        # El nivel inferior del exceso es el extremo SUPERIOR de la línea de aclaramiento: la atribución más
        # conservadora al mecanismo que se estudia.
        baselines = {level: reading["implied_clearance_baseline"] for level, reading in entry["levels"].items()}
        assert baselines["lower"] == max(baselines.values()), baselines
    # La segunda razón va publicada, no escondida, y la debilidad también.
    assert "forbidden" in row["the_other_reason_said_openly"]
    assert "weakest-grounded coordinate" in row["how_weak_it_is"]
    # Y no rescata a la paciente de 72 años: ningún nivel de su banda termina por encima de su llegada.
    assert row["cases"]["gi_bleed_57m"]["levels_that_end_above_arrival"] == ["lower"]
    assert row["cases"]["gi_bleed_72f"]["levels_that_end_above_arrival"] == []


# -- F. la frecuencia: intrínseca, observada e incremento, separadas ---------------------------------------------

def test_f1_ninguna_intrinseca_explorada_reproduce_la_FC_escrita():
    """«Una sola observación de frecuencia no identifica todas estas características.» Medido."""
    row = d0.chronotropic_decomposition()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["any_explored_intrinsic_reproduces_the_authored_hr"] is False, entry["readings"]
        for label, reading in entry["readings"].items():
            if label.startswith("undeclared"):
                continue
            assert reading["source"] == "synthetic_probe"


def test_f2_el_incremento_que_el_nucleo_produce_es_la_cantidad_que_ata():
    """El incremento es casi independiente de la basal, y muy inferior al que la llegada implica."""
    row = d0.chronotropic_decomposition()
    for case in CASES:
        entry = row["cases"][case]
        increments = [reading["chronotropic_increment_bpm"] for label, reading in entry["readings"].items()
                      if not label.startswith("undeclared")]
        assert max(increments) - min(increments) < 1.0, increments
        selected = entry["readings"][f"{d0.SELECTED_INTRINSIC_SINUS_RATE[case]:g}"]
        assert selected["increment_the_arrival_observation_implies_bpm"] > selected["chronotropic_increment_bpm"]
        assert entry["increment_needed_from_the_selected_basal_rate"] > entry["the_binding_quantity_is_the_increment"]


def test_f3_la_basal_no_se_ajusta_para_reproducir_la_llegada():
    """Lo que el apartado 7 prohíbe, y que aquí no se hace: ninguna de las cuatro palancas prohibidas se usa."""
    row = d0.chronotropic_decomposition()
    assert "forbids presenting a rate inferred by fit as an independent measurement" in row["what_is_not_done"]
    registered, _, point = d0._pair()
    for case in CASES:
        anchors = d0.declared_anchors(case)
        # ni bloqueo beta ficticio, ni reserva reducida por edad, ni estímulo simpático disminuido a mano.
        assert anchors.beta_blockade == 0.0
        assert anchors.chronotropic_reserve_bpm is None
        assert registered.profile(point).hr_per_sympathetic_drive == 25.0
    # y la misma basal en los dos: no se baja la de la paciente de 72 años por su edad.
    assert len(set(d0.SELECTED_INTRINSIC_SINUS_RATE.values())) == 1


def test_f4_la_frecuencia_respiratoria_intrinseca_se_elige_y_la_alternativa_se_conserva():
    """La pregunta que la línea anterior dejó abierta, decidida con su razón y sin borrar la otra lectura."""
    row = d0.intrinsic_respiratory_rate_choice()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["selected"] == entry["candidate_family_constant"] == 16.0
        assert entry["selected_is_the_band_midpoint"] is True
        assert entry["inferred_per_case"] != entry["selected"]
        assert entry["the_inferred_value_is_a_fit"] is True
        assert entry["mismatch_with_the_family_constant"] != 0.0
    # La fracción ácida de la taquipnea de llegada sale distinta en cada paciente: no se impone.
    fractions = {case: row["cases"][case]["acid_fraction_of_the_arrival_tachypnoea"] for case in CASES}
    assert fractions[CASES[0]] != fractions[CASES[1]], fractions
    assert "reproduces the authored arrival exactly" in row["why_not_the_inferred_value"]


def test_f5_la_eleccion_de_la_FR_intrinseca_no_la_cambia_D0():
    """Las dos lecturas son las que la capa anterior midió: el gas de llegada lo escribe el banco."""
    row = d0.intrinsic_respiratory_rate_choice()
    previous = mech.inferred_intrinsic_rr()["cases"]
    for case in CASES:
        assert row["cases"][case]["inferred_per_case"] == previous[case]["inferred_intrinsic_rr"]


# -- G. el criterio de éxito ----------------------------------------------------------------------------------------

def test_g1_una_hemorragia_no_tratada_ahora_se_deteriora_en_los_tres_horizontes():
    """El criterio del encargo, medido en 60, 120 y 240 minutos, en los dos pacientes."""
    row = d0.acid_base_direction()
    assert row["no_declared_reading_improves"] is True
    for case in CASES:
        for minutes in d0.HORIZONS:
            entry = row["rows"][f"{case} · declared · {minutes}"]
            assert entry["untreated_bleed_improves_its_acid_base"] is False, entry
            assert entry["bicarbonate"][1] < entry["bicarbonate"][0], entry
            assert entry["burden"][1] > entry["burden"][0], entry
            assert entry["respiratory_rate"][1] > entry["respiratory_rate"][0], entry
            assert entry["minutes_the_burden_rises"] > 0


def test_g2_antes_mejoraba_a_60_y_120_y_ese_es_el_contraste():
    """El control: la misma medición sobre la llegada sin declarar reproduce la inversión publicada."""
    row = d0.acid_base_direction()
    for case in CASES:
        for minutes in (60, 120):
            entry = row["rows"][f"{case} · undeclared · {minutes}"]
            assert entry["untreated_bleed_improves_its_acid_base"] is True, entry
            assert entry["arrival_deficit"] == 0.0
        assert row["rows"][f"{case} · undeclared · 240"]["untreated_bleed_improves_its_acid_base"] is False


def test_g3_el_deficit_de_llegada_declarado_llega_al_umbral_dentro_del_encuentro():
    row = d0.acid_base_direction()
    for case in CASES:
        entry = row["rows"][f"{case} · declared · 60"]
        assert entry["minute_the_deficit_crosses_break_even"] is not None, entry
        assert entry["minute_the_deficit_crosses_break_even"] <= 60
        assert row["rows"][f"{case} · undeclared · 60"]["minute_the_deficit_crosses_break_even"] is None


# -- H. el puente de identidad y las mediciones de la línea anterior -------------------------------------------------

def test_h1_esta_capa_reproduce_los_numeros_publicados_en_la_llegada_sin_declarar():
    """Sin este puente «ahora se deteriora» no sería comparable con «antes mejoraba»."""
    row = d0.identity_bridge()
    assert row["identical_everywhere"] is True
    assert len(row["rows"]) == len(CASES) * len(d0.HORIZONS) == 6
    for entry in row["rows"].values():
        assert entry["identical"] is True, entry


def test_h2_las_ocho_invariantes_vuelven_a_correr_con_cero_violaciones():
    """«Con `D0` resuelta vuelven a correr sin cambiar una línea»: se reutiliza su código, no se copia."""
    row = d0.previous_line_reruns()
    assert row["violation_count"] == 0, row["invariant_violations"][:5]
    assert row["minutes_measured"] == 488
    assert row["no_order_type_is_invented"] is True
    assert len(row["regimes"]) == len(CASES) * len(mech.REGIMES) == 8


def test_h3_las_ocho_trayectorias_de_los_cuatro_regimenes_siguen_sin_huecos():
    row = d0.previous_line_reruns()
    for case in CASES:
        for regime in mech.REGIMES:
            entry = row["regimes"][f"{case} · {regime}"]
            assert entry["gaps"] == [], entry
            assert entry["deficit_arrival"] > 0.0, entry


# -- I. las dos deudas abiertas -------------------------------------------------------------------------------------

def test_i1_el_lactato_mostrado_se_mueve_y_el_canal_del_nucleo_sigue_plano_en_cero():
    """`TD-2153`, con las dos mitades separadas: una se mueve sola y la otra no."""
    row = d0.open_debts()
    assert row["td_2153"]["status"] == "PARTIALLY_RESOLVED"
    assert row["td_2153"]["moves"] is True
    for case in CASES:
        declared = row["lactate"][case]["declared"]
        assert declared["displayed_moves"] is True
        assert declared["channel_is_flat_at_zero"] is True
        assert declared["the_two_series_are_not_the_same"] is True or declared["burden_shape"] == \
            declared["displayed_shape"]


def test_i2_la_direccion_del_lactato_dentro_del_encuentro_se_mide_y_se_declara():
    """La mitad que no se arregla sola: la paciente de 72 años cruza su lactato de llegada fuera del encuentro."""
    row = d0.open_debts()
    assert row["lactate"]["gi_bleed_57m"]["declared"]["minute_it_crosses_its_arrival_value"] == 50
    assert row["lactate"]["gi_bleed_57m"]["declared"]["ends_above_its_arrival_value"] is True
    assert row["lactate"]["gi_bleed_72f"]["declared"]["minute_it_crosses_its_arrival_value"] is None
    assert row["lactate"]["gi_bleed_72f"]["declared"]["ends_above_its_arrival_value"] is False
    assert "same shape" in row["td_2153"]["direction_inside_the_encounter"].lower() or \
        "SAME shape" in row["td_2153"]["direction_inside_the_encounter"]


def test_i3_el_control_de_la_fuente_se_vuelve_visible_salvo_donde_el_deficit_se_recorta():
    """`TD-2154`: visible sin transfundir en los dos, y transfundido sólo donde el déficit no llega a cero."""
    row = d0.open_debts()
    assert row["td_2154"]["status"] == "PARTIALLY_RESOLVED"
    for case in CASES:
        entry = row["source_control"][case]
        assert entry["visible_without_transfusion"] is True, entry
        assert entry["difference_without_transfusion"] > 1e-3
    assert row["source_control"]["gi_bleed_57m"]["visible_when_transfused"] is True
    assert row["source_control"]["gi_bleed_57m"]["deficit_after_transfusion_alone"] > 0.0
    assert row["source_control"]["gi_bleed_72f"]["visible_when_transfused"] is False
    assert row["source_control"]["gi_bleed_72f"]["deficit_after_transfusion_alone"] == 0.0


def test_i4_antes_no_era_visible_en_ninguna_comparacion():
    """El contraste con lo publicado: en la llegada sin declarar las dos filas eran idénticas bit a bit."""
    previous = mech.regimes()["rows"]
    for case in CASES:
        blood = previous[f"{case} · blood_resuscitation"]["final"]
        source = previous[f"{case} · source_control"]["final"]
        assert blood["bicarbonate"] == source["bicarbonate"], (case, blood, source)


# -- J. lo que esta capa no hace, comprobado y no sólo escrito --------------------------------------------------------

def test_j1_el_adaptador_registrado_sigue_sin_declarar_nada():
    registered, declared, point = d0._pair()
    assert dv.acid_base_active(registered.profile(point)) is False
    for case in CASES:
        anchors = registered.anchors(case, point)
        assert anchors.arrival_delivery_ratio == 1.0
        assert anchors.arrival_oxygen_debt == 0.0
        assert anchors.arrival_lactate_excess == 0.0
        assert anchors.intrinsic_sinus_rate is None
        assert dict(anchors.declared) == {}


def test_j2_la_copia_de_desarrollo_nunca_se_registra():
    _, declared, _ = d0._pair()
    assert getattr(declared, "acid_base_declared", False) is True
    assert declared is not fam.REGISTERED_ADAPTERS["gi_bleed"]
    for adapter in fam.REGISTERED_ADAPTERS.values():
        assert getattr(adapter, "acid_base_declared", False) is False


def test_j3_cada_campo_declarado_lleva_su_procedencia():
    for case in CASES:
        anchors = d0.declared_anchors(case)
        sources = dict(anchors.declared)
        assert set(sources) == {"arrival_oxygen_debt", "arrival_delivery_ratio", "arrival_lactate_excess",
                                "intrinsic_sinus_rate"}, sources
        assert set(sources.values()) == {"synthetic_probe"}


def test_j4_la_guarda_del_nucleo_muerde_sin_la_procedencia():
    """Control positivo: un parámetro de caso fuera de su valor neutro **sin** declararse se rechaza."""
    _, adapter, point = d0._pair()
    case = CASES[0]
    base = adapter.anchors(case, point)
    with pytest.raises(Exception) as raised:
        dataclasses.replace(base, arrival_delivery_ratio=0.6, declared={})
    assert "names no source" in str(raised.value), str(raised.value)
    assert "synthetic_probe" in str(raised.value)


def test_j5_no_se_amplia_ninguna_autoridad():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_j6_el_registro_dice_lo_que_no_es():
    row = d0.characterization()
    assert row["status"] == "PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED"
    assert "not a clinical calibration" in row["what_it_is_not"]
    assert "not a faculty review" in row["what_it_is_not"]
    assert len(row["uncertainty"]) >= 4
    assert "deleting this layer" in row["reversibility"]
    assert len(d0.what_this_does_not_do()) >= 10


def test_j7_la_capa_no_se_contradice_a_si_misma():
    assert d0.problems() == []


def test_j8_la_huella_es_estable_entre_dos_lecturas():
    assert d0.fingerprint() == d0.fingerprint()
    assert len(d0.fingerprint()) == 64
