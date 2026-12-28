"""FD-INTEG-01: qué costaría enrutar cada lector del dominio de presión, medido y no juzgado.

POR QUÉ EXISTE. El apartado 8 del mandato docente pide reducir la distancia entre el núcleo experimental y el
simulador de los residentes integrando ocho cosas, «respetando las compuertas existentes». `TD-290` midió dónde está
el problema: **56 módulos raíz leen `sbp`/`dbp`/`map` del estado visible, con 445 lecturas y 0 enrutadas**, mientras
que `mental_status` —que ninguna autoridad escribe— ya tiene su vista explícita con 5 lectores enrutados. Lo que
faltaba para **decidir** por dónde se empieza no era otra medida de cuántos hay: era saber **cuánto cuesta cada uno**.
Sin eso, «empezar por lo barato» es una frase, no un plan.

QUÉ HACE. Clasifica cada **sitio de lectura** —`módulo.py::función`, no el módulo entero— por cinco criterios
medibles, ninguno de juicio:

* `sello`         · los bytes del módulo entran en un digesto que una prueba VIVA exige reproducir
                    (`clinical_core.calibration.INPUT_PATH_SOURCES` y el lector de `reader_succession.py`);
* `persistencia`  · el valor leído llega a una estructura que se almacena (los puntos de entrada se derivan por AST);
* `bytes_fijados` · una prueba que ABRE este módulo fija un literal que cae dentro de las líneas de esta función;
* `pantalla`      · el módulo está en el cierre de imports de alguna de las 21 pantallas reales;
* `dependientes`  · cuántas funciones llaman a ésta, transitivamente, en el grafo de llamadas resuelto.

El **nivel** sale de los criterios por una regla escrita (el bloqueo más caro que esté presente) y el **orden** sale
del nivel; ninguno de los dos se elige. Dos controles sintéticos —un lector que sí se podría enrutar sin coste y uno
que toca persistencia y sello— comprueban que la clasificación pone cada extremo donde debe, porque sin los dos
extremos una clasificación no mide nada.

QUÉ NO HACE. **No enruta ningún lector, no cambia ninguna pantalla y no toca la persistencia.** No importa ninguna
pantalla, no escribe en ningún almacén, no llama a ninguna IA, no elige ni calibra ningún parámetro, no amplía
ninguna autoridad, no toca concesiones ni instantáneas y no puntúa nada. Medir una compuerta no la abre: este módulo
LEE `COMMON_CORE_RUNTIME_AUTHORITY` y afirma que sigue en `False`.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_physiology_provenance.py` y
`test_integration_distance_analysis.py`: las guardas que cuentan los módulos raíz de la aplicación excluyen ese
prefijo, y un registro sellado fija ese número. Un módulo de desarrollo que ninguna pantalla importa pertenece a ese
lado de la línea, y una prueba lo comprueba.
"""
from __future__ import annotations

import ast
import hashlib
import json
import pathlib
from typing import Any, Mapping

SCHEMA = "integration_cost_v1"

#: Lo que es todo esto hasta que una decisión docente diga otra cosa. Viaja con cada estructura que se construye.
PROPOSED = "PROPOSED_COST_MEASUREMENT_NO_READER_ROUTED_NO_SCREEN_CHANGED_NO_PERSISTENCE_TOUCHED"

WHAT_IT_IS_NOT = ("Una medición del coste de enrutar cada lector, y su orden derivado. No enruta nada, no es una "
                  "pantalla, no toca la persistencia, no amplía ninguna autoridad y no puntúa nada.")

ROOT = pathlib.Path(__file__).resolve().parent

#: El dominio medido: el único que una autoridad certificada escribe hoy. Son los campos de `TD-290`, reutilizados.
FIELDS = ("sbp", "dbp", "map")

#: El sitio de una lectura que no está dentro de ninguna función: el cuerpo del módulo.
MODULE_LEVEL = "<module>"


# == 1 · el árbol que se mide ===================================================================================
def application_modules(root: pathlib.Path | None = None) -> dict:
    """El código de la aplicación: cada módulo raíz sin prefijo `test_`, por contenido.

    Es el mismo conjunto que cuentan las guardas del repositorio (`test_tone_pathway_analysis.application_modules`),
    derivado aquí por nombre para no importar aquel arnés sólo por una lista.
    """
    base = pathlib.Path(root or ROOT)
    return {path.name: path.read_text(encoding="utf-8")
            for path in sorted(base.glob("*.py"))
            if not path.name.startswith("test_") and path.name != "conftest.py"}


def _parse(source: str):
    try:
        return ast.parse(source)
    except SyntaxError:
        return None


def _definitions(tree) -> list:
    """`[(primera línea, última línea, nombre cualificado)]` de cada función y clase del módulo."""
    out: list = []

    def walk(node, path):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                here = path + [child.name]
                out.append((child.lineno, child.end_lineno, ".".join(here)))
                walk(child, here)
            else:
                walk(child, path)

    walk(tree, [])
    return out


def _owner(definitions, line: int) -> str:
    """Qué función contiene una línea. La más interna gana: un sitio dentro de una función anidada es suyo."""
    owners = [name for first, last, name in definitions if first <= line <= last]
    return owners[-1] if owners else MODULE_LEVEL


# == 2 · los sitios de lectura, por AST y no por texto ==========================================================
def _is_read(node) -> bool:
    """Una lectura de verdad del dominio: `x["sbp"]` o `x.get("sbp")`, como nodo y no como texto."""
    if isinstance(node, ast.Subscript):
        return isinstance(node.slice, ast.Constant) and node.slice.value in FIELDS
    if isinstance(node, ast.Call):
        return (isinstance(node.func, ast.Attribute) and node.func.attr == "get" and bool(node.args)
                and isinstance(node.args[0], ast.Constant) and node.args[0].value in FIELDS)
    return False


def reader_sites(sources: Mapping[str, str]) -> dict:
    """`{"módulo.py::función": lecturas}`: cada sitio que lee el dominio de presión, con cuántas veces lo lee.

    Es la mejora del censo de `TD-290`, que era textual y contaba por módulo. Textual contaba de más: un literal
    dentro de una prueba de regresión (`'o["sbp"] < 70'`) parecía una lectura y no lo es; y contaba de menos en
    precisión, porque un módulo con 54 lecturas no dice cuáles de sus funciones habría que enrutar.
    """
    sites: dict = {}
    for name, source in sources.items():
        tree = _parse(source)
        if tree is None:
            continue
        definitions = _definitions(tree)
        for node in ast.walk(tree):
            if _is_read(node):
                key = f"{name}::{_owner(definitions, node.lineno)}"
                sites[key] = sites.get(key, 0) + 1
    return sites


# == 3 · el grafo de llamadas, con su límite dicho ==============================================================
#: Lo que el grafo NO resuelve, dicho donde se usa y no en una nota al pie. Mientras esté aquí, el número de
#: dependientes es una COTA INFERIOR, igual que el censo textual de `TD-290` lo era del número de lectores.
GRAPH_LIMITS = (
    "una llamada a un método de un objeto (`self.f()`, `store.save()`) no se resuelve: el tipo no se infiere",
    "una llamada a un valor guardado en una variable, un diccionario o una lista de despacho no se resuelve",
    "una llamada a través de `getattr` o de un espacio de nombres construido en tiempo de ejecución no se resuelve",
    "dos definiciones con el mismo nombre simple en un módulo (un método y una función suelta) se confunden: "
    "la última declarada gana",
    "un import dentro de una función sí cuenta: en este repositorio es la forma habitual de romper un ciclo",
)


def _imports_of(tree) -> dict:
    """Qué nombre local apunta a qué módulo raíz: `import x`, `import x as y`, `from x import f`."""
    modules: dict = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules[alias.asname or alias.name.split(".")[0]] = alias.name.split(".")[0]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            for alias in node.names:
                modules[alias.asname or alias.name] = f"{node.module.split('.')[0]}:{alias.name}"
    return modules


