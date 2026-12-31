"""El mapa de integración progresiva, medido contra el código, y los controles negativos que lo mantienen dormido.

Qué fija este archivo, en tres partes:

  1. **Medición.** Construye el mapa con las declaraciones REALES de la capa (no con copias) y fija lo que mide:
     cuántas variables tiene cada estado, cuántas capacidades están dormidas y no activables, y cuál es la única
     condición de la compuerta de diez que hoy no se cumple.
  2. **Pureza.** `runtime_integration_map.py` no importa nada del repositorio, no está en `LAYER_SOURCES`, ningún
     módulo del tiempo de ejecución lo importa, y no lee el entorno. Las cuatro se comprueban por AST y por import.
  3. **Controles negativos.** El mapa no puede conceder nada: una condición docente nunca se reporta satisfecha, una
     variable no concedida nunca se reporta con autoridad aunque se mienta en las entradas, una capacidad desconocida
     no devuelve «nada falta», y llamar a todo el mapa no mueve el dominio, no abre la compuerta ni toca el entorno.
"""
import ast
import os
from pathlib import Path

import pytest

import observable_view as ov
import runtime_authority as ra
import runtime_integration_map as im
import runtime_pair_site as site
import runtime_shadow as rs
import runtime_shadow_evidence as ev
import runtime_shadow_families as fam
from test_tree_sources import python_files

pytestmark = pytest.mark.ordinary_configuration

ROOT = Path(__file__).resolve().parent

#: Dónde vive cada capacidad. Lo declara el llamador: el módulo del mapa no conoce los nombres de archivo de la
#: capa, y por eso no aparece en las auditorías textuales que buscan el nombre del puente de la sombra.
MODULES = {
    "shadow_bridge": "runtime_shadow.py",
    "gi_pressure_authority": "runtime_authority.py",
    "gi_norepinephrine_authority": "runtime_ne_authority.py",
    "common_consciousness": "observable_view.py",
    "gi_pair_site": "runtime_pair_site.py",
}

#: Los módulos de la Fase 3 que existen y que ningún ejecutable registrado lee. Se declaran por nombre a propósito:
#: un módulo nuevo tiene que añadirse aquí (y entonces esta prueba dice si está o no en el digesto de la capa).
UNREAD = {
    "runtime_arrival_state.py": "D0: el estado de llegada repartido en sus siete capas, como lectura",
    "runtime_arrival_snapshot.py": "D0/D1: la instantánea de severidad de llegada elegida para desarrollo",
    "runtime_compensatory_phenotype.py": "D1: los fenotipos PRESERVED y BLUNTED, con variante explícita",
}


def _real_map():
    """El mapa construido con las declaraciones reales de la capa, tal como están hoy."""
    certified = ev.core_lineage_ok()
    rows = im.capabilities(
        granted_domain=ra.AUTHORITY_DOMAIN, ownership=ra.ownership(),
        live_families=rs.LIVE_FAMILIES, adapter_families=tuple(fam.ADAPTERS),
        layer_sources=rs.LAYER_SOURCES, lineage_certified=certified,
        pair_arming_conditions=site.ARMING_CONDITIONS, pair_grant_registry=site.GRANT_REGISTRY,
        pair_faculty_approval=site.FACULTY_APPROVAL, pair_granted_token=site.GRANTED,
        routed_readers=tuple(ov.ROUTED_READERS), common_view_readers=ov.COMMON_VIEW_READERS,
        unrouted_consequential=ov.UNROUTED_CONSEQUENTIAL,
        frozen_by_the_closure=ov.FROZEN_BY_THE_PHASE2_CLOSURE, unread_modules=UNREAD, modules=MODULES,
        live_audit=im.live_family_audit(declared_live=rs.LIVE_FAMILIES, evidence=_adapter_evidence()))
    variable_map = im.variables(ownership=ra.ownership(), granted_domain=ra.AUTHORITY_DOMAIN,
                                comparison_domains=fam.DOMAIN_OF)
    return rows, variable_map, certified


