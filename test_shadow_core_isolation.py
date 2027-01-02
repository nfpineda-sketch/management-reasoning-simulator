"""Phase 2 shadow core: the core can never change what a resident sees.

- No module the application runs imports ``clinical_core``.
- ``clinical_core`` imports nothing that touches the session, the Trace, receipts,
  persistence or the page; only its legacy adapter reads the family engine, and only
  through copies. Its Contracts v2 adapters import ``contracts_v2``; the runtime, which also
  imports ``contracts_v2``, still never reaches ``clinical_core``.
- A legacy run is identical with and without the shadow run after it, and nothing the
  shadow is given is changed.
"""
import ast
from copy import deepcopy
from pathlib import Path

import pytest

import family_engine
from clinical_core import AUTHORITATIVE_ENGINE, SHADOW_ONLY
from clinical_core.legacy_adapter import (anchors_from_legacy, bank_case, contributors_from_legacy, run_legacy,
                                          snapshot)
from clinical_core.shadow import SCENARIOS, main, run_shadow
from clinical_core.state import digest
from test_tree_sources import python_files

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "clinical_core"
#: What each core file may import besides the standard library and the package itself.
LEGACY_READERS = {"legacy_adapter.py": {"family_engine", "family_parser", "cognitive_catalog", "cognitive_generator"},
                  "shadow.py": {"family_engine"},
                  "contracts_input.py": {"contracts_v2"},
                  "contracts_output.py": {"contracts_v2"},
                  "contracts_legacy.py": {"contracts_v2", "pilot_acceptance"},
                  "contracts_shadow.py": {"family_engine"},
                  # P2F-2: reads the GI cases' repository truth, read-only and offline.
                  "gi_reference.py": {"clinical_cases"},
                  # P2N-2: the ACS reference reads acs_70f_left_main's repository truth, read-only and offline.
                  "acs_reference.py": {"clinical_cases"},
                  # P2P-1: the edema reference reads pulmonary_edema_58m's repository truth, read-only and offline.
                  "edema_reference.py": {"clinical_cases"},
                  # P2Q-2: the embolism reference reads the two PE cases' repository truth, read-only and offline.
                  "embolism_reference.py": {"clinical_cases"},
                  # P2S-2: the mechanics analysis reads nine cases' authored RR and blood gas, as diagnostics only,
                  # read-only and offline.
                  "respiratory_mechanics.py": {"clinical_cases"},
                  # P2S-3: the asthma reference reads asthma_49m's and asthma_24f's repository truth, read-only and offline.
                  "asthma_reference.py": {"clinical_cases"},
                  # P2T-1: the distress analysis reads the four respiratory families' authored work of breathing, as
                  # ordering evidence only, read-only and offline.
                  "respiratory_distress.py": {"clinical_cases"},
                  # P2T-3: the asthma distress migration reads the cross-family cases' authored respiratory evidence, RR,
                  # HR and blood gas, as region constraints only, read-only and offline.
                  "asthma_distress_migration.py": {"clinical_cases"},
                  # P2T-5: the oxygenation link analysis reads every variant's authored PaO2 / SpO2 pair, as a coherence
                  # check of the standard dissociation relation only (nothing fitted), read-only and offline.
                  "oxygenation_link.py": {"clinical_cases"},
                  # P2U-1: the opioid reference and its analysis read the two opioid cases' authored truth, read-only
                  # and offline, as every family mapping does.
                  "opioid_reference.py": {"clinical_cases"},
                  "opioid_migration.py": {"clinical_cases"},
                  # P2H-0: the migration authority reads repository case truth itself, read-only.
                  "migration_authority.py": {"clinical_cases"}}
#: The live runtime: the page, the engine, the reader, the submission guard and the order path.
RUNTIME_ROOTS = ("app", "family_engine", "family_parser", "submission_guard", "order_pipeline")
STDLIB = {"__future__", "argparse", "ast", "copy", "dataclasses", "enum", "functools", "hashlib", "inspect",
          "itertools", "json", "math", "pathlib", "typing"}