def _local_names(sources: Mapping[str, str]) -> dict:
    """`{"módulo.py": {nombre simple: nombre cualificado}}`: a qué definición apunta un nombre dentro de un módulo."""
    out: dict = {}
    for name, source in sources.items():
        tree = _parse(source)
        if tree is None:
            continue
        out[name] = {qualified.split(".")[-1]: qualified for _, _, qualified in _definitions(tree)}
    return out


def call_graph(sources: Mapping[str, str]) -> dict:
    """`{"módulo.py::función": {sitios que llama}}`, con lo que se puede resolver por nombre.

    Se resuelve: una llamada a una función del propio módulo, una llamada `m.f()` cuando `m` es un módulo raíz
    importado, y una llamada `f()` cuando `f` entró por `from m import f`. Lo que no se resuelve está en
    `GRAPH_LIMITS`.
    """
    trees = {name: _parse(source) for name, source in sources.items()}
    local = _local_names(sources)
    graph: dict = {}
    for name, tree in trees.items():
        if tree is None:
            continue
        definitions = _definitions(tree)
        imported = _imports_of(tree)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            target = _resolve(node.func, name, local, imported, sources)
            if target is None:
                continue
            graph.setdefault(f"{name}::{_owner(definitions, node.lineno)}", set()).add(target)
    return graph


def _resolve(func, here: str, local: Mapping, imported: Mapping, sources: Mapping) -> str | None:
    """A qué sitio apunta una llamada, o `None` si no se puede saber por el nombre."""
    if isinstance(func, ast.Name):
        if func.id in local.get(here, {}):
            return f"{here}::{local[here][func.id]}"
        bound = imported.get(func.id)
        if bound and ":" in bound:
            module, attribute = bound.split(":", 1)
            if f"{module}.py" in sources and attribute in local.get(f"{module}.py", {}):
                return f"{module}.py::{local[f'{module}.py'][attribute]}"
        return None
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        bound = imported.get(func.value.id)
        if bound and ":" not in bound and f"{bound}.py" in sources:
            if func.attr in local.get(f"{bound}.py", {}):
                return f"{bound}.py::{local[f'{bound}.py'][func.attr]}"
    return None


def _closure(graph: Mapping, seeds) -> set:
    """Todo lo que se alcanza desde `seeds` siguiendo el grafo, cada nodo abierto una sola vez."""
    seen, queue = set(), list(seeds)
    while queue:
        current = queue.pop()
        if current in seen:
            continue
        seen.add(current)
        queue.extend(graph.get(current, ()))
    return seen


def _reversed(graph: Mapping) -> dict:
    back: dict = {}
    for source, targets in graph.items():
        for target in targets:
            back.setdefault(target, set()).add(source)
    return back


# == 4 · persistencia: de dónde cuelga lo que se almacena =======================================================
#: Cómo se reconoce un punto de entrada de la persistencia, por AST. Son tres formas, las tres medibles, y ninguna
#: es una lista escrita a mano de funciones: una lista a mano sería el juicio que este módulo trata de evitar.
PERSISTENCE_RULES = (
    "toda función definida en un módulo raíz cuyo nombre termina en `_store.py`",
    "toda función que añade a una colección de eventos (`....events.append(...)`)",
    "toda función que construye un registro de traza (un diccionario con la clave `trace_schema`)",
)


def persistence_entry_points(sources: Mapping[str, str]) -> set:
    """Los sitios por los que un valor entra en algo que se almacena, derivados por AST."""
    found: set = set()
    for name, source in sources.items():
        tree = _parse(source)
        if tree is None:
            continue
        definitions = _definitions(tree)
        if name.endswith("_store.py"):
            found.update(f"{name}::{qualified}" for _, _, qualified in definitions)
        for node in ast.walk(tree):
            site = None
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "append"
                    and isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "events"):
                site = f"{name}::{_owner(definitions, node.lineno)}"
            elif isinstance(node, ast.Dict) and any(isinstance(key, ast.Constant) and key.value == "trace_schema"
                                                   for key in node.keys if key is not None):
                site = f"{name}::{_owner(definitions, node.lineno)}"
            if site:
                found.add(site)
    return found


def feeds_persistence(sources: Mapping[str, str], graph: Mapping, entries) -> set:
    """Los sitios cuyo valor puede llegar a lo que se almacena.

    Dos caminos, los dos medidos. El primero es el grafo: lo que un punto de entrada llama, transitivamente. El
    segundo es el paso por ARGUMENTO, que un grafo de llamadas solo no ve y que aquí es decisivo:
    `record_management_trace(..., management_state_snapshot(state))` no llama al lector, lo recibe. Sin esta
    segunda regla, el lector de la persistencia de la traza —uno de los dos que el encargo nombra— saldría barato.
    """
    seeds = set(entries)
    for name, source in sources.items():
        tree = _parse(source)
        if tree is None:
            continue
        definitions = _definitions(tree)
        imported = _imports_of(tree)
        local = {qualified.split(".")[-1]: qualified for _, _, qualified in definitions}
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            callee = _resolve(node.func, name, {name: local}, imported, sources)
            if callee not in seeds:
                continue
            for argument in list(node.args) + [keyword.value for keyword in node.keywords]:
                if isinstance(argument, ast.Call):
                    passed = _resolve(argument.func, name, {name: local}, imported, sources)
                    if passed:
                        seeds.add(passed)
    return _closure(graph, seeds)


# == 5 · sello: qué bytes exige reproducir una prueba viva ======================================================
#: La diferencia que esta medida existe para no borrar. Un registro sellado de `docs/revision/` guarda el digesto
#: del código que lo generó, pero el contrato de versionado dice que un registro generado es INMUTABLE y que una
#: representación nueva es un registro sucesor: ese digesto describe el pasado y editar un módulo no lo rompe. Lo
#: que sí bloquea es un digesto que una prueba VIVA exige reproducir de los bytes de hoy.
SEAL_RULES = (
    "los módulos de `clinical_core.calibration.INPUT_PATH_SOURCES`: sus bytes entran en el componente "
    "`input_path_sources` del congelamiento de la Fase 2, que una prueba compara contra un digesto fijado",
    "el lector de órdenes (`reader_succession.READER`): su sha256 está fijado y sus dos predecesores se "
    "reconstruyen byte a byte desde él",
)


def sealed_modules() -> dict:
    """Los módulos cuyos bytes una prueba viva exige reproducir, leídos de donde viven y no escritos aquí."""
    from clinical_core import calibration
    import reader_succession
    return {"input_path_sources": sorted(calibration.INPUT_PATH_SOURCES),
            "order_reader": [reader_succession.READER]}


def _sealed_names() -> frozenset:
    sealed = sealed_modules()
    return frozenset(sealed["input_path_sources"]) | frozenset(sealed["order_reader"])


