"""Las pruebas de la consolidación de los mecanismos comunes: cada cifra publicada se recalcula y cada «nada se tocó»
se comprueba en vez de declararse.

CÓMO ESTÁN ORGANIZADAS. Un apartado por sección del arnés -- las siete cantidades, la coordenada con dos lectores,
`F-1`, la regla de composición, `F-2`, las cinco familias, `W4` y las invariantes -- y, al final, el apartado que
comprueba que el ciclo no eligió de más, no calibró, no encendió y no tocó nada.

POR QUÉ PIDEN LA VISTA PREVIA. El arnés abre las diez corridas por los adaptadores certificados, y la compuerta de
linaje retiene la sombra mientras la Enmienda 5 esté `CANDIDATE`. Sin la vista previa estas pruebas se **saltan**, que
es lo correcto; con ella corren. El portón se importa de `test_lineage_gate`, que lo evalúa **en la corrida** y no al
recolectar.
"""
from __future__ import annotations

import dataclasses

import pytest

import test_physiology_common_mechanisms_analysis as cm
import test_physiology_decisions_analysis as pd
import test_physiology_mechanism_choices_analysis as mc
from test_lineage_gate import lineage_gate  # noqa: F401


# -- A · LAS SIETE CANTIDADES ---------------------------------------------------------------------------------------

def test_a1_son_siete_cada_una_con_su_unidad_su_dueno_y_su_referencia():
    assert len(cm.SEVEN) == 7 == len(set(cm.SEVEN))
    assert set(cm.SEVEN_QUANTITIES) == set(cm.SEVEN)
    for name, row in cm.SEVEN_QUANTITIES.items():
        assert set(row) == {"es", "unit", "owner", "reference", "means"}, name
        assert len(row["means"]) > 40, name
        assert len(row["unit"]) > 10, name


def test_a2_solo_una_de_las_siete_no_tiene_dueno_en_el_nucleo():
    census = cm.the_seven_are_seven()
    assert census["quantities_without_a_core_owner"] == cm.MEASURED["quantities_without_a_core_owner"]
    assert census["quantities_without_a_core_owner"] == (cm.EXHAUSTION,)
    # Y la que no lo tiene se declara escala, no coordenada: su `means` lo dice con esas palabras.
    assert "no es una coordenada nueva" in cm.SEVEN_QUANTITIES[cm.EXHAUSTION]["means"]


def test_a3_el_censo_de_las_siete_reproduce_las_cifras_publicadas():
    """ADAPTADO el 2026-12-31 (`TD-875`): 610 -> 915 minutos y 366 -> 732 compensando con margen. El total de minutos
    deja de ser un literal y se **deriva** del censo (61 por corrida, que es lo que no cambió), que es la raíz del
    defecto: una cifra fijada contra un conjunto que puede crecer. Los 122 minutos en que el agotamiento es indefinido
    -- las dos corridas de GI -- no se movieron, y el reparto por cantidad está en `cm.MEASURED["moved"]`, donde dos
    cifras BAJAN porque la sonda sintética de ACS las inflaba.
    """
    census = cm.the_seven_are_seven()
    assert census["minutes"] == cm.MEASURED["minutes"] == 915          # antes 610
    assert census["minutes"] == 61 * len(list(pd._runs())) == 61 * 15, "el total es el censo por los 61 de cada corrida"
    assert census["moved"] == cm.MEASURED["moved"]
    assert census["undefined"][cm.EXHAUSTION] == cm.MEASURED["exhaustion_undefined_minutes"] == 122
    assert census["compensating_with_margin"] == cm.MEASURED["compensating_with_margin"] == 732   # antes 366


def test_a4_la_demanda_metabolica_no_se_mueve_en_ningun_minuto():
    census = cm.the_seven_are_seven()
    assert census["quantities_that_never_move"] == (cm.DEMAND,)
    assert census["moved"][cm.DEMAND] == 0
    assert census["positive"][cm.DEMAND] == 0


def test_a5_la_unica_pareja_que_es_el_mismo_suceso_es_la_extraccion_y_su_agotamiento():
    census = cm.the_seven_are_seven()
    assert census["same_event_pairs"] == cm.MEASURED["same_event_pairs"]
    assert census["same_event_pairs"] == (f"{cm.USED}|{cm.EXHAUSTION}",)
    # ADAPTADO el 2026-12-31 (`TD-875`): 488 -> 793 minutos de acuerdo, **sólo** por el censo, y se deriva en vez de
    # escribirse: son los minutos medidos menos los 122 en que el agotamiento es indefinido, que no se movieron. El 0
    # de desacuerdos -- que es LA afirmación de esta prueba, «son el mismo suceso» -- sigue en 0.
    cell = census["pairs"][f"{cm.USED}|{cm.EXHAUSTION}"]
    assert cell["disagree"] == 0
    assert cell["agree"] == census["minutes"] - cm.MEASURED["exhaustion_undefined_minutes"] == 793   # antes 488


def test_a6_las_parejas_que_coinciden_por_vacio_se_declaran_y_no_se_cuentan_como_coincidencia():
    census = cm.the_seven_are_seven()
    assert census["vacuous_pairs"] == cm.MEASURED["vacuous_pairs"]
    for key in census["vacuous_pairs"]:
        assert census["pair_verdicts"][key] == cm.NOTHING_TO_READ
        assert key not in census["same_event_pairs"]
        assert census["pairs"][key]["either_positive"] == 0


def test_a7_el_deficit_y_la_carga_reversible_no_son_el_mismo_suceso():
    census = cm.the_seven_are_seven()
    key = f"{cm.DEFICIT}|{cm.REVERSIBLE_LOAD}"
    assert census["pair_verdicts"][key] == cm.DIFFERENT_EVENTS
    assert census["pairs"][key]["disagree"] > 0


