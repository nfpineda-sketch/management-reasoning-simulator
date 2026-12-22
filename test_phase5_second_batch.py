"""FD-ROUTE2-04: EL SEGUNDO LOTE DE ENRUTADO, con el comportamiento preservado contra el commit base.

QUÉ SE PRUEBA AQUÍ, y nada se declara sin medirlo:

* que el lote es **el que el cruce elige**: `physiology_view.SECOND_BATCH` tiene que ser, exactamente, el prefijo
  elegible del orden que `test_routing_priority.crossing()` deriva sobre el commit base —el mismo árbol sobre el
  que se midió la frecuencia—, y no el orden anterior ni una selección a gusto;
* que cada lector enrutado da, **función por función**, exactamente lo que daba en el commit base, sobre la misma
  batería de entradas, con el interruptor de la vista **apagado y encendido**;
* que el **cambio de firma** de `FD-ROUTE2-09` está probado en los dos sentidos: sin el estado el lector se
  comporta como antes y no afirma ninguna procedencia; con el estado la afirma, y sólo cuando puede comprobarla;
* que los **literales que una prueba fija** dentro de esos lectores siguen ahí, byte por byte, después de enrutar.

No hay aquí fisiología nueva, ninguna autoridad ampliada, ninguna pantalla cambiada con el interruptor apagado y
ninguna llamada de IA.
"""
from __future__ import annotations

import ast
import builtins
import copy
import pathlib
import re
import subprocess
from types import SimpleNamespace

import pytest

import physiology_view as pv
import test_routing_priority as priority

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "86ba95f"
SWITCH_STATES = ((None, "apagada"), (pv.MODE_ROUTED, "encendida"))


def _outcome(function, *arguments, **named):
    """Lo que esta función devuelve, o el nombre y el mensaje de lo que levanta: las dos cosas son el contrato."""
    try:
        return function(*arguments, **named)
    except Exception as error:                   # el mismo error, con la misma clave, tiene que seguir siendo él
        return f"{type(error).__name__}:{error}"