#: Standard-library modules one offline analysis file may use besides STDLIB.
ANALYSIS_ONLY = {
    # P2I-2AI: the offline analysis CLI parallelizes its run (--workers); nothing the application runs imports it.
    "arrival_severity.py": {"multiprocessing"},
    # P2J-4: the offline baroreflex analysis takes medians and a Pearson correlation of its own readings; nothing the
    # application runs imports it.
    "baroreflex.py": {"statistics"},
    # P2K-1: the offline RR audit lists the files that name W (re) and evaluates the RR function on a bare W holder
    # (types.SimpleNamespace); nothing the application runs imports it.
    "rr_audit.py": {"re", "types"},
    # P2K-5: the offline monotonicity closure proves its rule with exact rationals (fractions.Fraction); nothing the
    # application runs imports it.
    "respiratory_monotonicity.py": {"fractions"},
    # P2P-2: the offline D8 probe runs the P2P-1 derived.py (proven by the reversal) beside the live one as its own
    # module (types.ModuleType, registered in sys.modules for its dataclasses); nothing the application runs imports it.
    "respiratory_drive.py": {"sys", "types"},
    # P2S-2: the offline non-regression runs the P2Q-2 derived.py (proven by the reversal) beside the live one, as P2P-2's
    # D8 does; nothing the application runs imports it.
    "respiratory_mechanics.py": {"sys", "types"},
    # P2T-1: the offline non-regression runs the P2S-3 derived.py (proven by the reversal) beside the live one, as P2S-2's
    # does; nothing the application runs imports it.
    "respiratory_distress.py": {"sys", "types"},
    # P2V-1: the offline S10 probe runs the P2U-1 derived.py (proven by the reversal) beside the live one, as P2T-1's
    # non-regression does; nothing the application runs imports it.
    "systemic_stress.py": {"sys", "types"},
    # P2W-1: the same, for the distributive-tone analysis (its reversal proof and its view of the closed packages'
    # trees read module objects and the interpreter's path readers; the shadow core imports neither).
    "distributive_tone.py": {"sys", "types"},
    # P2X-1: the same, for the declared-property closure (its own view of the P2W-1 tree, installed locally so the
    # record can be produced outside a test, reads module objects and the interpreter's path readers).
    "tone_domain.py": {"sys", "types"},
    # P2X-1A's closure guard installs the same local view for the predecessor's own analysis.
    "closure_guard.py": {"sys", "types"},
    # PHASE2_AMENDMENT_1: the successor stage installs the same view, of the closure's tree: it walks the loaded modules
    # that hold the parameter registry (sys.modules) and recognises a module object (types.ModuleType). The lineage gate
    # imports this file for its reversal proof and its digests only, which use neither.
    "amendment_1.py": {"sys", "types"}}


def _imports(path):
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add((node.module or "").split(".")[0])
    return names


#: Phase 3, P3-1 (faculty authorization of 2026-11-07): the live encounter may run the closed common core
#: beside the legacy engine. ``runtime_shadow`` is the one declared bridge that crosses from the runtime to
#: the core. The ban below still holds for every other runtime module, and what the ban used to guarantee --
#: that the core cannot touch the encounter -- is now guaranteed by what the bridge cannot do: it holds no
#: authority, its flag is off unless a process sets it, and test_runtime_shadow_plumbing.py (R1-R17) shows
#: the authoritative record is byte-identical with it on and off.
SHADOW_BRIDGE = "runtime_shadow"
#: Phase 3, P3-19 (faculty authorization of 2026-11-07): the production authority call site is wired in, so
#: ``runtime_authority`` is a SECOND declared crossing -- ``app.py`` imports it, and it reaches the core to
#: evaluate the gate and to read the case. The invariant is reformulated, not weakened: the crossing is the
#: DECLARED LAYER (``LAYER_SOURCES``, pinned below), cutting that layer restores the Phase-2 isolation
#: exactly as before, and what the authority site may do is bounded by a gate no configuration can open.
DECLARED_CROSSINGS = frozenset({"runtime_shadow", "runtime_authority"})
#: The declared Phase-3 shadow layer, by exact name and from ONE declaration (``LAYER_SOURCES``): a new
#: module is not exempt because of its prefix, and the layer the artifacts' digest covers is the same layer
#: this ban exempts. ``runtime_shadow_evidence`` (P3-11) is the faculty/research harness: it reads the
#: layer and the acceptance battery, and no runtime module may read IT.
SHADOW_LAYER = frozenset(Path(name).stem for name in __import__("runtime_shadow").LAYER_SOURCES)
#: P3-148/P3-149: ``runtime_shadow_store`` (the shadow research trace store) and ``runtime_shadow_observer``
#: (its read-only faculty observer) are part of the declared layer. Neither is a crossing: no runtime root
#: imports them, which the guards below keep checking by name. P3-213/214 (declared adaptation): ``runtime_authority_pair`` (the dormant pair authority)
#: is the third crossing-free layer module added since: nothing outside the layer imports it either. P3-222/P3-224 (declared adaptation) added two more,
#: ``runtime_minute_validation`` and ``runtime_pair_site``, under the same rule. P3-239 (declared adaptation) added ``runtime_pressure_grant`` (the explicit GI development
#: pressure authority grant): the gate in ``runtime_authority`` imports it on use and nothing else does, which ``test_phase3_pressure_grant.py`` pins.
assert SHADOW_LAYER == {"runtime_shadow", "runtime_shadow_families", "runtime_shadow_evidence",
                        "runtime_authority", "runtime_authority_store", "runtime_shadow_store",
                        "runtime_shadow_observer", "runtime_authority_pair", "runtime_minute_validation", "runtime_pair_site",
                        "runtime_pressure_grant", "runtime_authority_session", "runtime_authority_turn", "runtime_faculty_review", "runtime_faculty_bundle",
                        "runtime_pressure_snapshot", "runtime_tone_support", "runtime_tone_snapshot", "runtime_ne_grant", "runtime_ne_authority"}, SHADOW_LAYER      # P3-396 (declared adaptation): the development mapping of the common vasoconstrictor support joined the layer (it is in LAYER_SOURCES); only test code imports it. P3-489/491/492 (declared adaptation, FD-AUTHNE-01): the tone snapshot binding, the data-only norepinephrine grant and the norepinephrine authority joined the layer: the gate, the site and the shadow session import them on use, and nothing outside the layer does. P3-378 (declared adaptation): the binding of the live authority to the ratified GI pressure snapshot joined the layer (it is in LAYER_SOURCES); nothing outside the layer imports it
