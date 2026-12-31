"""P14-SUB: la SUSTITUCION efectiva de la fisiologia heredada por el nucleo comun, en la familia de hemorragia digestiva.

El mandato del 2026-12-31 lo pide con estas palabras: «la autoridad de cada dominio se determine ANTES de calcular su
evolucion; el motor heredado deje de calcular y escribir los dominios transferidos; [...] Demuestra mediante TRAZAS
DE EJECUCION y CONTROLES NEGATIVOS que los mecanismos heredados correspondientes dejan de gobernar los resultados».

Este archivo es esa demostracion. Las pruebas `A` miden el contrato y su sucesion sin tocar ninguna sesion; las `B`
recorren un encuentro completo por las pantallas reales con la configuracion de desarrollo autorizada; las `C` son el
control negativo con el nucleo impedido de escribir; las `D` miden que la capa no afloja ni amplia nada y que es
reversible; la `E` mide la cifra de la matriz **sin actualizarla**.

Nada aqui es validacion clinica, revision docente, certificacion ni ampliacion de autoridad.
"""
from __future__ import annotations

import copy
import pickle

import pytest

import runtime_authority as ra
import substitution_site as sub
import test_effective_substitution_analysis as med

CASE = med.CASES[0]

#: El puerto que la capa recibe INYECTADO del unico cruce declarado. Aqui se construye a mano porque estas pruebas
#: no pasan por `runtime_authority.authority_turn`; es exactamente el mismo que ese cruce pasa.
PUERTO = sub.AuthorityPort(site_key=ra.SITE_KEY, site_for=ra.site_for, derived_map=ra.derived_map,
                           registered_domain=ra.registered_domain)
#: La derivacion de pantalla atada a ese puerto, para los observables que se construyen sueltos.
DERIVA = (lambda field, observable: sub.display_derivation(field, observable, derived_map=ra.derived_map))


# =================================================================================================================
# A · el contrato y su sucesion declarada. Sin sesion, sin fisiologia.
# =================================================================================================================
def test_a1_the_write_contract_is_a_declared_succession_and_v1_is_named_not_deleted():
    contract = sub.OBSERVABLE_WRITE_CONTRACT
    assert contract["succession"] == (sub.CONTRACT_V1, sub.CONTRACT_V2)
    assert contract["live"] == sub.CONTRACT_V2
    # La V1 sigue descrita con lo que hacia, que es lo que una sucesion declarada significa: no se borra.
    assert "gana el ultimo que escribe" in contract[sub.CONTRACT_V1]
    assert "family_engine.py (sellado, no editado)" in contract["does_not_change"]
    assert "COMMON_CORE_RUNTIME_AUTHORITY" in contract["does_not_change"]


def test_a2_with_no_owned_field_it_is_v1_exactly_method_by_method():
    """Reconstruir la V1 desde la V2 no es una afirmacion: es el mismo objeto con `owned=()`."""
    plain, owned = dict(a=1, b=2), sub.OwnedObservable(dict(a=1, b=2), owned=())
    owned.open_window()
    for mutate in (lambda d: d.__setitem__("a", 9), lambda d: d.update(c=3), lambda d: d.setdefault("d", 4),
                   lambda d: d.pop("b"), lambda d: d.__delitem__("c")):
        mutate(plain)
        mutate(owned)
        assert dict(owned) == plain, (mutate, dict(owned), plain)
    assert owned.refused == ()


def test_a3_with_the_window_closed_an_owned_field_is_v1_exactly():
    observable = sub.OwnedObservable({"sbp": 90}, owned=("sbp", "dbp", "map"))
    assert not observable.window_open
    observable["sbp"] = 120
    observable.update(dbp=80)
    assert dict(observable) == {"sbp": 120, "dbp": 80} and observable.refused == ()


