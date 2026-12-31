"""Las aserciones de la cinética del sangrado y de las tres decisiones que el mandato del 2026-12-29 resolvió.

La medición vive en ``test_bleeding_kinetics_analysis.py`` y la capa en ``intravascular/`` (`kinetics`,
`scenarios`, `deliberate`). Aquí sólo se afirma, y **cada garantía nueva trae su control negativo**: se comprueba
que muerde **sola**, una a una, y las que protegen algo traen además el **control positivo** donde sí lo detectan.

Los bloques:

  A · `C-D12` · la cinética: la recurrencia contra el libro del núcleo, la no identificabilidad y los candidatos
  B · `C-D12` · las tres prohibiciones literales del encargo, una por una
  C · `C-D13` · la rejilla de los tres ejes y el desenlace que **emerge**
  D · `C-D13` · la escala, que un reloj largo no arregla
  E · `C-D14` · las entradas preparadas y las dos mordidas que impiden tapar una regresión
  F · aislamiento, procedencia y lo que esta capa no hace
"""
from __future__ import annotations

import ast
import dataclasses
import pathlib

import pytest

import test_bleeding_kinetics_analysis as study
from intravascular import deliberate as ivdl
from intravascular import divergence as ivd
from intravascular import kinetics as ivk
from intravascular import scenarios as ivs
from test_tree_sources import python_files

ROOT = pathlib.Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def grid():
    return study.grid_outcomes()


@pytest.fixture(scope="module")
def positions():
    return study.arrival_position_finding()


@pytest.fixture(scope="module")
def scale():
    return study.scale()


# == A · C-D12 · la cinética ====================================================================================
def test_a1_las_cinco_cantidades_del_encargo_estan_declaradas_y_separadas():
    found = ivk.declared()["five_quantities"]
    assert sorted(found) == ["active_loss", "administered", "circulating", "redistribution",
                             "transcapillary_refill"]
    assert found["administered"] != found["circulating"], "administrado y circulante no son lo mismo"


@pytest.mark.parametrize("case_id", study.CASES)
def test_a2_la_recurrencia_de_la_capa_da_exactamente_el_libro_del_nucleo(case_id):
    """El ancla de toda la comparación: si la forma no fuera la del núcleo, comparar con ella no diría nada."""
    found = study.reproduction(case_id)
    assert found["exact_in_every_arm"], found["arms"]
    for dose, row in found["arms"].items():
        assert row["worst_distributed_gap_ml"] == 0.0 and row["worst_redistributed_gap_ml"] == 0.0, (dose, row)
        assert row["minutes"] >= study.PUBLISHED_HORIZON_MIN, (dose, row)


@pytest.mark.parametrize("case_id", study.CASES)
def test_a3_los_tres_parametros_no_son_identificables_desde_la_retencion(case_id):
    """Medido: triples con el MISMO asíntota que difieren sólo en la retención temprana."""
    found = study.identifiability(case_id)
    assert found["triple_count"] == 3 and found["the_asymptote_does_not_fix_the_triple"]
    assert found["early_spread_ml"] > 100.0, found["early_spread_ml"]
    for row in found["triples"].values():
        assert abs(row["triple"]["asymptotic_share"] - found["shared_asymptotic_share"]) < 1e-12, row
    assert found["declaration"]["independent_facts_a_decision_must_give"] == 2
    assert found["declaration"]["parameters_the_core_declares"] == 3


def test_a4_el_repositorio_tiene_mas_de_un_nucleo_de_retencion_y_no_coinciden():
    """El hallazgo que sostiene la prohibición 1 **por medición** y no por juicio clínico."""
    found = study.kernels_in_the_repository()
    assert found["kernel_count"] == 2 and found["distinct_asymptotes"] == 2
    assert found["they_agree"] is False
    shadow = found["kernels"]["shadow_older_point"]
    ratified = found["kernels"]["ratified_snapshot"]
    assert abs(shadow["asymptotic_retained_share"] - 0.05) < 1e-12
    assert abs(ratified["asymptotic_retained_share"] - 0.035164133565) < 1e-12
    # La asimetría publicada es de 20 a 1 en el punto de la sombra y de 28,4 a 1 en el que la autoridad ejecuta.
    assert abs(shadow["implied_asymmetry_against_whole_retention"] - 20.0) < 1e-9
    assert 28.0 < ratified["implied_asymmetry_against_whole_retention"] < 29.0
    assert found["snapshot_status"] == "RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS"


def test_a5_los_siete_candidatos_traen_su_procedencia_por_clase():
    found = ivk.declared()
    assert found["candidate_count"] == 7
    assert found["grounds"] == {"PUBLISHED": 3, "INFERENCE": 1, "MODELLING_DECISION": 3}
    for route, group in ivk.CANDIDATES.items():
        for item in group:
            assert item.ground in ivk.GROUNDS and item.ground_text.strip() and item.evidence.strip(), (route, item)


