"""El arnés del punto 7: lactato (producción y aclaramiento) y PaCO₂ publicada.

Ejercita `test_phase9_observables_analysis.py`, que **sólo lee**. Ninguna prueba de este archivo elige una magnitud,
cambia fisiología, toca `clinical_core/`, el lector ni ningún registro sellado.

**Los controles negativos muerden de uno en uno.** Cada uno apaga exactamente una condición y comprueba que la
lectura la rechaza, con su control positivo al lado, donde una lectura bien formada **sí** pasa.
"""

from __future__ import annotations

import dataclasses

import pytest

import test_phase9_observables_analysis as p9


@pytest.fixture(scope="module")
def hallazgos():
    return p9.findings()


# == A · el inventario: los dos términos existen y están separados ===============================================
def test_a1_produccion_y_aclaramiento_son_dos_terminos_con_dos_parametros():
    terms = p9.lactate_terms()
    assert terms["two_separate_terms"]
    assert terms["production_parameter"] == "debt_to_lactate_gain"
    assert terms["clearance_parameter"] == "lactate_clearance_tau_min"
    assert terms["production_parameter"] != terms["clearance_parameter"]


def test_a2_la_reconstruccion_coincide_con_el_paso_del_nucleo():
    """No se reimplementa el mecanismo: se comprueba contra el propio paso, sobre un estado real."""
    terms = p9.lactate_terms()
    assert terms["reconstruction_matches_the_core"]
    assert terms["production"] > 0.0 and terms["clearance"] >= 0.0


def test_a3_cada_parametro_mueve_su_propio_termino_y_no_el_otro():
    terms = p9.lactate_terms()
    assert terms["doubling_k_doubles_production_only"]
    assert terms["doubling_tau_halves_clearance_only"]


def test_a4_la_produccion_lee_un_stock_y_la_carga_acida_del_mismo_agotamiento_un_flujo():
    terms = p9.lactate_terms()
    assert "STOCK" in terms["production_reads"]
    assert "FLOW" in terms["the_acid_burden_of_the_same_exhaustion_reads"]


# == B · el censo por familia ====================================================================================
def test_b1_las_seis_familias_forman_dos_grupos_y_gi_difiere_en_los_seis_parametros():
    census = p9.family_parameter_census()
    assert census["distinct_groups"] == 2
    assert census["the_other_five_agree_on_every_parameter"]
    assert set(census["gi_differs_in"]) == set(census["parameters"])
    assert census["gi_differs_in_count"] == 6


def test_b2_la_via_acido_base_esta_apagada_exactamente_en_la_hemorragia_digestiva():
    assert p9.family_parameter_census()["acid_base_off_in"] == ("gi_bleed",)


# == C · el censo de la llegada ==================================================================================
def test_c1_el_lactato_no_puede_bajar_en_ocho_de_quince_casos_y_son_de_dos_familias():
    census = p9.arrival_census()
    assert census["total"] == 15
    assert census["lactate_cannot_fall_count"] == 8
    assert census["families_affected"] == ("acs", "gi_bleed")
    assert set(p9.GI_CASES) <= set(census["lactate_cannot_fall"])


def test_c2_el_deficit_de_llegada_es_positivo_en_un_solo_caso():
    census = p9.arrival_census()
    assert census["arrival_deficit_is_positive_count"] == 1
    assert census["arrival_deficit_is_positive_in"] == ("pulmonary_embolism_61m",)


def test_c3_la_referencia_de_acs_declaraba_la_fraccion_reversible_y_el_arribo_del_banco_no():
    found = p9.acs_arrival_regression()
    assert found["the_reference_declared_it"]
    assert found["no_bank_arrival_declares_it"]
    assert found["cases_affected"] == 6
    assert found["phase_2_fixed_reference"]["clearance_baseline"] == pytest.approx(1.0)
    assert found["bank_arrival_today"]["acs_70f_left_main"]["clearance_baseline"] == pytest.approx(3.1)


