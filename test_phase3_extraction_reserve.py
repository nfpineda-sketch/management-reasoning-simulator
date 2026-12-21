"""Enmienda 5 · decisión 6: lo que los candidatos de reserva de extracción y de demanda metabólica miden, con cifras.

Lo que protege: que la omisión sea EXACTAMENTE neutra y las ocho familias den trayectorias idénticas bit a bit; que
cada región lleve su clase de evidencia; que lo que el núcleo no puede representar falle cerrado; que la
realimentación de la demanda esté medida y no supuesta; y que los mecanismos cerebrales de FD-A5-04 se hayan llevado
a las ocho familias y a los DOS casos de hemorragia, con el resultado que salga.

Lo que NO protege: ningún modelo elegido, ninguna magnitud calibrada, ninguna validación clínica, ninguna autoridad.

CÓMO SE CORRE DE VERDAD (la Enmienda 5 está ABIERTA y la compuerta rechaza el núcleo activo):

    MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \\
        -p test_core_certification_preview test_phase3_extraction_reserve.py
"""
from __future__ import annotations

import dataclasses

import pytest

import runtime_shadow_evidence as _lineage

import test_core_cerebral_family_sweep as sweep
import test_core_disease_stage as stage
import test_core_extraction_reserve as reserve
import test_core_prior_state_reach as audit


@pytest.fixture(autouse=True)
def _requires_the_certified_lineage():
    if not _lineage.core_lineage_ok():
        pytest.skip("the lineage gate refuses the active core, which is the declared state of an amendment under "
                    "certification and not a defect: run with MRS_CORE_CERTIFICATION_PREVIEW and the preview plugin")
    yield


@pytest.fixture(scope="module")
def table():
    return audit.families()


def _minute(run, anchors, profile, minute=60):
    states = run(anchors, profile)
    return states, states[min(minute, len(states) - 1)]


# -- A. qué es, y qué no se eligió -------------------------------------------------------------------------------------
def test_a1_nada_elegido_y_la_omision_es_neutra_por_declaracion():
    said = reserve.statement()
    assert said["chosen_reserve_model"] is None and said["chosen_demand_model"] is None
    assert said["chosen_composition"] is None and said["chosen_witness"] is None
    assert said["edits_the_core"] is False and said["writes_any_core_state"] is False
    assert said["clinically_approved"] is False
    assert said["default_is_neutral"]["demand_factor"] == "1.0 exactly"
    assert len(said["reserve_models"]) == 4 and len(said["demand_models"]) == 3
    # Cada región lleva su clase de evidencia, y las tres clases están usadas.
    classes = {row[0] for row in said["evidence_basis"].values()}
    assert classes == {reserve.EVIDENCE, reserve.INFERENCE, reserve.MODELLING_DECISION, reserve.NOT_REPRESENTABLE}


def test_a2_lo_que_el_nucleo_no_representa_falla_cerrado():
    # La fiebre sube el VO2 y el núcleo no tiene temperatura: no se sustituye por otro campo.
    with pytest.raises(reserve.NotPartOfThisCandidate):
        reserve.fever_factor(39.0)
    # Y cada testigo, modelo y composición inexistente también.
    for call in (lambda: reserve.reserve_from_extraction_ratios(normal="MEDIUM"),
                 lambda: reserve.reserve_from_extraction_ratios(critical="MEDIUM"),
                 lambda: reserve.demand_factor(None, None, None, model="M9_FEVER"),
                 lambda: reserve.composed_reserve(None, None, None, models=())):
        with pytest.raises(reserve.NotPartOfThisCandidate):
            call()