# -- B · UNA COORDENADA CON DOS LECTORES ------------------------------------------------------------------------------

def test_b1_la_extraccion_requerida_se_lee_dos_veces_con_dos_numeros():
    data = cm.the_required_extraction_has_two_readers()
    assert data["verdict"] == cm.TWO_READERS
    # ADAPTADO el 2026-12-31 (`TD-875`): los minutos pasan de 610 a 915 y los tres conteos de la tabla con ellos
    # (`cm.MEASURED["required_extraction_two_readers"]`, con el valor anterior al lado). La mayor brecha entre los dos
    # lectores -- 0,148061967, que es lo que hace de esto una medición y no una declaración -- no se movió, y el 0 de
    # desacuerdos de umbral tampoco.
    published = dict(cm.MEASURED["required_extraction_two_readers"])
    assert data["largest_gap"] == published.pop("largest_gap") == 0.148061967
    assert data["totals"] == published | {"minutes": cm.MEASURED["minutes"]} | {"minutes": 915}   # antes 610


def test_b2_el_veredicto_de_la_particion_del_ciclo_anterior_sobrevive():
    data = cm.the_required_extraction_has_two_readers()
    assert data["totals"]["threshold_disagreements"] == 0
    assert data["the_partition_verdict_survives"] is True
    # Y el ciclo anterior sigue diciendo lo que decía: no se reescribe.
    assert mc.the_partition_is_exact()["the_two_halves_are_the_same_event"] is True


# -- C · `F-1`: QUE COMPENSAR NO SEA DETERIORARSE -----------------------------------------------------------------------

def test_c1_h0_reproduce_exactamente_la_lectura_elegida_del_ciclo_anterior():
    """El control interno: sin esto ninguna de las otras tres lecturas significaría nada."""
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, cm.HORIZON_MIN)
        if opened is None:
            continue
        runner, trajectory = opened
        for state in trajectory.states:
            mine = cm.f1_readings(state, runner.anchors, runner.profile)
            theirs = pd.ramp_readings(state, runner.anchors, runner.profile)
            assert mine[cm.H0_AS_CHOSEN] == pytest.approx(theirs[pd.K1_READING], abs=1e-9), (family, case_id)


def test_c2_la_eleccion_va_marcada_provisional_y_con_su_fundamento_escrito():
    assert cm.CHOSEN_F1_ROUTING == cm.H2_AGGRAVATES_NEVER_INITIATES
    assert cm.F1_GROUNDING["status"] == cm.PROVISIONAL == mc.PROVISIONAL
    assert "WITHOUT_AUTHORITY" in cm.PROVISIONAL and "NOT_CLINICALLY_VALIDATED" in cm.PROVISIONAL
    for key in ("the_sentence_of_the_commission", "what_the_ramp_truly_reads", "why_that_is_not_a_cerebral_burden",
                "where_the_margin_goes_instead", "what_the_diffusive_limb_keeps", "why_it_is_not_circular",
                "what_it_does_not_decide"):
        assert len(cm.F1_GROUNDING[key]) > 40, key


def test_c3_las_tres_alternativas_llevan_su_razon_medida():
    assert set(cm.F1_DISCARDED) == {cm.H0_AS_CHOSEN, cm.H1_COMPENSATED_FLOOR, cm.H3_EXHAUSTION_IS_THE_BURDEN}
    assert cm.CHOSEN_F1_ROUTING not in cm.F1_DISCARDED
    for name, row in cm.F1_DISCARDED.items():
        assert set(row) == {"what_it_says", "why_discarded", "measured"}, name
        assert len(row["why_discarded"]) > 40, name


def test_c4_la_lectura_publicada_pone_carga_en_480_minutos_de_compensacion_con_margen():
    """ADAPTADO el 2026-12-31 (`TD-875`): 120 -> 480 minutos y 366 -> 732 compensando con margen.

    Las ocho corridas con carga mientras compensan son las dos de antes -- edema y embolia de 33 años, 60 minutos cada
    una, **sin mover ni un minuto** -- más las seis de ACS, que con el arribo de cada paciente compensan con margen y
    que la referencia fija de la Fase 2 ponía en 0. O sea: la lectura publicada `H0` pone MÁS carga sobre pacientes
    que compensaban, no menos, y la conclusión del ciclo sale reforzada.

    Lo que esta prueba NO toca y sigue en 0: la lectura ELEGIDA (`H2`, la extremidad difusiva agrava y nunca inicia),
    cuya invariante protege `test_c5`.
    """
    data = cm.compensation_is_not_deterioration()
    assert data["totals"]["compensating_with_margin"] == 732                         # antes 366
    assert data["burdened_while_compensating"] == cm.MEASURED["burdened_while_compensating"]
    assert data["burdened_while_compensating"][cm.H0_AS_CHOSEN] == 480               # antes 120
    assert data["burdened_while_compensating"][cm.H2_AGGRAVATES_NEVER_INITIATES] == 0, "la elegida no está en 0"
    # Y de los 480, los del edema y la embolia de 33 años siguen siendo 60 cada uno: 480 = 8 corridas x 60.
    per_case = data["per_case"]
    assert per_case["pulmonary_edema/pulmonary_edema_58m"]["burdened_while_compensating"][cm.H0_AS_CHOSEN] == 60
    assert per_case["pulmonary_embolism/pulmonary_embolism_33f"][
        "burdened_while_compensating"][cm.H0_AS_CHOSEN] == 60