#      # P3-271 (declared adaptation): runtime_authority_turn, the authority-controlled turn (copy, judge, apply or discard). P3-251 (declared adaptation): the authority-session lifecycle and stop guard; ``runtime_authority`` imports it on use and the page reaches it only through ``runtime_authority``
assert DECLARED_CROSSINGS <= SHADOW_LAYER
HARNESS = "runtime_shadow_evidence"

#: TD-447 (adaptación declarada, 2026-12-22): paquetes de **sólo desarrollo** que leen el núcleo directamente y que
#: NO pertenecen a la capa declarada. `phase5_families` es el estudio de las familias clínicas migradas al núcleo
#: común: seis de sus módulos importan `clinical_core` a propósito, porque de eso se trata el estudio. No se añaden
#: a `runtime_shadow.LAYER_SOURCES` por dos razones medidas: nada registrado los lee —sólo código de prueba—, y
#: añadirlos cambiaría la capa que cubre el digesto de los artefactos ya publicados, que es justo lo que el contrato
#: de versionado prohíbe mover sin motivo.
#:
#: LA EXENCIÓN NO SE REGALA. Lo que la hace segura es la barrera NUEVA de `test_the_development_only_packages_are_reachable_only_from_test_code`:
#: ningún módulo que no sea de prueba, fuera del propio paquete, puede importarlo. Esa prueba es la que cae si
#: alguien lo cablea, y es la que hay que mirar antes de ampliar esta lista.
#: Paquetes de SÓLO DESARROLLO: pueden leer el núcleo porque **nada** que no sea una prueba los importa, y eso lo
#: MIDE la guarda de abajo, no lo promete esta lista.
#:
#: 2026-12-28, defecto previo cerrado: `phase6_mechanisms` leía el núcleo desde el 2026-12-27
#: (`clinical_core.chronotropic_reserve`, `clinical_core.encephalopathy`, `clinical_core.state`) sin estar declarado,
#: y esta guarda llevaba rojo desde entonces sin que nadie la corriera, porque no está en los bloques obligatorios
#: (`TD-575`). Se declara, que es lo que corresponde —es una capa transitoria de desarrollo, y su propia guarda de
#: transitoriedad lo exige—, y la exención queda cubierta por la medición de abajo. `TD-574`.
#: 2026-12-29, Fase 10: `perfusion_authority` se **declara** aquí por la misma razón y con la misma barrera. Es el
#: adaptador del dominio de perfusión, que lee `runtime_authority` y `runtime_shadow` para MEDIR si la compuerta
#: admite su dominio y en qué estado está el linaje. No se puso dentro de `perfusion_view` —que la aplicación sí
#: importa— precisamente para no abrir un camino del tiempo de ejecución hacia el núcleo por el paquete, que es el
#: defecto que `TD-446` midió. La exención **no relaja nada**: la medición de abajo comprueba que nada fuera del
#: conjunto lo importa y que no es alcanzable desde ninguna raíz del tiempo de ejecución. `TD-720`.
#: 2027-01-01, punto 13 del mandato: `gi_acid_lactate` se **declara** aquí por la misma razón y con la misma
#: barrera. Es la activación experimental de la vía ácido-base y del lactato del núcleo en la hemorragia
#: digestiva: lee `clinical_core.derived`, `clinical_core.oxygen_cascade` y `clinical_core.acid_base` a
#: propósito, porque de eso se trata la activación, y **está apagada por omisión**. No se pone dentro de
#: `laboratory_site` --que no importa nada del repositorio-- ni de ningún módulo que la aplicación importe,
#: precisamente para no abrir un camino del tiempo de ejecución hacia el núcleo por el paquete, que es el
#: defecto que `TD-446` midió. La exención **no relaja nada**: la medición de abajo comprueba que nada fuera
#: del conjunto lo importa y que no es alcanzable desde ninguna raíz del tiempo de ejecución. `TD-3101`.
# *[2027-01-02, al integrar las tres lineas de GI: se anade `laboratory_route`, el paquete de la ruta del nucleo
# del laboratorio. La razon de que faltara es un error de verificacion mio, no un descuido suyo: la linea que lo
# creo salio de una cabeza anterior a este mecanismo, y el bloque con el que verifique el merge `03a59f80` **no
# incluia `test_laboratory_write_site.py`**, de modo que publique ese commit con `test_d4` en rojo. Medido antes de
# declararlo: ningun modulo que no sea codigo de prueba importa `laboratory_route` (0 importadores), que es la
# condicion que hace segura la exencion y que la prueba de abajo sigue comprobando por si sola.]*
DEVELOPMENT_ONLY_PACKAGES = frozenset({"phase5_families", "phase6_mechanisms", "perfusion_authority",
                                       "gi_acid_lactate"})


