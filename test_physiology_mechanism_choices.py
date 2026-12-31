"""Las pruebas de las cuatro elecciones de este ciclo: cada cifra publicada se recalcula, y cada «nada se tocó» se
comprueba en vez de declararse.

CÓMO ESTÁN ORGANIZADAS. Un apartado por sección del arnés y, al final, el apartado que comprueba que el ciclo entero
no eligió, no calibró, no encendió y no tocó nada: `CHOSEN_COMPOSITION_RULE is None`, ningún testigo elegido, los seis
perfiles publicados idénticos campo a campo y la trayectoria observable de las quince corridas igual bit a bit.

`TD-1001` (2026-12-31) · POR QUÉ LAS CIFRAS DE ESTE ARCHIVO SE REPUNTARON, UNA SOLA VEZ Y POR UNA SOLA CAUSA. Catorce
pruebas de aquí se pusieron rojas de golpe, y no eran catorce causas: eran **una**. `TD-597` (`1e74fed4`, 2026-12-29)
reparó un defecto declarado del adaptador de ACS, que declaraba **un** caso --`acs_70f_left_main`-- y le devolvía una
referencia fija de la Fase 2 cuya `sbp = 104` era por coincidencia la de ese mismo paciente, así que la coincidencia
tapaba el defecto. Desde esa reparación el adaptador declara **los seis** pacientes de ACS y cada uno ancla con **su
propio arribo**. Consecuencias medidas, todas de esa única reparación:

  * el censo de corridas certificadas pasa de **10** a **15**, y los minutos de **610** a **915** (15 x 61);
  * los seis pacientes de ACS llegan en su basal --entrega 1,0 y deuda 0,0--, así que las corridas que llegan ya por
    debajo de su basal pasan de **2** a **1** (sólo `pulmonary_embolism_61m`) y los minutos con déficit efectivo
    positivo **bajan** de 242 a **181**: es la corrida de ACS con la referencia fija la que los aportaba;
  * y las corridas donde la lectura publicada y la elegida difieren pasan de **3** a **8**, porque los seis pacientes
    de ACS ahora extraen con su propia reserva.

QUÉ NO CAMBIÓ, comprobado y no supuesto: el veredicto de `MECH-D1` es el mismo en los nueve cruces de testigo, la
partición sigue siendo exacta con **0** desacuerdos, las dos partes siguen sin ser nunca supra-aditivas, la extremidad
convectiva sigue muda en **todas** las corridas, las once invariantes siguen con **0** violaciones y nada se eligió,
calibró ni encendió. Medido en un árbol aparte: en `1e74fed4^` las 50 pruebas de este archivo pasan y con `1e74fed4`
fallan 14. Cada sitio repuntado lleva al lado el valor anterior.

POR QUÉ PIDEN LA VISTA PREVIA. El arnés abre las diez corridas por los adaptadores certificados, y la compuerta de
linaje retiene la sombra mientras la Enmienda 5 esté `CANDIDATE`. Sin la vista previa estas pruebas se **saltan**, que
es lo correcto; con ella corren. El portón se importa de `test_lineage_gate`, que lo evalúa **en la corrida** y no al
recolectar: una marca de salto aquí se evaluaría antes de que la vista previa instale su parche, que es exactamente el
defecto que ese archivo existe para no repetir. La corrida que lo prueba se declara en el documento.
"""
from __future__ import annotations

import dataclasses

import pytest

import test_physiology_candidate_trajectories_analysis as tr
import test_physiology_decisions_analysis as pd
import test_physiology_mechanism_choices_analysis as mc
from test_lineage_gate import lineage_gate  # noqa: F401


# -- A · `MECH-D1`, elegida -----------------------------------------------------------------------------------------

def test_a1_la_eleccion_es_la_lectura_del_techo_y_va_marcada_provisional():
    assert mc.CHOSEN_RAMP_EXTRACTION_OWNER == mc.K1_READING == pd.K1_READING
    assert mc.PROVISIONAL.startswith("PROVISIONAL_")
    assert "WITHOUT_AUTHORITY" in mc.PROVISIONAL and "NOT_CLINICALLY_VALIDATED" in mc.PROVISIONAL
    assert mc.CHOICE_GROUNDING["status"] == mc.PROVISIONAL
    # El ciclo anterior la dejó sin elegir, y eso no se reescribe: aquélla sigue en None y ésta es la que elige.
    assert pd.CHOSEN_COORDINATE_OWNER is None