def _base_source(name: str) -> str:
    """La fuente de un módulo en el commit base. Sin red y sin tocar el árbol: `git show`."""
    done = subprocess.run(["git", "show", f"{BASE}:{name}"], cwd=str(ROOT), capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


def _externals(node, top) -> set:
    """Los nombres del módulo que esta función usa y no define: su cierre de dependencias de primer nivel."""
    used, local = set(), {a.arg for a in list(node.args.args) + list(node.args.kwonlyargs)}
    for child in ast.walk(node):
        if isinstance(child, ast.Name):
            (used if isinstance(child.ctx, ast.Load) else local).add(child.id)
        if isinstance(child, ast.Lambda):
            local |= {a.arg for a in child.args.args}
        if isinstance(child, (ast.Import, ast.ImportFrom)):
            local |= {(a.asname or a.name).split(".")[0] for a in child.names}
    return {name for name in used - local if name in top and not hasattr(builtins, name)}


def _closure(source: str, *functions: str) -> list:
    """Las definiciones de esas funciones MÁS todas las del módulo que necesitan, hasta el punto fijo."""
    tree = ast.parse(source)
    defined = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    wanted, frontier = set(functions), list(functions)
    while frontier:
        name = frontier.pop()
        assert name in defined, name
        for dependency in _externals(defined[name], set(defined)):
            if dependency not in wanted:
                wanted.add(dependency)
                frontier.append(dependency)
    return [defined[name] for name in defined if name in wanted]


def _namespace(source: str, *functions: str, extra: dict | None = None) -> dict:
    """Esas funciones compiladas desde su propia fuente, sin importar el módulo que las contiene."""
    namespace: dict = {"re": re, **(extra or {})}
    exec(compile(ast.Module(body=_closure(source, *functions), type_ignores=[]), "<lote-2>", "exec"), namespace)
    return namespace


# == A · el lote es el que el cruce elige =======================================================================
@pytest.fixture(scope="module")
def table():
    return priority.measured()


def test_a1_el_lote_es_exactamente_el_prefijo_elegible_del_cruce(table):
    """No es el orden anterior ni una selección: sale de cruzar las cinco columnas sobre el commit base."""
    assert tuple(table["eligible"]) == pv.SECOND_BATCH
    assert table["base_commit"].startswith(BASE)
    assert table["sites"] == 118 and table["executed"] == 19


def test_a2_los_seis_son_todos_los_ejecutados_fuera_de_la_persistencia_y_del_sello(table):
    """El lote no es una selección DENTRO de lo ejecutado: es todo lo ejecutado que este ciclo puede tocar."""
    executed = priority.executed(table["rows"])
    assert len(executed) == 19
    out = [row["site"] for row in executed if row["coste_de_integracion"] in priority.OUT_OF_SCOPE]
    within = [row["site"] for row in executed if row["coste_de_integracion"] in priority.ELIGIBLE_TIERS]
    assert len(out) == 13 and sorted(within) == sorted(pv.SECOND_BATCH)
    # Y los que quedan fuera están donde la medición de coste ya los había puesto, no donde este ciclo los movió.
    assert {"app.py::learner_vitals_snapshot", "app.py::management_state_snapshot"} <= set(out)
    assert len([site for site in out if site.startswith("family_engine.py::")]) == 6


def test_a3_el_mandato_pone_al_final_lo_que_ningun_encuentro_ejecuta(table):
    """La primera clave del orden es la frecuencia, y se comprueba que de verdad parte la tabla en dos."""
    calls = [row["frecuencia_de_ejecucion"]["llamadas"] for row in table["rows"]]
    assert calls[: table["executed"]] == [value for value in calls if value > 0]
    assert set(calls[table["executed"]:]) == {0}
    assert "ningún encuentro utiliza" in priority.NOT_A_PRIORITY


def test_a4_despues_de_este_lote_no_queda_ningun_sitio_ejecutado_elegible():
    """Sobre el árbol de HOY: el lote agotó lo elegible, así que el siguiente exige una decisión docente."""
    rows = priority.crossing()
    assert priority.second_batch(rows, pv.ROUTED_READERS) == ()
    remaining = priority.executed(rows)
    assert remaining and all(row["coste_de_integracion"] in priority.OUT_OF_SCOPE for row in remaining)


# == B · el comportamiento preservado, función por función ======================================================
def _vitals_snapshots() -> list:
    out = []
    for sbp, dbp, mapv in ((100, 60, 73), (72, 40, 51), (None, None, None), (118, None, None), (None, 70, None)):
        for pulse in (True, False):
            out.append({"sim_time_min": 5, "pulse_present": pulse, "sbp": sbp, "dbp": dbp, "map": mapv,
                        "hr": 124, "rhythm": "Sinus rhythm", "spo2": 94, "respiratory_support": "Room air",
                        "respiratory_rate": 22, "work_of_breathing": "Mildly increased", "crt": 4,
                        "extremities": "Cool", "mental_status": "Alert"})
    out.append({"sim_time_min": 0, "pulse_present": True})                     # una instantánea sin presión
    return out


@pytest.mark.parametrize("value,label", SWITCH_STATES)
def test_b1_las_celdas_de_constantes_son_las_mismas_que_en_el_base(monkeypatch, value, label):
    """El sitio MÁS ejecutado del censo: 107 llamadas en dos encuentros. Celda por celda, en los dos idiomas."""
    before = _namespace(_base_source("app.py"), "_vitals_cells")["_vitals_cells"]
    today = _namespace((ROOT / "app.py").read_text(encoding="utf-8"), "_vitals_cells")["_vitals_cells"]
    if value is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, value)
    for snapshot in _vitals_snapshots():
        for language in ("en", "es"):
            left = before(copy.deepcopy(snapshot), language)
            assert today(copy.deepcopy(snapshot), language) == left, (snapshot, language, label)
            # Y con el estado por palabra clave: el valor no cambia, que es lo que `FD-ROUTE2-09` promete.
            state = {"observable": dict(snapshot), "sim_time": snapshot.get("sim_time_min", 0)}
            assert today(copy.deepcopy(snapshot), language, state=state) == left, (snapshot, language, label)
    assert "100/60 · MAP 73" in dict(today(_vitals_snapshots()[0], "en"))["BP · MAP"]