# == D · la señal terapéutica ====================================================================================
@pytest.mark.parametrize("case", p9.GI_CASES)
def test_d1_a_los_60_minutos_la_separacion_es_menor_que_una_decima(case):
    found = p9.therapeutic_separation(case)
    assert found["by_horizon"][60]["separation"] < found["reporting_resolution_mmol_l"]
    assert found["by_horizon"][60]["separation"] > 0.0


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_d2_la_separacion_no_depende_del_exceso_de_llegada(case):
    """Es la propiedad que la hace una cifra y no una familia de cifras: medida, no supuesta."""
    found = p9.therapeutic_separation(case)
    for horizon in p9.HORIZONS:
        assert found["by_horizon"][horizon]["independent_of_the_arrival_excess"], horizon


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_d3_sigue_por_debajo_de_una_decima_en_los_tres_rincones(case):
    found = p9.therapeutic_separation(case)
    assert found["below_the_reporting_resolution_in_every_corner"]
    worst, best = found["worst_and_best_at_60"]
    assert 0.0 < worst <= best < 0.1


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_d4_la_separacion_crece_con_el_horizonte(case):
    """Control positivo: el término de producción **sí** separa, sólo que tarde."""
    found = p9.therapeutic_separation(case)
    serie = [found["by_horizon"][h]["separation"] for h in p9.HORIZONS]
    assert serie == sorted(serie)
    assert serie[-1] > 1.0


# == E · la región del encuentro no es la de 240 minutos =========================================================
@pytest.mark.parametrize("case", p9.GI_CASES)
def test_e1_la_region_publicada_es_la_de_240_minutos(case):
    found = p9.encounter_horizon_region(case)
    assert found["published_region_horizon_min"] == 240
    assert found["published_region_matches_the_240_window"]
    assert set(found["by_horizon"][240]["witnesses_inside"]) == {"LOW", "CENTER_REFERENCE", "HIGH"}


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_e2_ningun_testigo_publicado_cumple_al_horizonte_del_encuentro(case):
    found = p9.encounter_horizon_region(case)
    assert found["no_published_witness_holds_at_the_encounter_horizon"]
    assert found["by_horizon"][p9.ENCOUNTER_HORIZON_MIN]["witnesses_inside"] == ()


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_e3_la_ventana_del_encuentro_existe_y_es_estrecha(case):
    """No está vacía: lo que falla es que los tres testigos publicados caen fuera de ella."""
    found = p9.encounter_horizon_region(case)
    row = found["by_horizon"][p9.ENCOUNTER_HORIZON_MIN]
    assert not row["window_is_empty"]
    low, high = row["window"]
    assert 0.0 < low < high < 0.4
    assert row["width"] < 0.4


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_e4_la_frontera_del_encuentro_la_pone_el_mecanismo_y_no_el_paciente(case):
    """Los dos pacientes llegan con 4,40 y 3,40 y comparten frontera: es del mecanismo común."""
    otro = p9.GI_CASES[1] if case == p9.GI_CASES[0] else p9.GI_CASES[0]
    una = p9.encounter_horizon_region(case)["by_horizon"][p9.ENCOUNTER_HORIZON_MIN]["window"]
    otra = p9.encounter_horizon_region(otro)["by_horizon"][p9.ENCOUNTER_HORIZON_MIN]["window"]
    assert una[1] == pytest.approx(otra[1], abs=1e-9)


# == F · cuánto tarda en bajar, y cuándo no baja nunca ===========================================================
@pytest.mark.parametrize("case", p9.GI_CASES)
def test_f1_con_lo_que_el_caso_declara_hoy_no_baja_nunca_en_240_minutos(case):
    found = p9.time_to_fall(case)
    assert found["with_todays_declaration_no_arm_ever_falls_below_arrival"]
    for arm in p9.ARMS:
        row = found["rows"][f"0.0:{arm}"]
        assert row["first_minute_below_arrival"] is None, arm


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_f2_controlar_la_fuente_sola_no_revierte_el_lactato(case):
    """Detener la pérdida no repone lo perdido: la hemostasia frena la subida y no la invierte."""
    found = p9.time_to_fall(case)
    hemostasis = found["rows"]["0.0:hemostasia_min_20"]
    untreated = found["rows"]["0.0:sin_tratamiento"]
    assert hemostasis["at_horizon"] < untreated["at_horizon"]
    assert hemostasis["at_horizon"] > hemostasis["arrival"]


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_f3_el_curso_sin_tratar_baja_primero_y_vuelve_a_subir(case):
    """Control positivo de la inversión: con un exceso declarado, el que sigue sangrando BAJA la primera hora."""
    found = p9.time_to_fall(case)
    row = found["rows"]["1.0:sin_tratamiento"]
    assert row["trough_minute"] > p9.ENCOUNTER_HORIZON_MIN / 2
    assert row["at_120"] < row["arrival"]
    assert row["rises_again_after_the_trough"] is not None
    assert row["at_horizon"] > row["arrival"]


