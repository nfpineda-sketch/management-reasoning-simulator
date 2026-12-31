"""FD-ROUTE2-01: EL CRITERIO DE PRIORIZACIÓN DEL ENRUTADO, cruzando las cinco columnas que el mandato nombra.

QUÉ ES. La decisión docente del 2026-12-22 resolvió `FD-ROUTE-10` —de qué sale el segundo lote— a favor del cruce:
«el segundo lote y los siguientes se prioricen cruzando coste de integración, relevancia clínica, dependencias
arquitectónicas, frecuencia de ejecución real e impacto sobre la experiencia del encuentro», y añadió el límite que
ordena todo lo demás: «no dediques esfuerzo prioritario a migrar código que ningún encuentro utiliza».

Este arnés es ese criterio, implementado. No es una opinión sobre el orden: las cinco columnas se MIDEN, el orden
sale de ellas y el segundo lote es el prefijo elegible de ese orden. `physiology_view.SECOND_BATCH` tiene que ser,
exactamente, lo que esta tabla devuelve, y una prueba lo comprueba.

DE DÓNDE SALE CADA COLUMNA, Y QUÉ MIDE EXACTAMENTE:

  - `coste_de_integracion`: el nivel `N0`–`N4` de `test_integration_cost_analysis`, que es el bloqueo más caro
    presente. Ya estaba medido; aquí se reutiliza sin recalcularlo.
  - `frecuencia_de_ejecucion`: las llamadas al sitio en dos encuentros completos, medidas corriendo la aplicación
    con `sys.setprofile` y `threading.setprofile`. No se mide aquí: se LEE del registro
    `docs/revision/PHASE5_ROUTING_EXECUTION_FREQUENCY.json`, que dice sobre qué commit, con qué perfiles y con qué
    límite se midió. Correr dos encuentros dentro de una prueba costaría minutos y la medida no cambia por eso.
  - `relevancia_clinica`: por AST, qué hace el sitio con el valor. Cuántos de los tres canales lee; si alguna
    lectura entra en una COMPARACIÓN (el sitio DECIDE sobre la presión) y si alguna se convierte en TEXTO (el sitio
    la PRESENTA). Un sitio que decide y presenta no es lo mismo que uno que copia el valor de un diccionario a otro.
  - `dependencias_arquitectonicas`: los bloqueos de estructura, nombrados y no sumados: los dependientes
    transitivos (cota inferior, por los límites del grafo), si el módulo está en la capa declarada de la Fase 3
    —enrutarlo obliga a la vista a entrar en ella y mueve un digesto publicado—, si sus bytes están sellados, y si
    la función RECIBE EL ESTADO o sólo un observable, que es lo que decide si la vista puede decirle de qué motor
    viene el valor (`FD-ROUTE-09`).
  - `impacto_en_la_experiencia`: el refinamiento honesto de `pantalla`, que la capa de coste ya declaraba COTA
    SUPERIOR. Aquí es la conjunción de tres cosas medidas: el encuentro EJECUTA el sitio, el sitio convierte el
    valor en TEXTO, y su módulo está en el cierre de imports de una pantalla. Sigue siendo una cota superior —que
    un valor se vuelva texto no prueba que ese texto llegue a la pantalla—, pero es mucho más estrecha.

LA REGLA DEL ORDEN, ESCRITA Y NO ELEGIDA CASO A CASO:

  1. primero se parte por la frecuencia: lo que ningún encuentro ejecuta va al final, por mandato expreso;
  2. dentro de lo ejecutado, primero el coste más barato;
  3. a igual coste, primero el de más impacto en la experiencia;
  4. a igual impacto, primero el de menos dependencias arquitectónicas;
  5. a igual dependencia, primero el de más relevancia clínica;
  6. y el nombre, para que el orden sea total y reproducible.

QUÉ NO HACE. No enruta nada, no cambia ninguna pantalla, no escribe en ningún almacén, no amplía ninguna autoridad
y no llama a ninguna IA. Lee el árbol, lee un registro de medición y cruza columnas.
"""
import ast
import hashlib
import json
import pathlib
import unittest

import test_integration_cost_analysis as cost

SCHEMA = "routing_priority_v1"
ROOT = pathlib.Path(__file__).resolve().parent
RECORD = "docs/revision/PHASE5_ROUTING_EXECUTION_FREQUENCY.json"
DOCUMENT = "docs/PHASE5_ROUTING_PRIORITY.md"
FIELDS = cost.FIELDS

#: Las cinco columnas, con lo que mide cada una. El mandato las nombra; aquí cada una tiene su medida.
COLUMNS = (
    ("coste_de_integracion", "el nivel `N0`–`N4` del bloqueo más caro presente, reutilizado de la capa de coste"),
    ("relevancia_clinica", "cuántos de los tres canales lee, y si DECIDE sobre la presión y/o la PRESENTA, por AST"),
    ("dependencias_arquitectonicas",
     "dependientes transitivos, capa declarada de la Fase 3, sello, y si recibe el estado o sólo un observable"),
    ("frecuencia_de_ejecucion", "las llamadas al sitio en dos encuentros completos, medidas con un perfilador"),
    ("impacto_en_la_experiencia", "ejecutado × se vuelve texto × alcanzado por una pantalla"),
)

#: Lo que el mandato prohíbe priorizar, dicho donde se aplica.
NOT_A_PRIORITY = ("No dediques esfuerzo prioritario a migrar código que ningún encuentro utiliza: un sitio con "
                  "frecuencia 0 va al FINAL del orden, cualquiera que sea su coste.")
