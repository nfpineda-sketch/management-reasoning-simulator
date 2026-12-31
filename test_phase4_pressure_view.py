"""FD-ROUTE-01: el primer lote experimental de enrutado del dominio de presión, probado.

Cinco cosas se prueban aquí, y ninguna se declara sin medirla:

* la **interfaz** (`physiology_view`): apagada por omisión devuelve el MISMO objeto que el estado guarda y levanta
  el MISMO `KeyError`; encendida devuelve el mismo valor con su motor dentro;
* el **lote**: que los cuatro sitios enrutados son exactamente los que salen del orden ya publicado por
  `docs/PHASE3_INTEGRATION_COST.md` al aplicarle las dos condiciones de menor riesgo, recalculadas aquí con el
  arnés de aquella capa, y que cada lector pide el valor **por su propio nombre**;
* el **comportamiento preservado**: los cuatro lectores enrutados dan, sobre la misma batería de estados y la
  misma semilla, exactamente lo mismo que daban en el commit base —las funciones del base se extraen de su propia
  fuente y se ejecutan al lado de las de hoy—, con la vista apagada y también encendida;
* la **comparación** núcleo común contra motor heredado, sobre las veinte trayectorias certificadas y almacenadas
  que el lector docente real carga y verifica, con sus controles negativos;
* las **compuertas**: `COMMON_CORE_RUNTIME_AUTHORITY` se LEE y sigue en `False`, ningún lector puede ver el valor
  del núcleo común, el conteo de módulos raíz sigue en 351 y la vista no importa nada del repositorio.

No hay aquí fisiología nueva, ningún parámetro elegido ni calibrado, ninguna autoridad ampliada, ninguna concesión
ni instantánea tocada, ningún puntaje y ninguna llamada de IA.
"""
from __future__ import annotations

import ast
import copy
import pathlib
import random

import pytest

import physiology_view as pv

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "75c6d06"
READER = "app.py::_perfusion_response_direction"
PHYSIOLOGY_READERS = ("clinical_physiology.py::amiodarone_transition",
                      "clinical_physiology.py::apply_natural_disease",
                      "clinical_physiology.py::cardioversion_transition")


def _base_source(name: str) -> str:
    """La fuente de un módulo en el commit base. Sin red y sin tocar el árbol: `git show`."""
    import subprocess
    done = subprocess.run(["git", "show", f"{BASE}:{name}"], cwd=str(ROOT), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def _standalone(source: str, function: str, extra: dict | None = None):
    """Una función suelta compilada desde su propia fuente, sin importar el módulo que la contiene."""
    tree = ast.parse(source)
    found = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == function]
    assert len(found) == 1, (function, len(found))
    namespace: dict = dict(extra or {})
    exec(compile(ast.Module(body=found, type_ignores=[]), f"<{function}>", "exec"), namespace)
    return namespace[function]


def _initial_state() -> dict:
    """El estado de llegada de PS001, leído de `app.py` sin levantar la página (como hacen las regresiones)."""
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    selected = [node for node in tree.body if isinstance(node, ast.Assign)
                and any(getattr(target, "id", None) in {"INITIAL_STATE", "PRESENTATION"} for target in node.targets)]
    namespace: dict = {}
    exec(compile(ast.Module(body=selected, type_ignores=[]), "app.py", "exec"), namespace)
    return copy.deepcopy(namespace["INITIAL_STATE"])


@pytest.fixture(scope="module")
def state_battery() -> list:
    """Estados que ejercitan las cuatro lecturas enrutadas, a los dos lados del umbral de 90 mmHg."""
    battery = []
    for sbp in (72, 89, 90, 96, 118):
        for treatments in ({"nitroglycerin": True, "nitroglycerin_rate": 20.0},
                           {"niv": True, "niv_pressure_cmh2o": 10.0},
                           {"invasive_ventilation": True, "ventilator_peep_cmh2o": 8.0},
                           {}):
            state = _initial_state()
            state["observable"]["sbp"] = sbp
            state["observable"]["dbp"] = max(30, sbp - 35)
            state["treatments"].update(treatments)
            state["hidden"]["tissue_perfusion"] = 0.25
            battery.append(state)
    return battery


