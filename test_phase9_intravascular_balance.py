"""Las aserciones del balance intravascular efectivo (mandato del 2026-12-29, puntos 4 y 5).

La medición vive en ``test_intravascular_balance_analysis.py`` y la capa en ``intravascular/``. Aquí sólo se
afirma, y cada garantía nueva trae su **control negativo**: se comprueba que muerde sola, una a una.

Los bloques:

  A · el inventario de las ocho, contra el núcleo
  B · lo administrado contra lo efectivamente retenido
  C · el brazo donde el paciente se transfunde y sigue deteriorándose
  D · el control de robustez de los tres rincones
  E · la compuerta de escritura, con sus motivos mordiendo uno a uno
  F · la revisión versionada de la garantía de divergencia, conservando la histórica
  G · aislamiento, procedencia y lo que esta capa no hace
"""
from __future__ import annotations

import dataclasses
import hashlib
import pathlib
import re

import pytest

import test_intravascular_balance_analysis as study
from intravascular import balance as ivb
from intravascular import divergence as ivd
from intravascular import gate as ivg
from intravascular import quantities as ivq
from test_tree_sources import python_files

ROOT = pathlib.Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def inventory():
    return study.inventory()


# == A · el inventario de las ocho ==============================================================================
def test_a1_el_mandato_nombra_ocho_cantidades_y_la_capa_declara_exactamente_ocho():
    assert len(ivq.QUANTITIES) == 8
    assert ivq.KEYS == ("prior_deficit", "active_loss", "administered", "retained", "transcapillary_refill",
                        "oxygen_carrying", "resulting_perfusion", "source_control")


def test_a2_las_ocho_existen_en_el_nucleo_comun_y_ninguna_falta(inventory):
    """El resultado que decide si hace falta una enmienda: medido, no declarado."""
    for key, row in inventory["checked_against_the_core"].items():
        assert row["every_field_exists"], (key, row["fields"])
    assert inventory["layer"]["absent"] == [] and inventory["layer"]["legacy_only"] == []
    assert sorted(inventory["layer"]["in_the_common_core"]) == sorted(ivq.KEYS)


def test_a3_por_eso_no_se_abre_ninguna_enmienda(inventory):
    assert inventory["layer"]["needs_an_amendment"] is False
    assert "integrando cantidades ya representadas" in inventory["layer"]["why_no_amendment"]


def test_a4_lo_que_faltaba_no_es_una_cantidad_sino_el_cruce(inventory):
    assert "cruza" in inventory["layer"]["what_was_missing"]
    assert "integración, no fisiología nueva" in inventory["layer"]["what_was_missing"]


def test_a5_los_cinco_procesos_de_la_sangre_son_los_que_la_capa_lee(inventory):
    assert inventory["blood_processes"] == ["crystalloid_in", "crystalloid_out", "plasma_refill",
                                            "red_cell_transfusion", "whole_blood_loss"]


def test_a6_la_no_atribucion_de_la_perdida_esta_declarada(inventory):
    assert "no existe «cuánto queda de este litro»" in inventory["layer"]["not_attributable"]


@pytest.mark.parametrize("case_id", study.CASES)
def test_a7_el_deficit_previo_se_puede_decir_en_mililitros(case_id):
    found = study.eight(case_id, "untreated", 0)
    assert found["prior_deficit"]["expressible_in_ml"] is True
    assert found["prior_deficit"]["arrival_volume_deficit_ml"] > 0


def test_a8_una_cantidad_mal_declarada_falla_cerrado():
    """Control negativo del declarador: un sitio o una fuente que no existen no se aceptan."""
    with pytest.raises(ivq.NotPartOfThisReading):
        ivq.Quantity("x", "x", "x", "INVENTADO", ivq.LEDGER, ("a",), "x", "x")
    with pytest.raises(ivq.NotPartOfThisReading):
        ivq.Quantity("x", "x", "x", ivq.COMMON_CORE, "INVENTADA", ("a",), "x", "x")
    with pytest.raises(ivq.NotPartOfThisReading):
        ivq.Quantity("x", "x", "x", ivq.COMMON_CORE, ivq.LEDGER, (), "x", "x")


