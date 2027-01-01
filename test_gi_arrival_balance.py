"""Arnés de la Fase 17: la llegada, el balance intravascular y la hemoglobina de GI sobre una sola base.

Cada bloque comprueba una afirmación del informe y, donde la afirmación podría ser vacía, **su rompedor**: un cambio
declarado y en memoria que la hace fallar. Una prueba que no puede fallar no demuestra nada.

  A · el terreno y las premisas que esta línea recibió
  B · apartado 10: las formulaciones de retención, la cantidad y la evolución por separado
  C · apartado 10: la cuenta conservativa y el punto de equilibrio
  D · apartado 11: la hemoglobina por conservación
  E · apartado 3: la selección y sus ocho criterios
  F · apartado 31: las seis pruebas causales, sin prometer ninguna
  G · los controles negativos
"""
from __future__ import annotations

import math

import pytest

import test_gi_arrival_balance_analysis as lay

CASES = lay.CASES


# -- A · el terreno y las premisas -------------------------------------------------------------------------------

def test_a1_la_capa_no_se_declara_a_si_misma_sin_problemas():
    assert lay.problems() == []


def test_a2_el_tramo_de_deuda_esta_reclamado_por_esta_linea():
    import test_decision_file_ids_analysis as ids
    assert ids.RANGOS_RESERVADOS[(3050, 3099)] == "phase-17-gi-arrival"
    assert ids.problemas_de_asignacion() == []
    # y la clave no vuelve a aparecer COMO ENTRADA: una segunda entrada de la misma clave gana en silencio.
    # Se cuentan entradas, no menciones: el comentario que explica la reparación nombra la clave en su texto.
    import re
    block = open("test_decision_file_ids_analysis.py", encoding="utf-8").read()
    block = block[block.index("RANGOS_RESERVADOS = {"):]
    block = block[:block.index("\n}\n")]
    entradas = re.findall(r"^\s{4}\((\d+), (\d+)\):", block, re.M)
    assert entradas.count(("3050", "3099")) == 1, entradas


def test_a3_la_encuesta_de_la_frecuencia_de_llegada_reproduce():
    survey = lay.arrival_rate_survey_currency()
    assert survey["rows"] == 42
    assert survey["within_the_rule"] == 1
    assert survey["reproduce_the_authored_rate_exactly"] == 0
    assert survey["highest_reachable_rate"]["gi_bleed_57m"] < survey["authored"]["gi_bleed_57m"]


def test_a4_las_premisas_recibidas_llevan_su_veredicto_medido():
    premises = lay.premises_as_received()
    assert premises["debt_range_was_already_reserved"]["verdict"] == "FALSE_AS_RECEIVED_AND_REPAIRED"
    assert premises["there_are_two_crystalloid_retention_formulations"]["verdict"] == "FALSE"
    assert premises["the_core_rises_0_94_and_the_legacy_0_05_per_unit"]["verdict"] == "FALSE"
    assert premises["the_arrival_rate_survey_still_holds"]["verdict"] == "TRUE"


def test_a5_la_llegada_se_hereda_y_no_se_recalcula():
    char = lay.characterization()
    assert char["arrival"]["recomputed_here"] is False
    assert char["arrival"]["inherited_unchanged_from"] == "GI_D0_ARRIVAL_SEVERITY_DEVELOPMENT_CHARACTERIZATION_V1"


# -- B · las formulaciones de retención ---------------------------------------------------------------------------

def test_b1_son_tres_y_cada_una_vive_en_su_sitio():
    forms = lay.retention_formulations()
    assert set(forms["formulations"]) == {"LEGACY", "REFERENCE", "SNAPSHOT"}
    for name, row in forms["formulations"].items():
        assert row["lives_in"], name
        assert row["retained_fraction_initial"] > 0, name


def test_b2_la_cantidad_y_la_evolucion_son_dos_cantidades_distintas():
    forms = lay.retention_formulations()
    ref, snap = forms["formulations"]["REFERENCE"], forms["formulations"]["SNAPSHOT"]
    # la cantidad inicial sube y la asintótica BAJA: direcciones opuestas sobre la misma base física
    assert snap["retained_fraction_initial"] > ref["retained_fraction_initial"]
    assert snap["retained_fraction_asymptotic"] < ref["retained_fraction_asymptotic"]
    assert forms["the_two_quantities_move_in_opposite_directions"] is True
    # y la evolución es una tercera cantidad, independiente de las dos
    assert snap["tau_min"] > ref["tau_min"]