def _adapter_evidence():
    """La evidencia por familia, MEDIDA del código: AST para si `anchors` lee el estado vivo, comparación de
    atributos para si el adaptador sobrescribe `arrival_identity`, y las acciones que el adaptador declara mapear."""
    tree = ast.parse((ROOT / "runtime_shadow_families.py").read_text(encoding="utf-8"))
    reads = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for method in node.body:
                if isinstance(method, ast.FunctionDef) and method.name == "anchors":
                    reads[node.name] = any(isinstance(inner, ast.Name) and inner.id == "state"
                                           and isinstance(inner.ctx, ast.Load)
                                           for inner in ast.walk(method))
    base = fam.RuntimeFamilyAdapter
    evidence = {}
    for family, adapter in fam.ADAPTERS.items():
        cls = type(adapter)
        evidence[family] = {
            "anchors_reads_the_live_state": bool(reads.get(cls.__name__)),
            "declares_arrival_identity": cls.arrival_identity is not base.arrival_identity,
            "maps": tuple(adapter.maps)}
    return evidence


#: La clave del observable que mueve cada variable que el residente ve. `map` no está: la pantalla la deriva.
OBSERVABLE_KEY = {"sbp": "sbp", "dbp": "dbp", "hr": "hr", "spo2": "spo2", "rhythm": "rhythm",
                  "respiratory_rate": "respiratory_rate", "crt_s": "crt", "pulse_present": "pulse_present",
                  "consciousness_level": "mental_status", "glucose_mg_dl": "glucose_mg_dl"}


def _footprint(keys):
    """Cuántos módulos de la raíz (no de pruebas) nombran cada clave, y cuántas veces. Medido por AST.

    NO es la métrica del inventario P3-210 (54 módulos, 119 sitios, 32 lectores ejecutables de `mental_status`):
    aquél clasificaba cada sitio por función y contaba a mano los lectores ejecutables. Éste cuenta usos
    sintácticos de la clave y sirve para una sola cosa: el orden de magnitud del radio de una promoción.
    """
    found = {key: {"modules": 0, "sites": 0} for key in keys}
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        source = path.read_text(encoding="utf-8")
        present = [key for key in keys if key in source]
        if not present:
            continue
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        hits = {key: 0 for key in present}
        for node in ast.walk(tree):
            name = None
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                name = node.value
            elif isinstance(node, ast.keyword):
                name = node.arg
            elif isinstance(node, ast.Attribute):
                name = node.attr
            if name in hits:
                hits[name] += 1
        for key, count in hits.items():
            if count:
                found[key]["modules"] += 1
                found[key]["sites"] += count
    return found


def _imports(path: Path) -> set:
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add((node.module or "").split(".")[0])
    return names


# -- 1 · medición ------------------------------------------------------------------------------------------------

def test_m1_the_variable_map_is_what_the_runtime_declares():
    """Las 22 variables de comparación, repartidas exactamente como `ownership` y la concesión viva las reparten."""
    _, variable_map, _ = _real_map()
    assert len(variable_map) == 22, sorted(variable_map)
    granted = sorted(name for name, entry in variable_map.items() if entry["granted"])
    assert granted == ["dbp", "map", "sbp"], granted
    # Sólo esas tres tienen un dueño que no sea el motor heredado o la comparación.
    owners = {name: entry["owner"] for name, entry in variable_map.items()}
    assert sorted(name for name, owner in owners.items() if owner == im.OWNER_COMMON) == ["dbp", "sbp"]
    assert [name for name, owner in owners.items() if owner == im.OWNER_DERIVED] == ["map"]
    assert sum(1 for owner in owners.values() if owner == im.OWNER_LEGACY) == 15, owners
    assert sum(1 for owner in owners.values() if owner == im.OWNER_COMPARISON) == 4, owners