@pytest.mark.parametrize("value,label", SWITCH_STATES)
def test_b2_la_linea_de_estado_de_la_traza_es_la_misma_que_en_el_base(monkeypatch, value, label):
    before = _namespace(_base_source("app.py"), "_trace_state_text")["_trace_state_text"]
    today = _namespace((ROOT / "app.py").read_text(encoding="utf-8"), "_trace_state_text")["_trace_state_text"]
    if value is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, value)
    states = [None, {}, {"observable": {}}, {"observable": None}]
    for snapshot in _vitals_snapshots():
        states.append({"observable": dict(snapshot), "treatments": {"oxygen": True}})
    for state in states:
        left = _outcome(before, copy.deepcopy(state))
        assert _outcome(today, copy.deepcopy(state)) == left, (state, label)
    assert "BP 100/60" in today({"observable": _vitals_snapshots()[0]})


@pytest.mark.parametrize("value,label", SWITCH_STATES)
def test_b3_la_respuesta_observada_de_la_traza_es_la_misma_que_en_el_base(monkeypatch, value, label):
    before = _namespace(_base_source("app.py"), "_trace_observable_delta")["_trace_observable_delta"]
    today = _namespace((ROOT / "app.py").read_text(encoding="utf-8"),
                       "_trace_observable_delta")["_trace_observable_delta"]
    if value is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, value)
    snapshots = _vitals_snapshots()
    pairs = [(None, None), ({}, {}), ({"observable": {}}, None)]
    for index, snapshot in enumerate(snapshots):
        other = snapshots[(index + 1) % len(snapshots)]
        pairs.append(({"observable": dict(snapshot)}, {"observable": dict(other)}))
    reasonings = (None, {}, {"reassessment_target": "perfusion"}, {"reassessment_target": "blood pressure"},
                  {"reassessment_target": "MAP and heart rate"})
    for first, second in pairs:
        for reasoning in reasonings:
            left = _outcome(before, copy.deepcopy(first), copy.deepcopy(second), copy.deepcopy(reasoning))
            right = _outcome(today, copy.deepcopy(first), copy.deepcopy(second), copy.deepcopy(reasoning))
            assert right == left, (first, second, reasoning, label)
    moved = today({"observable": {"sbp": 90, "dbp": 50}}, {"observable": {"sbp": 110, "dbp": 70}},
                  {"reassessment_target": "blood pressure"})
    assert ("BP", "90/50", "110/70") in moved


@pytest.mark.parametrize("value,label", SWITCH_STATES)
def test_b4_el_modelo_de_comparacion_de_la_trayectoria_es_el_mismo_que_en_el_base(monkeypatch, value, label):
    before = _namespace(_base_source("app.py"), "_trajectory_expert_model")["_trajectory_expert_model"]
    today = _namespace((ROOT / "app.py").read_text(encoding="utf-8"),
                       "_trajectory_expert_model")["_trajectory_expert_model"]
    if value is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, value)
    events = [None, {}, {"state_before": {}, "state_after": {}}]
    for snapshot in _vitals_snapshots():
        events.append({"state_before": {"case_id": "PS001", "observable": dict(snapshot), "sim_time": 5,
                                        "treatments": {}},
                       "state_after": {"case_id": "PS001", "observable": dict(snapshot), "sim_time": 10,
                                       "treatments": {}},
                       "reasoning": {"reassessment_target": "perfusion"}, "kind": "order",
                       "text": "Give 500 mL of normal saline now.", "time": "+5 min"})
    for event in events:
        for prompt in ({}, {"decision": 1}):
            left = _outcome(before, dict(prompt), copy.deepcopy(event))
            assert _outcome(today, dict(prompt), copy.deepcopy(event)) == left, (event, prompt, label)