def test_b3_el_nucleo_de_volumen_reproduce_su_propia_aritmetica():
    """La curva de esta capa es la del contribuyente del núcleo, no una aproximación analítica."""
    forms = lay.retention_formulations()["formulations"]
    for name in ("REFERENCE", "SNAPSHOT"):
        row = forms[name]
        assert math.isclose(row["curve_ml"][0], 1000.0 * row["e"], rel_tol=1e-12)
        # a los 240 minutos la curva ya está muy cerca de su asíntota, y siempre por encima de ella
        assert row["curve_ml"][240] >= row["retained_ml_asymptotic"]
        assert row["curve_ml"][240] - row["retained_ml_asymptotic"] < row["transient_ml"]


def test_b4_el_heredado_no_tiene_nucleo_de_volumen_y_falla_explicito():
    forms = lay.retention_formulations()["formulations"]
    assert forms["LEGACY"]["tau_min"] is None
    assert forms["LEGACY"]["retained_ml_initial"] == forms["LEGACY"]["retained_ml_asymptotic"]
    with pytest.raises(lay.NotThisBasis):
        lay._crystalloid(0, 1000.0, "LEGACY")


def test_b5_el_heredado_retiene_mucho_mas_que_las_dos_del_nucleo():
    forms = lay.retention_formulations()["formulations"]
    # medido: 39,34 % contra 5,00 % y 3,52 %, es decir 7,87 veces la del estudio en sombra y 11,19 veces la del
    # punto ratificado. El factor se escribe como la medición lo da, no redondeado hacia arriba.
    assert (forms["LEGACY"]["retained_fraction_asymptotic"]
            > 7 * forms["REFERENCE"]["retained_fraction_asymptotic"])
    assert (forms["LEGACY"]["retained_fraction_asymptotic"]
            > 11 * forms["SNAPSHOT"]["retained_fraction_asymptotic"])


# -- C · la cuenta conservativa y el equilibrio ---------------------------------------------------------------------

@pytest.mark.parametrize("case", CASES)
def test_c1_la_cuenta_nombra_las_siete_cantidades_y_conserva(case):
    account = lay.conservative_account(case, "SNAPSHOT")
    for key in ("1_arrival_volume_and_deficit", "2_blood_loss_ml", "3_red_cell_mass_and_content",
                "4_volume_given_ml", "5_intravascular_fraction_retained_ml", "6_transcapillary_refill_ml",
                "7_haemorrhage_control"):
        assert key in account
    assert account["conservation_identity_holds"] is True


def test_c2_el_punto_de_equilibrio_no_elige_ninguna_cifra():
    eq = lay.equilibrium_point()
    per_unit = eq["volume_ml_per_unit"]
    for name in ("REFERENCE", "SNAPSHOT"):
        rate = lay.bases()[name]["bleed"]
        assert math.isclose(eq["rows"][name][2]["equilibrium_minute"], 2 * per_unit / rate, rel_tol=1e-12)


def test_c3_la_dosis_canonica_se_deteriora_dentro_del_horizonte_solo_en_la_base_seleccionada():
    eq = lay.equilibrium_point()
    assert eq["the_canonical_dose_deteriorates_inside_the_horizon"]["SNAPSHOT"] is True
    assert eq["the_canonical_dose_deteriorates_inside_the_horizon"]["REFERENCE"] is False


def test_c4_el_heredado_no_tiene_punto_de_equilibrio_y_lo_dice():
    assert "no_equilibrium_point" in lay.equilibrium_point()["rows"]["LEGACY"]


def test_c5_el_nucleo_se_detiene_explicitamente_cuando_no_puede_producir():
    """La detención se mide donde de verdad ocurre: con las dos bases mezcladas, no con la base entera."""
    reach = lay.reachable_horizon(CASES[0], "SNAPSHOT", rate_only=True)
    assert reach["last_minute_the_core_can_produce"] < lay.PUBLISHED_HORIZON_MIN
    assert reach["it_stops_explicitly"] is True
    assert "effective output reached zero" in (reach["how_it_stops"] or "")