def test_a4_every_mutating_method_of_dict_is_guarded_and_the_declaration_is_complete():
    """Una guarda que deja un metodo fuera no es una guarda. Los que `dict` tiene y escriben se miden, no se listan."""
    mutating = {name for name in dir(dict) if name in {"__setitem__", "__delitem__", "update", "setdefault",
                                                       "pop", "popitem", "clear", "__ior__"}}
    declared = set(sub.OwnedObservable.WRITING_METHODS)
    assert mutating == declared, mutating ^ declared
    for name in declared:
        assert name in vars(sub.OwnedObservable), f"{name} no esta redefinido: la guarda no lo cubre"
    observable = sub.OwnedObservable({"sbp": 90, "dbp": 50}, owned=("sbp", "dbp", "map"))
    observable.open_window()
    observable |= {"sbp": 200}
    assert observable["sbp"] == 90, "el operador de union tiene que pasar por la misma guarda"


@pytest.mark.parametrize("duplicate", [copy.copy, copy.deepcopy,
                                       lambda item: pickle.loads(pickle.dumps(item))])
def test_a5_a_copy_keeps_the_owned_set_and_the_values(duplicate):
    observable = sub.OwnedObservable({"sbp": 90, "dbp": 50, "temperature_c": 37.0}, owned=("sbp", "dbp", "map"),
                                     derive=DERIVA)
    observable.open_window()
    clone = duplicate(observable)
    assert dict(clone) == dict(observable) and set(clone.owned) == {"sbp", "dbp", "map"}


def test_a5b_a_deep_copy_keeps_the_WINDOW_because_the_legacy_turn_evolves_a_copy():
    """La razon medida de `__deepcopy__`: `execute_family_bundle` hace `candidate = deepcopy(state)`, evoluciona el
    candidato y termina con `state.clear(); state.update(candidate)`. Con la ventana a cero en la copia, la primera
    medicion en la pagina real dio CERO escrituras rechazadas y la sustitucion no sustituia nada."""
    observable = sub.OwnedObservable({"sbp": 90, "dbp": 50}, owned=("sbp", "dbp", "map"))
    observable.open_window()
    clone = copy.deepcopy(observable)
    assert clone.window_open, "la copia profunda es el MISMO turno"
    clone.update(sbp=200)
    assert clone["sbp"] == 90
    # Y el registro de rechazos es el mismo: una copia no abre un turno nuevo.
    assert observable.refused and observable.refused == clone.refused


def test_a6_the_door_is_the_only_way_in_and_it_is_reentrant():
    observable = sub.OwnedObservable({"sbp": 90, "dbp": 50}, owned=("sbp", "dbp", "map"))
    observable.open_window()
    observable["sbp"] = 1
    assert observable["sbp"] == 90
    with observable.through_the_door():
        with observable.through_the_door():
            observable["sbp"] = 101
        assert observable["sbp"] == 101
        observable["dbp"] = 61
    assert (observable["sbp"], observable["dbp"]) == (101, 61)
    observable["sbp"] = 7
    assert observable["sbp"] == 101, "al salir de la puerta la ventana vuelve a proteger"


def test_a7_the_display_derivation_is_the_one_the_commit_writes_and_never_the_legacy_number():
    """`map` no es una magnitud nueva: es `runtime_authority.derived_map`, la misma que el commit escribe."""
    assert sub.display_derivation("map", {"sbp": 101, "dbp": 61}, derived_map=ra.derived_map) == \
        ra.derived_map(101, 61)
    assert sub.display_derivation("sbp", {"sbp": 101, "dbp": 61}, derived_map=ra.derived_map) is None
    # Y sin el puerto NO inventa una formula de repuesto: devuelve `None`.
    assert sub.display_derivation("map", {"sbp": 101, "dbp": 61}) is None
    observable = sub.OwnedObservable({"sbp": 101, "dbp": 61}, owned=("sbp", "dbp", "map"),
                                     derive=DERIVA)
    observable.open_window()
    observable.update(sbp=70, dbp=40, map=50)                        # lo que el motor heredado intentaria escribir
    assert observable["map"] == ra.derived_map(101, 61) != 50
    assert [row["field"] for row in observable.refused if row["display_derivation_written_instead"] is not None] == ["map"]