def test_c5_la_eleccion_sostiene_la_invariante_y_el_control_negativo_la_rompe():
    data = cm.compensation_is_not_deterioration()
    assert data["chosen_holds"] is True
    assert data["verdict"] == cm.THE_INVARIANT
    assert data["negative_control_breaks_it"] is True
    assert cm.F1_NEGATIVE_CONTROL in data["candidates_that_break_it"]
    assert cm.CHOSEN_F1_ROUTING in data["candidates_that_hold_the_invariant"]


def test_c6_h1_no_es_representable_en_488_minutos():
    data = cm.compensation_is_not_deterioration()
    assert data["totals"]["h1_unrepresentable"] == cm.MEASURED["h1_unrepresentable_minutes"] == 488
    # Ocho de las diez corridas, enteras.
    entire = [key for key, row in data["per_case"].items() if row["h1_unrepresentable"] == row["minutes"]]
    assert len(entire) == 8


def test_c7_el_numero_publicado_no_se_tira_sino_que_cambia_de_destino():
    assert "SPENT_DIFFUSIVE_MARGIN" in cm.CHOSEN_MARGIN_ROUTING
    assert "NEVER_REACHES_THE_BRAIN" in cm.CHOSEN_MARGIN_ROUTING
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id, cm.HORIZON_MIN)
        if opened is None:
            continue
        runner, trajectory = opened
        for state in trajectory.states:
            reading = cm.f1_readings(state, runner.anchors, runner.profile)
            assert reading["spent_diffusive_margin"] == reading[cm.H0_AS_CHOSEN]


def test_c8_el_veredicto_no_depende_de_ninguno_de_los_nueve_cruces_de_testigo():
    data = cm.f1_sensitivity()
    assert len(data["witness_crosses"]) == 9
    assert data["verdict_is_the_same_in_every_cross"] is True
    assert len(data["distinct_verdicts"]) == 1
    assert cm.CHOSEN_F1_ROUTING in data["distinct_verdicts"][0]
    assert data["chosen_witness"] is None


def test_c9_el_control_de_discriminacion_no_mueve_ningun_candidato():
    data = cm.f1_discrimination()
    # ADAPTADO el 2026-12-31 (`TD-875`): 610 -> 915 minutos sondeados, sólo por el censo. Los dos resultados que
    # hacen de esto un control -- que la glucosa no mueva NINGÚN candidato -- siguen en 0, y ahora sobre 915 minutos.
    assert data["probe"] == "glucose"
    assert data["minutes_probed"] == cm.MEASURED["minutes"] == 915                   # antes 610
    assert data["nothing_moves"] is True
    assert all(value == 0 for value in data["moved"].values())


# -- D · LA REGLA DE COMPOSICIÓN: la dependencia medida -----------------------------------------------------------

def test_d1_la_extremidad_convectiva_si_puede_hablar_pero_solo_bajo_una_regla_de_reserva():
    # ADAPTADO el 2026-12-31 (`TD-875`): 2700 -> 4050 puntos de sonda, **sólo** por el censo, y se deriva: son 270
    # sondas por corrida y el 270 no cambió. Los 29 puntos positivos, la única corrida donde la extremidad convectiva
    # habla y la disponibilidad cerebral más baja -- lo que esta prueba afirma -- no se movieron.
    data = cm.when_the_convective_limb_speaks()
    assert data["probe_points"] == cm.MEASURED["convective_probe"]["points"] == 4050   # antes 2700
    assert data["probe_points"] == 270 * len(list(pd._runs())) == 270 * 15
    assert data["convective_positive"] == cm.MEASURED["convective_probe"]["positive"] == 29
    assert data["reserve_rules_where_it_speaks"] == ("EXHAUSTED_BELOW_LIMIT",)
    assert len(data["runs_where_it_speaks"]) == cm.MEASURED["convective_probe"]["runs"] == 1
    assert data["lowest_cerebral_availability"] == cm.MEASURED["convective_probe"][
        "lowest_cerebral_availability"]


def test_d2_incluso_alli_la_que_manda_sigue_siendo_la_difusiva():
    data = cm.when_the_convective_limb_speaks()
    assert data["worst_of_both_set_by_diffusive"] == cm.MEASURED["convective_probe"][
        "worst_of_both_set_by_diffusive"] == 28
    assert data["worst_of_both_set_by_convective"] == 0
    assert data["worst_of_both_ties"] == 1
    assert data["both_required_positive"] == 29


def test_d3_la_composicion_no_se_elige_y_la_razon_es_una_dependencia_no_una_falta_de_material():
    data = cm.when_the_convective_limb_speaks()
    assert cm.CHOSEN_COMPOSITION_RULE is None
    assert cm.CHOSEN_RESERVE_RULE is None
    assert data["verdict"] == cm.THE_COMPOSITION_DEPENDS
    assert "BEFORE_THE_VASODILATORY_RESERVE_RULE" in data["verdict"]
    # Y el núcleo tampoco la ha elegido: no se reescribe su estado.
    import test_core_cerebral_oxygen as cer
    assert cer.CHOSEN_COMPOSITION_RULE is None and cer.CHOSEN_RESERVE_RULE is None


# -- E · `F-2`: la reserva y la ganancia de tono, como un solo par ---------------------------------------------------

def test_e1_los_dos_canales_de_la_familia_con_autoridad_viva_no_pueden_estar_vivos_a_la_vez():
    data = cm.the_gi_reserve_and_the_tone_gain()
    assert data["cells_where_both_channels_are_live"] == ()
    assert data["verdict"] == cm.THE_TWO_CHANNELS_ARE_EXCLUSIVE