#: Y por qué los niveles caros quedan fuera de ESTE lote, que no es un juicio sobre su valor.
OUT_OF_SCOPE = {
    "N4_SELLADO": ("sus bytes entran en un digesto que una prueba viva exige reproducir: enrutarlo exige una "
                   "sucesión declarada y una decisión docente, como la del lector de órdenes"),
    "N3_PERSISTENCIA": ("el valor llega a lo que se almacena: cambiarlo cambia la evidencia de la que cuelgan la "
                        "traza determinista y los registros ya escritos, y este ciclo no toca la persistencia"),
}
ELIGIBLE_TIERS = tuple(name for name in cost.TIER_NAMES if name not in OUT_OF_SCOPE)


# == 1 · la frecuencia de ejecución, leída del registro =========================================================
def first_execution_record(root: pathlib.Path | None = None) -> dict:
    """La PRIMERA representación de la medición de frecuencia, tal como se selló el 2026-12-22."""
    return json.loads((pathlib.Path(root or ROOT) / RECORD).read_text(encoding="utf-8"))


def execution_record(root: pathlib.Path | None = None) -> dict:
    """El registro VIGENTE de la medición de frecuencia: sobre qué commit, con qué perfiles y con qué límite.

    Desde el 2026-12-23 es el sucesor (`EXECUTION_SUCCESSOR`): la promoción de la Enmienda 5 cambió uno de los tres
    archivos que nombran al código generador, así que el contrato pide una representación nueva. Las cifras son las
    mismas, **copiadas y no recalculadas**; la primera representación sigue donde estaba, byte por byte.
    """
    return json.loads((pathlib.Path(root or ROOT) / EXECUTION_SUCCESSOR).read_text(encoding="utf-8"))


def execution_calls(record) -> dict:
    """`{"módulo.py::función": llamadas totales en los dos encuentros}`."""
    return {site: sum(int(value) for value in counts.values()) for site, counts in record["calls"].items()}


# == 2 · relevancia clínica: qué hace el sitio con el valor, por AST ============================================
def _domain_reads(tree, definitions, site_function: str) -> list:
    """Los nodos de lectura del dominio que pertenecen a esta función, con el canal que leen."""
    found = []
    for node in ast.walk(tree):
        if not cost._is_read(node):
            continue
        if cost._owner(definitions, node.lineno) != site_function:
            continue
        if isinstance(node, ast.Subscript):
            found.append((node, node.slice.value))
        else:
            found.append((node, node.args[0].value))
    return found


def _parents(tree) -> dict:
    out = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            out[child] = parent
    return out


def _ancestors(parents, node, limit: int = 8):
    here, out = node, []
    for _ in range(limit):
        here = parents.get(here)
        if here is None:
            break
        out.append(here)
    return out


def clinical_relevance(module: str, function: str, source: str) -> dict:
    """Qué hace este sitio con el valor de presión: cuántos canales lee, si decide y si lo vuelve texto.

    DECIDE: alguna lectura está dentro de una comparación, de una prueba booleana o de un `if`/`while`. Un sitio
    que compara la presión toma una decisión clínica con ella.
    PRESENTA: alguna lectura está dentro de una cadena formateada (`f"..."`), de un `str()`/`format()`/`escape()` o
    de una concatenación de textos. Un sitio que la vuelve texto es uno cuyo valor puede llegar a una pantalla.
    """
    tree = cost._parse(source)
    if tree is None:
        return {"canales": 0, "decide": False, "presenta": False, "lecturas": 0, "que_hace": "NO_MEDIBLE"}
    definitions = cost._definitions(tree)
    reads = _domain_reads(tree, definitions, function)
    parents = _parents(tree)
    decide = presenta = False
    for node, _ in reads:
        for ancestor in _ancestors(parents, node):
            if isinstance(ancestor, (ast.Compare, ast.BoolOp, ast.UnaryOp)):
                decide = True
            if isinstance(ancestor, (ast.If, ast.While, ast.IfExp)):
                decide = True
            if isinstance(ancestor, ast.JoinedStr):
                presenta = True
            if isinstance(ancestor, ast.Call) and isinstance(ancestor.func, ast.Name) \
                    and ancestor.func.id in ("str", "escape", "format", "repr"):
                presenta = True
            if isinstance(ancestor, ast.Call) and isinstance(ancestor.func, ast.Attribute) \
                    and ancestor.func.attr in ("format", "join"):
                presenta = True
            if isinstance(ancestor, ast.BinOp) and isinstance(ancestor.op, ast.Mod):
                presenta = True
    label = ("PRESENTA_Y_DECIDE" if decide and presenta else "SOLO_PRESENTA" if presenta
             else "SOLO_DECIDE" if decide else "SOLO_COPIA_EL_VALOR")
    return {"canales": len({channel for _, channel in reads}), "decide": decide, "presenta": presenta,
            "lecturas": len(reads), "que_hace": label}


#: El orden de relevancia, del más relevante al menos: decidir y presentar es más que sólo una de las dos cosas, y
#: copiar el valor de un diccionario a otro es lo menos. No es un peso: es un orden.
RELEVANCE_ORDER = ("PRESENTA_Y_DECIDE", "SOLO_PRESENTA", "SOLO_DECIDE", "SOLO_COPIA_EL_VALOR", "NO_MEDIBLE")