def test_a2_el_fundamento_nombra_las_cuatro_piezas_y_ninguna_es_una_trayectoria():
    grounding = mc.CHOICE_GROUNDING
    for key in ("what_the_ramp_reads", "why_not_the_required_extraction",
                "where_the_uncovered_demand_already_lives", "why_the_performed_extraction_does_count",
                "the_partition"):
        assert isinstance(grounding[key], str) and len(grounding[key]) > 40, key
    assert "effective_oxygen_deficit" in grounding["where_the_uncovered_demand_already_lives"]


def test_a3_las_tres_alternativas_descartadas_llevan_su_razon_medida():
    assert set(mc.DISCARDED) == {mc.K3_READING, mc.AS_PUBLISHED, mc.K1_READING_B}
    for name, row in mc.DISCARDED.items():
        assert set(row) == {"what_it_says", "why_discarded", "measured"}, name
        assert len(row["why_discarded"]) > 40, name


def test_a4_la_sensibilidad_a_los_nueve_cruces_de_testigo_no_cambia_el_veredicto():
    data = mc.choice_sensitivity()
    assert len(data["witness_crosses"]) == 9
    assert data["verdict_is_the_same_in_every_cross"] is True
    assert data["says"] == mc.THE_CHOICE_IS_ROBUST
    assert len(data["distinct_verdicts"]) == 1
    # `TD-1001`: antes eran 3 corridas (`acs_70f_left_main` y las dos embolias); con los seis pacientes de ACS
    # anclando con su propio arribo son 8. El veredicto no se movió: sigue siendo el mismo en los nueve cruces.
    assert data["distinct_verdicts"][0] == ("acs/acs_48m_wellens", "acs/acs_52m_de_winter",
                                            "acs/acs_54m_inferior", "acs/acs_61m_posterior",
                                            "acs/acs_66f_nonst", "acs/acs_70f_left_main",
                                            "pulmonary_embolism/pulmonary_embolism_33f",
                                            "pulmonary_embolism/pulmonary_embolism_61m")
    assert data["chosen_witness"] is None


def test_a5_los_dos_controles_hacen_de_esto_una_medicion():
    data = mc.negative_controls()
    assert data["discrimination_control"] == "glucose"
    assert data["discrimination_control_is_silent"] is True
    assert all(value == 0 for value in data["minutes_it_moves_each_reading"].values())
    assert data["positive_control_fires_on_the_chosen_reading"] is True
    assert data["positive_control_leaves_the_discarded_reading_still"] is True
    # `TD-1001`: 366 -> 732 minutos (antes 6 de las 10 corridas, ahora 12 de las 15). Lo que el control positivo
    # demuestra no cambió: dispara sobre la lectura elegida y deja quieta la descartada, que son las dos
    # aserciones de arriba.
    assert data["minutes_the_positive_control_moves_each_reading"][mc.K1_READING] == 732
    assert data["minutes_the_positive_control_moves_each_reading"][mc.K3_READING] == 0


def test_a6_la_particion_es_exacta_y_la_lectura_de_hoy_cuenta_dos_veces():
    data = mc.the_partition_is_exact()
    totals = data["totals"]
    assert totals["minutes"] == 915                 # `TD-1001`: 610 -> 915, que son 15 corridas x 61 minutos
    # `TD-1001`: 242 -> 181, y BAJA. La corrida única de ACS con la referencia fija aportaba 61 minutos con déficit;
    # los seis pacientes reales de ACS llegan en su basal y no aportan ninguno. Quedan los 120 de las dos
    # hemorragias y los 61 de `pulmonary_embolism_61m`. Lo que la prueba protege --que las dos mitades son el MISMO
    # suceso, con 0 desacuerdos-- se comprueba igual en las tres igualdades de esta misma línea.
    assert totals["required_over_reserve"] == totals["effective_deficit_positive"] == totals["both"] == 181
    assert totals["disagreements"] == 0
    assert data["the_two_halves_are_the_same_event"] is True
    assert data["verdict"] == mc.THE_PARTITION_HOLDS
    # La elección sólo puede QUITAR respecto de la lectura de hoy, nunca añadir.
    assert totals["k1_over_published"] == 0
    assert data["the_chosen_reading_never_exceeds_the_published_one"] is True
    # Y donde cuenta dos veces es exactamente en la familia con autoridad viva de desarrollo.
    assert totals["published_over_k1"] == 120
    assert data["runs_where_the_published_reading_double_counts"] == ("gi_bleed/gi_bleed_57m",
                                                                      "gi_bleed/gi_bleed_72f")