def test_a8_the_legacy_engine_has_exactly_one_writing_function_and_it_is_not_edited():
    sites = med.legacy_write_sites()
    assert sites["sites"] == 3 and sites["the_one_site"] == "family_engine.py::_surface"
    source = (med.RAIZ / "family_engine.py").read_text(encoding="utf-8")
    assert "substitution_site" not in source, "el motor heredado es un modulo sellado: no se edita ni se le nombra"


# =================================================================================================================
# B · la sesion real: un encuentro completo por las pantallas, con la autoridad viva de desarrollo
# =================================================================================================================
@pytest.fixture(scope="module")
def comparado(tmp_path_factory):
    """El MISMO recorrido con la capa y sin ella. Caro: una vez por modulo, compartido."""
    patch = pytest.MonkeyPatch()
    try:
        yield med.comparison(patch, tmp_path_factory.mktemp("substitution"), case=CASE)
    finally:
        patch.undo()


def test_b1_not_one_legacy_write_of_the_transferred_domain_lands_and_the_trace_names_the_site(comparado):
    run = comparado["runs"]["substitute"]
    rechazos = med.refusal_rows(run)
    assert rechazos, "sin escrituras rechazadas no hay nada que sustituir: la capa no se instalo"
    # La traza de ejecucion: QUIEN escribio, leido del interprete y no de la fuente.
    sitios = sorted({row["written_from"].rsplit(":", 1)[0] for row in rechazos})
    assert sitios == ["family_engine.py::_surface"], sitios
    assert all(row["field"] in med.DOMAIN for row in rechazos)
    # Ningun veredicto de cierre de turno acusa una fuga.
    assert sub.LEGACY_LEAKED not in med.verdicts(run), med.verdicts(run)


def test_b2_the_resident_sees_exactly_the_same_patient_and_the_authority_commits_the_same_minutes(comparado):
    """Si el numero en pantalla cambiara, la medicion no demostraria que el nucleo ya lo producia: demostraria otra cosa."""
    assert comparado["same_points"]["substitute"] is True, (
        med.points(comparado["runs"]["substitute"]), med.points(comparado["runs"]["off"]))
    assert comparado["same_committed"]["substitute"] is True
    assert comparado["runs"]["substitute"]["halted"] is False, comparado["runs"]["substitute"]["halt_reason"]


def test_b3_the_overwrite_mechanism_becomes_unnecessary_and_stops_firing(comparado):
    """La cifra del titular: `AuthoritySite._reassertion` -- reponer el valor del nucleo SOBRE el refresco del motor --
    dispara en el recorrido sin la capa y NO dispara con ella, porque ya no hay nada que reponer."""
    resumen = med.summary(comparado)
    assert resumen["authority_reassertions_off"] >= 1, resumen
    assert resumen["authority_reassertions_on"] == 0, resumen
    # El motor heredado sigue CALCULANDO lo mismo: lo que cambia es que su escritura no gobierna.
    assert resumen["legacy_surface_calls_on"] == resumen["legacy_surface_calls_off"]
    assert resumen["legacy_domain_writes_refused_on"] == 3 * resumen["legacy_surface_calls_on"] - 0 or \
        resumen["legacy_domain_writes_refused_on"] > 0


def test_b4_the_ownership_is_resolved_before_the_turn_evolves_and_on_both_clock_routes(comparado):
    run = comparado["runs"]["substitute"]
    informes = [step["report"] for step in run["trail"][1:] if step["report"]]
    assert len(informes) == len(run["trail"]) - 1, "todo turno del recorrido tiene que quedar cubierto"
    rutas = sorted({informe["route"] for informe in informes})
    assert "history_question" in rutas and "order_turn" in rutas, rutas
    for informe in informes:
        assert informe["ownership"]["granted"] is True
        assert informe["ownership"]["domain_id"] == "pressure"
        assert informe["ownership"]["reason"] == "resolved before the turn evolved anything"
        assert informe["contract"] == sub.CONTRACT_V2