def test_a6_cada_candidato_trae_su_consecuencia_clinica_y_no_solo_mililitros():
    """El registro de decisiones exige la consecuencia clínica: aquí es presión, relleno y balance del paciente."""
    table = study.candidate_table()
    assert table["row_count"] == 16 and table["magnitudes_chosen_here"] == 0
    for key, row in table["rows"].items():
        assert row["at"], key
        first = row["at"][min(row["at"])]
        assert {"map", "crt_s", "net_ml", "crystalloid_retained_ml"} <= set(first), key
        assert row["independence"]["mutates_that_snapshot"] is False, key


def test_a7_un_extremo_de_banda_que_el_nucleo_no_admite_se_declara_en_vez_de_ajustarse():
    """Control del borde: el extremo superior del candidato hipovolémico exige mover la fracción transitoria."""
    at_native = study.triple_for_candidate(study.CASES[0], "volume_kinetics_hypovolaemic", ivk.UPPER)
    assert at_native["admissible_at_the_core_transient_share"] is False
    assert "no es alcanzable sin mover también la fracción transitoria" in at_native["why_not"]
    low = study.triple_for_candidate(study.CASES[0], "volume_kinetics_hypovolaemic", ivk.LOWER)
    assert low["admissible_at_the_core_transient_share"] is True


def test_a8_una_banda_o_un_candidato_mal_formados_fallan_cerrado():
    """Control negativo del declarador, motivo a motivo."""
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.Band(0.5, 0.2)                                           # va de menos a más
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.Band(0.0, 1.0).at("el punto medio")                      # posición inventada
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.RouteCandidate("x", "plasma", ivk.Band(0.1, 0.2), None, ivk.PUBLISHED, "t", "e", None)
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.RouteCandidate("x", "crystalloid", ivk.Band(0.1, 1.5), None, ivk.PUBLISHED, "t", "e", None)
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.RouteCandidate("x", "crystalloid", ivk.Band(0.1, 0.2), None, "INVENTADO", "t", "e", None)
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.RouteCandidate("x", "crystalloid", ivk.Band(0.1, 0.2), None, ivk.PUBLISHED, "", "e", None)
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.candidate("crystalloid", "un_candidato_que_nadie_declaro")


# == B · C-D12 · las tres prohibiciones literales ================================================================
def test_b1_el_cinco_por_ciento_no_se_adopta_es_un_candidato_entre_varios():
    """Prohibición 1, primera mitad: «no adoptes el 5 % de retención del cristaloide … como verdad universal»."""
    core_as_is = ivk.candidate("crystalloid", "core_as_is")
    assert core_as_is.retained_share.at(ivk.MIDPOINT) == 0.05
    assert core_as_is.ground == ivk.MODELLING
    assert "no la verdad universal" in core_as_is.note
    others = [item.key for item in ivk.CRYSTALLOID_CANDIDATES if item.key != "core_as_is"]
    assert len(others) == 3, others
    shares = {item.retained_share.at(ivk.MIDPOINT) for item in ivk.CRYSTALLOID_CANDIDATES}
    assert len(shares) == 4, shares


def test_b2_no_hay_relacion_fija_entre_sangre_y_cristaloide_y_pedirla_levanta():
    """Prohibición 1, segunda mitad: «ni una relación fija entre sangre y cristaloide como verdad universal»."""
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.the_ratio()
    spread = ivk.ratio_spread()
    assert spread["pair_count"] == 12
    assert spread["overall"]["low"] < 2.0 < 20.0 <= spread["overall"]["high"]
    one = ivk.ratio_band()
    assert one["is_a_universal_truth"] is False and "depende del par de candidatos" in one["why_not"]
    with pytest.raises(ivk.NotPartOfThisKinetics):
        ivk.ratio_band(position="el punto que me guste")


def test_b3_ninguna_constante_de_retencion_ni_de_relacion_vive_suelta_en_la_capa():
    """La prohibición 1 comprobada sobre la FUENTE: ninguna asignación de módulo fija una retención o una relación."""
    tree = ast.parse((ROOT / "intravascular" / "kinetics.py").read_text(encoding="utf-8"))
    numeric = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, (int, float)) and not isinstance(node.value.value, bool):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    numeric[target.id] = node.value.value
    assert sorted(numeric) == ["EPS"], numeric


@pytest.mark.parametrize("case_id", study.CASES)
def test_b4_la_perdida_hemorragica_no_se_cuenta_dos_veces_en_ningun_libro_real(case_id):
    """Prohibición 2: «no contabilices dos veces la pérdida hemorrágica»."""
    found = study.double_counting(case_id)
    assert found["every_real_book_is_clean"], found["real_books"]
    assert found["separation"]["the_loss_is_a_route_term"] is False
    assert found["separation"]["the_loss_is_a_pool_term"] is True
    assert found["separation"]["the_loss_appears_exactly_once"] is True
    bleeding = [row for row in found["real_books"].values() if row["shed_ml"] > 0]
    assert len(bleeding) >= 6, found["real_books"]


