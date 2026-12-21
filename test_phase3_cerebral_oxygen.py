"""Enmienda 5 · FD-A5-04: lo que la separación en capas de la disponibilidad cerebral mide, con sus cifras.

Lo que protege: que las siete capas estén separadas y ninguna derivada de otra; que la normalización al arribo se vea
por el retraso que introduce, en minutos; que las aproximaciones del cálculo de entrega estén cuantificadas; que no
exista atajo de SpO2 a categoría; y que ningún corte del núcleo se mueva.

Lo que NO protege: ninguna magnitud está elegida ni calibrada, ninguna regla adoptada, y nada de esto escribe el
`consciousness_level` de nadie ni toca `clinical_core/`.
"""
from __future__ import annotations

import dataclasses

import pytest

import runtime_shadow_evidence as _lineage
import test_core_bidirectional_consciousness as bidirectional
import test_core_cerebral_oxygen as cerebral
import test_gi_consciousness_candidate as consciousness


@pytest.fixture(autouse=True)
def _lineage_gate():
    """El portón del linaje, como FIXTURE y no como `pytestmark`.

    Las marcas de salto se evalúan ANTES de que la vista previa de certificación instale su parche de sesión, así que
    un `skipif` de módulo se salta incluso con la vista previa puesta y estas veinte mediciones no se comprobaban.
    Con fixture CORREN con `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 ... -p
    test_core_certification_preview` y se SALTAN sin ella, que es la garantía que la marca quería dar.
    """
    if not _lineage.core_lineage_ok():
        pytest.skip("the lineage gate refuses the active core, which is the declared state of an amendment under "
                    "certification and not a defect: run with MRS_CORE_CERTIFICATION_PREVIEW and the preview plugin")

_TRAJECTORY = None


def neutral():
    """El arribo neutro sintético, llegado con FiO2 1,0: retirárselo es la causa respiratoria de FD-A5-04 y nada más."""
    from clinical_core import Anchors
    from clinical_core import derived as dv
    from clinical_core.bands import ARRIVAL
    anchors = Anchors(**{**ARRIVAL, "fio2": 1.0, "declared": {}})
    profile = consciousness.with_consciousness(dv.DEFAULT_PROFILE)
    return dv.arrival_state(anchors), anchors, profile


def room_air():
    """El mismo paciente con el oxígeno retirado: SpO2 97 -> 73,3."""
    state, anchors, profile = neutral()
    return dataclasses.replace(state, fio2=0.21), anchors, profile


def trajectory():
    """La hemorragia digestiva con rescate tardío, una sola vez por sesión (301 minutos del motor)."""
    global _TRAJECTORY
    if _TRAJECTORY is None:
        _TRAJECTORY = bidirectional.late_rescue_states()
    return _TRAJECTORY


# -- A. qué es, y qué no se hizo -------------------------------------------------------------------------------------
def test_a1_declara_siete_capas_tres_referencias_y_nada_elegido():
    said = cerebral.statement()
    assert len(said["layers"]) == 7 and set(said["layers"]) == set(cerebral.LAYERS)
    assert set(said["references"]) == {"PHYSIOLOGICAL_BASELINE", "ENCOUNTER_ARRIVAL", "SIMULATION_COURSE"}
    # La consciencia del núcleo lee UNA de las tres, y es la del medio: ése es el hallazgo, declarado.
    assert said["read_by_core_consciousness"] == ["ENCOUNTER_ARRIVAL"]
    # Nada elegido, nada aprobado, ningún corte movido, ningún archivo del núcleo tocado.
    assert said["chosen_witness"] is None and said["approved_magnitude"] is None
    assert said["chosen_reserve_rule"] is None and said["chosen_composition_rule"] is None
    assert said["chosen_diffusive_variant"] is None
    assert said["moves_any_core_threshold"] is False
    assert said["edits_the_core"] is False and said["writes_the_core_level"] is False
    assert said["clinically_approved"] is False