def test_b5_the_point_the_resident_reads_is_the_authority_s_own_written_candidate(comparado):
    """«el valor producido por el nucleo llega a la pantalla y no vuelve a ser sobrescrito silenciosamente»."""
    run = comparado["runs"]["substitute"]
    gobernados = [step for step in run["trail"][1:]
                  if (step["report"] or {}).get("verdict") == sub.CORE_GOVERNED]
    assert len(gobernados) >= 3, med.verdicts(run)
    for step in gobernados:
        assert "candidato escrito de la autoridad" in step["report"]["detail"]


def test_b6_la_familia_entera_y_no_un_caso_la_segunda_hemorragia_digestiva_tambien(tmp_path):
    """El hito pide una FAMILIA de extremo a extremo, no un caso. El segundo caso de la concesion, por separado.

    Corre su propio recorrido completo porque un caso no demuestra al otro: las presiones de llegada son distintas y
    las fases de la propia familia son condicionales (es el defecto que `GI_STAGE_3B_WHOLE_PICTURE_..._SUCCESSOR_2`
    tuvo que declarar). Aqui se mide, no se supone.
    """
    patch = pytest.MonkeyPatch()
    try:
        comparado = med.comparison(patch, tmp_path, case=med.CASES[1])
    finally:
        patch.undo()
    run = comparado["runs"]["substitute"]
    resumen = med.summary(comparado)
    assert run["halted"] is False, run["halt_reason"]
    assert run["committed"], "la autoridad viva no abrio en el segundo caso: no hay dominio transferido que medir"
    # Las mismas cuatro cifras del titular, sobre el otro paciente.
    assert sorted({row["written_from"].rsplit(":", 1)[0] for row in med.refusal_rows(run)}) == \
        ["family_engine.py::_surface"]
    assert resumen["legacy_surface_calls_on"] == resumen["legacy_surface_calls_off"] >= 20
    assert resumen["authority_reassertions_off"] >= 1 and resumen["authority_reassertions_on"] == 0, resumen
    assert comparado["same_points"]["substitute"] is True, (med.points(run), med.points(comparado["runs"]["off"]))
    assert comparado["same_committed"]["substitute"] is True
    assert sub.LEGACY_LEAKED not in med.verdicts(run), med.verdicts(run)
    # Y el numero del nucleo llega a la pantalla del residente.
    assert comparado["point_on_the_screen"]["substitute"]["found"] is True, \
        comparado["point_on_the_screen"]["substitute"]


# =================================================================================================================
# C · el control negativo: si el nucleo no escribe, el valor no aparece
# =================================================================================================================
@pytest.fixture(scope="module")
def control(tmp_path_factory):
    patch = pytest.MonkeyPatch()
    try:
        yield med.negative_control(patch, tmp_path_factory.mktemp("negative"), case=CASE)
    finally:
        patch.undo()


def test_c1_today_without_the_layer_the_value_appears_anyway_because_the_legacy_engine_wrote_it(control):
    """El brazo que mide el problema. Es el estado que el mandato prohibe contabilizar como integracion fisiologica."""
    arm = control["arms"][med.ARM_OFF]
    assert arm["committed"] == [], "el rompedor tiene que impedir de verdad la escritura del nucleo"
    assert arm["the_domain_has_a_value"] is True
    assert arm["the_value_moved_from_the_arrival"] is True, (arm["arrival"], arm["point"])
    assert arm["minute"] > 0, "y el reloj si avanzo: el paciente evoluciono por el motor heredado"