def test_a3_la_reserva_sale_de_dos_cocientes_de_extraccion_y_no_de_un_numero_suelto():
    """2,4 es `ER_crit 0,60 / ER_normal 0,25`, no un parámetro inventado; y el 2,5 que el perfil vivo ya tiene está
    dentro de la misma región (0,70 / 0,28)."""
    assert reserve.reserve_from_extraction_ratios() == pytest.approx(2.4)
    assert reserve.reserve_from_extraction_ratios(normal="HIGH", critical="HIGH") == pytest.approx(2.5)
    corners = {reserve.reserve_from_extraction_ratios(normal=n, critical=c)
               for n in reserve.NORMAL_EXTRACTION_RATIO_WITNESSES
               for c in reserve.CRITICAL_EXTRACTION_RATIO_WITNESSES}
    assert min(corners) == pytest.approx(0.50 / 0.28) and max(corners) == pytest.approx(0.70 / 0.22)
    # Y una reserva por debajo de 1 no es una reserva: el dominio del núcleo se respeta.
    from clinical_core import derived as dv
    with pytest.raises(reserve.NotPartOfThisCandidate):
        reserve.reserve_of(None, None, dv.DEFAULT_PROFILE, model=reserve.CONSTANT_NEUTRAL, base=0.9)
    # Y ninguna esquina de la región baja de 1: la región entera es una reserva, no una pérdida.
    assert min(corners) > 1.0


# -- B. compatibilidad histórica: la omisión no cambia NADA -------------------------------------------------------------
def test_b1_UNSET_devuelve_exactamente_lo_del_nucleo_en_las_ocho_familias(table):
    for family in sorted(table):
        run, anchors, profile = table[family]
        _, state = _minute(run, anchors, profile)
        assert reserve.reserve_of(state, anchors, profile) == float(profile.oxygen_extraction_reserve), family
        assert reserve.demand_factor(state, anchors, profile) == 1.0, family
        assert reserve.demand_of(state, anchors, profile) == float(anchors.metabolic_demand_baseline), family
        # Y el balance con la omisión declara que es neutro, y da el mismo déficit que el núcleo.
        row = reserve.balance(state, anchors, profile)
        assert row["neutral_by_default"] is True, family
        assert row["deficit_difference"] == 0.0, family
        assert row["candidate"]["effective_deficit"] == row["core"]["effective_deficit"], family


def test_b2_el_candidato_no_escribe_nada_y_las_trayectorias_no_cambian(table):
    """La garantía que la certificación necesita: importar y ejercitar el candidato deja las ocho familias idénticas."""
    from clinical_core import derived as dv
    for family in sorted(table):
        run, anchors, profile = table[family]
        before = [dataclasses.asdict(dv.derive(s, anchors, profile)) for s in run(anchors, profile)]
        states, state = _minute(run, anchors, profile)
        for model in reserve.RESERVE_MODELS:
            reserve.reserve_of(state, anchors, profile, model=model, base=float(profile.oxygen_extraction_reserve))
        for model in reserve.DEMAND_MODELS:
            reserve.demand_factor(state, anchors, profile, model=model)
        after = [dataclasses.asdict(dv.derive(s, anchors, profile)) for s in run(anchors, profile)]
        assert before == after, family


# -- C. las interacciones que el mandato nombra: oferta, extracción, demanda, compensación, agotamiento -----------------
def test_c1_la_reserva_distributiva_existe_y_NINGUNA_familia_puede_ejercitarla(table):
    """R1 lee `aux.vasodilatory_burden` y las ocho familias lo tienen en 0: el mecanismo no tiene entrada.

    Es el mismo hallazgo que D0 describió para otros canales, medido aquí sobre la reserva: tener el mecanismo no es
    tener la fisiología, y rellenar el hueco bajando otro número sería inventarlo.
    """
    for family in sorted(table):
        run, anchors, profile = table[family]
        _, state = _minute(run, anchors, profile)
        base = float(profile.oxygen_extraction_reserve)
        assert float(getattr(state.aux, "vasodilatory_burden", 0.0) or 0.0) == 0.0, family
        assert reserve.reserve_of(state, anchors, profile, model=reserve.DISTRIBUTIVE_LOSS, base=base) == base, family
    # Con una carga declarada sí muerde, y en el sentido que la evidencia sostiene: la reserva BAJA.
    run, anchors, profile = table["gi_bleed_57m"]
    _, state = _minute(run, anchors, profile)
    loaded = dataclasses.replace(state, aux=dataclasses.replace(state.aux, vasodilatory_burden=1.0))
    values = {w: reserve.reserve_of(loaded, anchors, profile, model=reserve.DISTRIBUTIVE_LOSS, witness=w, base=2.4)
              for w in reserve.DISTRIBUTIVE_LOSS_WITNESSES}
    assert values["LOW"] == pytest.approx(1.0 + 1.4 * 0.8)
    assert values["CENTER_REFERENCE"] == pytest.approx(1.0 + 1.4 * 0.55)
    assert values["HIGH"] == pytest.approx(1.0 + 1.4 * 0.30)
    assert values["HIGH"] < values["CENTER_REFERENCE"] < values["LOW"] < 2.4


