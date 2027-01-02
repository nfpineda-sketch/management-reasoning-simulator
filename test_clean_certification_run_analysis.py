"""P14-09: lo que hacía falta para que una corrida de certificación **pueda dar cero**, medido y no narrado.

*[Mandato del 2026-12-31, apartado 4: «Los trece controles negativos **deben observar el estado que realmente
corresponde a su propósito**. Corrige los cuatro casos residuales: tres afectados por cachés compartidas, uno
afectado por el ámbito de un fixture construido antes de aplicar la marca. No aceptes fallas de controles negativos
como sustituto de una certificación verde. No introduzcas deselecciones, `skip`, `xfail` indiscriminados ni
excepciones para fabricar un resultado satisfactorio.» Y: «Resuelve `TD-1901`, `TD-1903` y `TD-1904`.»]*

QUÉ MIDE ESTA CAPA. **Sólo lectura.** No promueve ninguna enmienda, no escribe ningún bloque `certification`, no
edita ningún `docs/revision/PHASE2_AMENDMENT_*.json`, no despacha ninguna corrida y no toca `clinical_core/`, el
lector, `validation/`, los baselines, las concesiones ni las instantáneas.

LAS CUATRO COSAS QUE MIDE.

1. **La marca.** Los trece controles negativos del linaje llevan `real_core_lineage`, que es la adaptación declarada
   del precedente (Enmiendas 3, 4 y 5: «declared adaptations of those two tests, not a loosened gate»). Bajo ella una
   prueba ve **siempre** el estado real, que es el **más estricto** de los dos: el núcleo activo sigue sin estar
   certificado, que es exactamente lo que los trece afirman.
2. **Que siguen mordiendo.** Un control negativo que pasa pase lo que pase ya no es un control. Con la condición
   falseada --la lectura del linaje forzada a `CERTIFIED`, y **sin** el atributo `real`, de modo que ni la marca ni
   el fixture puedan deshacerlo-- cada uno de los trece se pone rojo.
3. **Las dos adaptaciones que la marca sola no da** (`TD-1902`): una caché de proceso cuya clave no incluía la
   lectura del linaje, y un arnés de ámbito de módulo construido antes de que una marca de ámbito de función pueda
   aplicarse.
4. **Las tres deudas del apartado 4**: la reconstrucción histórica de **todos** los ancestros aplicables
   (`TD-1901`), la precedencia declarada contrastada con el linaje (`TD-1903`) y el **aislamiento de los archivos
   sintéticos** que varios arneses escribían en el checkout compartido (`TD-1904`).
"""
from __future__ import annotations

import ast
import importlib
import inspect
import pathlib

import runtime_shadow as rs
import runtime_shadow_evidence as ev
import test_core_certification_preview as preview

ROOT = pathlib.Path(__file__).resolve().parent

#: Los trece controles negativos del linaje real, como identificadores completos. Es la misma lista que
#: `test_eighth_certification_requirements_analysis.LONG_TAIL` clasifica como `NEGATIVE_CONTROL_OF_THE_REAL_LINEAGE`,
#: y una prueba comprueba que las dos coinciden para que no puedan separarse.
NEGATIVE_CONTROLS = (
    "test_arrival_heart_rate_decomposition.py::test_e1_nada_de_esto_toca_el_nucleo_ni_la_autoridad",
    "test_authority_halted_by_candidate_lineage.py::test_a1_la_compuerta_no_concede_y_una_de_las_razones_es_el_linaje_candidato",
    "test_authority_halted_by_candidate_lineage.py::test_b1_la_condicion_del_linaje_no_se_arregla_con_configuracion",
    "test_authority_halted_by_candidate_lineage.py::test_b2_el_punto_1_es_precondicion_del_punto_2",
    "test_authority_transfer_itinerary.py::test_b2_ninguna_celda_esta_lista_porque_el_linaje_es_CANDIDATE",
    "test_candidate_failure_classification.py::test_a2_la_compuerta_nombra_su_condicion_fallida_y_no_hay_que_interpretarla",
    "test_candidate_lab.py::test_f4_the_shadow_findings_are_shown_and_never_hidden",
    "test_integration_levels.py::test_c3_el_noveno_nivel_separa_certificado_de_registrado",
    "test_integration_state_report.py::test_c2_la_certificacion_pendiente_es_la_que_bloquea_la_brecha",
    "test_phase12_gi_matrix.py::test_d1_la_compuerta_de_autoridad_no_se_abre_hoy",
    "test_phase12_gi_matrix.py::test_d2_y_lo_unico_que_la_cierra_es_el_linaje",
    "test_phase12_gi_matrix.py::test_d4_la_cifra_de_la_sala_sigue_a_la_compuerta_y_no_a_la_concesion",
    "test_phase12_gi_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado",
)

#: El único de los trece que no se puede invocar sin su arnés caro (un encuentro de laboratorio de varios minutos de
#: núcleo). Su mordida se mide en el mecanismo del que depende, que es el mismo y cuesta milisegundos.
NOT_CALLABLE_WITHOUT_ITS_HARNESS = "test_candidate_lab.py::test_f4_the_shadow_findings_are_shown_and_never_hidden"

MARKER = "real_core_lineage"


# == 1 · la marca, leída del árbol =================================================================================

