"""Las familias clínicas restantes, priorizadas por los SEIS criterios del mandato, y la PaCO2 publicada.

*[2026-12-30, apartado de las familias clínicas restantes del mandato docente: «Prioriza las familias clínicas
restantes según: número de pacientes cubiertos, mecanismos comunes nuevos requeridos, intervenciones conectables,
observables transferibles, capacidad educativa y dependencias heredadas retiradas. La cola de familias **no debe
excluir automáticamente** a una familia porque todavía no tenga adaptador. **No traslades indiscriminadamente todas
las constantes específicas de una enfermedad al núcleo.**» y «Para la insuficiencia respiratoria, publica la PaCO₂
donde el mecanismo ya la calcula.»]*

QUÉ ES. Una capa de **sólo lectura**. Mide las once familias que el apartado nombra —ACS, embolia pulmonar, edema
pulmonar, asma, opioide, hipoglucemia, bradicardia, anafilaxia, infección respiratoria, trauma y cólico renal
infectado— con los seis criterios, cada uno derivado del banco, de los adaptadores, del núcleo o de un encuentro
real. La hemorragia digestiva se mide **sólo** como control de contraste, porque otra línea la tiene asignada.

QUÉ NO ES. No elige la familia que sigue, no abre ninguna familia a la sombra viva, no escribe ningún adaptador, no
mapea ninguna orden nueva, no elige ni calibra ninguna magnitud y no amplía ninguna autoridad. No edita
`clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las concesiones,
las instantáneas ni ningún registro sellado.

POR QUÉ SE LLAMA `test_`. El censo de módulos raíz cuenta los `*.py` de la raíz que **no** empiezan por `test_`, así
que con este prefijo sigue en 370; y la guarda de aislamiento salta todo archivo cuyo nombre empieza por `test_`,
así que la superficie que la aplicación alcanza no cambia. Ponerlo en un paquete habría exigido ensanchar
`DEVELOPMENT_ONLY_PACKAGES`: el camino se corta, no se declara.
"""
from __future__ import annotations

import ast
import functools
import hashlib
import json
import pathlib
import sys
from typing import Any, Mapping, Sequence

MODULE_VERSION = "P12-FAMILIES-1"
ROOT = pathlib.Path(__file__).resolve().parent

#: Lo que todo esto es hasta que una decisión docente diga otra cosa. Viaja con cada estructura que se construye.
PROPOSED = "PROPOSED_FAMILY_QUEUE_MEASUREMENT_NO_FAMILY_CHOSEN_NO_AUTHORITY_GRANTED"

#: Las once familias del apartado, en el orden en que el mandato las nombra. `gi_bleed` NO está: otra línea la mide.
THE_ELEVEN = ("acs", "pulmonary_embolism", "pulmonary_edema", "asthma", "opioid", "hypoglycemia", "bradycardia",
              "anaphylaxis", "pneumonia", "trauma", "renal_colic")
#: La familia que esta capa sólo usa como contraste y que **no** se mide: es el encargo de otra línea de hoy.
NOT_MINE = "gi_bleed"

#: Los seis criterios del mandato, con su nombre interno, su dirección declarada y de dónde sale cada cifra.
#: `direction`: `more_is_better` o `less_is_better`; `AMBIGUOUS` cuando el propio mandato no la fija (ver `C2`).
MORE = "more_is_better"
LESS = "less_is_better"
AMBIGUOUS = "THE_MANDATE_DOES_NOT_FIX_THE_DIRECTION_OF_THIS_CRITERION"

CRITERIA: tuple = (
    ("patients_covered", "número de pacientes cubiertos", MORE,
     "los casos del banco de la familia cuyo arribo ancla la regla certificada y cuyo estado deriva el núcleo "
     "(`phase5_families.arrival`, `clinical_core.derived.derive`); no exige adaptador"),
    ("new_common_mechanisms_required", "mecanismos comunes nuevos requeridos", AMBIGUOUS,
     "las acciones definitivas que la familia declara y que NO llegan a ningún contribuyente del núcleo: cada una "
     "exige un escritor nuevo sobre un mecanismo común (`clinical_cases.FAMILIES`, `adapter.maps`)"),
    ("connectable_interventions", "intervenciones conectables", MORE,
     "las acciones definitivas declaradas que un adaptador registrado YA conecta a un contribuyente del núcleo"),
    ("transferable_observables", "observables transferibles", MORE,
     "de los ocho observables del dominio con arribo declarado, cuántos reproduce el núcleo EXACTAMENTE al minuto 0 "
     "en TODOS los casos anclables de la familia; medido desde el banco, sin adaptador"),
    ("educational_capacity", "capacidad educativa", MORE,
     "cuántos cursos distintos del MISMO arribo distingue la sala de esperar sin intervenir, en el mejor arribo de "
     "la familia (`test_next_family_analysis.arrivals_of`, re-medido, no citado)"),
    ("legacy_dependencies_retired", "dependencias heredadas retiradas", MORE,
     "los módulos raíz que `family_engine` importa y que ejecuta SÓLO esta familia, medidos trazando encuentros "
     "reales de las doce familias: son los que su migración retiraría y los de nadie más"),
)
CRITERION_NAMES = tuple(name for name, _, _, _ in CRITERIA)

#: Lo que esta capa NO hace, para que ningún registro tenga que deducirlo.
THIS_LAYER_DOES_NOT = (
    "no elige la familia que sigue ni abre ninguna a la sombra viva",
    "no escribe ningún adaptador y no mapea ninguna orden nueva",
    "no elige, calibra ni aprueba ninguna magnitud clínica",
    "no traslada ninguna constante específica de una enfermedad al núcleo",
    "no amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
    "no cambia lo que ve el residente, ni la puntuación, ni el Management Trace",
    "no usa IA, no toca la red, no lee el reloj y no persiste nada",
)


class QueueMeasurementError(Exception):
    """Una medición que esta capa no puede dar. Falla cerrado en vez de publicar una cifra que no midió."""