# == A · la interfaz ============================================================================================
def test_a1_la_vista_esta_apagada_por_omision_y_un_secret_no_la_enciende(monkeypatch):
    assert pv.mode({}) == pv.MODE_OFF == "off"
    for value in ("", "on", "1", "true", "sí", "shadow_compare", None):
        assert pv.mode({pv.SWITCH: value}) == pv.MODE_OFF, value
    for value in ("routed", "ROUTED", " Routed "):      # el mismo `strip().lower()` de `runtime_shadow.mode`
        assert pv.mode({pv.SWITCH: value}) == pv.MODE_ROUTED, value
    monkeypatch.delenv(pv.SWITCH, raising=False)
    assert pv.mode() == pv.MODE_OFF, "en un proceso limpio la vista está apagada"
    monkeypatch.setattr(pv, "_named_in_secrets", lambda name: True)
    assert pv.mode({pv.SWITCH: "routed"}) == pv.MODE_OFF, "un Secret del despliegue no puede encender la vista"


def test_a2_apagada_devuelve_el_mismo_objeto_que_el_estado_guarda(monkeypatch):
    """Identidad, no igualdad: con la vista apagada la interfaz no construye nada."""
    monkeypatch.delenv(pv.SWITCH, raising=False)
    state = {"observable": {"sbp": 10_000_001, "dbp": 61.5, "map": 72.25}, "sim_time": 10}
    for field in pv.FIELDS:
        for reader in (READER, "un.py::lector_no_enrutado"):
            assert pv.pressure_for(state, field, reader) is state["observable"][field]
            assert pv.required_pressure_for(state, field, reader) is state["observable"][field]


def test_a3_la_forma_obligatoria_levanta_el_mismo_keyerror(monkeypatch):
    monkeypatch.delenv(pv.SWITCH, raising=False)
    for environ in ({}, {pv.SWITCH: "routed"}):
        state = {"observable": {"dbp": 61}, "sim_time": 1}
        with pytest.raises(KeyError) as legacy:
            state["observable"]["sbp"]
        with pytest.raises(KeyError) as routed:
            pv.required_pressure_for(state, "sbp", READER, environ=environ)
        assert routed.value.args == legacy.value.args == ("sbp",)
        with pytest.raises(KeyError) as missing:
            pv.required_pressure_for({"sim_time": 1}, "sbp", READER, environ=environ)
        assert missing.value.args == ("observable",)


def test_a4_la_forma_con_omision_tiene_la_semantica_de_get(monkeypatch):
    monkeypatch.delenv(pv.SWITCH, raising=False)
    for environ in ({}, {pv.SWITCH: "routed"}):
        assert pv.pressure_for({"observable": {}}, "sbp", READER, 90, environ=environ) == 90
        assert pv.pressure_for({"observable": None}, "sbp", READER, 90, environ=environ) == 90
        assert pv.pressure_for({}, "sbp", READER, 90, environ=environ) == 90
        assert pv.pressure_for(None, "sbp", READER, 90, environ=environ) == 90
        assert pv.pressure_for({"observable": {"sbp": None}}, "sbp", READER, 90, environ=environ) is None


def test_a5_encendida_el_valor_es_el_mismo_y_lleva_su_motor_dentro():
    state = {"observable": {"sbp": 96, "map": 72.5}, "sim_time": 7}
    value = pv.pressure_for(state, "sbp", READER, environ={pv.SWITCH: "routed"})
    assert value == 96 and str(value) == "96" and repr(value) == "96" and f"{value}" == "96"
    assert isinstance(value, int) and value + 4 == 100 and type(value + 4) is int and int(value) == 96
    assert pv.engine_of(value) == pv.LEGACY_ENGINE == "LEGACY_FAMILY_ENGINE"
    assert pv.provenance_of(value) is None, "la procedencia heredada la deriva TD-227 del caso y de la orden"
    assert "única autoridad en tiempo de ejecución" in pv.says(value)
    floated = pv.pressure_for(state, "map", READER, environ={pv.SWITCH: "routed"})
    assert isinstance(floated, float) and floated == 72.5 and str(floated) == "72.5"
    import json
    assert json.dumps({"sbp": value, "map": floated}) == json.dumps({"sbp": 96, "map": 72.5})
    assert copy.deepcopy(value) == 96 and pv.engine_of(copy.deepcopy(value)) == pv.LEGACY_ENGINE