def test_a7_la_sonda_de_los_nueve_cruces_reproduce_la_funcion_publicada_en_su_cruce_central():
    """Control interno: en `CENTER_REFERENCE` x `CENTER_REFERENCE` la sonda abierta tiene que dar exactamente lo que
    da la función publicada. Si no, nada de la sensibilidad significaría nada."""
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id)
        if opened is None:
            continue
        runner, trajectory = opened
        for state in trajectory.states[::20]:
            published = pd.ramp_readings(state, runner.anchors, runner.profile)
            probed = mc._ramp_at(state, runner.anchors, runner.profile,
                                 av_witness=pd.RAMP_WITNESS, critical_witness=pd.RAMP_WITNESS)
            for name in (mc.AS_PUBLISHED, mc.K1_READING, mc.K3_READING):
                assert published[name] == probed[name], (family, case_id, state.minute, name)


def test_a8_un_testigo_fuera_de_la_region_falla_cerrado():
    runner, trajectory = pd._trajectory("gi_bleed", "gi_bleed_57m")
    with pytest.raises(mc.NotPartOfThisChoice):
        mc._ramp_at(trajectory.states[0], runner.anchors, runner.profile,
                    av_witness="MIDDLE", critical_witness=pd.RAMP_WITNESS)


# -- B · la interacción entre patologías ------------------------------------------------------------------------------

def test_b1_las_dos_partes_nunca_son_supra_aditivas():
    data = mc.insult_decomposition()
    assert data["totals"]["minutes"] == 915         # `TD-1001`: 610 -> 915, el censo de corridas, no la física
    assert data["totals"]["supra_additive"] == 0
    assert data["totals"]["sub_additive"] == 120
    assert data["verdict"] == mc.SUB_ADDITIVE


def test_b2_la_rampa_lee_cero_en_el_basal_del_propio_paciente_en_las_diez():
    data = mc.insult_decomposition()
    assert all(row["baseline_reads_zero_in_every_minute"] for row in data["per_case"].values())


def test_b3_las_dos_corridas_con_las_dos_extremidades_positivas_son_las_dos_embolias():
    data = mc.insult_decomposition()
    assert data["runs_where_both_limbs_are_positive"] == ("pulmonary_embolism/pulmonary_embolism_33f",
                                                           "pulmonary_embolism/pulmonary_embolism_61m")
    worst = data["per_case"]["pulmonary_embolism/pulmonary_embolism_33f"]["worst_minute"]
    assert worst["saturation_alone"] == 0.139601094
    assert worst["extraction_alone"] == 0.104611234
    assert worst["both"] == 0.235599147
    # Sub-aditiva: juntas pesan MENOS que la suma de las dos por separado.
    assert worst["both"] < worst["saturation_alone"] + worst["extraction_alone"]


# -- C · la reserva y el estado previo al encuentro ---------------------------------------------------------------------

def test_c1_la_eleccion_es_libre_con_la_reserva_neutra_y_cuesta_un_paso_mas_arriba():
    data = mc.the_reserve_is_the_gate()
    assert data["verdict"] == mc.THE_RESERVE_GATES_THE_CHOICE
    assert data["chosen_value"] is None
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        rows = data["per_case"][case_id]
        assert rows["1.0"]["minutes_the_choice_costs_something"] == 0
        assert rows["1.5"]["minutes_the_choice_costs_something"] == 60
        assert rows["2.5"]["minutes_the_choice_costs_something"] == 60
        assert rows["1.0"]["largest_chosen_reading"] == 0.0


def test_c2_la_extraccion_requerida_no_cambia_con_la_reserva():
    """Lo que hace de esto una medición del estado PREVIO: toda la diferencia viene de la reserva, no de la demanda."""
    data = mc.the_reserve_is_the_gate()
    assert data["the_required_extraction_does_not_change"] is True
    for rows in data["per_case"].values():
        assert len({row["largest_required_extraction"] for row in rows.values()}) == 1


def test_c3_una_de_las_quince_corridas_llega_ya_por_debajo_de_su_basal():
    """*[`TD-1001`, 2026-12-31: eran DOS de diez y es UNA de quince, y el cambio es el hallazgo, no el ruido. La que
    se cayó de la lista es `acs/acs_70f_left_main`, y se cayó porque `TD-597` reparó justo eso: el adaptador de ACS
    devolvía una REFERENCIA FIJA de la Fase 2 en vez del arribo del paciente, y era esa referencia --no el
    paciente-- la que llegaba con la entrega en 0,34 y 20,0 de deuda. Con su propio arribo, los seis pacientes de
    ACS llegan en su basal. El enunciado que la prueba protege sigue en pie y con el mismo caso que siempre lo
    sostuvo: `pulmonary_embolism_61m` llega ya con lectura difusiva 1,0, y ningún caso lo declara.]*"""
    data = mc.the_arrival_is_not_always_the_baseline()
    assert data["verdict"] == mc.THE_ARRIVAL_IS_NOT_ALWAYS_THE_BASELINE
    assert data["runs_whose_arrival_is_not_their_baseline"] == ("pulmonary_embolism/pulmonary_embolism_61m",)
    for key in data["runs_whose_arrival_is_not_their_baseline"]:
        row = data["per_case"][key]
        assert row["arrival_delivery_ratio"] < 1.0 and row["arrival_oxygen_debt"] > 0.0
        assert row["diffusive_reading_at_the_arrival"] == 1.0
    # Y las otras catorce llegan en su basal, con la entrega en 1,0 y sin deuda declarada (antes: ocho de diez).
    rest = [row for key, row in data["per_case"].items()
            if key not in data["runs_whose_arrival_is_not_their_baseline"]]
    assert len(rest) == 14
    assert all(row["arrival_delivery_ratio"] == 1.0 and row["arrival_oxygen_debt"] == 0.0 for row in rest)