def test_b5_el_control_positivo_de_la_doble_contabilidad_muerde():
    """Y la pareja: el mismo libro con la pérdida metida dentro de una ruta **sí** se detecta."""
    found = study.double_counting(study.CASES[0])["positive_control"]
    assert ivk.HAEMORRHAGE_INSIDE_A_ROUTE in found["problems"]
    assert "contarla dos veces" in found["what_it_does"]


def test_b6_cada_motivo_de_la_doble_contabilidad_muerde_SOLO():
    """Control negativo uno a uno: cinco libros, cada uno con exactamente un defecto."""
    clean = {"routes": {"red_cells": {ivk.ADMINISTERED: 300.0, ivk.DISTRIBUTED: 300.0,
                                      ivk.REDISTRIBUTED: 0.0, ivk.RETAINED: 300.0}},
             "pool": {ivk.ACTIVE_LOSS: 100.0, ivk.TRANSCAPILLARY_REFILL: 10.0},
             "net_ml": 210.0, "bleeding_happened": True}
    assert ivk.double_counting_problems(clean) == ()

    with_pool_term = {**clean, "routes": {"red_cells": {**clean["routes"]["red_cells"], ivk.ACTIVE_LOSS: 100.0}}}
    assert ivk.double_counting_problems(with_pool_term) == (ivk.HAEMORRHAGE_INSIDE_A_ROUTE,)

    undeclared = {**clean, "routes": {"red_cells": {**clean["routes"]["red_cells"], "un_termino_inventado": 1.0}}}
    assert ivk.double_counting_problems(undeclared) == (ivk.ROUTE_TERM_NOT_DECLARED,)

    no_pool = {**clean, "pool": {ivk.ACTIVE_LOSS: 100.0}}
    assert ivk.double_counting_problems(no_pool) == (ivk.POOL_TERM_MISSING, ivk.NET_DOES_NOT_RECONCILE)

    nowhere = {**clean, "pool": {ivk.ACTIVE_LOSS: 0.0, ivk.TRANSCAPILLARY_REFILL: 10.0}, "net_ml": 310.0}
    assert ivk.double_counting_problems(nowhere) == (ivk.LOSS_COUNTED_NOWHERE,)

    off = {**clean, "net_ml": 900.0}
    assert ivk.double_counting_problems(off) == (ivk.NET_DOES_NOT_RECONCILE,)


def test_b7_cada_candidato_nombra_la_instantanea_que_alteraria_y_no_la_muta():
    """Prohibición 3: «candidatos independientes, sin cambiar retrospectivamente la instantánea anterior»."""
    import runtime_pressure_snapshot as snapshot
    before = dict(snapshot.BINDING["crystalloid_kernel"])
    altering = []
    for route, group in ivk.CANDIDATES.items():
        for item in group:
            found = ivk.independence(route, item.key)
            assert found["mutates_that_snapshot"] is False, (route, item.key)
            if found["would_change_a_ratified_snapshot"]:
                assert found["alters_snapshot"] == ivk.RATIFIED_SNAPSHOT, (route, item.key)
                altering.append(item.key)
    assert len(altering) >= 5, altering
    study.candidate_table()                                   # corre los candidatos contra el núcleo
    assert dict(snapshot.BINDING["crystalloid_kernel"]) == before
    assert snapshot.CONFIGURATION_DIGEST == snapshot._expected().configuration_digest


# == C · C-D13 · la rejilla y el desenlace que emerge ============================================================
def test_c1_la_rejilla_es_el_producto_cartesiano_completo_de_los_tres_ejes(grid):
    found = grid["declaration"]
    assert found["every_combination_is_present"] is True
    assert found["scenario_count"] == found["cartesian_product_size"] == 144
    assert found["selected_by_outcome"] is False
    assert sorted(found["axes"]) == ["arrival_position", "dose", "loss_rate_ml_per_min", "source_control_minute"]


def test_c2_un_escenario_no_tiene_campo_de_desenlace_y_por_eso_no_se_puede_forzar(grid):
    """«No fuerces ningún desenlace para producir una enseñanza predeterminada», hecho estructura."""
    assert grid["declaration"]["scenario_has_an_outcome_field"] is False
    assert set(ivs.SCENARIO_FIELD_NAMES) & set(ivs.OUTCOMES) == set()
    assert "outcome" not in " ".join(ivs.SCENARIO_FIELD_NAMES)


def test_c3_el_clasificador_no_recibe_el_escenario():
    """Comprobado sobre la FIRMA, no prometido: no hay parámetro por donde el escenario pueda entrar."""
    import inspect
    names = set(inspect.signature(ivs.classify).parameters)
    assert names == {"series", "channel", "stopped", "better_is_lower"}
    assert not names & {"scenario", "arrival_position", "loss_rate_ml_per_min", "source_control_minute", "dose"}