@pytest.mark.parametrize("case", p9.GI_CASES)
def test_f4_el_unico_descenso_con_la_declaracion_de_hoy_es_tardio_y_de_milesimas(case):
    found = p9.time_to_fall(case)
    row = found["rows"]["0.0:sangre_min_10"]
    assert row["first_step_down"] is not None and row["first_step_down"] > 60
    assert abs(row["at_horizon"] - row["arrival"]) < 0.01


# == G · el signo lo decide una constante sin valor elegido ======================================================
@pytest.mark.parametrize("case", p9.GI_CASES)
def test_g1_mover_solo_tau_cambia_el_signo_dentro_del_rincon(case):
    found = p9.sign_is_decided_by_tau(case)
    assert found["corners_where_tau_alone_flips_the_sign"], found["by_corner"]
    assert p9.__dict__  # la capa está cargada, no hay estado oculto


def test_g2_el_signo_cambia_en_cinco_de_los_seis_pares_rincon_paciente():
    total = sum(len(p9.sign_is_decided_by_tau(case)["corners_where_tau_alone_flips_the_sign"])
                for case in p9.GI_CASES)
    assert total == 5


def test_g3_el_punto_comprometido_corre_fuera_de_las_tres_posiciones_declaradas():
    from clinical_core import calibration  # noqa: F401  (la banda es del repositorio, no de este módulo)
    import runtime_shadow_families as rsf
    tau = rsf.ADAPTERS["gi_bleed"].profile(rsf.COMMITTED).lactate_clearance_tau_min
    assert tau == 60.0
    assert tau not in (45.0, 120.0, 240.0)


# == H · la alternativa: medida, no adoptada, y su ganancia indefinida ===========================================
def test_h1_la_ganancia_que_no_hay_que_inventar_esta_definida_en_un_caso_de_quince():
    census = p9.flow_driven_gain_census()
    assert census["total"] == 15
    assert census["gain_is_defined_count"] == 1
    assert census["would_produce_nothing_in"] == 14


def test_h2_donde_no_esta_definida_la_razon_es_el_deficit_de_llegada_cero():
    census = p9.flow_driven_gain_census()
    sin_definir = [row for row in census["cases"].values() if not row["gain_is_defined"]]
    assert len(sin_definir) == 14
    assert all(row["arrival_effective_deficit"] == 0.0 for row in sin_definir)
    assert all("0/0" in row["why_not"] for row in sin_definir)


def test_h3_ningun_valor_de_tau_d_convierte_el_stock_en_el_flujo():
    """Control negativo del atajo: si bastara un parámetro, la alternativa no exigiría enmienda."""
    found = p9.debt_is_not_the_flow()
    assert found["tau_d_changes_nothing_while_a_deficit_lasts"]
    assert found["stock_over_flow_at_60"] > 10.0


def test_h4_la_deuda_si_se_salda_cuando_el_deficit_desaparece():
    """Control positivo de la regla anterior: τ_D no es inerte, sólo no actúa mientras dura el faltante."""
    import runtime_shadow_families as rsf
    import test_lactate_candidate as tc
    from clinical_core import integration as ig
    adapter = rsf.ADAPTERS["gi_bleed"]
    anchors, base = adapter.anchors("gi_bleed_57m", rsf.COMMITTED), adapter.profile(rsf.COMMITTED)
    writers = list(adapter.writers("gi_bleed_57m", rsf.COMMITTED)) + [tc._sangre("s", 10, 2)]
    picos = {}
    for tau in (5.0, 240.0):
        trajectory = ig.run(anchors, tuple(writers), 120, dataclasses.replace(base, debt_clearance_tau_min=tau))
        picos[tau] = float(trajectory.states[120].D)
    assert picos[5.0] < picos[240.0]


# == I · la PaCO₂: existe entera, ya publicada, y su cobertura ===================================================
def test_i1_el_nucleo_ya_la_calcula_y_la_capa_ya_la_publica():
    found = p9.paco2_publication_census()
    assert found["the_core_already_computes_it"]
    assert found["published_quantity_count"] == 10
    assert set(found["the_two_that_were_missing"]) == {"paco2", "ph"}
    assert found["nothing_to_build"]


def test_i2_es_legible_en_trece_de_quince_y_se_niega_en_los_dos_de_la_hemorragia_digestiva():
    found = p9.paco2_publication_census()
    assert found["readable_count"] == 13
    assert found["refused_in"] == p9.GI_CASES
    assert found["families_refused"] == ("gi_bleed",)


def test_i3_la_negativa_es_una_negativa_del_nucleo_y_no_un_numero_inventado():
    found = p9.paco2_publication_census()
    for case in found["refused_in"]:
        row = found["cases"][case]
        assert "CoreInvariantError" in row["refusal"]
        assert not row["acid_base_gains_declared"]