# -- D · la consciencia multifactorial ---------------------------------------------------------------------------------

def test_d1_el_nucleo_declara_seis_senales_y_el_perfil_comprometido_no_mapea_ninguna():
    data = mc.multifactor_consciousness()
    assert len(data["signals_the_core_declares"]) == 6
    assert data["committed_profile_maps_nothing"] is True
    assert data["committed_acute_stress_is_zero_everywhere"] is True
    assert all(row["committed_acute_stress_max"] == 0.0 for row in data["per_case"].values())


def test_d2_la_unica_senal_que_se_mapea_no_exige_elegir_ninguna_magnitud():
    data = mc.multifactor_consciousness()
    assert data["forced_mapping"]["signal"] == "oxygen_deficit"
    assert data["forced_mapping"]["bounds"] == (0.0, 1.0)
    # Es la identidad: el máximo del estrés forzado es exactamente el máximo de la señal de déficit.
    assert all(row["the_forced_signal_is_the_identity"] for row in data["per_case"].values())


def test_d3_la_senal_forzada_se_cuenta_una_sola_vez_con_la_particion():
    """Una coordenada, un conteo: los minutos en que la señal aguda es positiva son los mismos 181 de la partición.

    *[`TD-1001`, 2026-12-31: 242 -> 181, por la misma causa que en `test_a6`. Lo que esta prueba protege es la
    IGUALDAD entre los dos conteos --una coordenada, un conteo--, no su valor, y la igualdad se cumple igual.]*
    """
    multifactor = mc.multifactor_consciousness()
    partition = mc.the_partition_is_exact()
    positive = sum(row["minutes_the_forced_signal_is_positive"] for row in multifactor["per_case"].values())
    assert positive == partition["totals"]["effective_deficit_positive"] == 181


def test_d4_dos_senales_no_estan_disponibles_sin_el_cierre_respiratorio():
    data = mc.multifactor_consciousness()["signal_availability_over_the_runs"]
    # `TD-1001`: 610 -> 915 en las cuatro cifras, por el censo de corridas. Lo que se protege es que las DOS
    # señales del gas sigan en `UNAVAILABLE` en **todos** los minutos y que las otras tres sigan sin mapear.
    assert data["acidemia"]["UNAVAILABLE"] == data["hypercapnia"]["UNAVAILABLE"] == 915
    assert data["oxygen_deficit"]["MAPPED"] == 915
    for name in ("cerebral_hypoperfusion", "hypoxaemia", "hypoglycaemia"):
        assert data[name]["UNMAPPED"] == 915, name


def test_d5_los_factores_disocian_y_por_eso_la_consciencia_es_multifactorial():
    data = mc.multifactor_consciousness()
    assert data["verdict"] == mc.THE_FACTORS_DISSOCIATE
    assert len(data["runs_with_a_level_and_no_deficit_signal"]) == 5
    # `TD-1001`: 2 -> 1, y el que se fue es `acs/acs_70f_left_main`, por la misma razón que en `test_c3`: era la
    # referencia fija de la Fase 2, y no el paciente, la que traía la señal de déficit. La DISOCIACIÓN, que es lo
    # que la prueba protege, sigue medida en las dos direcciones: 5 corridas con nivel y sin señal, 1 con señal y
    # sin nivel.
    assert len(data["runs_with_a_deficit_signal_and_no_level"]) == 1
    assert "gi_bleed/gi_bleed_72f" in data["runs_with_a_deficit_signal_and_no_level"]
    assert "pulmonary_edema/pulmonary_edema_58m" in data["runs_with_a_level_and_no_deficit_signal"]


def test_d6_el_nucleo_compone_el_cerebro_por_un_maximo_y_nunca_por_una_suma():
    from clinical_core import encephalopathy as en

    assert en.systemic_acute_brain_stress({"a": 0.2, "b": 0.5}) == 0.5
    assert en.systemic_acute_brain_stress({"a": 0.2, "b": 0.5}) != 0.7
    assert en.observable_impairment(0.1, 0.4, 0.2)["impairment"] == 0.4
    assert "max" in mc.multifactor_consciousness()["how_the_core_composes_them"]