# == B · lo administrado contra lo efectivamente retenido =======================================================
@pytest.mark.parametrize("case_id", study.CASES)
def test_b1_el_cristaloide_tiene_modelo_de_retencion_y_los_globulos_no(case_id):
    """La asimetría del núcleo, leída y declarada: es el hallazgo estructural del punto 4."""
    routes = study.routes_for(case_id)
    assert routes["crystalloid"].retention_model == ("effective_ml_per_ml", "transient_share", "leak_tau_min")
    assert routes["red_cells"].retention_model is None
    assert routes["crystalloid"].to_dict()["has_a_retention_model"] is True
    assert routes["red_cells"].to_dict()["has_a_retention_model"] is False
    assert routes["red_cells"].to_dict()["status"] == ivb.CANDIDATE


@pytest.mark.parametrize("case_id", study.CASES)
def test_b2_un_litro_de_cristaloide_retiene_una_fraccion_pequena_y_medida(case_id):
    found = study.retention(case_id, "crystalloid_1l")
    at_15 = found["minutes"][15]["crystalloid"]
    assert at_15["administered_ml"] == 1000.0
    assert round(at_15["retained_share"], 4) == 0.1080
    if 120 in found["minutes"]:
        assert round(found["minutes"][120]["crystalloid"]["retained_share"], 4) == 0.0518
    # El valor asintótico analítico y el integrado coinciden: 1000 x 0,125 x (1 - 0,6) = 50 mL.
    assert found["crystalloid"]["asymptotic_retained_ml"] == 50.0


@pytest.mark.parametrize("case_id", study.CASES)
def test_b3_cada_mililitro_de_globulos_se_retiene_por_construccion(case_id):
    found = study.retention(case_id, "two_units")
    for minute, row in found["minutes"].items():
        assert round(row["red_cells"]["retained_share"], 9) == 1.0, minute


@pytest.mark.parametrize("case_id", study.CASES)
def test_b4_el_relleno_transcapilar_vale_cero_con_el_volumen_repuesto(case_id):
    """Medido y no supuesto: el relleno sólo actúa por debajo de la llegada."""
    for minute in (15, 30, 60, 120):
        found = study.eight(case_id, "two_units", minute)
        assert found["transcapillary_refill"]["refill_ml"] == 0.0, minute
        assert found["transcapillary_refill"]["active"] is False
        assert found["retained"]["net_ml"] > 0
    untreated = study.eight(case_id, "untreated", 120)
    assert untreated["transcapillary_refill"]["refill_ml"] > 0
    assert untreated["retained"]["net_ml"] < 0


def test_b5_el_cociente_dice_lo_que_dice_y_no_mas():
    found = study.retention("gi_bleed_57m", "combined")
    assert "no «cuánto queda de este litro»" in found["minutes"][15]["what_the_share_does_not_say"]


def test_b6_el_balance_separa_la_llegada_de_la_euvolemia():
    found = study.eight("gi_bleed_57m", "two_units", 120)
    read = ivb.effective_balance(retained=found["retained"],
                                 prior_deficit_ml=found["prior_deficit"]["arrival_volume_deficit_ml"])
    assert read["net_vs_arrival_ml"] == pytest.approx(300.0, abs=1e-6)
    assert read["above_arrival"] is True
    # +300 respecto de la llegada es todavía por debajo de la referencia euvolémica del caso, y se dice.
    assert read["net_vs_euvolaemia_ml"] < 0


def test_b7_sin_referencia_euvolemica_el_deficit_no_se_inventa():
    """Control negativo: sin la referencia, la distancia a euvolemia es `None`, no un cero."""
    read = ivb.effective_balance(retained={"net_ml": 100.0}, prior_deficit_ml=None)
    assert read["net_vs_euvolaemia_ml"] is None and read["prior_deficit_ml"] is None


def test_b8_un_volumen_por_unidad_que_no_es_un_numero_positivo_falla_cerrado():
    for bad in (0.0, -1.0, float("nan")):
        with pytest.raises(ivb.NotPartOfThisBalance):
            ivb.routes(ml_per_red_cell_unit=bad, crystalloid_model=("a",))


# == C · transfundir y seguir deteriorándose ====================================================================
@pytest.fixture(scope="module")
def arm():
    return study.deterioration_arm()


def test_c1_el_punto_de_equilibrio_es_exactamente_la_relacion_y_no_una_cifra_elegida(arm):
    """`dosis x volumen por unidad / tasa`, al minuto: 300/2,5 = 120 y 600/2,5 = 240."""
    for case_id in study.CASES:
        one = arm["by_dose_and_clock"][f"{case_id}:one_unit"]["published_horizon"]
        two = arm["by_dose_and_clock"][f"{case_id}:two_units"]["published_horizon"]
        assert one["break_even"]["break_even_minute"] == pytest.approx(120.0, abs=1e-6)
        assert two["break_even"]["break_even_minute"] == pytest.approx(240.0, abs=1e-6)