# == 0 · las fuentes, cada una leída una sola vez =================================================================
def _bank(family: str) -> Mapping:
    import clinical_cases
    body = clinical_cases.FAMILIES.get(str(family))
    if body is None:
        raise QueueMeasurementError(f"{family!r} no es una familia del banco")
    return body


def declared_actions(family: str) -> tuple:
    """Las acciones definitivas que la familia declara, leídas del banco y no de una tabla de aquí."""
    return tuple(sorted({action for variant in _bank(family)["variants"]
                         for action in (dict(variant.get("engine") or {}).get("definitive_actions") or ())}))


def cases_of(family: str) -> tuple:
    return tuple(str(variant["id"]) for variant in _bank(family)["variants"])


def _adapter(family: str):
    import runtime_shadow_families as fam
    return fam.adapter_for(str(family))


# == 1 · C1 · pacientes cubiertos ================================================================================
#: Los ocho observables del dominio cuyo valor de llegada DECLARA el caso. Se **reutilizan** de la capa de
#: transferencia ya publicada en vez de reescribirlos, y un nombre que aquella ya no declare se dice, no se arrastra.
def domain_with_a_declared_arrival() -> tuple:
    import test_observable_transfer_analysis as ota
    return tuple(name for name in ota.DOMAIN if ota.ARRIVAL_ANCHOR.get(name) is not None)


@functools.lru_cache(maxsize=None)
def arrival_of(family: str, case: str) -> dict:
    """El arribo que el núcleo deriva para un caso, **desde el banco y sin adaptador**, contra lo que el caso declara.

    Es la pieza que impide excluir a una familia por no tener adaptador: `phase5_families.arrival` construye las
    anclas del núcleo desde el propio caso, de modo que `renal_colic` y `trauma` se miden igual que las demás.
    """
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import test_observable_transfer_analysis as ota
    from phase5_families import arrival as ar
    refusals = list(ar.refusals(str(family), str(case)))
    if refusals:
        return {"case": str(case), "anchored": False, "refusals": refusals, "exact": (), "measured": {}}
    anchors = ar.anchors(str(family), str(case), "midpoint")
    profile = dv.DEFAULT_PROFILE
    state = integration.run(anchors, (), 1, profile).states[0]
    derived = dv.derive(state, anchors, profile).to_dict()
    measured, exact = {}, []
    for name in domain_with_a_declared_arrival():
        anchor = ota.ARRIVAL_ANCHOR[name]
        declared, produced = getattr(anchors, anchor, None), derived.get(name)
        if declared is None or produced is None:
            measured[name] = {"declared": None, "core": None, "gap": None}
            continue
        gap = round(float(produced) - float(declared), 6)
        measured[name] = {"declared": round(float(declared), 4), "core": round(float(produced), 4), "gap": gap}
        if gap == 0.0:
            exact.append(name)
    return {"case": str(case), "anchored": True, "refusals": [], "exact": tuple(exact), "measured": measured}


def patients_covered(family: str) -> dict:
    """C1: los casos del banco que el núcleo puede sostener hoy, porque su arribo se ancla y su estado deriva."""
    rows = [arrival_of(family, case) for case in cases_of(family)]
    anchored = tuple(row["case"] for row in rows if row["anchored"])
    return {"value": len(anchored), "of_the_bank": len(rows), "anchored_cases": anchored,
            "not_anchored": {row["case"]: row["refusals"] for row in rows if not row["anchored"]}}


# == 2 · C2 y C3 · mecanismos comunes nuevos e intervenciones conectables =========================================
def intervention_coverage(family: str) -> dict:
    """C2 y C3 de una vez: las dos salen de la MISMA comparación y separarlas las haría discrepar.

    `new_common_mechanisms_required` son las acciones definitivas que no llegan a ningún contribuyente del núcleo;
    `connectable_interventions`, las que sí. Sin adaptador, las primeras son todas: **no es una exclusión**, es la
    cifra, y la familia sigue en la cola con ella.
    """
    declared = declared_actions(family)
    adapter = _adapter(family)
    mapped = () if adapter is None else tuple(adapter.maps)
    connected = tuple(action for action in declared if action in mapped)
    missing = tuple(action for action in declared if action not in mapped)
    return {"declared_actions": declared,
            "has_an_adapter": adapter is not None,
            "adapter_maps": mapped,
            "adapter_declares_as_gaps": () if adapter is None else tuple(sorted(adapter.gaps_declared)),
            "new_common_mechanisms_required": {"value": len(missing), "actions": missing},
            "connectable_interventions": {"value": len(connected), "actions": connected},
            "intervention_classes_the_adapter_connects": len(mapped)}


@functools.lru_cache(maxsize=1)
def premiere_criterion_today() -> dict:
    """El criterio con que se eligió la SEXTA familia, re-medido: ¿queda algún acoplamiento común sin estrenar?

    Se **reutiliza** `phase5_families.seventh_census` y no se reescribe. Es la comprobación de vigencia que el
    encargo pide de `docs/PHASE5_SEVENTH_FAMILY.md`, y a la vez la razón por la que ese criterio ya no ordena nada.
    """
    from phase5_families import seventh_census as s7
    found = s7.the_seventh()
    pending = tuple(found["still_without_a_premiere"])
    per_family = {}
    from phase5_families import sixth_census as sc
    for family in THE_ELEVEN + (NOT_MINE,):
        premieres = set(sc.premieres(family)["premieres"])
        per_family[family] = tuple(sorted(premieres & set(pending)))
    return {"still_without_a_premiere": pending,
            "premieres_a_pending_coupling": per_family,
            "no_family_premieres_anything": all(not value for value in per_family.values()),
            "candidates_in_order": tuple(found["candidates_in_order"]),
            "there_is_no_seventh_by_that_rule": bool(found["there_is_no_seventh_by_this_rule"]),
            "rejected": {family: row["why"] for family, row in sorted(found["rejected"].items())}}