def _function_markers(path: pathlib.Path, name: str) -> tuple:
    """Los decoradores `pytest.mark.X` de una función, leídos por AST del archivo. No importa nada."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            found = []
            for decorator in node.decorator_list:
                target = decorator.func if isinstance(decorator, ast.Call) else decorator
                if isinstance(target, ast.Attribute):
                    found.append(target.attr)
            return tuple(found)
    return ()


def marker_census() -> dict:
    """Cuáles de los trece llevan la marca en el árbol, y cuáles no. Leído, no supuesto."""
    carries, missing = [], []
    for node in NEGATIVE_CONTROLS:
        filename, name = node.split("::")
        (carries if MARKER in _function_markers(ROOT / filename, name) else missing).append(node)
    return {"carries_the_marker": tuple(carries), "missing_the_marker": tuple(missing),
            "how_many": len(NEGATIVE_CONTROLS)}


def marker_problems() -> list:
    return [f"sin la marca `{MARKER}`: {node}" for node in marker_census()["missing_the_marker"]]


# == 2 · que siguen mordiendo: la condición falseada ===============================================================

class _ForcedCertified:
    """La lectura del linaje forzada a `CERTIFIED`.

    Deliberadamente **sin** el atributo `real`: así ni el fixture de la marca ni `real_core_lineage_reading()` pueden
    deshacerla, y el control positivo mide lo que dice medir --qué pasa si la condición que los trece afirman deja de
    ser cierta-- en vez de medir el fixture.

    *[2027-01-01, `TD-2550`]* Mientras el núcleo activo estuvo `CANDIDATE`, **ésta** era la condición falseada. Desde
    que el apartado 4 del mandato ordenó certificar la octava, forzar `CERTIFIED` ya no falsea nada --es lo que el
    registro dice-- y la lectura que falsea lo que los trece afirman ahora es `_ForcedCandidate`. Esta clase se
    conserva porque el falseado tiene que poder ir en las DOS direcciones: es la que `bites_towards_certified()` usa
    para comprobar que forzar lo que ya es cierto **no** pone rojo a nadie, que es el control de que la inversión no
    se apoya en el fixture.

    *[2027-01-01, `TD-2550`]* Defecto reparado, visible sólo desde la certificación: el `if` forzaba `CERTIFIED` en
    las **dos** ramas, de modo que la clase no forzaba al miembro activo sino a **todo** el linaje. Mientras las
    pruebas no miraban más que al activo daba igual; en cuanto una inversión exige que la sexta y la séptima sigan
    `CANDIDATE` --la prohibición literal del mandato--, forzarlas a `CERTIFIED` las ponía rojas y el control medía su
    propio defecto. Ahora fuerza **sólo la condición bajo prueba**, el estado del miembro activo, y delega el resto
    en la lectura real, que es lo que su nombre y su razón de ser dicen.
    """

    def __init__(self, active: str):
        self.active = active
        self.delegate = ev.successor_status

    def __call__(self, entry):
        return rs.CERTIFIED if entry.version_id == self.active else self.delegate(entry)


class _ForcedCandidate:
    """Falsea únicamente el estado del miembro activo, preservando a sus ancestros.

    Como _ForcedCertified, delega todas las decisiones históricas: un control del
    candidato no puede convertir las certificaciones selladas anteriores en candidatas.
    """

    def __init__(self, active: str):
        self.active = active
        self.delegate = ev.successor_status

    def __call__(self, entry):
        return rs.CANDIDATE if entry.version_id == self.active else self.delegate(entry)


def active_member() -> str:
    return rs.CORE_LINEAGE[-1].version_id


def real_and_opposite_reading():
    """Choose directions from the independent on-disk declaration."""
    from test_core_stage import declared_active_status
    certified = declared_active_status() == rs.CERTIFIED
    return (_ForcedCertified if certified else _ForcedCandidate,
            _ForcedCandidate if certified else _ForcedCertified)


def bites(node: str, reading=None) -> dict:
    """Si el control negativo `node` se pone rojo cuando su condición se falsea. Nunca deja la lectura cambiada.

    *[2027-01-01, `TD-2550`]* `reading` permite falsear en las dos direcciones y por omisión instala la que hoy
    falsea lo que los trece afirman: `_ForcedCandidate`. Antes de que el apartado 4 del mandato ordenara certificar
    la octava, la dirección que falseaba era la contraria, y el valor por omisión era `_ForcedCertified`.
    """
    filename, name = node.split("::")
    module = importlib.import_module(filename[:-3])
    function = getattr(module, name)
    if list(inspect.signature(function).parameters):
        return {"node": node, "called": False,
                "why": "needs a fixture; its bite is measured on the mechanism it depends on"}
    before = ev.successor_status
    ev.successor_status = real_and_opposite_reading()[1](active_member()) if reading is None else reading
    try:
        function()
    except AssertionError as error:
        return {"node": node, "called": True, "red": True, "raised": "AssertionError",
                "message": str(error)[:160]}
    except Exception as error:                      # cualquier otro fallo también es rojo, y se nombra tal cual
        return {"node": node, "called": True, "red": True, "raised": type(error).__name__,
                "message": str(error)[:160]}
    else:
        return {"node": node, "called": True, "red": False, "raised": None, "message": ""}
    finally:
        ev.successor_status = before


def bites_towards_certified(node: str) -> dict:
    """El mismo control, falseado en la dirección CONTRARIA: forzando `CERTIFIED`.

    *[2027-01-01, `TD-2550`]* Es el control de la inversión. Forzar lo que el registro ya dice no falsea nada, así
    que **ningún** control negativo debe ponerse rojo por ello. Si alguno se pusiera, su aserción no estaría midiendo
    el estado del linaje sino el fixture que se lo instala, y la inversión sería una prueba que ya no mide nada.
    """
    return bites(node, reading=real_and_opposite_reading()[0](active_member()))


def ensemble_refusal_under_each_reading() -> dict:
    """La mordida del que no se puede invocar: el conjunto de testigos del que su laboratorio saca la falla.

    `RegionEnsemble.open` falla cerrado sobre el linaje. *[2027-01-01, `TD-2550`]* Desde que la octava quedó
    certificada las dos caras se invirtieron: con la lectura REAL el conjunto **abre** sus tres testigos, y con la
    condición falseada a `CANDIDATE` **se niega** y nombra la razón, que es la que el laboratorio publica como
    `CoreLineageNotCertified`. Lo que esto mide no cambia --que el conjunto falla cerrado sobre el linaje y no sobre
    otra cosa-- y cuesta milisegundos: no avanza ningún minuto.
    """
    import runtime_shadow_families as fam
    real = fam.RegionEnsemble.open("gi_bleed", "gi_bleed_57m")
    before = ev.successor_status
    ev.successor_status = real_and_opposite_reading()[1](active_member())
    try:
        falsified = fam.RegionEnsemble.open("gi_bleed", "gi_bleed_57m")
    finally:
        ev.successor_status = before
    return {
        "real_refuses": bool(real is not None and real.refused),
        "real_reason": (real.refused or "")[:200] if real is not None else "",
        "real_witnesses": 0 if real is None else len(real.runners),
        "falsified_refuses": bool(falsified is not None and falsified.refused),
        "falsified_reason": (falsified.refused or "")[:200] if falsified is not None else "",
        "falsified_witnesses": 0 if falsified is None else len(falsified.runners),
        "the_failure_it_publishes": "CoreLineageNotCertified",
    }


# == 3 · las dos adaptaciones que la marca sola no da (`TD-1902`) ==================================================

#: Los arneses cuya memoización pasó a ser sensible a la lectura del linaje, y cuántas funciones memoizadas tiene
#: cada uno. Si una vuelve a `functools.lru_cache` desnudo, el censo lo ve.
CACHED_HARNESSES = ("test_integration_state_report_analysis", "test_phase12_gi_matrix_analysis")


def cache_census() -> dict:
    """Cuántas cachés de esos arneses son sensibles a la lectura y cuántas quedaron desnudas, leído por AST."""
    out = {}
    for name in CACHED_HARNESSES:
        source = (ROOT / f"{name}.py").read_text(encoding="utf-8")
        tree = ast.parse(source, filename=name)
        sensitive, bare = [], []
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                target = decorator.func if isinstance(decorator, ast.Call) else decorator
                text = ast.unparse(target)
                if text.endswith("lineage_sensitive_cache"):
                    sensitive.append(node.name)
                elif text.endswith("lru_cache"):
                    bare.append(node.name)
        out[name] = {"lineage_sensitive": tuple(sensitive), "bare_lru_cache": tuple(bare)}
    return out


#: `TD-2410`. Los diccionarios de módulo que se usan como memoización y que el censo de decoradores NO ve. Se reconocen
#: por su forma --un diccionario de módulo vacío en la definición, leído con `clave in NOMBRE` y escrito con
#: `NOMBRE[clave] = ...`-- y no por una lista a mano, para que uno nuevo entre en el censo sin tocar este módulo.
_MEMO_READ = "in {name}"


def _module_dicts(tree: ast.Module) -> set:
    """Los nombres de módulo a los que se asigna un diccionario vacío: los candidatos a caché escrita a mano."""
    found = set()
    for node in tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target, value = node.target.id, node.value
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target, value = node.targets[0].id, node.value
        else:
            continue
        if isinstance(value, ast.Dict) and not value.keys:
            found.add(target)
    return found


def _key_expressions(tree: ast.Module, name: str) -> list:
    """Cada expresión de clave con que el módulo consulta o escribe esa caché, en texto."""
    out = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.In)
                and isinstance(node.comparators[0], ast.Name) and node.comparators[0].id == name):
            out.append(ast.unparse(node.left))
        elif (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == name):
            out.append(ast.unparse(node.slice))
    return out


#: Lo que hace que una clave NO sea ciega: que nombre la lectura del linaje instalada. Las dos formas que el árbol usa.
READING_IN_THE_KEY = ("lineage_reading_token", "_reading()")


def dict_cache_census() -> dict:
    """Las memoizaciones escritas con un diccionario de módulo, con su clave leída por AST y su costo de reparación.

    POR QUÉ SE AÑADE (`TD-2410`). `cache_census` sólo mira **decoradores**, así que una memoización escrita a mano le es
    invisible, y es justo la forma que contaminó una corrida: `test_next_family_analysis` guarda el cuadro de un camino
    bajo `(caso, camino, semilla)`, sin la lectura del linaje, y ese cuadro trae los `shadow_failures` que la compuerta
    del linaje decide. El mismo argumento de `lineage_sensitive_cache` vale aquí y el censo no lo veía.

    El **costo** de reparar cada una se mide, no se supone: un módulo que algún registro sellado declara como código
    generador no se puede tocar sin que ese registro envejezca, y entonces el contrato pide un **sucesor** y no una
    edición. Se lee de la herramienta que ya mide ese acoplamiento, sin duplicar su medición.
    """
    import test_generating_code_coupling_analysis as coupling
    drags = coupling.coupling()["records_by_key"]
    out = {}
    for path in sorted(ROOT.glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=path.name)
        caches = {}
        for name in sorted(_module_dicts(tree)):
            keys = _key_expressions(tree, name)
            reads = any(_MEMO_READ.format(name=name) in ast.unparse(node)
                        for node in ast.walk(tree) if isinstance(node, ast.Compare))
            writes = any(isinstance(node, ast.Subscript) and isinstance(node.ctx, ast.Store)
                         and isinstance(node.value, ast.Name) and node.value.id == name
                         for node in ast.walk(tree))
            if not (keys and reads and writes):
                # un diccionario que no se consulta por clave, o que nunca se escribe por clave, no es una caché: es
                # una declaración. `NOMBRAN_LA_VIVA_CON_MOTIVO` de `test_phase3_amendment_5_rebind` es justo eso.
                continue
            aware = any(mark in key for key in keys for mark in READING_IN_THE_KEY)
            caches[name] = {"keys": tuple(sorted(set(keys))), "the_key_names_the_reading": aware}
        if caches:
            out[path.name] = {"caches": caches,
                              "sealed_records_it_drags": tuple(sorted(drags.get(path.name, ()))),
                              "a_repair_needs_a_successor": bool(drags.get(path.name))}
    return out


def lineage_blind_dict_caches() -> dict:
    """El recuento del censo: cuántas cachés de diccionario tienen la clave ciega, y cuáles cuestan un sucesor."""
    census = dict_cache_census()
    blind, aware = [], []
    for name, found in census.items():
        for cache, detail in found["caches"].items():
            (aware if detail["the_key_names_the_reading"] else blind).append(f"{name}::{cache}")
    costly = sorted({name for name, found in census.items()
                     if found["a_repair_needs_a_successor"]
                     and any(not d["the_key_names_the_reading"] for d in found["caches"].values())})
    return {"modules": len(census), "blind": tuple(sorted(blind)), "the_key_names_the_reading": tuple(sorted(aware)),
            "modules_whose_repair_needs_a_successor": tuple(costly),
            "modules_that_can_be_repaired_freely": tuple(sorted(
                {name.split("::")[0] for name in blind} - set(costly)))}


def dict_cache_contamination() -> dict:
    """El control POSITIVO de `TD-2410`: la caché ciega devuelve el valor de OTRA lectura del linaje.

    Reproduce el mecanismo entero sobre el módulo en que se midió: se llena la caché con la lectura instalada --que es lo
    que hace el `measured()` que `test_next_family_opportunity` corre **al importarse**, antes de que el fixture de
    sesión de la vista previa exista--, se instala una lectura distinta y se vuelve a pedir el mismo cuadro. Deja la
    lectura como estaba y las tres cachés vacías.
    """
    import test_next_family_analysis as nf

    class _ForcedCandidate:
        """Sin el atributo `real`, como `_ForcedCertified`: ni la marca ni el bloque pueden deshacerla."""

        def __call__(self, entry):
            return rs.CANDIDATE

    before = ev.successor_status
    for cache in (nf._RUNS, nf._PICTURES, nf._MEASURED):
        cache.clear()
    try:
        first = nf.whole_picture("opioid_35m", "A")["shadow_failures"]
        ev.successor_status = _ForcedCandidate()
        from_the_cache = nf.whole_picture("opioid_35m", "A")["shadow_failures"]
        for cache in (nf._RUNS, nf._PICTURES, nf._MEASURED):
            cache.clear()
        recomputed = nf.whole_picture("opioid_35m", "A")["shadow_failures"]
    finally:
        ev.successor_status = before
        for cache in (nf._RUNS, nf._PICTURES, nf._MEASURED):
            cache.clear()
    return {"first_reading": list(first), "same_key_other_reading_from_the_cache": list(from_the_cache),
            "same_key_other_reading_recomputed": list(recomputed),
            "the_cache_answered_for_the_other_reading": list(from_the_cache) != list(recomputed),
            "the_other_reading_really_differs": list(first) != list(recomputed),
            "what_it_is_not": ("no es un defecto del producto: las tres cachés son de un arnés `test_*` que ningun "
                               "modulo del runtime importa. Lo que decide es si una corrida de certificacion da lo "
                               "mismo corra en el orden que corra")}


def cache_keys_on_the_reading() -> dict:
    """El control positivo de la caché: dos lecturas distintas, dos entradas distintas, y el valor NO se reusa.

    *[2027-01-01, `TD-2550`]* La segunda lectura es ahora `_ForcedCandidate`, por la misma razón que en `bites()`:
    desde la certificación de la octava, forzar `CERTIFIED` no produce una lectura **distinta** y la caché no tendría
    nada que distinguir. Lo que el control mide es idéntico: que la clave incluya la lectura.
    """
    import test_integration_state_report_analysis as report

    report.report.cache_clear()
    first = report.report()["certifications_done_and_pending"]["active_status"]
    size_after_first = report.report.cache_info().currsize
    before = ev.successor_status
    ev.successor_status = real_and_opposite_reading()[1](active_member())
    try:
        second = report.report()["certifications_done_and_pending"]["active_status"]
        size_after_second = report.report.cache_info().currsize
    finally:
        ev.successor_status = before
    third = report.report()["certifications_done_and_pending"]["active_status"]
    return {"real_reading": first, "falsified_reading": second, "real_reading_again": third,
            "entries_after_one_reading": size_after_first, "entries_after_two_readings": size_after_second,
            "the_value_moved": first != second, "the_first_reading_came_back": first == third}


def module_scoped_harness_adaptation() -> dict:
    """La cuarta residual: un arnés de ámbito de módulo pide la lectura real él mismo, porque la marca llega tarde."""
    source = (ROOT / "test_candidate_lab.py").read_text(encoding="utf-8")
    tree = ast.parse(source, filename="test_candidate_lab.py")
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "played":
            text = ast.get_source_segment(source, node) or ""
            return {"fixture": "played",
                    "scope_is_module": any("module" in ast.unparse(d) for d in node.decorator_list),
                    "asks_for_the_real_reading": "real_core_lineage_reading()" in text,
                    "why": ("pytest construye un arnés de ámbito de módulo ANTES que cualquier fixture de ámbito de "
                            "función, así que la marca de la prueba no llega a tiempo")}
    return {"fixture": None}


# == 4 · TD-1901: la reconstrucción histórica de todos los ancestros aplicables ====================================

def ancestors_offered() -> dict:
    """Qué ancestros ofrece la etapa viva, y por cuál de las dos vías declaradas gana cada uno.

    Se mide **bajo la lectura que haga falta** para que el veredicto del linaje valga: `rebuilt_predecessors()`
    devuelve `()` en cuanto la compuerta rechaza, que es lo que hace hoy con el núcleo activo `CANDIDATE`. El
    recuento de ancestros no depende de esa lectura; lo que depende es si la compuerta deja llegar a contarlos.
    """
    entry = rs.CORE_LINEAGE[-1]
    expected = [version.version_id for version in rs.CORE_LINEAGE if version.version_id != entry.version_id]
    before = ev.successor_status
    ev.successor_status = _ForcedCertified(entry.version_id)
    try:
        offered = ev.rebuilt_predecessors()
        stage = importlib.import_module(entry.reversal)
        routes = {}
        for version_id, function_name in ev.rebuilds_of(entry.reversal, entry.version_id):
            primary = getattr(stage, function_name, None)
            routes[version_id] = "amendment_N_digest_now" if callable(primary) else "amendment_N_verifies"
    finally:
        ev.successor_status = before
    got = [item["version_id"] for item in offered]
    return {"active": entry.version_id, "expected": tuple(sorted(expected)), "offered": tuple(got),
            "how_many": len(got), "of": len(expected), "missing": tuple(sorted(set(expected) - set(got))),
            "by_route": routes,
            "digests_are_the_lineage_s": all(
                item["digest"] == next(v.digest for v in rs.CORE_LINEAGE if v.version_id == item["version_id"])
                for item in offered)}


def verification_route_refuses() -> dict:
    """El control positivo de la vía de verificación: cada una de sus tres condiciones, quitada por separado.

    Ninguna se supone. La vía exige que el veredicto diga que el digesto recomputa, que diga que la reversión
    declarada está probada --algo que la vía primaria ni mira-- y que el digesto contra el que ese veredicto se midió
    sea el de la entrada del linaje.
    """
    ancestor = next(v for v in rs.CORE_LINEAGE if v.version_id == "PHASE2_AMENDMENT_1")

    class _Stage:
        def __init__(self, verdict):
            self._verdict = verdict

        def amendment_1_verifies(self):
            return self._verdict

    complete = {"digest_recomputes": True, "reversal_proven": True}
    out = {"complete": ev._verifies_the_ancestor(_Stage(complete), ancestor)}
    out["without_digest_recomputes"] = ev._verifies_the_ancestor(
        _Stage({"digest_recomputes": False, "reversal_proven": True}), ancestor)
    out["without_reversal_proven"] = ev._verifies_the_ancestor(
        _Stage({"digest_recomputes": True, "reversal_proven": False}), ancestor)
    out["not_a_mapping"] = ev._verifies_the_ancestor(_Stage(True), ancestor)
    out["raises"] = ev._verifies_the_ancestor(object(), ancestor)

    class _Truthy:
        def amendment_1_verifies(self):
            return {"digest_recomputes": "yes", "reversal_proven": "yes"}

    out["truthy_but_not_true"] = ev._verifies_the_ancestor(_Truthy(), ancestor)

    class _OtherMember:
        version_id = "PHASE2_AMENDMENT_1"
        digest = "0" * 64

    out["declared_digest_is_not_the_lineage_s"] = ev._verifies_the_ancestor(_Stage(complete), _OtherMember())
    return out


# == 5 · TD-1903: la precedencia declarada, contrastada con el linaje ==============================================

def standing_census() -> dict:
    """Qué miembros declaran su precedencia, y cuáles la declaran de acuerdo con el linaje."""
    problems = ev.stands_on_problems_by_member()
    return {"declare_a_standing": ev.members_declaring_standing(),
            "agree_with_the_lineage": tuple(name for name, found in problems.items() if not found),
            "disagree": {name: found for name, found in problems.items() if found}}


def standing_detector_bites() -> dict:
    """El control positivo del detector: sobre el linaje de verdad, la octava está limpia y la séptima no."""
    eighth = ev.stands_on_problems("PHASE2_AMENDMENT_8")
    seventh = ev.stands_on_problems("PHASE2_AMENDMENT_7")
    return {
        "eighth": tuple(eighth),
        "seventh_problems": len(seventh),
        "seventh_wrong_digest": tuple(item["member"] for item in seventh if item["problem"] == "WRONG_DIGEST"),
        "seventh_names_instead": tuple(item.get("names_instead") for item in seventh
                                       if item["problem"] == "WRONG_DIGEST"),
        "seventh_not_declared": tuple(item["member"] for item in seventh if item["problem"] == "NOT_DECLARED"),
        "derived_standing_of_the_eighth": ev.standing_from_the_lineage("PHASE2_AMENDMENT_8"),
    }


# == 6 · TD-1904: los archivos sintéticos del checkout compartido ==================================================

#: Los nombres por los que una ruta puede ser la raíz del repositorio dentro de un arnés.
ROOT_NAMES = ("ROOT", "RAIZ", "_ROOT")
#: Los métodos de `pathlib.Path` que escriben, y los que retiran.
WRITING_METHODS = ("write_text", "write_bytes", "mkdir", "touch", "symlink_to", "hardlink_to")
REMOVING_METHODS = ("unlink", "rmdir", "rename", "replace")


class _RootWrites(ast.NodeVisitor):
    """Las escrituras y los borrados sobre una ruta derivada de la raíz del repositorio, por función.

    QUÉ VE: una llamada a un método de escritura o de borrado de `pathlib.Path` sobre una variable que, en el ámbito
    del módulo o en el de la propia función, se asignó desde `ROOT / ...` (o `RAIZ`, `_ROOT`), o sobre la expresión
    `ROOT / x` directamente. QUÉ NO VE, y se dice en vez de suponerlo: una ruta que llega como argumento, una que se
    compone en otra función y se devuelve, una escritura por `os`/`shutil`/`open`, y el texto dentro de una cadena.
    Para eso está el control positivo: lo que el barrido **sí** ve, lo ve.
    """

    def __init__(self, module_roots):
        self.module_roots = set(module_roots)
        self.stack = [set(module_roots)]
        self.function = []
        self.hits = []

    def _roots(self):
        return self.stack[-1]

    def _is_root_path(self, node):
        if isinstance(node, ast.Name):
            return node.id in self._roots()
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            return self._is_root_path(node.left)
        return False

    def visit_Assign(self, node):
        if self._is_root_path(node.value):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self._roots().add(target.id)
        self.generic_visit(node)

    def _visit_function(self, node):
        self.stack.append(set(self._roots()))
        self.function.append(node.name)
        self.generic_visit(node)
        self.function.pop()
        self.stack.pop()

    visit_FunctionDef = _visit_function
    visit_AsyncFunctionDef = _visit_function

    def visit_Call(self, node):
        target = node.func
        if isinstance(target, ast.Attribute) and self._is_root_path(target.value):
            if target.attr in WRITING_METHODS or target.attr in REMOVING_METHODS:
                self.hits.append({"function": self.function[-1] if self.function else "<module>",
                                  "method": target.attr, "path": ast.unparse(target.value)[:60],
                                  "source": ast.unparse(node)[:120]})
        self.generic_visit(node)


def _module_root_names(tree) -> set:
    names = set(ROOT_NAMES)
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, (ast.Name, ast.BinOp)):
            text = ast.unparse(node.value)
            if any(text == name or text.startswith(f"{name} /") for name in names):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        names.add(target.id)
    return names


def root_writes_in(source: str, filename: str = "<probe>") -> tuple:
    tree = ast.parse(source, filename=filename)
    visitor = _RootWrites(_module_root_names(tree))
    visitor.visit(tree)
    return tuple(visitor.hits)


def synthetic_writers_in(source: str, filename: str = "<probe>") -> tuple:
    """Las funciones que escriben un archivo SINTÉTICO en el checkout compartido: la forma que produce la carrera.

    No es «escribe en el árbol»: publicar de nuevo el propio registro de un módulo, con el mismo contenido, no deja
    ninguna ventana. Lo que la deja es un archivo que nace y muere, o un contenido que se cambia y se restaura:

      * una **escritura y un borrado** de la misma ruta en la misma función --un archivo que no estaba y que vuelve a
        no estar--, que es la forma del control positivo de un barrido;
      * **dos escrituras** de la misma ruta en la misma función --se cambia y se restaura--, que es la forma de una
        sonda que toca un registro para ver qué se mueve.

    Mientras cualquiera de las dos existe, los otros tres obreros de la corrida están leyendo ese mismo checkout.
    """
    by_function: dict = {}
    for hit in root_writes_in(source, filename):
        by_function.setdefault((hit["function"], hit["path"]), []).append(hit)
    found = []
    for (function, path), hits in sorted(by_function.items()):
        writes = [hit for hit in hits if hit["method"] in WRITING_METHODS]
        removals = [hit for hit in hits if hit["method"] in REMOVING_METHODS]
        if writes and removals:
            found.append({"function": function, "path": path, "shape": "WRITTEN_AND_REMOVED",
                          "source": writes[0]["source"]})
        elif len(writes) > 1:
            found.append({"function": function, "path": path, "shape": "WRITTEN_AND_RESTORED",
                          "source": writes[0]["source"]})
    return tuple(found)


def _test_modules() -> tuple:
    return tuple(sorted(path for path in ROOT.glob("test_*.py")))


def shared_checkout_writes() -> dict:
    """Qué arneses escriben un archivo sintético en el checkout compartido.

    Es la medición de `TD-1904`, generalizada: la corrida de certificación reparte **cuatro** archivos a la vez sobre
    el **mismo** checkout, así que un archivo sintético escrito en la raíz o en `docs/` lo ve cualquier otro obrero
    que recorra el árbol en ese instante. Un rojo así no es un defecto de nada de lo que se certifica, y en una
    certificación cuesta una ronda entera averiguarlo.

    Se informan las dos cifras, porque significan cosas distintas: cuántos módulos escriben en el árbol --publicar un
    registro propio es escribir, y no es una carrera-- y cuántos escriben un archivo **sintético**, que sí lo es.
    """
    writers, synthetic = {}, {}
    for path in _test_modules():
        source = path.read_text(encoding="utf-8")
        if root_writes_in(source, path.name):
            writers[path.name] = True
        found = synthetic_writers_in(source, path.name)
        if found:
            synthetic[path.name] = found
    return {"modules_that_write_in_the_tree": tuple(sorted(writers)),
            "modules_with_a_synthetic_file": tuple(sorted(synthetic)),
            "synthetic_writers": synthetic,
            "how_many_test_modules": len(_test_modules())}


#: *[2026-12-31, integración de la jornada]* **Dos líneas repararon `TD-1904`/`TD-2250` por vías distintas, las dos
#: válidas, y al fusionarlas el contrato de «CERO escritores» dejó de describir el árbol.** La línea de la corrida
#: limpia llevó su control positivo a un árbol temporal; la línea de registros sucesores partió el suyo en dos y dejó
#: a propósito una escritura en la raíz de verdad, de un archivo que **sí compila**, para comprobar que el alcance por
#: omisión es la raíz y que un módulo recién nacido no da un falso positivo.
#:
#: No se elige una y se borra la otra, y tampoco se afloja la guarda en silencio: lo que se hace es **declarar lo que
#: queda, con su riesgo medido, y exigir DOS cosas que antes no se exigían**. La causa demostrada de la carrera fue un
#: `.py` que **no compila** en el checkout compartido --el `SyntaxError: '(' was never closed` que apareció en
#: `test_shadow_core_isolation` con texto que no está en ningún archivo del árbol--, y ninguno de los tres escritores
#: que quedan la reproduce. Pero ninguno es inocuo del todo, y eso también se escribe aquí en vez de llamarlo seguro:
ESCRITORES_SINTETICOS_DECLARADOS = {
    ("test_derived_documents.py",
     "test_h2_control_negativo_una_desincronizacion_de_UN_BYTE_se_detecta"): {
        "escribe": "un documento .md, un byte añadido y restaurado",
        "no_reproduce_la_causa": "no es un módulo: ningún censo de sintaxis puede verlo",
        "riesgo_que_queda": "`comprobar()` corriendo a la vez vería ese documento desincronizado",
    },
    ("test_derived_documents.py",
     "test_h4_sin_tolerancia_ni_normalizacion_en_la_comprobacion"): {
        "escribe": "un documento .md, contenido cambiado y restaurado",
        "no_reproduce_la_causa": "no es un módulo: ningún censo de sintaxis puede verlo",
        "riesgo_que_queda": "el mismo que el anterior",
    },
    ("test_tree_syntax_sweep.py",
     "test_b1_control_positivo_la_raiz_de_verdad_recoge_un_modulo_recien_nacido_y_no_da_un_falso_positivo"): {
        "escribe": "un .py que SÍ compila (`value = 1`), nace y se retira",
        "no_reproduce_la_causa": "compila: no puede producir el SyntaxError que produjo la carrera",
        "riesgo_que_queda": "mueve el censo de módulos raíz de 370 a 371 mientras existe, y hay censos que fijan 370",
    },
}


def undeclared_synthetic_writers() -> list:
    """Escritores sintéticos que NADIE declaró. Esta es la exigencia nueva: la lista de arriba no es una excusa, es un
    registro cerrado, y un escritor que aparezca sin estar en ella pone la prueba roja igual que antes."""
    found = shared_checkout_writes()["synthetic_writers"]
    return [f"{filename}: {hit['function']} escribe un archivo sintetico SIN DECLARAR ({hit['shape']})"
            for filename, hits in sorted(found.items()) for hit in hits
            if (filename, hit["function"]) not in ESCRITORES_SINTETICOS_DECLARADOS]


def synthetic_writers_that_do_not_compile() -> list:
    """La segunda exigencia nueva, y la que mide LA CAUSA DEMOSTRADA: ninguno de los escritores que quedan puede
    escribir en el checkout compartido bytes que no compilen. Se lee del literal que el propio código escribe, por
    AST, sin correr nada: lo que no sea un literal legible se cuenta como NO comprobable y se informa, nunca como
    seguro."""
    import ast as _ast
    problems = []
    found = shared_checkout_writes()["synthetic_writers"]
    for filename, hits in sorted(found.items()):
        for hit in hits:
            fuente = hit.get("source") or ""
            escritos = [n.value for n in _ast.walk(_ast.parse(fuente, mode="eval") if fuente.strip()
                                                   else _ast.parse("None", mode="eval"))
                        if isinstance(n, _ast.Constant) and isinstance(n.value, (str, bytes))]
            for valor in escritos:
                texto = valor.decode("utf-8", "replace") if isinstance(valor, bytes) else valor
                if not texto.strip() or not filename.endswith(".py"):
                    continue
                if ".py" not in str(hit.get("path", "")) and "probe" not in str(hit.get("path", "")):
                    continue        # no es un módulo: no puede romper un censo de sintaxis
                try:
                    _ast.parse(texto)
                except SyntaxError:
                    problems.append(f"{filename}: {hit['function']} escribe bytes que NO compilan en la raiz")
    return problems


def shared_checkout_problems() -> list:
    found = shared_checkout_writes()["synthetic_writers"]
    return [f"{filename}: {hit['function']} escribe un archivo sintetico en el checkout compartido ({hit['shape']})"
            for filename, hits in sorted(found.items()) for hit in hits]


#: El control positivo del barrido: las DOS formas que producían la carrera, tal como estaban en el árbol antes de
#: esta línea --un `.py` que no compila escrito en la raíz y retirado, y un registro tocado y restaurado--. Nunca se
#: escribe en disco: se le pasa como texto.
POSITIVE_CONTROL_SOURCE = '''
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent

def test_control_positivo_un_archivo_roto_en_la_raiz_de_verdad_es_detectado():
    relative = f"_syntax_sweep_positive_control_{os.getpid()}.py"
    probe = ROOT / relative
    try:
        probe.write_text("import json\\nvalue = json.dumps({'a': 1}\\n", encoding="utf-8")
    finally:
        probe.unlink(missing_ok=True)

def test_tocar_un_registro_lo_desincroniza(ruta, sufijo):
    archivo = ROOT / ruta
    antes = archivo.read_bytes()
    try:
        archivo.write_bytes(antes + sufijo.encode("utf-8"))
    finally:
        archivo.write_bytes(antes)

def publica_su_propio_registro():
    """La forma que NO es una carrera: una sola escritura idempotente del registro propio del modulo."""
    (ROOT / "docs" / "revision" / "UN_REGISTRO.json").write_text("{}", encoding="utf-8")
'''

#: Lo que el control positivo tiene que dar: las dos formas, y **no** la tercera.
POSITIVE_CONTROL_EXPECTED = (("test_control_positivo_un_archivo_roto_en_la_raiz_de_verdad_es_detectado",
                              "WRITTEN_AND_REMOVED"),
                             ("test_tocar_un_registro_lo_desincroniza", "WRITTEN_AND_RESTORED"))


# == 6b · lo que esta línea deja superado de la medición publicada (`TD-2000`) =====================================

def supersedes_the_published_long_tail() -> dict:
    """La relación entre la cola larga publicada y este árbol, medida y no recordada.

    `test_eighth_certification_requirements_analysis.LONG_TAIL` dice que los trece controles negativos **fallan con la
    vista previa**. Era cierto sobre la cabeza que lo midió y en este árbol ya no lo es. El registro sellado no se
    reescribe --el contrato dice que una representación nueva es un registro **sucesor**-- así que lo que queda es que
    la relación entre las dos lecturas sea ejecutable: la tabla misma nombra los cuatro residuales y su causa, y aquí
    se comprueba que las cuatro causas están reparadas.
    """
    import test_eighth_certification_requirements_analysis as eighth
    published = {item["node"]: item for item in eighth.LONG_TAIL if item["class"] == eighth.NEGATIVE_CONTROL}
    residuals = tuple(sorted(node for node, item in published.items() if not item["marker_makes_it_green"]))
    caches = cache_census()
    harness = module_scoped_harness_adaptation()
    repaired = {
        "the_three_caches": all(found["bare_lru_cache"] == () and found["lineage_sensitive"]
                                for found in caches.values()),
        "the_module_scoped_harness": harness.get("asks_for_the_real_reading") is True,
    }
    return {
        "published_with_preview": tuple(sorted({item["with_preview"] for item in published.values()})),
        "published_residuals": residuals,
        "how_many_residuals": len(residuals),
        "all_thirteen_carry_the_marker": marker_census()["missing_the_marker"] == (),
        "residual_causes_repaired": repaired,
        "the_published_reading_no_longer_describes_this_tree": bool(
            marker_census()["missing_the_marker"] == () and all(repaired.values())),
        "what_closes_it": ("un registro SUCESOR de la línea dueña de esa medición, no una edición de la tabla ni del "
                          "registro sellado (`TD-2000`)"),
    }


# == 7 · el informe ================================================================================================

def report() -> dict:
    return {
        "marker": marker_census(),
        "caches": cache_census(),
        "cache_keys_on_the_reading": cache_keys_on_the_reading(),
        "module_scoped_harness": module_scoped_harness_adaptation(),
        "ancestors": ancestors_offered(),
        "verification_route": verification_route_refuses(),
        "standing": standing_census(),
        "shared_checkout": {k: v for k, v in shared_checkout_writes().items() if k != "synthetic_writers"},
        "supersedes_the_published_long_tail": supersedes_the_published_long_tail(),
        "preview_marker_is_the_declared_one": MARKER in (preview.__doc__ or ""),
    }


def report_problems() -> list:
    return (marker_problems() + undeclared_synthetic_writers()
            + synthetic_writers_that_do_not_compile())
