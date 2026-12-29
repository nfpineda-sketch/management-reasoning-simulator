"""Las aserciones de `test_gi_domain_sequence_analysis.py` (FD-P9-01).

Separadas del arnés por la misma razón que en las capas anteriores: el arnés mide y este archivo exige. Lo que se
exige aquí es de tres clases y conviene no mezclarlas:

* que la **medición sea fiel**: el atajo del censo da exactamente lo mismo que volver a recorrer el árbol, los
  nombres declarados existen de verdad en el código que se dice que los contiene, y el control del criterio pasa;
* que esta capa **no haya tocado nada**: ninguna bandera, ninguna concesión, ninguna pantalla, ningún almacén,
  ninguna IA, ningún módulo raíz nuevo;
* que lo que el documento **afirma** sea lo que la medición dice, y no una versión redondeada de ello.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import test_gi_domain_sequence_analysis as seq

ROOT = pathlib.Path(__file__).resolve().parent


# -- la medición es fiel ---------------------------------------------------------------------------------------

def test_the_nine_domains_of_the_mandate_are_nine_and_in_its_order():
    assert len(seq.THE_NINE) == 9, seq.THE_NINE
    assert seq.THE_NINE == (
        "arterial_pressure", "perfusion_and_capillary_refill", "heart_rate", "volume_and_haemoglobin",
        "lactate", "respiration_and_acid_base", "consciousness", "definitive_source_control",
        "deterioration_recovery_relapse"), seq.THE_NINE
    assert len(seq.THE_EIGHT_STEPS) == 8, seq.THE_EIGHT_STEPS


def test_the_census_shortcut_gives_exactly_what_re_walking_the_tree_gives():
    """El atajo del censo —recorrer el árbol una vez y recalcular sólo los sitios por dominio— se comprueba contra
    la forma publicada, que vuelve a recorrer el árbol entero. Si no fuesen idénticos, todas las cifras de coste de
    esta capa estarían medidas sobre otro árbol."""
    from unittest import mock
    import test_integration_cost_analysis as cost
    with mock.patch.object(cost, "FIELDS", ("crt",)):
        full = cost.classification(cost.world())
    base = cost.world()
    with mock.patch.object(cost, "FIELDS", ("crt",)):
        sites = cost.reader_sites(base["sources"])
    state = dict(base)
    state["sites"] = sites
    assert cost.classification(state) == full, "el atajo del censo no reproduce el recorrido completo"


def test_the_criterion_would_also_choose_the_only_domain_that_was_transferred():
    control = seq.transferability()["the_control"]
    assert control["which"] == "arterial_pressure"
    assert control["it_passes_every_gate"] is True, control
    order = seq.the_order()
    for scope in ("scoped_to_this_family", "scoped_to_the_whole_bank"):
        assert order[scope]["the_control_passes_every_gate"] is True, (scope, order[scope]["control_gates"])


def test_the_most_expensive_domain_of_the_census_is_the_one_that_was_transferred():
    """El coste ordena y no califica: si el dominio más caro no fuese el transferido, el criterio estaría usando el
    coste como compuerta sin decirlo."""
    census = seq.reader_census()
    costs = {name: census[name]["sites"] for name in seq.THE_NINE}
    assert max(costs, key=costs.get) == "arterial_pressure", costs


def test_every_field_the_document_says_the_vitals_panel_reads_is_read_in_its_source():
    """Los campos del panel de constantes se declaran en el arnés; aquí se comprueba que cada uno aparece de verdad
    en el cuerpo de `app.py::_vitals_cells`, para que la declaración no sea una lista de deseos."""
    source = (ROOT / "app.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    body = None
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "_vitals_cells":
            body = ast.get_source_segment(source, node)
            break
    assert body is not None, "no se encontró `app.py::_vitals_cells`"
    panel = tuple(field for field, where in seq.WHAT_THE_RESIDENT_SEES.items() if where.startswith("panel"))
    missing = tuple(field for field in panel if field not in body)
    assert not missing, missing


def test_every_invariant_name_the_coverage_claims_exists_in_the_published_registry():
    coverage = seq.invariant_coverage()
    for name, row in coverage["per_domain"].items():
        assert row["every_name_exists"], (name, row["unknown_names"])


def test_the_two_phrases_for_a_blood_count_really_behave_as_the_harness_says():
    """El arnés pide «order hemoglobin» y no «order a complete blood count» porque medido el segundo no produce
    nada en esta familia. Si eso cambiase, la medición del dominio de la hemoglobina cambiaría con ello."""
    import family_engine
    import pilot_acceptance as acceptance
    for phrase, (produces, note) in seq.CBC_PHRASES_MEASURED.items():
        encounter = acceptance.Encounter(seq.CASES[0])
        encounter.order(phrase)
        for _ in range(8):
            family_engine.advance_clinical_time(encounter.state, 1, label="exam")
        produced = "hemoglobin" in (encounter.state.get("diagnostics") or {})
        assert produced is produces, (phrase, note, produced)


# -- lo que la medición encontró, afirmado tal cual --------------------------------------------------------------

def test_the_core_refuses_the_acid_base_physiology_in_this_family():
    for case in seq.CASES:
        row = seq.core_computability()[case]["respiration_and_acid_base"]
        assert row["computes"] is False
        assert "acid-base physiology is off" in (row["refusal"] or ""), row
        assert row["the_profile_declares"]["acid_base_active"] is False, row


def test_the_legacy_gas_never_moves_in_any_arm_of_either_patient():
    gas = seq.the_legacy_gas_does_not_move()
    for key, series in gas["per_run"].items():
        for field in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"):
            assert series[field]["it_never_moves"] is True, (key, field, series[field])
    assert gas["the_legacy_engine_only_moves_the_gas_for"] == ("asthma", "opioid")


def test_the_lactate_and_the_haemoglobin_of_the_legacy_engine_do_move():
    """El control del hallazgo anterior: si TODO el laboratorio estuviese inerte, el hallazgo sería del arnés y no
    del motor. El lactato y la hemoglobina sí se mueven en el mismo encuentro."""
    gas = seq.the_legacy_gas_does_not_move()
    for key, series in gas["per_run"].items():
        for field in ("lactate_mmol_l", "hemoglobin_g_dl"):
            assert series[field]["it_never_moves"] is False, (key, field, series[field])


def test_the_two_engines_disagree_about_the_haemoglobin_by_an_order_of_magnitude():
    hb = seq.haemoglobin_comparison()
    for case in seq.CASES:
        legacy = hb["per_case"][case]["the_legacy_engine"]["untreated"]["change"]
        core = hb["per_case"][case]["the_core"]["untreated"]["change_in_120"]
        assert legacy is not None and core is not None
        assert abs(legacy) > 8 * abs(core), (case, legacy, core)


def test_five_of_the_nine_domains_have_nowhere_to_write_a_core_value():
    targets = seq.write_targets()["per_domain"]
    without = tuple(name for name in seq.THE_NINE if not targets[name]["a_write_target_exists_today"])
    assert without == ("volume_and_haemoglobin", "lactate", "respiration_and_acid_base",
                       "definitive_source_control", "deterioration_recovery_relapse"), without
    assert targets["arterial_pressure"]["a_write_target_exists_today"] is True


def test_no_reader_anywhere_is_allowed_the_common_value():
    routing = seq.routing_state()
    assert routing["readers_consuming_a_common_result"] == 0, routing["views"]
    assert routing["routed_readers_in_total"] > 0, routing["views"]


def test_the_candidate_layers_of_six_domains_are_out_of_the_runtime_s_reach():
    layers = seq.candidate_layers()["per_domain"]
    unreachable = tuple(name for name in seq.THE_NINE if layers[name]["the_runtime_reaches_it"] is False)
    assert set(unreachable) == {"volume_and_haemoglobin", "lactate", "respiration_and_acid_base",
                                "consciousness", "definitive_source_control",
                                "deterioration_recovery_relapse"}, unreachable


def test_only_the_pressure_passes_step_six_and_nothing_has_been_retired():
    steps = seq.itinerary()
    assert steps["domains_that_pass_step_6"] == ("arterial_pressure",), steps["domains_that_pass_step_6"]
    assert steps["mechanisms_retired"] == 0


def test_the_arrival_gate_is_a_copy_and_the_document_says_so():
    """La compuerta del arribo afirma «el residente no ve saltar el número», no «el mecanismo reproduce al
    paciente»: medido, cinco dominios arrancan copiando el ancla del caso, la presión entre ellos."""
    anchored = seq.arrival_is_anchored_or_derived()["per_domain"]
    assert anchored["arterial_pressure"]["the_arrival_is_a_copy_of_the_case_anchor"] is True
    assert anchored["heart_rate"]["the_arrival_is_a_copy_of_the_case_anchor"] is True


def test_the_fraction_is_published_in_its_two_versions_and_is_not_inflated():
    sustained = seq.entirely_sustained()
    stage_zero = sustained["stages"][0]
    assert stage_zero["fields_from_the_core_by_default"] == 0, stage_zero
    assert stage_zero["fields_from_the_core_under_the_published_development_grant"] == 3, stage_zero
    # Los campos que ningún dominio de los nueve reclama se cuentan en el denominador: sacarlos subiría el
    # porcentaje sin que nada cambiase para el paciente.
    assert set(sustained["fields_no_domain_of_the_nine_claims"]) <= set(sustained["the_denominator"]["fields"])
    assert sustained["after_the_whole_recommended_order"]["percent"] < 100.0


def test_no_patient_is_wholly_sustained_by_the_core():
    indicators = seq.the_five_indicators()
    assert indicators["1_patients_wholly_sustained_by_the_core"]["count"] == 0
    assert indicators["3_legacy_mechanisms_substituted_and_retired"]["count"] == 0


# -- esta capa no tocó nada ---------------------------------------------------------------------------------------

def test_the_authority_flag_is_false_and_this_layer_does_not_touch_it():
    """Se comprueba por AST y no por texto: el arnés **nombra** `COMMON_CORE_RUNTIME_AUTHORITY` dentro de una
    cadena, porque publicar su valor es parte de la medición, y una prueba por subcadena confundiría nombrarlo con
    asignarlo. Lo que no puede haber es una **asignación**, ni un parche sobre un módulo del tiempo de ejecución."""
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    source = (ROOT / "test_gi_domain_sequence_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    forbidden = {"COMMON_CORE_RUNTIME_AUTHORITY", "COMMON_VIEW_READERS", "LIVE_GRANT", "AUTHORITY_DOMAIN",
                 "UNROUTED_DOMAIN_READERS_REMAIN", "RETIREMENT_CONDITION"}
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        for target in targets:
            name = target.id if isinstance(target, ast.Name) else getattr(target, "attr", None)
            assert name not in forbidden, name
    # Los únicos parches del arnés son sobre el módulo del censo, para pedirle otro dominio. Ninguno toca un
    # módulo del tiempo de ejecución.
    runtime = {"runtime_shadow", "runtime_authority", "runtime_shadow_families", "perfusion_view",
               "physiology_view", "observable_view", "family_engine", "app"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in {
                "patch", "object", "setattr"} and node.args:
            first = node.args[0]
            referenced = first.id if isinstance(first, ast.Name) else getattr(first, "attr", None)
            assert referenced not in runtime, referenced
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                assert first.value.split(".")[0] not in runtime, first.value


def test_this_layer_calls_no_ai_and_touches_no_network():
    """Por AST, como las capas anteriores: ni un import de la capa de IA ni de la red."""
    source = (ROOT / "test_gi_domain_sequence_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            imported.add((node.module or "").split(".")[0])
    forbidden = {"ai_interpreter", "anthropic", "openai", "requests", "urllib", "httpx", "socket"}
    assert not (imported & forbidden), imported & forbidden


def test_this_layer_writes_nothing_and_persists_nothing():
    source = (ROOT / "test_gi_domain_sequence_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr not in {"write_text", "write_bytes", "save", "persist", "mkdir"}, \
                ast.dump(node.func)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id != "open", "el arnés no abre ningún archivo para escribir"


def test_this_layer_adds_no_root_application_module():
    """Los dos archivos de esta capa empiezan por `test_` y por tanto no entran en el censo sellado de 370."""
    modules = sorted(path.name for path in ROOT.glob("*.py") if not path.name.startswith("test_"))
    assert len(modules) == 370, len(modules)
    for name in ("test_gi_domain_sequence_analysis.py", "test_gi_domain_sequence.py"):
        assert (ROOT / name).exists()
        assert name.startswith("test_")


def test_the_faculty_package_is_not_reviewed_and_is_not_wired_to_a_screen():
    package = seq.faculty_package()
    assert package["no_faculty_member_has_reviewed_any_of_these"] is True
    assert package["it_is_not_wired_to_any_screen"] is True
    assert package["distinct_trajectories"] >= 8, package["distinct_trajectories"]
    assert not package["open_decisions_it_does_not_cover"], package["open_decisions_it_does_not_cover"]


def test_every_transitional_layer_has_a_destination_and_a_retirement_criterion():
    layers = seq.transitional_layers()
    for name, row in layers["per_layer"].items():
        assert row["retirement_criterion"], name
        assert row["destination"], name
    # Una sola capa tenía su criterio escrito en el repositorio antes de esta medición.
    assert layers["criteria_already_written_in_the_repository"] == ("perfusion_view",), \
        layers["criteria_already_written_in_the_repository"]


def test_the_analysis_declares_no_problems():
    found = seq.problems()
    assert not found, found


@pytest.mark.parametrize("name", seq.THE_NINE)
def test_every_domain_names_a_concrete_blocker_with_its_class(name):
    blocker = seq.itinerary()["per_domain"][name]["the_blocker"]
    assert blocker["step"] in seq.THE_EIGHT_STEPS, blocker
    assert blocker["class"] in (seq.CERTIFICATION, seq.FACULTY, seq.ARCHITECTURE, seq.CODE), blocker
    assert blocker["evidence"], blocker
    # «Concreto» quiere decir comprobable: la evidencia nombra un módulo, una bandera, una excepción o una cifra.
    assert any(mark in blocker["evidence"] for mark in ("`", "=", "COMMON_", "MRS_", "0", "1", "2", "3",
                                                        "4", "5", "6", "7", "8", "9")), blocker