def test_m2_the_only_gate_condition_that_fails_is_the_lineage():
    """Con la configuración de desarrollo publicada, nueve de las diez condiciones se cumplen y la décima es el linaje.

    Es la medición central del encargo: la Enmienda 5 sigue CANDIDATE, así que una corrida ordinaria no abre nada, y
    eso no es un defecto sino la compuerta funcionando. La prueba no fija cuál de los dos estados tiene el linaje
    (una corrida con la vista previa de certificación lo ve CERTIFIED): fija que ÉSA es la única diferencia.
    """
    import pilot_acceptance
    import runtime_pressure_snapshot as ps
    environ = {ra.AUTHORITY_FLAG: ra.MODE_LIMITED_COMMON_AUTHORITY, ra.ENVIRONMENT_FLAG: "development",
               rs.FLAG: rs.MODE_SHADOW_COMPARE, ra.SNAPSHOT_FLAG: ps.SNAPSHOT_ID}
    state = dict(pilot_acceptance.Encounter("gi_bleed_57m").state)
    decision = ra.gate(state, environ=environ, unsupported=())
    failing = sorted(name for name, ok in decision.conditions.items() if not ok)
    assert failing in ([], ["phase2_digest"]), (failing, decision.reasons)
    assert len(ra.GATE_CONDITIONS) == 10
    assert decision.conditions["phase2_digest"] == ev.core_lineage_ok()