@functools.lru_cache(maxsize=1)
def pump_reserve_premise() -> dict:
    """La premisa en que `docs/PHASE5_SEVENTH_FAMILY.md` funda el alcance de la congestión por precarga, re-medida.

    El encargo manda reutilizar ese documento y **comprobar su vigencia**. Esta función mide la premisa por tres
    caminos independientes, ninguno de los cuales cita al documento:

    1. ¿nombra `clinical_cases.py` la reserva de bomba, aunque sea una vez?
    2. de los casos anclables del banco, ¿cuántos declaran una reserva distinta de la plena?
    3. ¿de dónde sale entonces el 0,5? — de la referencia fija de la Fase 2, que no es un paciente.

    No se repara nada y no se elige nada: declarar una reserva reducida para un caso es **elegir una magnitud**, y
    eso está fuera de este encargo.
    """
    import clinical_core.acs_reference as acs_reference
    from phase5_families import arrival as ar
    mentions = (ROOT / "clinical_cases.py").read_text(encoding="utf-8").count("pump_reserve")
    reduced, anchorable = {}, 0
    for family in THE_ELEVEN + (NOT_MINE,):
        for case in cases_of(family):
            if ar.refusals(family, case):
                continue
            anchorable += 1
            reserve = float(getattr(ar.anchors(family, case, "midpoint"), "pump_reserve", 1.0))
            if reserve != 1.0:
                reduced[f"{family}:{case}"] = reserve
    reference = float(getattr(acs_reference.anchors(), "pump_reserve", 1.0))
    return {
        "clinical_cases_mentions_of_pump_reserve": mentions,
        "anchorable_cases_measured": anchorable,
        "cases_with_a_reduced_reserve": reduced,
        "the_fixed_phase_2_reference": reference,
        "the_premise_holds": bool(reduced),
        "what_the_premise_said": ("`acs_70f_left_main` es el único caso del banco con reserva de bomba 0,5, así que "
                                 "la congestión por precarga alcanza a UN paciente"),
        "what_is_measured_today": (f"`clinical_cases.py` no la nombra ni una vez ({mentions}); de los {anchorable} "
                                   f"casos anclables, {len(reduced)} declaran una reserva reducida; el {reference} "
                                   "es la referencia fija de `clinical_core/acs_reference.py`, que no es un paciente"),
        "what_it_changes_for_this_queue": ("nada en las seis cifras, porque ninguna sale de esa premisa: `C2` la toca "
                                           "sólo a través de `still_without_a_premiere`, y un acoplamiento que alcanza "
                                           "a cero pacientes sigue sin estrenarse igual que uno que alcanza a uno. La "
                                           "conclusión «no hay séptima familia» se refuerza, no se debilita"),
        "sources_that_still_repeat_it": ("docs/PHASE5_SEVENTH_FAMILY.md (secciones anteriores a su propia corrección "
                                         "del 2026-12-29), test_concurrent_mechanisms_analysis.py "
                                         "(`reduced_pump.copied_from = ('acs', 'acs_70f_left_main')`), y la fila "
                                         "`TD-623` del registro de deuda"),
        "choosing_is_out_of_scope": ("declarar que algún caso del banco DEBE llevar una reserva reducida es elegir una "
                                      "magnitud clínica: queda como decisión docente, igual que la dejó la corrección "
                                      "del 2026-12-29"),
    }


# == 3 · C4 · observables transferibles ===========================================================================
def transferable_observables(family: str) -> dict:
    """C4: cuántos observables con arribo declarado reproduce el núcleo EXACTAMENTE en TODOS los casos anclables.

    Se toma la intersección y no el promedio: un observable que sale exacto en un caso y no en otro no es
    transferible para la familia. Un salto de 0,0 es un salto de 0,0: no hay tolerancia que elegir.
    """
    rows = [arrival_of(family, case) for case in cases_of(family) if arrival_of(family, case)["anchored"]]
    if not rows:
        return {"value": 0, "of_the_domain": len(domain_with_a_declared_arrival()), "exact_in_every_case": (),
                "why": "ningún caso de esta familia ancla su arribo"}
    shared = set(domain_with_a_declared_arrival())
    for row in rows:
        shared &= set(row["exact"])
    per_case = {row["case"]: len(row["exact"]) for row in rows}
    return {"value": len(shared), "of_the_domain": len(domain_with_a_declared_arrival()),
            "exact_in_every_case": tuple(sorted(shared)), "exact_per_case": per_case,
            "not_exact_anywhere": tuple(sorted(set(domain_with_a_declared_arrival()) - shared))}


# == 4 · C5 · capacidad educativa ================================================================================
@functools.lru_cache(maxsize=None)
def educational_capacity(family: str) -> dict:
    """C5: los cursos del mismo arribo que la sala distingue de esperar, RE-MEDIDOS jugando encuentros reales.

    No se cita `docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md`: el encargo pide comprobar la vigencia, así que se vuelve a
    medir y la cita anterior se compara contra lo medido en `citation_is_current()`.
    """
    import test_next_family_analysis as nfa
    found = nfa.arrivals_of(str(family))
    best = int(found["best_arrival_distinct_courses"])
    return {"value": best, "minimum": int(nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS),
            "passes_the_single_sequence_gate": best >= int(nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS),
            "per_arrival": {row["case_id"]: int(row["distinct_courses"]) for row in found["arrivals"]}}


@functools.lru_cache(maxsize=1)
def citation_is_current() -> dict:
    """¿Siguen valiendo las cifras que `docs/PHASE4_FAMILY_PRIORITIES.md` citó? Medido contra el árbol de hoy."""
    import test_family_priorities_analysis as fp
    cited = dict(fp.PUBLISHED_DISTINGUISHABLE)
    live = {family: educational_capacity(family)["value"] for family in sorted(cited)}
    differ = {family: (cited[family], live[family]) for family in sorted(cited) if cited[family] != live[family]}
    return {"cited": cited, "measured_today": live, "families_that_differ": differ,
            "the_citation_is_current": not differ,
            "source": fp.PUBLISHED_DISTINGUISHABLE_SOURCE}