def test_a2_el_atajo_de_spo2_a_categoria_falla_cerrado():
    with pytest.raises(cerebral.NotPartOfThisCandidate):
        cerebral.category_from_spo2(73.3)
    # Y un testigo que no existe también falla cerrado, en cada región.
    state, anchors, profile = room_air()
    for call in (lambda: cerebral.ramp_in_both_references(state, anchors, profile, witness="MEDIUM"),
                 lambda: cerebral.dissolved_oxygen_effect(state, anchors, profile, arrival_pao2="GUESS"),
                 lambda: cerebral.measurement_bias_effect(state, anchors, profile, witness="SOME"),
                 lambda: cerebral.cerebral_flow_fraction(90.0, witness="SOME"),
                 lambda: cerebral.hypoxic_vasodilation(40.0, witness="SOME"),
                 lambda: cerebral.available_hypoxic_gain(1.0, 1.5, rule="AVERAGE"),
                 lambda: cerebral.cerebral_burden(state, anchors, profile, rule="AVERAGE"),
                 lambda: cerebral.cerebral_burden(state, anchors, profile, variant="TISSUE")):
        with pytest.raises(cerebral.NotPartOfThisCandidate):
            call()


# -- B. L1: la normalización al arribo y el déficit preexistente -------------------------------------------------------
def test_b1_el_arribo_vale_uno_por_definicion_y_tapa_el_deficit_declarado():
    states, anchors, profile = trajectory()
    reading = cerebral.systemic_delivery(states[0], anchors, profile)
    # El caso real declara que llega con el 85 % de SU entrega normal...
    assert reading["arrival_delivery_ratio"] == 0.85
    assert reading["pre_existing_deficit"] == 0.15
    # ...y la coordenada que la consciencia lee vale 1,0 exacto en ese mismo estado.
    assert reading["arrival_referenced"] == 1.0
    assert reading["baseline_referenced"] == 0.85
    assert reading["hides_a_pre_existing_deficit"] is True
    assert reading["read_by_core_consciousness"] == "arrival_referenced"
    # La rampa, con sus cortes intactos, vale cero en las dos lecturas del arribo: el déficit previo no es visible
    # ni siquiera leyendo el índice absoluto, porque 0,85 sigue por encima de 0,75.
    both = cerebral.ramp_in_both_references(states[0], anchors, profile)
    assert both["failure_arrival_referenced"] == 0.0 and both["failure_baseline_referenced"] == 0.0


def test_b2_la_normalizacion_retrasa_el_inicio_casi_una_hora_en_los_tres_testigos():
    states, anchors, profile = trajectory()
    measured = {w: cerebral.onset_minute(states, anchors, profile, witness=w)
                for w in ("LOW", "CENTER_REFERENCE", "HIGH")}
    assert measured["CENTER_REFERENCE"]["arrival_referenced"] == 87
    assert measured["CENTER_REFERENCE"]["baseline_referenced"] == 40
    assert measured["CENTER_REFERENCE"]["delay_minutes"] == 47
    assert measured["LOW"]["delay_minutes"] == 46 and measured["HIGH"]["delay_minutes"] == 49
    # El retraso no es un artefacto de un testigo: existe en los tres y siempre en el mismo sentido.
    for witness, row in measured.items():
        assert row["baseline_referenced"] < row["arrival_referenced"], witness
        assert row["delay_minutes"] >= 46


# -- C. las aproximaciones del cálculo de entrega ---------------------------------------------------------------------
def test_c1_el_producto_de_tres_cocientes_no_es_una_aproximacion_del_contenido_ligado():
    said = cerebral.statement()["delivery_approximations"]
    assert said["product_of_three_ratios"]["verdict"] == "NOT_AN_APPROXIMATION"
    # Y se comprueba: el contenido ligado es proporcional a Hb x SaO2, así que su cociente ES el producto.
    bound_ratio = (cerebral.arterial_content(6.7, 73.3, 0.0, dissolved=False)
                   / cerebral.arterial_content(13.0, 97.0, 0.0, dissolved=False))
    assert round(bound_ratio - (6.7 / 13.0) * (73.3 / 97.0), 12) == 0.0