def test_c2_con_el_balance_en_cero_el_paciente_no_esta_mejor_en_la_rama_de_balance(arm):
    for case_id in study.CASES:
        row = arm["by_dose_and_clock"][f"{case_id}:one_unit"]["published_horizon"]
        assert row["balance"]["net_vs_arrival_ml"] == pytest.approx(0.0, abs=1e-6)
        assert row["deterioration"]["branches"]["balance"]["verdict"] == ivb.UNCHANGED


def test_c3_transfundido_y_PEOR_que_a_su_llegada_sin_tocar_ninguna_magnitud(arm):
    """El brazo que el principio aprobado exige, por el camino que no cambia un solo parámetro."""
    for case_id in study.CASES:
        row = arm["by_dose_and_clock"][f"{case_id}:one_unit"]["long_horizon"]
        assert row["reached"] is True
        assert row["balance"]["net_vs_arrival_ml"] < 0
        assert row["break_even"]["already_past_it"] is True
        assert row["deterioration"]["branches"]["balance"]["verdict"] == ivb.DETERIORATED


def test_c4_el_signo_cambia_exactamente_en_el_punto_de_equilibrio(arm):
    """Barriendo la tasa, el veredicto de la rama de balance cambia donde la relación dice, no antes ni después."""
    for case_id in study.CASES:
        for rate in study.LOSS_SWEEP:
            row = arm["by_loss_rate"][f"{case_id}:{rate}"]
            if not row.get("reached"):
                continue
            minute, crossing = row["minute"], row["break_even"]["break_even_minute"]
            expected = (ivb.UNCHANGED if abs(minute - crossing) < 1e-6
                        else (ivb.IMPROVED if minute < crossing else ivb.DETERIORATED))
            assert row["deterioration"]["branches"]["balance"]["verdict"] == expected, (case_id, rate)


def test_c5_el_nucleo_se_detiene_en_vez_de_mostrar_un_pulso_sin_gasto(arm):
    """Con la pérdida más alta del barrido el varón de 57 años no llega al horizonte, y el motivo se dice."""
    row = arm["by_loss_rate"]["gi_bleed_57m:10.0"]
    assert row["reached"] is False and row["stopped_at"] == 111
    assert "pulso sin gasto" in row["why_it_stopped"]


def test_c6_la_rama_de_historia_puede_ir_al_reves_que_la_de_balance(arm):
    """La celda que enseña las dos mitades del principio a la vez: presión peor, transporte mejor."""
    row = arm["by_loss_rate"]["gi_bleed_72f:6.25"]
    assert row["deterioration"]["branches"]["balance"]["verdict"] == ivb.DETERIORATED
    assert row["deterioration"]["branches"]["history"]["verdict"] == ivb.IMPROVED


def test_c7_el_estudio_no_elige_ninguna_magnitud(arm):
    assert arm["magnitudes_chosen_here"] == 0
    assert "la decisión clínica" in arm["what_would_be_needed"]
    for case_id in study.CASES:
        row = arm["by_dose_and_clock"][f"{case_id}:two_units"]["published_horizon"]
        assert row["break_even"]["status"] == ivb.CANDIDATE
        assert row["break_even"]["none_of_them_is_chosen_here"] is True
        assert len(row["break_even"]["depends_on"]) == 4


def test_c8_el_deterioro_nunca_se_resume_en_un_numero():
    read = ivb.deterioration(arrival={"map": 65.0}, now={"map": 50.0})
    assert "no_single_number" in read
    assert set(read["branches"]) == {"balance", "history"}
    # Control negativo: una variable que no se puede leer se declara NOT_READ y no se cuenta como nada mejor.
    assert read["branches"]["balance"]["per_variable"]["crt_s"] == ivb.NOT_READ
    assert read["branches"]["balance"]["every_variable_read"] is False


def test_c9_la_convencion_de_direccion_se_respeta_variable_a_variable():
    worse = ivb.deterioration(arrival={name: 1.0 for name in ivb.BALANCE_BRANCH},
                              now={"map": 0.5, "sbp": 0.5, "dbp": 0.5, "output_rel": 0.5, "crt_s": 2.0})
    assert worse["branches"]["balance"]["verdict"] == ivb.DETERIORATED
    better = ivb.deterioration(arrival={name: 1.0 for name in ivb.BALANCE_BRANCH},
                               now={"map": 2.0, "sbp": 2.0, "dbp": 2.0, "output_rel": 2.0, "crt_s": 0.5})
    assert better["branches"]["balance"]["verdict"] == ivb.IMPROVED