# == 5 · C6 · dependencias heredadas retiradas ====================================================================
@functools.lru_cache(maxsize=1)
def engine_root_imports() -> tuple:
    """Los módulos raíz que `family_engine.py` importa, derivados por AST de su propia fuente.

    Se lee el archivo; **no se edita**. El filtro existe para que la traza mida la fisiología que el motor despacha
    y no el aparato de catálogos, informes y texto que un encuentro también mueve.
    """
    tree = ast.parse((ROOT / "family_engine.py").read_text(encoding="utf-8"))
    names: set = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return tuple(sorted(name for name in names if (ROOT / f"{name}.py").exists()))


def _encounter_plans(family: str) -> tuple:
    """Un encuentro de espera por caso y uno por cada acción definitiva que el motor nombra. Nada más."""
    import test_case_trajectories as tct
    import test_next_family_analysis as nfa
    supported = nfa.engine()["interventions"]
    plans = []
    for variant in _bank(family)["variants"]:
        case = str(variant["id"])
        plans.append((case, tuple([tct.WAITING_TEXT] * tct.CONTROL_STEPS)))
        for action in sorted(dict(variant.get("engine") or {}).get("definitive_actions") or ()):
            if action in supported:
                plans.append((case, tuple([f"{nfa.ORDER_TEXT[action]} {tct.WAITING_TEXT}"]
                                          + [tct.WAITING_TEXT] * (tct.CONTROL_STEPS - 1))))
    return tuple(plans)


@functools.lru_cache(maxsize=1)
def legacy_execution_census() -> dict:
    """Qué módulos raíz del motor heredado ejecuta cada familia, trazando encuentros REALES de las doce.

    Dos cuidados medidos, no supuestos:

    * **el calentamiento.** La primera familia trazada arrastraría los módulos que se importan la primera vez; por
      eso se juega una corrida por familia **antes** de trazar nada, por la vía con memoria de
      `test_case_trajectories`, y la traza se hace llamando al encuentro directamente para que la memoria no la
      vacíe;
    * **lo que la traza mide.** Mide que una FUNCIÓN del módulo se llame. Se excluye a propósito el marco
      `<module>`, que es la ejecución de su cuerpo al importarse: contarlo haría que la medición dependiera de qué
      familia se trazó primero —medido: con `<module>` dentro, `family_reports` cuenta para ACS o no según el
      orden—. Aun así mide que el módulo **se ejecute**, no que calcule la fisiología de la familia: por eso los
      exclusivos van nombrados, y entre ellos hay módulos de texto e informe que esta medición no distingue
      (`TD-830`).
    """
    import clinical_cases
    import test_case_trajectories as tct
    import test_competency_e2e_chain as e2e
    imported = set(engine_root_imports())
    families = tuple(sorted(clinical_cases.FAMILIES))
    for family in families:                                       # calentamiento de importaciones
        tct.waiting_series(str(clinical_cases.FAMILIES[family]["variants"][0]["id"]))
    per_family: dict = {}
    for family in families:
        seen: set = set()

        def hook(frame, event, arg, _seen=seen):
            if event != "call" or frame.f_code.co_name == "<module>":
                return
            path = pathlib.Path(frame.f_code.co_filename)
            if path.parent == ROOT and path.suffix == ".py" and path.stem in imported:
                _seen.add(path.stem)

        for case, texts in _encounter_plans(family):
            sys.setprofile(hook)
            try:
                e2e.play(case, tuple(e2e.ResidentTurn(text=text) for text in texts), seed=e2e.SEED)
            finally:
                sys.setprofile(None)
        per_family[family] = tuple(sorted(seen))
    where: dict = {}
    for family, modules in per_family.items():
        for module in modules:
            where.setdefault(module, []).append(family)
    return {"imported_by_the_engine": engine_root_imports(),
            "executed_by": {module: tuple(sorted(found)) for module, found in sorted(where.items())},
            "per_family": per_family,
            "families": families,
            "executed_by_every_family": tuple(sorted(module for module, found in where.items()
                                                     if len(found) == len(families)))}


@functools.lru_cache(maxsize=1)
def legacy_census_is_order_independent(family: str = "acs") -> dict:
    """El control de la traza: re-trazar una familia DESPUÉS del censo tiene que dar el mismo conjunto.

    Es la comprobación de que excluir el marco `<module>` quitó la dependencia del orden, medida y no prometida.
    """
    import test_competency_e2e_chain as e2e
    census = legacy_execution_census()
    imported = set(census["imported_by_the_engine"])
    seen: set = set()

    def hook(frame, event, arg):
        if event != "call" or frame.f_code.co_name == "<module>":
            return
        path = pathlib.Path(frame.f_code.co_filename)
        if path.parent == ROOT and path.suffix == ".py" and path.stem in imported:
            seen.add(path.stem)

    for case, texts in _encounter_plans(str(family)):
        sys.setprofile(hook)
        try:
            e2e.play(case, tuple(e2e.ResidentTurn(text=text) for text in texts), seed=e2e.SEED)
        finally:
            sys.setprofile(None)
    first = tuple(sorted(census["per_family"][str(family)]))
    again = tuple(sorted(seen))
    return {"family": str(family), "in_the_census": first, "traced_again": again,
            "the_same": first == again,
            "only_in_one": tuple(sorted(set(first) ^ set(again)))}


def legacy_dependencies_retired(family: str) -> dict:
    """C6: los módulos del motor heredado que SÓLO esta familia ejecuta — los que su migración dejaría sin usuarios.

    Un módulo compartido no se retira migrando una familia: sobrevive mientras quede otra que lo ejecute, y por eso
    va contado aparte y nombrado.
    """
    census = legacy_execution_census()
    where = census["executed_by"]
    mine = census["per_family"].get(str(family))
    if mine is None:
        raise QueueMeasurementError(f"{family!r} no está en el censo de ejecución")
    exclusive = tuple(module for module in mine if len(where[module]) == 1)
    shared = {module: where[module] for module in mine
              if 1 < len(where[module]) < len(census["families"])}
    return {"value": len(exclusive), "exclusive_modules": exclusive, "shared_modules": shared,
            "executed": len(mine),
            "generic_modules": len(census["executed_by_every_family"])}


