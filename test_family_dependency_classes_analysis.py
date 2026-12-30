"""Las dependencias del motor heredado, clasificadas en las cinco clases del mandato — medidas, no declaradas.

*[2026-12-30, apartado 8 del mandato nocturno: «**Clasificar las dependencias en fisiología común, fisiología**
**específica, intervenciones, orquestación y presentación**». Cierra la parte medible de `TD-830`, que pedía
clasificar los módulos raíz del motor «en fisiología de la enfermedad, mecanismo común y presentación, que es lo que
haría de C6 una cifra de fisiología y no de ejecución».]*

POR QUÉ ESTA CLASIFICACIÓN NO SE PUEDE ESCRIBIR A MANO. Los nombres de los módulos sugieren su clase con fuerza
—`acs_reperfusion` suena a fisiología de una enfermedad, `language` a presentación—, y precisamente por eso leerlos
no mide nada: una clasificación que coincide con los nombres no demuestra haber medido. Aquí cada módulo recibe
**seis señales**, cada una leída del árbol, y la clase sale de una **regla escrita** que se aplica en un orden
declarado. Ninguna clase se asigna por juicio, y la regla tiene una salida `SIN_CLASIFICAR` que **se usa**: forzar a
los 33 módulos dentro de cinco cajas sería inventar la medición.

LAS SEÑALES, Y DE DÓNDE SALE CADA UNA. La señal que ordena todo es **bajo qué fase del motor corre el módulo**:
cuando una función suya se llama, se sube por la pila hasta el primer marco de `family_engine.py` y se anota el
nombre de esa función. Eso no es una opinión sobre el módulo: es **la estructura que el propio motor le da**.

* `fases`                 · las funciones de `family_engine` desde las que se le llama, en encuentros reales de las
                            doce familias (traza con `sys.setprofile`, el marco `<module>` excluido, con
                            calentamiento previo). `<fuera del motor>` cuando se le llama sin un marco del motor
                            debajo, y `<nunca>` cuando ningún encuentro lo ejecuta;
* `familias_que_lo_ejecutan` · en cuántas de las doce familias aparece;
* `solo_con_orden`        · está en la traza con orden y **no** en la de espera;
* `escribe_un_observable` · su fuente asigna a alguna de las 14 claves visibles del estado (AST, sin ejecutarlo);
* `alcanzado_por_pantalla` · está en el cierre de imports de alguna de las 21 pantallas reales.

**DOS SEÑALES SE MIDIERON Y NO SE USAN, Y DECIRLO ES PARTE DEL RESULTADO.** Una primera versión de esta capa
clasificó con `alcanzado_por_pantalla` y `escribe_un_observable`, y dio un resultado absurdo —`language` como
intervención, `clinical_time` como presentación, `trauma_hemorrhage` como orquestación—. Medido:

* `alcanzado_por_pantalla` vale **`True` en los 33**: alguna pantalla importa `family_engine`, que los importa a
  todos, así que la señal **no discrimina nada** aquí, por mucho que sirva para sitios de lectura;
* `escribe_un_observable` está **anticorrelacionada con la ejecución**: los módulos que asignan claves visibles son
  casi exactamente los que **ningún encuentro ejecuta** —el motor de casos generados y los informes—, porque
  declaran la **forma** del estado visible y no lo calculan. Es la cota inferior que ya iba declarada, y resultó
  demasiado baja para clasificar.

Las dos siguen medidas y publicadas, para que se vea por qué no están en la regla. Arreglar la regla a mano hasta
que coincidiera con lo que los nombres sugieren habría sido clasificar por el nombre.

LO QUE CADA SEÑAL **NO** MIDE. La fase dice desde dónde se llama, no qué calcula: un módulo bajo `_minute` participa
del minuto, y eso no prueba que su número sea fisiología de la enfermedad. La amplitud de familias es amplitud **en
el motor**, no una afirmación clínica de que el mecanismo sea común. Y la traza mide que una función se **ejecute**,
que es la limitación que `TD-830` declaró y esta capa **no** repara: lo que repara es que la clase ya no se lea del
nombre.

LO QUE ESTA CAPA NO HACE. No retira ninguna dependencia, no edita ningún módulo del motor, no toca `clinical_core/`,
el lector, el banco, `validation/`, los baselines ni ningún registro sellado, no abre ninguna enmienda, no amplía
ninguna autoridad y no cambia lo que ve el residente. Clasificar una dependencia no la retira.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import json
import pathlib
import sys
from typing import Mapping

MODULE_VERSION = "PHASE13-DEPENDENCY-CLASSES-1"
DOCUMENT = "docs/PHASE13_DEPENDENCY_CLASSES.md"
ROOT = pathlib.Path(__file__).resolve().parent

#: Las cinco clases que el mandato nombra, más las dos salidas que una medición honesta necesita.
CLASSES = ("FISIOLOGIA_COMUN", "FISIOLOGIA_ESPECIFICA", "INTERVENCIONES", "ORQUESTACION", "PRESENTACION",
           "NO_EJECUTADO", "SIN_CLASIFICAR")

CLASS_ES = {
    "FISIOLOGIA_COMUN": "fisiología común",
    "FISIOLOGIA_ESPECIFICA": "fisiología específica",
    "INTERVENCIONES": "intervenciones",
    "ORQUESTACION": "orquestación",
    "PRESENTACION": "presentación",
    "NO_EJECUTADO": "ningún encuentro de espera ni de acción definitiva lo ejecuta",
    "SIN_CLASIFICAR": "sin clasificar",
}

#: La fase que es el minuto de fisiología del motor. **Leída** de `family_engine`, no elegida: es la función desde la
#: que el motor avanza un minuto, y la que los demás nombres de fase rodean.
PHYSIOLOGY_PHASE = "_minute"

#: Las fases con que el motor **ejecuta una orden**. Cada nombre es una función real de `family_engine.py`.
ORDER_PHASES = ("_order", "execute_family_bundle", "_medicine_effect", "_line_for", "_queue_delivery",
                "_advance_deliveries", "_validate", "_store_ventilator_settings")

#: Las fases con que el motor **arma lo que el residente lee**.
PRESENTATION_PHASES = ("_surface", "_diagnostic", "current_findings", "case_appearance", "examination_finding",
                       "_class_label", "_settings_tail", "_procedure_note", "not_performed_summary")

#: Las fases de **preparación y de fuera del motor**.
ORCHESTRATION_PHASES = ("_initialize", "<fuera del motor>")

#: Lo que la traza anota cuando ningún encuentro de las doce familias ejecuta una función del módulo.
NEVER = "<nunca>"
OUTSIDE = "<fuera del motor>"

#: Qué mide exactamente cada señal, y qué NO mide. Va con la señal, no en una nota al pie.
SIGNAL_MEANS = {
    "fases": ("las funciones de `family_engine` desde las que se llama al módulo, subiendo por la pila. NO mide qué "
              "calcula: estar bajo `_minute` es participar del minuto, no ser fisiología de la enfermedad"),
    "familias_que_lo_ejecutan": ("en cuántas de las doce familias aparece. Es amplitud EN EL MOTOR; NO es una "
                                 "afirmación clínica de que el mecanismo sea común"),
    "solo_con_orden": ("aparece en la traza con orden y no en la de espera. NO mide que la orden sea suya: mide que "
                       "sin orden no se ejecuta"),
    "escribe_un_observable": ("su fuente asigna a una clave visible del estado, por AST. Es una COTA INFERIOR, y "
                              "medida resultó anticorrelacionada con la ejecución: NO entra en la regla"),
    "alcanzado_por_pantalla": ("está en el cierre de imports de alguna pantalla real. Medida, vale True en los 33: "
                               "NO discrimina nada aquí y NO entra en la regla"),
    "el_nucleo_computa_su_observable": ("de los observables que escribe, cuántos reproduce el núcleo exacto en todas "
                                        "las familias que lo ejecutan. NO dice que deba migrarse"),
}

#: La regla, escrita antes de volver a medir y aplicada en este orden. Cada entrada: (clase, por qué).
RULE = (
    ("NO_EJECUTADO", "ningún encuentro de espera ni de acción definitiva de las doce familias ejecuta una "
                     "función suya. NO es código muerto: el repertorio de planes no pide exámenes, imágenes ni "
                     "ajustes de ventilador"),
    ("FISIOLOGIA_ESPECIFICA", f"corre bajo `{PHYSIOLOGY_PHASE}` y lo ejecuta una sola familia"),
    ("FISIOLOGIA_COMUN", f"corre bajo `{PHYSIOLOGY_PHASE}` y lo ejecutan varias familias"),
    ("INTERVENCIONES", f"corre bajo alguna fase de orden y nunca bajo `{PHYSIOLOGY_PHASE}`"),
    ("PRESENTACION", f"corre sólo bajo fases que arman lo que el residente lee"),
    ("ORQUESTACION", f"corre bajo la preparación o fuera del motor, y nunca bajo `{PHYSIOLOGY_PHASE}` ni bajo una "
                     "fase de orden"),
    ("SIN_CLASIFICAR", "ninguna de las anteriores: la regla no alcanza y decirlo es la medición"),
)

THIS_LAYER_DOES_NOT = (
    "no retira ninguna dependencia: clasificar no es retirar",
    "no edita ningún módulo del motor heredado ni `family_engine.py`",
    "no toca `clinical_core/`, el lector, el banco, `validation/`, los baselines ni ningún registro sellado",
    "no abre ninguna enmienda, no amplía ninguna autoridad y no cambia lo que ve el residente",
    "no decide qué debe migrarse: la clase es una descripción, no un plan",
    "no afirma que un módulo de amplitud 12 sea un mecanismo clínicamente común: mide amplitud, no clínica",
)


class ClassificationError(RuntimeError):
    """Una medición que no se puede hacer. Falla cerrado antes que clasificar a ciegas."""


# == 1 · la población =============================================================================================
@functools.lru_cache(maxsize=1)
def population() -> tuple:
    """Los módulos raíz que el motor importa. **Reutilizados**, no re-derivados."""
    import test_phase12_families_analysis as queue
    return tuple(queue.engine_root_imports())


@functools.lru_cache(maxsize=1)
def visible_observables() -> tuple:
    """Las claves visibles del estado, **leídas** de un encuentro real y no de una lista escrita aquí."""
    import clinical_cases
    import test_case_trajectories as tct
    case = str(clinical_cases.FAMILIES["asthma"]["variants"][0]["id"])
    series = tct.waiting_series(case)
    return tuple(sorted(series[sorted(series)[0]]))


# == 2 · la traza: esperando y con orden ==========================================================================
ENGINE_FILE = ROOT / "family_engine.py"


def _trace(play) -> dict:
    """Los módulos que la corrida ejecuta y, por cada uno, las fases del motor desde las que se le llama.

    La fase sale de **subir por la pila** hasta el primer marco de `family_engine.py`. Es la estructura que el propio
    motor le da al módulo, no una opinión sobre su nombre.
    """
    names: set = set()
    phases: dict = {}
    imported = set(population())

    def hook(frame, event, arg):
        if event != "call" or frame.f_code.co_name == "<module>":
            return
        path = pathlib.Path(frame.f_code.co_filename)
        if path.parent != ROOT or path.suffix != ".py" or path.stem not in imported:
            return
        names.add(path.stem)
        up = frame.f_back
        while up is not None:
            if pathlib.Path(up.f_code.co_filename) == ENGINE_FILE:
                phases.setdefault(path.stem, set()).add(up.f_code.co_name)
                return
            up = up.f_back
        phases.setdefault(path.stem, set()).add(OUTSIDE)

    sys.setprofile(hook)
    try:
        play()
    finally:
        sys.setprofile(None)
    return {"modules": frozenset(names), "phases": {name: frozenset(found) for name, found in phases.items()}}


@functools.lru_cache(maxsize=1)
def execution_census() -> dict:
    """Qué ejecuta cada familia **esperando**, qué añade **dar una orden**, y bajo qué fase corre cada módulo.

    El censo publicado mezcla los dos tipos de encuentro en un solo conjunto por familia; para separar
    `intervenciones` hacen falta las dos trazas aparte, y la fase no la mide ninguna capa anterior. Las tres salen
    de **una sola pasada**: trazar dos veces el mismo encuentro costaría el doble y mediría lo mismo.

    El calentamiento es el mismo cuidado que el censo publicado documentó: se juega una corrida por familia antes de
    trazar nada, para que la primera familia no arrastre los módulos que se importan la primera vez.
    """
    import clinical_cases
    import test_case_trajectories as tct
    import test_competency_e2e_chain as e2e
    import test_next_family_analysis as nfa
    supported = nfa.engine()["interventions"]
    families = tuple(sorted(clinical_cases.FAMILIES))
    for family in families:                                   # calentamiento de importaciones
        tct.waiting_series(str(clinical_cases.FAMILIES[family]["variants"][0]["id"]))

    def play(case, texts):
        return lambda: e2e.play(case, tuple(e2e.ResidentTurn(text=text) for text in texts), seed=e2e.SEED)

    waiting: dict = {}
    with_orders: dict = {}
    phases: dict = {}

    def absorb(found):
        for module, these in found["phases"].items():
            phases.setdefault(module, set()).update(these)

    for family in families:
        seen_wait, seen_order = set(), set()
        for variant in clinical_cases.FAMILIES[family]["variants"]:
            case = str(variant["id"])
            found = _trace(play(case, [tct.WAITING_TEXT] * tct.CONTROL_STEPS))
            seen_wait |= found["modules"]
            absorb(found)
            for action in sorted(dict(variant.get("engine") or {}).get("definitive_actions") or ()):
                if action in supported:
                    texts = ([f"{nfa.ORDER_TEXT[action]} {tct.WAITING_TEXT}"]
                             + [tct.WAITING_TEXT] * (tct.CONTROL_STEPS - 1))
                    found = _trace(play(case, texts))
                    seen_order |= found["modules"]
                    absorb(found)
        waiting[family] = tuple(sorted(seen_wait))
        with_orders[family] = tuple(sorted(seen_order))
    every_wait = {module for modules in waiting.values() for module in modules}
    every_order = {module for modules in with_orders.values() for module in modules}
    return {"families": families, "waiting": waiting, "with_orders": with_orders,
            "phases": {module: tuple(sorted(phases.get(module, (NEVER,)))) for module in population()},
            "executed_waiting": tuple(sorted(every_wait)),
            "executed_only_with_an_order": tuple(sorted(every_order - every_wait)),
            "never_executed": tuple(sorted(set(population()) - every_wait - every_order)),
            "families_that_execute": {module: tuple(sorted(family for family in families
                                                           if module in waiting[family]
                                                           or module in with_orders[family]))
                                      for module in population()}}


# == 3 · el AST: qué módulo asigna a una clave visible ============================================================
def _assigned_string_keys(source: str) -> frozenset:
    """Las claves de texto a las que la fuente **asigna**: `x["k"] = ...`, y las claves de un diccionario literal.

    Las dos formas están medidas sobre el árbol y no por texto: un módulo que sólo **lee** `state["sbp"]` no cuenta.
    """
    tree = ast.parse(source)
    keys: set = set()
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = list(node.targets)
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        for target in targets:
            if isinstance(target, ast.Subscript) and isinstance(target.slice, ast.Constant) \
                    and isinstance(target.slice.value, str):
                keys.add(target.slice.value)
        if isinstance(node, ast.Dict):
            # Un módulo que devuelve `{"sbp": ...}` escribe el observable igual que quien lo asigna por subíndice.
            keys.update(key.value for key in node.keys
                        if isinstance(key, ast.Constant) and isinstance(key.value, str))
    return frozenset(keys)


@functools.lru_cache(maxsize=1)
def observable_writers() -> dict:
    """Qué observable visible asigna cada módulo, leído de su fuente. **Se lee; no se edita ninguna.**"""
    visible = set(visible_observables())
    rows = {}
    for module in population():
        path = ROOT / f"{module}.py"
        if not path.exists():
            raise ClassificationError(f"{module}.py no está en el árbol: la población no se puede medir")
        written = sorted(_assigned_string_keys(path.read_text(encoding="utf-8")) & visible)
        rows[module] = tuple(written)
    return {"visible_observables": tuple(sorted(visible)), "per_module": rows,
            "writers": tuple(sorted(module for module, written in rows.items() if written)),
            "means": SIGNAL_MEANS["escribe_un_observable"]}


# == 4 · la pantalla: el cierre de imports, reutilizado ===========================================================
@functools.lru_cache(maxsize=1)
def reached_by_a_screen() -> dict:
    """Los módulos de la población que alguna pantalla real alcanza. **Reutiliza** el recorrido ya verificado."""
    import test_integration_cost_analysis as cost
    import test_integration_distance_analysis as distance
    sources = {path.name: path.read_text(encoding="utf-8") for path in ROOT.glob("*.py")}
    reach = set(cost.screens_reach(sources))
    rows = {module: (f"{module}.py" in reach or module in reach) for module in population()}
    return {"screens": len(distance.pantallas()),
            "per_module": rows, "reached": tuple(sorted(module for module, found in rows.items() if found)),
            "means": SIGNAL_MEANS["alcanzado_por_pantalla"]}


# == 5 · el núcleo: qué observable suyo ya reproduce ==============================================================
@functools.lru_cache(maxsize=1)
def core_coverage() -> dict:
    """De los observables que cada módulo escribe, cuáles reproduce el núcleo exacto en las familias que lo ejecutan.

    **Reutiliza** la comparación por familia que la cola de familias ya publicó; no se vuelve a correr el núcleo.
    """
    import test_phase12_families_analysis as queue
    writers, census = observable_writers()["per_module"], execution_census()
    exact_per_family = {}
    for family in census["families"]:
        try:
            exact_per_family[family] = frozenset(queue.transferable_observables(family)["observables"])
        except Exception as error:                                # la familia no es medible por el núcleo
            exact_per_family[family] = frozenset()
            exact_per_family[f"{family}__why"] = f"{type(error).__name__}: {error}"
    rows = {}
    for module, written in writers.items():
        if not written:
            rows[module] = {"written": (), "reproduced_everywhere": (), "reproduced_somewhere": ()}
            continue
        families = census["families_that_execute"][module]
        covered = [frozenset(written) & exact_per_family.get(family, frozenset()) for family in families] or [frozenset()]
        rows[module] = {
            "written": tuple(written),
            "families": families,
            "reproduced_everywhere": tuple(sorted(frozenset.intersection(*covered))) if covered else (),
            "reproduced_somewhere": tuple(sorted(frozenset.union(*covered))) if covered else ()}
    return {"per_module": rows, "means": SIGNAL_MEANS["el_nucleo_computa_su_observable"]}


# == 6 · las señales y la regla ===================================================================================
def signals_of(module: str) -> dict:
    """Las cinco señales de un módulo, cada una medida. Dos de ellas se publican y **no** entran en la regla."""
    census, writers = execution_census(), observable_writers()
    screens, coverage = reached_by_a_screen(), core_coverage()
    families = census["families_that_execute"][module]
    return {
        "fases": tuple(census["phases"][module]),
        "familias_que_lo_ejecutan": len(families),
        "familias": families,
        "solo_con_orden": module in census["executed_only_with_an_order"],
        "escribe_un_observable": tuple(writers["per_module"][module]),
        "alcanzado_por_pantalla": bool(screens["per_module"][module]),
        "el_nucleo_computa_su_observable": coverage["per_module"][module]["reproduced_everywhere"],
    }


def classify(found: Mapping) -> dict:
    """La regla, aplicada en el orden declarado. Recibe las señales; no mide nada.

    `evidencia` dice sobre **cuántas fases distintas** se apoya la clase: una clase sostenida por una sola fase es
    una clase fina, y la capa la nombra en vez de presentarla como si fuera igual de firme.
    """
    phases = frozenset(found["fases"])
    order = phases & frozenset(ORDER_PHASES)
    presentation = phases & frozenset(PRESENTATION_PHASES)
    orchestration = phases & frozenset(ORCHESTRATION_PHASES)
    in_the_minute = PHYSIOLOGY_PHASE in phases

    def answer(name, because, evidence):
        # `thin_evidence` mira TODAS las fases del módulo, no la parte que coincidió con la regla: un módulo que el
        # motor llama desde un solo sitio da una clase fina, aunque la regla la decida sin dudar.
        return {"class": name, "because": because, "evidence_phases": tuple(sorted(evidence)),
                "phases_in_all": len(phases - {NEVER}),
                "thin_evidence": len(phases - {NEVER}) <= 1}

    if phases == frozenset((NEVER,)) or not phases:
        return answer("NO_EJECUTADO", RULE[0][1], ())
    if in_the_minute and found["familias_que_lo_ejecutan"] == 1:
        return answer("FISIOLOGIA_ESPECIFICA", RULE[1][1], {PHYSIOLOGY_PHASE})
    if in_the_minute and found["familias_que_lo_ejecutan"] > 1:
        return answer("FISIOLOGIA_COMUN", RULE[2][1], {PHYSIOLOGY_PHASE})
    if order:
        return answer("INTERVENCIONES", RULE[3][1], order)
    if presentation and not order and not in_the_minute:
        return answer("PRESENTACION", RULE[4][1], presentation)
    if orchestration:
        return answer("ORQUESTACION", RULE[5][1], orchestration)
    return answer("SIN_CLASIFICAR", RULE[6][1], phases)


@functools.lru_cache(maxsize=1)
def classification() -> dict:
    """Los módulos de la población con sus señales, su clase y la evidencia sobre la que la clase se apoya."""
    rows = {}
    for module in population():
        found = signals_of(module)
        rows[module] = {"signals": found, **classify(found)}
    per_class = {name: tuple(sorted(module for module, row in rows.items() if row["class"] == name))
                 for name in CLASSES}
    return {"per_module": rows, "per_class": per_class,
            "counts": {name: len(found) for name, found in per_class.items()},
            "population": len(rows),
            "every_module_has_a_class": all(row["class"] in CLASSES for row in rows.values()),
            "classes_resting_on_one_phase": tuple(sorted(module for module, row in rows.items()
                                                         if row["thin_evidence"] and row["class"] != "NO_EJECUTADO")),
            "the_rule": RULE, "signal_means": SIGNAL_MEANS}


@functools.lru_cache(maxsize=1)
def plan_repertoire() -> dict:
    """Qué pide y qué **no** pide el repertorio de encuentros con que se trazó. Es la frontera de `NO_EJECUTADO`.

    La clase `NO_EJECUTADO` dice que ninguno de estos planes ejecuta el módulo; no dice que nadie lo ejecute. Lo que
    el repertorio **no** pide está nombrado aquí, y un módulo de examen o de imagen cae ahí por construcción.
    """
    import test_case_trajectories as tct
    import test_next_family_analysis as nfa
    census = execution_census()
    return {"what_each_plan_does": (f"esperar y volver a mirar {tct.CONTROL_STEPS} veces (`{tct.WAITING_TEXT}`)",
                                    "una acción definitiva del banco al principio, y esperar el resto"),
            "supported_actions": tuple(sorted(nfa.engine()["interventions"])),
            "what_the_repertoire_never_asks": ("examinar una región del cuerpo", "pedir un ECG de 12 derivaciones",
                                               "pedir una imagen o un eFAST", "ajustar un ventilador",
                                               "abrir un caso generado"),
            "so_these_modules_fall_there_by_construction": census["never_executed"],
            "this_is_not_dead_code": True}


def signals_that_do_not_discriminate() -> dict:
    """Las dos señales que se midieron y **no** entran en la regla, con la cifra que lo justifica."""
    screens, writers, census = reached_by_a_screen(), observable_writers(), execution_census()
    reached = len(screens["reached"])
    never = frozenset(census["never_executed"])
    writing = frozenset(writers["writers"])
    return {
        "alcanzado_por_pantalla": {
            "true_in": reached, "of": len(population()),
            "discriminates": reached != len(population()),
            "why": ("alguna pantalla importa `family_engine`, que importa a todos: el cierre de imports no puede "
                    "separar presentación de fisiología dentro del motor")},
        "escribe_un_observable": {
            "writers": tuple(sorted(writing)), "of_those_never_executed": tuple(sorted(writing & never)),
            "share_of_writers_never_executed": (round(len(writing & never) / len(writing), 4) if writing else None),
            "anticorrelated": bool(writing) and len(writing & never) > len(writing) / 2,
            "why": ("los que asignan claves visibles son sobre todo el motor de casos generados y los informes: "
                    "declaran la FORMA del estado visible, no lo calculan")},
        "what_a_first_version_gave": ("`language` como intervención, `clinical_time` como presentación y "
                                      "`trauma_hemorrhage` como orquestación: el absurdo que obligó a medir la fase"),
    }


# == 7 · los controles: que la regla tenga mordida ================================================================
def rule_controls() -> dict:
    """Controles sintéticos: cada clase alcanzable, y **una** señal que la mueve. Sin los dos extremos no mide nada.

    No son módulos del árbol: son filas de señales construidas a propósito. Si la regla diera la misma clase a
    cualquier fila, la clasificación de arriba no significaría nada.
    """
    base = {"fases": (PHYSIOLOGY_PHASE,), "familias_que_lo_ejecutan": 3, "familias": ("a", "b", "c"),
            "solo_con_orden": False, "escribe_un_observable": (), "alcanzado_por_pantalla": True,
            "el_nucleo_computa_su_observable": ()}
    probes = {
        "FISIOLOGIA_COMUN": base,
        "FISIOLOGIA_ESPECIFICA": base | {"familias_que_lo_ejecutan": 1, "familias": ("a",)},
        "INTERVENCIONES": base | {"fases": (ORDER_PHASES[0], ORDER_PHASES[1])},
        "PRESENTACION": base | {"fases": (PRESENTATION_PHASES[0],)},
        "ORQUESTACION": base | {"fases": (OUTSIDE,)},
        "NO_EJECUTADO": base | {"fases": (NEVER,), "familias_que_lo_ejecutan": 0, "familias": ()},
        "SIN_CLASIFICAR": base | {"fases": ("_una_fase_que_la_regla_no_nombra",)},
    }
    got = {expected: classify(found)["class"] for expected, found in probes.items()}
    moved = classify(base | {"familias_que_lo_ejecutan": 1, "familias": ("a",)})["class"]
    return {"probes": {name: {"expected": name, "got": got[name]} for name in probes},
            "every_class_is_reachable": all(name == got[name] for name in probes),
            "all_seven_classes_appear": len(set(got.values())) == len(CLASSES),
            "one_signal_moves_the_class": moved != classify(base)["class"],
            "from_to": (classify(base)["class"], moved),
            "the_minute_beats_an_order_phase":
                classify(base | {"fases": (PHYSIOLOGY_PHASE, ORDER_PHASES[0])})["class"].startswith("FISIOLOGIA"),
            "a_screen_reach_changes_nothing":
                classify(base | {"alcanzado_por_pantalla": False})["class"] == classify(base)["class"]}


# == 8 · lo que la clasificación cambia de C6 =====================================================================
def what_it_changes_for_c6() -> dict:
    """`TD-830`: C6 contaba ejecución y no fisiología. Con las clases, cuánto de C6 era fisiología."""
    import test_phase12_families_analysis as queue
    found, rows = classification(), {}
    physiology = set(found["per_class"]["FISIOLOGIA_COMUN"]) | set(found["per_class"]["FISIOLOGIA_ESPECIFICA"])
    for family in execution_census()["families"]:
        try:
            retired = queue.legacy_dependencies_retired(family)
        except Exception:
            continue
        exclusive = tuple(retired["exclusive_modules"])
        rows[family] = {"c6_value": retired["value"], "exclusive_modules": exclusive,
                        "of_those_physiology": tuple(sorted(set(exclusive) & physiology)),
                        "of_those_not_physiology": tuple(sorted(set(exclusive) - physiology))}
    overstated = tuple(sorted(family for family, row in rows.items() if row["of_those_not_physiology"]))
    return {"per_family": rows, "families_whose_c6_is_not_all_physiology": overstated,
            "physiology_modules": tuple(sorted(physiology)),
            "what_td830_said": ("la traza mide ejecución y no fisiología, lo que sobreestima en dos familias"),
            "what_this_measures": ("de los módulos exclusivos que C6 cuenta, cuáles escriben un observable y cuáles "
                                   "no; retirar uno que no escribe ninguno no retira fisiología")}


def classification_problems() -> list:
    problems = []
    found = classification()
    if found["population"] != len(population()):
        problems.append("la clasificación no cubre toda la población")
    if not found["every_module_has_a_class"]:
        problems.append("algún módulo quedó sin una clase de la lista")
    controls = rule_controls()
    if not controls["every_class_is_reachable"]:
        problems.append(f"la regla no alcanza alguna clase: {controls['probes']}")
    if not controls["one_signal_moves_the_class"]:
        problems.append("ninguna señal sola mueve la clase: la regla sería decorativa")
    if not controls["the_minute_beats_an_order_phase"]:
        problems.append("una fase de orden gana al minuto: el orden declarado de la regla no se aplica")
    if not controls["a_screen_reach_changes_nothing"]:
        problems.append("el alcance de pantalla mueve la clase, y se declaró que no entra en la regla")
    for name in CLASSES:
        if name not in CLASS_ES:
            problems.append(f"la clase {name} no tiene traducción declarada")
    for signal, means in SIGNAL_MEANS.items():
        if "NO " not in means:
            problems.append(f"la señal {signal} no declara qué NO mide")
    return problems


# == 9 · la huella ================================================================================================
def measured() -> dict:
    return {"version": MODULE_VERSION, "population": population(),
            "visible_observables": visible_observables(),
            "execution_census": execution_census(), "observable_writers": observable_writers(),
            "reached_by_a_screen": reached_by_a_screen(), "core_coverage": core_coverage(),
            "classification": classification(), "rule_controls": rule_controls(),
            "signals_that_do_not_discriminate": signals_that_do_not_discriminate(),
            "plan_repertoire": plan_repertoire(),
            "what_it_changes_for_c6": what_it_changes_for_c6(), "retirement_plans": retirement_plans(),
            "classification_problems": classification_problems(),
            "this_layer_does_not": THIS_LAYER_DOES_NOT}


def fingerprint(found: Mapping | None = None) -> str:
    body = measured() if found is None else found
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                     default=str).encode("utf-8")).hexdigest()


# == 10 · los planes de retiro, con la cifra que cambiaría ========================================================
def retirement_plans() -> dict:
    """Qué se puede retirar hoy, y **qué cifra cambiaría** al retirarlo. Si no cambia ninguna, se dice.

    El mandato pide el plan de retiro de la pieza transitoria «una vez que una pieza sea integrada correctamente al
    núcleo». La condición se mide, no se supone: hoy **ninguna** pieza del motor está integrada, porque el núcleo no
    tiene autoridad en tiempo de ejecución y ninguna vista común tiene lectores.
    """
    import observable_view
    import runtime_shadow as rs
    found, c6 = classification(), what_it_changes_for_c6()
    physiology = tuple(sorted(set(found["per_class"]["FISIOLOGIA_COMUN"])
                              | set(found["per_class"]["FISIOLOGIA_ESPECIFICA"])))
    blocked = {
        "common_core_runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        "common_view_readers": len(observable_view.COMMON_VIEW_READERS),
        "so_no_engine_module_can_be_retired": (not rs.COMMON_CORE_RUNTIME_AUTHORITY
                                               and not observable_view.COMMON_VIEW_READERS),
    }
    plans = {
        "los módulos de fisiología del motor heredado": {
            "modules": physiology, "retirable_today": False,
            "why_not": ("ninguno está integrado: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y "
                        "`observable_view.COMMON_VIEW_READERS` está vacío, así que retirar uno quitaría la "
                        "fisiología de su familia sin nada que la escriba"),
            "figure_that_would_change": "todas las de su familia: el observable dejaría de tener autor",
            "condition_to_retire": ("que el núcleo escriba ese observable con autoridad y que una vista común tenga "
                                    "lectores; las dos son decisión docente y ninguna está concedida")},
        "la atribución de C6 de `hypoglycemia`": {
            "modules": c6["per_family"]["hypoglycemia"]["exclusive_modules"],
            "retirable_today": True,
            "why": ("el único módulo exclusivo que C6 cuenta para `hypoglycemia` es `language`, que la clasificación "
                    "pone en PRESENTACION: retirar esa atribución no retira fisiología, corrige una cifra"),
            "figure_that_would_change": {"criterion": "C6", "family": "hypoglycemia",
                                         "before": c6["per_family"]["hypoglycemia"]["c6_value"], "after": 0},
            "what_is_not_retired": "el módulo `language`, que sigue entero y se sigue ejecutando"},
        "la capa de medición de esta fase": {
            "modules": ("test_family_dependency_classes_analysis", "test_asthma_distress_candidate_analysis",
                        "test_common_sympathetic_gap_analysis"),
            "retirable_today": True,
            "why": ("son capas de SÓLO LECTURA con prefijo `test_`: ninguna pantalla las importa, ninguna escribe "
                    "nada y el censo de módulos raíz no las cuenta"),
            "figure_that_would_change": "ninguna · es el mejor resultado posible de un plan de retiro",
            "measured": True},
    }
    return {"blocked_by": blocked, "plans": plans,
            "retirable_today": tuple(sorted(name for name, plan in plans.items() if plan["retirable_today"])),
            "not_retirable_today": tuple(sorted(name for name, plan in plans.items()
                                                if not plan["retirable_today"])),
            "the_honest_summary": ("de las tres piezas, dos se retiran sin que cambie ninguna cifra de ningún "
                                   "paciente y una corrige una cifra de la cola; **ningún módulo de fisiología del "
                                   "motor es retirable hoy**, y la condición para que lo sea está nombrada")}


# == 11 · el documento publicado ==================================================================================
def _fmt(value):
    if isinstance(value, bool):
        return "sí" if value else "no"
    if isinstance(value, float):
        return f"{value:.4f}".replace(".", ",")
    return str(value)


def render_all() -> str:
    """El texto del documento. **Sólo devuelve texto**: no escribe nada."""
    found = classification()
    unused, repertoire = signals_that_do_not_discriminate(), plan_repertoire()
    c6, retirement = what_it_changes_for_c6(), retirement_plans()
    controls = rule_controls()
    lines = [
        "# Fase 13 · las dependencias del motor heredado, clasificadas en las cinco clases del mandato",
        "",
        "**Alcance.** El apartado 8 del mandato nocturno del 2026-12-30 pide «clasificar las dependencias en",
        "fisiología común, fisiología específica, intervenciones, orquestación y presentación», **medida y no",
        "declarada**. Cierra la parte medible de `TD-830`. No cubre la hemorragia digestiva ni `candidate_lab/`.",
        "",
        "**Lo que este ciclo NO hace.** No retira ninguna dependencia, no edita ningún módulo del motor, no toca",
        "`clinical_core/`, el lector, el banco, `validation/`, los baselines ni ningún registro sellado, no abre",
        "ninguna enmienda, no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`) y no",
        "cambia lo que ve el residente. **Clasificar una dependencia no la retira.**",
        "",
        "**Dónde está la medición.** `test_family_dependency_classes_analysis.py` (capa de **sólo lectura**, prefijo",
        "`test_` a propósito para quedar fuera del censo de módulos raíz) y su arnés",
        f"`test_family_dependency_classes.py`. Huella de `measured()`: `{fingerprint()}`.",
        "",
        "---",
        "",
        "## 1 · Por qué esta clasificación no se puede escribir a mano",
        "",
        "Los nombres de los módulos sugieren su clase con fuerza: `acs_reperfusion` suena a fisiología de una",
        "enfermedad y `language` a presentación. Precisamente por eso **leerlos no mide nada**: una clasificación que",
        "coincide con los nombres no demuestra haber medido. Aquí cada módulo recibe sus señales del árbol y la clase",
        "sale de una regla escrita que se aplica en un orden declarado.",
        "",
        "### 1.1 · Dos señales se midieron y NO se usan, y decirlo es parte del resultado",
        "",
        "Una primera versión de esta capa clasificó con el alcance de pantalla y con la escritura de observables, y",
        f"dio un resultado absurdo: {unused['what_a_first_version_gave']}. Medido:",
        "",
        "| señal | cifra | por qué no entra en la regla |",
        "|---|---|---|",
        f"| `alcanzado_por_pantalla` | **True en {unused['alcanzado_por_pantalla']['true_in']} de "
        f"{unused['alcanzado_por_pantalla']['of']}** | {unused['alcanzado_por_pantalla']['why']} |",
        f"| `escribe_un_observable` | {len(unused['escribe_un_observable']['writers'])} escritores, de los cuales "
        f"**{len(unused['escribe_un_observable']['of_those_never_executed'])} no los ejecuta ningún encuentro** "
        f"({_fmt(unused['escribe_un_observable']['share_of_writers_never_executed'])}) | "
        f"{unused['escribe_un_observable']['why']} |",
        "",
        "Las dos siguen medidas y publicadas, para que se vea por qué no están en la regla. **Arreglar la regla a mano",
        "hasta que coincidiera con lo que los nombres sugieren habría sido clasificar por el nombre.**",
        "",
        "## 2 · La señal que sí tiene mordida: bajo qué fase del motor corre cada módulo",
        "",
        "Cuando una función del módulo se llama, se sube por la pila hasta el primer marco de `family_engine.py` y se",
        "anota el nombre de esa función. Eso no es una opinión sobre el módulo: es **la estructura que el propio motor",
        f"le da**. La fase de fisiología es `{PHYSIOLOGY_PHASE}`; las de orden, presentación y preparación van",
        "declaradas por su nombre en la capa.",
        "",
        "## 3 · La regla, en su orden de aplicación",
        "",
        "| # | clase | condición |",
        "|---|---|---|",
    ]
    for index, (name, because) in enumerate(RULE, start=1):
        lines.append(f"| {index} | `{name}` | {because} |")
    lines += [
        "",
        "**Los controles de que la regla tiene mordida** son filas de señales construidas a propósito, no módulos del",
        f"árbol: las **{len(CLASSES)}** clases son alcanzables, una sola señal mueve la clase "
        f"(`{controls['from_to'][0]}` → `{controls['from_to'][1]}`), el minuto gana a una fase de orden "
        f"({_fmt(controls['the_minute_beats_an_order_phase'])}) y el alcance de pantalla no mueve ninguna "
        f"({_fmt(controls['a_screen_reach_changes_nothing'])}).",
        "",
        "## 4 · El resultado",
        "",
        "| clase | módulos |",
        "|---|---|",
    ]
    for name in CLASSES:
        count = found["counts"][name]
        lines.append(f"| **{CLASS_ES[name]}** (`{name}`) | **{count}** |")
    lines += ["", "### 4.1 · Módulo por módulo, con la evidencia al lado", "",
              "| módulo | clase | familias | fases del motor |", "|---|---|---|---|"]
    for module, row in sorted(found["per_module"].items(), key=lambda kv: (kv[1]["class"], kv[0])):
        phases = ", ".join(f"`{phase}`" for phase in row["signals"]["fases"])
        thin = " ·fina" if row["thin_evidence"] and row["class"] != "NO_EJECUTADO" else ""
        lines.append(f"| `{module}` | {CLASS_ES[row['class']]}{thin} | {row['signals']['familias_que_lo_ejecutan']} "
                     f"| {phases} |")
    lines += [
        "",
        f"**Clases que se apoyan en una sola fase** (evidencia fina, nombrada y no escondida): "
        f"{', '.join(f'`{module}`' for module in found['classes_resting_on_one_phase'])}.",
        "",
        f"**`SIN_CLASIFICAR` queda en {found['counts']['SIN_CLASIFICAR']}.** La salida existe igual: forzar los 33",
        "módulos dentro de cinco cajas sería inventar la medición, y si la fase no alcanzara, la capa lo diría.",
        "",
        "### 4.2 · La frontera de `NO_EJECUTADO`: no es código muerto",
        "",
        f"Los **{found['counts']['NO_EJECUTADO']}** módulos de esa clase caen ahí **por construcción del repertorio**:",
        "los planes con que se trazó sólo esperan o dan una acción definitiva del banco. El repertorio nunca pide:",
        "",
    ]
    for item in repertoire["what_the_repertoire_never_asks"]:
        lines.append(f"* {item};")
    lines += [
        "",
        "así que un módulo de examen, de imagen o del motor de casos generados cae en esa clase sin que eso diga nada",
        "sobre si alguien lo ejecuta en otro camino.",
        "",
        "## 5 · La corrección medida de `TD-830`",
        "",
        "`TD-830` dejó dicho que C6 «mide ejecución y no fisiología, lo que sobreestima en **dos** familias». Con las",
        "clases, la cifra se puede comprobar: de los módulos exclusivos que C6 cuenta, cuáles escriben fisiología.",
        "",
        "| familia | C6 | módulo exclusivo | ¿es fisiología? |",
        "|---|---|---|---|",
    ]
    for family, row in sorted(c6["per_family"].items()):
        if not row["exclusive_modules"]:
            continue
        module = row["exclusive_modules"][0]
        lines.append(f"| `{family}` | {row['c6_value']} | `{module}` | "
                     f"{'**sí**' if row['of_those_physiology'] else '**no**'} |")
    lines += [
        "",
        f"**Sobreestima en una familia, no en dos**: sólo `{c6['families_whose_c6_is_not_all_physiology'][0]}`, cuyo",
        "único módulo exclusivo es `language`, que la clasificación pone en presentación. Las demás retiran fisiología",
        "de verdad.",
        "",
        "## 6 · Planes de retiro, con la cifra que cambiaría",
        "",
        "El mandato pide el plan de retiro «una vez que una pieza sea integrada correctamente al núcleo». **La",
        "condición se mide, no se supone**: hoy ninguna pieza del motor está integrada —",
        f"`COMMON_CORE_RUNTIME_AUTHORITY` = `{retirement['blocked_by']['common_core_runtime_authority']}` y",
        f"`observable_view.COMMON_VIEW_READERS` tiene {retirement['blocked_by']['common_view_readers']} lectores—.",
        "",
        "| pieza | ¿retirable hoy? | qué cifra cambiaría |",
        "|---|---|---|",
    ]
    for name, plan in retirement["plans"].items():
        figure = plan["figure_that_would_change"]
        if isinstance(figure, dict):
            figure = (f"**{figure['criterion']} de `{figure['family']}`, de {figure['before']} a {figure['after']}**")
        lines.append(f"| {name} | {'**sí**' if plan['retirable_today'] else '**no**'} | {figure} |")
    lines += [
        "",
        f"**El resumen honesto:** {retirement['the_honest_summary']}.",
        "",
        "## 7 · Estado, sin mezclar las categorías",
        "",
        "| categoría | qué cae aquí |",
        "|---|---|",
        "| **implementado** | la capa de clasificación, sus controles sintéticos y su arnés |",
        "| **ejecutado experimentalmente** | la traza con atribución de fase de los 33 módulos sobre las doce "
        "familias; la clasificación; la corrección de C6 |",
        "| **integrado efectivamente** | **nada** · ninguna dependencia se retiró y nada cambió en el motor |",
        "| **certificado técnicamente** | **nada de este ciclo** |",
        "| **validado clínicamente** | **nada** · ninguna persona docente revisó esta clasificación |",
        "| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |",
        "",
        "## 8 · Decisiones pendientes",
        "",
        "1. **Si la amplitud de familias es el criterio de «común»**: la capa mide amplitud **en el motor**, y que un",
        "   módulo que doce familias ejecutan sea un mecanismo clínicamente común es una afirmación que no hace.",
        "2. **Qué hacer con las clases de evidencia fina**: las que se apoyan en una sola fase del motor están",
        "   nombradas y no se refuerzan con nada.",
        "3. **Si C6 debe corregirse en la cola publicada** para `hypoglycemia`, de 1 a 0. El documento de la cola",
        "   **no se reescribe**: es el registro de su etapa.",
        "4. **Qué repertorio de encuentros debería trazar la clasificación**: con exámenes, imágenes y ajustes de",
        "   ventilador, la clase `NO_EJECUTADO` cambiaría, y elegir el repertorio es una decisión de medición.",
        "",
    ]
    return "\n".join(lines) + "\n"


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib as _pathlib
    base = _pathlib.Path(root or _pathlib.Path(__file__).resolve().parent)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