# == 3 · dependencias arquitectónicas: los bloqueos de estructura, nombrados =====================================
#: Los nombres de parámetro por los que una función recibe el estado del encuentro entero y no sólo un observable.
STATE_PARAMETERS = ("state", "encounter_state", "session_state")
#: Y los nombres por los que recibe sólo el observable o una instantánea plana: la vista no puede entonces decirle
#: qué motor escribió el valor, porque el ancla de procedencia vive en el estado y no en el observable.
OBSERVABLE_PARAMETERS = ("o", "observable", "snapshot", "obs", "before", "after", "a", "b")


def receives_the_state(module: str, function: str, source: str) -> dict:
    """Si esta función recibe el estado del encuentro, y por dónde. Es lo que decide `FD-ROUTE-09`.

    Sólo mira la FIRMA: un parámetro llamado `state` (o equivalente) es el estado; uno llamado `o`, `observable` o
    `snapshot` es el observable. Un sitio de nivel de módulo no recibe nada.
    """
    tree = cost._parse(source)
    if tree is None or function == cost.MODULE_LEVEL:
        return {"recibe_el_estado": False, "por": None, "solo_el_observable": function == cost.MODULE_LEVEL}
    simple = function.split(".")[-1]
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.name != simple:
            continue
        args = node.args
        names = [a.arg for a in list(args.posonlyargs) + list(args.args) + list(args.kwonlyargs)]
        for name in names:
            if name in STATE_PARAMETERS:
                return {"recibe_el_estado": True, "por": name, "solo_el_observable": False}
        observable = [name for name in names if name in OBSERVABLE_PARAMETERS]
        return {"recibe_el_estado": False, "por": None, "solo_el_observable": bool(observable)}
    return {"recibe_el_estado": False, "por": None, "solo_el_observable": False}


def architectural_dependencies(row, source: str, layer) -> dict:
    """Los bloqueos de estructura de un sitio, nombrados y no sumados."""
    module, function = row["module"], row["site"].split("::", 1)[1]
    state = receives_the_state(module, function, source)
    blockers = []
    if module in layer:
        blockers.append("capa_declarada_de_la_fase_3")
    if row["sello"]:
        blockers.append("bytes_sellados")
    if not state["recibe_el_estado"]:
        blockers.append("no_recibe_el_estado")
    return {"dependientes": row["dependientes"], "en_la_capa_de_la_fase_3": module in layer,
            "bytes_sellados": bool(row["sello"]), **state, "bloqueos": blockers}


# == 4 · los literales fijados: si enrutar movería alguno ========================================================
def pinned_literals_touch_the_domain(site: str, pins, source: str, tree=None) -> dict:
    """De los literales que una prueba fija dentro de este sitio, cuáles son UNA LECTURA DEL DOMINIO.

    `N2_BYTES_FIJADOS` dice que una prueba fija un literal DENTRO de esta función: es una cota SUPERIOR de «enrutar
    rompe esa prueba», igual que `pantalla` lo es de «cambia lo que el residente ve». Enrutar mueve el texto de las
    LECTURAS del dominio, y nada más: un literal que fija el rótulo de una celda, el nombre de la función o una
    frase de la traza sigue donde estaba. Esto lo mide, literal por literal, en vez de suponerlo.
    """
    tree = tree if tree is not None else cost._parse(source)
    definitions = cost._definitions(tree) if tree is not None else []
    function = site.split("::", 1)[1]
    read_lines = {node.lineno for node, _ in _domain_reads(tree, definitions, function)} if tree is not None else set()
    reads_a_channel, shares_a_line, apart = [], [], []
    for literal in pins:
        index = source.find(literal)
        if index < 0:
            continue
        first = source.count("\n", 0, index) + 1
        last = first + literal.count("\n")
        if any(f'"{field}"' in literal or f"'{field}'" in literal for field in FIELDS):
            reads_a_channel.append(literal)            # el literal ES una lectura: enrutar lo MUEVE
        elif any(first <= line <= last for line in read_lines):
            shares_a_line.append(literal)              # comparte línea con una lectura: hay que COMPROBARLO después
        else:
            apart.append(literal)                      # ni una cosa ni la otra: enrutar no lo toca
    return {"fijados": len(pins), "el_literal_lee_un_canal": reads_a_channel,
            "comparte_linea_con_una_lectura": shares_a_line, "no_la_toca": apart,
            "enrutar_mueve_un_literal_fijado": bool(reads_a_channel),
            "hay_que_comprobarlo_despues": bool(shares_a_line),
            "por_que": ("un literal que no contiene ninguno de los tres canales no cambia porque la lectura de al "
                        "lado pase por la vista: el texto fijado sigue byte por byte donde estaba. Que comparta "
                        "LÍNEA con una lectura es señal de que hay que comprobarlo después de enrutar, no de que "
                        "se rompa; y eso se comprueba volviendo a medir, no prometiéndolo")}


def pinned_literals(root: pathlib.Path | None = None) -> dict:
    """`{"módulo.py::función": [literales que una prueba fija ahí dentro]}`, con el literal y no sólo la prueba."""
    base = pathlib.Path(root or cost.ROOT)
    sources = cost.application_modules(base)
    definitions = {name: (cost._definitions(cost._parse(src)) if cost._parse(src) is not None else [])
                   for name, src in sources.items()}
    out: dict = {}
    for path in sorted(base.glob("*.py")):
        if not (path.name.startswith("test_") or path.name.startswith("regression_")):
            continue
        tree = cost._parse(path.read_text(encoding="utf-8"))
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
                key = f"{module}::{cost._owner(definitions[module], line)}"
                out.setdefault(key, set()).add(literal)
    return {key: sorted(value) for key, value in out.items()}