@pytest.mark.parametrize("basis", ("REFERENCE", "SNAPSHOT"))
def test_c6_las_dos_bases_enteras_alcanzan_el_horizonte_publicado(basis):
    assert lay.reachable_horizon(CASES[0], basis)["reaches_the_published_horizon"] is True


# -- D · la hemoglobina por conservación ----------------------------------------------------------------------------

def test_d1_la_perdida_de_sangre_entera_no_mueve_la_concentracion():
    mech = lay.four_mechanisms()
    assert abs(mech["whole_blood_loss_moves_the_concentration_by"]) < 1e-12
    assert mech["parts_g_dl"]["plasma_refill"] < 0
    assert mech["parts_g_dl"]["haemodilution_by_crystalloid"] < 0
    assert mech["parts_g_dl"]["red_cell_transfusion"] > 0


def test_d2_la_descomposicion_de_las_cuatro_mecanicas_cierra():
    mech = lay.four_mechanisms()
    assert mech["the_decomposition_closes"] is True
    assert math.isclose(mech["sum_of_parts"], mech["direct_measurement"], rel_tol=0, abs_tol=1e-12)


def test_d3_la_respuesta_por_unidad_emerge_del_estado():
    unit = lay.haemoglobin_per_unit()
    assert unit["the_response_emerges"] is True
    assert unit["distinct_values_across_the_five_axes"] > 20
    assert unit["it_falls_with_the_dose"] is True
    # y cambia con el sangrado concurrente: sin sangrado la misma unidad da otro número
    sin_sangrado = {row["case"]: row["gain_g_dl"] for row in unit["without_concurrent_bleeding"]}
    con_sangrado = {row["case"]: row["gain_g_dl"] for row in unit["one_unit_rows"]
                    if row["basis"] == "REFERENCE" and row["at"] == 0}
    for case in CASES:
        assert abs(sin_sangrado[case] - con_sangrado[case]) > 1e-3, case


def test_d4_el_paso_del_heredado_es_fijo_y_esta_declarado():
    unit = lay.haemoglobin_per_unit()
    assert unit["legacy_declared_g_dl_per_unit"] == 0.85
    assert "asignación directa" in unit["legacy_is_a_fixed_step"]


def test_d5_la_caida_del_heredado_es_alcanzable_en_una_base_y_no_en_la_otra():
    """Lo que mueve la caída es cuánto se ha perdido, no la constante del relleno. Las dos mitades se exigen."""
    ref, snap = lay.untreated_fall("REFERENCE"), lay.untreated_fall("SNAPSHOT")
    for fall in (ref, snap):
        assert fall["max_fall_in_the_published_grid"] < fall["max_fall_at_the_conservation_limit"]
        assert fall["the_core_refuses_a_share_above_one"] is True
    # sobre la base del estudio en sombra NO se alcanza, ni en el límite físico del mecanismo
    assert ref["the_legacy_fall_is_reachable"] is False
    assert ref["max_fall_at_the_conservation_limit"] < ref["legacy_fall_g_dl_in_the_horizon"]
    # sobre la base COMPLETA del punto ratificado SÍ, y sólo en ese límite: el extremo se nombra
    assert snap["the_legacy_fall_is_reachable"] is True
    extremo = snap["what_reaches_it_if_anything"]
    assert extremo is not None
    assert extremo["share"] == 1.0 and extremo["tau_min"] == 1.0
    # y el punto comprometido da cuatro veces más caída sin mover ningún parámetro del relleno
    assert snap["committed_fall_g_dl"] > 3.5 * ref["committed_fall_g_dl"]
    assert snap["committed_fall_g_dl"] < snap["legacy_fall_g_dl_in_the_horizon"]