def test_c2_el_oxigeno_disuelto_omitido_es_material_y_crece_con_la_fio2():
    state, anchors, profile = room_air()
    # Con la PaO2 latente que la propia ODC del núcleo implica: la entrega baja de 0,755670 a 0,750321.
    latent = cerebral.dissolved_oxygen_effect(state, anchors, profile, arrival_pao2="CORE_LATENT")
    assert latent["bound_only_ratio"] == 0.75567
    assert latent["with_dissolved_ratio"] == 0.750321
    assert latent["core_overstates_content_by"] == 0.005349
    # Con la PaO2 que un paciente realmente con FiO2 1,0 tendría —que el núcleo no puede devolver porque su SpO2 ya
    # está en la meseta— el error es diez veces mayor y la entrega cae por debajo del corte central.
    high = cerebral.dissolved_oxygen_effect(state, anchors, profile, arrival_pao2="CLINICAL_HIGH")
    assert high["with_dissolved_ratio"] == 0.68715
    assert high["core_overstates_content_by"] == 0.06852
    assert high["dissolved_share_at_arrival"] == 0.099161
    assert high["with_dissolved_ratio"] < 0.75 < latent["with_dissolved_ratio"] + 0.0005
    # Y el núcleo declara él mismo por qué la primera lectura es la que es.
    assert cerebral.DELIVERY_APPROXIMATIONS["odc_plateau_identifiability"][1] == "LIMITS_THIS_MEASUREMENT"


def test_c3_spo2_no_es_sao2_y_el_sesgo_sobreestima_la_entrega():
    state, anchors, profile = room_air()
    rows = {w: cerebral.measurement_bias_effect(state, anchors, profile, witness=w)
            for w in cerebral.MEASUREMENT_BIAS_WITNESSES}
    assert rows["LOW"]["delivery_overstated_by"] == 0.0          # el pulsioxímetro perfecto que el núcleo supone
    assert rows["CENTER_REFERENCE"]["delivery_overstated_by"] == 0.030928
    assert rows["HIGH"]["delivery_overstated_by"] == 0.061856
    # Con el testigo central la entrega real ya está por debajo del corte central de la rampa, sin mover el corte.
    assert rows["CENTER_REFERENCE"]["delivery_if_biased"] < 0.75 < rows["CENTER_REFERENCE"]["delivery_as_measured"]


# -- D. el hallazgo, reproducido y acotado -----------------------------------------------------------------------------
def test_d1_fd_a5_04_se_reproduce_exacto_y_depende_del_testigo():
    state, anchors, profile = room_air()
    rows = {w: cerebral.ramp_in_both_references(state, anchors, profile, witness=w)
            for w in ("LOW", "CENTER_REFERENCE", "HIGH")}
    assert rows["CENTER_REFERENCE"]["arrival_referenced"] == 0.75567        # la entrega del hallazgo, exacta
    assert rows["CENTER_REFERENCE"]["failure_arrival_referenced"] == 0.0    # y la carga en cero, exacta
    assert rows["LOW"]["failure_arrival_referenced"] == 0.0
    # Pero en el testigo alto de la MISMA región la carga NO es cero: el hallazgo se midió en el central.
    assert rows["HIGH"]["failure_arrival_referenced"] == 0.17732
    # El margen del hallazgo, dicho con su número: la entrega quedó 0,00567 por encima del corte.
    assert round(0.75567 - rows["CENTER_REFERENCE"]["normal_bound"], 6) == 0.00567
    # Aquí no hay normalización que valga: este paciente llega con arrival_delivery_ratio 1,0, así que las dos
    # referencias coinciden y el hallazgo NO es un problema de normalización.
    assert rows["CENTER_REFERENCE"]["arrival_referenced"] == rows["CENTER_REFERENCE"]["baseline_referenced"]


def test_d2_el_nucleo_se_contradice_a_si_mismo_sobre_el_mismo_estado():
    """La raíz medida: dos lecturas del mismo oxígeno en el mismo núcleo, y sólo una llega a la consciencia."""
    state, anchors, profile = room_air()
    ramp = cerebral.ramp_in_both_references(state, anchors, profile)["failure_arrival_referenced"]
    balance = cerebral.compensatory_and_demand(state, anchors, profile)
    assert ramp == 0.0                                   # la rampa de consciencia: no hay déficit
    assert balance["deficit_fraction_of_demand"] == 0.24433   # el balance de oxígeno: falta el 24,4 % de la demanda
    assert balance["core_consciousness_reads_this"] is False