# == 4b · el árbol del COMMIT BASE, que es sobre el que se midió la frecuencia ==================================
#: El commit sobre el que se midió la frecuencia de ejecución y sobre el que, por lo tanto, se cruza la tabla:
#: enrutar un lector lo saca del censo, así que cruzar sobre el árbol de hoy mediría un censo y una frecuencia de
#: dos árboles distintos. El del registro de medición, leído de él y no escrito aquí.
def base_commit(root: pathlib.Path | None = None) -> str:
    return str(execution_record(pathlib.Path(root or ROOT))["measured_on"])


def base_sources(root: pathlib.Path | None = None) -> dict:
    """Las fuentes de los módulos raíz de la aplicación en el commit base. Sin red: `git ls-tree` y `git show`."""
    import subprocess

    base = pathlib.Path(root or ROOT)
    commit = base_commit(base)
    listed = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit], cwd=str(base),
                            capture_output=True, text=True)
    assert listed.returncode == 0, listed.stderr
    names = [name for name in listed.stdout.split()
             if name.endswith(".py") and "/" not in name and not name.startswith("test_") and name != "conftest.py"]
    # Un `git show` por módulo serían 350 procesos; `git cat-file --batch` los lee todos en uno.
    batch = subprocess.run(["git", "cat-file", "--batch"], cwd=str(base), input="".join(
        f"{commit}:{name}\n" for name in names).encode(), stdout=subprocess.PIPE)
    assert batch.returncode == 0
    out, raw, at = {}, batch.stdout, 0
    for name in names:
        end = raw.index(b"\n", at)
        size = int(raw[at:end].split()[2])
        out[name] = raw[end + 1:end + 1 + size].decode("utf-8")
        at = end + 1 + size + 1
    return out


def base_world(root: pathlib.Path | None = None) -> dict:
    """El mundo del commit base, clasificado con el MISMO código que clasifica el árbol de hoy."""
    base = pathlib.Path(root or ROOT)
    sources = base_sources(base)
    sealed = [name for group in cost.sealed_modules().values() for name in group]
    return cost.synthetic_world(sources, sealed=sealed, screens=cost.screens_reach(sources),
                                pins=cost.text_pins(sources, base))


# == 5 · la tabla: las cinco columnas cruzadas ==================================================================
def crossing(root: pathlib.Path | None = None, state=None, record=None) -> list:
    """Cada sitio del censo con sus cinco columnas y el orden derivado que sale de cruzarlas."""
    import runtime_shadow

    base = pathlib.Path(root or cost.ROOT)
    state = state if state is not None else cost.world(base)
    record = record if record is not None else execution_record(base)
    calls = execution_calls(record)
    per_encounter = record["calls"]
    layer = frozenset(runtime_shadow.LAYER_SOURCES)
    # *[2026-12-31, integración]* Las fijaciones de una medición que dice ser «sobre el commit base» tienen que salir
    # DE ESE COMMIT. Pasarle `base` --el árbol de hoy-- contaba como fijados sitios que sólo fijan arneses que en ese
    # commit no existen, y publicaba 23 donde el commit da 21 (los dos de más: `runtime_authority.py::_reassertion` y
    # `family_engine.py::_pe_attributable`). No es un pin ni una tolerancia: la cifra pasa a salir entera del commit
    # que la prueba declara medir, y el orden y la lista de elegibles son IDÉNTICOS con las dos lecturas, así que
    # ninguna decisión tomada sobre esta tabla se revisa.
    import test_derived_documents_analysis as _dd
    literals = pinned_literals(_dd.base_tree(record["measured_on"], base))
    trees = {}
    rows = []
    for row in cost.classification(state):
        module, site = row["module"], row["site"]
        source = state["sources"][module]
        if module not in trees:
            trees[module] = cost._parse(source)
        function = site.split("::", 1)[1]
        rows.append({
            "site": site, "module": module,
            "coste_de_integracion": row["nivel"],
            "relevancia_clinica": clinical_relevance(module, function, source),
            "dependencias_arquitectonicas": architectural_dependencies(row, source, layer),
            "frecuencia_de_ejecucion": {"llamadas": calls.get(site, 0),
                                        "por_encuentro": dict(per_encounter.get(site, {}))},
            "impacto_en_la_experiencia": {},
            "literales_fijados": pinned_literals_touch_the_domain(site, literals.get(site, []), source,
                                                                  trees[module]),
        })
    for item in rows:
        executed = item["frecuencia_de_ejecucion"]["llamadas"] > 0
        text = item["relevancia_clinica"]["presenta"]
        screen = item["module"] in state["screens"]
        item["impacto_en_la_experiencia"] = {
            "ejecutado": executed, "se_vuelve_texto": text, "alcanzado_por_una_pantalla": screen,
            "impacta": executed and text and screen,
            "limite": ("sigue siendo una COTA SUPERIOR: que el valor se vuelva texto no prueba que ese texto llegue "
                       "a la pantalla. Es mucho más estrecha que `pantalla` sola, que alcanza 225 módulos"),
        }
    rows.sort(key=_order)
    return rows