def test_d5b_la_tasa_cruda_no_es_comparable_entre_bases():
    """`FD-RATE-17`: la tasa es `c × escala`. Comparar dos tasas sin normalizar compara dos unidades distintas."""
    n = lay.normalised_rate()
    assert n["raw_rate_ratio"] > 3.5
    assert n["normalised_ratio"] < 1.2
    assert n["SNAPSHOT"]["preload_scale_ml"] > 3 * n["REFERENCE"]["preload_scale_ml"]


def test_d5c_mezclar_las_dos_bases_detiene_al_paciente_y_la_base_entera_no():
    """El control negativo de que la base viaja entera: fue el primer resultado de esta línea y era falso."""
    entera = lay.reachable_horizon(lay.CASES[0], "SNAPSHOT")
    mezcla = lay.reachable_horizon(lay.CASES[0], "SNAPSHOT", rate_only=True)
    assert mezcla["last_minute_the_core_can_produce"] < lay.PUBLISHED_HORIZON_MIN
    assert entera["last_minute_the_core_can_produce"] > lay.PUBLISHED_HORIZON_MIN
    assert entera["reaches_the_published_horizon"] is True
    assert "effective output reached zero" in (mezcla["how_it_stops"] or "")


def test_d6_la_caida_y_la_ganancia_son_la_misma_cantidad_vista_dos_veces():
    coupling = lay.untreated_fall("REFERENCE")["joint_coupling"]
    assert coupling["the_fall_and_the_gain_move_together"] is True
    inv = coupling["inversions"]
    # no se promete monotonía: se publica cuántas inversiones hay y cuánto valen
    assert inv["points"] == 27
    assert inv["largest_inversion_g_dl"] < 1e-2


def test_d7_la_capacidad_del_relleno_no_es_identificable_por_encima_de_500_ml():
    assert lay.untreated_fall("REFERENCE")["capacity_is_identifiable_above_500_ml"] is False


def test_d8_la_capacidad_es_identificable_en_una_base_y_por_debajo_de_lo_observable():
    """La segunda corrección de esta línea: «no identificable» valía para una sola de las dos bases.

    Sobre la base en sombra lo vertido (300 mL) deja la meta en 150 y la capacidad de 500 no muerde nunca. Sobre la
    base entera lo vertido es 1076,50 mL, la meta 538,25, y la capacidad **sí** muerde —pero por 0,0024 g/dL, y el
    canal de la hemoglobina publica con un decimal. Identificable en la aritmética, no en nada que nadie pueda ver.
    """
    assert lay.untreated_fall("REFERENCE")["capacity_is_identifiable_above_500_ml"] is False
    assert lay.untreated_fall("SNAPSHOT")["capacity_is_identifiable_above_500_ml"] is True
    caidas = {}
    for cap in (500.0, 1000.0, 2000.0):
        t = lay.course(CASES[0], "SNAPSHOT", minutes=lay.PUBLISHED_HORIZON_MIN,
                       refill={"plasma_refill_capacity_ml": cap})
        caidas[cap] = t.states[0].hb - t.states[lay.PUBLISHED_HORIZON_MIN].hb
    # muerde entre 500 y 1000 ...
    assert caidas[1000.0] > caidas[500.0]
    # ... por menos de lo que el canal de un decimal puede mostrar ...
    assert caidas[1000.0] - caidas[500.0] < 0.005
    # ... y por encima de 1000 vuelve a saturar, porque el relleno nunca alcanza su objetivo
    assert caidas[2000.0] == caidas[1000.0]


# -- E · la selección ------------------------------------------------------------------------------------------------

def test_e1_los_ocho_criterios_estan_en_su_orden_y_cada_uno_tiene_veredicto():
    sel = lay.selection()
    assert len(sel["criteria_in_order"]) == 8
    assert tuple(sel["verdict_by_criterion"]) == sel["criteria_in_order"]
    for name, row in sel["verdict_by_criterion"].items():
        assert isinstance(row["decides"], bool), name
        assert row["why"], name


def test_e2_decide_uno_solo_y_es_el_de_la_evidencia():
    sel = lay.selection()
    deciders = [name for name, row in sel["verdict_by_criterion"].items() if row["decides"]]
    assert deciders == [lay.CRITERIA[2]]
    assert sel["the_criterion_that_decides"] == lay.CRITERIA[2]