def test_a6_un_valor_que_no_puede_llevar_su_procedencia_se_devuelve_tal_cual():
    for value in (None, True, False, "94", {"sbp": 1}):
        assert pv.carry(value, engine=pv.LEGACY_ENGINE, field="sbp", reader=READER) is value
        assert pv.engine_of(value) is None and pv.provenance_of(value) is None and pv.says(value) is None
    with pytest.raises(pv.PressureViewError) as error:
        pv.carry(96, engine="UN_MOTOR_QUE_NO_EXISTE", field="sbp", reader=READER)
    assert "sbp" in str(error.value)


def test_a7_el_eje_de_procedencia_es_el_que_ya_existe_y_no_una_tercera_version():
    import test_physiology_provenance as provenance
    import test_case_trajectories as trajectories
    assert pv.LEGACY_ENGINE == provenance.LEGACY_ENGINE == trajectories.LEGACY
    for engine in pv.ENGINES:
        assert engine in provenance.ENGINES, engine
    assert dict(pv.PROVENANCE_OF_ENGINE) == {key: value for key, value in provenance.PROVENANCE_OF_ENGINE.items()
                                             if key in pv.ENGINES}
    for provenance_id in pv.PROVENANCE_OF_ENGINE.values():
        assert provenance_id in provenance.PROVENANCE, provenance_id
    import runtime_authority as authority
    assert pv.PROVENANCE_ANCHOR_KEY == authority.PROVENANCE_ANCHOR_KEY
    assert pv.FIELDS == authority.AUTHORITY_DOMAIN == ("sbp", "dbp", "map")
    import runtime_authority_session as session
    assert (pv.ANCHOR_TYPE, pv.STATE_AUTHORITY_OCCURRED) == (session.ANCHOR_TYPE, session.STATE_AUTHORITY_OCCURRED)


def test_a8_la_procedencia_del_estado_es_conservadora_y_falla_hacia_el_heredado():
    anchor = {"record_type": pv.ANCHOR_TYPE, "authority_state": pv.STATE_AUTHORITY_OCCURRED,
              "grant_id": "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3", "last_authority_minute": 20,
              "last_pressure": {"sbp": 96.0, "dbp": 61.0, "map": 72.666666667}}
    state = {"observable": {"sbp": 96, "dbp": 61, "map": 72.666666667}, "sim_time": 20,
             pv.PROVENANCE_ANCHOR_KEY: anchor}
    assert [pv.engine_of_state(state, field) for field in pv.FIELDS] == [pv.CERTIFIED_AUTHORITY] * 3
    assert pv.grant_of_state(state) == "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3"
    carried = pv.pressure_for(state, "sbp", READER, environ={pv.SWITCH: "routed"})
    assert carried == 96 and pv.engine_of(carried) == pv.CERTIFIED_AUTHORITY
    assert pv.provenance_of(carried) == "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE"
    for broken in ({**state, "sim_time": 21},                                        # otro minuto
                   {**state, "observable": {**state["observable"], "sbp": 95}},      # otro valor
                   {**state, pv.PROVENANCE_ANCHOR_KEY: {**anchor, "record_type": "otra cosa"}},
                   {**state, pv.PROVENANCE_ANCHOR_KEY: {**anchor, "authority_state": "NO_OCURRIO"}},
                   {**state, pv.PROVENANCE_ANCHOR_KEY: {**anchor, "grant_id": ""}},
                   {**state, pv.PROVENANCE_ANCHOR_KEY: {**anchor, "last_authority_minute": True}},
                   {**state, pv.PROVENANCE_ANCHOR_KEY: {**anchor, "last_pressure": {"sbp": None}}},
                   {**state, pv.PROVENANCE_ANCHOR_KEY: "no es un ancla"},
                   {**state, pv.PROVENANCE_ANCHOR_KEY: None}):
        assert pv.engine_of_state(broken, "sbp") == pv.LEGACY_ENGINE, broken.get(pv.PROVENANCE_ANCHOR_KEY)
    assert pv.anchor_of(object()) is None and pv.engine_of_state(object(), "sbp") == pv.LEGACY_ENGINE


# == B · el lote, derivado del orden ya publicado ===============================================================
@pytest.fixture(scope="module")
def published_order() -> list:
    import test_integration_cost_analysis as cost
    return cost.classification(cost.world())