def test_e2_con_la_reserva_neutra_el_canal_del_tono_mueve_la_presion_y_empeora_el_deficit():
    data = cm.the_gi_reserve_and_the_tone_gain()
    rows = data["grid"]["gi_bleed_57m"]
    without = rows["reserve=1.0|gain=0.0"]
    with_tone = rows["reserve=1.0|gain=0.5"]
    published = cm.MEASURED["gi_tone_effect_at_the_neutral_reserve"]
    assert with_tone["tone_at_the_last_minute"] == published["tone"]
    assert with_tone["map_at_the_last_minute"] == published["map"]
    assert without["map_at_the_last_minute"] == published["map_without_it"]
    assert with_tone["deficit_at_the_last_minute"] == published["deficit"]
    assert without["deficit_at_the_last_minute"] == published["deficit_without_it"]
    # Mejor presión y peor déficit: es el costo de la poscarga, no una contradicción.
    assert with_tone["map_at_the_last_minute"] > without["map_at_the_last_minute"]
    assert with_tone["deficit_at_the_last_minute"] > without["deficit_at_the_last_minute"]


def test_e3_cualquier_reserva_por_encima_del_techo_de_extraccion_apaga_tres_lectores():
    data = cm.the_gi_reserve_and_the_tone_gain()
    for case_id, rows in data["grid"].items():
        for cell, row in rows.items():
            reserve = float(cell.split("|")[0].split("=")[1])
            if reserve > cm.MEASURED["gi_required_extraction_ceiling"]:
                assert row["deficit_minutes"] == 0, (case_id, cell)
                assert row["deficit_at_the_last_minute"] == 0.0, (case_id, cell)
                assert row["tone_channel_live"] is False, (case_id, cell)


def test_e4_el_agotamiento_no_esta_definido_con_la_reserva_neutra_y_si_con_cualquier_otra():
    data = cm.the_gi_reserve_and_the_tone_gain()
    for case_id, rows in data["grid"].items():
        for cell, row in rows.items():
            reserve = float(cell.split("|")[0].split("=")[1])
            if reserve == 1.0:
                assert row["exhaustion_defined_minutes"] == 0, (case_id, cell)
                assert row["exhaustion_at_the_last_minute"] is None, (case_id, cell)
            else:
                assert row["exhaustion_defined_minutes"] == 61, (case_id, cell)


def test_e5_no_se_elige_ninguna_reserva_ni_ninguna_ganancia_y_el_orden_se_declara():
    data = cm.the_gi_reserve_and_the_tone_gain()
    assert cm.CHOSEN_GI_RESERVE is None and cm.CHOSEN_GI_TONE_GAIN is None
    assert data["chosen_reserve"] is None and data["chosen_tone_gain"] is None
    assert "ARRIVAL_SEVERITY_COMES_BEFORE" in data["order"]


def test_e6_la_palanca_es_la_entrega_de_llegada_y_el_curso_nunca_la_alcanza():
    data = cm.what_the_arrival_delivery_would_have_to_be()
    row = data["per_case"]["gi_bleed_57m"]
    assert row["required_extraction_ceiling"] == cm.MEASURED["gi_required_extraction_ceiling"]
    assert row["lowest_delivery_reached"] == cm.MEASURED["gi_lowest_delivery_reached"]
    assert row["delivery_needed_for_a_residual_deficit"]["2.5"] == 0.4
    assert all(row["the_course_never_reaches_it"].values())


# -- F · LAS CINCO FAMILIAS DEL ENCARGO --------------------------------------------------------------------------

def test_f1_son_las_cinco_que_el_encargo_nombra():
    assert len(cm.COMMISSION_FAMILIES) == 5
    assert set(cm.COMMISSION_FAMILIES) == {"hemorragia digestiva", "síndrome coronario agudo", "embolia pulmonar",
                                           "intoxicación por opioides", "hipoglucemia"}


def test_f2_la_quinta_no_tiene_corrida_certificada_y_se_declara():
    data = cm.the_five_families()
    assert data["families_without_one"] == ("hipoglucemia",)
    row = data["families"]["hipoglucemia"]
    assert row["has_a_certified_run"] is False
    assert "READ_BY_ANY_REGISTERED_ADAPTER = False" in row["why_not"]
    assert len(row["quantities_with_nothing_to_read"]) == 6


def test_f3_en_la_hipoglucemia_la_via_del_oxigeno_esta_intacta_con_el_paciente_arreactivo():
    row = cm.the_five_families()["families"]["hipoglucemia"]
    untouched = row["oxygen_path_untouched"]
    assert untouched["oxygen_delivery_relative"] == 1.0
    assert untouched["lactate_from_the_oxygen_deficit"] == 0.0
    assert untouched["consciousness_level"] >= 2


def test_f4_cada_familia_ejercita_las_cantidades_que_la_medicion_dice():
    data = cm.the_five_families()
    published = cm.MEASURED["five_families_quantities_exercised"]
    for label, expected in published.items():
        assert data["families"][label]["quantities_exercised"] == expected, label
    compensating = cm.MEASURED["five_families_compensating_with_margin"]
    for label, expected in compensating.items():
        assert data["families"][label]["compensating_with_margin"] == expected, label


def test_f5_el_opioide_no_ejercita_ninguna_de_las_siete():
    data = cm.the_five_families()
    assert data["families_that_exercise_none_of_the_seven"] == ("intoxicación por opioides",)


# -- G · `W4`: la separación protegida ------------------------------------------------------------------------------