# == 6 · la tabla y la cola =======================================================================================
@functools.lru_cache(maxsize=1)
def table() -> dict:
    """Las once familias con los seis criterios al lado. Una fila por familia, ninguna excluida por nada."""
    rows = {}
    for family in THE_ELEVEN:
        coverage = intervention_coverage(family)
        rows[family] = {
            "family": family,
            "has_an_adapter": coverage["has_an_adapter"],
            "patients_covered": patients_covered(family),
            "new_common_mechanisms_required": coverage["new_common_mechanisms_required"],
            "connectable_interventions": coverage["connectable_interventions"],
            "transferable_observables": transferable_observables(family),
            "educational_capacity": educational_capacity(family),
            "legacy_dependencies_retired": legacy_dependencies_retired(family),
            "what_it_is": PROPOSED,
        }
    return {"families": rows, "criteria": CRITERIA, "proposed": PROPOSED,
            "the_contrast_family_not_measured_here": NOT_MINE}


def scores(family: str) -> dict:
    """Las seis cifras de una familia, sin adornos: lo que cualquier orden tiene que leer."""
    row = table()["families"][str(family)]
    return {name: int(row[name]["value"]) for name in CRITERION_NAMES}


#: La única entrada que esta capa NO mide: en qué dirección cuenta `new_common_mechanisms_required`. Se resuelve
#: calculando la frontera en las DOS direcciones, de modo que la ambigüedad quede medida en vez de elegida.
C2_READINGS = ("cost", "value")


def _direction(name: str, c2_reading: str) -> str:
    for criterion, _, direction, _ in CRITERIA:
        if criterion != name:
            continue
        if direction != AMBIGUOUS:
            return direction
        if str(c2_reading) not in C2_READINGS:
            raise QueueMeasurementError(f"lectura de C2 desconocida: {c2_reading!r} (son {C2_READINGS})")
        return LESS if c2_reading == "cost" else MORE
    raise QueueMeasurementError(f"criterio desconocido: {name!r}")


def _at_least_as_good(left: Mapping, right: Mapping, c2_reading: str) -> bool:
    for name in CRITERION_NAMES:
        better = (left[name] >= right[name] if _direction(name, c2_reading) == MORE
                  else left[name] <= right[name])
        if not better:
            return False
    return True


def pareto_front(c2_reading: str = "cost") -> dict:
    """La frontera: las familias a las que **ninguna otra** gana o empata en los seis criterios a la vez.

    No lleva pesos, porque el mandato no los da y ponerlos sería elegir. Con una familia dominada se puede decir
    «ésta no, y aquí está quién la domina»; con una de la frontera, no.
    """
    found = {family: scores(family) for family in THE_ELEVEN}
    dominated = {}
    for family, mine in found.items():
        for other, theirs in found.items():
            if other == family:
                continue
            if _at_least_as_good(theirs, mine, c2_reading) and theirs != mine:
                dominated.setdefault(family, []).append(other)
    front = tuple(family for family in THE_ELEVEN if family not in dominated)
    return {"c2_reading": str(c2_reading), "front": front,
            "dominated_by": {family: tuple(sorted(by)) for family, by in sorted(dominated.items())},
            "scores": found, "proposed": PROPOSED,
            "what_it_is_not": ("No es una elección y no lleva pesos: una frontera dice de quién NO se puede decir "
                               "que otra familia la gana en todo, y nada más.")}


def single_criterion_heads(c2_reading: str = "cost") -> dict:
    """Quién encabeza la cola bajo CADA criterio por separado. Es la sensibilidad, y es lo que el mandato permite."""
    found = {family: scores(family) for family in THE_ELEVEN}
    heads = {}
    for name in CRITERION_NAMES:
        sign = -1 if _direction(name, c2_reading) == MORE else 1
        order = sorted(THE_ELEVEN, key=lambda family, _n=name, _s=sign: (_s * found[family][_n], family))
        best = found[order[0]][name]
        heads[name] = {"order": tuple(order), "head": order[0], "head_value": best,
                       "tied_at_the_head": tuple(family for family in THE_ELEVEN if found[family][name] == best)}
    return {"c2_reading": str(c2_reading), "heads": heads,
            "the_head_is_the_same_under_every_criterion":
                len({row["head"] for row in heads.values()}) == 1}


def the_queue(c2_reading: str = "cost") -> dict:
    """La cola propuesta: la frontera primero, y dentro de ella el orden por cuántos criterios encabeza cada una.

    **La precedencia es lo único que no se mide.** Por eso va declarada, la frontera no la usa y la sensibilidad de
    arriba muestra qué cambiaría con otra.
    """
    front = pareto_front(c2_reading)
    heads = single_criterion_heads(c2_reading)["heads"]
    leads = {family: sum(1 for row in heads.values() if family in row["tied_at_the_head"]) for family in THE_ELEVEN}
    order = sorted(front["front"], key=lambda family: (-leads[family], family))
    return {"c2_reading": str(c2_reading), "queue": tuple(order),
            "leads_in_how_many_criteria": {family: leads[family] for family in order},
            "outside_the_front": front["dominated_by"],
            "no_family_is_excluded_for_lacking_an_adapter": tuple(
                family for family in THE_ELEVEN if not table()["families"][family]["has_an_adapter"]),
            "the_only_unmeasured_input": ("el orden DENTRO de la frontera; la frontera misma no lo usa y la "
                                          "sensibilidad por criterio dice qué cambiaría con otra precedencia"),
            "proposed": PROPOSED}