def test_b1_el_lote_es_el_subconjunto_de_menor_riesgo_del_orden_publicado(published_order):
    """Las dos condiciones se vuelven a aplicar aquí, sobre las fuentes del COMMIT BASE, y dan los mismos cuatro.

    `TD-1950`: las fijaciones de texto salen del árbol del COMMIT BASE y no del de hoy. Pasar `ROOT` aquí hacía que
    esta medición «sobre el commit base» dependiera de los arneses de hoy: un `test_*.py` nuevo de otra línea
    --`test_transitional_retirement_analysis.py`-- fijó un literal dentro de
    `runtime_authority.py::AuthoritySite._reassertion`, el sitio salió de `N1_PANTALLA` y los 69 que el documento
    publica se leyeron 68. Medido en las dos direcciones: con las fijaciones del commit base son 69 y con las de hoy
    68, y la única diferencia es ese sitio.
    """
    import subprocess
    import test_integration_cost_analysis as cost
    import runtime_shadow as shadow
    import test_derived_documents_analysis as derived
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", BASE], cwd=str(ROOT),
                           capture_output=True, text=True).stdout.split()
    sources = {name: _base_source(name) for name in names
               if name.endswith(".py") and "/" not in name and not name.startswith("test_") and name != "conftest.py"}
    sealed = [name for group in cost.sealed_modules().values() for name in group]
    rows = cost.classification(cost.synthetic_world(sources, sealed=sealed,
                                                    screens=cost.screens_reach(sources),
                                                    pins=cost.text_pins(sources,
                                                                        derived.base_tree(BASE, str(ROOT)))))
    n1 = [row for row in rows if row["nivel"] == "N1_PANTALLA"]
    assert len(n1) == 69, "el documento publica 69 sitios en N1_PANTALLA en el commit base"
    lowest = [row["site"] for row in n1
              if row["dependientes"] == 0 and row["module"] not in set(shadow.LAYER_SOURCES)]
    assert tuple(lowest) == pv.BATCH_A and len(pv.BATCH_A) == 4
    assert pv.FIRST_BATCH == tuple(sorted(pv.BATCH_A + pv.BATCH_B))
    # FD-ROUTE2-02: el primer lote sigue entero dentro de los enrutados, y los enrutados son EXACTAMENTE el primer
    # lote más el segundo. Un lector enrutado que no esté en ninguno de los dos lotes sería un enrutado sin criterio.
    assert set(pv.FIRST_BATCH) <= set(pv.ROUTED_READERS)
    assert tuple(sorted(pv.ROUTED_READERS)) == tuple(sorted(pv.FIRST_BATCH + pv.SECOND_BATCH))
    # el grupo B es UNO y sale de la otra medición: el sitio de N1 con menos dependientes que un encuentro EJECUTA
    assert pv.BATCH_B == ("resuscitation_room.py::monitor_html",)
    ejecutados = {"resuscitation_room.py::monitor_html": 4, "encounter_generator.py::generate_encounter": 27}
    by_site = {row["site"]: row for row in n1}
    assert all(site in by_site for site in ejecutados), sorted(by_site)
    assert {site: by_site[site]["dependientes"] for site in ejecutados} == ejecutados
    assert min(ejecutados, key=lambda site: ejecutados[site]) == pv.BATCH_B[0]
    excluded = [row["site"] for row in n1 if row["dependientes"] == 0 and row["module"] in set(shadow.LAYER_SOURCES)]
    assert len(excluded) == 5 and all("runtime_authority" in site for site in excluded)


def test_b2_los_cuatro_sitios_no_tocan_persistencia_ni_sello_ni_un_byte_fijado(published_order):
    by_site = {row["site"]: row for row in published_order}
    for site in pv.FIRST_BATCH:
        row = by_site.get(site)
        if row is None:                 # ya no cuenta como sitio: sus lecturas pasan por la vista
            continue
        assert not row["sello"] and not row["persistencia"] and not row["bytes_fijados"], row
    assert set(pv.FIRST_BATCH) & {"app.py::learner_vitals_snapshot", "app.py::management_state_snapshot"} == set()