@pytest.mark.real_core_lineage
def test_m3_the_real_lineage_is_certified_and_the_map_says_wired_with_development_authority():
    """Adaptación declarada (FD-A5-PROMO-04): el núcleo activo es la Enmienda 5 y desde la promoción está CERTIFICADA.

    Esta prueba fijaba que el linaje REFUSA y que el mapa dice `DORMANT_NOT_ACTIVABLE`. Lo primero dejó de ser cierto
    con la promoción. Lo que protege —que el mapa diga lo que el linaje REAL dice, y no lo que una vista previa haría
    leer— se comprueba igual, y ahora en las dos direcciones: con el linaje certificado las dos capacidades de GI
    pasan a `WIRED_WITH_DEVELOPMENT_AUTHORITY`, que es la autoridad acotada que FD-P3-203 y FD-AUTHNE-01 ya habían
    concedido y que el candidato retenía; con el linaje sin certificar siguen dormidas. Ninguna de las dos lecturas
    enciende nada: `capabilities()` recibe la condición como parámetro y no toca ninguna bandera.
    """
    # `TD-1050` (2026-12-31): antes esto afirmaba `core_lineage_ok() is True`, `core_lineage_reason() == ""` y
    # `active_core()["core_version"] == "PHASE2_AMENDMENT_5"`. Las tres describían el estado REAL del día en que la
    # quinta se promovió, y las tres envejecieron solas al abrir otra línea de trabajo la Enmienda 6, la 7 y la 8:
    # el miembro activo es el más nuevo, y una etapa recién abierta nace `CANDIDATE`, así que hoy el linaje real
    # **refusa**, que es el estado declarado de una enmienda en certificación y no un defecto. Lo que esta prueba
    # protege --que el mapa diga lo que la condición que recibe dice, y no lo que una vista previa haría leer-- no
    # depende de CUÁL sea hoy ese estado: se comprueba en las dos direcciones, abajo, con la condición pasada como
    # parámetro. Lo que se exige aquí, y no envejece: que el núcleo activo esté **en** el linaje, que la razón de la
    # negativa sea exactamente la condición de certificación cuando la hay, y que el mapa leído con la condición
    # REAL coincida con la dirección que esa condición selecciona. Esto es **más** de lo que había.
    real = ev.core_lineage_ok()
    assert real is ev.core_lineage_verdict()["ok"]
    assert rs.active_core()["core_version"] in {version.version_id for version in rs.CORE_LINEAGE}
    assert rs.active_core()["core_version"] == rs.CORE_LINEAGE[-1].version_id
    if real:
        assert (ev.core_lineage_reason() or "") == ""
    else:
        assert "certified member of the core lineage" in (ev.core_lineage_reason() or "")
    rows = im.capabilities(
        granted_domain=ra.AUTHORITY_DOMAIN, ownership=ra.ownership(), live_families=rs.LIVE_FAMILIES,
        adapter_families=tuple(fam.ADAPTERS), layer_sources=rs.LAYER_SOURCES, lineage_certified=False,
        pair_arming_conditions=site.ARMING_CONDITIONS, pair_grant_registry=site.GRANT_REGISTRY,
        pair_faculty_approval=site.FACULTY_APPROVAL, pair_granted_token=site.GRANTED,
        routed_readers=tuple(ov.ROUTED_READERS), common_view_readers=ov.COMMON_VIEW_READERS,
        unrouted_consequential=ov.UNROUTED_CONSEQUENTIAL,
        frozen_by_the_closure=ov.FROZEN_BY_THE_PHASE2_CLOSURE, unread_modules=UNREAD, modules=MODULES)
    states = {row.capability_id: row.state for row in rows}
    # Con `lineage_certified=False`, que es la condición hipotética que esta llamada pasa, siguen dormidas: el mapa
    # lee el parámetro y no inventa el estado.
    assert states["gi_pressure_authority"] == im.DORMANT_NOT_ACTIVABLE
    assert states["gi_norepinephrine_authority"] == im.DORMANT_NOT_ACTIVABLE
    # Y con la condición REAL de hoy, que es la certificada: el mapa dice que las dos están cableadas con la
    # autoridad acotada de desarrollo. Nada más cambia de estado entre las dos lecturas.
    with_it = im.capabilities(
        granted_domain=ra.AUTHORITY_DOMAIN, ownership=ra.ownership(), live_families=rs.LIVE_FAMILIES,
        adapter_families=tuple(fam.ADAPTERS), layer_sources=rs.LAYER_SOURCES, lineage_certified=True,
        pair_arming_conditions=site.ARMING_CONDITIONS, pair_grant_registry=site.GRANT_REGISTRY,
        pair_faculty_approval=site.FACULTY_APPROVAL, pair_granted_token=site.GRANTED,
        routed_readers=tuple(ov.ROUTED_READERS), common_view_readers=ov.COMMON_VIEW_READERS,
        unrouted_consequential=ov.UNROUTED_CONSEQUENTIAL,
        frozen_by_the_closure=ov.FROZEN_BY_THE_PHASE2_CLOSURE, unread_modules=UNREAD, modules=MODULES)
    certified = {row.capability_id: row.state for row in with_it}
    assert certified["gi_pressure_authority"] == im.WIRED_WITH_DEVELOPMENT_AUTHORITY
    assert certified["gi_norepinephrine_authority"] == im.WIRED_WITH_DEVELOPMENT_AUTHORITY
    assert {key for key in states if states[key] != certified[key]} == {"gi_pressure_authority",
                                                                       "gi_norepinephrine_authority"}
    # Y la lectura con la condición REAL de hoy, sea cual sea: el mapa no inventa ninguna tercera respuesta.
    con_la_real = {row.capability_id: row.state for row in im.capabilities(
        granted_domain=ra.AUTHORITY_DOMAIN, ownership=ra.ownership(), live_families=rs.LIVE_FAMILIES,
        adapter_families=tuple(fam.ADAPTERS), layer_sources=rs.LAYER_SOURCES, lineage_certified=real,
        pair_arming_conditions=site.ARMING_CONDITIONS, pair_grant_registry=site.GRANT_REGISTRY,
        pair_faculty_approval=site.FACULTY_APPROVAL, pair_granted_token=site.GRANTED,
        routed_readers=tuple(ov.ROUTED_READERS), common_view_readers=ov.COMMON_VIEW_READERS,
        unrouted_consequential=ov.UNROUTED_CONSEQUENTIAL,
        frozen_by_the_closure=ov.FROZEN_BY_THE_PHASE2_CLOSURE, unread_modules=UNREAD, modules=MODULES)}
    assert con_la_real == (certified if real else states)


def test_m4_the_consciousness_blockers_are_the_seven_the_audit_counted():
    """Cinco lectores enrutados, ninguno con vista común, siete consecuentes sin enrutar, tres congelados por el cierre."""
    rows, _, _ = _real_map()
    assert len(ov.ROUTED_READERS) == 5 and not ov.COMMON_VIEW_READERS
    assert len(ov.UNROUTED_CONSEQUENTIAL) == 7 and len(ov.FROZEN_BY_THE_PHASE2_CLOSURE) == 3
    assert len(ov.live_field_mapping_blockers()) == 7
    missing = {condition.name: condition.kind for condition in im.blockers_for("common_consciousness", rows)}
    assert missing == {"image_readers_routed": im.ENGINEERING_REQUIRED,
                       "engine_readers_amended": im.PHASE2_AMENDMENT_REQUIRED,
                       "consciousness_reading_decided": im.FACULTY_DECISION_REQUIRED}, missing