# -- E. la capa cerebral: convección, difusión y la reserva compartida ---------------------------------------------------
def test_e1_la_entrega_cerebral_convectiva_no_es_monotona_en_la_saturacion():
    """Un resultado que no se tapa: desaturar al paciente autorregulado SUBE su entrega cerebral convectiva."""
    state, anchors, profile = room_air()
    for rule in cerebral.VASODILATORY_RESERVE_RULES:
        row = cerebral.desaturation_monotonicity(state, anchors, profile, reserve_rule=rule)
        assert row["monotone_non_increasing"] is False, rule
        assert row["worst_rise"] == 0.072948
    # Con la PAM en el plató, la vasodilatación hipóxica (1,4946) supera la caída de contenido (0,7503).
    reading = cerebral.cerebral_availability(state, anchors, profile, reserve_rule=cerebral.PRODUCT)
    assert reading["pressure_dependent_flow"] == 1.0
    assert reading["hypoxic_vasodilation"] == 1.49462
    assert reading["arterial_content_relative"] == 0.750321
    assert reading["cerebral_availability"] == 1.121445
    # Y está declarado como lo que es: el motivo de que la hipoxemia necesite una lectura difusiva.
    assert "DIFUSIVO" in cerebral.CONVECTIVE_LIMIT


def test_e2_las_tres_reglas_de_reserva_vasodilatadora_se_separan_en_el_paciente_en_shock():
    states, anchors, profile = trajectory()
    rows = {rule: cerebral.desaturation_monotonicity(states[120], anchors, profile, reserve_rule=rule)
            for rule in cerebral.VASODILATORY_RESERVE_RULES}
    # Contar la reserva dos veces (PRODUCT) es lo peor; repartirla la mejora; agotarla bajo el límite la arregla.
    assert rows[cerebral.PRODUCT]["worst_rise"] == 0.051693
    assert rows[cerebral.GRADED_SHARED_RESERVE]["worst_rise"] == 0.029551
    assert rows[cerebral.EXHAUSTED_BELOW_LIMIT]["monotone_non_increasing"] is True
    assert cerebral.CHOSEN_RESERVE_RULE is None


def test_e3_la_lectura_difusiva_de_extremo_capilar_lee_cero_en_el_basal_y_baja_siempre():
    state, anchors, profile = neutral()
    # Lee 0 en el basal del propio paciente, por construcción y no por elección de un corte.
    at_baseline = cerebral.diffusive_shortfall_end_capillary(state, anchors, profile)
    assert at_baseline["diffusive_shortfall"] == 0.0
    assert at_baseline["end_capillary_saturation"] == 72.0
    assert at_baseline["end_capillary_pao2"] == at_baseline["baseline_end_capillary_pao2"] == 37.9104
    assert at_baseline["anchored_to"] == cerebral.PHYSIOLOGICAL_BASELINE
    # Y es monótona no decreciente al desaturar, en los dos pacientes: ningún flujo la compensa.
    states, ganchors, gprofile = trajectory()
    for label, (st, an, pf) in (("neutral", (state, anchors, profile)),
                                ("gi_120", (states[120], ganchors, gprofile))):
        values = [cerebral.diffusive_shortfall_end_capillary(st, an, pf, saturation=s)["diffusive_shortfall"]
                  for s in cerebral.DESATURATION_PROBE]
        assert all(b >= a for a, b in zip(values, values[1:])), label