# -- E · por qué la regla de composición no se elige --------------------------------------------------------------------

def test_e1_la_regla_de_composicion_sigue_sin_elegir():
    assert mc.CHOSEN_COMPOSITION_RULE is None
    assert mc.why_the_composition_rule_stays_open()["chosen_composition_rule"] is None


def test_e2_la_extremidad_convectiva_esta_muda_en_las_diez_corridas():
    data = mc.why_the_composition_rule_stays_open()
    assert data["the_convective_limb_is_silent_in_every_run"] is True
    assert all(row["largest_convective_burden"] == 0.0 for row in data["per_case"].values())


def test_e3_un_paciente_saldria_mas_de_una_categoria_por_debajo_de_lo_que_el_nucleo_lee():
    """*[`TD-1001`, 2026-12-31: eran dos pacientes y es uno, y por la misma causa que en `test_c3` y `test_d5`:
    `acs/acs_70f_left_main` salía de la referencia fija de la Fase 2 que `TD-597` reparó. El argumento de la prueba
    --que la MAGNITUD de la rampa no es decidible, porque al menos un paciente saldría más de una categoría por
    debajo de lo que el núcleo lee-- se sostiene con un solo caso igual que con dos.]*"""
    data = mc.why_the_composition_rule_stays_open()
    assert data["runs_where_worst_of_both_overshoots_the_core_by_more_than_one_category"] == (
        "pulmonary_embolism/pulmonary_embolism_61m",)
    assert data["verdict"] == mc.THE_MAGNITUDE_IS_NOT_DECIDABLE
    assert data["moves_any_core_threshold"] is False
    # Y los cortes son los publicados del núcleo, no unos propios.
    from clinical_core import systemic_consciousness as scs
    assert data["category_cuts"] == scs.CATEGORY_CUTS == (0.25, 0.50, 0.80)


# -- F · `W4`: el costo de distribución ---------------------------------------------------------------------------------

def test_f1_la_implementacion_reproduce_exactamente_los_numeros_ya_publicados():
    """Control interno del candidato regional: con la base y la referencia de `Y1`, los mismos números."""
    data = mc.regional_choice()
    assert tuple(data["reproduces_the_published_numbers"][position]
                 for position in ("lower", "midpoint", "upper")) == (26.84, 22.88, 18.92)


def test_f2_la_combinacion_elegida_conserva_el_orden_y_comprime_el_tamano():
    data = mc.regional_choice()
    assert data["chosen_combination"] == "base=0.0|RELATIVE"
    chosen = data["combinations"]["base=0.0|RELATIVE"]["relative_loss"]
    assert (chosen["lower"], chosen["midpoint"], chosen["upper"]) == (21.19, 19.37, 18.64)
    assert chosen["lower"] > chosen["midpoint"] > chosen["upper"]
    assert data["verdict"] == mc.THE_ORDER_SURVIVES
    # Y la lectura absoluta sigue sin ordenar, igual que en `Y1`: hacen falta las dos piezas.
    assert data["combinations"]["base=0.0|RELATIVE"]["the_absolute_reading_still_does_not"] is True


def test_f3_el_orden_sobrevive_a_los_seis_testigos():
    data = mc.regional_sensitivity()
    assert data["the_order_survives_every_witness"] is True
    assert len(data["deficit_slope_witnesses"]) == 3 and len(data["redistribution_gain_witnesses"]) == 3
    assert all(row["orders"] for row in data["deficit_slope_witnesses"].values())
    assert all(row["orders"] for row in data["redistribution_gain_witnesses"].values())
    assert data["chosen_witness"] is None


def test_f4_no_hay_costo_de_distribucion_antes_de_que_pase_nada():
    data = mc.regional_controls()
    assert data["fraction_at_arrival"] == 1.0
    assert data["there_is_no_cost_before_anything_happens"] is True
    # Control del filo: en la posición cuya llegada ES 0,5 las dos referencias dan el mismo número.
    assert data["the_edge_position_reads_the_same_both_ways"] is True
    assert data["upper_relative"] == data["upper_absolute"] == 18.64


def test_f5_de_los_dos_parametros_nuevos_queda_uno_y_va_marcado_provisional():
    choices = mc.REGIONAL_CHOICES
    assert choices["base_shunt"]["chosen"] == 0.0
    assert "convención" in choices["base_shunt"]["grounding"]
    assert choices["deficit_slope"]["status"] == mc.PROVISIONAL
    assert choices["redistribution_gain"]["status"] == mc.PROVISIONAL
    assert choices["shunt_rule"]["chosen"] == "INTERACTION"
    assert choices["euvolemic_reference"]["chosen"] == "RELATIVE_TO_THE_CASE_OWN_ARRIVAL"
    assert set(choices["shunt_rule"]["discarded"]) == {"CONSTANT", "SUM"}