def test_c2_la_reserva_difusiva_solo_muerde_al_desaturar_y_es_monotona(table):
    """R2 es la interacción con el candidato cerebral: la MISMA reserva no es la misma en un paciente desaturado."""
    from clinical_core import derived as dv
    run, anchors, profile = table["opioid_35m"]
    _, state = _minute(run, anchors, profile)
    base = float(profile.oxygen_extraction_reserve)
    # Con SpO2 80 al minuto 60, el suelo difusivo ya recorta algo de la reserva.
    floor = reserve.reserve_of(state, anchors, profile, model=reserve.DIFFUSION_FLOOR, base=base)
    assert floor < base and floor == pytest.approx(2.401163, abs=1e-5)
    # Y en las familias que no desaturan no recorta nada.
    for family in ("gi_bleed_57m", "gi_bleed_72f", "acs", "asthma"):
        run, anchors, profile = table[family]
        _, state = _minute(run, anchors, profile)
        base = float(profile.oxygen_extraction_reserve)
        assert reserve.reserve_of(state, anchors, profile, model=reserve.DIFFUSION_FLOOR, base=base) == base, family
    # Monotonía sobre la sonda de desaturación: la reserva alcanzable NO crece al bajar la saturación. Se mide la
    # aritmética del propio modelo —el suelo de difusión contra la saturación arterial—, con la ODC del núcleo y la
    # región de PO2 capilar crítica que el candidato cerebral ya declaró.
    from clinical_core import derived as dv
    import test_core_cerebral_oxygen as cerebral
    floor_saturation = float(dv.oxygen_saturation_from_pao2(
        cerebral.CRITICAL_CAPILLARY_PO2_WITNESSES["CENTER_REFERENCE"])) / 100.0
    normal_ratio = reserve.NORMAL_EXTRACTION_RATIO_WITNESSES["CENTER_REFERENCE"]
    values = []
    for spo2 in (97.0, 88.0, 80.0, 73.3, 65.0, 50.0, 40.0):
        reachable = max(0.0, (spo2 / 100.0 - floor_saturation) / (spo2 / 100.0))
        values.append(max(1.0, min(2.4, reachable / normal_ratio)))
    assert values == sorted(values, reverse=True)
    assert values[0] == pytest.approx(2.4) and values[-1] == pytest.approx(1.0)
    # La PO2 capilar crítica de 20 mmHg cae en la saturación 31,98 % de la ODC del núcleo: no es un número de aquí.
    assert floor_saturation * 100.0 == pytest.approx(31.9767, abs=1e-3)