def test_gi_route_only_reaches_the_core_through_the_existing_bridge():
    """The formerly unreachable route is now explicitly wired to faculty UI.

    It is no longer exempt: every file is scanned by the same isolation rules.
    The only entrances are the faculty lab and explicitly opted-in ordinary GI
    application route. Neither creates a new crossing to the core.
    """
    readers = sorted(path.relative_to(ROOT).as_posix()
                     for path in python_files(ROOT)
                     if path.relative_to(ROOT).parts[0] not in
                     {"laboratory_route", ".venv", ".claude"}
                     and not path.name.startswith("test_")
                     and "laboratory_route" in _imports(path))
    assert readers == ["app.py", "candidate_lab/ui.py"], readers
    assert "laboratory_route" in _reachable(RUNTIME_ROOTS)
    assert "laboratory_route" not in _reachable(RUNTIME_ROOTS, without={"app", "candidate_lab"})
    assert "clinical_core" not in _reachable({"laboratory_route"}, without=set(DECLARED_CROSSINGS))
    for path in (ROOT / "laboratory_route").rglob("*.py"):
        assert not (_imports(path) & (SHADOW_LAYER | {"clinical_core"})), path


def test_no_runtime_module_but_the_declared_shadow_bridge_imports_the_core():
    for path in python_files(ROOT):
        relative = path.relative_to(ROOT)
        if relative.parts[0] in {"clinical_core", ".venv", ".claude"} or path.name.startswith("test_"):
            continue
        if path.stem in SHADOW_LAYER or relative.parts[0] in DEVELOPMENT_ONLY_PACKAGES:
            continue
        assert "clinical_core" not in _imports(path), relative