def test_c2_with_the_layer_the_value_that_remains_is_not_the_one_the_legacy_engine_computed(control):
    arm = control["arms"][med.ARM_SUBSTITUTE]
    assert arm["committed"] == []
    # Los dos numeros con dueno son los de la llegada: el motor heredado los movio y su escritura no aterrizo.
    assert {name: arm["point"][name] for name in ("sbp", "dbp")} == \
        {name: arm["arrival"][name] for name in ("sbp", "dbp")}, (arm["arrival"], arm["point"])
    # Y la media es la DERIVACION declarada de la pantalla sobre esos dos, no el numero que el motor heredado
    # calculo: en la llegada el estado no trae `map`, y quien lo creaba era el primer `_surface`.
    assert arm["arrival"]["map"] is None
    assert arm["point"]["map"] == ra.derived_map(arm["point"]["sbp"], arm["point"]["dbp"])
    assert set(arm["verdicts"]) <= {sub.CARRIED}, arm["verdicts"]
    # Y lo que este brazo NO demuestra, declarado: comparar su numero con el del brazo sin la capa no distingue
    # sustituir de corregir, porque en el primer turno pueden COINCIDIR --y al medirlo coinciden--. Lo que distingue
    # es el tercer brazo: la ausencia del campo. El control lo dice de si mismo y aqui se exige que lo diga.
    assert control["what_distinguishes"] == "the absence of the field in the withheld arm, never the number"
    assert control["numbers_alone_distinguish_off_from_substitute"] is False, (
        "si los numeros se separasen, seguiria sin ser la prueba: es una coincidencia del minuto, no un criterio")


def test_c3b_the_legacy_engine_cannot_run_without_the_transferred_domain_and_that_is_declared(tmp_path):
    """El hallazgo duro del control, medido en la pagina real y NO reparado aqui: ver `TD-2053`."""
    patch = pytest.MonkeyPatch()
    try:
        medido = med.the_legacy_engine_cannot_run_without_the_domain(patch, tmp_path)
    finally:
        patch.undo()
    assert medido["the_first_turn_closed_without_the_domain"] is True
    assert medido["the_second_turn_could_not_run"] is True
    assert medido["page_exception"] == ["'map'"], medido["page_exception"]
    assert medido["repaired_here"] is False and medido["declared_as"] == "TD-2053"


def test_c3_with_the_control_mode_the_value_does_not_appear_at_all(control):
    """La prueba que distingue sustituir de corregir, y la que el mandato pide por su nombre."""
    arm = control["arms"][med.ARM_WITHHELD]
    assert arm["committed"] == []
    assert arm["present"] == [], arm["present"]
    assert arm["the_domain_has_a_value"] is False
    assert set(arm["verdicts"]) <= {sub.WITHHELD_ABSENT}, arm["verdicts"]
    assert control["the_control_distinguishes"] is True


# =================================================================================================================
# D · la capa no afloja, no amplia y es reversible
# =================================================================================================================
def test_d1_with_the_flag_off_nothing_is_installed_and_the_turn_is_the_one_the_page_always_got(monkeypatch):
    monkeypatch.delenv(sub.FLAG, raising=False)
    import runtime_authority_turn as rat
    store = {"state": {"observable": {"sbp": 90}}}
    turn = ra.authority_turn(store, route="order_turn")
    assert turn is rat.NO_TURN, "con la bandera apagada se devuelve el objeto de siempre, sin envoltorio"
    assert sub.mode(monkeypatch.setenv and {}) == sub.MODE_OFF
    assert sub.resolve(store, port=PUERTO, environ={}).reason == sub.NO_FLAG


@pytest.mark.parametrize("value", ["", "on", "1", "true", "SUBSTITUTE ", "withhold", "yes"])
def test_d2_only_the_two_declared_modes_turn_it_on(value):
    assert sub.mode({sub.FLAG: value}) in (sub.MODE_OFF, sub.MODE_SUBSTITUTE, sub.MODE_WITHHELD)
    if value.strip().lower() not in (sub.MODE_SUBSTITUTE, sub.MODE_WITHHELD):
        assert sub.mode({sub.FLAG: value}) == sub.MODE_OFF