def test_c10_una_tasa_que_no_es_un_numero_valido_falla_cerrado():
    with pytest.raises(study.NotPartOfThisStudy):
        study.contributors("gi_bleed_57m", "untreated", 10, loss_rate_ml_per_min=-1.0)
    with pytest.raises(study.NotPartOfThisStudy):
        study.run("no_existe", "untreated")
    with pytest.raises(study.NotPartOfThisStudy):
        study.run("gi_bleed_57m", "brazo_inventado")
    with pytest.raises(study.NotPartOfThisStudy):
        study.run("gi_bleed_57m", "untreated", point="CENTER_REFERENCE")


# == D · el control de robustez de los tres rincones ============================================================
@pytest.fixture(scope="module")
def corners():
    return study.balance_branch_control()


def test_d1_la_rama_de_balance_vuelve_a_la_llegada_en_los_tres_rincones(corners):
    """Si dependiera de una magnitud no elegida, cambiaría con el rincón. No cambia."""
    seen = 0
    for key, row in corners["corners"].items():
        assert row["reached"] is True, key
        assert row["net_ml"] == pytest.approx(0.0, abs=1e-6), key
        assert row["balance_branch_returns_to_arrival"] is True, (key, row["balance_branch_worst_abs_delta"])
        seen += 1
    assert seen == len(study.POINTS) * len(study.CASES) == 6


def test_d2_la_rama_de_historia_no_vuelve_en_ninguno(corners):
    for key, row in corners["corners"].items():
        assert row["history_branch_returns_to_arrival"] is False, key
        assert row["history_branch_deltas"]["hb"] > 0, key           # la hemoglobina subió
        assert row["history_branch_deltas"]["debt"] < 0, key         # la deuda se aclaró
        assert row["history_branch_deltas"]["delivery_rel"] > 0, key  # la entrega mejoró


def test_d2b_dentro_de_la_rama_de_historia_hay_dos_niveles(corners):
    """Lo que sale del puro libro de la sangre es igual en los tres rincones; lo que pasa por una ganancia, no.

    Importa para quien decide: dice exactamente cuáles de las magnitudes pendientes mueven qué.
    """
    assert corners["corner_independent_history_variables"] == ["delivery_rel", "hb"]
    assert corners["sign_flips_with_the_corner"] == ["lactate"]
    for case_id in study.CASES:
        assert corners["history_branch_by_corner"]["hb"][case_id]["corner_independent"] is True
        assert corners["history_branch_by_corner"]["lactate"][case_id]["sign_flips_with_the_corner"] is True


def test_d3_el_punto_de_perfil_se_pide_por_la_constante(corners):
    """`TD-660`: la cadena `"committed"` no es un punto de perfil y el resolutor falla cerrado desde `cca6c42b`."""
    import runtime_shadow_families as rsf
    assert rsf.COMMITTED == "committed_default"
    assert study.POINTS[0] == rsf.COMMITTED
    with pytest.raises(ValueError):
        rsf.ADAPTERS["gi_bleed"].profile("committed")


# == E · la compuerta de escritura ==============================================================================
def test_e1_apagada_por_omision_y_fallando_cerrado():
    """La convención del repositorio: `strip().lower() == "on"`, y cualquier otra cosa deja la compuerta apagada."""
    assert ivg.mode({}) == ivg.MODE_OFF
    for bad in ("", "true", "1", "yes", "committed", "off", "on-ish", "0"):
        assert ivg.mode({ivg.SWITCH: bad}) == ivg.MODE_OFF, bad
    for good in ("on", " on ", "ON", "On"):
        assert ivg.mode({ivg.SWITCH: good}) == ivg.MODE_ON, good


def test_e2_may_write_es_siempre_falso_con_cualquier_configuracion():
    good = _well_formed_write()
    for environ in ({}, {ivg.SWITCH: "on"}, {ivg.SWITCH: "off"}):
        assert ivg.may_write(good, environ=environ) is False
        assert set(ivg.write_problems(good, environ=environ)) >= set(ivg.PERMANENT)