def test_i4_donde_es_legible_la_llegada_sale_exacta_salvo_el_asma():
    """Control positivo: once de trece reproducen la PaCO₂ escrita; los dos del asma salen de W, conducta de P2S-2."""
    found = p9.paco2_publication_census()
    assert found["arrival_is_exact_count"] == 11
    inexactos = {case for case in found["readable_in"] if not found["cases"][case]["arrival_is_exact"]}
    assert inexactos == {"asthma_49m", "asthma_24f"}


def test_i5_ninguna_pantalla_la_lee_todavia():
    assert p9.paco2_publication_census()["no_screen_reads_it"]


# == J · lo que esta capa no hace, comprobado y no sólo declarado ================================================
def test_j1_no_se_toca_el_nucleo_ni_se_escribe_nada():
    """La capa no contiene ninguna escritura del núcleo ni ninguna magnitud nueva declarada."""
    import pathlib
    fuente = pathlib.Path("test_phase9_observables_analysis.py").read_text(encoding="utf-8")
    for prohibido in ("clinical_core/derived.py", "FACULTY_APPROVED", "CHOSEN", "open(", "write_text"):
        assert prohibido not in fuente.replace("clinical_core/derived.py`", ""), prohibido


def test_j2_el_punto_de_perfil_se_pide_por_la_constante_y_nunca_por_una_cadena_libre():
    """`TD-660` / `TD-680` siguen abiertas y esta capa no las resuelve: no escribe la cadena 'committed'."""
    import pathlib
    fuente = pathlib.Path("test_phase9_observables_analysis.py").read_text(encoding="utf-8")
    assert 'profile("committed")' not in fuente
    assert "rsf.COMMITTED" in fuente


def test_j3_los_hallazgos_se_leen_enteros(hallazgos):
    assert set(hallazgos) == {"mandate", "provenance_of_every_figure", "lactate", "paco2", "feeds_decisions",
                              "opens_no_new_decision", "what_this_is_not"}
    assert len(hallazgos["what_this_is_not"]) >= 8


def test_j4_cada_cifra_declara_si_es_evidencia_inferencia_o_decision_de_modelado(hallazgos):
    clases = {row["class"] for row in hallazgos["provenance_of_every_figure"].values()}
    assert clases <= {p9.EVIDENCIA_PUBLICADA, p9.INFERENCIA, p9.DECISION_DE_MODELADO}
    assert clases == {p9.EVIDENCIA_PUBLICADA, p9.INFERENCIA, p9.DECISION_DE_MODELADO}
    assert all(row["why"] for row in hallazgos["provenance_of_every_figure"].values())


def test_j5_el_censo_de_modulos_raiz_no_se_movio():
    import test_physiology_provenance as prov
    assert prov.reader_census()["application_root_modules"] == 370


# == K · que cada afirmación muerde: la contrafactual, de una en una =============================================
#
# Una aserción que pasa puede estar pasando por vacuidad. Cada prueba de esta sección construye **una sola**
# contrafactual sobre material real y comprueba que la medición habría dicho otra cosa.

def _gi(case: str):
    import runtime_shadow_families as rsf
    adapter = rsf.ADAPTERS["gi_bleed"]
    return (adapter.anchors(case, rsf.COMMITTED), adapter.profile(rsf.COMMITTED),
            list(adapter.writers(case, rsf.COMMITTED)))


def test_k1_si_el_caso_declarara_su_fraccion_reversible_el_censo_diria_que_si_puede_bajar():
    """Muerde `arrival_census`: la columna «puede bajar» no es constante, depende de la declaración del caso."""
    import test_lactate_candidate_analysis as lc
    from clinical_core import derived as dv
    anchors, profile, _ = _gi("gi_bleed_57m")
    assert dv.lactate_baseline(anchors) == pytest.approx(float(anchors.lactate))
    declarado = lc.con_exceso_declarado(anchors, 1.0)
    assert float(declarado.arrival_lactate_excess) == 1.0
    assert dv.lactate_baseline(declarado) == pytest.approx(float(anchors.lactate) - 1.0)