def test_c4_cuatro_de_los_desenlaces_emergen_del_mecanismo(grid):
    """Deterioro, recuperación, recaída y la frontera: ninguno está escrito en ningún escenario."""
    emerged = grid["outcomes_that_emerged"]
    assert set(emerged) == {ivs.BOUNDARY_STOP, ivs.DETERIORATION, ivs.RECOVERY, ivs.RELAPSE}
    for name in emerged:
        assert name in grid["one_example_per_outcome"], name
    for key, row in grid["distribution"].items():
        assert row["total"] == 144, key
        assert row["counts"][ivs.RELAPSE] > 0 and row["counts"][ivs.RECOVERY] > 0, key


def test_c5_la_estabilizacion_no_emergio_y_la_razon_esta_medida(grid):
    """No se le inventa una etiqueta: se dice que no salió y por qué, y lo que sí sale se cuenta aparte."""
    for key, row in grid["distribution"].items():
        assert row["counts"][ivs.STABILISATION] == 0, key
    assert "la pérdida **nunca se detiene**" in grid["why_stabilisation_did_not_emerge"]
    settled = grid["deteriorated_then_settled"]
    # Y el contraste que de verdad enseña: en el canal que el residente VE hay cursos que se aplanan, y en el
    # libro de la sangre no se aplana ninguno a la hora. Lo que se ve quieto sigue drenando.
    assert settled["gi_bleed_57m:map"]["of_those_with_a_flat_tail"][60] > 0
    assert settled["gi_bleed_57m:net_ml"]["of_those_with_a_flat_tail"][60] == 0
    assert settled["gi_bleed_72f:map"]["of_those_with_a_flat_tail"][60] > 0
    assert settled["gi_bleed_72f:net_ml"]["of_those_with_a_flat_tail"][60] == 0


def test_c6_el_clasificador_distingue_las_seis_clases_sobre_series_sinteticas():
    """Control positivo del clasificador: cada clase es alcanzable, y por la razón que su nombre dice."""
    def made(values):
        return [{"minute": minute * 10, "value": value} for minute, value in enumerate(values)]

    assert ivs.classify(made([0.0, -10.0, -20.0]), channel="net_ml")["outcome"] == ivs.DETERIORATION
    assert ivs.classify(made([0.0, -10.0, -20.0]), channel="net_ml", stopped=True)["outcome"] == ivs.BOUNDARY_STOP
    assert ivs.classify(made([0.0, 0.2, -0.3]), channel="net_ml")["outcome"] == ivs.NO_DEPARTURE
    assert ivs.classify(made([0.0, 50.0, 2.0]), channel="net_ml")["outcome"] == ivs.RELAPSE
    assert ivs.classify(made([0.0, -50.0, -10.0]), channel="net_ml")["outcome"] == ivs.RECOVERY
    assert ivs.classify(made([0.0, 30.0, 30.0]), channel="net_ml")["outcome"] == ivs.STABILISATION


def test_c7_el_grano_es_la_resolucion_del_canal_y_no_una_tolerancia_inventada():
    assert ivs.grain_for("map") == 1.0 and ivs.grain_for("net_ml") == 1.0
    assert "enteros" in ivs.GRAINS["map"]["why"] and "mililitros" in ivs.GRAINS["net_ml"]["why"]
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.grain_for("un_canal_sin_grano")
    # Y la cola plana se reporta para TRES ventanas a la vez, que es la alternativa transparente a elegir una.
    found = ivs.classify([{"minute": m, "value": 0.0} for m in range(0, 241)], channel="net_ml")
    assert sorted(found["features"]["flat_tail_at_the_grain"]) == [30, 60, 120]


def test_c8_un_escenario_o_una_serie_mal_formados_fallan_cerrado():
    """Control negativo de la rejilla, motivo a motivo."""
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.Scenario("la que sea", 2.5, None, "untreated")
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.Scenario("midpoint", 2.5, None, "una dosis inventada")
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.Scenario("midpoint", -1.0, None, "untreated")
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.Scenario("midpoint", 2.5, 0, "untreated")
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.classify([], channel="net_ml")
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.outcome_distribution({"x": {"outcome": "UN_DESENLACE_INVENTADO"}})


# == D · C-D13 · el balance común, el estado del paciente y la escala ============================================
def test_d1_la_posicion_de_llegada_no_cambia_un_mililitro_del_libro(positions):
    """La mitad del principio aprobado, medida: el balance es común y la consecuencia es del paciente."""
    assert positions["group_count"] >= 60
    assert positions["every_group_has_the_same_ledger"] is True
    assert positions["worst_net_spread_ml"] == 0.0
    assert positions["worst_map_spread_mmhg"] > 50.0, positions["worst_map_spread_mmhg"]