def test_g1_las_cuatro_siguen_siendo_cuatro_y_ninguna_pareja_es_un_multiplo_fijo():
    data = cm.the_four_stay_four()
    assert len(cm.THE_FOUR) == 4
    assert data["verdict"] == cm.THE_SEPARATION_HOLDS
    assert data["pairs_with_a_constant_ratio_in_every_run"] == ()


def test_g2_el_termino_regional_no_anade_ningun_minuto_de_deficit():
    """Los dos ceros -- ningún minuto de déficit sólo regional y ninguno sólo global -- son lo que esta prueba afirma y
    **no se movieron**. Lo que se movió es el tercer número: los minutos con los dos déficits a la vez pasan de 242 a
    181, y los 61 que faltan son los de la sonda sintética de ACS, no una corrida que el censo quitara (`TD-875`)."""
    data = cm.the_four_stay_four()
    assert data["totals"]["regional_deficit_only"] == cm.MEASURED["w4"]["regional_deficit_only"] == 0
    assert data["totals"]["both_deficits"] == cm.MEASURED["w4"]["both_deficits"]
    assert data["totals"]["global_deficit_only"] == 0


def test_g3_el_tono_solo_pasa_del_de_llegada_en_dos_corridas_y_la_fraccion_no_baja_de_su_minimo():
    data = cm.the_four_stay_four()
    # ADAPTADO el 2026-12-31 (`TD-875`): de «dos corridas y 118 minutos» a «una corrida y 59». La que SALE no la quita
    # el censo: era `acs_70f_left_main` con la referencia fija de la Fase 2 (`arrival_delivery_ratio` 0,34 ·
    # `pump_reserve` 0,5), y con el arribo del paciente (1,0 · 1,0) su tono no pasa del de llegada en ningún minuto.
    # Los 118 eran 59 reales + 59 de esa sonda. La afirmación que esta prueba existe para proteger -- que el tono
    # sólo pasa del de llegada en muy pocas corridas y que la fracción nutritiva nunca baja de su mínimo -- sale
    # reforzada, y la fracción más baja no se movió ni un dígito.
    assert data["totals"]["tone_above_arrival"] == cm.MEASURED["w4"]["minutes_with_tone_above_arrival"] == 59  # 118
    assert data["lowest_nutritive_fraction"] == cm.MEASURED["w4"]["lowest_nutritive_fraction"] == 0.979522543
    runs = [key for key, row in data["per_case"].items() if row["tone_above_arrival"] > 0]
    assert len(runs) == cm.MEASURED["w4"]["runs_with_tone_above_arrival"] == 1                    # antes 2
    assert runs == ["pulmonary_embolism/pulmonary_embolism_61m"], runs


def test_g4_los_cursos_publicados_de_w4_solo_se_recalculan_con_la_vista_previa_y_se_declara():
    """ADAPTADO el 2026-12-31 (`TD-875`), y **ésta no es la causa del censo**: la prueba nombraba
    `PHASE2_AMENDMENT_5` a mano y el núcleo activo del árbol ya es su sucesor, porque las Enmiendas 6 y 7 se abrieron
    después (FD-A6 y FD-A7) y siguen `CANDIDATE`. Lo que la prueba protege -- que estos cursos sólo se recalculen bajo
    la vista previa, y que la declaración lo DIGA nombrando el núcleo activo -- es idéntico; lo que deja de haber es un
    literal que cada enmienda nueva volvía falso. Lo que sigue fijado, y es lo que importa, es que el activo sea un
    **candidato**: si llegara a estar CERTIFICADO, esta prueba se pone roja y la declaración habría que reescribirla.
    """
    data = cm.the_four_stay_four()
    assert "ONLY_RECOMPUTE_UNDER_THE_CERTIFICATION_PREVIEW" in data["courses_need_the_preview"]
    # Con la vista previa puesta el perfil del soporte de tono SÍ se abre; sin ella falla cerrado, y el linaje dice
    # exactamente por qué: la enmienda activa sigue siendo un candidato.
    import test_gi_integral_regeneration as regen
    import runtime_shadow as rs
    assert regen.profile() is not None
    activo = rs.CORE_LINEAGE[-1]
    assert activo.version_id in data["courses_need_the_preview"], data["courses_need_the_preview"]
    # *[`TD-1301`, 2026-12-31: y la OCTAVA lo sucedio, asi que el literal se va. `TD-1000` ya habia nombrado ESTE
    # sitio como el pin al miembro mas nuevo que seguia en pie. La linea era ademas redundante: la de arriba exige que
    # la declaracion nombre al miembro activo y la de abajo que ese miembro sea un candidato sobre el linaje REAL, que
    # juntas son la propiedad entera. Lo que queda en su lugar es la **pertenencia** al linaje, la forma de `TD-1000`,
    # y la septima se sigue comprobando como miembro: la cadena no se saltea ninguna etapa.]*
    assert activo.version_id in {version.version_id for version in rs.CORE_LINEAGE}
    assert "PHASE2_AMENDMENT_7" in {version.version_id for version in rs.CORE_LINEAGE}
    # Y el estado se lee del linaje REAL, no del previsualizado: la vista previa hace que esta misma versión se lea
    # CERTIFIED en las pruebas sin marca, y lo que aquí hay que comprobar es lo contrario -- que sin ella sigue siendo
    # un candidato, que es LA razón por la que estos cursos no se recalculan solos.
    import runtime_shadow_evidence as ev
    real = getattr(ev.successor_status, "real", ev.successor_status)
    # *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada, y la prueba lo anunciaba: «si llegara a estar CERTIFICADO,
    # esta prueba se pone roja y la declaración habría que reescribirla».]* El apartado 4 del mandato certificó la
    # octava. La razón por la que estos cursos no se recalculan solos **no era** el estado del linaje: es la
    # declaración `ONLY_RECOMPUTE_UNDER_THE_CERTIFICATION_PREVIEW`, que se exige arriba y no se toca. Lo que se sigue
    # midiendo aquí es que el estado se lee del linaje REAL y no del previsualizado, y ahora con la lectura en las dos
    # direcciones: la real dice lo que el registro del miembro activo dice, y bajo la vista previa un candidato se
    # lee `CERTIFIED`. Se conserva además lo que el mandato prohíbe mover: la sexta y la séptima siguen `CANDIDATE`
    # sobre la lectura real.
    import json as _json
    import pathlib as _pathlib
    _raiz = _pathlib.Path(__file__).resolve().parent
    registro = _json.loads((_raiz / activo.record).read_text(encoding="utf-8"))
    declared = registro["certification"]["status"]
    assert declared in (rs.CANDIDATE, rs.CERTIFIED)
    assert real(activo) == declared, real(activo)
    sin_certificar = [v.version_id for v in rs.CORE_LINEAGE
                      if not ev._is_the_historical_root(v) and real(v) == rs.CANDIDATE]
    assert sin_certificar == ["PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"] + (
        [activo.version_id] if declared == rs.CANDIDATE else []), sin_certificar


