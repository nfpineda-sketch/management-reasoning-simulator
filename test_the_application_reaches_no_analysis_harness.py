"""La aplicación no alcanza ningún módulo de análisis con prefijo `test_`. Capa de proceso, **sólo lectura**.

POR QUÉ EXISTE ESTA GUARDA, Y POR QUÉ NO BASTABA LA DE AL LADO
--------------------------------------------------------------
`TD-446` (2026-12-22) midió que la aplicación alcanzaba `clinical_core` **a través de módulos de análisis con
prefijo `test_`**, y se cortó el camino descableando la página curricular. `TD-505` (2026-12-27) invirtió la
dependencia —el análisis importa a producción y no al revés— y devolvió el cableado, informando en su tabla que los
módulos `test_*` alcanzables desde las cinco raíces del tiempo de ejecución pasaban de **5** a **ninguno**.

Esa cifra **no la fijaba nada**. `test_shadow_core_isolation.py` vigila que la aplicación no alcance el núcleo ni un
paquete de sólo desarrollo, que es una propiedad distinta: un módulo de análisis que no importe el núcleo pasa sus
nueve pruebas. Así que dos días después `TD-509` volvió a abrir el camino —`synthetic_case_generator._anchor_state`
le pedía `load_engine` a `test_curriculum_trajectories` para sacar `INITIAL_STATE`, y `pilot_acceptance.Encounter`
hacía lo mismo— y nadie se enteró, porque ninguna guarda contaba esto. `TD-820` lo midió, lo invirtió contra
`catalog_trajectories.initial_state()`, que es producción, y dejó esta barrera para que la cifra no vuelva a
moverse en silencio.

LO QUE ESTA GUARDA AFIRMA, Y LO QUE NO
--------------------------------------
Afirma que **ningún** módulo con prefijo `test_` es alcanzable desde las raíces del tiempo de ejecución. No afirma
que los módulos de análisis sean inofensivos: afirma que la aplicación no depende de ellos. La diferencia importa
porque un módulo de análisis **puede** importar el núcleo con todo derecho —de eso se trata un análisis— y por eso
la única defensa estructural es que la aplicación no llegue hasta él.

**La exención no se regala.** Un módulo de producción que importe un módulo de análisis no entra en una lista: tiene
que ser **inalcanzable**, y eso lo mide `test_a2`, no lo promete un comentario.
"""
import pytest

import test_shadow_core_isolation as iso
from test_tree_sources import python_files

ROOT = iso.ROOT
#: El censo es el del proyecto, no uno propio: se reutilizan `_imports` y las cinco raíces del tiempo de ejecución
#: de la guarda de al lado, de una sola declaración, para que las dos cuenten exactamente lo mismo.
RUNTIME_ROOTS = iso.RUNTIME_ROOTS


def _modules() -> dict:
    """Nombre de módulo -> sus archivos, igual que `_reachable` lo arma."""
    modules = {path.stem: [path] for path in ROOT.glob("*.py")}
    modules.update({path.name: list(path.rglob("*.py")) for path in ROOT.iterdir()
                    if path.is_dir() and (path / "__init__.py").exists()})
    return modules


def _graph(extra: tuple = ()) -> dict:
    """El grafo de importación del repositorio. ``extra`` inyecta aristas: es el control positivo."""
    modules, graph = _modules(), {}
    for name, paths in modules.items():
        edges = set()
        for path in paths:
            edges |= iso._imports(path) & set(modules)
        graph[name] = edges - {name}
    for origin, target in extra:
        graph.setdefault(origin, set()).add(target)
    return graph


def _reachable(graph: dict, roots=RUNTIME_ROOTS, without=()) -> set:
    seen, pending, without = set(), list(roots), set(without)
    while pending:
        name = pending.pop()
        if name in seen or name not in graph or name in without:
            continue
        seen.add(name)
        pending.extend(graph[name])
    return seen


def _harnesses_reachable(graph: dict, **kwargs) -> list:
    return sorted(name for name in _reachable(graph, **kwargs) if name.startswith("test_"))


def test_a1_the_application_reaches_no_analysis_harness():
    """Cero, con los dos cruces declarados cortados y sin cortarlos."""
    graph = _graph()
    assert _harnesses_reachable(graph) == []
    assert _harnesses_reachable(graph, without=iso.DECLARED_CROSSINGS) == []


def test_a2_a_production_module_that_imports_a_harness_must_be_unreachable():
    """La exención se MIDE: quien importa un análisis no puede ser alcanzable desde la aplicación.

    No hay lista de nombres permitidos. Lo que se comprueba de cada módulo de producción que importa un módulo de
    análisis es que la aplicación no llega hasta él, que es la propiedad que de verdad protege el aislamiento.
    """
    modules, graph = _modules(), _graph()
    alcanzables = _reachable(graph)
    importadores = {}
    for path in python_files(ROOT):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in {".venv", ".claude", "clinical_core"} or path.name.startswith(("test_", "regression_")):
            continue
        arneses = sorted(name for name in iso._imports(path)
                         if name.startswith("test_") and name in modules)
        if arneses:
            importadores[rel.as_posix()] = arneses
    # Hay importadores: si esta cifra cae a cero, la guarda deja de medir algo y hay que decirlo, no celebrarlo.
    assert importadores, "no queda ningún importador: revisa si esta guarda sigue midiendo algo"
    culpables = {ruta: arneses for ruta, arneses in importadores.items()
                 if ruta.split("/")[0].removesuffix(".py") in alcanzables}
    assert culpables == {}, culpables


def test_a3_injecting_the_edge_that_existed_until_td_820_turns_this_guard_red():
    """Control positivo sobre el defecto REAL, no sobre uno inventado.

    La arista que se inyecta es exactamente la que el árbol tuvo hasta `TD-820`: `pilot_acceptance`, uno de los dos
    importadores declarados del puente y por tanto alcanzable, pidiéndole `load_engine` al arnés de las trayectorias.
    """
    envenenado = _graph(extra=(("pilot_acceptance", "test_curriculum_trajectories"),))
    assert _harnesses_reachable(envenenado) == ["test_curriculum_trajectories"]
    # Y la misma inyección pone en rojo la afirmación de `test_a2`.
    assert "pilot_acceptance" in _reachable(envenenado)


def test_a4_the_production_loader_agrees_with_the_harness_it_replaced():
    """`TD-820` no cambió ningún valor: los dos cargadores entregan el mismo estado inicial.

    Se fija aquí para que un cambio de forma de `INITIAL_STATE` en `app.py` --que `catalog_trajectories` lee con
    `ast.literal_eval` y el arnés con `exec`-- se vea como lo que sería: una diferencia entre los dos caminos.
    """
    import json

    from catalog_trajectories import initial_state
    from test_curriculum_trajectories import load_engine

    produccion, arnes = initial_state(), load_engine()["INITIAL_STATE"]
    assert json.dumps(produccion, sort_keys=True, default=str) == \
           json.dumps(arnes, sort_keys=True, default=str)
    # El cargador de producción entrega una copia propia en cada llamada: dos encuentros no comparten estado.
    assert initial_state() is not initial_state()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