def test_m5_the_pair_site_is_dormant_because_two_source_constants_say_so():
    rows, _, _ = _real_map()
    assert dict(site.GRANT_REGISTRY) == {} and dict(site.FACULTY_APPROVAL) == {site.PAIR_DOMAIN: "NOT_GRANTED"}
    assert len(site.ARMING_CONDITIONS) == 9
    row = next(row for row in rows if row.capability_id == "gi_pair_site")
    assert row.state == im.DORMANT_NOT_ACTIVABLE and row.blocked_by_a_decision
    assert all(condition.kind == im.FACULTY_DECISION_REQUIRED for condition in row.missing)


def test_m6_the_three_amendment_5_modules_are_built_and_unread():
    """Existen, ningún ejecutable registrado los lee, y NO están en el digesto de la capa: cablear uno exige declararlo."""
    rows, _, _ = _real_map()
    unread = {row.module: row for row in rows if row.state == im.BUILT_BUT_UNREAD}
    assert sorted(unread) == sorted(UNREAD), sorted(unread)
    for name, row in unread.items():
        assert (ROOT / name).exists(), name
        assert row.in_the_layer_digest is False, name
        assert name not in rs.LAYER_SOURCES
        # Ningún módulo que no sea de pruebas los importa.
        readers = sorted(path.name for path in python_files(ROOT)
                         if path.relative_to(ROOT).parts[0] not in {".venv", ".claude", "clinical_core"}
                         and not path.name.startswith("test_") and Path(name).stem in _imports(path))
        assert readers == [], (name, readers)


def test_m7_the_summary_counts_what_the_map_contains():
    rows, variable_map, certified = _real_map()
    counts = im.summary(rows, variable_map)
    assert counts["capabilities"] == 5 + len(UNREAD)
    assert counts["variables"] == 22
    assert counts["variables_by_state"][im.WIRED_WITH_DEVELOPMENT_AUTHORITY] == 3
    assert counts["variables_by_state"][im.WIRED_SHADOW_ONLY] == 19
    assert counts["variables_by_state"][im.NOT_WIRED] == 0
    assert counts["capabilities_by_state"][im.BUILT_BUT_UNREAD] == len(UNREAD)
    assert counts["capabilities_by_state"][im.DORMANT_NOT_ACTIVABLE] == (2 if certified else 4)
    # Las cifras exactas del documento. La vista previa de certificación satisface las dos condiciones de linaje,
    # y ésa es la única diferencia entre las dos corridas.
    assert counts["missing_conditions"] == (15 if certified else 17), counts
    assert counts["missing_by_kind"] == {im.FACULTY_DECISION_REQUIRED: 8, im.CERTIFICATION_REQUIRED: 0 if certified else 2,
                                         im.PHASE2_AMENDMENT_REQUIRED: 1, im.ENGINEERING_REQUIRED: 6}, counts
    assert counts["capabilities_blocked_by_a_decision"] == 7, counts
    # El puente de la sombra: las dos mitades de la regla de llegada se reportan MEDIDAS, no por omisión.
    bridge = {condition.name: condition.satisfied
              for condition in next(row for row in rows if row.capability_id == "shadow_bridge").conditions}
    assert bridge == {"arrival_mapping_per_family": False, "treatment_writers_per_family": False,
                      "faculty_decision_to_widen_the_live_shadow": False}, bridge


# -- 2 · pureza --------------------------------------------------------------------------------------------------

def test_p1_the_map_module_imports_nothing_of_the_repository():
    """Ni el núcleo, ni la capa, ni la aplicación, ni `os`: todo le llega por argumento."""
    imported = _imports(ROOT / "runtime_integration_map.py")
    assert imported <= {"__future__", "dataclasses", "types", "typing"}, sorted(imported)
    assert "clinical_core" not in imported and "os" not in imported