#: Las tres entradas de la vista por las que un lector pide un valor para sí mismo. `pressure_from` es la del
#: segundo lote (`FD-ROUTE2-09`): el valor sale de un mapa plano y el motor, del estado que llega por palabra clave.
VIEW_ENTRY_POINTS = ("pressure_for", "required_pressure_for", "pressure_from")


def _reader_literals(call, function):
    """Los nombres de lector que esta llamada pasa, resolviendo el `_reader = "..."` de su propia función.

    Un lector puede nombrarse con el literal en la llamada o guardándolo una vez en `_reader`, que es lo mismo
    siempre que la asignación esté DENTRO de la función que hace la llamada: el nombre sigue siendo suyo y una
    prueba lo sigue pudiendo leer sin ejecutar nada.
    """
    local = {}
    if isinstance(function, ast.FunctionDef):
        for node in ast.walk(function):
            if (isinstance(node, ast.Assign) and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name)
                    and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
                    and "::" in node.value.value):
                local[node.targets[0].id] = node.value.value
    out = []
    for argument in list(call.args) + [keyword.value for keyword in call.keywords]:
        if isinstance(argument, ast.Constant) and isinstance(argument.value, str) and "::" in argument.value:
            out.append(argument.value)
        elif isinstance(argument, ast.Name) and argument.id in local:
            out.append(local[argument.id])
    return out


def test_b3_cada_lector_enrutado_pide_el_valor_por_su_propio_nombre():
    """La misma guarda que `observable_view` tiene: los lectores enrutados son EXACTAMENTE las llamadas del árbol."""
    found: dict = {}
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in VIEW_ENTRY_POINTS):
                owner = node
                while owner in parents and not isinstance(owner, ast.FunctionDef):
                    owner = parents[owner]
                name = f"{path.name}::{owner.name if isinstance(owner, ast.FunctionDef) else '<module>'}"
                found.setdefault(name, []).append(_reader_literals(node, owner))
    assert sorted(found) == sorted(pv.ROUTED_READERS), sorted(found)
    for reader, calls in found.items():
        assert all(literal == [reader] for literal in calls), (reader, calls)


# == C · el comportamiento preservado, contra el commit base ====================================================
def test_c1_la_direccion_de_la_perfusion_es_la_misma_que_en_el_base(monkeypatch):
    before = _standalone(_base_source("app.py"), "_perfusion_response_direction")
    after = _standalone((ROOT / "app.py").read_text(encoding="utf-8"), "_perfusion_response_direction")
    events = []
    for first, second in ((90, 90), (90, 96), (96, 90), (90, 95), (90, 85), (90, 94), (None, 90), (90, None)):
        for extra in ({}, {"crt": 3}, {"extremities": "Cold"}, {"mental_status": "Alert"}):
            events.append({"state_before": {"observable": {"sbp": first, **extra}},
                           "state_after": {"observable": {"sbp": second, **extra}}})
    events += [{}, {"state_before": None, "state_after": None}, {"state_before": {}, "state_after": {}},
               {"state_before": {"observable": {}}, "state_after": {"observable": {}}}]
    for environ, value in (({}, None), ({pv.SWITCH: "routed"}, "routed")):
        if value is None:
            monkeypatch.delenv(pv.SWITCH, raising=False)
        else:
            monkeypatch.setenv(pv.SWITCH, value)
        for event in events:
            assert after(copy.deepcopy(event)) == before(copy.deepcopy(event)), (event, value)


def test_c2_las_tres_transiciones_dan_lo_mismo_que_en_el_base(state_battery, monkeypatch):
    """El módulo del base se ejecuta al lado del de hoy, con la misma semilla y la misma batería de estados."""
    import types
    import clinical_physiology as today
    base = types.ModuleType("clinical_physiology_base")
    base.__dict__["__name__"] = "clinical_physiology_base"
    exec(compile(_base_source("clinical_physiology.py"), "clinical_physiology.py", "exec"), base.__dict__)

    def run(module, state, call):
        name, args = call
        return module.invoke(name, (state, *args), {}, lambda: random.Random(4242), lambda minutes: f"+{minutes} min")

    calls = [("apply_natural_disease", (1,)), ("apply_natural_disease", (5,)),
             ("amiodarone_transition", (150.0, "IV")), ("amiodarone_transition", (200.0, "PO")),
             ("cardioversion_transition", (200,)), ("cardioversion_transition", (50,))]
    for environ, value in ((None, None), ("routed", "routed")):
        if value is None:
            monkeypatch.delenv(pv.SWITCH, raising=False)
        else:
            monkeypatch.setenv(pv.SWITCH, value)
        for state in state_battery:
            for call in calls:
                left, right = copy.deepcopy(state), copy.deepcopy(state)
                assert run(base, left, call) == run(today, right, call), (call, value)
                assert left == right, (call, value, state["observable"]["sbp"])
                for field in ("sbp", "dbp"):
                    assert type(right["observable"][field]) is int, (call, field, value)


