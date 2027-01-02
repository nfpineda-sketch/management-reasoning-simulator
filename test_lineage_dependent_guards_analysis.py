"""P15-02 (`TD-2750`): QUÉ guardas del árbol dependen del estado del linaje, **derivado** y no buscado a mano.

*[Cierra la parte ejecutable de `TD-2550`: «una promoción de linaje es un cambio de premisa global, y hoy no hay
ninguna lista derivada del árbol que diga qué guardas dependen de que un miembro sea `CANDIDATE`. Se encontraron
buscando a mano (`core_lineage_ok`, `successor_status`, `CoreLineageNotCertified`, `ra.gate(`) sobre 65 archivos. Una
pieza que derivara esa lista —como `test_clean_certification_run_analysis.NEGATIVE_CONTROLS` deriva los trece
controles— haría la próxima promoción medible en vez de exploratoria.»]*

**SÓLO LECTURA.** No promueve ninguna enmienda, no escribe ningún registro, no toca `clinical_core/`, el lector,
`validation/`, los baselines, las concesiones ni las instantáneas, y no cambia ninguna bandera. Instala y retira una
lectura del linaje dentro de su propio proceso para **medir**, y la devuelve siempre.

POR QUÉ NO BASTA UN `grep`, y por qué tampoco basta el alcance transitivo. Medido antes de elegir el método: el
cierre transitivo de importaciones de un módulo de prueba de la raíz tiene **195 módulos de media**, y con él
**943 de 1011** módulos «alcanzan» una costura del linaje. Un predicado que señala al 93 % del árbol no es una lista:
es el árbol. Por eso la derivación son **dos capas**, y la primera sólo sirve para que la segunda sea pagable.

1. **Candidatos, por referencia DIRECTA** (`candidates()`): el módulo de prueba, o su hermano `_analysis`, nombra una
   de las costuras por las que el estado del linaje se hace visible. Es barato (sólo AST, sin importar nada) y es un
   **superconjunto**: señalar de más es correcto aquí, porque la segunda capa descarta.
2. **Dependencia, MEDIDA** (`confirm()`): se invoca la función de prueba bajo la lectura real y bajo una lectura
   forzada al estado opuesto al declarado en disco, y se mira si el resultado **cambia**. Eso no es una heurística: es la definición de
   «depende del estado del linaje». Una función que no se puede invocar sin su arnés se **declara** como tal, igual
   que `NOT_CALLABLE_WITHOUT_ITS_HARNESS` en la corrida limpia, en vez de contarse como si se hubiera medido.

LAS COSTURAS. El estado del linaje se hace visible por un conjunto pequeño y declarado de sitios. `seams_that_move()`
**mide** cuáles de ellos cambian de verdad al cambiar la lectura, de modo que la lista de costuras tampoco se cree de
palabra: una costura que no se moviera quedaría dicha y no usada.
"""
from __future__ import annotations

import ast
import contextlib
import importlib
import inspect
import pathlib
import re
import time

ROOT = pathlib.Path(__file__).resolve().parent

#: Atributos y nombres por los que el estado del linaje entra en una prueba.
SEAM_NAMES = ("successor_status", "core_lineage_verdict", "core_lineage_ok", "core_lineage_reason",
              "lineage_verdict", "core_lineage_cache_clear", "tone_support_witness")

#: Textos que sólo existen porque el linaje los produce: el motivo, la condición de la compuerta, los dos estados y
#: la clase abierta del índice de registros sellados.
SEAM_STRINGS = ("CoreLineageNotCertified", "active_core_certified", "phase2_digest", "CANDIDATE", "CERTIFIED",
                "certified member of the core lineage", "LINEAGE_RECORD_OPEN")

#: Llamadas cuyo resultado lleva la condición del linaje dentro.
SEAM_CALLS = ("availability", "gate")


# == 1 · los candidatos, por referencia directa (AST, sin importar nada) ==========================================