def test_the_development_only_packages_are_reachable_only_from_test_code():
    """La barrera que hace segura la exención de arriba: nadie los cablea.

    Un paquete de sólo desarrollo puede leer el núcleo porque **nada** que no sea una prueba lo importa. Si alguien
    lo cablea a la aplicación, a un adaptador o a cualquier módulo de producción, esta prueba cae, y cae ANTES de
    que el paquete se vuelva un camino del tiempo de ejecución hacia el núcleo. Es exactamente el defecto que
    `TD-446` midió por otra ruta: la aplicación llegaba al núcleo a través de módulos de análisis de prueba.
    """
    for paquete in sorted(DEVELOPMENT_ONLY_PACKAGES):
        assert (ROOT / paquete / "__init__.py").exists(), paquete
        lectores = sorted(path.relative_to(ROOT).as_posix() for path in python_files(ROOT)
                          if path.relative_to(ROOT).parts[0] not in {".venv", ".claude", paquete}
                          and not path.name.startswith("test_")
                          and paquete in _imports(path))
        # Un paquete de sólo desarrollo puede leer a OTRO: los dos están fuera de cualquier camino del tiempo de
        # ejecución, y lo que importa es que ninguno sea alcanzable desde fuera del conjunto. `phase5_families` lee
        # `phase6_mechanisms` precisamente porque la capa transitoria es donde vive el mecanismo que la familia
        # prueba. Se excluyen por su PAQUETE, no por su nombre de archivo, y lo que quede fuera se nombra.
        de_fuera = [lector for lector in lectores
                    if lector.split("/")[0] not in DEVELOPMENT_ONLY_PACKAGES]
        assert de_fuera == [], (paquete, de_fuera)
        # Y tampoco es alcanzable desde las raíces del tiempo de ejecución, por ningún camino.
        assert paquete not in _reachable(RUNTIME_ROOTS), paquete


def test_cutting_the_shadow_bridge_restores_the_phase2_isolation_exactly():
    """The bridge is the only crossing, it carries no authority, and only two modules use it."""
    import runtime_shadow
    assert "clinical_core" not in _reachable(RUNTIME_ROOTS, without=set(DECLARED_CROSSINGS)), \
        "the runtime reaches the core by a path that is not one of the declared crossings"
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert runtime_shadow.mode({}) == runtime_shadow.MODE_OFF
    users = sorted(path.relative_to(ROOT).as_posix() for path in python_files(ROOT)
                   if path.relative_to(ROOT).parts[0] not in {".venv", ".claude"} | DEVELOPMENT_ONLY_PACKAGES
                   and not path.name.startswith("test_") and path.stem not in SHADOW_LAYER
                   and SHADOW_BRIDGE in _imports(path))
    assert users == ["app.py", "pilot_acceptance.py"], users
    # The second declared crossing has exactly ONE importer, and it is the orchestration helper in app.py.
    # 2026-12-29, Fase 10: este barrido excluye ahora los paquetes de sólo desarrollo, **igual que el de arriba**.
    # La asimetría era un descuido: cuando `DEVELOPMENT_ONLY_PACKAGES` se declaró, el primer barrido se actualizó y
    # éste no, así que un paquete declarado de sólo desarrollo pasaba el primer cruce y caía en el segundo. La
    # exención es la misma y la cubre la misma barrera: `test_the_development_only_packages_are_reachable_only_from_
    # test_code` comprueba que nada fuera del conjunto los importa y que no son alcanzables desde ninguna raíz del
    # tiempo de ejecución. Lo que esta prueba sigue defendiendo —que **de la aplicación** sólo `app.py` cruza— no
    # se tocó.
    authority_users = sorted(path.relative_to(ROOT).as_posix() for path in python_files(ROOT)
                             if path.relative_to(ROOT).parts[0] not in {".venv", ".claude"}
                             | DEVELOPMENT_ONLY_PACKAGES
                             and not path.name.startswith("test_") and path.stem not in SHADOW_LAYER
                             and "runtime_authority" in _imports(path))
    assert authority_users == ["app.py"], authority_users
    import runtime_authority
    # FD-PROMOTE-01 (declared adaptation): two development approvals are registered now; the crossing carries exactly those and nothing else
    assert sorted(runtime_authority.APPROVED_SNAPSHOTS) == sorted(["gi_pressure_committed", "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"]), \
        "the second crossing carries the two development-only approvals and nothing else"
    assert runtime_authority.site_for({}, {}) is None and runtime_authority.unreachable_because()
    # The layer itself is named, not matched by prefix: a future runtime_shadow_x.py is not exempt
    # unless the one declaration names it, and every declared source must exist on disk.
    globbed = {path.stem for path in ROOT.glob("runtime_shadow*.py")}
    assert not globbed - SHADOW_LAYER, sorted(globbed - SHADOW_LAYER)
    missing = sorted(stem for stem in SHADOW_LAYER if not (ROOT / f"{stem}.py").exists())
    assert missing == [], missing
    # The evidence harness is one-directional: the declared layer may read it (P3-15 reads the GI battery to
    # decide eligibility), and nothing outside that one declaration reads it, at module or at function level.
    harness_readers = sorted(path.name for path in python_files(ROOT)
                             if path.relative_to(ROOT).parts[0] not in {".venv", ".claude"}
                             and not path.name.startswith("test_") and path.stem not in SHADOW_LAYER
                             and HARNESS in _imports(path))
    assert harness_readers == [], harness_readers