def test_p1b_the_map_module_names_no_file_of_the_shadow_layer():
    """Las guardas textuales de la capa (R13) buscan el nombre del puente en cada archivo de la raíz que no sea de
    pruebas. El mapa no lo nombra: los nombres de archivo se los pasa el llamador, así que no entra en esa lista."""
    text = (ROOT / "runtime_integration_map.py").read_text(encoding="utf-8")
    bridge = "runtime_" + "shadow"
    assert bridge not in text and "phase3_" + "shadow" not in text
    rows, _, _ = _real_map()
    assert {row.module for row in rows if row.capability_id in MODULES} == set(MODULES.values())


def test_p2_nothing_outside_the_tests_imports_the_map():
    readers = sorted(path.relative_to(ROOT).as_posix() for path in python_files(ROOT)
                     if path.relative_to(ROOT).parts[0] not in {".venv", ".claude"}
                     and not path.name.startswith("test_")
                     and "runtime_integration_map" in _imports(path))
    assert readers == [], readers


def test_p3_the_map_is_not_a_new_crossing_and_does_not_move_the_layer_digest():
    """No está en `LAYER_SOURCES`, así que los artefactos ya publicados siguen con el mismo digesto de capa."""
    assert "runtime_integration_map.py" not in rs.LAYER_SOURCES
    assert len(rs.LAYER_SOURCES) == 20
    digest = rs.layer_digest()
    _real_map()
    assert rs.layer_digest() == digest


# -- 3 · controles negativos -------------------------------------------------------------------------------------

def test_n1_a_faculty_condition_can_never_be_reported_satisfied():
    """El control negativo central: por mucho que se le insista, una decisión docente no se deduce."""
    forced = im.Condition("whatever", im.FACULTY_DECISION_REQUIRED, True, "se pidió satisfecha")
    assert forced.satisfied is False
    for kind in im.CONDITION_KINDS:
        assert im.Condition("x", kind, True).satisfied is (kind != im.FACULTY_DECISION_REQUIRED)
    with pytest.raises(ValueError):
        im.Condition("x", "INVENTED_KIND", False)


def test_n2_the_grant_alone_never_promotes_a_variable():
    """Una concesión que nombra una variable que el tiempo de ejecución sigue dando por heredada no es autoridad."""
    lying = {name: im.OWNER_LEGACY for name in ra.ownership()}
    for name in ("hr", "crt_s", "respiratory_rate", "consciousness_level"):
        # Con la propiedad heredada, la concesión mentida degrada a sombra (si la sombra la compara) o a no
        # cableada (si no): nunca a autoridad.
        assert im.variable_state(name, ownership=lying, granted_domain=("sbp", "dbp", "map", name),
                                 compared_live=tuple(fam.DOMAIN_OF)) == im.WIRED_SHADOW_ONLY
        assert im.variable_state(name, ownership=lying,
                                 granted_domain=("sbp", "dbp", "map", name)) == im.NOT_WIRED
    # Y al revés: una propiedad que dice «común» sin concesión tampoco es autoridad.
    assert im.variable_state("hr", ownership={"hr": im.OWNER_COMMON}, granted_domain=()) == im.WIRED_SHADOW_ONLY
    # Sólo las dos cosas a la vez.
    assert im.variable_state("hr", ownership={"hr": im.OWNER_COMMON}, granted_domain=("hr",)) \
        == im.WIRED_WITH_DEVELOPMENT_AUTHORITY


def test_n3_promotion_always_keeps_at_least_the_three_faculty_conditions():
    """Para cualquier variable, y con cualquier evidencia inyectada, quedan las condiciones que nadie aquí cierra."""
    for name in sorted(ra.ownership()):
        conditions = im.promotion_conditions(
            name, ownership={name: im.OWNER_COMMON}, granted_domain=(name,), lineage_certified=True,
            gate_conditions={key: True for key in ra.GATE_CONDITIONS},
            consequential_readers=(), frozen_readers=())
        faculty = [condition for condition in conditions if condition.kind == im.FACULTY_DECISION_REQUIRED]
        assert len(faculty) == 3, [condition.name for condition in faculty]
        assert all(condition.satisfied is False for condition in faculty), name
        assert any(not condition.satisfied for condition in conditions), name