def _seams_named_in(path: pathlib.Path) -> set:
    text = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError:                       # un archivo que no compila no puede nombrar nada: se dice, no se cree
        return {"?no compila"}
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in SEAM_NAMES:
            found.add(node.attr)
        elif isinstance(node, ast.Name) and node.id in SEAM_NAMES:
            found.add(node.id)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            for needle in SEAM_STRINGS:
                if needle in node.value:
                    found.add(f"str:{needle}")
    for call in SEAM_CALLS:
        if re.search(rf"\b{call}\s*\(", text):
            found.add(f"call:{call}")
    return found


def candidates(root: pathlib.Path | None = None) -> dict:
    """Los módulos `test_*` de la raíz que nombran una costura, ellos o su hermano `_analysis`. Superconjunto."""
    base = pathlib.Path(root or ROOT)
    out = {}
    for path in sorted(base.glob("test_*.py")):
        seams = _seams_named_in(path)
        sibling = base / f"{path.stem}_analysis.py"
        if sibling.exists():
            seams |= {f"{name}@analysis" for name in _seams_named_in(sibling)}
        if seams:
            out[path.name] = tuple(sorted(seams))
    return out


def candidate_census(root: pathlib.Path | None = None) -> dict:
    base = pathlib.Path(root or ROOT)
    every = sorted(path.name for path in base.glob("test_*.py"))
    named = candidates(base)
    return {"test_modules_in_the_root": len(every), "name_a_seam_directly": len(named),
            "do_not_name_any_seam": len(every) - len(named), "by_module": named}


# == 2 · la lectura falseada, que es la que hoy falsea lo que las guardas afirman ==================================

@contextlib.contextmanager
def status_reading(status):
    """Instala una lectura del miembro ACTIVO y delega el resto en la lectura anterior.

    Acotada al miembro activo **a propósito**: lo que se mide es la dependencia del estado del núcleo ACTIVO, que es
    lo único que una promoción mueve. Forzar también a los antecesores pondría roja una guarda por una razón distinta
    de la que se está midiendo, y entonces la medición diría «depende» de algo que no depende.
    """
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    before = ev.successor_status
    active = rs.CORE_LINEAGE[-1].version_id

    assert status in (rs.CERTIFIED, rs.CANDIDATE), status

    def reading(entry):
        return status if entry.version_id == active else before(entry)

    ev.successor_status = reading
    ev.core_lineage_cache_clear()
    try:
        yield
    finally:
        ev.successor_status = before
        ev.core_lineage_cache_clear()


def real_and_opposite_status():
    """El registro en disco es la referencia independiente: una vista previa no cambia su declaración."""
    import runtime_shadow as rs
    from test_core_stage import declared_active_status
    real = declared_active_status()
    return real, rs.CANDIDATE if real == rs.CERTIFIED else rs.CERTIFIED


def candidate_reading():
    """Conserva el control explícito del estado CANDIDATE, distinto del estado opuesto."""
    import runtime_shadow as rs
    return status_reading(rs.CANDIDATE)


#: Las costuras, como sondas invocables. Cada una devuelve un valor comparable; ninguna escribe nada.
def _probe_verdict():
    import runtime_shadow_evidence as ev
    return tuple(sorted(ev.core_lineage_verdict()["failed"]))


def _probe_ok():
    import runtime_shadow_evidence as ev
    return ev.core_lineage_ok()


def _probe_reason():
    import runtime_shadow_evidence as ev
    return bool(ev.core_lineage_reason())


def _probe_status():
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    return ev.successor_status(rs.CORE_LINEAGE[-1])


def _probe_gate():
    import runtime_authority as ra
    return ra.gate({}, environ={}).conditions["phase2_digest"]


def _probe_tone():
    import runtime_tone_support as tone
    return tone.availability() is None


def _probe_ensemble():
    import runtime_shadow_families as fam
    opened = fam.RegionEnsemble.open("gi_bleed", "gi_bleed_57m")
    return bool(opened is not None and not opened.refused)


SEAM_PROBES = {
    "core_lineage_verdict().failed": _probe_verdict,
    "core_lineage_ok()": _probe_ok,
    "core_lineage_reason() is non-empty": _probe_reason,
    "successor_status(active)": _probe_status,
    "gate().conditions['phase2_digest']": _probe_gate,
    "runtime_tone_support.availability() is None": _probe_tone,
    "RegionEnsemble.open(gi_bleed) opens": _probe_ensemble,
}