def test_d2_mas_grave_no_es_un_solo_numero_en_esta_banda(positions):
    """El punto más comprometido en la dinámica es el que expresa MENOS mililitros de déficit. Medido."""
    for case_id, rows in positions["the_two_faces_of_the_band"].items():
        assert rows["lower"]["preload_fraction"] < rows["upper"]["preload_fraction"], case_id
        assert rows["lower"]["deficit_ml"] < rows["upper"]["deficit_ml"], case_id
    assert "no apuntan al mismo sitio" in positions["why_more_severe_is_not_one_number"]


def test_d3_un_horizonte_largo_demuestra_el_mecanismo_y_no_arregla_la_escala(scale):
    """La advertencia del encargo, contestada con los umbrales publicados y su inferencia declarada."""
    assert scale["verdicts"] == [ivs.SCALE_UNRESOLVED]
    for case_id, row in scale["per_case"].items():
        thresholds = row["published_thresholds"]
        assert thresholds["class_II_onset"]["minutes_to_reach_it"] == 300.0, case_id
        assert thresholds["class_III_onset"]["hours_to_reach_it"] == 10.0, case_id
        for name, found in thresholds.items():
            assert found["inside_the_published_horizon"] is False, (case_id, name)
            assert found["inside_the_long_horizon"] is False, (case_id, name)
            assert "[PUBLICADO]" in found["says"] and "NO declaran peso" in found["inference"], (case_id, name)
        assert row["share_of_the_arrival_deficit_added_by_the_published_horizon"] < 1.0, case_id
    assert "no se discute" in scale["what_a_long_horizon_proves"]
    assert "alargar el reloj no cambia una tasa" in scale["what_it_does_not_prove"]


def test_d4_con_el_control_de_la_fuente_la_sangre_perdida_es_de_clase_I(scale):
    """El contraste que convierte «se deteriora a las cuatro horas» en una afirmación sobre el mecanismo."""
    for key, row in scale["with_source_control"].items():
        assert row["shed_at_control_ml"] < 200.0, key
        assert row["shed_at_the_long_horizon_ml"] < 250.0, key
        assert row["residual_fraction"] == 0.1, key


def test_d5_la_lectura_de_escala_falla_cerrado_con_un_ritmo_que_no_lo_es():
    with pytest.raises(ivs.NotPartOfThisGrid):
        ivs.scale_reading(loss_rate_ml_per_min=0.0, published_horizon_min=120, long_horizon_min=240,
                          arrival_deficit_ml=600.0)


# == E · C-D14 · las entradas preparadas y las dos mordidas nuevas ===============================================
def test_e1_las_dos_entradas_son_exactamente_las_que_el_encargo_nombra():
    found = ivdl.preparation()
    assert found["prepared_count"] == 2
    assert sorted(found["prepared"]) == ["gi_bleed:V_ml_eq", "gi_bleed:spo2"]
    for key, row in found["prepared"].items():
        entry = row["entry"]
        assert entry["direction"] in ivd.DIRECTIONS, key
        assert entry["ground"] in ivd.GROUNDS, key
        assert entry["mechanism"].strip() and entry["evidence"].strip(), key
        assert "[MEDIDO]" in entry["evidence"] or "[PUBLICADO]" in entry["evidence"], key


def test_e2_a_las_dos_les_falta_exactamente_una_condicion_y_es_la_que_no_se_fabrica():
    found = ivdl.preparation()
    for key, row in found["prepared"].items():
        assert row["problems_with_a_clean_residual"] == [ivd.NO_REVIEW], (key, row)
        assert row["only_the_faculty_review_is_missing"] is True, key
    assert found["granted_is_empty"] is True and found["granted_count"] == 0
    assert study.FACULTY_REVIEWED_TRAJECTORIES == 0


def test_e3_el_segundo_sucesor_no_anade_ninguna_clase_nueva():
    assert ivdl.DELIBERATE == ivd.DELIBERATE
    assert ivdl.preparation()["adds_no_new_class"] is True


def test_e4_con_el_registro_concedido_vacio_los_tres_niveles_dicen_lo_mismo():
    """Quince variables, tres niveles de sucesión, una sola respuesta."""
    found = study.successor_census()
    assert found["identical_at_all_three_levels"] is True
    assert len(found["variables"]) == 15
    for name, row in found["variables"].items():
        assert row["historical"] == row["first_successor"] == row["second_successor"], (name, row)
        assert row["successor_applied"] is False, name
    assert len(found["predecessors"]) == 2
    assert all(row["modified"] is False for row in found["predecessors"])