def test_g6_sobre_los_cursos_publicados_la_separacion_se_ve_de_verdad():
    data = cm.the_four_on_the_published_courses()
    assert data["pressure_rises_with_the_vasopressor"] is True
    assert data["regional_perfusion_falls_below_the_systemic_flow"] is True
    assert data["the_regional_term_adds_no_deficit_minute"] is True
    assert data["totals"]["regional_deficit_only"] == 0
    assert len(data["courses"]) == 6


def test_g7_en_esta_familia_el_tono_no_lo_pide_la_fisiologia_sino_el_farmaco():
    data = cm.the_four_on_the_published_courses()
    assert data["profile_tone_gain"] == 0.0
    assert data["tone_is_written_not_called_for"] is True
    assert "A_DRUG_WRITES_IT" in data["says"]
    # Sin tratar el tono se queda en el de llegada; con vasopresor sube.
    assert data["courses"]["midpoint|untreated"]["minutes"][120]["tone"] == 1.0
    assert data["courses"]["midpoint|vasopressor"]["minutes"][120]["tone"] > 1.0


def test_g8_la_separacion_de_la_distribucion_es_condicional_y_se_declara():
    """La prohibición del encargo, aplicada a `W4` mismo: con el tono quieto tres de las cuatro son un número
    escalado, y eso se dice donde se usa en vez de taparse con un veredicto de las diez corridas."""
    data = cm.the_separation_only_exists_while_the_tone_moves()
    assert data["verdict"] == cm.THE_SEPARATION_IS_CONDITIONAL
    assert data["largest_number_of_constant_pairs_once_the_tone_settles"] == 3
    assert data["the_only_quantity_that_stays_independent"] == "oxygen_delivery"
    # Sin tratar el tono no se mueve en ningún minuto, y allí las tres parejas son constantes en todo el curso.
    for course, row in data["courses"].items():
        if course.endswith("untreated"):
            assert row["tone_is_constant_throughout"] is True, course
            assert len(row["constant_pairs_over_the_whole_course"]) == 3, course
        else:
            assert row["tone_is_constant_throughout"] is False, course
            assert row["constant_pairs_over_the_whole_course"] == {}, course
            assert len(row["constant_pairs_once_the_tone_settles"]) == 3, course


def test_g5_la_segunda_entrada_del_cortocircuito_sigue_sin_ejercitarse():
    data = cm.the_second_entry_is_still_unexercised()
    assert data["distinct_values"] == cm.MEASURED["vasodilatory_burden_values"] == (0.0,)
    assert data["readers_across_the_published_profiles"] == ("None",)
    assert data["still_unexercised"] is True
    assert data["says"] == mc.THE_SLOT_IS_UNEXERCISED


# -- H · LAS INVARIANTES --------------------------------------------------------------------------------------------

def test_h1_las_diez_invariantes_se_sostienen_y_van_clasificadas():
    data = cm.invariants()
    assert data["violations"] == ()
    assert len(data["results"]) == 11
    assert len(data["common_mechanism"]) == 9
    assert len(data["disease_specific"]) == 2
    assert all(data["results"].values())


def test_h2_las_de_enfermedad_declaran_donde_no_tienen_nada_que_leer():
    data = cm.invariants()
    assert set(data["declared_nothing_to_read"]) == set(data["disease_specific"])
    for name, where in data["declared_nothing_to_read"].items():
        assert len(where) > 10, name


def test_h3_la_invariante_central_tiene_un_control_negativo_que_la_rompe():
    data = cm.invariants()
    assert data["negative_control"]["breaks_J1"] is True
    assert data["results"]["J1"] is True
    assert cm.INVARIANTS["J1"]["class"] == cm.COMMON_MECHANISM


# -- I · QUE EL CICLO NO TOCÓ NADA ------------------------------------------------------------------------------------

def test_i1_nada_elegido_de_mas_nada_aprobado_nada_encendido():
    assert cm.CLINICALLY_APPROVED is False
    assert cm.FACULTY_REVIEWED is False
    assert cm.EDITS_THE_CORE is False
    assert cm.AMENDMENT_6_OPENED is False
    assert cm.GRANT_EDITED is False
    assert cm.REACHES_ANY_SCREEN is False
    assert cm.CHOSEN_COMPOSITION_RULE is None
    assert cm.CHOSEN_WITNESS is None
    assert cm.CHOSEN_RESERVE_RULE is None
    assert cm.CHOSEN_GI_RESERVE is None
    assert cm.CHOSEN_GI_TONE_GAIN is None