def test_c3_la_bateria_ejercita_de_verdad_las_lecturas_enrutadas(state_battery):
    """Un control: si la batería no moviera ninguna presión, la prueba anterior no probaría nada."""
    import clinical_physiology as today
    moved = 0
    for state in state_battery:
        probe = copy.deepcopy(state)
        today.invoke("amiodarone_transition", (probe, 150.0, "IV"), {},
                     lambda: random.Random(4242), lambda minutes: f"+{minutes} min")
        moved += probe["observable"]["sbp"] != state["observable"]["sbp"]
    assert moved >= len(state_battery) // 2, moved


# == D · la comparación: el núcleo común al lado del motor heredado =============================================
def test_d1_una_comparacion_mal_formada_falla_cerrado_y_nombra_el_campo():
    controls = {
        "campo que no es del dominio": ("hr", 94, 94.5, READER, (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW)),
        "lector no enrutado": ("sbp", 94, 94.5, "un.py::cualquiera", (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW)),
        "valor heredado que no es un número": ("sbp", "94", 94.5, READER, (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW)),
        "valor del núcleo que no es un número": ("sbp", 94, None, READER, (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW)),
        "un booleano no es una presión": ("sbp", 94, True, READER, (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW)),
        "mezcla sin declarar": ("sbp", 94, 94.5, READER, ()),
        "sólo declara uno de los dos": ("sbp", 94, 94.5, READER, (pv.LEGACY_ENGINE,)),
        "declara un motor que no existe": ("sbp", 94, 94.5, READER,
                                           (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW, "UN_MOTOR")),
        "declara un motor del que no trae valor": ("sbp", 94, 94.5, READER,
                                                   (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW, pv.CERTIFIED_AUTHORITY)),
    }
    for why, (field, legacy, common, reader, declares) in controls.items():
        assert pv.comparison_problems(field, legacy, common, reader, declares), why
        with pytest.raises(pv.PressureViewError) as error:
            pv.compare(field, legacy, common, reader=reader, declares=declares)
        assert field in str(error.value), (why, str(error.value))


def test_d2_una_comparacion_bien_formada_sale_y_nunca_entrega_el_valor_del_nucleo():
    found = pv.compare("sbp", 94, 94.5, reader=READER)
    assert found["legacy"] == 94 and found["common"] == 94.5 and found["difference"] == 0.5
    assert found["agrees"] is False and found["certified"] is False
    assert found["shown_to_the_reader"] == pv.LEGACY_ENGINE
    assert found["engines"] == [pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW]
    assert pv.compare("sbp", 94, 94, reader=READER)["agrees"] is True


def test_d3_la_comparacion_medida_sobre_las_veinte_trayectorias_certificadas():
    """El material es el almacenado y verificado: ningún valor de aquí lo calcula esta capa."""
    import test_physiology_provenance as provenance
    stored = provenance.stored_set()
    rows = [pv.compare("sbp", point["room"]["sbp"], point["core"]["sbp"], reader=READER)
            for item in stored["items"].values() for point in item["room"]]
    assert len(rows) == 160 and len(stored["items"]) == 20
    agree = sum(1 for row in rows if row["agrees"])
    largest = max(abs(row["difference"]) for row in rows)
    assert 0 < largest < 20, largest
    assert all(row["shown_to_the_reader"] == pv.LEGACY_ENGINE for row in rows)
    assert agree < len(rows), "si los dos motores coincidieran siempre, no habría nada que comparar"
    # y la mezcla pasa por la compuerta que ya existe, declarando los dos motores
    readings = [provenance.reading("sbp", rows[0]["legacy"], provenance.LEGACY_ENGINE, reader=READER,
                                  case_id="gi_bleed_57m", order_class="reassessment"),
                provenance.reading("sbp_common_core", rows[0]["common"], provenance.COMMON_CORE_SHADOW,
                                   reader=READER)]
    shown = provenance.present("FD-ROUTE-01 · comparación", readings,
                               declares=[provenance.LEGACY_ENGINE, provenance.COMMON_CORE_SHADOW])
    assert shown["mixes_two_engines"] is True and shown["certified_fields"] == []
    with pytest.raises(provenance.ProvenanceError):
        provenance.present("sin declarar", readings)