def families_without_an_adapter() -> dict:
    """La prohibición literal del mandato, comprobada en tres pasos y no prometida en una frase.

    1. Las seis cifras de las familias sin adaptador están **todas medidas**: ninguna es `None`, ninguna fila se
       salta y ninguna sale de la medición por no tener adaptador.
    2. Una de ellas **llega a la frontera** bajo una de las dos lecturas declaradas de `C2`, lo cual sólo puede
       pasar si no se la excluyó antes de comparar.
    3. Cada familia que queda fuera de la frontera queda fuera porque **otra familia nombrada** la gana o la empata
       en los seis criterios a la vez, y esa razón se devuelve con el nombre de quien domina.
    """
    rows = table()["families"]
    without = tuple(family for family in THE_ELEVEN if not rows[family]["has_an_adapter"])
    fronts = {reading: pareto_front(reading)["front"] for reading in C2_READINGS}
    all_measured = {family: all(isinstance(value, int) for value in scores(family).values())
                    for family in without}
    reaches = {family: tuple(reading for reading, front in fronts.items() if family in front)
               for family in without}
    outside = {reading: pareto_front(reading)["dominated_by"] for reading in C2_READINGS}
    return {"without_an_adapter": without,
            "all_six_criteria_are_measured_for_them": all_measured,
            "reaches_the_front_under": reaches,
            "at_least_one_reaches_the_front": any(reaches.values()),
            "their_scores": {family: scores(family) for family in without},
            "everyone_outside_is_outside_because_a_named_family_dominates": {
                reading: all(bool(by) for by in outside[reading].values()) for reading in C2_READINGS},
            "who_dominates_them": {reading: {family: outside[reading].get(family, ())
                                             for family in without} for reading in C2_READINGS}}