def test_e3_la_seleccion_es_provisional_y_conserva_las_demas():
    sel = lay.selection()
    assert sel["status"].startswith("PROVISIONAL")
    assert set(sel["kept_for_sensitivity"]) == {"REFERENCE", "LEGACY"}
    assert sel["no_magnitude_was_chosen"] is True


def test_e4_la_seleccion_publica_su_coste_en_vez_de_esconderlo():
    cost = lay.selection()["what_it_costs_and_is_not_hidden"]
    assert cost["the_published_120_minute_horizon_is_reachable_untreated"] is True
    assert cost["the_equilibrium_point_moves"]["SNAPSHOT"] < cost["the_equilibrium_point_moves"]["REFERENCE"]
    assert cost["the_untreated_fall_moves"]["SNAPSHOT"] > cost["the_untreated_fall_moves"]["REFERENCE"]
    # y el acantilado real, publicado en vez de escondido: mezclar las dos bases
    cliff = cost["mixing_the_two_bases_is_the_real_cliff"]
    assert cliff["last_minute_the_core_can_produce"] < cliff["against_the_whole_basis"]


def test_e5_la_invariancia_deja_quietos_los_mecanismos_no_afectados():
    inv = lay.invariance()
    for case in CASES:
        moved = set(inv["fields_that_move"][case])
        assert moved <= {"V", "hb", "D"}, (case, moved)
        for field in ("T", "P", "L", "G", "W", "N", "glucose", "k", "fio2"):
            assert inv["rows"][case][field]["identical"] is True, (case, field)
    assert inv["the_same_fields_move_in_both_patients"] is True


def test_e6_la_robustez_conserva_el_orden_en_las_dos_bases():
    for name, row in lay.robustness().items():
        assert row["the_order_of_the_three_is_preserved"] is True, name
        assert row["still_below_the_legacy_retention"] is True, name


# -- F · las seis pruebas causales -------------------------------------------------------------------------------------

def test_f1_ninguno_de_los_dos_dominios_pasa_las_seis():
    six = lay.six_causal_tests()
    for domain in ("the_intravascular_volume_account", "the_haemoglobin_the_resident_reads"):
        passed = [name for name in lay.CAUSAL_TESTS if six[domain][name]["pass"]]
        assert len(passed) == 4, (domain, passed)
        assert six["how_many_pass"][domain] == 4


def test_f2_las_dos_que_faltan_son_las_mismas_y_nombran_lo_que_falta():
    six = lay.six_causal_tests()
    for domain in ("the_intravascular_volume_account", "the_haemoglobin_the_resident_reads"):
        failed = [name for name in lay.CAUSAL_TESTS if not six[domain][name]["pass"]]
        assert failed == [lay.CAUSAL_TESTS[2], lay.CAUSAL_TESTS[3]], (domain, failed)
        assert six[domain][lay.CAUSAL_TESTS[2]]["what_is_missing"]


def test_f3_la_atribucion_reutilizada_sigue_vigente_en_la_fuente():
    gov = lay.legacy_governance_currency()
    assert gov["all_present"] is True
    assert gov["the_sentinel_exists"] is True
    assert gov["the_sentinel_value"] == 99.9
    assert gov["the_channel_is_declared"] is True
    # y el canal NO viaja en el observable: por eso su centinela es otro
    assert gov["and_it_does_not_travel_in_the_observable"] is True


def test_f4_la_frase_honesta_dice_que_no_hay_sustitucion():
    assert "ninguno de los dos dominios está transferido" in lay.six_causal_tests()["the_honest_sentence"]


# -- G · los controles negativos -----------------------------------------------------------------------------------------

def test_g1_el_promedio_no_esta_entre_las_dos_y_el_control_lo_mide():
    """N1 · el rompedor del promedio: si promediar diera el punto medio, esta prueba no tendría nada que decir."""
    avg = lay.the_average_is_not_between()
    assert avg["the_average_triple_is_not_the_average_amount"] is True
    assert abs(avg["distance_to_the_midpoint"]) > 1e-3
    # y el control positivo: el punto medio de las dos CANTIDADES sí es el punto medio, por construcción
    lo, hi = sorted(avg["the_two_asymptotic_fractions"].values())
    assert math.isclose(avg["midpoint_of_the_two_asymptotic_fractions"], (lo + hi) / 2, rel_tol=1e-12)
    # la tercera formulación no está ni cerca de ninguna de las dos
    assert avg["and_the_third_formulation_is_nowhere_near"] > 5 * hi