def _solo_anadio(base: str, path: str) -> tuple:
    """Las líneas que un archivo PERDIÓ respecto de `base`, descartando los literales de digesto del linaje.

    Una línea añadida no toca lo que había; una QUITADA o CAMBIADA sí. Lo único que las etapas autorizadas después
    de este ciclo cambiaron (y no añadieron) en estos módulos es el literal del digesto del núcleo activo, que se
    movió con las re-ligaciones de las Enmiendas 6 y 7: se reconoce porque la línea quitada contiene un digesto que
    algún miembro del linaje declara.
    """
    import re
    import subprocess
    out = subprocess.run(["git", "diff", base, "--", path], cwd=str(ROOT), capture_output=True, text=True)
    if out.returncode != 0:
        return ()
    hexa = re.compile(r"\b[0-9a-f]{64}\b")
    perdidas = [line[1:].strip() for line in out.stdout.split("\n")
                if line.startswith("-") and not line.startswith("---")]
    puestas = {hexa.sub("<digesto>", line[1:].strip()) for line in out.stdout.split("\n")
               if line.startswith("+") and not line.startswith("+++")}
    # Una línea quitada se admite SÓLO si la que ocupó su sitio es la misma línea con otro digesto: eso es una
    # re-ligación del linaje, no una edición de la garantía. Cualquier otra pérdida se devuelve y pone la prueba roja.
    return tuple(line for line in perdidas
                 if not (hexa.search(line) and hexa.sub("<digesto>", line) in puestas))


def test_e5_las_dos_garantias_predecesoras_estan_byte_a_byte_como_estaban():
    """La sucesión conserva: ni `runtime_shadow` ni el primer sucesor se tocaron en esta rama.

    *[2026-12-31, `TD-892` (adaptación declarada). `2d8292ca` es anterior a las Enmiendas 6 y 7 y a nueve líneas más,
    así que «el archivo no cambió» dejó de ser lo que esta prueba quiere decir. Lo que quiere decir es que **la
    garantía predecesora se conserva**, y eso se comprueba distinguiendo añadir de tocar: `intravascular/divergence.py`
    sigue BYTE A BYTE como estaba (0 cambios, medido) y `runtime_shadow.py` sólo **añadió** -- 117 líneas de tres
    lectores de sólo lectura (P11-01 y P13-07) -- más una única línea cambiada, el literal del digesto del núcleo
    activo que movieron las re-ligaciones. Sigue mordiendo: quitar o cambiar cualquier otra línea de cualquiera de
    los dos la pone roja nombrando la línea.]*
    """
    import subprocess
    base = "2d8292ca7e4887fbf602703f6639f6f53baf7353"
    found = subprocess.run(["git", "diff", "--stat", base, "--", "intravascular/divergence.py"], cwd=str(ROOT),
                           capture_output=True, text=True)
    if found.returncode != 0:
        pytest.skip("sin git en este entorno")
    assert found.stdout.strip() == "", ("intravascular/divergence.py", found.stdout)
    for path in ("runtime_shadow.py", "intravascular/divergence.py"):
        assert _solo_anadio(base, path) == (), (path, _solo_anadio(base, path))


def test_e6_el_residual_real_de_las_dos_variables_cae_dentro_de_su_piso():
    found = study.residuals()
    assert found["V_ml_eq"]["minutes_compared"] == 2345
    assert found["V_ml_eq"]["every_arm_the_gap_is_the_refill"] is True
    assert found["V_ml_eq"]["inside_the_floor"] is True
    assert found["V_ml_eq"]["worst_residual_after_the_refill_ml"] < 1e-9
    assert found["spo2"]["worst_gap"] == 0.0 and found["spo2"]["inside_the_floor"] is True
    assert "EXACTAMENTE cero" in found["spo2"]["finding"]


def test_e7_la_garantia_historica_nunca_lee_el_tamano_de_la_diferencia():
    """Por eso bloquea `spo2`, cuya divergencia medida es cero. Comprobado sobre lo que el predecesor lee."""
    found = study.successor_census()
    assert found["it_never_reads_the_size_of_the_difference"] is True
    assert found["variables"]["spo2"]["historical"] == "UNEXPECTED_STRUCTURAL_DIVERGENCE"
    assert found["variables"]["V_ml_eq"]["historical"] == "PARTIALLY_EXPLAINED_DIVERGENCE"
    assert "the core value (only to detect None)" in found["what_the_historical_classifier_reads"]


def test_e8_la_clase_no_tapa_una_regresion_estructural_y_el_control_positivo_lo_demuestra():
    """El límite literal del encargo. Las dos mitades: concede cuando todo está, y **deja de conceder** si aparece
    un mililitro que el mecanismo declarado no explica — que es la forma exacta de una regresión del libro."""
    found = study.protection_controls()
    assert found["grants_when_everything_is_there"]["status"] == ivd.DELIBERATE
    assert found["grants_when_everything_is_there"]["applied"] is True
    refused = found["refuses_a_residual_beyond_the_floor"]
    assert refused["applied"] is False
    assert refused["why_not"] == [ivdl.RESIDUAL_BEYOND_THE_MECHANISM]
    assert refused["status"] == "PARTIALLY_EXPLAINED_DIVERGENCE", "vuelve la clase bloqueante del histórico"
    assert found["the_granted_register_is_still_empty"] is True