def test_i2_la_autoridad_en_tiempo_de_ejecucion_sigue_apagada():
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_i3_los_seis_perfiles_publicados_siguen_identicos_campo_a_campo_despues_del_ciclo():
    import test_mechanism_matrix_analysis as mm
    # ADAPTADO el 2026-12-31 (`TD-875`): 10 -> 15 perfiles, sólo por el censo. Lo que la prueba comprueba -- que cada
    # campo de cada perfil siga EXACTAMENTE igual después del ciclo -- es lo mismo, en cinco corridas más.
    data = cm.nothing_was_written()
    assert data["profiles_read_after_the_cycle"] == len(list(pd._runs())) == 15        # antes 10
    for key, fields in data["profiles"].items():
        family, case_id = key.split("/")
        runner = mm._open(family, case_id)
        for name, value in fields.items():
            assert getattr(runner.profile, name) == value, (key, name)


def test_i4_la_trayectoria_observable_de_las_diez_corridas_sigue_igual():
    from clinical_core import integration
    import test_mechanism_matrix_analysis as mm
    # ADAPTADO el 2026-12-31 (`TD-875`): 10 -> 15 corridas, sólo por el censo. La comparación minuto a minuto de la
    # trayectoria observable no se tocó.
    data = cm.nothing_was_written()
    assert data["observable_runs"] == len(list(pd._runs())) == 15                      # antes 10
    for key, expected in data["observable"].items():
        family, case_id = key.split("/")
        runner = mm._open(family, case_id)
        trajectory = integration.run(runner.anchors, runner.contributors(), cm.HORIZON_MIN, runner.profile)
        actual = tuple((round(float(row.map), 6), round(float(row.pulse_rate_bpm), 6), round(float(row.spo2), 6),
                        round(float(row.crt_s), 6), float(row.consciousness_level))
                       for row in trajectory.derived())
        assert actual == expected, key


def test_i5_el_modulo_no_escribe_ningun_archivo_ni_llama_a_ninguna_ia():
    import pathlib
    source = pathlib.Path(cm.__file__).read_text(encoding="utf-8")
    for forbidden in ("write_text", "write_bytes", "json.dump", "import requests", "anthropic", "openai",
                      "urllib", "subprocess"):
        assert forbidden not in source, forbidden


def test_i6_el_ciclo_no_nombra_ninguna_funcion_de_clinical_core_que_tuviera_que_editar():
    """Las cuatro lecturas viven **fuera** del núcleo: ninguna fuente de `clinical_core/` las nombra."""
    import pathlib
    names = ("spent_diffusive_margin", "compensation_exhaustion", cm.H2_AGGRAVATES_NEVER_INITIATES)
    hits = []
    for path in sorted(pathlib.Path("clinical_core").glob("*.py")):
        text = path.read_text(encoding="utf-8")
        hits += [(path.name, name) for name in names if name in text]
    assert hits == []


def test_i7_las_copias_de_prueba_son_replace_y_nunca_candidatos():
    """Una copia local de prueba no puede ser el perfil publicado: se comprueba que `replace` devuelve otro objeto."""
    import test_mechanism_matrix_analysis as mm
    runner = mm._open(cm.GI_FAMILY, "gi_bleed_57m")
    copy = dataclasses.replace(runner.profile, oxygen_extraction_reserve=2.5)
    assert copy is not runner.profile
    assert runner.profile.oxygen_extraction_reserve == 1.0


# -- J · EL PAQUETE DE TRAYECTORIAS COMPARATIVAS ---------------------------------------------------------------------

def test_j1_hay_una_familia_por_cada_una_de_las_cinco_del_encargo():
    import test_physiology_common_mechanisms_trajectories as tj
    package = tj.review_package()
    assert package["families"] == 5
    assert set(tj.PACKAGE) == set(cm.COMMISSION_FAMILIES)
    assert len(package["with_a_table"]) == 4
    assert package["without_a_table"] == ("hipoglucemia",)


def test_j2_cada_familia_dice_por_que_esta_y_que_se_somete_a_revision():
    import test_physiology_common_mechanisms_trajectories as tj
    for label, entry in tj.PACKAGE.items():
        assert len(entry["why"]) > 60, label
        assert len(entry["what_to_review"]) > 60, label


def test_j3_las_palabras_de_consciencia_salen_del_castellano_ya_aprobado():
    import language
    import test_physiology_common_mechanisms_trajectories as tj
    for row in tj.review_package()["patients"].values():
        for line in row["rows"]:
            assert line["consciencia"] in set(language.OBSERVED_VALUES_ES.values())


def test_j4_la_embolia_de_33_anos_es_el_paciente_de_la_pregunta():
    import test_physiology_common_mechanisms_trajectories as tj
    row = tj.review_package()["patients"]["embolia pulmonar"]
    assert row["compensating_with_margin"] == 61
    assert row["burdened_while_compensating_by_the_published_reading"] == 60
    last = row["rows"][-1]
    assert last["deficit_efectivo"] == 0.0
    assert last["reserva_disponible"] > 1.0
    assert last["H0_la_publicada"] > 0.0
    assert last["H2_la_elegida"] == 0.0


def test_j5_el_opioide_no_ejercita_ninguna_de_las_siete_y_la_pantalla_igual_lo_obnubila():
    import test_physiology_common_mechanisms_trajectories as tj
    row = tj.review_package()["patients"]["intoxicación por opioides"]
    assert row["quantities_exercised"] == 0
    assert len(row["quantities_with_nothing_to_read"]) == 7
    assert row["rows"][-1]["consciencia"] != tj.tr.ladder_word(0)