# == E · las compuertas =========================================================================================
def test_e1_la_autoridad_del_nucleo_comun_sigue_apagada_y_se_lee():
    import runtime_shadow as shadow
    assert shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    import runtime_authority as authority
    gate = authority.gate(environ={}, unsupported=())
    assert gate.granted is False and len(gate.conditions) == 10


def test_e2_ningun_lector_puede_ver_el_valor_del_nucleo_comun():
    assert pv.COMMON_VIEW_READERS == frozenset()
    assert pv.UNROUTED_DOMAIN_READERS_REMAIN is True
    for reader in list(pv.ROUTED_READERS) + ["un.py::cualquiera"]:
        problems = pv.common_view_problems(reader)
        assert problems and "no_reader_is_allowed_the_common_view" in problems
        assert "unrouted_domain_readers_remain" in problems
    state = {"observable": {"sbp": 94}, "sim_time": 3, "development_authority_view": {"common": {"sbp": 200}}}
    for environ in ({}, {pv.SWITCH: "routed"}):
        assert pv.pressure_for(state, "sbp", READER, environ=environ) == 94


def test_e3_el_paquete_no_anade_ningun_modulo_raiz_y_el_conteo_sigue_en_353():
    import test_physiology_provenance as provenance
    # `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve de 353 a **364** --trajo los módulos
    # raíz de la otra línea al mismo árbol--. El número es compartido a propósito y lo mueve cualquier línea
    # que añada uno: lo que esta guarda protege, que SU paquete no añada ninguno, se comprueba igual.
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # *[2026-12-29, `TD-763`, FD-A7-19]* De **369** a **370**: lo movió `runtime_respiratory_view.py`, el módulo
    # raíz de producción que entró el 2026-12-29 con el lote de observables respiratorios, y este pin no se
    # actualizó con él. Medido, no supuesto: el censo cuenta los `*.py` de la raíz que NO empiezan por `test_`, y
    # ese archivo es el más nuevo de los 370 (`git log --diff-filter=A`). Lo que la prueba protege no cambia: que
    # ESTE paquete no añada ninguno. Era roja antes de este trabajo, en el árbol base y también en `01e61a07`.
    assert provenance.reader_census()["application_root_modules"] == 370
    assert not (ROOT / "physiology_view.py").exists()
    assert (ROOT / "physiology_view" / "__init__.py").is_file()
    import test_integration_cost_analysis as cost
    assert "physiology_view.py" not in cost.application_modules()


def test_e4_la_vista_no_importa_nada_del_repositorio_y_no_llama_a_ninguna_ia():
    source = (ROOT / "physiology_view" / "__init__.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
                for alias in node.names}
    imported |= {node.module.split(".")[0] for node in ast.walk(tree)
                 if isinstance(node, ast.ImportFrom) and node.module}
    assert imported <= {"__future__", "os", "types", "typing", "streamlit"}, imported
    assert not [name for name in imported if (ROOT / f"{name}.py").exists() or (ROOT / name).is_dir()], imported
    for forbidden in ("openai", "anthropic", "ai_interpreter", "requests", "httpx", "urllib"):
        assert forbidden not in source, forbidden
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name) and node.func.id in ("exec", "eval", "compile", "open")]


def test_e5_el_censo_de_la_capa_de_coste_ya_no_dice_cero_enrutados():
    import test_physiology_provenance as provenance
    census = provenance.reader_census()
    assert census["pressure_domain_routed_readers"] == len(pv.ROUTED_READERS) == 11
    assert census["mental_status"]["routed_readers"] == 5, "el patrón que ya existía no se tocó"