def test_f6_la_segunda_entrada_del_cortocircuito_no_recibe_ninguna_magnitud():
    data = mc.the_vasodilatory_slot()
    assert data["chosen_value"] is None
    assert data["zero_in_every_run"] is True
    assert data["unset_in_every_family"] is True
    assert len(data["reader_gain_per_family"]) == 6
    assert data["verdict"] == mc.THE_SLOT_IS_UNEXERCISED


def test_f7_una_referencia_que_este_candidato_no_representa_falla_cerrado():
    with pytest.raises(mc.NotPartOfThisChoice):
        mc.regional_cost("gi_bleed_57m", "midpoint", base=0.0, reference="EUVOLEMIA_DECLARADA")


# -- G · las invariantes de coherencia -----------------------------------------------------------------------------------

def test_g1_las_once_invariantes_no_tienen_violaciones_y_van_separadas_por_clase():
    data = mc.invariants()
    assert data["violations"] == ()
    assert data["common_mechanism_count"] == 9
    assert data["disease_specific_count"] == 2
    assert set(data["by_class"]) == set(mc.INVARIANT_CLASSES)
    assert len(data["invariants"]) == 11


def test_g2_las_de_enfermedad_declaran_donde_no_tienen_nada_que_leer():
    data = mc.invariants()["invariants"]
    for name in mc.invariants()["by_class"][mc.DISEASE_SPECIFIC]:
        assert "families_with_nothing_to_read" in data[name], name
        # `TD-1001`: 8 -> 13 de las corridas, por el censo (10 -> 15). Las dos invariantes de enfermedad siguen
        # declarando dónde no tienen nada que leer, que es lo que la prueba exige.
        assert len(data[name]["families_with_nothing_to_read"]) == 13, name


def test_g3_ninguna_invariante_nombra_el_valor_de_un_campo():
    data = mc.no_invariant_fixes_a_field_value()
    assert data["every_measured_arrival_keeps_the_relational_invariants"] is True
    assert data["arrivals_measured"] == 17          # `TD-1001`: 12 -> 17, cinco arribos de ACS más
    assert data["arrivals_refused"] == 13           # `TD-1001`: 8 -> 13, los mismos cinco
    # Los rechazos se registran como rechazos del núcleo, nunca como «sin efecto».
    assert all("CoreInvariantError" in reason for reason in data["refusals"].values())


def test_g4_y_la_lectura_de_al_lado_distingue_el_arribo_del_basal():
    data = mc.no_invariant_fixes_a_field_value()
    # `TD-1001`: antes dos entradas; `acs/acs_70f_left_main|spo2-6` se cayó por la misma causa que en `test_c3`.
    # La lectura de al lado sigue distinguiendo el arribo del basal, que es lo que la prueba protege.
    assert data["runs_whose_arrival_is_not_their_baseline"] == (
        "pulmonary_embolism/pulmonary_embolism_61m|spo2-6",)


# -- H · las trayectorias comparativas -----------------------------------------------------------------------------------

def test_h1_las_cinco_trayectorias_estan_y_cada_una_declara_por_que():
    data = tr.review_package()
    assert len(data["patients"]) == 5
    for key, row in data["patients"].items():
        assert row["why_it_is_here"] != "no declarada", key
        assert row["minutes"] == 61, key
        assert row["status"] == mc.PROVISIONAL


def test_h2_las_vitales_son_las_mismas_bajo_las_dos_lecturas():
    """La honestidad de la comparación: elegir `K1` o `K3` no mueve una sola vital, porque nada ejecutable las lee."""
    data = tr.patient_trajectory("pulmonary_embolism", "pulmonary_embolism_33f")
    assert data["the_vitals_are_the_same_under_either_reading"] is True
    assert data["reaches_any_screen"] is False
    # Y la comparación se ve: en esta paciente las dos lecturas difieren en 60 de sus 61 minutos.
    assert data["minutes_the_two_readings_differ"] == 60
    assert data["largest_chosen_reading"] == 0.235599147
    assert data["largest_discarded_reading"] == 0.139601094


def test_h3_el_edema_no_separa_las_dos_lecturas_en_ninguno_de_sus_minutos():
    data = tr.patient_trajectory("pulmonary_edema", "pulmonary_edema_58m")
    assert data["minutes_the_two_readings_differ"] == 0
    assert data["largest_chosen_reading"] == data["largest_discarded_reading"] == 0.061813268