def _order(item) -> tuple:
    """La regla del orden, escrita una vez y aplicada a todos: frecuencia primero, por mandato expreso."""
    tier = {name: index for index, name in enumerate(cost.TIER_NAMES[::-1])}
    relevance = {name: index for index, name in enumerate(RELEVANCE_ORDER)}
    return (
        0 if item["frecuencia_de_ejecucion"]["llamadas"] > 0 else 1,
        tier[item["coste_de_integracion"]],
        0 if item["impacto_en_la_experiencia"]["impacta"] else 1,
        len(item["dependencias_arquitectonicas"]["bloqueos"]),
        item["dependencias_arquitectonicas"]["dependientes"],
        relevance[item["relevancia_clinica"]["que_hace"]],
        item["site"],
    )


def executed(rows) -> list:
    return [row for row in rows if row["frecuencia_de_ejecucion"]["llamadas"] > 0]


def eligible(rows, routed=()) -> list:
    """El prefijo elegible del orden: ejecutado, de un nivel que este ciclo puede tocar y aún sin enrutar.

    No es un juicio: `N3` y `N4` quedan fuera por lo que `OUT_OF_SCOPE` dice —la persistencia cambia la evidencia
    almacenada y un byte sellado exige una sucesión declarada—, un sitio ya enrutado no vuelve a elegirse, y un
    sitio cuyo literal fijado ES una lectura del dominio queda fuera porque enrutarlo movería ese literal, y si el
    literal se mueve es una decisión que no se toma enrutando.
    """
    already = {str(name) for name in routed}
    return [row for row in executed(rows)
            if row["coste_de_integracion"] in ELIGIBLE_TIERS and row["site"] not in already
            and not row["literales_fijados"]["enrutar_mueve_un_literal_fijado"]]


def second_batch(rows, routed=()) -> tuple:
    """El segundo lote: EXACTAMENTE lo que el cruce elige, en su orden."""
    return tuple(row["site"] for row in eligible(rows, routed))


def measured(root: pathlib.Path | None = None, *, on_the_base: bool = True) -> dict:
    """La tabla entera. Por omisión sobre el COMMIT BASE, que es el árbol sobre el que se midió la frecuencia."""
    base = pathlib.Path(root or cost.ROOT)
    record = execution_record(base)
    rows = crossing(base, state=base_world(base) if on_the_base else None, record=record)
    import physiology_view
    return {
        "measured_over": "el commit base" if on_the_base else "el árbol de hoy",
        "base_commit": record["measured_on"],
        "schema": SCHEMA, "columns": [name for name, _ in COLUMNS], "not_a_priority": NOT_A_PRIORITY,
        "record": {key: record[key] for key in ("measured_on", "date", "how", "limit", "view",
                                                "census_sites", "executed_census_sites")},
        "encounters": record["encounters"],
        "sites": len(rows), "executed": len(executed(rows)),
        # Sobre el commit base, lo ya enrutado es el PRIMER lote: es lo que había enrutado ese día. Sobre el árbol
        # de hoy, lo ya enrutado son todos los lectores de la vista, y entonces la lista dice qué queda por enrutar.
        "already_routed": list(physiology_view.FIRST_BATCH if on_the_base else physiology_view.ROUTED_READERS),
        "eligible": list(second_batch(rows, physiology_view.FIRST_BATCH if on_the_base
                                      else physiology_view.ROUTED_READERS)),
        "rows": rows,
    }


def fingerprint(found) -> str:
    """La huella de lo que esta tabla ENSEÑA: las columnas de cada sitio, no la versión del código."""
    payload = [[row["site"], row["coste_de_integracion"], row["relevancia_clinica"]["que_hace"],
                len(row["dependencias_arquitectonicas"]["bloqueos"]),
                row["frecuencia_de_ejecucion"]["llamadas"],
                row["impacto_en_la_experiencia"]["impacta"]] for row in found["rows"]]
    return hashlib.sha256(json.dumps([found["schema"], found["eligible"], payload], sort_keys=True,
                                     ensure_ascii=False).encode("utf-8")).hexdigest()


# == 6 · el documento, generado por su propia función ============================================================
HEADER = """# Fase 5 · El criterio de priorización del enrutado, cruzado y medido (2026-12-22)

**Estado: medición derivada.** Documento **generado** por `test_routing_priority.render_all()`: si cambia, se
regenera con esa función y nunca a mano. No enruta nada, no cambia ninguna pantalla, no toca la persistencia y no
abre ninguna compuerta.

La decisión docente del 2026-12-22 resolvió `FD-ROUTE-10`: el segundo lote y los siguientes se priorizan **cruzando**
coste de integración, relevancia clínica, dependencias arquitectónicas, frecuencia de ejecución real e impacto sobre
la experiencia del encuentro, y «no dediques esfuerzo prioritario a migrar código que ningún encuentro utiliza».
Esto es ese criterio implementado: las cinco columnas se miden, el orden sale de ellas y el lote es el prefijo
elegible de ese orden.
"""


def _si(value) -> str:
    return "sí" if value else "no"