def test_e4_la_misma_saturacion_pesa_distinto_en_cada_paciente_solo_en_la_variante_que_lee_el_flujo():
    """Lo que impide el mapa automático de SpO2 a categoría, con los dos números al lado."""
    neutral_state, nanchors, nprofile = room_air()
    states, ganchors, gprofile = trajectory()
    arterial = {"neutral": cerebral.cerebral_burden(neutral_state, nanchors, nprofile,
                                                    variant=cerebral.ARTERIAL_PO2),
                "gi": cerebral.cerebral_burden(states[120], ganchors, gprofile, saturation=73.3,
                                               variant=cerebral.ARTERIAL_PO2)}
    capillary = {"neutral": cerebral.cerebral_burden(neutral_state, nanchors, nprofile,
                                                     variant=cerebral.END_CAPILLARY_PO2),
                 "gi": cerebral.cerebral_burden(states[120], ganchors, gprofile, saturation=73.3,
                                                variant=cerebral.END_CAPILLARY_PO2)}
    # La variante arterial da el MISMO número a los dos: eso es el mapa automático que el mandato prohíbe.
    assert (arterial["neutral"]["parts"][cerebral.DIFFUSIVE]
            == arterial["gi"]["parts"][cerebral.DIFFUSIVE] == 0.605657)
    # La de extremo capilar los separa, y la categoría con ellos: 2 contra 3.
    assert capillary["neutral"]["parts"][cerebral.DIFFUSIVE] == 0.655189
    assert capillary["gi"]["parts"][cerebral.DIFFUSIVE] == 1.0
    assert cerebral.observable_level(capillary["neutral"]["cerebral_burden"]) == 2
    assert cerebral.observable_level(capillary["gi"]["cerebral_burden"]) == 3
    # Y ve al paciente en shock SIN desaturarlo, que es lo que la variante arterial no puede hacer.
    shocked = cerebral.diffusive_shortfall_end_capillary(states[120], ganchors, gprofile)
    assert shocked["arterial_saturation"] == 97.0 and shocked["diffusive_shortfall"] == 0.560233
    assert shocked["extraction_points"] == 44.5184


def test_e5_la_regla_de_composicion_resuelve_el_hallazgo_sin_mover_ningun_corte():
    state, anchors, profile = room_air()
    rows = {rule: cerebral.cerebral_burden(state, anchors, profile, rule=rule,
                                           variant=cerebral.END_CAPILLARY_PO2)
            for rule in cerebral.CEREBRAL_COMPOSITION_RULES}
    # La parte convectiva sigue valiendo CERO con los cortes de la Enmienda 2 intactos, en las tres reglas.
    for rule, row in rows.items():
        assert row["parts"][cerebral.CONVECTIVE] == 0.0, rule
        assert row["moves_any_core_threshold"] is False
    # Lo que cambia el resultado es qué se lee, no dónde está el corte.
    assert rows[cerebral.CONVECTIVE_ONLY]["cerebral_burden"] == 0.0
    assert rows[cerebral.BOTH_REQUIRED]["cerebral_burden"] == 0.0
    assert rows[cerebral.WORST_OF_BOTH]["cerebral_burden"] == 0.655189
    assert cerebral.observable_level(rows[cerebral.WORST_OF_BOTH]["cerebral_burden"]) == 2
    assert cerebral.observable_level(rows[cerebral.CONVECTIVE_ONLY]["cerebral_burden"]) == 0
    assert cerebral.CHOSEN_COMPOSITION_RULE is None


# -- F. L4 y L5: lo que existe en el núcleo y no está ejercitado ---------------------------------------------------------
def test_f1_ni_la_reserva_de_extraccion_ni_la_demanda_se_mueven_en_las_familias_migradas():
    states, anchors, profile = trajectory()
    rows = [cerebral.compensatory_and_demand(states[m], anchors, profile) for m in (0, 60, 120, 180, 300)]
    for row in rows:
        # La reserva por omisión es 1,0 y el propio núcleo dice que no es un valor fisiológico: con 1 la entrega
        # normal y la crítica coinciden, así que NO hay capacidad compensatoria modelada.
        assert row["extraction_reserve"] == 1.0 and row["reserve_models_compensation"] is False
        assert row["critical_delivery"] == 1.0
        # Y ningún modificador mueve la demanda de su basal en toda la trayectoria.
        assert row["demand_moved_from_baseline"] == 0.0
    # El déficit del minuto 120 contra la demanda es del 43,8 %, leído contra el BASAL y no contra el arribo.
    assert rows[2]["deficit_fraction_of_demand"] == 0.438435
    assert rows[2]["delivery_index"] == 0.561565


# -- G. L6: la duración, dentro y antes del encuentro ----------------------------------------------------------------------
def test_g1_la_memoria_separa_un_instante_profundo_de_una_agresion_sostenida():
    deep = cerebral.insult_duration([1.0] + [0.0] * 20)
    sustained = cerebral.insult_duration([0.30] * 21)
    assert deep["signal_peak"] == 1.0 and sustained["signal_peak"] == 0.3
    # El instante profundo pica más alto y se limpia; la sostenida pica menos y se queda.
    assert deep["burden_peak"] > sustained["burden_peak"]
    assert deep["burden_final"] < sustained["burden_final"]
    assert deep["tau_rise"] == 1.65 and deep["tau_clear"] == 8.5     # las constantes son las de la Enmienda 2