def records_that_name_the_tree(root: pathlib.Path | None = None) -> dict:
    """Los registros sellados que guardan el digesto del código que los generó, con el número que guardaron.

    Se mide para decir una cosa y no la contraria: estos registros **no** bloquean una edición —son inmutables y no
    se regeneran—, y el número que guardaron ya no es el de hoy. Contarlos como sello haría caro a todo el árbol.
    """
    base = pathlib.Path(root or ROOT) / "docs" / "revision"
    found: dict = {}
    for path in sorted(base.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        counts = _counts_in(data)
        if counts:
            found[path.name] = sorted(counts)
    return {"records": found, "modules_in_the_tree_today": len(application_modules(root)),
            "they_do_not_block_an_edit": ("el contrato de versionado de registros históricos (FD-RECORD-01 a 04) "
                                          "dice que un registro generado es inmutable y que una representación "
                                          "nueva es un registro sucesor: el digesto que guardan describe el código "
                                          "de su día, no el de hoy")}


def _counts_in(data: Any) -> list:
    out: list = []
    if isinstance(data, Mapping):
        for key, value in data.items():
            if key == "application_module_count" and isinstance(value, int):
                out.append(value)
            out.extend(_counts_in(value))
    elif isinstance(data, list):
        for item in data:
            out.extend(_counts_in(item))
    return out


# == 6 · bytes fijados: qué prueba exige este texto exacto ======================================================
def text_pins(sources: Mapping[str, str], root: pathlib.Path | None = None) -> dict:
    """`{"módulo.py::función": [pruebas que fijan su texto]}`.

    Se cuenta una fijación sólo cuando la prueba ABRE ese módulo —nombra su archivo— y comprueba que un literal
    está dentro de su fuente; el literal se sitúa por su línea, de modo que la fijación es de la FUNCIÓN y no del
    archivo entero. Sin la condición de abrir el archivo, un literal común se atribuiría a cualquier módulo que lo
    contenga: medido así, 338 de los 351 módulos parecerían fijados.
    """
    base = pathlib.Path(root or ROOT)
    definitions = {}
    for name, source in sources.items():
        tree = _parse(source)
        definitions[name] = _definitions(tree) if tree is not None else []
    pins: dict = {}
    for path in sorted(base.glob("*.py")):
        if not (path.name.startswith("test_") or path.name.startswith("regression_")):
            continue
        tree = _parse(path.read_text(encoding="utf-8"))
        if tree is None:
            continue
        constants = [node.value for node in ast.walk(tree)
                     if isinstance(node, ast.Constant) and isinstance(node.value, str)]
        opened = {value for value in constants if value.endswith(".py") and value in sources}
        if not opened:
            continue
        checked = [node.left.value for node in ast.walk(tree)
                   if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.In)
                   and isinstance(node.left, ast.Constant) and isinstance(node.left.value, str)
                   and len(node.left.value) >= 8]
        for module in sorted(opened):
            source = sources[module]
            for literal in checked:
                index = source.find(literal)
                if index < 0:
                    continue
                line = source.count("\n", 0, index) + 1
                key = f"{module}::{_owner(definitions[module], line)}"
                pins.setdefault(key, set()).add(path.name)
    return {key: sorted(value) for key, value in pins.items()}


# == 7 · pantalla: el cierre de imports, reutilizado ============================================================
def screens_reach(sources: Mapping[str, str]) -> frozenset:
    """Los módulos que alguna de las 21 pantallas reales alcanza siguiendo imports.

    Reutiliza el recorrido ya verificado de `test_integration_distance_analysis.py` —las mismas pantallas y el mismo
    cierre— en vez de escribir un segundo recorrido que podría no coincidir con el que ya está publicado.
    """
    import test_integration_distance_analysis as distance
    reached: set = set()
    for screen in distance.pantallas():
        for name in distance._cierre(screen):
            reached.add(name if name.endswith(".py") else f"{name}.py")
    return frozenset(reached & set(sources))


#: Lo que «pantalla» mide exactamente, dicho donde se usa: alcance de imports, que es una COTA SUPERIOR de «cambia
#: lo que el residente ve». Una vista que devuelve el valor heredado mientras no haya superposición no cambia nada
#: en la pantalla, exactamente como `observable_view.py` hace hoy con `mental_status`.
SCREEN_MEANS = ("el módulo está en el cierre de imports de alguna pantalla real. Es una cota SUPERIOR de «cambia lo "
                "que el residente ve»: una vista que devuelve el valor heredado mientras no haya superposición no "
                "cambia ninguna pantalla, que es lo que `observable_view.py` ya hace con `mental_status`")


# == 7b · quién importa un módulo y quién lo ejecuta como programa ==============================================
def importers(sources: Mapping[str, str]) -> dict:
    """`{"módulo.py": cuántos módulos raíz lo importan}`. Un módulo que nadie importa no está en ningún camino."""
    counted = {name: 0 for name in sources}
    for name, source in sources.items():
        tree = _parse(source)
        if tree is None:
            continue
        seen: set = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                seen.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                seen.add(node.module.split(".")[0])
        for module in seen:
            key = f"{module}.py"
            if key in counted and key != name:
                counted[key] += 1
    return counted


def programs(sources: Mapping[str, str]) -> frozenset:
    """Los módulos que se ejecutan como programa: tienen un bloque `if __name__ == "__main__":`."""
    found: set = set()
    for name, source in sources.items():
        tree = _parse(source)
        if tree is None:
            continue
        for node in ast.walk(tree):
            if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                    and isinstance(node.test.left, ast.Name) and node.test.left.id == "__name__"):
                found.add(name)
    return frozenset(found)


# == 8 · el mundo que se clasifica ==============================================================================
def world(root: pathlib.Path | None = None) -> dict:
    """Todo lo que la clasificación necesita, medido una vez sobre un árbol."""
    sources = application_modules(root)
    graph = call_graph(sources)
    entries = persistence_entry_points(sources)
    return {"sources": sources, "graph": graph, "sites": reader_sites(sources),
            "persistence_entry_points": entries,
            "feeds_persistence": feeds_persistence(sources, graph, entries),
            "sealed": _sealed_names(), "pins": text_pins(sources, root), "screens": screens_reach(sources),
            "importers": importers(sources), "programs": programs(sources)}


def synthetic_world(sources: Mapping[str, str], *, sealed=(), screens=(), pins: Mapping | None = None) -> dict:
    """El mismo mundo, construido a mano, para los controles. Nada de aquí toca el árbol."""
    graph = call_graph(sources)
    entries = persistence_entry_points(sources)
    return {"sources": dict(sources), "graph": graph, "sites": reader_sites(sources),
            "persistence_entry_points": entries,
            "feeds_persistence": feeds_persistence(sources, graph, entries),
            "sealed": frozenset(sealed), "pins": dict(pins or {}), "screens": frozenset(screens),
            "importers": importers(sources), "programs": programs(sources)}


# == 9 · el nivel, derivado de los criterios por una regla escrita ==============================================
#: Los niveles, del más caro al más barato, con el bloqueo que define cada uno. El nivel de un sitio es el del
#: bloqueo MÁS CARO que esté presente: no es una suma de puntos, porque sumar exigiría pesos y los pesos serían
#: juicio. El número de dependientes no define nivel: ordena DENTRO de uno.
TIERS = (
    ("N4_SELLADO", "sello",
     "sus bytes entran en un digesto que una prueba viva exige reproducir: enrutarlo exige una sucesión declarada y "
     "una decisión docente, como la que el lector de órdenes ya tuvo dos veces"),
    ("N3_PERSISTENCIA", "persistencia",
     "el valor llega a lo que se almacena: cambiarlo cambia la evidencia de la que cuelgan la traza determinista, "
     "las revisiones y los registros ya escritos"),
    ("N2_BYTES_FIJADOS", "bytes_fijados",
     "una prueba que abre este módulo fija un literal dentro de esta función: enrutarlo rompe esa prueba y hay que "
     "decidir si el literal se mueve"),
    ("N1_PANTALLA", "pantalla",
     "el módulo está en el cierre de imports de una pantalla: hay que comprobar el comportamiento real y no sólo "
     "las pruebas"),
    ("N0_SIN_BLOQUEO_MEDIDO", None,
     "ninguno de los cuatro bloqueos: se podría enrutar sin tocar la persistencia, sin cambiar ninguna pantalla y "
     "sin mover ningún byte que una prueba exija"),
)
TIER_NAMES = tuple(name for name, _, _ in TIERS)


def cost_of(site: str, state: Mapping) -> dict:
    """Los cinco criterios de un sitio, y el nivel que sale de ellos."""
    module = site.split("::", 1)[0]
    back = state.setdefault("_back", _reversed(state["graph"]))
    dependents = _closure(back, (site,)) - {site}
    criteria = {
        "sello": module in state["sealed"],
        "persistencia": site in state["feeds_persistence"],
        "bytes_fijados": site in state["pins"],
        "pantalla": module in state["screens"],
    }
    tier = next((name for name, key, _ in TIERS if key and criteria[key]), TIER_NAMES[-1])
    return {"site": site, "module": module, "reads": state["sites"][site], **criteria,
            "dependientes": len(dependents), "pins": state["pins"].get(site, []),
            "importado_por": state["importers"].get(module, 0), "es_un_programa": module in state["programs"],
            "nivel": tier}