def render_columns(found) -> str:
    lines = ["## 1 · Las cinco columnas, y qué mide cada una", "",
             "| columna | qué se mide exactamente |", "|---|---|"]
    lines += [f"| `{name}` | {what} |" for name, what in COLUMNS]
    record = found["record"]
    lines += ["", f"**La frecuencia no se vuelve a medir aquí: se lee.** El registro "
                  f"`{RECORD}` dice que se midió sobre `{record['measured_on'][:7]}`, el {record['date']}, con la "
                  f"vista en `{record['view']}`, así: {record['how']}", "",
              f"**Su límite, dicho donde se usa:** {record['limit']}", ""]
    lines += ["| encuentro | perfil | desafío | pasos | funciones distintas ejecutadas |", "|---|---|---|---|---|"]
    for name, data in sorted(found["encounters"].items()):
        lines.append(f"| `{name}` | `{data['perfil']}` | `{data['desafio']}` | {data['pasos']} | "
                     f"{data['funciones_distintas']} |")
    return "\n".join(lines) + "\n"


def render_rule(found) -> str:
    rows = found["rows"]
    executed_rows = [row for row in rows if row["frecuencia_de_ejecucion"]["llamadas"] > 0]
    return "\n".join([
        "## 2 · La regla del orden, escrita y no elegida caso a caso", "",
        "1. primero se parte por la **frecuencia**: lo que ningún encuentro ejecuta va al final, por mandato expreso;",
        "2. dentro de lo ejecutado, primero el **coste** más barato;",
        "3. a igual coste, primero el de más **impacto en la experiencia**;",
        "4. a igual impacto, primero el de menos **dependencias arquitectónicas**;",
        "5. a igual dependencia, primero el de más **relevancia clínica**;",
        "6. y el nombre, para que el orden sea total y reproducible.", "",
        f"**{NOT_A_PRIORITY}**", "",
        f"De los **{found['sites']}** sitios del censo, un encuentro completo ejecuta **{found['executed']}**. "
        f"Los otros {found['sites'] - found['executed']} no se priorizan, y no porque sean caros: porque ningún "
        f"encuentro medido los usa.", "",
    ]) + "\n"


def render_table(found) -> str:
    lines = ["## 3 · La tabla cruzada de los sitios que un encuentro ejecuta", "",
             "| # | sitio | coste | llamadas (GI + ACS) | relevancia clínica | dependencias | impacto |",
             "|---|---|---|---|---|---|---|"]
    for index, row in enumerate(found["rows"], start=1):
        if row["frecuencia_de_ejecucion"]["llamadas"] == 0:
            continue
        counts = row["frecuencia_de_ejecucion"]["por_encuentro"]
        deps = row["dependencias_arquitectonicas"]
        blockers = ", ".join(f"`{name}`" for name in deps["bloqueos"]) or "—"
        lines.append(
            f"| {index} | `{row['site']}` | `{row['coste_de_integracion']}` | "
            f"**{row['frecuencia_de_ejecucion']['llamadas']}** "
            f"({counts.get('gi_bleed_57m', 0)} + {counts.get('acs_61m_posterior', 0)}) | "
            f"`{row['relevancia_clinica']['que_hace']}`, {row['relevancia_clinica']['canales']} canales | "
            f"{blockers}; {deps['dependientes']} dependientes | "
            f"{_si(row['impacto_en_la_experiencia']['impacta'])} |")
    return "\n".join(lines) + "\n"


def render_pins(found) -> str:
    pinned = [row for row in found["rows"] if row["literales_fijados"]["fijados"]]
    moves = [row for row in pinned if row["literales_fijados"]["enrutar_mueve_un_literal_fijado"]]
    shares = [row for row in pinned if row["literales_fijados"]["comparte_linea_con_una_lectura"]]
    executed_moves = [row for row in moves if row["frecuencia_de_ejecucion"]["llamadas"] > 0]
    lines = ["## 4 · `N2_BYTES_FIJADOS` es también una cota superior, y medido literal por literal casi no muerde",
             "",
             f"La capa de coste pone **{len(pinned)}** sitios del censo en el nivel de los bytes fijados porque una "
             "prueba que abre su módulo fija un literal dentro de esa función. Enrutar mueve el texto de las "
             "LECTURAS del dominio y nada más, así que la pregunta se puede medir literal por literal en vez de "
             "suponerse:", "",
             f"- sitios del censo con algún literal fijado: **{len(pinned)}**;",
             f"- sitios cuyo literal fijado **lee un canal** del dominio, de modo que enrutar lo movería: "
             f"**{len(moves)}**;",
             f"- sitios cuyo literal fijado **comparte línea** con una lectura, de modo que hay que comprobarlo "
             f"después de enrutar: **{len(shares)}**;",
             f"- y de los que enrutar movería, los que un encuentro completo **ejecuta**: "
             f"**{len(executed_moves)}**.", ""]
    if moves:
        lines += ["| sitio que enrutar movería | literal que ES una lectura | llamadas |", "|---|---|---|"]
        for row in moves:
            lines.append(f"| `{row['site']}` | `{row['literales_fijados']['el_literal_lee_un_canal'][0]}` | "
                         f"{row['frecuencia_de_ejecucion']['llamadas']} |")
        lines += ["", "Es el mecanismo que la capa de coste ya había nombrado del otro lado: una prueba de "
                      "regresión que **fija el texto** de quien lee el dominio. Queda **fuera** del lote por esa "
                      "misma razón, y mover ese literal es una decisión que no se toma enrutando.", ""]
    if shares:
        lines += ["| sitio | literal que comparte línea con una lectura |", "|---|---|"]
        for row in shares:
            for literal in row["literales_fijados"]["comparte_linea_con_una_lectura"]:
                lines.append(f"| `{row['site']}` | `{literal}` |")
        lines.append("")
    if pinned:
        why = pinned[0]["literales_fijados"]["por_que"]
        lines += [f"**{why[:1].upper()}{why[1:]}**", ""]
    return "\n".join(lines) + "\n"


