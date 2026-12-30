"""El laboratorio del candidato (punto 5 del mandato del 2026-12-29), probado por sus once condiciones.

CÓMO SE LEE. Cada bloque es una de las once condiciones del encargo, y los controles negativos van **de uno en
uno**, cada uno con su control positivo al lado: una configuración que falla por una sola razón, y la misma
configuración entera que pasa. Sin el positivo, un negativo que pasa no prueba nada.

LO QUE ESTAS PRUEBAS **NO** DICEN. No validan clínicamente ninguna cifra, no aprueban ningún parámetro y no son una
certificación técnica: el candidato que corre es `PHASE2_AMENDMENT_7`, cuyo propio registro dice `CANDIDATE`, y eso
es lo que la cabecera de la página enseña. **Ninguna persona docente ha revisado ninguna trayectoria.**
"""
from __future__ import annotations

import ast
import json
import os
from contextlib import contextmanager
from pathlib import Path

import pytest

import candidate_lab
from candidate_lab import bedside, evidence, identity as identity_module

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "candidate_lab"
CASE = "gi_bleed_57m"


# == utilidades ====================================================================================================

def _complete(store: str) -> dict:
    """La configuración COMPLETA del laboratorio: el control positivo de todos los negativos de abajo."""
    return {candidate_lab.FLAG: candidate_lab.MODE_ON,
            candidate_lab.SHADOW_FLAG: candidate_lab.SHADOW_MODE,
            candidate_lab.OFFLINE_CASES_FLAG: "1",
            candidate_lab.STORE_FLAG: str(store)}


@contextmanager
def _process(environ: dict):
    """La configuración en el entorno del PROCESO sólo mientras dura el bloque: nunca se filtra a lo que siga."""
    names = (set(environ) | {candidate_lab.FLAG, candidate_lab.SHADOW_FLAG, candidate_lab.OFFLINE_CASES_FLAG,
                             candidate_lab.STORE_FLAG, candidate_lab.SHADOW_FAMILIES_FLAG,
                             candidate_lab.CERTIFICATION_PREVIEW_FLAG}
             | set(candidate_lab.AUTHORITY_FLAGS) | set(candidate_lab.OTHER_ENVIRONMENTS)
             | set(candidate_lab.PILOT_FLAGS))
    saved = {name: os.environ.get(name) for name in names}
    try:
        for name in names:
            os.environ.pop(name, None)
        os.environ.update({key: str(value) for key, value in environ.items()})
        yield
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def _imports(path: Path) -> set:
    names: set = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add((node.module or "").split(".")[0])
    return names


def _reachable(roots, without=()):
    """El mismo recorrido del grafo que `test_shadow_core_isolation.py`, para medir lo mismo que esa guarda."""
    modules = {path.stem: [path] for path in ROOT.glob("*.py")}
    modules.update({path.name: list(path.rglob("*.py")) for path in ROOT.iterdir()
                    if path.is_dir() and (path / "__init__.py").exists()})
    seen, pending = set(), list(roots)
    while pending:
        name = pending.pop()
        if name in seen or name not in modules or name in set(without):
            continue
        seen.add(name)
        for path in modules[name]:
            pending.extend(_imports(path) & set(modules))
    return seen


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    return str(tmp_path_factory.mktemp("candidate_lab_store"))


@pytest.fixture(scope="module")
def played(store):
    """UN encuentro del laboratorio, jugado una vez y reutilizado: abrirlo cuesta minutos de núcleo de verdad."""
    from candidate_lab import session as session_module
    with _process(_complete(store)):
        lab = session_module.LabSession(CASE)
        turns = [lab.order(text) for text in (
            "Reassess in 10 minutes.",
            "Give 1 L of normal saline over 20 minutes.",
            "Transfuse 2 units of packed red cells.",
            "Start norepinephrine at 8 mcg/min.",
            "Reassess in 20 minutes.")]
        yield lab, turns


# == a · la compuerta: apagada por omisión y falla cerrado =========================================================

def test_a1_with_the_flag_absent_nothing_is_requested_and_nothing_is_decided():
    with _process({}):
        decision = candidate_lab.decide()
    assert decision["requested"] is False and decision["enabled"] is False
    assert decision["access"] == "NOT_REQUESTED" and decision["conditions"] == {}


def test_a2_the_complete_configuration_is_the_positive_control(store):
    with _process(_complete(store)):
        decision = candidate_lab.decide(accounts=True, role="faculty")
    assert decision["enabled"] is True, decision["problems"]
    assert decision["problems"] == [] and decision["access"] == "GRANTED"
    assert sorted(decision["conditions"]) == sorted(candidate_lab.CONDITIONS)