def test_h4_en_la_familia_con_autoridad_viva_la_lectura_de_hoy_es_la_mayor_de_las_tres():
    data = tr.review_package()
    assert data["patients_where_the_reading_of_today_is_the_largest"] == ("gi_bleed/gi_bleed_57m",
                                                                          "gi_bleed/gi_bleed_72f")
    row = tr.patient_trajectory("gi_bleed", "gi_bleed_57m")
    assert row["largest_chosen_reading"] == row["largest_discarded_reading"] == 0.0
    assert row["largest_reading_of_today"] == 0.184703251


def test_h5_la_escalera_se_lee_del_castellano_ya_aprobado_y_no_se_inventa():
    import language

    assert tr.LADDER == ("Alert", "Drowsy", "Obtunded", "Unresponsive")
    assert [tr.ladder_word(level) for level in range(4)] == [
        language.OBSERVED_VALUES_ES[word] for word in tr.LADDER]
    assert tr.ladder_word(0) == "Alerta" and tr.ladder_word(3) == "Sin respuesta"
    with pytest.raises(tr.NotPartOfThisReview):
        tr.ladder_word(4)


def test_h6_la_trayectoria_se_lee_como_un_paciente():
    lines = tr.patient_lines("pulmonary_embolism", "pulmonary_embolism_61m")
    assert any("PAM" in line and "SpO2" in line and "relleno" in line for line in lines)
    assert any("Somnoliento" in line for line in lines)
    assert lines[-1].startswith("  → la pantalla muestra")
    assert "Ninguna de las dos llega a ninguna pantalla." in lines[-1]


def test_h7_el_gradiente_regional_se_lee_con_sus_vitales_y_con_su_advertencia():
    lines = tr.regional_lines()
    assert any("NO son comparables en nivel" in line for line in lines)
    for position in tr.REGIONAL_POSITIONS:
        data = tr.regional_trajectory("gi_bleed_57m", position)
        assert data["minutes"] == 121
        assert data["rows"][0]["al_lecho_constante"] == 0.75
        assert data["rows"][0]["al_lecho_elegido"] == 1.0
    with pytest.raises(tr.NotPartOfThisReview):
        tr.regional_trajectory("gi_bleed_57m", "halfway")


def test_h8_el_paquete_no_esta_revisado_por_nadie():
    data = tr.review_package()
    assert data["reviewed_by_faculty"] is False
    assert tr.REVIEWED_BY_FACULTY is False


# -- I · lo que este ciclo NO hizo ----------------------------------------------------------------------------------------

def test_i1_nada_elegido_fuera_de_lo_declarado_y_nada_aprobado():
    assert mc.CLINICALLY_APPROVED is False
    assert mc.FACULTY_REVIEWED is False
    assert mc.EDITS_THE_CORE is False
    assert mc.AMENDMENT_6_OPENED is False
    assert mc.GRANT_EDITED is False
    assert mc.REACHES_ANY_SCREEN is False
    assert mc.CHOSEN_WITNESS is None
    assert mc.CHOSEN_COMPOSITION_RULE is None


def test_i2_la_autoridad_en_tiempo_de_ejecucion_sigue_apagada():
    import runtime_shadow as rs

    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_i3_los_seis_perfiles_publicados_siguen_identicos_campo_a_campo():
    """Después de correr el ciclo entero -- que hace copias locales de la reserva y de los testigos -- ningún perfil
    publicado se movió."""
    import runtime_shadow_families as rsf

    before = {family: dataclasses.asdict(adapter.profile("upper"))  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680
              for family, adapter in sorted(rsf.ADAPTERS.items())}
    mc.measure()
    tr.review_package()
    after = {family: dataclasses.asdict(adapter.profile("upper"))  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680
             for family, adapter in sorted(rsf.ADAPTERS.items())}
    assert before == after
    assert len(before) == 6


def test_i4_la_trayectoria_observable_de_las_quince_corridas_no_se_movio():
    from clinical_core import derived as dv

    data = mc.nothing_was_written()
    assert len(data["runs_whose_observable_was_recomputed"]) == 15   # `TD-1001`: 10 -> 15 corridas certificadas
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id)
        if opened is None:
            continue
        runner, trajectory = opened
        now = tuple(tuple(dv.derive(state, runner.anchors, runner.profile).to_dict().get(name)
                          for name in pd.mm.OBSERVABLE)
                    for state in trajectory.states)
        assert data["observable"][f"{family}/{case_id}"] == now