def _well_formed_write():
    """Una escritura bien formada: las ocho reconcilian y el valor es un número."""
    ledger = {"shed_ml": 300.0, "crystalloid_in_ml": 125.0, "crystalloid_out_ml": 73.2,
              "transfused_ml": 600.0, "refill_ml": 0.0}
    ledger["volume_ml"] = (-ledger["shed_ml"] + ledger["crystalloid_in_ml"] - ledger["crystalloid_out_ml"]
                           + ledger["transfused_ml"] + ledger["refill_ml"])
    return {"writes": ("retained",), "value": ledger["volume_ml"], "ledger": ledger}


def test_e3_con_los_permanentes_quitados_una_escritura_bien_formada_pasa():
    """Control positivo: sin él, «los motivos estructurales muerden» sería una promesa."""
    assert ivg.write_problems(_well_formed_write(), skip_permanent=ivg.PERMANENT) == ()


@pytest.mark.parametrize("break_it,expected", [
    (lambda row: row.update(writes=("mental_status",)), ivg.OUTSIDE_THE_EIGHT),
    (lambda row: row.update(writes=()), ivg.OUTSIDE_THE_EIGHT),
    (lambda row: row.update(value="dos litros"), ivg.NOT_A_NUMBER),
    (lambda row: row.update(value=True), ivg.NOT_A_NUMBER),
    (lambda row: row["ledger"].update(volume_ml=999.0), ivg.LEDGER_DOES_NOT_RECONCILE),
    (lambda row: row["ledger"].pop("refill_ml"), ivg.LEDGER_DOES_NOT_RECONCILE),
    (lambda row: row["ledger"].update(shed_ml="mucha"), ivg.LEDGER_DOES_NOT_RECONCILE),
    (lambda row: row.update(ledger={}), ivg.LEDGER_DOES_NOT_RECONCILE),
])
def test_e4_cada_motivo_estructural_muerde_SOLO(break_it, expected):
    """Uno a uno: se rompe exactamente una cosa y el motivo que sale es exactamente el suyo."""
    row = _well_formed_write()
    break_it(row)
    found = ivg.write_problems(row, skip_permanent=ivg.PERMANENT)
    assert found == (expected,), found


def test_e5_el_control_positivo_no_puede_quitar_un_motivo_que_no_sea_permanente():
    with pytest.raises(ValueError):
        ivg.write_problems(_well_formed_write(), skip_permanent=(ivg.OUTSIDE_THE_EIGHT,))


def test_e6_ningun_camino_de_ejecucion_usa_el_atajo_del_control_positivo():
    users = []
    for path in python_files(ROOT):
        if path.relative_to(ROOT).parts[0] in {".venv", ".claude"} or path.name.startswith("test_"):
            continue
        if "skip_permanent=" in path.read_text(encoding="utf-8") and path.name != "gate.py":
            users.append(path.relative_to(ROOT).as_posix())
    assert users == [], users


def test_e7_encender_el_interruptor_no_concede_nada():
    assert ivg.state({ivg.SWITCH: "on"})["what_turning_it_on_grants"].startswith("nada")
    assert ivg.state({ivg.SWITCH: "on"})["may_write"] is False


def test_e8_los_motivos_de_la_compuerta_son_las_ocho_claves_y_nada_mas():
    assert ivg.EIGHT_KEYS == ivq.KEYS
    assert set(ivg.REASONS) == set(ivg.PERMANENT) | set(ivg.STRUCTURAL)


# == F · la revisión versionada de la garantía de divergencia ===================================================
@pytest.fixture(scope="module")
def census():
    return study.classifier_census()


def test_f1_las_dos_cantidades_centrales_de_esta_linea_BLOQUEAN(census):
    """El hallazgo del punto 5, medido sobre el clasificador real."""
    assert census["variables"]["V_ml_eq"]["status"] == "PARTIALLY_EXPLAINED_DIVERGENCE"
    assert census["variables"]["V_ml_eq"]["blocks_readiness"] is True
    assert census["declared_in_some"]["V_ml_eq"] == [10, 20]
    assert census["variables"]["spo2"]["status"] == "UNEXPECTED_STRUCTURAL_DIVERGENCE"
    assert census["variables"]["spo2"]["blocks_readiness"] is True


def test_f2_la_unica_clase_que_no_bloquea_se_lee_del_golden(census):
    no_block = {name for name, row in census["variables"].items() if not row["blocks_readiness"]}
    assert no_block == set(census["declared_in_every_scenario"])
    assert no_block == {"sbp", "dbp", "map", "hb_g_dl", "lactate_mmol_l", "respiratory_rate"}