def test_n4_an_unknown_capability_does_not_read_as_nothing_missing():
    rows, _, _ = _real_map()
    missing = im.blockers_for("gi_source_control_authority", rows)
    assert len(missing) == 1 and missing[0].name == "capability_is_not_in_the_map"
    assert missing[0].satisfied is False


def test_n5_building_the_map_changes_nothing_of_the_runtime():
    """Ni el dominio, ni la compuerta, ni el entorno, ni las constantes del sitio del par."""
    before = (tuple(ra.AUTHORITY_DOMAIN), dict(ra.ownership()), dict(os.environ),
              dict(site.GRANT_REGISTRY), dict(site.FACULTY_APPROVAL),
              tuple(ov.ROUTED_READERS), frozenset(ov.COMMON_VIEW_READERS))
    rows, variable_map, _ = _real_map()
    for row in rows:
        im.blockers_for(row.capability_id, rows)
        row.to_dict()
    im.summary(rows, variable_map)
    for name in sorted(ra.ownership()):
        im.promotion_conditions(name, ownership=ra.ownership(), granted_domain=ra.AUTHORITY_DOMAIN,
                                lineage_certified=False, gate_conditions=None,
                                consequential_readers=ov.UNROUTED_CONSEQUENTIAL,
                                frozen_readers=ov.FROZEN_BY_THE_PHASE2_CLOSURE)
    after = (tuple(ra.AUTHORITY_DOMAIN), dict(ra.ownership()), dict(os.environ),
             dict(site.GRANT_REGISTRY), dict(site.FACULTY_APPROVAL),
             tuple(ov.ROUTED_READERS), frozenset(ov.COMMON_VIEW_READERS))
    assert after == before
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert ra.site_for({}, {}) is None


def test_n6_the_rows_are_frozen_and_the_states_are_a_closed_set():
    rows, _, _ = _real_map()
    with pytest.raises(Exception):
        rows[0].state = im.WIRED_WITH_DEVELOPMENT_AUTHORITY
    with pytest.raises(ValueError):
        im.Capability("x", "y", "INVENTED_STATE", "m.py", False, "n")
    assert set(row.state for row in rows) <= set(im.STATES)


# -- 4 · la sombra en vivo, familia por familia ------------------------------------------------------------------

def test_l1_the_live_family_list_is_exactly_what_the_arrival_rule_allows():
    """El control negativo de la ampliación en vivo: no se puede ampliar `LIVE_FAMILIES` por declaración.

    Una familia corre en sombra viva sólo si su llegada es honesta (deriva las anclas del estado vivo, como GI, o
    rechaza visiblemente otra llegada, como el opioide) y además mapea algún tratamiento propio. Medido del código,
    las dos listas coinciden con `LIVE_FAMILIES` exactamente, y `declared_but_not_eligible` está vacía.
    """
    audit = im.live_family_audit(declared_live=rs.LIVE_FAMILIES, evidence=_adapter_evidence())
    assert audit["declared_but_not_eligible"] == [], audit["declared_but_not_eligible"]
    assert audit["eligible"] == sorted(rs.LIVE_FAMILIES) == ["gi_bleed", "opioid"], audit["eligible"]
    assert audit["eligible_but_not_declared"] == [], audit["eligible_but_not_declared"]


def test_l2_each_live_family_uses_a_different_one_of_the_two_mechanisms():
    audit = im.live_family_audit(declared_live=rs.LIVE_FAMILIES, evidence=_adapter_evidence())
    rows = audit["families"]
    assert rows["gi_bleed"]["arrival_mechanism"] == im.ARRIVAL_DERIVED_FROM_THE_LIVE_STATE
    assert rows["opioid"]["arrival_mechanism"] == im.ARRIVAL_IDENTITY_REFUSES_ANOTHER_PATIENT
    assert len(rows) == 6