def test_i5_la_rampa_sigue_sin_vivir_en_el_nucleo():
    """La elección cambia una lectura candidata que ninguna capa ejecutable lee. Se comprueba por búsqueda."""
    data = pd.the_ramp_is_not_executable()
    assert data["core_modules_that_name_it"] == ()
    assert data["verdict"] == pd.NOT_EXECUTABLE


def test_i6_el_informe_se_imprime_sin_elegir_nada():
    text = mc.report()
    assert "MECH-D1 elegida" in text
    assert mc.PROVISIONAL in text
    assert "0 violación(es)" in text
    assert "None --" in text          # la regla de composición, sin elegir, dicha en el informe


def test_i7_cada_cifra_publicada_se_recalcula():
    """El contrato de este repositorio: `MEASURED` no se escribe a mano donde el módulo puede calcularla."""
    measured = mc.MEASURED
    sensitivity = mc.choice_sensitivity()
    partition = mc.the_partition_is_exact()
    decomposition = mc.insult_decomposition()
    multifactor = mc.multifactor_consciousness()
    composition = mc.why_the_composition_rule_stays_open()
    regional = mc.regional_choice()
    invariants = mc.invariants()

    assert measured["mech_d1"]["chosen"] == mc.CHOSEN_RAMP_EXTRACTION_OWNER
    assert measured["mech_d1"]["witness_crosses"] == len(sensitivity["witness_crosses"])
    assert measured["mech_d1"]["distinct_verdicts_across_the_crosses"] == len(sensitivity["distinct_verdicts"])
    assert measured["mech_d1"]["runs_where_the_two_differ"] == len(sensitivity["distinct_verdicts"][0])
    assert measured["partition"]["minutes"] == partition["totals"]["minutes"]
    assert measured["partition"]["minutes_required_over_reserve"] == partition["totals"]["required_over_reserve"]
    assert measured["partition"]["disagreements"] == partition["totals"]["disagreements"]
    assert measured["partition"]["minutes_the_published_reading_double_counts"] == partition["totals"][
        "published_over_k1"]
    assert measured["partition"]["runs_where_it_double_counts"] == len(
        partition["runs_where_the_published_reading_double_counts"])
    assert measured["interaction"]["supra_additive_minutes"] == decomposition["totals"]["supra_additive"]
    assert measured["interaction"]["sub_additive_minutes"] == decomposition["totals"]["sub_additive"]
    assert measured["interaction"]["runs_with_both_limbs_positive"] == len(
        decomposition["runs_where_both_limbs_are_positive"])
    assert measured["prior_state"]["runs_whose_arrival_is_not_their_baseline"] == mc.\
        the_arrival_is_not_always_the_baseline()["count"]
    assert measured["multifactor"]["signals_the_core_declares"] == len(multifactor["signals_the_core_declares"])
    assert measured["multifactor"]["runs_with_a_level_and_no_deficit_signal"] == len(
        multifactor["runs_with_a_level_and_no_deficit_signal"])
    assert measured["multifactor"]["runs_with_a_deficit_signal_and_no_level"] == len(
        multifactor["runs_with_a_deficit_signal_and_no_level"])
    assert measured["composition_rule"]["chosen"] is composition["chosen_composition_rule"]
    assert measured["composition_rule"]["runs_where_the_convective_limb_is_silent"] == len(composition["per_case"])
    assert measured["composition_rule"][
        "runs_where_worst_of_both_overshoots_the_core_by_more_than_one_category"] == len(
        composition["runs_where_worst_of_both_overshoots_the_core_by_more_than_one_category"])
    assert measured["regional"]["published_numbers_reproduced"] == tuple(
        regional["reproduces_the_published_numbers"][position] for position in ("lower", "midpoint", "upper"))
    assert measured["regional"]["chosen_combination"] == tuple(
        regional["combinations"]["base=0.0|RELATIVE"]["relative_loss"][position]
        for position in ("lower", "midpoint", "upper"))
    assert measured["slot"]["families_with_the_reader_unset"] == len(
        mc.the_vasodilatory_slot()["reader_gain_per_family"])
    assert measured["invariants"]["common_mechanism"] == invariants["common_mechanism_count"]
    assert measured["invariants"]["disease_specific"] == invariants["disease_specific_count"]
    assert measured["invariants"]["violations"] == len(invariants["violations"])


def test_f8_y_el_orden_tambien_se_sostiene_en_el_segundo_caso():
    """La elección no se mide sobre un solo paciente: el segundo caso de la familia ordena igual."""
    data = mc.regional_choice("gi_bleed_72f")
    chosen = data["combinations"]["base=0.0|RELATIVE"]["relative_loss"]
    assert (chosen["lower"], chosen["midpoint"], chosen["upper"]) == (19.77, 18.83, 18.35)
    assert data["verdict"] == mc.THE_ORDER_SURVIVES