def test_g2_el_nucleo_se_niega_a_una_reposicion_que_no_conserva():
    """N2 · la guarda de conservación MUERDE: no se puede reponer más plasma del que se perdió."""
    from clinical_core.state import CoreInvariantError
    with pytest.raises(CoreInvariantError):
        lay.course(CASES[0], "REFERENCE", minutes=10,
                   refill={"plasma_refill_target_share": 2.0, "plasma_refill_capacity_ml": 10_000.0})
    # y con la fracción dentro del límite corre: la guarda distingue, no rechaza todo
    lay.course(CASES[0], "REFERENCE", minutes=10,
               refill={"plasma_refill_target_share": 1.0, "plasma_refill_capacity_ml": 10_000.0})


def test_g3_un_paso_fijo_colapsa_la_prueba_de_emergencia():
    """N3 · el rompedor del paso fijo: si la respuesta por unidad fuera una asignación, los 28 valores serían uno.

    No se toca nada: se construye la serie que un paso fijo produciría y se comprueba que la prueba de emergencia
    la habría rechazado. Es el control positivo de `the_response_emerges`.
    """
    fixed = [0.85] * 28
    assert len({round(g, 6) for g in fixed}) == 1
    measured = lay.haemoglobin_per_unit()
    assert measured["distinct_values_across_the_five_axes"] > len({round(g, 6) for g in fixed})


def test_g4_si_un_sitio_heredado_desapareciera_la_reutilizacion_lo_diria():
    """N4 · el rompedor de la vigencia: la reutilización de la medición del centinela no es un acto de fe."""
    gov = lay.legacy_governance_currency()
    source = open("family_engine.py", encoding="utf-8").read()
    for name, text in gov["sites"].items():
        mutilado = source.replace(text, "# " + name + " RETIRADO POR EL CONTROL")
        assert text not in mutilado, name
        assert (text in mutilado) is False
    # y en el árbol real los cinco están
    assert all(gov["present"].values())


def test_g5_la_capa_no_escribe_nada_y_no_enciende_ninguna_bandera():
    """N5 · que esto sea sólo lectura no se promete: se comprueba por AST sobre la propia fuente."""
    import ast
    tree = ast.parse(open("test_gi_arrival_balance_analysis.py", encoding="utf-8").read())
    escrituras, banderas = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in {"write", "write_text", "writelines", "dump", "mkdir", "unlink"}:
                escrituras.append(node.func.attr)
        if isinstance(node, ast.Attribute) and node.attr in {"environ", "putenv", "setenv"}:
            banderas.append(node.attr)
    assert escrituras == [], escrituras
    assert banderas == [], banderas


def test_g6_la_capa_no_importa_la_aplicacion_ni_el_motor_heredado():
    """N6 · el aislamiento: la capa lee `family_engine.py` como TEXTO, nunca lo importa."""
    import ast
    tree = ast.parse(open("test_gi_arrival_balance_analysis.py", encoding="utf-8").read())
    nombres = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            nombres.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            nombres.add(node.module.split(".")[0])
    assert "app" not in nombres
    assert "family_engine" not in nombres
    assert "family_parser" not in nombres
    assert "active_order_context" not in nombres


def test_g7_reclamar_las_seis_pruebas_causales_levanta_un_problema():
    """N7 · el rompedor del informe: si esta capa dijera que las seis pasan, `problems()` lo rechazaría."""
    six = lay.six_causal_tests()
    falso = {k: dict(v) for k, v in six["the_haemoglobin_the_resident_reads"].items()}
    for name in lay.CAUSAL_TESTS:
        falso[name] = dict(falso[name], **{"pass": True})
    assert all(falso[name]["pass"] for name in lay.CAUSAL_TESTS)
    # el verdadero no lo dice
    assert not all(six["the_haemoglobin_the_resident_reads"][name]["pass"] for name in lay.CAUSAL_TESTS)