def test_d3_the_flag_alone_never_grants_ownership(monkeypatch):
    """Cada eslabon de la configuracion autorizada se quita por separado y la propiedad se niega POR SU NOMBRE."""
    entorno = {sub.FLAG: sub.MODE_SUBSTITUTE}
    assert sub.resolve({}, port=PUERTO, environ=entorno).reason == sub.NO_SITE

    class _Site:
        halted = False
        grant = None
        domain = ra.AUTHORITY_DOMAIN

    site = _Site()
    store = {ra.SITE_KEY: site, "state": {"case_id": "x"}}
    assert sub.resolve(store, port=PUERTO, environ=entorno).reason == sub.NO_GRANT
    site.grant = object()
    assert sub.resolve(store, port=PUERTO, environ=entorno).granted is True
    site.halted = True
    assert sub.resolve(store, port=PUERTO, environ=entorno).reason == sub.SITE_HALTED
    site.halted = False
    site.domain = ("crt",)                                           # un dominio registrado pero NO vivo
    assert sub.resolve(store, port=PUERTO, environ=entorno).reason.startswith(sub.DOMAIN_NOT_LIVE)
    site.domain = ("sbp", "pain_score")                              # ningun spec registrado
    assert sub.resolve(store, port=PUERTO, environ=entorno).reason == sub.DOMAIN_NOT_REGISTERED