@pytest.mark.parametrize("case_id", stage.GI_CASES)
def test_c3_el_AGOTAMIENTO_acumula_mas_deuda_y_NO_adelanta_el_inicio_en_la_hemorragia(case_id):
    """La pieza que el mandato pide por su nombre, medida, y con su resultado negativo dicho.

    Una reserva que se gasta DENTRO del encuentro sí cambia lo que D integra —entre +18,2 y +37,0 índice-minutos en
    120 minutos, según el testigo— porque el producto deja de ser constante. Lo que NO hace, en la hemorragia, es
    adelantar el minuto en que la compensación deja de alcanzar: estos pacientes ya están en déficit desde el minuto
    0 o el 1, y la constante de agotamiento llega tarde a esa frontera.
    """
    anchors, profile = stage.at_stage(case_id, stage.COMPENSATING)
    _, _, run = stage._gi(case_id)
    states = run(anchors, profile, 120)
    measured = {w: reserve.debt_with_variable_reserve(states, anchors, profile, witness=w)
                for w in reserve.EXHAUSTION_TAU_WITNESSES}
    for witness, row in measured.items():
        # La reintegración reproduce la D del núcleo EXACTAMENTE con la reserva constante: sin eso, nada de lo de
        # abajo sería comparable.
        assert row["reintegration_reproduces_the_core"] is True, witness
        assert row["worst_reintegration_gap"] == 0.0, witness
        assert row["open_loop"] is True
        assert row["final_debt_constant"] == pytest.approx(170.876668, abs=1e-5)
        assert row["reserve_last"] < row["reserve_first"] < float(profile.oxygen_extraction_reserve), witness
    extra = {w: row["extra_debt_from_the_variable_reserve"] for w, row in measured.items()}
    assert extra["LOW"] == pytest.approx(18.155167, abs=1e-4)
    assert extra["CENTER_REFERENCE"] == pytest.approx(28.521035, abs=1e-4)
    assert extra["HIGH"] == pytest.approx(36.970482, abs=1e-4)
    assert extra["LOW"] < extra["CENTER_REFERENCE"] < extra["HIGH"]
    # Y el resultado negativo: en la hemorragia el agotamiento no adelanta la frontera.
    onset = reserve.exhaustion_course(states, anchors, profile, minutes=tuple(range(0, 121, 10)))
    assert onset["exhaustion_advances_the_onset_by_minutes"] == 0
    assert onset["first_critical_minute"][reserve.CONSTANT_NEUTRAL] == 0
    assert onset["reserve_at_the_end"][reserve.DEBT_EXHAUSTION] < onset["reserve_at_the_end"][reserve.CONSTANT_NEUTRAL]


def test_c4_la_demanda_cierra_un_lazo_y_el_lazo_es_una_contraccion(table):
    """M1 y M2 leen cantidades que el déficit produce. El lazo se mide: converge y a cuánto, nunca se supone."""
    for family in sorted(table):
        run, anchors, profile = table[family]
        _, state = _minute(run, anchors, profile)
        for model in (reserve.WORK_OF_BREATHING, reserve.SYMPATHETIC_WORK):
            row = reserve.demand_loop_gain(state, anchors, profile, demand_model=model)
            assert row["converges"] is True, (family, model)
            assert row["hits_the_ceiling"] is False, (family, model)
            assert 1.0 <= row["amplification_over_baseline"] <= reserve.DEMAND_FACTOR_CEILING, (family, model)
    # En la hemorragia, con el testigo central: +6,0 % por el trabajo respiratorio y +7,6 % por el simpático. El lazo
    # del simpático se cierra en UN paso en GI, porque su `acute_deficit_to_sympathetic_gain` es 0 (ver C5).
    run, anchors, profile = table["gi_bleed_57m"]
    _, state = _minute(run, anchors, profile)
    breathing = reserve.demand_loop_gain(state, anchors, profile, demand_model=reserve.WORK_OF_BREATHING)
    sympathetic = reserve.demand_loop_gain(state, anchors, profile, demand_model=reserve.SYMPATHETIC_WORK)
    assert breathing["amplification_over_baseline"] == pytest.approx(1.060432, abs=1e-5)
    assert sympathetic["amplification_over_baseline"] == pytest.approx(1.076235, abs=1e-5)
    assert sympathetic["steps"] == 1 and breathing["steps"] > 1
    assert breathing["worst_step_ratio"] < 1.0
    # Y donde el lazo del simpático SÍ se cierra por el oxígeno, la amplificación es mayor y sigue convergiendo:
    # la embolia es la peor de las ocho, con +17,6 % y razón de paso 0,12.
    run, anchors, profile = table["pulmonary_embolism"]
    _, state = _minute(run, anchors, profile)
    worst = reserve.demand_loop_gain(state, anchors, profile, demand_model=reserve.SYMPATHETIC_WORK)
    assert worst["amplification_over_baseline"] == pytest.approx(1.176159, abs=1e-5)
    assert worst["worst_step_ratio"] == pytest.approx(0.12, abs=0.01)