@pytest.mark.parametrize("condition,change", [
    ("process_flag", {candidate_lab.FLAG: "ON"}),                       # mal escrita: una bandera no es un sí
    ("shadow", {candidate_lab.SHADOW_FLAG: "off"}),
    ("shadow_family", {candidate_lab.SHADOW_FAMILIES_FLAG: "opioid"}),
    ("offline_cases", {candidate_lab.OFFLINE_CASES_FLAG: "0"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY": "limited_common_authority"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY_SNAPSHOT": "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY_TONE_SNAPSHOT": "COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY_ENVIRONMENT": "development"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY_STORE": "/tmp"}),
    ("no_other_environment", {"MRS_FACULTY_DEVELOPMENT_REVIEW": "faculty_development_review"}),
    ("no_other_environment", {"MRS_PHASE3_GI_PILOT": "on"}),
    ("no_other_environment", {"MRS_CURRICULUM_CANDIDATE_REVIEW": "on"}),
    ("no_pilot", {"MRS_PILOT": "on"}),
    ("no_pilot", {"MRS_PILOT_RESIDENTS": "on"}),
    ("not_certification_preview", {candidate_lab.CERTIFICATION_PREVIEW_FLAG: "on"}),
])
def test_a3_each_condition_fails_closed_one_at_a_time(store, condition, change):
    """Un negativo a la vez, sobre el control positivo entero: sólo esa condición cae, y el modo se niega."""
    with _process({**_complete(store), **change}):
        decision = candidate_lab.decide(accounts=True, role="faculty")
    assert decision["requested"] is True and decision["enabled"] is False
    assert decision["conditions"][condition] is False, decision["conditions"]
    failed = [name for name, held in decision["conditions"].items() if not held]
    assert failed == [condition], failed


@pytest.mark.parametrize("store_value,why", [
    ("", "store"), ("relative/path", "store"), ("/does/not/exist/at/all", "store"),
    (str(ROOT), "store"), (str(ROOT / "docs"), "store"),
])
def test_a4_the_evidence_store_is_absolute_existing_writable_and_outside_the_repository(store_value, why):
    with _process({**_complete("/tmp"), candidate_lab.STORE_FLAG: store_value}):
        decision = candidate_lab.decide(accounts=True, role="faculty")
    assert decision["conditions"][why] is False
    assert decision["enabled"] is False and decision["store_path"] is None


def test_a5_the_account_conditions_are_the_page_s_and_fail_closed(store):
    with _process(_complete(store)):
        shared = candidate_lab.decide(accounts=False, role="faculty")
        resident = candidate_lab.decide(accounts=True, role="resident")
        secret = candidate_lab.decide(accounts=True, role="faculty", in_secrets=True)
        cloud = candidate_lab.decide(accounts=True, role="faculty", on_cloud=True)
    assert shared["conditions"]["accounts"] is False and shared["enabled"] is False
    assert resident["conditions"]["faculty_role"] is False and resident["enabled"] is False
    assert secret["conditions"]["not_in_secrets"] is False and secret["enabled"] is False
    assert cloud["conditions"]["not_streamlit_cloud"] is False and cloud["enabled"] is False


def test_a6_a_session_rereads_the_process_conditions_on_every_turn(store, played):
    """Condición 8: una bandera que cambia después de que la página decidió no deja el encuentro a medias."""
    from candidate_lab import session as session_module
    lab, _turns = played
    with _process({**_complete(store), candidate_lab.SHADOW_FLAG: "off"}):
        with pytest.raises(candidate_lab.LabRefused) as refusal:
            lab.order("Reassess in 5 minutes.")
    assert "CANDIDATE_LAB_CONFIGURATION_INCOMPLETE" in str(refusal.value)
    assert candidate_lab.SHADOW_FLAG in str(refusal.value)
    # ...y la condición de la cuenta NO se reevalúa aquí: la decide la página.
    assert "accounts" not in session_module.PROCESS_CONDITIONS
    assert "faculty_role" not in session_module.PROCESS_CONDITIONS


def test_a7_a_case_that_is_not_the_lab_s_is_refused(store):
    from candidate_lab import session as session_module
    with _process(_complete(store)):
        with pytest.raises(candidate_lab.LabRefused):
            session_module.LabSession("acs_70f_left_main")


# == b · condiciones 8 a 11: aislamiento, y ninguna autoridad por estar disponible =================================

def test_b1_the_package_does_not_import_the_core_nor_either_declared_crossing():
    for path in sorted(PACKAGE.rglob("*.py")):
        imported = _imports(path)
        assert "clinical_core" not in imported, path.name
        assert "runtime_shadow" not in imported, path.name
        assert "runtime_authority" not in imported, path.name


def test_b2_cutting_the_two_declared_crossings_still_leaves_the_core_out_of_reach():
    """Con el laboratorio cableado a `app.py` y todo: la guarda de la Fase 2 sigue valiendo exactamente igual."""
    roots = ("app", "family_engine", "family_parser", "submission_guard", "order_pipeline")
    assert "candidate_lab" in _reachable(roots), "the lab is not wired: this measurement would be vacuous"
    assert "clinical_core" not in _reachable(roots, without={"runtime_shadow", "runtime_authority"})
    assert "clinical_core" in _reachable(roots, without={"runtime_shadow"})


def test_b3_the_declared_bridge_keeps_its_two_importers():
    import runtime_shadow
    layer = {Path(name).stem for name in runtime_shadow.LAYER_SOURCES}
    users = sorted(path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*.py")
                   if path.relative_to(ROOT).parts[0] not in {".venv", ".claude", "phase5_families",
                                                              "phase6_mechanisms"}
                   and not path.name.startswith("test_") and path.stem not in layer
                   and "runtime_shadow" in _imports(path))
    assert users == ["app.py", "pilot_acceptance.py"], users


def test_b4_the_root_module_census_did_not_move():
    assert len([path for path in ROOT.glob("*.py") if not path.name.startswith("test_")]) == 370


def test_b5_the_production_gates_are_untouched(played):
    """Condición 10: no se habilita ni se elude ninguna compuerta de la autoridad real."""
    import perfusion_view
    import physiology_view
    import runtime_shadow
    lab, _turns = played
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert physiology_view.COMMON_VIEW_READERS == frozenset()
    assert perfusion_view.COMMON_VIEW_READERS == frozenset()
    assert physiology_view.UNROUTED_DOMAIN_READERS_REMAIN is True
    identity = lab.identity()
    assert identity["common_core_runtime_authority"] is False
    assert identity["runtime_authority"] == "legacy"
    assert identity_module.identity_problems(identity) == []


def test_b6_with_the_lab_named_the_real_authority_still_opens_nothing(store):
    import runtime_authority
    with _process(_complete(store)):
        assert runtime_authority.site_for({}, {}) is None
        assert runtime_authority.unreachable_because()


def test_b7_the_entry_point_in_the_app_is_one_guarded_block_and_nothing_else():
    """Condición: con la bandera apagada no se importa nada y el texto visible no puede cambiar, por estructura."""
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    guarded = [node for node in ast.walk(tree) if isinstance(node, ast.If)
               and candidate_lab.FLAG in ast.dump(node.test)]
    assert len(guarded) == 1, "the lab must be reached from exactly one guarded block"
    block = guarded[0]
    assert block.orelse == [], "the guarded block has no else branch"
    inside = ast.dump(block)
    assert "candidate_lab" in inside
    # ...y ninguna otra parte de `app.py` nombra el paquete: con la bandera ausente no hay camino hasta él.
    mentions = [node for node in ast.walk(tree)
                if isinstance(node, (ast.Import, ast.ImportFrom)) and "candidate_lab" in ast.dump(node)]
    assert len(mentions) == 1 and mentions[0] in list(ast.walk(block))


# == c · condición 3: el candidato y sus parámetros, inequívocos ===================================================

def test_c1_the_candidate_says_which_core_ran_and_whether_it_is_certified(played):
    lab, _turns = played
    identity = lab.identity()
    assert identity["core_version"] == "PHASE2_AMENDMENT_7"
    assert identity["core_digest"] and len(str(identity["core_digest"])) == 64
    # El estado se LEE del registro del propio miembro del linaje, no se declara aquí.
    record = json.loads((ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_7.json").read_text(encoding="utf-8"))
    assert identity["core_certification_status"] == record["certification"]["status"]
    assert identity["core_certification_status"] != "CERTIFIED", "today the live core is a CANDIDATE and says so"
    assert identity["lineage"]["record"] == "docs/revision/PHASE2_AMENDMENT_7.json"
    assert identity["lineage"]["not_claimed"], "the record's own 'not claimed' list travels with the identity"


def test_c2_the_parameters_travel_whole_with_their_provenance(played):
    lab, _turns = played
    identity = lab.identity()
    assert identity["parameter_snapshot_id"] == "gi_committed_default"
    assert identity["parameter_point"] == "committed_default"
    assert identity["profile_type"] == "CoreProfile" and identity["profile_field_count"] == 78
    assert identity["profile"]["preload_curve_scale_ml"] is not None
    assert any("DEFAULT_PROFILE" in line for line in identity["parameter_provenance"])
    assert identity["arrival_anchors"]["case_id"] == CASE
    # Y lo que esta capa NO lee se dice donde se ve, en vez de insinuar que los parámetros están aprobados.
    assert any("calibration.REGISTRY" in line for line in identity["not_read_here"])


def test_c3_an_identity_without_a_named_candidate_is_refused():
    assert identity_module.identity_problems({}) , "an empty identity cannot label a trajectory"
    assert identity_module.identity_problems(None)
    broken = {"core_version": "NOT_IN_THE_LINEAGE", "core_digest": "x", "phase3_layer_digest": "y",
              "parameter_snapshot_id": "z", "common_core_runtime_authority": False,
              "runtime_authority": "legacy", "profile_field_count": 1}
    assert any("not a member of the declared lineage" in item for item in identity_module.identity_problems(broken))


def test_c4_a_lineage_record_that_is_not_there_is_said_and_never_assumed_certified():
    answer = identity_module.lineage_record("PHASE2_AMENDMENT_NOT_A_REAL_ONE")
    assert answer["status"] == "NO_RECORD_IN_THE_REPOSITORY" and answer["record"] is None


# == d · condición 4: la procedencia de los observables ============================================================

def test_d1_the_seventeen_fields_are_the_published_count_and_nine_come_from_the_core():
    """P11-01: la hemoglobina entró. El denominador NO se movió: sigue siendo lo que el residente ve."""
    coverage = bedside.coverage()
    assert coverage["fields"] == 17 and coverage["sustained"] == 9 and coverage["fraction"] == "9 / 17"
    assert sorted(bedside.SUSTAINED) == sorted(
        ["sbp", "dbp", "map", "hr", "spo2", "respiratory_rate", "crt", "lactate_mmol_l", "hemoglobin_g_dl"])
    assert coverage["by_class"]["CORE_PRODUCES_ANOTHER_QUANTITY"] == ["mental_status"]
    # Las cuatro etiquetas que ningún motor común deriva siguen donde estaban: esta etapa no las tocó.
    assert sorted(coverage["by_class"]["NOT_PRODUCED_BY_THE_CORE"]) == sorted(
        ["respiratory_support", "work_of_breathing", "extremities", "peripheral_perfusion"])
    # P11-02: las tres del gas dejan de estar en «no producido» y pasan a la clase que dice la verdad: el núcleo
    # tiene la física entera y se NIEGA para este perfil. Es más información, no menos.
    assert sorted(coverage["by_class"]["CORE_REFUSES_FOR_THIS_PROFILE"]) == ["bicarbonate_mmol_l", "pco2_mm_hg", "ph"]
    assert coverage["refused_for_this_profile"]
    # La hemoglobina es el único campo del panel que sale de un CANAL DE ESTADO y no de un observable derivado.
    assert coverage["from_a_state_channel"] == ["hemoglobin_g_dl"]
    # El techo de la TRANSFERENCIA sigue en ocho y sigue sin ser éste: lleva las dos etiquetas del relleno, la
    # perfusión del examen y la palabra de la consciencia, que necesitan un sitio de escritura; el laboratorio
    # lleva el lactato, la FR y ahora la hemoglobina, que no tienen ninguno.
    ceiling = {"sbp", "dbp", "map", "hr", "crt", "extremities", "peripheral_perfusion", "mental_status"}
    assert len(ceiling) == 8 and set(bedside.SUSTAINED) != ceiling and coverage["not_the_same_count"]


def test_d2_every_value_the_panel_shows_is_the_core_s_own_number(played):
    """La prueba de que esta capa no es un segundo motor: el panel es el número del núcleo, redondeado y nada más."""
    lab, _turns = played
    channels = lab.state_channels()
    assert channels, "the declared layer published no state channels: the haemoglobin cell cannot be judged"
    for minute in lab.core_minutes[-5:]:
        derived = dict(minute.derived)
        panel = bedside.panel(derived, channels=channels.get(int(minute.minute)))
        assert bedside.presentation_problems(panel["cells"]) == []
        for cell in panel["cells"]:
            field = bedside.BY_KEY[cell["key"]]
            if cell["provenance"] != bedside.FROM_THE_CORE:
                continue
            if field.core.startswith(bedside.STATE_PREFIX):
                # Un canal de estado: el número es el del núcleo leído del canal, no un segundo cálculo.
                expected = channels[int(minute.minute)][field.core[len(bedside.STATE_PREFIX):]]
            else:
                expected = derived[field.core]
            assert cell["raw"] == expected
            digits = bedside.ROUNDING[cell["key"]]
            assert cell["value"] == (int(round(expected)) if digits == 0 else round(float(expected), digits))


def test_d3_a_field_the_core_does_not_produce_is_never_filled_in_with_the_legacy_value(played):
    lab, _turns = played
    panel = lab.panel()
    legacy = dict(lab.enc.state.get("observable") or {})
    for cell in panel["cells"]:
        if cell["provenance"] == bedside.NOT_PRODUCED:
            assert cell["value"] is None and cell["raw"] is None, cell["key"]
            assert cell["key"] in legacy or cell["key"] in ("hemoglobin_g_dl", "lactate_mmol_l", "ph",
                                                            "pco2_mm_hg", "bicarbonate_mmol_l")
    # ...y el panel no es el estado heredado: al menos un campo sostenido difiere del número de la sala.
    core = {cell["key"]: cell["value"] for cell in panel["cells"]
            if cell["provenance"] == bedside.FROM_THE_CORE}
    assert any(key in legacy and legacy[key] != value for key, value in core.items()), (core, legacy)


def test_d4_the_provenance_travels_inside_the_value_by_the_published_carriers(played):
    import perfusion_view
    import physiology_view
    lab, _turns = played
    assert physiology_view.COMMON_CORE_SHADOW == perfusion_view.COMMON_CORE_SHADOW
    for cell in lab.panel()["cells"]:
        if cell["provenance"] != bedside.FROM_THE_CORE:
            continue
        value = cell["value"]
        reader = physiology_view.engine_of(value) or perfusion_view.engine_of(value)
        assert reader == physiology_view.COMMON_CORE_SHADOW, cell["key"]
        assert getattr(value, "reader", None) == "candidate_lab::bedside"
        # El portador no cambia el número: vale lo mismo y se imprime igual.
        assert value == cell["raw"] or abs(float(value) - float(cell["raw"])) <= 0.5


def test_d5_a_cell_that_claims_the_core_without_carrying_it_is_refused():
    panel = bedside.panel({"minute": 1, "sbp": 90, "dbp": 60, "map": 70, "monitor_rate_bpm": 100,
                           "spo2": 97, "respiratory_rate": 20, "crt_s": 3.0, "lactate": 4.0,
                           "consciousness_level": 0})
    assert bedside.presentation_problems(panel["cells"]) == []
    broken = [dict(cell) for cell in panel["cells"]]
    broken[0]["value"] = 90                                   # un int pelado: no lleva su motor dentro
    assert any("without the core inside it" in item for item in bedside.presentation_problems(broken))
    filled = [dict(cell) for cell in panel["cells"]]
    for cell in filled:
        if cell["key"] == "extremities":
            cell["value"] = "cool"                            # rellenado con la etiqueta heredada
    assert any("produces nothing for this field" in item for item in bedside.presentation_problems(filled))
    # P11-02: y la clase nueva tiene su propio control. Una celda que el núcleo NIEGA para este perfil tampoco
    # puede llevar un número: rellenarla con el gas que el caso declara sería presentar como física lo que
    # `GI-D3` deja abierto.
    gas = [dict(cell) for cell in panel["cells"]]
    for cell in gas:
        if cell["key"] == "ph":
            cell["value"] = 7.33                              # el pH inmóvil del motor heredado
    assert any("REFUSES this quantity for this profile" in item for item in bedside.presentation_problems(gas))
    # P11-01: una celda de canal que sale vacía tiene que DECIR que la lectura falta, no dejar el hueco.
    silent = [dict(cell) for cell in panel["cells"]]
    for cell in silent:
        if cell["key"] == "hemoglobin_g_dl":
            cell["unavailable_because"] = None
    assert any("did not travel and the cell does not say so" in item
               for item in bedside.presentation_problems(silent))
    # Y sin canales, la celda de la hemoglobina sale vacía y lo dice: el panel de arriba se construyó así.
    empty = next(cell for cell in panel["cells"] if cell["key"] == "hemoglobin_g_dl")
    assert empty["value"] is None and empty["from_a_state_channel"] and empty["unavailable_because"]


# == e · condición 5: el reloj fisiológico =========================================================================

def test_e1_the_core_and_the_encounter_share_one_clock(played):
    lab, turns = played
    assert lab.clock_problems() == []
    assert lab.core_minute == lab.minute
    minutes = [int(item.minute) for item in lab.core_minutes]
    assert minutes == list(range(1, lab.minute + 1)), (minutes[:3], minutes[-3:])
    for turn in turns:
        assert turn["core_minute"] == turn["response_time_min"]
        assert turn["clock_problems"] == []


def test_e2_a_clock_that_does_not_match_is_reported(played, monkeypatch):
    lab, _turns = played
    monkeypatch.setitem(lab.enc.state, "sim_time", lab.minute + 7)
    problems = lab.clock_problems()
    assert any("and the encounter at minute" in item for item in problems), problems


# == f · condición 6: intervenciones, y lo que el núcleo no representa =============================================

def test_f1_the_patient_moves_because_of_the_management_and_three_of_the_nine_do_not(played):
    """Y tres de lo que el núcleo sostiene **no se mueve**, que es el hallazgo y no se esconde.

    Medido al decimal que el residente leería, con este manejo (cristaloide, glóbulos y reevaluación) y en los dos
    casos: la presión, el relleno y, desde P11-01, la **hemoglobina** se mueven; la frecuencia cardíaca apenas, y la
    saturación, la frecuencia respiratoria y el lactato no cambian el número en ningún minuto. Es la medición de
    `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §5, reproducida aquí de forma interactiva en vez de sólo medida.
    """
    lab, turns = played
    channels = lab.state_channels()
    panels = [bedside.panel(dict(item.derived), channels=channels.get(int(item.minute)))
              for item in lab.core_minutes]
    distinct = {}
    for key in bedside.SUSTAINED:
        index = bedside.FIELD_KEYS.index(key)
        distinct[key] = len({panel["cells"][index]["value"] for panel in panels})
    moved = sorted(key for key, count in distinct.items() if count > 5)
    barely = sorted(key for key, count in distinct.items() if count <= 2)
    assert moved == sorted(["sbp", "dbp", "map", "crt", "hemoglobin_g_dl"]), distinct
    assert barely == sorted(["hr", "spo2", "respiratory_rate", "lactate_mmol_l"]), distinct
    assert len(moved) + len(barely) == len(bedside.SUSTAINED) == 9
    assert distinct["spo2"] == 1 and distinct["respiratory_rate"] == 1 and distinct["lactate_mmol_l"] == 1, distinct
    # EL CONTROL NEGATIVO DE LA HEMOGLOBINA, que es lo que separa «se mueve» de «aparece». Sin los canales la
    # misma corrida da UN solo valor, y es `None`: lo que la hace moverse es la lectura, no un número nuevo.
    without = [bedside.panel(dict(item.derived), channels=None) for item in lab.core_minutes]
    index = bedside.FIELD_KEYS.index("hemoglobin_g_dl")
    assert {panel["cells"][index]["value"] for panel in without} == {None}


def test_f2_an_order_the_core_does_not_represent_is_published_as_a_gap(played):
    lab, turns = played
    gaps = lab.unrepresented_orders()
    assert any(str(gap.get("kind")) == "norepinephrine" for gap in gaps), gaps
    assert any("no core intervention for this order type yet" in str(gap.get("why")) for gap in gaps)
    named = [turn for turn in turns if turn["unrepresented_by_the_core"]]
    assert named and all(turn["executed"] for turn in named), "the engine ran it and the core did not: both are said"


def test_f3_the_frozen_reader_s_safety_barrier_still_bites(store):
    """Un objetivo no es una tasa: la orden se retiene y **no** corre como 65 mcg/min, también en el laboratorio."""
    from candidate_lab import session as session_module
    with _process(_complete(store)):
        lab = session_module.LabSession(CASE)
        turn = lab.order("Titrate norepinephrine to MAP 65.")
    fates = {str(order.get("fate")) for order in turn["orders"]}
    assert "EXECUTED" not in fates, turn["orders"]
    assert any("HELD" in fate or "UNRECOGNIZED" in fate for fate in fates), fates


def test_f4_the_shadow_findings_are_shown_and_never_hidden(played):
    lab, _turns = played
    failures = lab.mapping_failures()
    assert any(str(item.get("exception")) == "CoreLineageNotCertified" for item in failures), failures
    # ...y una falla de linaje NO detiene el laboratorio: que el candidato sea CANDIDATE es su razón de ser.
    assert lab.clock_problems() == []


# == g · condición 6 y 7: la revisión posterior y la evidencia =====================================================

def test_g1_the_published_invariants_run_and_the_one_whose_premise_fails_is_declared(played):
    lab, _turns = played
    import development_trajectory as dt
    published = lab.coherence()
    inlab = lab.coherence_in_the_lab(published=published)
    assert [item["name"] for item in published["checks"]] == list(dt.CHECK_NAMES)
    assert inlab["as_published"]["violations"] == published["violations"]
    moved = inlab["premise_does_not_hold"]
    assert all(item["check"] == "one_source_for_each_variable" for item in moved)
    assert all(item["kind"] == "PREMISE_DOES_NOT_HOLD_IN_THE_LAB" for item in moved)
    assert all("why_reclassified" in item for item in moved)
    assert inlab["violations"] == published["violations"] - len(moved)
    assert "AUTHORITY OWNS" in inlab["premise_reason"]
    assert "one_source_for_each_variable" not in inlab["invariants_whose_premise_holds"]


def test_g2_the_trajectory_says_which_invariants_could_not_run(played):
    lab, _turns = played
    trajectory = lab.trajectory()
    assert trajectory["case_id"] == CASE and trajectory["horizon_min"] == lab.minute
    assert len(trajectory["minutes"]) == lab.minute
    # P11-01: los canales de estado **sí** viajan ahora, porque la capa declarada los publica y el laboratorio los
    # pide por atributo. `TD-710` cerrada.
    assert all(row.get("state") for row in trajectory["minutes"]), "the state channels did not travel"
    assert all(row["state"].get("hb") is not None for row in trajectory["minutes"])
    assert all(row["state"].get("blood") and row["state"].get("aux") for row in trajectory["minutes"])
    # Y el control negativo del camino: con `replay=None` —lo que el laboratorio hacía en la Fase 10— la MISMA
    # corrida vuelve a quedarse sin canales. Lo que los trae es la primitiva, no un cálculo nuevo de esta capa.
    import development_trajectory as dt
    without = dt.trajectory(case_id=lab.case_id, path_id="control", shadow=lab.enc.shadow, overlay_rows=None,
                            entries=list(lab.enc.entries), replay=None)
    assert all(not row.get("state") for row in without["minutes"])


def test_g3_the_dossier_carries_what_reproduces_the_run(played):
    lab, _turns = played
    from candidate_lab import session as session_module
    dossier = lab.dossier()
    assert dossier["record_type"] == "CANDIDATE_PHYSIOLOGY_LAB_TRAJECTORY"
    assert dossier["replay_digest"] and dossier["replay_input"]
    assert dossier["candidate"]["core_digest"] == lab.identity()["core_digest"]
    assert len(dossier["minutes"]) == lab.minute
    assert dossier["turns"] and dossier["unrepresented_by_the_core"]
    assert session_module.panel_problems(dossier) == []
    assert "not a clinical validation" in dossier["what_this_is_not"]
    assert "not reviewed by any faculty member" in dossier["what_this_is_not"]


def test_g4_the_evidence_is_written_once_atomically_and_create_only(played, store):
    lab, _turns = played
    dossier = lab.dossier()
    first = evidence.write(dossier, store=store)
    assert first["written"] is True and first["already_there"] is False and first["judgeable"] is True
    again = evidence.write(dossier, store=store)
    assert again["written"] is False and again["already_there"] is True and again["same_content"] is True
    assert again["path"] == first["path"]
    stored = evidence.read(first["path"])
    assert stored["content_digest"] == evidence.digest_of(dossier)
    assert stored["judgeable"] is True and stored["evidence_problems"] == []
    # Una lectura nunca escribe.
    before = sorted(Path(first["path"]).parent.iterdir())
    evidence.read(first["path"])
    assert sorted(Path(first["path"]).parent.iterdir()) == before


def test_g5_a_different_trajectory_under_the_same_name_is_refused(played, store):
    lab, _turns = played
    dossier = lab.dossier()
    written = evidence.write(dossier, store=store)
    path = Path(written["path"])
    path.write_text(json.dumps({"something": "else"}) + "\n", encoding="utf-8")
    with pytest.raises(evidence.EvidenceRefused):
        evidence.write(dossier, store=store)


def test_g6_a_store_that_does_not_serve_is_refused(played):
    lab, _turns = played
    dossier = lab.dossier()
    for bad in ("", "relative", "/does/not/exist/at/all"):
        with pytest.raises(evidence.EvidenceRefused):
            evidence.write(dossier, store=bad)
    assert evidence.stored("relative") == [] and evidence.stored("") == []


def test_g7_an_unjudgeable_trajectory_is_stored_and_marked(store, played):
    """Una evidencia que no cierra se puede ABRIR: el fallo es evidencia, y queda marcado como no juzgable."""
    lab, _turns = played
    dossier = dict(lab.dossier())
    dossier["replay_digest"] = None
    dossier["path_id"] = "broken_for_the_test"
    result = evidence.write(dossier, store=store)
    assert result["written"] is True and result["judgeable"] is False
    assert any("replay digest" in item for item in result["evidence_problems"])
    assert evidence.read(result["path"])["judgeable"] is False


# == h · los dos pacientes, que son el primer entregable del hito ==================================================

@pytest.mark.parametrize("case_id", candidate_lab.CASES)
def test_h1_both_gi_patients_run_on_the_common_physiology_in_this_environment(store, case_id):
    from candidate_lab import session as session_module
    with _process(_complete(store)):
        lab = session_module.LabSession(case_id)
        for text in ("Give 1 L of normal saline over 20 minutes.",
                     "Transfuse 2 units of packed red cells.",
                     "Reassess in 30 minutes."):
            lab.order(text)
        assert lab.minute >= 60 and lab.clock_problems() == []
        panel = lab.panel()
        assert bedside.presentation_problems(panel["cells"]) == []
        assert panel["fraction"] == "9 / 17" and panel["state_channels_travelled"] is True
        # P11-01: la hemoglobina del CANAL, y se mueve en los dos pacientes con este manejo.
        haemoglobin = {lab.panel(int(item.minute))["cells"][bedside.FIELD_KEYS.index("hemoglobin_g_dl")]["value"]
                       for item in lab.core_minutes}
        assert len(haemoglobin) > 5 and None not in haemoglobin, sorted(haemoglobin)
        inlab = lab.coherence_in_the_lab()
        assert inlab["violations"] == 0, inlab["findings"]
        dossier = lab.dossier()
        assert session_module.panel_problems(dossier) == []
        assert dossier["candidate"]["arrival_anchors"]["case_id"] == case_id
        written = evidence.write(dossier, store=store)
        assert written["judgeable"] is True


# == i · lo que el laboratorio NO puede proteger, medido con controles positivos ===================================
#: Qué le hace falta a cada invariante de la capa publicada para poder hablar, y la ROTURA con la que se comprueba
#: que sabe hablar. La medición de abajo corre cada una **sobre la trayectoria real del laboratorio** y sobre esa
#: misma trayectoria con la rotura inyectada.
#:
#: EL DISCRIMINADOR, Y POR QUÉ HUBO QUE AFINARLO EN P11-01. Hasta la Fase 10 la trayectoria del laboratorio no
#: llevaba **ningún** canal de estado, así que «callar sobre la trayectoria y hablar sobre la rotura» bastaba: la
#: rotura traía la rotura **y los datos**. Con los canales viajando esa regla dejaría de distinguir un invariante
#: sin datos de uno **satisfecho**, que también calla y también habla ante una rotura. De modo que la pregunta que
#: se mide ahora es la correcta: **¿tuvo el control positivo que AÑADIR un dato que la trayectoria real no llevaba?**
#: Si tuvo que añadirlo, el invariante no tenía con qué hablar; si sólo tuvo que cambiar números que ya estaban, el
#: invariante sí protege y lo que pasa es que no hay nada roto. Se mide comparando las claves de datos de las dos
#: trayectorias, no leyendo el código.
def _with_state(trajectory: dict, **patch) -> dict:
    """La misma trayectoria con un canal de estado FABRICADO, para el control positivo. Nunca es una medición."""
    rows = [dict(row) for row in trajectory["minutes"]]
    for index, row in enumerate(rows):
        state = dict(row.get("state") or {})
        for key, maker in patch.items():
            state[key] = maker(index)
        row["state"] = state
    return {**trajectory, "minutes": rows}


def _data_the_control_had_to_add(real: dict, control: dict) -> set:
    """Qué datos tuvo que AÑADIR el control positivo que la trayectoria real no llevaba. Medido, no leído."""
    added = set()
    for left, right in zip(real["minutes"], control["minutes"]):
        for key in ("state", "overlay"):
            if not left.get(key) and right.get(key):
                added.add(key)
    return added


def test_i1_one_of_the_eleven_invariants_protects_nothing_in_the_lab_and_it_is_named(played):
    """P11-01: los canales de estado **sí** viajan; la superposición de la Enmienda 2 sigue sin viajar.

    `TD-710` cerrada en su mitad medible: cinco de los seis invariantes que no protegían nada ya corren con los
    datos del propio núcleo. El sexto no necesita un canal sino un **registro de autoridad**, y la compuerta del
    laboratorio prohíbe que ninguna bandera de autoridad esté nombrada en su proceso: es su razón de ser, no un
    hueco que se pueda tapar aquí.
    """
    import development_trajectory as dt
    lab, _turns = played
    real = lab.trajectory()
    assert all(row.get("state") for row in real["minutes"]), "the state channels did not travel"
    assert all(not row.get("overlay") for row in real["minutes"]), "the lab carries no Amendment-2 overlay"

    broken = {
        # el libro de sangre: una pérdida que se deshace, y cristaloide antes de cualquier orden de fluido
        "no_effect_before_its_cause": _with_state(real, blood=lambda i: {"crystalloid_in_ml": 500.0,
                                                                        "transfused_red_cells": 1.0,
                                                                        "shed_ml": 10.0, "transfused_ml": 0.0}),
        "loss_is_not_undone": _with_state(real, blood=lambda i: {"shed_ml": 100.0 - i, "crystalloid_in_ml": 0.0,
                                                                "transfused_ml": 0.0}),
        # la deuda que crece con la entrega por encima de la demanda
        "debt_follows_delivery": _with_state(real, D=lambda i: float(i), aux=lambda i: {"oxygen_demand": 0.0}),
        # una hemoglobina que sube sin glóbulos y sin que el volumen caiga
        "haemoglobin_follows_red_cells_and_volume": _with_state(real, V=lambda i: 5000.0,
                                                                blood=lambda i: {"transfused_red_cells": 0.0,
                                                                                 "shed_ml": 0.0,
                                                                                 "crystalloid_in_ml": 0.0,
                                                                                 "transfused_ml": 0.0}),
        # una fuente controlada que vuelve a estar sin controlar
        "source_control_is_recorded": _with_state(
            real, disease=lambda i: {"gi": {"controlled_at": 1 if i < 3 else None}}),
    }
    # P11-01: la hemoglobina del control positivo ya NO hay que fabricarla en los observables: la trayectoria real
    # la lleva, leída del canal. Se comprueba, para que el control no se apoye en un dato inventado.
    assert all(row["observables"].get("hb") is not None for row in real["minutes"])
    rows = [dict(row) for row in broken["haemoglobin_follows_red_cells_and_volume"]["minutes"]]
    for index, row in enumerate(rows):
        row["observables"] = {**dict(row.get("observables") or {}), "hb": 6.0 + index * 0.1}
    broken["haemoglobin_follows_red_cells_and_volume"]["minutes"] = rows
    # la consciencia necesita la superposición: se fabrica con F inmóvil y el nivel moviéndose
    rows = [dict(row) for row in real["minutes"]]
    for index, row in enumerate(rows):
        row["overlay"] = {"minute": int(row["minute"]), "F": 0.5}
        row["observables"] = {**dict(row.get("observables") or {}), "consciousness": index % 2}
    broken["consciousness_follows_a_mechanism"] = {**real, "minutes": rows}

    by_name = {check.name: check for check in dt.CHECKS}
    vacuous, live, added_by = [], [], {}
    for name, check in by_name.items():
        on_the_lab = check.run(real)
        if on_the_lab:
            live.append(name)
            continue
        control = broken.get(name)
        if control is None:
            live.append(name)                 # habla con los datos del laboratorio: no hizo falta control
            continue
        assert check.run(control), f"{name}: the positive control did not fire, so this census says nothing"
        # EL DISCRIMINADOR: ¿el control tuvo que traer un dato que la trayectoria real no llevaba?
        added = _data_the_control_had_to_add(real, control)
        added_by[name] = sorted(added)
        (vacuous if added else live).append(name)
    assert sorted(vacuous) == ["consciousness_follows_a_mechanism"], (sorted(vacuous), added_by)
    assert added_by["consciousness_follows_a_mechanism"] == ["overlay"], added_by
    # Y los cinco que P11-01 rescató hablan ahora **sin** que el control añada ningún dato: lo que les faltaba eran
    # los canales, y los canales llegaron.
    for name in ("no_effect_before_its_cause", "loss_is_not_undone", "debt_follows_delivery",
                 "haemoglobin_follows_red_cells_and_volume", "source_control_is_recorded"):
        assert name in live and added_by.get(name) == [], (name, added_by.get(name))
    assert len(vacuous) == 1 and len(live) == 10 and len(vacuous) + len(live) == len(dt.CHECKS)


def test_i2_every_field_the_panel_names_exists_where_it_says_it_does(played):
    """El puente de nombres no se promete: cada campo del panel y del examen está en el estado que la sala muestra."""
    lab, _turns = played
    legacy = dict(lab.enc.state.get("observable") or {})
    for field in bedside.FIELDS:
        if field.group in (bedside.PANEL, bedside.EXAM):
            assert field.key in legacy, field.key
    derived = dict(lab.core_minutes[-1].derived)
    channels = lab.state_channels()[int(lab.core_minutes[-1].minute)]
    for field in bedside.FIELDS:
        if field.core is None:
            continue
        if field.core.startswith(bedside.STATE_PREFIX):
            # P11-01: un campo de canal no está en los observables derivados y **no debe estarlo**: está donde la
            # capa declarada lo publica. Las dos mitades se comprueban, para que un campo mal declarado se vea.
            name = field.core[len(bedside.STATE_PREFIX):]
            assert name in channels, (field.key, field.core)
            assert field.core not in derived and name not in derived, (field.key, field.core)
        else:
            assert field.core in derived, (field.key, field.core)


def test_i3_the_lab_s_coherence_record_names_what_it_cannot_protect(played):
    import development_trajectory as dt
    from candidate_lab import session as session_module
    lab, _turns = played
    inlab = lab.coherence_in_the_lab()
    assert set(inlab["invariants_that_protect_nothing_here"]) == set(session_module.VACUOUS_INVARIANTS)
    # P11-01: de los seis que no protegían nada quedan UNO, y los cinco rescatados se nombran uno a uno.
    assert len(inlab["invariants_that_protect_nothing_here"]) == 1
    assert len(inlab["invariants_that_do_protect"]) == 10
    assert set(inlab["invariants_rescued_by_the_state_channels"]) == {
        "no_effect_before_its_cause", "loss_is_not_undone", "debt_follows_delivery",
        "haemoglobin_follows_red_cells_and_volume", "source_control_is_recorded"}
    assert inlab["state_channels_travelled"] is True
    assert set(inlab["invariants_that_protect_nothing_here"]) | set(inlab["invariants_that_do_protect"]) == set(
        dt.CHECK_NAMES)
    assert "state_channels" in inlab["why_the_channels_do_not_travel"]
    assert "BY ATTRIBUTE" in inlab["why_the_channels_do_not_travel"]


def test_i4_before_the_first_turn_the_core_has_no_minute_and_nothing_is_filled_in(store):
    """Al abrir, el núcleo **no ha corrido**: las celdas van en blanco y ninguna se rellena con la sala."""
    from candidate_lab import session as session_module
    with _process(_complete(store)):
        _i4_body(session_module)


def _i4_body(session_module):
    opened = session_module.LabSession(CASE)
    assert opened.minute == 0 and opened.core_minutes == []
    legacy = dict(opened.enc.state.get("observable") or {})
    assert legacy.get("sbp"), "the room does have an arrival pressure, so a fill-in would be possible"
    panel = opened.panel()
    assert all(cell["value"] is None for cell in panel["cells"]), panel["cells"]
    assert bedside.presentation_problems(panel["cells"]) == []