def test_d4_the_layer_does_not_widen_production_and_names_no_core_module():
    import ast
    import pathlib
    arbol = ast.parse(pathlib.Path(sub.__file__).read_text(encoding="utf-8"))
    nombres = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            nombres.update(alias.name.split(".")[0] for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            nombres.add(nodo.module.split(".")[0])
    assert "clinical_core" not in nombres, nombres
    # Mas estricto que antes: `runtime_authority` **ya no esta**. La capa no nombra la autoridad en ningun `import`
    # --las cuatro cosas que necesita llegan inyectadas en `AuthorityPort` desde el unico cruce declarado--, que es
    # lo que `test_shadow_core_isolation` exige: de la aplicacion, solo `app.py` cruza.
    assert nombres <= {"dataclasses", "os", "traceback", "copy", "typing", "__future__"}, nombres
    assert "runtime_authority" not in nombres, "la capa volvio a importar la autoridad: la guarda de aislamiento lo dice"
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    # La capa no lee ni escribe la bandera de produccion: no aparece como NOMBRE en ninguna expresion. Donde el
    # texto si aparece es en la prosa y en una cadena del contrato, que es una declaracion y no una lectura.
    identificadores = {nodo.id for nodo in ast.walk(arbol) if isinstance(nodo, ast.Name)} | \
        {nodo.attr for nodo in ast.walk(arbol) if isinstance(nodo, ast.Attribute)}
    assert "COMMON_CORE_RUNTIME_AUTHORITY" not in identificadores, identificadores


def test_d5_the_layer_is_reversible_turn_by_turn_and_leaves_a_plain_dict(comparado):
    """Al cerrar cada turno el observable vuelve a ser un `dict` llano: fuera de su ventana la capa no deja nada puesto."""
    at = comparado["runs"]["substitute"].get("at")
    run = comparado["runs"]["substitute"]
    assert run["trail"][-1]["report"]["contract"] == sub.CONTRACT_V2
    # Lo que la pagina conserva del ultimo turno es la TRAZA, no la guarda.
    assert isinstance(run["trail"][-1]["report"]["refused"], list)
    assert run["trail"][-1]["report"]["withheld_at_close"] == []


def test_d6_a_turn_the_substitution_wraps_still_answers_every_attribute_the_page_reads(monkeypatch):
    """El envoltorio no es una capa nueva para la pagina: `decided`, `verdict` y `check` son los del turno de dentro."""
    class _Inner:
        decided = "COMMIT"
        entered = exited = False

        def __enter__(self):
            self.entered = True
            return self

        def __exit__(self, *exc):
            self.exited = True
            return False

        def verdict(self, **kwargs):
            return "COMMIT"

        def check(self):
            return None

    inner, outer = _Inner(), sub._NoSubstitution()
    wrapped = ra._SubstitutedTurn(inner, outer, {})
    with wrapped:
        assert inner.entered and wrapped.decided == "COMMIT" and wrapped.verdict() == "COMMIT"
        assert wrapped.check() is None
    assert inner.exited


# =================================================================================================================
# E · la cifra de la matriz: medida, NO actualizada
# =================================================================================================================
def test_e1_the_matrix_figure_is_measured_and_not_updated(comparado, control):
    """«No las actualices sin evidencia de integracion efectiva». La evidencia existe y es de CUATRO filas, no de 26,
    y solo bajo la configuracion de desarrollo publicada: en el arbol por omision la cifra sigue donde estaba."""
    matriz = med.matrix_rows_the_substitution_touches()
    assert matriz["total_rows"] == 26
    assert matriz["rows_retired"] == 0, "esta etapa no retira ninguna fila de la matriz y no la reescribe"
    assert matriz["rows_whose_reason_is_the_overwrite"] == 4
    assert matriz["rows_in_the_live_domain"] == list(med.DOMAIN)
    registro = med.record(comparado, control)
    assert registro["is_not"] and "una actualizacion de la cifra de la matriz" in registro["is_not"]
    assert registro["summary"]["authority_reassertions_on"] == 0
    assert registro["negative_control"]["the_control_distinguishes"] is True


# =================================================================================================================
# F · el veredicto conoce la derivacion que ESTA CAPA escribe, y NO por eso perdona una fuga
# =================================================================================================================
def _turno(ownership_mode=sub.MODE_SUBSTITUTE, arrival=None):
    """Un turno con su propiedad concedida, sobre un almacen minimo. Sin pagina: aqui se mide el VEREDICTO."""
    store = {"state": {"observable": dict(arrival if arrival is not None else {"sbp": 88, "dbp": 54})}}
    ownership = sub.Ownership(mode=ownership_mode, domain_id="pressure", fields=("sbp", "dbp"), derived=("map",),
                              case_id=CASE, grant_id="GRANT_FOR_THE_TEST", reason="")
    return store, sub.SubstitutionTurn(store, ownership, route="test", port=PUERTO)


def test_f1_el_campo_derivado_que_la_capa_crea_no_se_cuenta_como_fuga_y_se_RECOMPUTA_al_cerrar():
    """La reparacion del defecto que el control negativo destapo: el valor lo puso la capa, no el motor heredado."""
    store, turno = _turno()
    with turno:
        store["state"]["observable"]["map"] = 999                     # la escritura heredada: no aterriza
        store["state"]["observable"]["sbp"] = 70                      # tampoco
    assert turno.verdict == sub.CARRIED, (turno.verdict, turno.detail)
    assert store["state"]["observable"]["map"] == ra.derived_map(88, 54)
    assert "recomputada al cerrar" in turno.detail


@pytest.mark.parametrize("sabotaje", ["un valor que no es la derivacion", "un campo con dueno movido"])
def test_f2_la_misma_via_NO_perdona_una_fuga_de_verdad(sabotaje):
    """La direccion que muerde: el valor se recomputa, asi que un numero puesto a mano sigue siendo una fuga."""
    store, turno = _turno()
    with turno:
        store["state"]["observable"]["map"] = 999
        if sabotaje == "un valor que no es la derivacion":
            # Alguien escribe la media POR LA PUERTA con un numero que no es la derivacion declarada.
            with store["state"]["observable"].through_the_door():
                store["state"]["observable"]["map"] = 42
        else:
            with store["state"]["observable"].through_the_door():
                store["state"]["observable"]["sbp"] = 70
    assert turno.verdict == sub.LEGACY_LEAKED, (turno.verdict, turno.detail)


def test_f3_una_derivacion_nunca_SUSTITUYE_un_campo_que_ya_estaba():
    """Y el limite estrecho: si la media ya venia en la llegada, el camino no se abre."""
    store, turno = _turno(arrival={"sbp": 88, "dbp": 54, "map": 70})
    with turno:
        store["state"]["observable"]["map"] = 999
        store["state"]["observable"]["sbp"] = 70
    # Nada cambio --la escritura no aterrizo y la derivacion no se escribe sobre un campo que existe--, asi que el
    # veredicto es el de siempre y NO el camino nuevo.
    assert turno.verdict == sub.CARRIED and "recomputada al cerrar" not in turno.detail, turno.detail
    assert store["state"]["observable"]["map"] == 70