def render_batch(found) -> str:
    lines = ["## 5 · El lote que el cruce elige", "",
             "El prefijo elegible del orden: ejecutado por un encuentro, de un nivel que este ciclo puede tocar y "
             "aún sin enrutar.", ""]
    for index, site in enumerate(found["eligible"], start=1):
        lines.append(f"{index}. `{site}`")
    lines += ["", "Y lo que queda **fuera por nivel**, que no es un juicio sobre su valor clínico:", "",
              "| nivel | por qué queda fuera de este lote |", "|---|---|"]
    for name, why in sorted(OUT_OF_SCOPE.items()):
        lines.append(f"| `{name}` | {why} |")
    out = [row["site"] for row in found["rows"]
           if row["frecuencia_de_ejecucion"]["llamadas"] > 0 and row["coste_de_integracion"] in OUT_OF_SCOPE]
    lines += ["", f"Son **{len(out)}** de los {found['executed']} sitios ejecutados, y entre ellos están los dos "
                  "lectores de la persistencia y los siete del motor de familias, que es donde la medición de coste "
                  "ya los había puesto.", ""]
    return "\n".join(lines) + "\n"


def render_all(root: pathlib.Path | None = None) -> str:
    found = measured(root)
    body = "\n".join([HEADER, render_columns(found), render_rule(found), render_table(found),
                      render_pins(found), render_batch(found)])
    return body + ("\n## Apéndice · cómo se reproduce\n\n"
                   f"Arnés `test_routing_priority.py`; pruebas `test_phase5_routing_priority.py`. Esquema "
                   f"`{SCHEMA}`. Llamadas de IA: **0**.\nHuella de la tabla: `{fingerprint(found)}`.\n\n"
                   "La huella cubre lo que esta tabla enseña —las cinco columnas de cada sitio y el lote elegido—, "
                   "**no** la versión del código: cambia cuando cambia una medición.\n")


def write_document(root=None) -> str:
    base = pathlib.Path(root or ROOT)
    text = render_all(base)
    (base / DOCUMENT).write_text(text, encoding="utf-8")
    return text


class PriorityShape(unittest.TestCase):
    """Lo mínimo para que el arnés no se publique roto; las pruebas de verdad están en su propio módulo."""

    def test_the_crossing_has_the_five_columns_the_mandate_names(self):
        rows = crossing()
        self.assertTrue(rows)
        for name, _ in COLUMNS:
            self.assertIn(name, rows[0], name)


if __name__ == "__main__":
    print(write_document())


# == 7 · los dos registros de medición, sellados y bajo el contrato de versionado ================================
#: FD-ROUTE2-15. Los dos JSON que este ciclo publica viven bajo `docs/revision/`, así que los gobierna el contrato
#: de versionado de registros históricos (`historical_records`): todo `*.json` de esa carpeta está **indexado,
#: sellado y con su procedencia**, y una representación nueva es un registro **sucesor**, nunca una regeneración en
#: el sitio. Son registros del contrato y no artefactos sueltos porque uno de los dos lo **lee código ejecutable**
#: —`execution_record()`, que es de donde sale la columna de frecuencia del criterio— y el otro es la evidencia que
#: el expediente cita; dejarlos fuera del índice sería dejar sin sellar la medición de la que cuelga el lote.
EXECUTION_RECORD_ID = "PHASE5_ROUTING_EXECUTION_FREQUENCY_V1"
REACH_RECORD_ID = "PHASE5_ROUTED_READER_REACH_V1"
REACH = "docs/revision/PHASE5_ROUTED_READER_REACH.json"
GENERATED_ON = "2026-12-22"

#: Los SUCESORES del 2026-12-23. No son una corrección: la primera representación de cada uno sigue en su sitio con
#: sus bytes, indexada y sellada, y el sucesor la nombra. Lo que cambió es el código que define qué miden y que las
#: lee, no lo medido.
EXECUTION_SUCCESSOR = "docs/revision/PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json"
REACH_SUCCESSOR = "docs/revision/PHASE5_ROUTED_READER_REACH_SUCCESSOR.json"
EXECUTION_SUCCESSOR_ID = "PHASE5_ROUTING_EXECUTION_FREQUENCY_V2"
REACH_SUCCESSOR_ID = "PHASE5_ROUTED_READER_REACH_V2"
SUCCESSOR_ON = "2026-12-23"

#: Por qué hay un sucesor, dicho dentro del propio registro y no sólo en un documento al lado.
SUCCESSION = {
    "why": ("la promoción técnica de la Enmienda 5 obligó a cambiar `test_integration_cost_analysis.py`: después de "
            "la promoción, la taxonomía de las compuertas tenía que distinguir una compuerta que DEBE SEGUIR "
            "CERRADA de un requisito que YA SE CUMPLE, porque mientras la enmienda era un candidato las dos cosas "
            "coincidían. Ese archivo es una de las tres partes que nombran al código generador de estos dos "
            "registros, así que su huella cambió y el contrato deja de aceptar una comparación con la primera "
            "representación. Lo que corresponde entonces es un registro SUCESOR, no reescribir el primero."),
    "the_measurement_was_not_re_run": ("la medición es un perfilado de la aplicación sobre dos encuentros completos "
                                       "de AppTest, no una función de este árbol: sus cifras se COPIAN de la primera "
                                       "representación y no se recalculan. Este sucesor NO afirma haber vuelto a "
                                       "correr el perfilador, y conserva el commit y la fecha en que se midió."),
    "what_changed_in_the_generating_code": ("`test_integration_cost_analysis.py`: `GATES`, `gates()` y "
                                            "`render_gates()`. Ninguna de las tres entra en el camino que define el "
                                            "censo de sitios ni en el que lee la frecuencia; eso se comprueba vivo y "
                                            "no se declara aquí (`test_phase5_routing_priority.py`, sección F)."),
    "what_stays_the_same": ("el censo, las cifras por sitio y por encuentro, el commit medido, la fecha de la "
                            "medición y el límite declarado. El sucesor cambia su propia procedencia y nada más."),
}