def classification(state: Mapping) -> list:
    """Cada sitio con su coste, en el ORDEN DE MENOR COSTE: nivel, luego dependientes, luego lecturas, luego nombre.

    El orden es derivado, no elegido: cambia sólo si cambia una medición.
    """
    rows = [cost_of(site, state) for site in sorted(state["sites"])]
    rank = {name: index for index, name in enumerate(reversed(TIER_NAMES))}
    rows.sort(key=lambda row: (rank[row["nivel"]], row["dependientes"], row["reads"], row["site"]))
    return rows


def cheapest(rows) -> list:
    """Los sitios sin ningún bloqueo medido: los que se podrían enrutar sin tocar nada de lo que el encargo protege."""
    return [row for row in rows if row["nivel"] == TIER_NAMES[-1]]


def cheapest_reading(rows) -> dict:
    """Qué son, de verdad, los sitios sin bloqueo. La respuesta a «¿cuáles se podrían enrutar gratis?», con el número.

    Y con la trampa dicha: **ningún lector de la aplicación puede salir aquí, POR CONSTRUCCIÓN**, porque estar en el
    cierre de imports de una pantalla es uno de los cuatro bloqueos. La pregunta así formulada se contesta sola. La
    respuesta que sí decide algo es el nivel `N1_PANTALLA`: los sitios cuyo ÚNICO bloqueo medido es estar en una
    pantalla —sin persistencia, sin texto fijado y sin sello—, que son los lectores de la aplicación más baratos
    que hay.
    """
    free = cheapest(rows)
    screen_only = [row for row in rows if row["nivel"] == "N1_PANTALLA"]
    return {
        "sin_bloqueo_medido": len(free),
        "de_esos_que_nadie_importa": sum(1 for row in free if row["importado_por"] == 0),
        "de_esos_que_son_un_programa": sum(1 for row in free if row["es_un_programa"]),
        "de_esos_en_una_pantalla": sum(1 for row in free if row["pantalla"]),
        "lectores_de_la_aplicacion_sin_bloqueo": sum(1 for row in free if row["pantalla"]),
        "por_construccion": ("`pantalla` es uno de los cuatro bloqueos, así que ningún lector alcanzado por una "
                             "pantalla puede quedar sin bloqueo. Se dice para que el cero no se lea como una "
                             "medición que no es"),
        "la_respuesta_que_decide": {
            "nivel": "N1_PANTALLA",
            "sitios": len(screen_only),
            "que_son": ("lectores de la aplicación cuyo único bloqueo medido es estar en el cierre de imports de una "
                        "pantalla: no tocan la persistencia, ninguna prueba fija su texto y ningún digesto vivo "
                        "cubre sus bytes. Enrutarlos exige comprobar el comportamiento real, no mover un byte "
                        "sellado ni tocar un almacén"),
            "los_diez_primeros": [row["site"] for row in screen_only[:10]],
        },
    }


# == 10 · los controles: sin los dos extremos la clasificación no mide nada =====================================
#: El lector barato: lee el dominio, no lo llama nadie, no lo importa ninguna pantalla, ninguna prueba fija su
#: texto y sus bytes no entran en ningún digesto. Tiene que caer en el nivel más barato.
CHEAP_SOURCE = ('def presion_visible(state):\n'
                '    """Un lector que sólo lee."""\n'
                '    return state["observable"]["sbp"]\n')
#: El lector caro: lo mismo, pero sus bytes están sellados, su valor entra en la traza que se almacena y una
#: prueba fija su texto. Tiene que caer en el nivel más caro.
EXPENSIVE_SOURCE = ('def instantanea(state):\n'
                    '    return {"sbp": state["observable"]["sbp"], "map": state["observable"].get("map")}\n'
                    '\n'
                    '\n'
                    'def registrar(state, events):\n'
                    '    events.append({"trace_schema": "x", "estado": instantanea(state)})\n')


def controls() -> dict:
    """Los dos extremos, clasificados por el mismo código que clasifica el árbol."""
    cheap = synthetic_world({"un_lector_barato.py": CHEAP_SOURCE})
    expensive = synthetic_world(
        {"un_lector_caro.py": EXPENSIVE_SOURCE},
        sealed=("un_lector_caro.py",), screens=("un_lector_caro.py",),
        pins={"un_lector_caro.py::instantanea": ["una_prueba_que_fija_su_texto.py"]})
    cheap_rows = classification(cheap)
    expensive_rows = classification(expensive)
    return {
        "cheap": {"source": CHEAP_SOURCE, "rows": cheap_rows,
                  "expected": TIER_NAMES[-1],
                  "why": "no lo llama nadie, no está en ninguna pantalla, nada fija su texto y nada sella sus bytes"},
        "expensive": {"source": EXPENSIVE_SOURCE, "rows": expensive_rows,
                      "expected": TIER_NAMES[0],
                      "why": ("sus bytes están sellados, su valor entra por argumento en un registro de traza que se "
                              "almacena y una prueba fija su texto: los cuatro bloqueos a la vez")},
        "what_they_prove": ("que la clasificación distingue: el mismo código pone un extremo en el nivel más barato "
                            "y el otro en el más caro. Sin los dos extremos, un nivel no mide nada"),
    }


# == 11 · las compuertas que cualquier integración tendría que respetar =========================================
#: Cada compuerta con lo que comprueba y la función que la lee. La prueba de que sigue cerrada se corre, no se
#: declara: `gates()` las evalúa todas y dice el valor que encontró.
GATES = (
    ("COMMON_CORE_RUNTIME_AUTHORITY",
     "que el núcleo común no tenga autoridad en tiempo de ejecución; el motor de familias heredado sigue siendo la "
     "única autoridad"),
    ("core_lineage_ok",
     "que el núcleo activo sea un miembro CERTIFICADO del linaje, leído del registro REAL y nunca a través de una "
     "vista previa de certificación; es un REQUISITO y no una compuerta que deba seguir cerrada, así que su valor "
     "sigue al estado que el registro sellado del miembro activo declara: se cumple con una etapa CERTIFIED y no se "
     "cumple mientras una etapa recién abierta diga CANDIDATE, sin que eso abra nada"),
    ("runtime_authority.gate",
     "las diez condiciones de la autoridad acotada de desarrollo de presión de GI, evaluadas todas y no hasta el "
     "primer fallo"),
    ("MRS_PHASE3_GI_PILOT",
     "la configuración del piloto con residentes, apagada por omisión; el piloto sigue pospuesto"),
    ("may_read_evidence",
     "que el documento oficial del programa esté verificado; un marco provisional no puede leer la evidencia de "
     "ningún encuentro real"),
    ("may_be_read_formatively",
     "la primera de las dos aprobaciones del marco curricular; ninguna concedida"),
    ("may_assess_competence",
     "la segunda, que NO se sigue de la primera; ninguna concedida"),
    ("observable_view.live_field_mapping_blockers",
     "que ninguna superposición pueda escribirse en el campo vivo mientras queden lectores consecuentes sin "
     "enrutar; el conjunto NO está vacío"),
    ("application_module_count",
     "que esta capa no añada ningún módulo raíz sin prefijo `test_`: un registro sellado fija ese número y las "
     "guardas lo cuentan"),
)