# == F · el lector ejecutado: el monitor de cabecera ============================================================
def test_f1_el_monitor_dibuja_exactamente_el_mismo_html_que_en_el_base(monkeypatch):
    """La NIBP que el residente ve, carácter por carácter, antes y después, con la vista apagada y encendida."""
    import resuscitation_room as today
    before = _standalone(_base_source("resuscitation_room.py"), "monitor_html",
                         {"escape": __import__("html").escape,
                          "MONITOR_WORDS_ES": today.MONITOR_WORDS_ES})
    observables = []
    for sbp, dbp in ((90, 54), (72, 40), (118, 70), (None, 54), (90, None), (None, None)):
        for pulse in (True, False):
            observables.append({"sbp": sbp, "dbp": dbp, "hr": 124, "spo2": 97, "respiratory_rate": 26,
                                "pulse_present": pulse, "rhythm": "Sinus rhythm"})
    observables.append({"hr": 124, "spo2": 97, "respiratory_rate": 26, "pulse_present": True})   # sin presión
    for environ, value in ((None, None), ("routed", "routed")):
        if value is None:
            monkeypatch.delenv(pv.SWITCH, raising=False)
        else:
            monkeypatch.setenv(pv.SWITCH, value)
        for observable in observables:
            for language in ("en", "es"):
                left = before(copy.deepcopy(observable), "+15 min", language=language)
                right = today.monitor_html(copy.deepcopy(observable), "+15 min", language=language)
                assert right == left, (observable, language, value)
    # Lo que el monitor dibuja de verdad con una presión presente, para que la igualdad no sea igualdad de vacíos.
    assert "90/54" in today.monitor_html({"sbp": 90, "dbp": 54, "pulse_present": True}, "+15 min")


def test_f2_un_lector_que_recibe_el_observable_no_puede_saber_de_que_motor_viene():
    """La limitación del primer lote, y cómo `FD-ROUTE2-09` la cerró: el estado llega por palabra clave.

    Lo que el primer lote declaraba sigue siendo cierto de un lector que recibe SÓLO el observable: con el
    observable no se puede saber de qué motor viene el valor. Lo que cambió es que los lectores de la pantalla ya
    no reciben sólo el observable: `monitor_html` y `_vitals_cells` aceptan el estado por un parámetro de sólo
    palabra clave que por omisión es `None`, de modo que SIN él se comportan como antes y CON él la procedencia se
    puede comprobar. Por eso `READERS_WITHOUT_THE_STATE` está vacío y lo que queda declarado es la presentación que
    ninguna firma arregla: la instantánea guardada dentro de un evento.
    """
    assert pv.READERS_WITHOUT_THE_STATE == frozenset()
    assert "app.py::_vitals_grid_html(variant='response')" in pv.PRESENTATIONS_WITHOUT_A_STATE
    anchor = {"record_type": pv.ANCHOR_TYPE, "authority_state": pv.STATE_AUTHORITY_OCCURRED, "grant_id": "G",
              "last_authority_minute": 20, "last_pressure": {"sbp": 96.0}}
    state = {"observable": {"sbp": 96}, "sim_time": 20, pv.PROVENANCE_ANCHOR_KEY: anchor}
    assert pv.engine_of_state(state, "sbp") == pv.CERTIFIED_AUTHORITY           # con el estado, sí lo sabe
    assert pv.engine_of_state({"observable": state["observable"]}, "sbp") == pv.LEGACY_ENGINE   # con el observable, no
    carried = pv.pressure_for({"observable": state["observable"]}, "sbp",
                              "resuscitation_room.py::monitor_html", environ={pv.SWITCH: "routed"})
    assert pv.engine_of(carried) == pv.LEGACY_ENGINE
    # Y con el estado, el mismo lector sí lo sabe: es el cambio de firma de `FD-ROUTE2-09`, en los dos sentidos.
    sin_estado = pv.pressure_from(state["observable"], "sbp", "resuscitation_room.py::monitor_html",
                                  environ={pv.SWITCH: "routed"})
    con_estado = pv.pressure_from(state["observable"], "sbp", "resuscitation_room.py::monitor_html",
                                  state=state, environ={pv.SWITCH: "routed"})
    assert pv.engine_of(sin_estado) is None and pv.engine_of(con_estado) == pv.CERTIFIED_AUTHORITY
    assert int(sin_estado) == int(con_estado) == 96