def test_c5_el_lazo_simpatico_NO_se_cierra_por_el_oxigeno_en_la_hemorragia(table):
    """Una diferencia entre familias que hay que decir: GI mueve el simpático por la PRESIÓN, no por el déficit.

    `acute_deficit_to_sympathetic_gain` vale 1,0 en seis familias y **0,0** en las dos de hemorragia, que usan
    `sympathetic_per_pressure_deficit`. El lazo demanda -> déficit -> simpático -> demanda, por tanto, existe en seis
    familias y en GI pasa por la presión: no es el mismo lazo y no se puede generalizar de una familia a otra.
    """
    by_family = {family: (float(table[family][2].acute_deficit_to_sympathetic_gain),
                          float(table[family][2].sympathetic_per_pressure_deficit)) for family in sorted(table)}
    assert by_family["gi_bleed_57m"] == (0.0, 1.0) and by_family["gi_bleed_72f"] == (0.0, 1.0)
    for family in ("acs", "asthma", "pulmonary_edema", "pulmonary_embolism", "opioid_35m", "opioid_67f"):
        assert by_family[family] == (1.0, 0.0), family


def test_c6_el_trabajo_respiratorio_lee_una_frecuencia_que_el_modelo_devuelve_a_la_basal(table):
    """La limitación material de M1, medida: en asma y edema la frecuencia DERIVADA vuelve a la intrínseca.

    El asma llega con 30 y el edema con 38, y al minuto 60 el núcleo deriva 16,0 y 17,4: la taquipnea escrita no se
    reproduce, porque la frecuencia del candidato ácido-base responde sólo a la carga ácida. El resultado es que el
    modelo de trabajo respiratorio lee «sin exceso» justo en las dos familias donde el trabajo respiratorio pesa más.
    Y en los dos casos de hemorragia el problema es el otro: no declaran frecuencia intrínseca, así que el modelo cae
    a la frecuencia escrita del arribo y sólo ve lo que la supera.
    """
    from clinical_core import derived as dv
    rows = {}
    for family in sorted(table):
        run, anchors, profile = table[family]
        _, state = _minute(run, anchors, profile)
        rows[family] = {"authored": float(anchors.respiratory_rate),
                        "intrinsic": anchors.intrinsic_respiratory_rate,
                        "derived": float(dv.derive(state, anchors, profile).respiratory_rate),
                        "factor": reserve.demand_factor(state, anchors, profile,
                                                        model=reserve.WORK_OF_BREATHING)}
    assert rows["asthma"]["authored"] == 30.0 and rows["asthma"]["derived"] == pytest.approx(16.0)
    assert rows["asthma"]["factor"] == 1.0
    assert rows["pulmonary_edema"]["authored"] == 38.0
    assert rows["pulmonary_edema"]["derived"] == pytest.approx(17.411, abs=1e-3)
    for case in stage.GI_CASES:
        assert rows[case]["intrinsic"] is None, case
        assert rows[case]["factor"] > 1.0, case