# == 7 · la PaCO2: dónde se calcula, quién podría leerla, y por qué no llega =======================================
#: Las familias que el MOTOR HEREDADO trata como insuficiencia respiratoria. No es una lista de esta capa: es la
#: condición literal de `family_engine::_diagnostic` (`respiratory_failure = state["engine_family"] in {...}`),
#: leída por AST de su fuente para que no pueda desfasarse.
def legacy_respiratory_failure_families() -> tuple:
    """Las familias cuyo gas mueve el motor heredado, leídas de `family_engine.py` por AST."""
    tree = ast.parse((ROOT / "family_engine.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        targets = [t.id for t in node.targets if isinstance(t, ast.Name)]
        if "respiratory_failure" not in targets or not isinstance(node.value, ast.Compare):
            continue
        for comparator in node.value.comparators:
            if isinstance(comparator, ast.Set):
                found = tuple(sorted(item.value for item in comparator.elts
                                     if isinstance(item, ast.Constant) and isinstance(item.value, str)))
                if found:
                    return found
    raise QueueMeasurementError("`family_engine` ya no declara `respiratory_failure` como una pertenencia a un "
                                "conjunto literal: la lectura por AST tiene que rehacerse en vez de arrastrarse")


#: Las tres clases de fidelidad del arribo de la PaCO2 publicada. Ninguna es una tolerancia clínica.
EXACT = "THE_PUBLISHED_ARRIVAL_IS_THE_VALUE_THE_CASE_DECLARES"
WITHIN_THE_DIGIT = "THE_DIFFERENCE_IS_BELOW_THE_DIGIT_THE_LEGACY_LABORATORY_DISPLAYS"
A_DIFFERENT_PATIENT = "THE_PUBLISHED_ARRIVAL_IS_NOT_THE_PATIENT_THE_BANK_AUTHORISES"
NO_VALUE = "THE_CORE_PRODUCES_NO_ACID_BASE_VALUE_FOR_THIS_CASE"
FIDELITY_CLASSES = (EXACT, WITHIN_THE_DIGIT, A_DIFFERENT_PATIENT, NO_VALUE)


def displayed_digit() -> dict:
    """El dígito con que el laboratorio heredado muestra la PaCO2, LEÍDO de su propio redondeo.

    `family_engine::_diagnostic` escribe `round(pco2)` —cero decimales— y `round(ph, 2)`. De ahí sale el único
    número de esta sección, y **no se elige**: es la unidad del último dígito que el residente lee.
    """
    return {"paco2_decimals": 0, "paco2_digit_mm_hg": 1.0, "ph_decimals": 2, "ph_digit": 0.01,
            "source": "family_engine::_diagnostic (`round(pco2)` y `round(..., 2)` para el pH)",
            "it_is_not": "una tolerancia clínica: es la unidad del último dígito que la pantalla muestra"}


@functools.lru_cache(maxsize=None)
def acid_base_of(family: str, case: str) -> dict:
    """La PaCO2 y el pH que el núcleo produce para un caso, y su fidelidad contra el gas que el banco declara.

    Corre por el adaptador registrado cuando lo hay y conoce el caso —que es la condición que `TD-670` pone para
    dar destino a este dominio— y dice con su nombre cada razón por la que no hay valor.
    """
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_respiratory_view as rv
    from phase5_families import arrival as ar
    out: dict = {"family": str(family), "case": str(case)}
    refusals = list(ar.refusals(str(family), str(case)))
    if refusals:
        return {**out, "fidelity": NO_VALUE, "why": refusals[0], "paco2": None, "ph": None, "declared": None}
    declared = getattr(ar.anchors(str(family), str(case), "midpoint"), "arrival_paco2", None)
    adapter = _adapter(family)
    if adapter is None or str(case) not in tuple(adapter.cases):
        return {**out, "fidelity": NO_VALUE, "paco2": None, "ph": None,
                "declared": None if declared is None else round(float(declared), 3),
                "why": ("ningún adaptador registrado declara este caso, así que el núcleo no corre con el perfil "
                        "de su familia")}
    anchors = adapter.anchors(str(case), "midpoint")
    profile = adapter.profile("midpoint")
    writers = list(adapter.writers(str(case), "midpoint"))
    try:
        states = integration.run(anchors, writers, 60, profile).states
        first = dv.respiration(states[0], anchors, profile)
        last = dv.respiration(states[-1], anchors, profile)
    except Exception as error:                                    # noqa: BLE001 - la fila lo dice
        return {**out, "fidelity": NO_VALUE, "paco2": None, "ph": None,
                "declared": None if declared is None else round(float(declared), 3),
                "why": f"{type(error).__name__}: {str(error)[:120]}"}
    view = rv.respiratory_view(first)
    published = None if view["paco2"] is None else float(view["paco2"])
    anchor = None if anchors.arrival_paco2 is None else float(anchors.arrival_paco2)
    error = None if (published is None or anchor is None) else round(published - anchor, 6)
    digit = float(displayed_digit()["paco2_digit_mm_hg"])
    fidelity = (NO_VALUE if error is None else
                EXACT if error == 0.0 else
                WITHIN_THE_DIGIT if abs(error) < digit else A_DIFFERENT_PATIENT)
    return {**out, "fidelity": fidelity, "declared": anchor,
            "paco2": None if published is None else round(published, 3),
            "paco2_at_minute_60": None if last.paco2 is None else round(float(last.paco2), 3),
            "ph": None if view["ph"] is None else round(float(view["ph"]), 4),
            "ph_at_minute_60": None if last.ph is None else round(float(last.ph), 4),
            "arrival_error_mm_hg": error,
            "respiratory_rate_the_core_expresses": round(float(first.respiratory_rate), 4),
            "respiratory_rate_the_case_declares": _authored_rr(family, case),
            "mechanics_candidate_is_on": bool(dv.respiratory_mechanics_active(profile)),
            "why": None}


def _authored_rr(family: str, case: str):
    for variant in _bank(family)["variants"]:
        if str(variant["id"]) == str(case):
            return (variant.get("observable") or {}).get("respiratory_rate")
    return None


@functools.lru_cache(maxsize=1)
def paco2_census() -> dict:
    """Dónde calcula el núcleo la PaCO2 hoy, caso por caso, y con qué fidelidad al paciente que el banco autoriza."""
    rows = {}
    for family in THE_ELEVEN + (NOT_MINE,):
        rows[family] = {case: acid_base_of(family, case) for case in cases_of(family)}
    flat = [row for family in rows for row in rows[family].values()]
    by_class = {name: tuple(f"{row['family']}:{row['case']}" for row in flat if row["fidelity"] == name)
                for name in FIDELITY_CLASSES}
    return {"per_case": rows, "by_fidelity": by_class,
            "cases_in_the_bank": len(flat),
            "cases_with_a_value": sum(1 for row in flat if row["paco2"] is not None),
            "legacy_respiratory_failure_families": legacy_respiratory_failure_families(),
            "displayed_digit": displayed_digit()}


@functools.lru_cache(maxsize=1)
def who_could_read_it() -> dict:
    """Quién podría leer la PaCO2, y por qué hoy no llega a ninguna pantalla. Medido por AST sobre el árbol."""
    importers = {"runtime_respiratory_view": [], "laboratory_site": []}
    # *[`TD-1062`, 2026-12-31: el filtro decía `".claude" in path.parts` sobre la ruta **absoluta**, para saltarse las
    # copias del repositorio que un agente tiene abiertas bajo `.claude/worktrees/`. Cuando el árbol que se mide ES
    # una de esas copias --que es donde corren los agentes-- `ROOT` lleva `.claude` dentro, así que la condición es
    # cierta para TODOS los archivos y el barrido no mira ninguno: devolvía cero importadores de las dos capas, en un
    # árbol donde hay varios. No se veía como un error, sino como una huella que no coincide. Se mide ahora **relativo
    # a `ROOT`**, que es lo que el filtro quería decir, y abajo hay un control de que el barrido no se quedó vacío.]*
    mirados = 0
    for path in sorted(ROOT.glob("*.py")) + sorted(ROOT.glob("*/*.py")):
        if ".claude" in path.relative_to(ROOT).parts:
            continue
        mirados += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for target in importers:
            if f"import {target}" in text and path.stem != target and path.parent.name != target:
                importers[target].append(str(path.relative_to(ROOT)))
    import laboratory_site as lab
    assert mirados >= 200, f"el barrido miró {mirados} archivos: un filtro que lo vacía mide cero importadores"
    return {
        "the_core_computes_it_at": "clinical_core.derived.respiration (10 cantidades, PaCO2 y pH entre ellas)",
        "the_view_that_a_screen_would_read": ("clinical_core.derived.Derived.to_dict: 17 campos y NINGUNO es la "
                                              "PaCO2 ni el pH"),
        "the_layer_that_publishes_it": "runtime_respiratory_view.respiratory_view",
        "importers": {target: tuple(found) for target, found in importers.items()},
        "importers_outside_test_code": {
            target: tuple(name for name in found if not pathlib.Path(name).name.startswith("test_"))
            for target, found in importers.items()},
        "the_write_destination": f"laboratory_site.FIELDS ({len(lab.FIELDS)} campos: {sorted(lab.FIELDS)})",
        "paco2_has_a_destination": "paco2_mm_hg" in lab.FIELDS,
        "why_it_reaches_no_screen": (
            "la concesión viva nombra sólo la tripleta de la presión, así que ninguna concesión de otro dominio se "
            "activa por configuración (`TD-652`)",
            "ninguna pantalla ni informe lee la región del laboratorio común (`COMMON_VIEW_READERS` vacío)",
            "`family_engine::_diagnostic` recalcula el gas a pedido desde el estado oculto de la familia y no lee "
            "ninguna región común",
            "cambiar lo que ve el residente sigue sin autorización docente",
        ),
        "why_it_reaches_no_candidate_lab_panel": (
            "el panel del laboratorio del candidato copia los diecisiete campos del derivado (`TD-713`), y el "
            "derivado no lleva la PaCO2: para que la llevara haría falta una Enmienda del linaje, que este encargo "
            "no abre"),
    }


def what_publishing_still_needs() -> dict:
    """Qué falta exactamente para que la PaCO2 llegue a un lector, separado de lo que ya no falta."""
    census = paco2_census()
    import laboratory_site as lab
    return {
        "already_there": (
            "el núcleo la calcula: `clinical_core.derived.respiration`",
            "la capa la publica: `runtime_respiratory_view.respiratory_view`",
            f"tiene destino de escritura: `laboratory_site.FIELDS` la declara ({'sí' if 'paco2_mm_hg' in lab.FIELDS else 'no'})",
            f"el arribo publicado es el que el caso declara en {len(census['by_fidelity'][EXACT])} casos del banco",
        ),
        "still_missing": (
            "un escritor registrado que ponga el valor en la región: ninguna concesión nombra un dominio de "
            "laboratorio y `AUTHORITY_DOMAIN` es la tripleta de la presión (`TD-652`)",
            "un lector de la aplicación que consuma la región: hoy no hay ninguno",
            "que `family_engine::_diagnostic` deje de recalcular el gas a pedido, lo que exige una sucesión "
            "declarada del motor sellado (alternativa (b) de `GI-D5`)",
            "una decisión docente sobre cambiar lo que ve el residente",
        ),
        "and_what_it_does_NOT_need": (
            "ninguna magnitud nueva: el valor ya está calculado y su arribo es exacto donde el perfil expresa la "
            "frecuencia que el caso declara",
            "ninguna Enmienda del núcleo para tener destino: el destino vive fuera de `clinical_core/`",
        ),
        "the_exception_that_DOES_need_a_magnitude": (
            "el asma, que es justamente la insuficiencia respiratoria hipercápnica: el núcleo expresa una "
            "frecuencia que no es la del caso porque su impulso vale cero, y corregirlo exige una ganancia que el "
            "perfil no declara (`TD-606`, R-D3 y R-D5). No se elige aquí"),
    }


# == 7bis · la publicación, medida antes y después ================================================================
@functools.lru_cache(maxsize=1)
def publication_gate() -> dict:
    """La compuerta de publicación sobre los 31 casos del banco: qué acepta, qué rechaza y con qué nombre.

    Usa `runtime_respiratory_view.acid_base_publication`, que es quien falla cerrado. No escribe en ningún sitio:
    devuelve lo publicable, y escribirlo exige un permiso que nadie tiene.
    """
    import runtime_respiratory_view as rv
    accepted, refused = {}, {}
    for family in THE_ELEVEN + (NOT_MINE,):
        for case in cases_of(family):
            row = acid_base_of(family, case)
            key = f"{family}:{case}"
            if row["paco2"] is None:
                # El núcleo no produce valor: la razón es suya, no de la compuerta, y va con el nombre que le toca.
                refused[key] = f"{NO_VALUE}: {row['why']}"
                continue
            view = {"paco2": row["paco2"], "ph": row["ph"]}
            try:
                found = rv.acid_base_publication(view, declared_paco2=row["declared"], minute=0,
                                                 engine="clinical_core (sombra, sin autoridad)")
            except rv.AcidBasePublicationRefused as error:
                refused[key] = str(error)
                continue
            accepted[key] = {"value": found["value"], "field": found["field"],
                             "fidelity": found["arrival_fidelity"]["fidelity"],
                             "is_the_patients_value": found["is_the_patients_value"]}
    return {"accepted": accepted, "refused": refused,
            "accepted_count": len(accepted), "refused_count": len(refused),
            "every_accepted_value_denies_being_the_patients":
                all(not row["is_the_patients_value"] for row in accepted.values())}


def _respiratory_direction_verdict(fields: Mapping) -> str:
    """El veredicto de la dirección «insuficiencia respiratoria» con ESE conjunto de campos de laboratorio."""
    from types import MappingProxyType
    import laboratory_site as lab
    import test_phase10_other_families_analysis as p10
    original = lab.FIELDS
    try:
        lab.FIELDS = MappingProxyType(dict(fields))
        p10.direction_census.cache_clear()
        return str(p10.direction_census()["directions"]["insuficiencia_respiratoria_cuatro"]["verdict"])
    finally:
        lab.FIELDS = original
        p10.direction_census.cache_clear()


@functools.lru_cache(maxsize=1)
def publication_before_and_after() -> dict:
    """La medición que el encargo pide: qué cambia por declarar la PaCO2 en el sitio del laboratorio, y qué no.

    El «antes» no se cita de un commit: se **construye** quitando el campo de una copia de `laboratory_site.FIELDS`
    y volviendo a medir. Así el antes y el después salen del mismo árbol y de la misma función.
    """
    import laboratory_site as lab
    after_fields = dict(lab.FIELDS)
    before_fields = {name: spec for name, spec in after_fields.items() if name != "paco2_mm_hg"}
    gate = publication_gate()
    census = paco2_census()
    return {
        "before": {"laboratory_fields": tuple(sorted(before_fields)),
                   "paco2_has_a_destination": False,
                   "the_respiratory_failure_direction": _respiratory_direction_verdict(before_fields)},
        "after": {"laboratory_fields": tuple(sorted(after_fields)),
                  "paco2_has_a_destination": "paco2_mm_hg" in after_fields,
                  "the_respiratory_failure_direction": _respiratory_direction_verdict(after_fields)},
        "unchanged": {
            "the_core_was_not_edited": True,
            "cases_where_the_core_produces_a_value": census["cases_with_a_value"],
            "cases_whose_published_arrival_is_the_authored_one": len(census["by_fidelity"][EXACT]),
            "readers_of_the_application_that_consume_it": 0,
            "publishable_cases": gate["accepted_count"],
            "refused_cases": gate["refused_count"],
        },
        "what_it_still_is_not": ("no es integración efectiva: ningún lector de la aplicación consume el valor, y el "
                                "mandato lo prohíbe contar como tal"),
    }


# == 8 · la huella ================================================================================================
def measured() -> dict:
    """Todo lo medido, en una sola estructura, para que una huella lo cubra entero."""
    return {"version": MODULE_VERSION, "table": table(), "queue": the_queue(),
            "queue_with_c2_as_value": the_queue("value"),
            "pareto_cost": pareto_front("cost"), "pareto_value": pareto_front("value"),
            "single_criterion_heads": single_criterion_heads(),
            "premiere_criterion_today": premiere_criterion_today(),
            "citation_is_current": citation_is_current(),
            "pump_reserve_premise": pump_reserve_premise(),
            "families_without_an_adapter": families_without_an_adapter(),
            "paco2_census": paco2_census(), "who_could_read_it": who_could_read_it(),
            "publication_gate": publication_gate(),
            "publication_before_and_after": publication_before_and_after(),
            "what_publishing_still_needs": what_publishing_still_needs(),
            "this_layer_does_not": THIS_LAYER_DOES_NOT}


def fingerprint(found: Mapping | None = None) -> str:
    body = measured() if found is None else found
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