@pytest.mark.parametrize("value,label", SWITCH_STATES)
def test_b5_la_frase_de_la_respuesta_del_paciente_es_la_misma_que_en_el_base(monkeypatch, value, label):
    """Y el `KeyError` del subíndice sigue siendo el mismo: un estado sin presión lo levantaba y lo levanta."""
    if value is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, value)
    cases = []
    for snapshot in _vitals_snapshots():
        observable = {**snapshot, "work_of_breathing": "Mildly increased", "extremities": "Cool",
                      "mental_status": "Alert"}
        for burden in (0.0, 0.4):
            cases.append({"case_id": "PS001", "sim_time": 5, "observable": observable,
                          "hidden": {"cardiac_arrest": False, "primary_respiratory_burden": burden,
                                     "pulmonary_congestion": 0.2, "effective_volume": 0.5},
                          "treatments": {"oxygen": False, "niv": False, "invasive_ventilation": False}})
    for state in cases:
        left = _call_update(_base_source("app.py"), state)
        right = _call_update((ROOT / "app.py").read_text(encoding="utf-8"), state)
        assert right == left, (state["observable"].get("sbp"), label)


def _call_update(source: str, state: dict):
    """`format_clinical_update` suelta, con su sesión sintética. Devuelve el texto o el nombre de la excepción."""
    session = SimpleNamespace(state=copy.deepcopy(state), events=[])
    namespace = _namespace(source, "format_clinical_update",
                           extra={"st": SimpleNamespace(session_state=session)})
    try:
        return namespace["format_clinical_update"]()
    except Exception as error:                       # el mismo error, con la misma clave, es parte del contrato
        return f"{type(error).__name__}:{error}"


@pytest.mark.parametrize("value,label", SWITCH_STATES)
def test_b6_la_pam_de_arribo_del_motor_de_casos_generados_es_la_misma_que_en_el_base(monkeypatch, value, label):
    """El único sitio de `N1_PANTALLA` que un encuentro ejecuta y que el primer lote no enrutó."""
    import encounter_generator as today
    if value is None:
        monkeypatch.delenv(pv.SWITCH, raising=False)
    else:
        monkeypatch.setenv(pv.SWITCH, value)
    base: dict = {}
    exec(compile(_base_source("encounter_generator.py"), "encounter_generator.py", "exec"), base)
    checked = 0
    for challenge in today.SUPPORTED_CHALLENGES:
        for profile in sorted(today.PROFILES) + [None]:
            for seed in (1, 17, 123456789):
                left = _outcome(base["generate_encounter"], challenge, _initial_state(), seed=seed,
                                profile_id=profile)
                right = _outcome(today.generate_encounter, challenge, _initial_state(), seed=seed,
                                 profile_id=profile)
                assert right == left, (challenge, profile, seed, label)
                if isinstance(right, dict):
                    assert isinstance(right["state"]["hidden"]["effective_map"], float)
                    checked += 1
    # 27 de 36 producen un encuentro: sin perfil, el camino sin IA configurada levanta su propio error, y que
    # levante EL MISMO error es parte de lo que se compara (`_outcome`). Ninguna llamada de IA sale de aquí.
    assert checked == len(today.SUPPORTED_CHALLENGES) * len(today.PROFILES) * 3 == 27, checked


def _initial_state() -> dict:
    """El estado prístino de PS001 tal como la aplicación lo declara, leído de su fuente y sin importarla."""
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "INITIAL_STATE"
                                                for target in node.targets):
            return copy.deepcopy(ast.literal_eval(node.value))
    raise AssertionError("La aplicación tiene que exponer su estado prístino de PS001.")


# == C · el cambio de firma, en los dos sentidos ================================================================
def _anchored(sbp: float, minute: int = 20) -> dict:
    anchor = {"record_type": pv.ANCHOR_TYPE, "authority_state": pv.STATE_AUTHORITY_OCCURRED, "grant_id": "G-1",
              "last_authority_minute": minute, "last_pressure": {"sbp": sbp, "dbp": 62.0, "map": 73.0}}
    return {"observable": {"sbp": sbp, "dbp": 62.0, "map": 73.0}, "sim_time": minute,
            pv.PROVENANCE_ANCHOR_KEY: anchor}


def test_c1_sin_el_estado_el_lector_no_afirma_ninguna_procedencia(monkeypatch):
    monkeypatch.setenv(pv.SWITCH, pv.MODE_ROUTED)
    state = _anchored(96.0)
    for reader in ("resuscitation_room.py::monitor_html", "app.py::_vitals_cells"):
        alone = pv.pressure_from(state["observable"], "sbp", reader)
        assert pv.engine_of(alone) is None and float(alone) == 96.0
        assert pv.mark_of(alone) == ""