def gates(root: pathlib.Path | None = None) -> dict:
    """Cada compuerta, leída: qué exige, qué valor tiene hoy y si sigue cerrada."""
    import curricular_registry as registry
    import gi_pilot
    import observable_view
    import runtime_authority
    import runtime_shadow
    import runtime_shadow_evidence

    #: La vista previa de certificación hace que un estado CANDIDATE se LEA como CERTIFIED dentro de una corrida de
    #: pruebas que la pida dos veces. Esta lectura usa el estado REAL —la función que el plugin guarda en `.real`—
    #: para que la compuerta diga lo mismo dentro y fuera de una vista previa, y para que el documento publicado no
    #: dependa de cómo se corrió la suite.
    real_status = getattr(runtime_shadow_evidence.successor_status, "real", runtime_shadow_evidence.successor_status)
    member = runtime_shadow.CORE_LINEAGE[-1]
    lineage_status = real_status(member)
    programs = registry.programs()
    gate = runtime_authority.gate(environ={}, unsupported=())
    modules = application_modules(root)
    mine = pathlib.Path(__file__).name
    readings = {
        "COMMON_CORE_RUNTIME_AUTHORITY": {
            "value": runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY, "closed": runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False},
        #: FD-A5-PROMO-02: esta fila dejó de ser una compuerta que debe seguir cerrada. Mientras la Enmienda 5 era
        #: un candidato, «cerrada» y «el requisito no se cumple» coincidían; con la promoción dejaron de coincidir, y
        #: contar un requisito CUMPLIDO como una compuerta abierta haría que `all_closed` dijera que algo que debía
        #: seguir cerrado se abrió. Lo que la fila protege —que el estado se lee del registro REAL y nunca de una
        #: vista previa— se sigue midiendo igual, con `real_status`.
        "core_lineage_ok": {
            "value": {"active_core": member.version_id, "real_status": lineage_status},
            "requirement_met": lineage_status == runtime_shadow.CERTIFIED,
            "must_stay_closed": False,
            "closed": lineage_status != runtime_shadow.CERTIFIED},
        #: El valor que se publica es estable: `granted` y cuántas condiciones se evalúan. CUÁLES fallan depende de
        #: si la corrida pidió la vista previa de certificación —con ella, `phase2_digest` se tiene—, así que la
        #: lista va aparte y no entra en el documento: un documento cuyos bytes cambiaran según cómo se corrió la
        #: suite no sería reproducible.
        "runtime_authority.gate": {
            "value": {"granted": bool(gate.granted), "conditions": len(gate.conditions)},
            "detail": {"conditions_that_fail": sorted(name for name, held in gate.conditions.items() if not held),
                       "depends_on_the_preview": True},
            "closed": not gate.granted},
        "MRS_PHASE3_GI_PILOT": {
            "value": bool(gi_pilot.evaluate(environ={}, accounts=False, on_cloud=False).get("enabled")),
            "closed": not gi_pilot.evaluate(environ={}, accounts=False, on_cloud=False).get("enabled")},
        "may_read_evidence": {
            "value": {name: bool(registry.may_read_evidence(program)) for name, program in sorted(programs.items())},
            "closed": not all(registry.may_read_evidence(program) for program in programs.values())},
        "may_be_read_formatively": {
            "value": {name: bool(registry.may_be_read_formatively(program)) for name, program in sorted(programs.items())},
            "closed": not any(registry.may_be_read_formatively(program) for program in programs.values())},
        "may_assess_competence": {
            "value": {name: bool(registry.may_assess_competence(program)) for name, program in sorted(programs.items())},
            "closed": not any(registry.may_assess_competence(program) for program in programs.values())},
        "observable_view.live_field_mapping_blockers": {
            "value": len(observable_view.live_field_mapping_blockers()),
            "closed": bool(observable_view.live_field_mapping_blockers())},
        "application_module_count": {
            "value": len([path for path in pathlib.Path(root or ROOT).glob("*.py")
                          if not path.name.startswith("test_")]),
            "closed": mine not in modules},
    }
    rows = [{"gate": name, "checks": checks, "must_stay_closed": True, **readings[name]} for name, checks in GATES]
    return {"gates": rows,
            "requirements_met": [row["gate"] for row in rows
                                 if not row["must_stay_closed"] and row.get("requirement_met")],
            "the_authority_gate_detail_is_not_published": ("cuáles de las diez condiciones fallan depende de si la "
                                                          "corrida pidió la vista previa de certificación, así que "
                                                          "no va en el documento; `granted` no depende de ella"),
            "all_closed": all(row["closed"] for row in rows if row["must_stay_closed"]),
            "what_all_closed_covers": ("sólo las filas que DEBEN seguir cerradas. Una fila que es un requisito y ya "
                                       "se cumple se publica en `requirements_met` y no cuenta como compuerta "
                                       "abierta; cuáles son unas y otras está declarado, no se deduce del valor"),
            "how_it_is_checked": ("cada compuerta se LEE de donde vive y se evalúa aquí; ninguna se declara cerrada "
                                  "sin su valor al lado. Medir una compuerta no la abre")}


# == 12 · las ocho piezas: qué falta, separando código, decisión y autorización =================================
#: Para cada pieza del apartado 8: qué falta para que llegue a una pantalla real, en tres cubos que no se mezclan.
#: El alcance y las compuertas NO se escriben aquí: se leen de la medición ya publicada de la distancia.
MISSING: dict = {
    "fisiologia_certificada": {
        "codigo": ("una vista explícita del dominio de presión, como la que `mental_status` ya tiene: una función "
                   "por la que cada lector pide el valor PARA SÍ y recibe el heredado mientras nadie decida otra "
                   "cosa, y el enrutado de los lectores por el orden que mide esta capa"),
        "decision_docente": ("qué lectores pueden ver un valor del núcleo y cuáles quedan congelados al heredado; "
                             "hoy el equivalente de `COMMON_VIEW_READERS` estaría vacío, igual que para la "
                             "consciencia"),
        "autorizacion": ("ninguna: enrutar un lector detrás de una vista que devuelve el valor heredado no amplía "
                         "ninguna autoridad. Darle autoridad en tiempo de ejecución sí, y eso exige las diez "
                         "condiciones de la compuerta y un núcleo activo CERTIFICADO"),
    },
    "intervenciones_disponibles": {
        "codigo": "ninguno medido: llega a 13 pantallas y el motor heredado las ejecuta hoy",
        "decision_docente": ("qué intervenciones del núcleo común que el motor heredado no ejecuta se declaran "
                             "disponibles, y en qué familia"),
        "autorizacion": "ampliar la autoridad más allá de la excepción acotada de presión y norepinefrina de GI",
    },
    "captura_del_razonamiento": {
        "codigo": "ninguno medido: llega a 13 pantallas y el registro determinista ya toma el razonamiento expresado",
        "decision_docente": ("si el razonamiento se le pide al residente en algún momento más del encuentro, que es "
                             "un cambio de pantalla"),
        "autorizacion": "ninguna para lo que ya hay",
    },
    "evolucion_del_paciente": {
        "codigo": ("la vista explícita del dominio de presión es la misma pieza: hoy la evolución que el residente "
                   "ve la escribe el motor heredado y el núcleo corre al lado sin autoridad"),
        "decision_docente": "qué familias se abren a la sombra, y con qué fisiología de arribo",
        "autorizacion": "migrar fisiología más allá del trabajo en sombra aprobado expresamente",
    },
    "management_trace": {
        "codigo": "ninguno medido: el registro determinista está en dos pantallas reales y sin IA",
        "decision_docente": "la política de retención, que es institucional y sigue pendiente por indicación expresa",
        "autorizacion": "ninguna para lo que ya hay",
    },
    "retroalimentacion_formativa": {
        "codigo": ("la lectura curricular existe y NINGUNA pantalla la llama: enchufarla es la pieza de código que "
                   "falta"),
        "decision_docente": "aprobar un marco para lectura formativa, que es la primera de las dos aprobaciones",
        "autorizacion": ("`may_be_read_formatively`; evaluar competencia es una SEGUNDA decisión que no se sigue de "
                         "la primera"),
    },
    "objetivos_curriculares": {
        "codigo": "ninguno medido para Urgencia: 11 competencias y 33 comportamientos declarados, 25 vinculados",
        "decision_docente": ("verificar el documento oficial de Interna / Hospital Medicine, que hoy hace que su "
                             "marco sea provisional y no pueda leer la evidencia de ningún encuentro real"),
        "autorizacion": "`may_read_evidence` por programa",
    },
    "generacion_de_casos": {
        "codigo": ("la máquina de estados existe y se detiene antes de ESCRIBIR el caso: faltan el redactor de la "
                   "narrativa y la fisiología de arribo del caso nuevo, que hoy nadie escribe"),
        "decision_docente": ("la validación clínica del caso generado, que es la etapa que ningún estado de la "
                             "máquina alcanza"),
        "autorizacion": ("ninguna concedida: NINGÚN estado del proceso habilita el uso con residentes, y por eso "
                         "que no llegue a una pantalla es coherente y no un defecto"),
    },
}