def seams_that_move() -> dict:
    """Cuáles de las costuras declaradas cambian de verdad al cambiar la lectura. Medido, no declarado."""
    declared, opposite = real_and_opposite_status()
    real = {}
    with status_reading(declared):
        for name, probe in SEAM_PROBES.items():
            try:
                real[name] = ("value", probe())
            except Exception as error:                  # una sonda que falla se dice tal cual, no se esconde
                real[name] = ("raised", type(error).__name__)
    falsified = {}
    with status_reading(opposite):
        for name, probe in SEAM_PROBES.items():
            try:
                falsified[name] = ("value", probe())
            except Exception as error:
                falsified[name] = ("raised", type(error).__name__)
    moved = tuple(sorted(name for name in SEAM_PROBES if real[name] != falsified[name]))
    return {"real": real, "falsified": falsified, "moved": moved,
            "did_not_move": tuple(sorted(set(SEAM_PROBES) - set(moved))),
            "how_many_move": len(moved), "of": len(SEAM_PROBES)}


# == 3 · la dependencia, medida función por función ===============================================================

NOT_CALLABLE = "needs a fixture; a function that cannot be invoked is declared, never counted as measured"


def _outcome(function) -> str:
    try:
        function()
    except AssertionError:
        return "red:AssertionError"
    except Exception as error:
        return f"red:{type(error).__name__}"
    return "green"


def guard_functions_of(module_name: str) -> tuple:
    # `TD-2605` (2027-01-01): se llamaba `test_functions_of`. No es una prueba: es la utilidad que enumera las
    # funciones de prueba de un módulo, y toma un argumento. pytest la recogía como prueba y le pedía un fixture
    # `module_name` que no existe, de modo que este archivo daba **1 error de recolección** en la certificación
    # integral. No se veía corriendo `test_lineage_dependent_guards.py`, que es el archivo de controles: sólo
    # aparece cuando la suite recoge también el de análisis.
    """Las funciones `test_*` de nivel superior de un módulo, leídas por AST. No importa el módulo."""
    path = ROOT / f"{module_name}.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return tuple(node.name for node in tree.body
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"))


def confirm(module_name: str, budget_s: float = 120.0) -> dict:
    """Si el resultado de cada función de prueba de `module_name` CAMBIA al falsear la lectura del linaje.

    Devuelve, por función, el resultado bajo la lectura real y bajo la falseada. `depends` son las que cambian: ésas
    dependen del estado del núcleo activo, por definición y no por parecido. Nunca deja la lectura cambiada.
    """
    started = time.monotonic()
    module = importlib.import_module(module_name)
    rows, depends, not_callable = {}, [], []
    for name in guard_functions_of(module_name):
        function = getattr(module, name, None)
        if function is None or list(inspect.signature(function).parameters):
            not_callable.append(name)
            continue
        if time.monotonic() - started > budget_s:
            not_callable.append(name)
            continue
        declared, opposite = real_and_opposite_status()
        with status_reading(declared):
            real = _outcome(function)
        with status_reading(opposite):
            falsified = _outcome(function)
        rows[name] = {"real": real, "falsified": falsified, "moved": real != falsified}
        if real != falsified:
            depends.append(name)
    return {"module": module_name, "by_function": rows, "depends": tuple(depends),
            "not_callable": tuple(not_callable), "how_many_depend": len(depends),
            "how_many_measured": len(rows), "seconds": round(time.monotonic() - started, 1)}


def problems(root: pathlib.Path | None = None) -> list:
    """Lo que haría inservible a esta capa, comprobado sobre sí misma."""
    found = []
    census = candidate_census(root)
    if census["test_modules_in_the_root"] < 900:
        found.append(f"el censo ve {census['test_modules_in_the_root']} módulos de prueba: no está mirando la raíz")
    if not census["name_a_seam_directly"]:
        found.append("ningún módulo nombra una costura: el vocabulario de costuras no está midiendo nada")
    if census["name_a_seam_directly"] >= census["test_modules_in_the_root"] * 0.5:
        found.append("los candidatos son más de la mitad del árbol: eso no es una lista, es el árbol")
    for name, seams in census["by_module"].items():
        if "?no compila" in seams:
            found.append(f"{name}: no compila")
    moved = seams_that_move()
    if not moved["moved"]:
        found.append("ninguna costura se mueve al falsear la lectura: la medición no está midiendo")
    return found