def test_c2_con_el_estado_la_afirma_y_solo_cuando_puede_comprobarla(monkeypatch):
    monkeypatch.setenv(pv.SWITCH, pv.MODE_ROUTED)
    state = _anchored(96.0)
    reader = "app.py::_vitals_cells"
    carried = pv.pressure_from(state["observable"], "sbp", reader, state=state)
    assert pv.engine_of(carried) == pv.CERTIFIED_AUTHORITY and float(carried) == 96.0
    # Una instantánea que NO es el estado de ahora no recibe ninguna procedencia: no se afirma lo que no se sabe.
    assert pv.engine_of(pv.pressure_from({"sbp": 90.0}, "sbp", reader, state=state)) is None
    # Y la `map` que la pantalla muestra la DERIVA la aplicación: si no coincide con la del estado, tampoco.
    assert pv.engine_of(pv.pressure_from({"map": 74}, "map", reader, state=state)) is None
    assert pv.engine_of(pv.pressure_from({"map": 73.0}, "map", reader, state=state)) == pv.CERTIFIED_AUTHORITY


def test_c3_la_firma_nueva_es_de_solo_palabra_clave_y_por_omision_none():
    """El cambio mínimo: `state` no se puede pasar por posición, así que ninguna llamada existente cambia."""
    import inspect
    import resuscitation_room
    source = (ROOT / "app.py").read_text(encoding="utf-8")
    monitor = inspect.signature(resuscitation_room.monitor_html).parameters["state"]
    assert monitor.kind is inspect.Parameter.KEYWORD_ONLY and monitor.default is None
    for name in ("_vitals_cells", "_vitals_grid_html"):
        node = [item for item in ast.parse(source).body
                if isinstance(item, ast.FunctionDef) and item.name == name][0]
        assert [a.arg for a in node.args.kwonlyargs] == ["state"]
        assert all(isinstance(value, ast.Constant) and value.value is None for value in node.args.kw_defaults)
    # Y el panel de la RESPUESTA sigue sin pasar ninguno, porque no tiene ninguno que pasar.
    assert '_vitals_grid_html(snapshot, variant="response")' in source
    assert '_vitals_grid_html(snapshot, variant="live", state=_state)' in source


def test_c4_la_limitacion_que_ninguna_firma_arregla_queda_declarada():
    assert pv.READERS_WITHOUT_THE_STATE == frozenset()
    assert list(pv.PRESENTATIONS_WITHOUT_A_STATE) == ["app.py::_vitals_grid_html(variant='response')"]
    assert "N3_PERSISTENCIA" in pv.PRESENTATIONS_WITHOUT_A_STATE["app.py::_vitals_grid_html(variant='response')"]


# == D · los literales fijados siguen donde estaban =============================================================
def test_d1_cada_literal_fijado_dentro_de_un_lector_enrutado_sigue_byte_por_byte():
    """Lo que `N2_BYTES_FIJADOS` protegía: medido, no prometido, después de enrutar."""
    literals = priority.pinned_literals()
    sources = {name: (ROOT / name).read_text(encoding="utf-8")
               for name in {site.split("::", 1)[0] for site in pv.SECOND_BATCH}}
    checked = 0
    for site in pv.SECOND_BATCH:
        module, function = site.split("::", 1)
        for literal in literals.get(site, []):
            assert literal in sources[module], (site, literal)
            index = sources[module].find(literal)
            line = sources[module].count("\n", 0, index) + 1
            tree = ast.parse(sources[module])
            owner = __import__("test_integration_cost_analysis")._owner(
                __import__("test_integration_cost_analysis")._definitions(tree), line)
            assert owner == function, (site, literal, owner)
            checked += 1
    assert checked >= 7, checked


def test_d2_la_tabla_no_tenia_ningun_literal_fijado_que_fuera_una_lectura_en_un_sitio_ejecutado(table):
    moves = [row["site"] for row in priority.executed(table["rows"])
             if row["literales_fijados"]["enrutar_mueve_un_literal_fijado"]]
    assert moves == []