def pieces() -> dict:
    """Las ocho piezas, con el alcance ya medido y lo que falta en tres cubos que no se mezclan."""
    import test_integration_distance_analysis as distance
    measured_distance = distance.distancia()
    out = {}
    for name, data in measured_distance["piezas"].items():
        out[name] = {"llega_a_una_pantalla": data["llega_a_una_pantalla"],
                     "desde_cuantas_pantallas": data["desde_cuantas_pantallas"],
                     "compuertas_que_nombra": data["compuertas_que_nombra"],
                     "falta": MISSING[name]}
    return {"pantallas_consideradas": len(measured_distance["pantallas_consideradas"]), "piezas": out,
            "the_three_buckets": ("código es lo que alguien tendría que escribir; decisión docente es lo que nadie "
                                 "ha decidido; autorización es lo que una compuerta publicada exige. No se mezclan "
                                 "porque confundirlos es lo que hace parecer que falta código cuando falta permiso")}


# == 13 · todo lo medido, en una estructura =====================================================================
def measured(root: pathlib.Path | None = None) -> dict:
    """Todo lo que este módulo mide. Nada de aquí se teclea: sale del árbol, del grafo o de las compuertas."""
    state = world(root)
    rows = classification(state)
    by_tier = {name: [row["site"] for row in rows if row["nivel"] == name] for name in TIER_NAMES}
    return {
        "schema": SCHEMA, "state": PROPOSED, "what_it_is_not": WHAT_IT_IS_NOT,
        "fields": list(FIELDS),
        "census": {
            "application_root_modules": len(state["sources"]),
            #: El número que cuentan las guardas y que un registro sellado nombra incluye `conftest.py`; el conjunto
            #: que mide esta capa lo excluye, igual que `test_tone_pathway_analysis.application_modules()`. Los dos
            #: se dicen para que 350 y 351 no parezcan una contradicción.
            "root_modules_the_guard_counts": len([path for path in pathlib.Path(root or ROOT).glob("*.py")
                                                  if not path.name.startswith("test_")]),
            "modules_that_read": len({site.split("::", 1)[0] for site in state["sites"]}),
            "sites_that_read": len(state["sites"]),
            "reads": sum(state["sites"].values()),
            #: FD-ROUTE-01 (adaptación declarada): ya no es un cero escrito a mano. El primer lote experimental
            #: de enrutado enrutó lectores del dominio por la vista explícita `physiology_view`, así que el
            #: número se LEE de la vista. Si mañana se enruta otro lector, este censo lo dice solo.
            "routed_readers": len(__import__("physiology_view").ROUTED_READERS),
            "how_it_is_counted": ("por AST: `x[\"sbp\"]` y `x.get(\"sbp\")` como nodos, atribuidos a la función que "
                                  "los contiene. El censo de `TD-290` era textual y por módulo"),
        },
        "graph": {"nodes": len(state["graph"]), "edges": sum(len(v) for v in state["graph"].values()),
                  "limits": list(GRAPH_LIMITS),
                  "dependents_are_a_lower_bound": True},
        "persistence": {"rules": list(PERSISTENCE_RULES),
                        "entry_points": len(state["persistence_entry_points"]),
                        "sites_that_feed_it": len(state["feeds_persistence"]),
                        "reader_sites_that_feed_it": sum(1 for row in rows if row["persistencia"])},
        "seal": {"rules": list(SEAL_RULES), "modules": sorted(_sealed_names()),
                 "reader_modules_sealed": sorted({row["module"] for row in rows if row["sello"]})},
        "screen": {"means": SCREEN_MEANS, "modules_reached": len(state["screens"]),
                   "reader_sites_on_a_screen": sum(1 for row in rows if row["pantalla"])},
        "pins": {"reader_sites_pinned": sum(1 for row in rows if row["bytes_fijados"])},
        "tiers": [{"nivel": name, "bloqueo": key, "que_significa": why, "sitios": len(by_tier[name])}
                  for name, key, why in TIERS],
        "order": [{"site": row["site"], "nivel": row["nivel"], "dependientes": row["dependientes"],
                   "reads": row["reads"]} for row in rows],
        "cheapest": [row["site"] for row in cheapest(rows)],
        "cheapest_reading": cheapest_reading(rows),
        "controls": controls(),
        "gates": gates(root),
        "pieces": pieces(),
        "records_that_name_the_tree": records_that_name_the_tree(root),
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "writes_to_any_store": False},
    }