def _successor_of(first: dict, *, record_id: str, superseded: str, root: pathlib.Path | None = None) -> dict:
    """El sucesor de una de estas dos representaciones: su cuerpo copiado, su procedencia nueva, y nada inventado."""
    import historical_records as hr

    base = pathlib.Path(root or ROOT)
    body = {name: value for name, value in first.items() if name not in ("provenance", "record_digest")}
    body["version"] = record_id
    body["succession"] = dict(SUCCESSION)
    body["provenance"] = hr.provenance(
        record_id=record_id, generating_code=generating_code(base), source_data=first, generated_on=SUCCESSOR_ON,
        supersedes={"record": superseded,
                    "file_sha256": hr.file_sha256(base / hr.RECORD_DIR / superseded)})
    return hr.seal(body)


def successors(root: pathlib.Path | None = None) -> dict:
    """Los dos sucesores tal como este árbol los produce ahora. Es lo que una prueba compara con lo almacenado."""
    base = pathlib.Path(root or ROOT)
    return {
        EXECUTION_SUCCESSOR: _successor_of(first_execution_record(base), record_id=EXECUTION_SUCCESSOR_ID,
                                           superseded="PHASE5_ROUTING_EXECUTION_FREQUENCY.json", root=base),
        REACH_SUCCESSOR: _successor_of(first_reach_record(base), record_id=REACH_SUCCESSOR_ID,
                                       superseded="PHASE5_ROUTED_READER_REACH.json", root=base),
    }


def write_successors(root: pathlib.Path | None = None) -> dict:
    """Escribe los dos sucesores y los indexa. `historical_records.write()` rehúsa otros bytes sobre un archivo que
    ya existe, así que esto no puede reescribir en el sitio ninguna representación anterior."""
    import historical_records as hr

    base = pathlib.Path(root or ROOT)
    index = hr.load_index(base)
    written = {}
    for relative, record in successors(base).items():
        path = base / relative
        written[path.name] = hr.write(path, record)
        index["records"][path.name] = hr.index_entry(path, hr.VERSIONED)
    (base / hr.INDEX_PATH).write_text(
        json.dumps(index, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return written


def first_reach_record(root: pathlib.Path | None = None) -> dict:
    """La PRIMERA representación del registro de alcance, tal como se selló el 2026-12-22."""
    return json.loads((pathlib.Path(root or ROOT) / REACH).read_text(encoding="utf-8"))


def reach_record(root: pathlib.Path | None = None) -> dict:
    """El registro VIGENTE de alcance: cuántas veces cada lector enrutado llega de verdad a la vista. Es el sucesor
    del 2026-12-23, por la misma razón y con las mismas cifras copiadas."""
    return json.loads((pathlib.Path(root or ROOT) / REACH_SUCCESSOR).read_text(encoding="utf-8"))


#: Las PIEZAS que generan estos dos registros, nombradas una a una en vez de por los bytes de los archivos que las
#: contienen (TD-805, 2026-12-30). Hasta hoy esta huella eran los tres archivos enteros, y eso tenía un defecto
#: medido: `test_integration_cost_analysis.py` cambió el 2026-12-28 por la Enmienda 6 del núcleo común, que no tiene
#: nada que ver con estos registros, y la huella dejó de coincidir aunque el CONTENIDO de los dos siguiera siendo
#: idéntico al almacenado. La lista de abajo es el camino que de verdad produce el contenido, medido con un trazador
#: y no supuesto; que las piezas que quedan fuera no puedan moverlo se comprueba vivo inutilizando los dos módulos
#: excluidos enteros (`test_phase5_routing_priority.py`, sección F). Estrechar la huella NO reescribe ningún
#: registro: los dos sellados siguen donde están, con la huella ancha con que se sellaron.
GENERATING_PIECES = {
    "test_routing_priority.py": ("_successor_of", "successors", "first_execution_record", "first_reach_record",
                                 "reach_record", "generating_code", "SUCCESSION", "SUCCESSOR_ON", "RECORD", "REACH",
                                 "EXECUTION_SUCCESSOR", "REACH_SUCCESSOR", "EXECUTION_SUCCESSOR_ID",
                                 "REACH_SUCCESSOR_ID"),
}


def generating_code(root: pathlib.Path | None = None) -> dict:
    """Las partes que nombran al código que generó estos dos registros, para que su huella se pueda recomputar.

    No es la versión del commit ni los archivos enteros: son las PIEZAS que producen estos dos registros. Si cambia
    una, la huella cambia y `historical_records.same_generating_code()` deja de aceptar una comparación con el
    registro almacenado; si crece un módulo por razones ajenas, no.
    """
    import historical_records as hr

    return hr.code_pieces(pathlib.Path(root or ROOT), GENERATING_PIECES)