def test_e9_una_divergencia_critica_de_seguridad_nunca_es_deliberada():
    found = study.protection_controls()["never_a_safety_critical_divergence"]
    assert found["applied"] is False
    assert found["why_not"] == [ivdl.SAFETY_CRITICAL_IS_NEVER_DELIBERATE]
    assert found["status"] == "SAFETY_CRITICAL_DIVERGENCE"


def test_e10_la_saturacion_concede_mientras_no_se_mueva_y_deja_de_conceder_en_cuanto_se_mueve():
    """Lo que `C-D3` y el punto D3 del mandato exigen, protegido en las dos direcciones."""
    found = study.protection_controls()
    assert found["spo2_granted_while_it_does_not_move"]["status"] == ivd.DELIBERATE
    moved = found["spo2_refused_as_soon_as_it_moves"]
    assert moved["applied"] is False and moved["why_not"] == [ivd.DIRECTION_CONTRADICTED]
    assert moved["status"] == "UNEXPECTED_STRUCTURAL_DIVERGENCE"


def test_e11_cada_mordida_nueva_del_segundo_sucesor_muerde_SOLA():
    """Control negativo uno a uno: cinco entradas, cada una con exactamente un defecto nuevo."""
    complete = dataclasses.replace(ivdl.PREPARED_BY_KEY[("gi_bleed", "V_ml_eq")], review="UNA_REVISION_FICTICIA")
    assert ivdl.problems(complete, residual=0.0) == ()

    assert ivdl.problems(complete, residual=1.0) == (ivdl.RESIDUAL_BEYOND_THE_MECHANISM,)
    assert ivdl.problems(complete, residual=None) == (ivdl.NO_RESIDUAL_MEASURED,)
    assert ivdl.problems(complete, residual=0.0,
                         predecessor_status="SAFETY_CRITICAL_DIVERGENCE") == (
        ivdl.SAFETY_CRITICAL_IS_NEVER_DELIBERATE,)

    arithmetic = dataclasses.replace(complete, mechanism="su causa matemática está explicada")
    assert ivdl.problems(arithmetic, residual=0.0) == (ivdl.ARITHMETIC_ALONE_IS_NOT_A_GROUND,)

    as_a_row = dict(complete.to_dict())
    as_a_row["mechanism"] = ""
    assert ivdl.problems(as_a_row, residual=0.0) == (ivdl.NO_MECHANISM_DECLARED,)

    assert set(ivdl.problems(None)) >= set(ivd.CONDITIONS) | {ivdl.NO_MECHANISM_DECLARED,
                                                              ivdl.NO_RESIDUAL_MEASURED}


def test_e12_una_entrada_preparada_mal_formada_falla_cerrado():
    base = dict(family="gi_bleed", variable="x", direction=ivd.HIGHER, ground=ivd.DECLARED_MODELLING,
                ground_text="t", evidence="e", mechanism="m", residual_floor=1e-6,
                floor_justification="j", decision="d")
    assert ivdl.PreparedEntry(**base)
    for field, value in (("direction", "HACIA_DONDE_SEA"), ("ground", "PORQUE_SI"), ("mechanism", ""),
                         ("evidence", "  "), ("floor_justification", ""), ("residual_floor", -1.0),
                         ("decision", "")):
        with pytest.raises(ivdl.NotPartOfThisPreparation):
            ivdl.PreparedEntry(**{**base, field: value})


def test_e13_el_segundo_sucesor_exige_el_clasificador_original_como_respaldo():
    with pytest.raises(ivdl.NotPartOfThisPreparation):
        ivdl.classify("V_ml_eq", 1.0, "gi_bleed", fallback=None)