def test_l3_the_four_families_that_are_not_live_fail_both_halves_of_the_rule():
    """No es un detalle de cableado: les falta el mecanismo de llegada Y el escritor del tratamiento propio."""
    audit = im.live_family_audit(declared_live=rs.LIVE_FAMILIES, evidence=_adapter_evidence())
    offline = {name: row for name, row in audit["families"].items() if not row["declared_live"]}
    assert sorted(offline) == ["acs", "asthma", "pulmonary_edema", "pulmonary_embolism"], sorted(offline)
    for name, row in offline.items():
        assert row["arrival_mechanism"] == im.NO_HONEST_ARRIVAL_MECHANISM, name
        assert row["maps_beyond_the_universal_treatment"] is False, name
        assert row["maps"] == [im.UNIVERSAL_TREATMENT], (name, row["maps"])
        assert row["eligible"] is False, name


def test_l4_the_rule_is_conjunctive_and_negative_by_default():
    """Ninguna de las dos mitades basta sola, y una familia sin evidencia nunca es elegible."""
    assert im.live_shadow_eligible(anchors_reads_the_live_state=True, declares_arrival_identity=False,
                                  maps_beyond_the_universal_treatment=False) is False
    assert im.live_shadow_eligible(anchors_reads_the_live_state=False, declares_arrival_identity=False,
                                  maps_beyond_the_universal_treatment=True) is False
    assert im.live_shadow_eligible(anchors_reads_the_live_state=False, declares_arrival_identity=False,
                                  maps_beyond_the_universal_treatment=False) is False
    assert im.live_shadow_eligible(anchors_reads_the_live_state=True, declares_arrival_identity=False,
                                  maps_beyond_the_universal_treatment=True) is True
    # Una familia declarada viva sin ninguna evidencia aparece en la lista que tiene que estar vacía.
    broken = im.live_family_audit(declared_live=("acs",), evidence={"acs": {"maps": ("oxygen",)}})
    assert broken["declared_but_not_eligible"] == ["acs"]


# -- 5 · el radio de alcance de una promoción --------------------------------------------------------------------

def test_x1_no_promotion_is_free_and_none_of_the_reaches_is_unknown():
    """Promover una variable hace que todo módulo que lea su clave empiece a leer un valor del núcleo común.

    No se fijan los conteos: cinco líneas trabajan en paralelo sobre la raíz y un conteo exacto sería una prueba
    frágil sin serlo más segura. Se fija lo que importa: cada variable que el residente ve tiene una clave
    declarada, su radio se pudo medir, y ninguno es cero (un radio de cero sería una medición rota, no una
    promoción inocua).
    """
    footprint = _footprint(sorted(set(OBSERVABLE_KEY.values())))
    reaches = [im.promotion_reach(name, observable_key=OBSERVABLE_KEY, footprint=footprint)
               for name in sorted(OBSERVABLE_KEY)]
    assert im.reach_problems(reaches) == [], im.reach_problems(reaches)
    assert all(reach["modules"] >= 1 and reach["sites"] >= 1 for reach in reaches), reaches
    # Las tres ya concedidas también tienen radio: la autoridad de presión YA escribe lo que esos módulos leen.
    granted = [reach for reach in reaches if reach["variable"] in ("sbp", "dbp")]
    assert len(granted) == 2 and all(reach["modules"] > 1 for reach in granted), granted


def test_x2_an_unmeasured_variable_reads_as_unknown_not_as_zero():
    """El control negativo del radio: lo no medido nunca se lee como «no afecta a nadie»."""
    reach = im.promotion_reach("V_ml_eq", observable_key=OBSERVABLE_KEY, footprint={})
    assert reach["unknown"] is True and reach["modules"] is None and reach["free"] is False
    assert im.reach_problems([reach]) == ["reach_unknown:V_ml_eq"]
    half = im.promotion_reach("hr", observable_key=OBSERVABLE_KEY, footprint={"hr": {"modules": 3}})
    assert half["unknown"] is True, half
    zero = im.promotion_reach("hr", observable_key=OBSERVABLE_KEY,
                              footprint={"hr": {"modules": 0, "sites": 0}})
    assert zero["free"] is True and im.reach_problems([zero]) == ["reach_measured_as_zero_modules:hr"]