def test_g2_el_encuentro_empieza_con_una_deuda_ya_integrada_que_la_consciencia_no_lee():
    _, anchors, _ = trajectory()
    row = cerebral.pre_arrival_insult(anchors)
    assert row["arrival_oxygen_debt_index_minutes"] == 120.0
    assert row["arrival_lactate_excess_mmol_l"] == 3.4
    assert row["accrued_before_the_encounter"] is True
    assert row["read_by_core_consciousness"] is False


# -- H. la atribución logarítmica: exacta, y aun así no identifica el mecanismo -----------------------------------------
def test_h1_el_reparto_del_flujo_es_exacto_y_en_la_hemorragia_es_todo_precarga():
    states, anchors, profile = trajectory()
    row = cerebral.flow_attribution(states[120], anchors, profile)
    assert row["product_reproduces_output"] is True        # el producto de los cuatro factores ES el gasto
    assert row["factors"]["PUMP"] == 1.0 and row["factors"]["RHYTHM"] == 1.0 and row["factors"]["AFTERLOAD"] == 1.0
    assert row["share"]["PRELOAD"] == 1.0
    # Medido, no supuesto: en ESTE caso el déficit de flujo es íntegramente precarga porque los otros tres factores
    # valen 1, y el candidato igualmente se niega a llamarlo una causa demostrada.
    assert row["identifies_the_mechanism"] is False
    assert row["attribution_is"] == "MATHEMATICAL_CONTRIBUTION_NOT_DEMONSTRATED_PHYSIOLOGICAL_CAUSATION"


def test_h2_una_caida_de_flujo_no_identifica_hipovolemia_porque_la_bomba_la_reproduce_exacta():
    state, anchors, profile = neutral()
    row = cerebral.equifinality_of_flow(state, anchors, profile)
    assert row["hypovolaemic_output_rel"] == row["pump_output_rel"] == 0.728751
    assert row["pump_factor_that_matches"] == 0.728751
    assert row["hypovolaemic_delivery"] == row["pump_delivery"] == 0.728751
    assert row["indistinguishable_in_the_flow_factor"] is True
    # Y el tono es un tercer mecanismo del MISMO factor: baja el gasto mientras SUBE la presión.
    toned = dataclasses.replace(state, T=1.5)
    from clinical_core import derived as dv
    output_rel, pressure_rel, _, _ = dv._perfusion(toned, anchors, profile)
    assert round(output_rel, 6) == 0.869565 and round(pressure_rel, 6) == 1.304348


# -- I. la lectura entera -------------------------------------------------------------------------------------------
def test_i1_las_siete_capas_se_leen_de_una_vez_y_cada_una_trae_su_numero():
    states, anchors, profile = trajectory()
    reading = cerebral.layered_reading(states[120], anchors, profile)
    assert set(reading) == set(cerebral.LAYERS) | {"candidate"}
    assert reading[cerebral.SYSTEMIC_DELIVERY]["baseline_referenced"] == 0.561565
    assert reading[cerebral.REGIONAL_DISTRIBUTION]["nutritive_fraction"] == 1.0   # el tono no se movió en este minuto
    assert reading[cerebral.CEREBRAL_AVAILABILITY]["map"] == 43.7849
    assert reading[cerebral.COMPENSATORY_RESERVE]["extraction_reserve"] == 1.0
    assert reading[cerebral.METABOLIC_DEMAND]["demand_index"] == 1.0
    assert reading[cerebral.INSULT_DURATION]["arrival_oxygen_debt_index_minutes"] == 120.0
    assert reading[cerebral.OBSERVABLE_MANIFESTATION]["derived_once_at_the_end"] is True
    # Las dos capas del balance son dos, y no la misma lectura repetida.
    assert reading[cerebral.COMPENSATORY_RESERVE] != reading[cerebral.METABOLIC_DEMAND]