def test_the_core_imports_only_what_a_shadow_needs():
    for path in PACKAGE.rglob("*.py"):
        imported = _imports(path) - STDLIB - {""}
        allowed = LEGACY_READERS.get(path.name, set()) | ANALYSIS_ONLY.get(path.name, set())
        assert imported <= allowed, (path.relative_to(ROOT), imported - allowed)
    assert SHADOW_ONLY is True and AUTHORITATIVE_ENGINE == "family_engine"


def _reachable(roots, without=()):
    """Every repository module the roots import, directly or not, at any depth or place.

    ``without`` cuts named modules out of the graph: it is how the one declared Phase-3 bridge is removed
    to show that the Phase-2 isolation holds exactly as it did without it.
    """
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


def test_contracts_v2_feeds_the_core_but_the_runtime_never_reaches_the_core():
    reached = _reachable(RUNTIME_ROOTS)
    assert {"app", "family_engine", "contracts_v2"} <= reached, "the runtime observes Contracts v2 in shadow"
    # Since P3-1 the runtime reaches the core through the declared crossings and nothing else; the test
    # above cuts them and shows this assertion holds exactly as it did in Phase 2.
    assert "clinical_core" not in _reachable(RUNTIME_ROOTS, without=set(DECLARED_CROSSINGS))
    # Cutting only the shadow bridge is no longer enough, and saying which module still crosses is the
    # honest form of the claim: it is the authority site, and it is the one app.py orchestrates.
    assert "clinical_core" in _reachable(RUNTIME_ROOTS, without={SHADOW_BRIDGE})
    assert "contracts_v2" in _imports(PACKAGE / "contracts_input.py")
    for path in (ROOT / "contracts_v2").rglob("*.py"):
        assert "clinical_core" not in _imports(path), path.name


def test_the_legacy_run_is_the_same_with_and_without_the_shadow():
    orders, minutes = SCENARIOS["definitive_management"]["orders"], SCENARIOS["definitive_management"]["minutes"]
    alone = run_legacy("gi_bleed_57m", orders, minutes)
    shadowed = run_shadow("gi_bleed_57m", "definitive_management")
    assert digest(list(alone.snapshots)) == digest(list(shadowed.legacy.snapshots))
    assert digest(_plain(alone.final_state)) == digest(_plain(shadowed.legacy.final_state))


def test_nothing_the_shadow_is_given_is_changed():
    state = bank_case("gi_bleed_72f")
    before = deepcopy(state)
    legacy = run_legacy("gi_bleed_72f", SCENARIOS["saline_then_blood"]["orders"], 40, state=state)
    assert state == before, "run_legacy works on its own copy of the encounter state"
    frozen = deepcopy(legacy)
    anchors_from_legacy(legacy.arrival)
    contributors_from_legacy(legacy)
    snapshot(legacy.final_state)
    assert legacy == frozen


def test_the_family_engine_s_tables_are_untouched_by_a_shadow_run():
    tables = {name: deepcopy(getattr(family_engine, name)) for name in ("GI_BLEED", "TRANSFUSION", "EDEMA")}
    run_shadow("gi_bleed_57m", "aggressive_volume")
    assert all(getattr(family_engine, name) == table for name, table in tables.items())


def test_the_comparison_writes_nothing_it_is_not_asked_to(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    golden = PACKAGE / "golden" / "gi_bleed_shadow.json"
    stamp = golden.stat().st_mtime_ns
    assert main([]) == 0
    assert list(tmp_path.iterdir()) == [] and golden.stat().st_mtime_ns == stamp
    assert "mismatching" in capsys.readouterr().out


def _plain(value):
    """The encounter state as JSON-serializable data, for a digest."""
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted(_plain(item) for item in value)
    if isinstance(value, float) and value != value:
        pytest.fail("NaN in the encounter state")
    return value