def confirm_function(module_name: str, function_name: str) -> dict:
    """La misma medición para UNA función, para que una prueba pueda comprobar la derivación sin pagar un módulo.

    Mismo contrato que `confirm()`: resultado real, resultado falseado, y si cambia. Nunca deja la lectura cambiada.
    """
    module = importlib.import_module(module_name)
    function = getattr(module, function_name)
    if list(inspect.signature(function).parameters):
        return {"module": module_name, "function": function_name, "measured": False, "why": NOT_CALLABLE}
    declared, opposite = real_and_opposite_status()
    with status_reading(declared):
        real = _outcome(function)
    with status_reading(opposite):
        falsified = _outcome(function)
    return {"module": module_name, "function": function_name, "measured": True,
            "real": real, "falsified": falsified, "moved": real != falsified}


def covers_the_hand_found_controls() -> dict:
    """Si la derivación ENCUENTRA lo que se encontró a mano. El control de que la lista derivada no pierde nada.

    Los trece controles negativos del linaje se localizaron buscando a mano sobre 65 archivos (`TD-2550`). Si la
    derivación no los contuviera, sería más corta que el método que viene a sustituir y no serviría.
    """
    import test_clean_certification_run_analysis as hand
    named = set(candidates())
    by_hand = {node.split("::")[0] for node in hand.NEGATIVE_CONTROLS}
    return {"found_by_hand_modules": tuple(sorted(by_hand)),
            "covered": tuple(sorted(by_hand & named)),
            "missing": tuple(sorted(by_hand - named)),
            "derived_modules": len(named),
            "how_many_more_than_the_hand_search": len(named) - len(by_hand)}


def sweep(modules=None, budget_s: float = 90.0) -> dict:
    """La barrida entera: la lista derivada, medida función por función. Es el entregable de `TD-2750`.

    Pensada para correrse ANTES de promover un miembro del linaje, no dentro de la suite: sobre los 236 candidatos
    del árbol cuesta unos 3 300 s de cómputo, y cada módulo se mide mejor en su **propio proceso** para que ninguno
    contamine a otro (`TD-2410` es exactamente ese defecto). El comando de la barrida por subprocesos queda en
    `docs/REGISTRO_DEUDA_TECNICA.md`, entrada `TD-2750`.

    `will_go_red` es la respuesta a «qué rompe la próxima promoción»; `red_now` es «qué sigue roto por la última».
    """
    names = tuple(modules) if modules is not None else tuple(name[:-3] for name in candidates())
    will_go_red, red_now, moved_both_ways, failed_to_measure = [], [], [], {}
    measured = not_callable = 0
    for name in names:
        try:
            got = confirm(name, budget_s=budget_s)
        except BaseException as error:          # un módulo que ni se deja recorrer se DECLARA, no se cuenta
            failed_to_measure[name] = f"{type(error).__name__}: {str(error)[:140]}"
            continue
        measured += got["how_many_measured"]
        not_callable += len(got["not_callable"])
        for function, row in got["by_function"].items():
            if not row["moved"]:
                continue
            node = f"{name}::{function}"
            if row["real"] == "green":
                will_go_red.append(node)
            elif row["falsified"] == "green":
                red_now.append(node)
            else:
                moved_both_ways.append(node)
    return {"modules": len(names), "functions_measured": measured, "declared_not_callable": not_callable,
            "will_go_red_at_the_next_promotion": tuple(sorted(will_go_red)),
            "red_now_because_of_the_last_one": tuple(sorted(red_now)),
            "moved_but_red_both_ways": tuple(sorted(moved_both_ways)),
            "could_not_be_measured": failed_to_measure,
            "how_many_depend": len(will_go_red) + len(red_now) + len(moved_both_ways)}