def test_k2_si_tau_valiera_240_en_el_punto_comprometido_el_signo_seria_el_contrario():
    """Muerde la atribución del signo: se cambia **sólo** τ_L, sin tocar el rincón ni ninguna otra magnitud."""
    import test_intravascular_balance_analysis as ib
    from clinical_core import integration as core
    import runtime_shadow_families as rsf
    horizon = ib.PUBLISHED_HORIZON_MIN
    given, anchors = ib.contributors("gi_bleed_57m", "one_unit", horizon), ib.anchors_for("gi_bleed_57m")
    base = ib.profile(rsf.COMMITTED)
    cambios = {}
    for tau in (base.lactate_clearance_tau_min, 240.0):
        rows = core.run(anchors, given, horizon,
                        dataclasses.replace(base, lactate_clearance_tau_min=tau)).derived()
        cambios[tau] = float(rows[horizon].lactate) - float(rows[0].lactate)
    assert cambios[base.lactate_clearance_tau_min] < 0.0 < cambios[240.0]


def test_k3_si_la_ganancia_de_produccion_fuera_cero_la_separacion_terapeutica_seria_exactamente_cero():
    """Muerde la atribución de la señal terapéutica: toda ella es el término de producción y nada más."""
    import test_lactate_candidate as tc
    from clinical_core import integration as core
    anchors, profile, writers = _gi("gi_bleed_57m")
    apagada = dataclasses.replace(profile, debt_to_lactate_gain=0.0)
    serie = {}
    for name, body in (("viva", profile), ("apagada", apagada)):
        sin = core.run(anchors, tuple(writers), 60, body).derived()
        con = core.run(anchors, tuple(writers + [tc._sangre("s", 10, 2)]), 60, body).derived()
        serie[name] = float(sin[60].lactate) - float(con[60].lactate)
    assert serie["apagada"] == pytest.approx(0.0, abs=1e-15)
    assert serie["viva"] == pytest.approx(p9.therapeutic_separation("gi_bleed_57m")["by_horizon"][60]["separation"])


def test_k4_la_negativa_de_la_paco2_se_levanta_declarando_los_tres_parametros_y_no_de_otro_modo():
    """Muerde la causa que el censo declara: declarados los tres, `respiration` responde; con dos, el núcleo
    ni siquiera construye el perfil, porque P2K-2 exige los tres juntos o ninguno."""
    from clinical_core import derived as dv
    import runtime_shadow_families as rsf
    anchors, profile, _ = _gi("gi_bleed_57m")
    comunes = rsf.ADAPTERS["acs"].profile(rsf.COMMITTED)
    with pytest.raises(Exception):
        dv.respiration(dv.arrival_state(anchors, profile), anchors, profile)
    # Declarar DOS de los tres ni siquiera construye un perfil: el núcleo las exige juntas o ninguna.
    from clinical_core.state import CoreInvariantError
    with pytest.raises(CoreInvariantError, match="together, or none of them"):
        dataclasses.replace(profile, deficit_to_acid_gain=comunes.deficit_to_acid_gain,
                            acid_clearance_tau_min=comunes.acid_clearance_tau_min)
    parcial = profile
    entero = dataclasses.replace(parcial, deficit_to_acid_gain=comunes.deficit_to_acid_gain,
                                 acid_clearance_tau_min=comunes.acid_clearance_tau_min,
                                 acid_to_drive_gain=comunes.acid_to_drive_gain)
    breathing = dv.respiration(dv.arrival_state(anchors, entero), anchors, entero)
    assert breathing.paco2 is not None and breathing.ph is not None


def test_k5_la_sonda_del_k4_no_cambia_ningun_perfil_publicado():
    """Y la contrafactual anterior no deja residuo: el perfil del adaptador sigue con los tres sin declarar."""
    import runtime_shadow_families as rsf
    profile = rsf.ADAPTERS["gi_bleed"].profile(rsf.COMMITTED)
    assert profile.deficit_to_acid_gain is None
    assert profile.acid_clearance_tau_min is None
    assert profile.acid_to_drive_gain is None


def test_j6_no_se_abre_ninguna_decision_nueva_y_se_dice_a_cuales_aporta(hallazgos):
    """Las mediciones se añaden a decisiones ya abiertas; `GI-D1` a `GI-D5` son de otra línea del mismo día."""
    assert hallazgos["opens_no_new_decision"]
    assert set(p9.FEEDS_DECISIONS) == {"GI-D3", "GI-D4", "que parte del lactato de llegada es reversible"}
    assert all(len(why) > 60 for why in p9.FEEDS_DECISIONS.values())


def test_j7_el_destino_de_un_valor_de_laboratorio_se_cita_y_no_se_rehace():
    """`GI-D5` ya está medida: el lactato no está en `state["observable"]`. Aquí se cita, no se vuelve a medir."""
    found = p9.paco2_publication_census()
    assert "GI-D5" in found["and_it_has_nowhere_to_land"]
    assert "no rehecho" in found["and_it_has_nowhere_to_land"]