def test_j6_la_hipoglucemia_va_sin_tabla_y_con_su_razon():
    import test_physiology_common_mechanisms_trajectories as tj
    control = tj.review_package()["control"]
    assert control["case"] is None
    assert "READ_BY_ANY_REGISTERED_ADAPTER = False" in control["why_no_table"]
    assert control["oxygen_path_untouched"]["oxygen_delivery_relative"] == 1.0


def test_j7_el_paquete_dice_de_si_mismo_que_nadie_lo_ha_revisado_y_que_no_llega_a_ninguna_pantalla():
    import test_physiology_common_mechanisms_trajectories as tj
    package = tj.review_package()
    assert package["reviewed_by_faculty"] is False
    assert package["reaches_any_screen"] is False
    assert package["status"] == cm.PROVISIONAL
    assert package["no_isolated_magnitude_is_asked_for"] is True


def test_j8_los_minutos_que_se_ensenan_van_declarados_de_antemano():
    import test_physiology_common_mechanisms_trajectories as tj
    for row in tj.review_package()["patients"].values():
        assert row["step_min"] == tj.STEP_MIN == 10
        shown = [line["minuto"] for line in row["shown"]]
        assert shown == sorted(shown)
        assert all(minute % 10 == 0 or minute in (0, row["minutes"] - 1) for minute in shown)


def test_j9_las_vitales_no_dependen_de_la_lectura_candidata():
    """La afirmación de la cabecera, comprobada: ninguna fuente ejecutable nombra las lecturas candidatas."""
    import pathlib
    import test_physiology_common_mechanisms_trajectories as tj
    assert tj.review_package()["patients"]["embolia pulmonar"]["the_vitals_are_the_same_under_every_reading"] is True
    names = (cm.H0_AS_CHOSEN, cm.H2_AGGRAVATES_NEVER_INITIATES, "spent_diffusive_margin")
    hits = []
    for path in sorted(pathlib.Path(".").glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        hits += [(path.name, name) for name in names if name in text]
    assert hits == []


# -- K · LA SELECCIÓN PROVISIONAL DE DESARROLLO QUE EL ENCARGO AUTORIZA ----------------------------------------------

def test_k1_el_par_provisional_no_inventa_ningun_numero():
    data = cm.the_tone_pairing_consequence()
    assert cm.GI_TONE_PAIRING_GAIN == 0.5
    assert data["no_new_number"] is True
    # 0,5 es el valor que los otros cinco perfiles publicados ya llevan.
    import test_mechanism_matrix_analysis as mm
    others = {float(mm._open(family, case_id).profile.deficit_to_tone_gain)
              for family, case_id in pd._runs() if family != cm.GI_FAMILY}
    assert others == {cm.GI_TONE_PAIRING_GAIN}


def test_k2_el_par_va_marcado_provisional_y_con_su_fundamento_y_su_costo():
    data = cm.the_tone_pairing_consequence()
    assert data["status"] == cm.PROVISIONAL
    grounding = data["grounding"]
    assert grounding["status"] == cm.PROVISIONAL
    for key in ("what_it_is", "why_no_new_number", "what_it_turns_on", "what_it_does_not_resolve",
                "what_it_costs", "what_nothing_reads_it"):
        assert len(grounding[key]) > 40, key


def test_k3_la_consecuencia_se_informa_entera_y_no_solo_la_presion():
    data = cm.the_tone_pairing_consequence()
    published = cm.MEASURED["gi_tone_pairing"]
    for case_id, row in data["per_case"].items():
        assert row["map_gain_mmhg"] == published["map_gain_mmhg"][case_id], case_id
        assert row["heart_rate_change_bpm"] == published["heart_rate_change_bpm"][case_id], case_id
        assert row["crt_change_s"] == published["crt_change_s"], case_id
        assert row["lactate_change"] == published["lactate_change"], case_id
        assert row["deficit_change"] == published["deficit_change"], case_id
        assert row["reversible_load_change"] == published["reversible_load_change"], case_id


def test_k4_mejora_la_presion_y_empeora_el_deficit_que_es_el_costo_de_la_poscarga():
    data = cm.the_tone_pairing_consequence()
    assert data["the_pressure_improves_in_both"] is True
    assert data["the_deficit_worsens_in_both"] is True


def test_k5_y_la_frecuencia_cardiaca_BAJA_que_es_lo_contrario_de_lo_que_se_esperaria():
    """Mejor presión significa menos empuje barorreflejo: el par mueve la FC en la dirección contraria a `C-D1`."""
    data = cm.the_tone_pairing_consequence()
    assert data["the_heart_rate_falls_in_both"] is True
    for row in data["per_case"].values():
        assert row["heart_rate_change_bpm"] < 0.0


def test_k6_el_par_no_resuelve_f2_y_lo_dice():
    data = cm.the_tone_pairing_consequence()
    assert data["the_extraction_channel_stays_dead"] is True
    for row in data["per_case"].values():
        assert row["exhaustion_still_undefined"] is True
    assert "`F-2`" in data["grounding"]["what_it_does_not_resolve"]


def test_k7_el_par_no_es_un_cambio_de_perfil_y_nada_lo_lee():
    data = cm.the_tone_pairing_consequence()
    assert data["nothing_reads_it"] is True
    # El perfil publicado de la familia sigue con su ganancia en 0,0 después de medir el par.
    import test_mechanism_matrix_analysis as mm
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        assert float(mm._open(cm.GI_FAMILY, case_id).profile.deficit_to_tone_gain) == 0.0