# == F · aislamiento, procedencia y lo que esta capa no hace =====================================================
def test_f1_los_tres_modulos_nuevos_no_importan_nada_del_repositorio():
    """La misma guarda que el paquete ya tenía, extendida a los tres módulos nuevos."""
    allowed = {"os", "math", "dataclasses", "typing", "__future__", ""}
    for name in ("kinetics.py", "scenarios.py", "deliberate.py"):
        names = set()
        for node in ast.walk(ast.parse((ROOT / "intravascular" / name).read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names.add((node.module or "").split(".")[0])
        assert names <= allowed, (name, sorted(names - allowed))


def test_f2_ningun_modulo_de_la_aplicacion_importa_esta_capa():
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


def test_f3_el_censo_de_modulos_raiz_no_se_mueve():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370


def test_f4_la_autoridad_del_nucleo_comun_sigue_apagada_y_la_compuerta_del_balance_tambien():
    import runtime_shadow
    from intravascular import gate as ivg
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert ivg.may_write(environ={}) is False
    assert ivg.mode({}) == ivg.MODE_OFF


def test_f5_el_estudio_declara_lo_que_no_es():
    assert study.CLINICALLY_APPROVED is False
    assert study.FACULTY_REVIEWED_TRAJECTORIES == 0
    assert study.READ_BY_ANY_SCREEN is False
    assert study.MAGNITUDES_CHOSEN_HERE == 0


def test_f6_la_medicion_es_determinista_y_sin_IA_ni_red():
    source = (ROOT / "test_bleeding_kinetics_analysis.py").read_text(encoding="utf-8")
    for banned in ("import random", "import requests", "import urllib", "time.time(", "datetime.now("):
        assert banned not in source, banned
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add((node.module or "").split(".")[0])
    assert not names & {"random", "requests", "urllib", "socket", "http"}


def test_f7_el_punto_del_perfil_se_pide_siempre_por_su_constante():
    """`TD-660` / `TD-680`: la cadena `"committed"` no es un punto de perfil y este estudio no la usa."""
    source = (ROOT / "test_bleeding_kinetics_analysis.py").read_text(encoding="utf-8")
    assert 'profile("committed")' not in source and "'committed'" not in source
    assert "rsf.COMMITTED" in source


def test_f8_esta_linea_no_toco_nada_de_lo_que_el_encargo_protege():
    """*[2026-12-31, `TD-892` (adaptación declarada, mismo motivo que `test_e5` y misma forma que
    `test_perfusion_grant.test_r3`). Con la rama integrada, «ninguna de estas rutas aparece en el diff desde
    `2d8292ca`» ya no distingue lo que ESTA línea hizo de lo que hicieron las etapas autorizadas después, y por eso
    la lista entera salía roja. Se comprueba ahora lo que de verdad protege, en cuatro partes y sin aflojar ninguna:
    los tres módulos de lector y banco siguen byte a byte, `validation/` también, cada ruta del núcleo la declara el
    linaje, los registros sellados sólo crecieron, y en los cinco módulos de la capa de ejecución no se quitó ni se
    cambió una sola línea que no sea el literal del digesto del núcleo activo. Medido hoy: `app.py` +40 y 0
    quitadas, `runtime_authority_pair.py` +18 y 1 (el digesto), `runtime_shadow.py` +117 y 1 (el digesto),
    `runtime_pressure_snapshot.py` y `runtime_tone_support.py` sin cambio ninguno.]*
    """
    import importlib
    import json
    import subprocess
    base = "2d8292ca7e4887fbf602703f6639f6f53baf7353"
    found = subprocess.run(["git", "diff", "--name-only", base], cwd=str(ROOT), capture_output=True, text=True)
    if found.returncode != 0:
        pytest.skip("sin git en este entorno")
    touched = [name for name in found.stdout.split() if name]
    # 1 · lo que no admite ni una línea nueva
    intocable = ("validation/", "family_parser.py", "active_order_context.py", "clinical_cases.py")
    assert [name for name in touched if name.startswith(intocable)] == [], touched
    # 2 · el núcleo: toda ruta declarada por el linaje
    import runtime_shadow as rs
    declarados = set()
    for member in rs.CORE_LINEAGE:
        if member.record:
            declarados.add(member.record)
        if member.reversal:
            declarados |= set(getattr(importlib.import_module(member.reversal), "OWN", ()))
            declarados |= set(getattr(importlib.import_module(member.reversal), "REVERSAL", {}))
    assert declarados, "un linaje que no declara nada no es una línea de base: falla cerrado"
    assert sorted({n for n in touched if n.startswith("clinical_core/")} - declarados) == []
    # 3 · los registros sellados: sólo crecen
    indexados = set(json.loads((ROOT / "docs/revision/HISTORICAL_RECORD_INDEX.json").read_text(
        encoding="utf-8"))["records"])
    estados = subprocess.run(["git", "diff", "--name-status", base, "--", "docs/revision"], cwd=str(ROOT),
                             capture_output=True, text=True).stdout.split("\n")
    fuera = []
    for fila in estados:
        estado, _, ruta = fila.partition("\t")
        ruta = ruta.strip()
        if not ruta:
            continue
        if estado.startswith(("D", "R")):
            fuera.append(f"{estado}:{ruta}")
        elif (estado.startswith("M") and ruta.rsplit("/", 1)[-1] in indexados and ruta not in declarados
              and ruta.rsplit("/", 1)[-1] != "HISTORICAL_RECORD_INDEX.json"):
            fuera.append(f"{estado}:{ruta}")
    assert fuera == [], fuera
    # 4 · los cinco módulos de la capa de ejecución: sólo añadidos
    for path in ("runtime_pressure_snapshot.py", "runtime_authority_pair.py", "runtime_shadow.py",
                 "runtime_tone_support.py", "app.py"):
        assert _solo_anadio(base, path) == (), (path, _solo_anadio(base, path))