def fingerprint(found: Mapping) -> str:
    """El digesto de lo que el documento ENSEÑA. No entra la versión del código: cambia con una MEDICIÓN."""
    body = {
        "census": {key: found["census"][key] for key in ("application_root_modules", "root_modules_the_guard_counts",
                                                         "modules_that_read", "sites_that_read", "reads",
                                                         "routed_readers")},
        "tiers": {row["nivel"]: row["sitios"] for row in found["tiers"]},
        "cheapest": found["cheapest"],
        "cheapest_reading": {key: found["cheapest_reading"][key]
                             for key in ("sin_bloqueo_medido", "de_esos_que_nadie_importa",
                                         "lectores_de_la_aplicacion_sin_bloqueo")}
                            | {"n1": found["cheapest_reading"]["la_respuesta_que_decide"]["sitios"]},
        "order": [row["site"] for row in found["order"]],
        "seal": found["seal"]["reader_modules_sealed"],
        "persistence": found["persistence"]["reader_sites_that_feed_it"],
        "pins": found["pins"]["reader_sites_pinned"],
        "gates": {row["gate"]: row["closed"] for row in found["gates"]["gates"]},
        "pieces": {name: data["desde_cuantas_pantallas"] for name, data in found["pieces"]["piezas"].items()},
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


# == 14 · el documento ==========================================================================================
#: Dónde vive el documento publicado. Una prueba compara sus bytes con los de `render_all()`.
DOCUMENT = "docs/PHASE3_INTEGRATION_COST.md"

HEADER = """# Fase 3 · Qué costaría enrutar cada lector, medido (2026-12-22)

**Estado: medición.** Ningún lector enrutado, ninguna pantalla cambiada, ninguna persistencia tocada, ninguna
compuerta cruzada. El apartado 8 del mandato pide integrar ocho cosas «respetando las compuertas existentes»; lo que
faltaba para **decidir** por dónde se empieza no era otra cuenta de cuántos lectores hay —`TD-290` ya la dio— sino
cuánto cuesta cada uno.
"""

APPENDIX = """## Apéndice · cómo se reproduce

Arnés `test_integration_cost_analysis.py`; pruebas `test_integration_cost.py`. Esquema `{schema}`. Llamadas de IA:
**{calls}**. Huella de la medición: `{fingerprint}`.

La huella cubre lo que este documento enseña —el censo, los niveles, el orden, las compuertas y el alcance de las
ocho piezas— y **no** la versión del código: cambia cuando cambia una medición, no cuando cambia el commit.
"""


def _si(value: Any) -> str:
    return "sí" if value else "no"


def _mayuscula(text: str) -> str:
    """La primera letra en mayúscula, para una frase que en la estructura va en minúscula."""
    return text[:1].upper() + text[1:] if text else text


def _records_line(found: Mapping) -> str:
    """La frase de los registros que nombran el árbol, con sus números medidos y no escritos."""
    records = found["records_that_name_the_tree"]
    counts = sorted({count for value in records["records"].values() for count in value})
    return (f"{len(records['records'])} registros de `docs/revision/` guardan el digesto del código que los generó, "
            f"y el número de módulos que guardaron ({', '.join(str(count) for count in counts)}) ya no es el de hoy "
            f"({records['modules_in_the_tree_today']}).")


def _batches() -> str:
    """Los lotes de enrutado que hay, derivados de la vista y no escritos a mano."""
    import physiology_view
    return (f"el primer lote de {len(physiology_view.FIRST_BATCH)} y el segundo de "
            f"{len(physiology_view.SECOND_BATCH)}")


def render_census(found: Mapping) -> str:
    census, graph = found["census"], found["graph"]
    lines = ["## 1 · El censo, ahora por función y por AST", "",
             "`TD-290` contó **56 módulos** y **445 lecturas** por coincidencia textual, y lo declaró cota inferior.",
             "Medido por AST, atribuyendo cada lectura a la función que la contiene:", "",
             "| | `TD-290` (textual, por módulo) | aquí (AST, por función) |", "|---|---|---|",
             f"| módulos raíz de la aplicación | 351 | {census['application_root_modules']} + `conftest.py` = "
             f"{census['root_modules_the_guard_counts']} |",
             f"| módulos que leen el dominio | 56 | {census['modules_that_read']} |",
             f"| lecturas | 445 | {census['reads']} |",
             f"| **sitios** (`módulo.py::función`) | no medido | **{census['sites_that_read']}** |",
             f"| enrutados por una vista explícita | 0 | **{census['routed_readers']}** |", "",
             # FD-ROUTE-01 (adaptación declarada): esta diferencia era de un módulo y tres lecturas, y la frase lo
             # decía con las dos cifras escritas a mano. Al abrirse el primer lote de enrutado dejó de ser cierta, así
             # que ahora las cifras se derivan y se nombran las DOS causas, que no son la misma cosa.
             f"La diferencia es de **{56 - census['modules_that_read']} módulos y {445 - census['reads']} "
             "lecturas**, y tiene dos causas que conviene no mezclar:", "",
             "- `regression_v06019_neuro_hypotension.py` no lee el dominio: **fija el texto** de quien lo lee",
             "  (`'current_map < 45 or o[\"sbp\"] < 70' in src`), y el censo textual contaba ese literal como una",
             "  lectura. Es el mismo mecanismo que aquí se mide como bloqueo de nivel 2, visto desde el otro lado;",
             f"- los **{census['routed_readers']}** lectores que los lotes de enrutado del dominio de presión "
             f"(FD-ROUTE-01, {_batches()}) pasaron por la",
             "  vista explícita ya no leen el campo con un subíndice, así que este censo deja de contarlos. Algunos",
             "  siguen siendo un sitio porque la **escritura** en el campo vivo también es un subíndice, y esta",
             "  medida cuenta nodos y no contextos de lectura.", "",
             f"El grafo de llamadas tiene **{graph['nodes']} nodos** y **{graph['edges']} aristas** resueltas, y no",
             "resuelve:", ""]
    # `TD-498`: hasta el 2026-12-27 el documento publicado traía 2704 nodos y 7461 aristas, medidos sobre la línea
    # phase-5 **antes** de la consolidación: números que ya no describían ningún árbol existente, porque la fusión
    # trajo los módulos de la otra línea. Se **regenera**, que es como se repara un documento generado, y se dice de
    # dónde venía la diferencia en vez de dejarla sin explicar.
    lines += ["> Las cifras de arriba se re-midieron el 2026-12-27 sobre el árbol fusionado. Las anteriores --2704",
              "> nodos y 7461 aristas-- se habían medido antes de la consolidación, sobre una de las dos líneas, de",
              "> modo que no describían el árbol que hay. La diferencia es la plomería de las pantallas que la",
              "> consolidación trajo, no un cambio del motor; lo que la medida sigue sin resolver es lo de abajo.", ""]
    lines += [f"- {limit};" for limit in graph["limits"]]
    lines += ["", "de modo que el número de dependientes de cada sitio es una **cota inferior**, igual que el censo",
              "textual lo era del número de lectores."]
    return "\n".join(lines)


def render_criteria(found: Mapping) -> str:
    lines = ["## 2 · Los cinco criterios, y por qué cada uno es medible", "",
             "| criterio | qué se mide exactamente |", "|---|---|",
             "| `sello` | los bytes del módulo entran en un digesto que una prueba **viva** exige reproducir |",
             "| `persistencia` | el valor llega a algo que se almacena, por llamada o **por argumento** |",
             "| `bytes_fijados` | una prueba que **abre** este módulo fija un literal dentro de estas líneas |",
             "| `pantalla` | el módulo está en el cierre de imports de alguna de las 21 pantallas reales |",
             "| `dependientes` | cuántas funciones llaman a ésta, transitivamente |", "",
             f"**El sello no es «lo nombra un registro sellado».** {_records_line(found)} El contrato de versionado",
             "dice que un registro generado es inmutable y que una representación nueva es un registro **sucesor**:",
             "ese digesto describe el código de su día. Si contara como sello, **todo** el árbol sería caro y la",
             "medida no distinguiría nada. Lo que sí bloquea:", ""]
    lines += [f"- {rule};" for rule in found["seal"]["rules"]]
    lines += ["", "que en el dominio de presión alcanza a **" + str(len(found["seal"]["reader_modules_sealed"]))
              + " módulos lectores**: " + ", ".join(f"`{name}`" for name in found["seal"]["reader_modules_sealed"])
              + ".", "",
              "**La persistencia se mide con dos caminos, y el segundo es decisivo.** Los puntos de entrada se",
              "derivan por AST (" + str(found["persistence"]["entry_points"]) + " sitios):", ""]
    lines += [f"- {rule};" for rule in found["persistence"]["rules"]]
    lines += ["", "y un valor llega a ellos llamándolos o **siendo su argumento**:",
              "`record_management_trace(..., management_state_snapshot(state))` no llama al lector, lo recibe. Sin",
              "esa segunda regla, uno de los dos lectores que el encargo nombra saldría barato.", "",
              "**`pantalla` es una cota SUPERIOR de «cambia lo que el residente ve»**, y no la misma cosa: una",
              "vista que devuelve el valor heredado mientras no haya superposición no cambia ninguna pantalla, que",
              f"es lo que `observable_view.py` ya hace con `mental_status`. Las pantallas alcanzan",
              f"**{found['screen']['modules_reached']} módulos** del árbol."]
    return "\n".join(lines)


def render_tiers(found: Mapping) -> str:
    lines = ["## 3 · Los niveles, derivados y no elegidos", "",
             "El nivel de un sitio es el del bloqueo **más caro** que esté presente. No es una suma de puntos:",
             "sumar exigiría pesos, y los pesos serían el juicio que esta medida evita. Los dependientes no definen",
             "nivel; ordenan dentro de uno.", "",
             "| nivel | bloqueo | sitios | qué significa |", "|---|---|---|---|"]
    for row in found["tiers"]:
        bloqueo = f"`{row['bloqueo']}`" if row["bloqueo"] else "—"
        lines.append(f"| `{row['nivel']}` | {bloqueo} | **{row['sitios']}** | {row['que_significa']} |")
    lines += ["", "### El orden de menor coste empieza por los 20 primeros",
              "", "| # | sitio | nivel | dependientes | lecturas |", "|---|---|---|---|---|"]
    for index, row in enumerate(found["order"][:20], start=1):
        lines.append(f"| {index} | `{row['site']}` | `{row['nivel']}` | {row['dependientes']} | {row['reads']} |")
    lines += ["", "### Y los cinco más caros", "", "| sitio | nivel | dependientes |", "|---|---|---|"]
    for row in found["order"][-5:]:
        lines.append(f"| `{row['site']}` | `{row['nivel']}` | {row['dependientes']} |")
    lines += ["",
              "El sitio más caro del árbol es `clinical_cases.py::_from_catalog`: sellado por el congelamiento de la",
              "Fase 2 y con el mayor número de dependientes medido. El de la persistencia que el encargo nombra",
              "—`app.py::learner_vitals_snapshot` y `app.py::management_state_snapshot`— cae en `N3_PERSISTENCIA`",
              "**sin que nadie lo pusiera ahí**: la clasificación los encontró."]
    return "\n".join(lines)


def render_free(found: Mapping) -> str:
    reading = found["cheapest_reading"]
    decide = reading["la_respuesta_que_decide"]
    lines = ["## 4 · Qué se podría enrutar sin tocar la persistencia, la pantalla ni un byte sellado", "",
             f"**{reading['sin_bloqueo_medido']} sitios de {found['census']['sites_that_read']}** no tienen "
             "ningún bloqueo medido. Y el número que de verdad contesta la pregunta es otro:", "",
             f"- de esos {reading['sin_bloqueo_medido']}, **{reading['de_esos_que_nadie_importa']}** están en "
             "módulos que **nadie importa** —arneses de regresión y herramientas de línea de comandos— y que la",
             "  aplicación no ejecuta: enrutarlos no acerca nada a ninguna pantalla;",
             f"- **lectores de la aplicación sin ningún bloqueo: {reading['lectores_de_la_aplicacion_sin_bloqueo']}**.",
             "", f"Y ese cero **no es un hallazgo**: {reading['por_construccion']}.", "",
             f"La respuesta que sí decide algo es el nivel siguiente: **{decide['sitios']} sitios** cuyo único",
             "bloqueo medido es estar en una pantalla. " + _mayuscula(decide["que_son"].split(": ", 1)[1])
             + ".",
             "", "Los diez primeros de ese nivel, en el orden derivado:", ""]
    lines += [f"- `{site}`;" for site in decide["los_diez_primeros"]]
    lines += ["", "Ése es el primer lote que una decisión docente podría mirar: **no toca la persistencia, no rompe",
              "ninguna prueba de texto y no mueve ningún byte que un digesto vivo cubra.** Lo que sí exige es",
              "comprobar el comportamiento real, porque una pantalla los alcanza."]
    return "\n".join(lines)


def render_controls(found: Mapping) -> str:
    controls = found["controls"]
    cheap = controls["cheap"]["rows"][0]
    expensive = sorted(controls["expensive"]["rows"], key=lambda row: row["site"])
    lines = ["## 5 · Los dos controles, sin los cuales la clasificación no mide nada", "",
             _mayuscula(controls["what_they_prove"]) + ".", "",
             "| control | sitio | sello | persistencia | bytes fijados | pantalla | nivel |",
             "|---|---|---|---|---|---|---|",
             f"| barato | `{cheap['site']}` | {_si(cheap['sello'])} | {_si(cheap['persistencia'])} | "
             f"{_si(cheap['bytes_fijados'])} | {_si(cheap['pantalla'])} | `{cheap['nivel']}` |"]
    for row in expensive:
        lines.append(f"| caro | `{row['site']}` | {_si(row['sello'])} | {_si(row['persistencia'])} | "
                     f"{_si(row['bytes_fijados'])} | {_si(row['pantalla'])} | `{row['nivel']}` |")
    lines += ["", "Los dos se clasifican con **el mismo código** que clasifica el árbol, sobre fuentes sintéticas que",
              "no están en el repositorio. El caro ejercita la regla del argumento: su lector entra en el registro",
              "de traza **como argumento** de quien lo almacena, que es exactamente la forma que un grafo de",
              "llamadas no ve."]
    return "\n".join(lines)


def render_pieces(found: Mapping) -> str:
    lines = ["## 6 · Las ocho piezas del apartado 8: qué falta, en tres cubos que no se mezclan", "",
             _mayuscula(found["pieces"]["the_three_buckets"]) + ".", "",
             "| pieza | pantallas | código | decisión docente | autorización |", "|---|---|---|---|---|"]
    for name, data in found["pieces"]["piezas"].items():
        falta = data["falta"]
        lines.append(f"| `{name}` | {data['desde_cuantas_pantallas']} de "
                     f"{found['pieces']['pantallas_consideradas']} | {falta['codigo']} | "
                     f"{falta['decision_docente']} | {falta['autorizacion']} |")
    lines += ["",
              "**`generacion_de_casos` llega a 0 pantallas, y lo que falta es concreto:** la máquina de estados",
              "existe y se detiene antes de **escribir** el caso; faltan el redactor de la narrativa y la fisiología",
              "de arribo del caso nuevo, que hoy nadie escribe. Lo que **no** falta es permiso para enchufarla:",
              "ningún estado del proceso habilita el uso con residentes, así que no llegar a una pantalla es hoy",
              "coherente y no un defecto."]
    return "\n".join(lines)


def render_gates(found: Mapping) -> str:
    lines = ["## 7 · Las compuertas que cualquier integración tendría que respetar, leídas", "",
             _mayuscula(found["gates"]["how_it_is_checked"]) + ".", "",
             "| compuerta | qué comprueba | valor hoy | ¿sigue cerrada? |", "|---|---|---|---|"]
    met = set(found["gates"]["requirements_met"])
    for row in found["gates"]["gates"]:
        value = row["value"]
        if isinstance(value, dict):
            shown = ", ".join(f"{key}: {value[key]}" for key in sorted(value))
        else:
            shown = str(value)
        shown = shown.replace("|", "/")
        estado = "requisito **cumplido**" if row["gate"] in met else _si(row["closed"])
        lines.append(f"| `{row['gate']}` | {row['checks']} | `{shown}` | {estado} |")
    lines += ["", f"**Todas las que deben seguir cerradas lo están: {_si(found['gates']['all_closed'])}.** "
              + _mayuscula(found["gates"]["what_all_closed_covers"]) + ". Cada una tiene su prueba en",
              "`test_integration_cost.py`, y `COMMON_CORE_RUNTIME_AUTHORITY` se lee y se afirma en `False`.", "",
              "Dos lecturas se hacen con cuidado y hay que decirlo. El estado del linaje se lee del registro **real**",
              "y nunca a través de la vista previa de certificación, que dentro de una corrida de pruebas hace que un",
              "estado CANDIDATE se lea como CERTIFIED. Y de la compuerta de la autoridad se publica `granted` y",
              "cuántas condiciones se evalúan, no cuáles fallan: " + found["gates"]["the_authority_gate_detail_is_not_published"] + "."]
    return "\n".join(lines)


def render_not_done(found: Mapping) -> str:
    return "\n".join([
        "## 8 · Lo que esta capa NO hizo",
        "",
        "- **No enrutó ningún lector.** Los 0 enrutados del censo siguen siendo 0 después de este trabajo.",
        "- **No cambió ninguna pantalla** y **no tocó la persistencia**: no importa ninguna pantalla y no escribe en",
        "  ningún almacén. Lo único que escribe este arnés es este documento, con `write_document()`, que ninguna",
        "  prueba llama para comprobar nada; una prueba comprueba que la medición en sí no escribe.",
        "- No tocó `clinical_core/`, el lector, `active_order_context.py`, `validation/`, los baselines ni ningún",
        "  registro sellado de `docs/revision/`.",
        "- No eligió ni calibró ningún parámetro, no amplió ninguna autoridad, no tocó ninguna concesión ni",
        "  instantánea, no inició el piloto y no cambió ninguna puntuación.",
        "- **Sin IA**: " + str(found["deterministic"]["model_calls"]) + " llamadas, y una prueba lo comprueba por AST.",
        "- No dice que un lector **deba** enrutarse, ni en qué orden hay que hacerlo: dice lo que cuesta cada uno.",
        "  Elegir el lote es una decisión docente, y esta capa existe para que sea decidible, no para tomarla.",
    ])


def render_all(root: pathlib.Path | None = None) -> str:
    """El documento entero, derivado de la medición."""
    found = measured(root)
    body = "\n\n".join((render_census(found), render_criteria(found), render_tiers(found), render_free(found),
                        render_controls(found), render_pieces(found), render_gates(found), render_not_done(found)))
    appendix = APPENDIX.format(schema=SCHEMA, calls=found["deterministic"]["model_calls"],
                               fingerprint=fingerprint(found))
    return f"{HEADER}\n{body}\n\n{appendix}"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    base = pathlib.Path(root or ROOT)
    path = base / DOCUMENT
    path.write_text(render_all(base), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