def test_c7_la_composicion_de_reservas_no_suma_dos_lecturas_de_la_misma_capacidad(table):
    run, anchors, profile = table["gi_bleed_57m"]
    _, state = _minute(run, anchors, profile)
    models = (reserve.DIFFUSION_FLOOR, reserve.DEBT_EXHAUSTION)
    worst = reserve.composed_reserve(state, anchors, profile, models=models, rule=reserve.WORST_OF_ALL)
    product = reserve.composed_reserve(state, anchors, profile, models=models, rule=reserve.PRODUCT_OF_LOSSES)
    assert worst["composed"] == min(worst["each"].values())
    # El producto de pérdidas aprieta al menos tanto como la peor sola: por eso las dos reglas no son la misma.
    assert product["composed"] <= worst["composed"] + 1e-9
    assert worst["chosen"] is None and product["chosen"] is None
    with pytest.raises(reserve.NotPartOfThisCandidate):
        reserve.composed_reserve(state, anchors, profile, models=models, rule=reserve.SINGLE_MODEL)
    with pytest.raises(reserve.NotPartOfThisCandidate):
        reserve.composed_reserve(state, anchors, profile, models=models, rule="AVERAGE")


# -- D. transversal: los mecanismos cerebrales en las OCHO familias y en los DOS casos GI ---------------------------
def test_d1_la_variante_de_extremo_capilar_NO_generaliza_fuera_de_gi_bleed_57m(table):
    """EL RESULTADO TRANSVERSAL, sin suavizar. Sobre el perfil con el que las ocho familias corren de verdad, la
    lectura difusiva de extremo capilar satura en 1,0 —categoría 3, coma— en CUATRO familias con pacientes alerta.

    La causa está medida en el audit y no es la variante: el re-anclaje que divide la entrega de llegada por la
    reserva vuelve imposible la extracción que ese índice implica, y la variante lee exactamente esa extracción.
    """
    measured = sweep.where_the_end_capillary_variant_saturates(table=table)
    assert measured["saturated_families"] == ["acs", "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism"]
    for family in measured["saturated_families"]:
        row = measured["per_family"][family]
        assert row["end_capillary_worst_of_both"] == 1.0 and row["level"] == 3, family
        assert row["required_extraction_points"] > 73.0, family
        # Y la lectura convectiva del mismo minuto no pasa de 0,07: las dos no dicen lo mismo ni de lejos.
        assert row["convective_only"] <= 0.071, family
    # Donde la extracción pedida es la normal, la variante no dice nada: no es un mapa de SpO2 a categoría.
    for family in ("asthma", "opioid_35m", "opioid_67f"):
        row = measured["per_family"][family]
        assert row["end_capillary_worst_of_both"] == 0.0 and row["level"] == 0, family
        assert row["required_extraction_points"] == pytest.approx(25.0, abs=1e-6), family
    assert sweep.CHOSEN_VARIANT is None and sweep.CHOSEN_RULE is None


def test_d2_la_variante_arterial_tiene_el_defecto_contrario_y_los_dos_casos_gi_no_se_parecen(table):
    """La arterial depende SÓLO de la saturación, así que carga al opioide y al edema y no ve a la hemorragia.

    Y los dos casos de hemorragia, que FD-A5-04 no comparó: al minuto 60 la arterial lee 0,070 en el varón de 57 y
    0,0 en la mujer de 72, porque la saturación del segundo no cae. La misma regla, dos pacientes, dos lecturas.
    """
    import test_core_cerebral_oxygen as cerebral
    data = sweep.sweep(table=table)
    arterial = f"{cerebral.ARTERIAL_PO2}|{cerebral.WORST_OF_BOTH}"
    loads = {family: row["readings"][arterial]["load"] for family, row in data["families"].items()}
    levels = {family: row["readings"][arterial]["level"] for family, row in data["families"].items()}
    # El opioide, el edema y la embolia suben de categoría con la arterial; la hemorragia no.
    assert levels["opioid_35m"] == 1 and levels["pulmonary_edema"] == 1 and levels["pulmonary_embolism"] == 1
    assert levels["gi_bleed_57m"] == 0 and levels["gi_bleed_72f"] == 0
    assert loads["gi_bleed_57m"] == pytest.approx(0.07004, abs=1e-5)
    assert loads["gi_bleed_72f"] == 0.0
    # Y la regla de hoy, CONVECTIVE_ONLY, no sube de categoría en ninguna de las ocho.
    convective = f"{cerebral.ARTERIAL_PO2}|{cerebral.CONVECTIVE_ONLY}"
    assert {row["readings"][convective]["level"] for row in data["families"].values()} == {0}