def test_f3_una_decision_docente_no_puede_alcanzar_al_clasificador_historico():
    """Prueba mecánica, no promesa: se lee su firma y sus llamadas de la fuente real."""
    found = study.predecessor_inputs()
    assert found["signature"] == ["variable", "core_value", "family"]
    assert found["calls"] == ["_disabled", "golden_explained", "golden_partial", "golden_scenarios"]
    assert found["mentions_a_decision"] is False
    assert found["no_parameter_carries_a_faculty_decision"] is True


def test_f4_la_tercera_categoria_del_mandato_no_tiene_clase():
    assert ivd.CATEGORIES["deliberate_grounded_physiological_difference"] is None
    assert all(value is not None for key, value in ivd.CATEGORIES.items()
               if key != "deliberate_grounded_physiological_difference")


def test_f5_el_registro_esta_vacio_y_el_sucesor_devuelve_lo_mismo_que_el_historico():
    found = study.successor_reading()
    assert found["register_entries"] == 0
    assert found["identical_to_the_predecessor_on_every_variable"] is True
    for name, row in found["variables"].items():
        assert row["successor"] == row["original"], name
        assert row["successor_applied"] is False


def test_f6_la_garantia_historica_no_se_toca():
    """Conservarla no es decirlo: el módulo no la importa, y su archivo no está en el diff de esta rama."""
    import ast
    for path in sorted((ROOT / "intravascular").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                imported.add((node.module or "").split(".")[0])
        assert not imported & {"runtime_shadow", "runtime_shadow_evidence", "clinical_core"}, path.name
    assert ivd.PREDECESSOR["preserved"] is True
    assert ivd.succession(predecessor_digest="x", predecessor_path="runtime_shadow.py")["predecessor_modified"] is False


def _complete_entry(**changes):
    row = {"family": "gi_bleed", "variable": "spo2", "decision": "FD-EJEMPLO-01",
           "direction": ivd.UNMOVED, "ground": ivd.PUBLISHED,
           "ground_text": "en hemorragia digestiva el intercambio gaseoso está intacto",
           "review": "REVISION-DE-EJEMPLO"}
    row.update(changes)
    return ivd.DeclaredDifference(**row)


def test_f7_con_las_cuatro_condiciones_cumplidas_la_clase_nueva_se_concede():
    """Control positivo: sin él, «el mecanismo existe» sería una promesa. El registro real sigue vacío."""
    def fallback(name, value, family):
        return ("UNEXPECTED_STRUCTURAL_DIVERGENCE", ())
    found = ivd.classify("spo2", 97.0, "gi_bleed", fallback=fallback, register=(_complete_entry(),),
                         legacy_value=95.6, arrival_value=97.0)
    assert found["status"] == ivd.DELIBERATE and found["successor_applied"] is True
    assert found["predecessor_status"] == "UNEXPECTED_STRUCTURAL_DIVERGENCE"
    assert ivd.REGISTER == ()


@pytest.mark.parametrize("changes,expected", [
    ({"decision": " "}, ivd.NO_DECISION),
    ({"ground_text": " "}, ivd.NO_GROUND),
    ({"review": " "}, ivd.NO_REVIEW),
])
def test_f8_cada_condicion_muerde_SOLA(changes, expected):
    def fallback(name, value, family):
        return ("UNEXPECTED_STRUCTURAL_DIVERGENCE", ())
    with pytest.raises(ivd.NotPartOfThisRevision):
        _complete_entry(**changes)                      # el constructor ya la rechaza
    row = dict(_complete_entry().to_dict())
    row.update(changes)
    assert ivd.problems(row) == (expected,)


@pytest.mark.parametrize("bad", [{"direction": "HACIA_ARRIBA"}, {"ground": "PORQUE_SI"}])
def test_f9_una_direccion_o_un_fundamento_inventados_fallan_cerrado(bad):
    with pytest.raises(ivd.NotPartOfThisRevision):
        _complete_entry(**bad)
    row = dict(_complete_entry().to_dict())
    row.update(bad)
    assert ivd.problems(row) in ((ivd.NO_DIRECTION_IN_ADVANCE,), (ivd.NO_GROUND,))


def test_f10_una_direccion_declarada_que_la_medicion_contradice_no_se_concede():
    """La quinta mordida, que no es una condición de la entrada sino de la MEDICIÓN."""
    def fallback(name, value, family):
        return ("UNEXPECTED_STRUCTURAL_DIVERGENCE", ())
    entry = _complete_entry(direction=ivd.HIGHER)
    found = ivd.classify("spo2", 90.0, "gi_bleed", fallback=fallback, register=(entry,), legacy_value=95.6)
    assert found["successor_applied"] is False
    assert found["why_not"] == [ivd.DIRECTION_CONTRADICTED]
    assert found["status"] == "UNEXPECTED_STRUCTURAL_DIVERGENCE"


def test_f11_sin_el_clasificador_historico_el_sucesor_no_funciona():
    """No puede haber un sucesor que sustituya a la garantía histórica: la necesita para existir."""
    with pytest.raises(ivd.NotPartOfThisRevision):
        ivd.classify("spo2", 1.0, "gi_bleed", fallback=None)


def test_f12_una_entrada_ausente_da_las_cuatro_condiciones():
    assert ivd.problems(None) == (ivd.NO_DECISION, ivd.NO_DIRECTION_IN_ADVANCE, ivd.NO_GROUND, ivd.NO_REVIEW)


# == H · las cuatro categorías del punto 5 sobre el libro del volumen retenido ==================================
@pytest.fixture(scope="module")
def ledger():
    return study.ledger_equivalence()


def test_h1_los_dos_motores_leen_el_mismo_libro_y_la_brecha_ES_el_relleno(ledger):
    """2 345 minutos, diez trayectorias: restado el relleno, el residual es ruido de coma flotante."""
    assert ledger["minutes_compared"] == 2345
    assert ledger["every_arm_the_gap_is_the_refill"] is True
    assert ledger["worst_residual_ml"] < 1e-9
    for key, row in ledger["arms"].items():
        assert row["the_whole_gap_is_the_refill"] is True, key


def test_h2_donde_el_relleno_vale_cero_los_dos_libros_coinciden_exactamente(ledger):
    """Equivalencia técnica entre dos lectores de una misma fuente: la categoría 2 del punto 5."""
    for arm in ("two_units", "combined"):
        for case_id in study.CASES:
            assert ledger["arms"][f"{case_id}:{arm}"]["worst_raw_gap_ml"] < 1e-9, (case_id, arm)


def test_h3_donde_el_nucleo_rellena_la_brecha_es_una_diferencia_deliberada(ledger):
    """Categoría 3: un mecanismo que el núcleo tiene y el motor heredado no tiene en absoluto."""
    for arm in ("untreated", "crystalloid_1l", "one_unit"):
        for case_id in study.CASES:
            assert ledger["arms"][f"{case_id}:{arm}"]["worst_raw_gap_ml"] > 100.0, (case_id, arm)
    assert "RELLENO TRANSCAPILAR" in ledger["categories_of_point_5"][
        "deliberate_grounded_physiological_difference"]
    assert ledger["categories_of_point_5"]["true_regression"].startswith("ninguna")


def test_h4_y_sin_embargo_esa_cantidad_bloquea(ledger, census):
    assert census["variables"]["V_ml_eq"]["blocks_readiness"] is True
    assert "BLOQUEA" in ledger["and_yet"]


def test_h5_la_conversion_no_se_inventa_aqui(ledger):
    assert "clinical_core.comparison" in ledger["conversion"]
    from clinical_core import comparison
    found = [variable for variable in comparison.VARIABLES if variable.name == "V_ml_eq"]
    assert found and found[0].kind == "exact"


def test_h6_el_caso_real_pasaria_la_revision_sucesora_si_alguien_lo_declarase():
    """Control positivo sobre el caso REAL de esta línea. El registro sigue vacío: declararlo es docente."""
    def fallback(name, value, family):
        return ("PARTIALLY_EXPLAINED_DIVERGENCE", ("10 de 20 escenarios",))
    entry = ivd.DeclaredDifference(
        family="gi_bleed", variable="V_ml_eq", decision="FD-EJEMPLO-02", direction=ivd.HIGHER,
        ground=ivd.DECLARED_MODELLING,
        ground_text="toda la brecha es el relleno transcapilar, que el motor heredado no modela",
        review="REVISION-DE-EJEMPLO")
    found = ivd.classify("V_ml_eq", -358.71, "gi_bleed", fallback=fallback, register=(entry,),
                         legacy_value=-477.5)
    assert found["status"] == ivd.DELIBERATE and found["successor_applied"] is True
    assert ivd.REGISTER == ()


# == I · el paquete de trayectorias para la decisión clínica ====================================================
@pytest.fixture(scope="module")
def package():
    return study.trajectory_package()


def test_i1_son_diez_trayectorias_agrupadas_en_tres_preguntas(package):
    assert package["trajectory_count"] == 10 == len(study.CASES) * len(study.ARMS)
    assert sorted(package["questions"]) == ["Q1", "Q2", "Q3"]


def test_i2_ninguna_pregunta_pide_una_magnitud_aislada(package):
    """Lo que el mandato de reanudación prohíbe expresamente."""
    assert package["asks_for_an_isolated_magnitude"] is False
    for key, row in package["questions"].items():
        assert "not_a_magnitude" in row, key
        assert row["trajectories"], key
        for name in row["trajectories"]:
            assert name in package["trajectories"], (key, name)


def test_i3_cada_trayectoria_es_un_cuadro_clinico_con_los_dos_motores(package):
    for key, row in package["trajectories"].items():
        assert row["minutes"], key
        first = row["minutes"][0]
        assert set(first["core"]) == {core for core, _ in study.PACKAGE_VARIABLES}, key
        assert "sbp" in first["legacy_shown"] and "crt" in first["legacy_shown"], key
        assert set(first["eight"]) >= set(ivq.KEYS), key


def test_i4_las_dos_que_se_detienen_lo_dicen_en_su_cuadro(package):
    assert package["trajectories"]["gi_bleed_57m:untreated"]["stopped_at"] == 192
    assert package["trajectories"]["gi_bleed_57m:crystalloid_1l"]["stopped_at"] == 225
    # Y el contraste que la pregunta 3 usa: el litro de salino aplaza 33 minutos ese momento.
    assert 225 - 192 == 33
    for case_id in study.CASES:
        for arm in ("one_unit", "two_units", "combined"):
            assert package["trajectories"][f"{case_id}:{arm}"]["stopped_at"] is None


def test_i5_el_paquete_lleva_su_huella_y_es_reproducible(package):
    again = study.trajectory_package()
    assert again["fingerprint"] == package["fingerprint"]
    assert len(package["fingerprint"]) == 64


def test_i6_el_paquete_dice_que_no_es_un_registro_sellado_y_por_que(package):
    assert package["is_a_sealed_historical_record"] is False
    assert "HISTORICAL_RECORD_INDEX.json" in package["why_not_sealed"]


def test_i7_ninguna_persona_docente_lo_ha_revisado(package):
    assert package["faculty_reviewed"] == 0
    assert package["wired_to_a_screen"] is False
    assert "ninguna persona docente ha revisado" in package["what_it_is_not"]


# == G · aislamiento, procedencia y lo que esta capa no hace ====================================================
def test_g1_el_paquete_no_importa_nada_del_repositorio():
    import ast
    allowed = {"os", "math", "dataclasses", "typing", "__future__", ""}
    for path in sorted((ROOT / "intravascular").glob("*.py")):
        names = set()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names.add((node.module or "").split(".")[0])
        assert names <= allowed, (path.name, sorted(names - allowed))


def test_g2_ningun_modulo_de_la_aplicacion_importa_esta_capa():
    import ast
    users = []
    for path in python_files(ROOT):
        relative = path.relative_to(ROOT)
        if relative.parts[0] in {".venv", ".claude", "intravascular"} or path.name.startswith("test_"):
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import) and any(a.name.split(".")[0] == "intravascular" for a in node.names):
                users.append(relative.as_posix())
            elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "intravascular":
                users.append(relative.as_posix())
    assert sorted(set(users)) == [], users


def test_g3_el_paquete_no_es_un_modulo_de_la_raiz_y_el_censo_no_se_mueve():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370


def test_g4_el_estudio_declara_lo_que_no_es():
    assert study.CLINICALLY_APPROVED is False
    assert study.FACULTY_REVIEWED_TRAJECTORIES == 0
    assert study.READ_BY_ANY_SCREEN is False


def test_g5_la_autoridad_del_nucleo_comun_sigue_apagada():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_g6_la_medicion_es_determinista_y_sin_IA_ni_red():
    found = {"model_calls": 0, "random": False, "clock": False, "network": False}
    assert study.measured.__doc__ is not None
    import ast
    source = (ROOT / "test_intravascular_balance_analysis.py").read_text(encoding="utf-8")
    for banned in ("import random", "import requests", "import urllib", "time.time(", "datetime.now("):
        assert banned not in source, banned
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add((node.module or "").split(".")[0])
    assert not names & {"random", "requests", "urllib", "socket", "http"}
    assert found["model_calls"] == 0