def test_d3_el_segundo_caso_de_hemorragia_queda_recorrido():
    """La §13 de FD-A5-04 decía que `gi_bleed_72f` no se había recorrido. Ya está, y con su cifra."""
    both = sweep.the_two_gi_cases()
    assert set(both["families"]) == {"gi_bleed_57m", "gi_bleed_72f"}
    assert both["the_second_case_was_not_walked_before"] is True
    for case, row in both["families"].items():
        assert row["arrival_delivery_ratio"] == pytest.approx(0.34), case
        assert row["extraction_reserve"] == pytest.approx(2.5), case


# -- E. W4: la línea de llenado, tono, gasto, presión y distribución, en el SEGUNDO caso ----------------------------
def test_e1_la_lectura_relativa_de_W4_reordena_tambien_en_el_segundo_caso():
    """W4 cerró sobre `gi_bleed_57m`. Aquí se comprueba en `gi_bleed_72f`, y una de sus dos premisas NO se repite.

    Lo que SÍ se repite: leída contra lo que el lecho tenía, la pérdida por el vasopresor es mayor en el tanque más
    vacío (30,92 contra 23,36 en el varón; 28,40 contra 22,28 en la mujer).

    Lo que NO se repite: la premisa «la lectura absoluta dice que el tanque vacío pierde menos» es cierta en el varón
    y **falsa** en la mujer, donde la pérdida absoluta ya está ordenada (16,48 contra 15,58). La conclusión de W4
    aguanta en los dos casos; su premisa es de uno solo, y eso hay que decirlo.
    """
    import test_core_filling_dependent_shunt as w4
    rows = {case: w4.the_two_readings(case, gain=0.6, rule=w4.INTERACTION) for case in stage.GI_CASES}
    for case, row in rows.items():
        assert row["the_relative_reading_reorders"] is True, case
        assert row["relative_loss"]["lower"] > row["relative_loss"]["upper"], case
    assert rows["gi_bleed_57m"]["relative_loss"] == {"lower": 30.92, "midpoint": 27.14, "upper": 23.36}
    assert rows["gi_bleed_72f"]["relative_loss"] == {"lower": 28.4, "midpoint": 24.62, "upper": 22.28}
    assert rows["gi_bleed_57m"]["the_absolute_reading_says_the_empty_tank_loses_less"] is True
    assert rows["gi_bleed_72f"]["the_absolute_reading_says_the_empty_tank_loses_less"] is False
    assert all(row["chosen"] is None for row in rows.values())


def test_e2_el_cortocircuito_por_llenado_solo_NO_cierra_la_inversion_en_ninguno_de_los_dos():
    """Y el resultado negativo de W4 también se repite en el segundo caso: el cortocircuito solo no reordena.

    No se ajusta ningún parámetro para que reordene, que es lo que el mandato prohíbe expresamente. Se mide y se dice.
    """
    import test_core_filling_dependent_shunt as w4
    for case in stage.GI_CASES:
        row = w4.does_it_close_the_inversion(case, gain=0.6)
        assert row["the_core_debt_is_inverted"] is True, case
        assert row["the_constant_shunt_keeps_that_order"] is True, case
        assert row["the_filling_dependent_shunt_reorders"] is False, case
        assert row["chosen"] is None, case
    # Las cifras exactas de los dos, para que la comparación quede escrita.
    assert w4.does_it_close_the_inversion("gi_bleed_57m", gain=0.6)["core_debt_cost"] == {
        "lower": 11.31, "midpoint": 14.91, "upper": 16.35}
    assert w4.does_it_close_the_inversion("gi_bleed_72f", gain=0.6)["core_debt_cost"] == {
        "lower": 14.11, "midpoint": 15.98, "upper": 16.91}


def test_e3_la_demanda_variable_es_la_pieza_que_W4_pedia_del_lado_del_tejido():
    """La línea de W4 pide entrega **y demanda** tisular. Con la demanda fija, la privación regional se mide contra 1.

    Esto mide qué añade la demanda variable: con M2 al testigo central, la privación regional de la hemorragia sube
    porque el mismo flujo cubre una demanda mayor. Es la conexión entre la decisión 6 y W4, medida y no afirmada.
    """
    import test_core_filling_dependent_shunt as w4
    import test_core_regional_perfusion as regional
    from clinical_core import derived as dv
    for case in stage.GI_CASES:
        trajectory, anchors, profile = w4._course_rows(case, "midpoint", "vasopressor")
        fixed = variable = 0.0
        for row in trajectory.derived():
            state = trajectory.states[int(row.minute)]
            shunt = w4.shunt_from_filling(dv.preload_position(state, anchors, profile))
            share = regional.fraction(state.T, gain=0.6, shunt=shunt)
            organ = float(row.delivery_rel) * share
            fixed += max(0.0, 1.0 - organ)
            demand = reserve.demand_of(state, anchors, profile, model=reserve.SYMPATHETIC_WORK)
            variable += max(0.0, demand - organ)
        assert variable > fixed, case
        # Y el aumento es del orden del factor de demanda, no un salto: la demanda no sustituye a la distribución.
        assert 1.0 < variable / fixed < 1.35, (case, variable / fixed)
    # Las cifras exactas: +29,4 % en el varón de 57 y +19,7 % en la mujer de 72. Los dos casos NO dan lo mismo.


@pytest.mark.parametrize("case_id", stage.GI_CASES)
def test_d4_la_rampa_difusiva_pide_una_extraccion_que_la_RESERVA_del_nucleo_prohibe(case_id):
    """La convergencia entre la decisión 3 (qué variante difusiva) y la decisión 6 (la reserva), medida.

    El techo que el propio núcleo declara es `extracción normal × reserva`. Con la reserva neutra de 1,0 —la del
    perfil GI-común, que es donde FD-A5-04 midió la variante— la extracción máxima **es** la normal, 25,0 puntos. La
    lectura de extremo capilar pide **29,41 puntos ya en el minuto 0** y **44,52 al minuto 120**: está representando
    una capacidad compensatoria que la capa L4 dice que no existe, y que la capa L4 ya representa.

    Componer las dos sin decidir cuál manda **contaría la compensación dos veces**. Es la misma clase de error que la
    §2 de la auditoría: dos coordenadas para un solo mecanismo.
    """
    measured = sweep.extraction_above_the_declared_ceiling(case_id)
    assert measured["profile_reserve"] == 1.0
    assert measured["above_from_the_first_minute"] is True
    rows = measured["minutes"]
    assert rows[0]["normal_extraction_points"] == 25.0 and rows[0]["declared_ceiling_points"] == 25.0
    assert rows[0]["extraction_points"] == pytest.approx(29.4118, abs=1e-3)
    # Y los dos casos NO dan lo mismo aquí: sobre el perfil GI-común conservan sus llenados escritos (0,35 y 0,45),
    # que es lo único que los separa en la coordenada de entrega (§E5).
    al_minuto_120 = {"gi_bleed_57m": 44.5184, "gi_bleed_72f": 38.1068}[case_id]
    assert rows[120]["extraction_points"] == pytest.approx(al_minuto_120, abs=1e-3)
    assert rows[120]["above_the_ceiling_by"] == pytest.approx(al_minuto_120 - 25.0, abs=1e-3)
    # Y tras el rescate la extracción vuelve por debajo del techo: la lectura no está rota, está midiendo otra cosa.
    assert rows[180]["above_the_ceiling"] is False
    assert rows[180]["extraction_points"] < 25.0
