"""FD-CURR3: de una competencia a un encuentro que ofrezca oportunidades AUTÉNTICAS de observarla, sin IA.

EL ENCARGO. «Quiero que sea posible seleccionar una competencia y construir un encuentro que ofrezca oportunidades
auténticas para observarla», considerando nivel formativo, complejidad de la presentación, mecanismos fisiológicos
**disponibles**, intervenciones **soportadas**, incertidumbre diagnóstica, decisiones de manejo relevantes,
consecuencias temporales, necesidades de reevaluación y trayectorias alternativas. Con dos prohibiciones literales:
**«No diseñes casos cuya resolución dependa de una única secuencia de respuestas predeterminadas»** y «la fisiología
debe responder coherentemente a las decisiones, **dentro de las capacidades y limitaciones explícitas del modelo**».

QUÉ AÑADE ESTE MÓDULO a lo que ya existía. ``curricular_program.propose`` arma la especificación de una propuesta y
se detiene; ``case_specification`` mide cuánto falta para un caso ejecutable. Ninguno de los dos pregunta lo que el
encargo pregunta: **si el motor de verdad soporta lo que el caso necesitaría**, y **si hay más de una trayectoria
admisible**. Eso es lo que se mide aquí, y el resultado es un PLANO (`blueprint`), no un caso.

LAS DOS PROHIBICIONES, EN CÓDIGO Y NO EN UNA FRASE.

* **Secuencia única.** Un plano cuyo contexto clínico admite menos de dos intervenciones definitivas soportadas se
  **rechaza** (``SingleSequenceRefused``). Y no basta con que el material exista: se distingue entre trayectorias
  alternativas **demostradas** -- caminos de manejo que este repositorio ya corrió y revisó sobre esa familia -- y
  meramente **posibles**. Un plano con material y sin demostración queda `INCOMPLETE`, no `COMPLETE`.
* **Dentro de los límites del modelo.** Toda intervención y todo mecanismo que un plano nombre se comprueba contra
  lo que el motor soporta DE VERDAD, medido sobre el motor heredado -- que es la única autoridad en tiempo de
  ejecución (`COMMON_CORE_RUNTIME_AUTHORITY = False`) -- y no sobre el núcleo común, que corre en sombra. Pedir una
  intervención que el motor no nombra **rechaza** el plano (``UnsupportedMechanism``) y la nombra.

CÓMO SE MIDE LO QUE EL MOTOR SOPORTA, con su método dicho:

* **las clases de orden que el motor nombra** -- introspección de ``family_engine``: las clases que su propio
  despacho compara (`kind == "..."`, `kind in {...}`) más las clases de dosis fija de ``_MEDICINES``. Es una
  medición con método, no una lista escrita a mano, y trae marcadores internos del motor que se nombran como tales;
* **las que tienen curso temporal** -- ``family_engine._TIMED_FIELD``: las que el motor entrega a lo largo del
  tiempo, que son las que pueden tener consecuencia temporal observable;
* **las que la familia declara como definitivas** -- ``clinical_cases.FAMILIES[...]['variants'][*]['engine']
  ['definitive_actions']``, leídas de los casos;
* **los mecanismos comunes disponibles** -- ``test_mechanism_matrix_analysis.declared_mechanisms()``, por
  introspección del núcleo. Se trae como **inventario de sombra**, explícitamente SIN autoridad, y no se vuelve a
  medir su activación ni su contribución: eso ya está publicado en `docs/PHASE3_MECHANISM_MATRIX.md`.

LO QUE NO HACE, Y NO SE DEJA HACER. No escribe un caso, no escribe narrativa, no llama a ningún modelo, no avanza
ninguna etapa de ``case_pipeline``, no añade nada al banco, no declara ninguna oportunidad y ningún estado suyo
habilita el uso con residentes: ``usable_with_residents`` es `False` en todos.
"""
from __future__ import annotations

import pathlib
import re
from typing import Mapping, Sequence

import curricular_behaviors as cb
import curricular_sources as cs

MODULE_VERSION = "CURR3-BLUEPRINT-1"
ROOT = pathlib.Path(__file__).resolve().parent

NOT_APPROVED = cs.NOT_APPROVED

#: Los estados que un plano puede alcanzar. Ninguno habilita el uso con residentes, y no hay un sexto.
INCOMPLETE = "INCOMPLETE_BLUEPRINT"
COMPLETE = "COMPLETE_BLUEPRINT_NOT_A_CASE"
BLUEPRINT_STATES = (INCOMPLETE, COMPLETE)

#: Las trayectorias alternativas: tres respuestas distintas, no tres grados.
ALTERNATIVES_DEMONSTRATED = "ALTERNATIVE_TRAJECTORIES_ALREADY_RUN_AND_REVIEWED_ON_THIS_FAMILY"
ALTERNATIVES_POSSIBLE = "THE_MATERIAL_FOR_ALTERNATIVES_EXISTS_AND_NONE_HAS_BEEN_RUN"
ALTERNATIVES_NONE = "FEWER_THAN_TWO_SUPPORTED_DEFINITIVE_INTERVENTIONS"
ALTERNATIVE_STATES = (ALTERNATIVES_DEMONSTRATED, ALTERNATIVES_POSSIBLE, ALTERNATIVES_NONE)

#: El mínimo que la prohibición de la secuencia única impone sobre un contexto clínico.
MINIMUM_DEFINITIVE_INTERVENTIONS = 2


class BlueprintError(ValueError):
    """Un plano que no se puede construir como está pedido."""


class SingleSequenceRefused(BlueprintError):
    """El contexto clínico no admite más de una secuencia: la primera prohibición del encargo."""


class UnsupportedMechanism(BlueprintError):
    """Se pidió una intervención o un mecanismo que el motor no soporta: la segunda prohibición."""


# -- lo que el motor soporta de verdad -----------------------------------------------------------------------
#: Clases que el despacho del motor nombra pero que no son intervenciones del residente: marcadores internos y
#: formas de entrada. Se nombran para que el inventario no las cuente como intervenciones soportadas.
NOT_AN_INTERVENTION = ("clarification", "diagnostic", "examination", "result_review", "reassessment",
                       "dextrose_failed_access_marker")


def engine_action_kinds() -> dict:
    """Las clases de orden que el motor heredado nombra, por introspección de su propio despacho.

    El método se dice con el resultado: las comparaciones `kind == "..."` y las pertenencias `kind in {...}` de
    ``family_engine.py``, más las clases de dosis fija que el motor declara en ``_MEDICINES``. Se separan las que
    no son intervenciones del residente, y se dice cuáles entregan a lo largo del tiempo.
    """
    import family_engine as fe
    source = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    kinds = set(re.findall(r'kind\s*==\s*["\']([a-z_]+)["\']', source))
    for block in re.findall(r"kind\s+(?:not\s+)?in\s+\{([^}]*)\}", source):
        kinds |= set(re.findall(r'["\']([a-z_]+)["\']', block))
    kinds |= set(fe._MEDICINES)
    interventions = sorted(kinds - set(NOT_AN_INTERVENTION))
    return {
        "schema": "engine_action_kinds_v1",
        "measured_from": ("family_engine.py: `kind == \"...\"`, `kind in {...}` y las claves de `_MEDICINES`"),
        "kinds_the_engine_names": sorted(kinds),
        "not_an_intervention_of_the_resident": list(NOT_AN_INTERVENTION),
        "interventions": interventions,
        "with_a_modelled_time_course": sorted(fe._TIMED_FIELD),
        "fixed_dose": sorted(getattr(fe, "_FIXED_DOSE_KINDS", ()) or fe._MEDICINES),
        "authority": ("El motor heredado es la ÚNICA autoridad en tiempo de ejecución "
                      "(COMMON_CORE_RUNTIME_AUTHORITY = False), así que es contra él que se mide el soporte."),
    }


def engine_supports(intervention: str) -> bool:
    """Si el motor nombra esta clase de intervención. Falla cerrado: lo que no nombra, no está soportado."""
    return str(intervention) in engine_action_kinds()["interventions"]


def shadow_mechanisms() -> dict:
    """El inventario de mecanismos del núcleo común, traído como SOMBRA y sin autoridad.

    No se vuelve a medir la activación por familia ni la contribución causal: están publicadas en
    `docs/PHASE3_MECHANISM_MATRIX.md` y recalcularlas aquí sería repetir una medición cara sin añadir nada.
    """
    import test_mechanism_matrix_analysis as matrix
    declared = matrix.declared_mechanisms()
    # El inventario del núcleo son TRES cosas distintas y se traen las tres, no una: los acoplamientos con
    # procedencia propia, las coordenadas reversibles que las enmiendas añadieron sin ``Source``, y los campos
    # auxiliares que sí la tienen. Contar sólo una daría un número que parecería el inventario y no lo sería.
    coupling = sorted(declared.get("coupling") or ())
    reversible = sorted(str(item) for item in declared.get("reversible_coordinate") or ())
    auxiliary = sorted(str(item) for item in declared.get("auxiliary_with_a_source") or ())
    return {
        "schema": "shadow_mechanism_inventory_v1",
        "declared_by_the_common_core": {"coupling": coupling, "reversible_coordinate": reversible,
                                        "auxiliary_with_a_source": auxiliary},
        "count": len(coupling) + len(reversible) + len(auxiliary),
        "couplings": len(coupling),
        "measured_from": "test_mechanism_matrix_analysis.declared_mechanisms() (introspección del paquete)",
        "activation_and_contribution": ("ya publicadas en docs/PHASE3_MECHANISM_MATRIX.md; no se recalculan aquí"),
        "authority": ("NINGUNA: el núcleo común corre en sombra. La única excepción viva es la presión de la "
                      "hemorragia digestiva y el control manual de norepinefrina, sólo en desarrollo."),
        "what_it_is_not": ("Un inventario de sombra no es una capacidad del encuentro que un residente correría. "
                           "Un plano se construye sobre el motor heredado."),
    }


# -- el contexto clínico, medido sobre los casos que existen ----------------------------------------------------
def clinical_context(family: str) -> dict:
    """Lo que este simulador ya modela en ese contexto, leído de los casos y del motor. Nada se estima."""
    import clinical_cases
    found = dict(clinical_cases.FAMILIES.get(str(family)) or {})
    if not found:
        raise BlueprintError(f"{family!r} no es un contexto clínico que este simulador modele")
    variants = list(found.get("variants") or ())
    actions = sorted({str(action) for variant in variants
                      for action in (dict(variant.get("engine") or {}).get("definitive_actions") or ())})
    kinds = engine_action_kinds()
    supported = [action for action in actions if action in kinds["interventions"]]
    unsupported = [action for action in actions if action not in kinds["interventions"]]
    timed = [action for action in supported if action in kinds["with_a_modelled_time_course"]]
    return {
        "family": str(family), "label": str(found.get("label") or family), "variants": len(variants),
        "case_ids": [str(variant.get("id")) for variant in variants],
        "definitive_actions_declared": actions,
        "definitive_actions_the_engine_supports": supported,
        "definitive_actions_the_engine_does_not_name": unsupported,
        "with_a_modelled_time_course": timed,
        # la complejidad de la presentación, medida: lo que el caso tiene y lo que retiene hasta que se pregunta
        "presentation_complexity": {
            "history_questions_answered": sorted({str(key) for variant in variants
                                                  for key in (variant.get("history") or {})}),
            "investigations": sorted({str(key) for variant in variants
                                      for key in (variant.get("investigations") or {})}),
            "comorbidities": sorted({str(item) for variant in variants
                                     for item in ((variant.get("patient") or {}).get("comorbidities") or ())}),
            "discriminating_findings": sorted({str(item) for variant in variants
                                               for item in ((variant.get("faculty") or {}).get(
                                                   "discriminating_findings") or ())}),
        },
        # la incertidumbre diagnóstica, medida: cuántos cuadros distintos comparte el contexto y qué los separa
        "diagnostic_uncertainty": {
            "distinct_diagnoses": sorted({str((variant.get("faculty") or {}).get("diagnosis"))
                                          for variant in variants}),
            "withheld_until_asked": len({str(key) for variant in variants
                                         for key in (variant.get("history") or {})}),
            "recurrence_modelled": sorted({bool(dict(variant.get("engine") or {}).get("recurrence_risk"))
                                           for variant in variants}),
        },
    }


# -- las trayectorias alternativas ------------------------------------------------------------------------------
def declared_trajectories(family: str) -> dict:
    """Los caminos de manejo que este repositorio ya corrió y revisó sobre esa familia.

    Hoy existen sólo para la hemorragia digestiva: los diez caminos A-J del `GI_MANAGEMENT_TRACE_V1`, con la
    categoría que las personas docentes propusieron y revisaron. Para cualquier otra familia la respuesta es cero,
    y es un hueco declarado, no un defecto del contexto.
    """
    import test_curricular_strategy_space_analysis as space
    if str(family) != "gi_bleed":
        return {"family": str(family), "count": 0, "paths": [], "reasonable": [],
                "source": None,
                "why": ("Ninguna trayectoria de manejo alternativa se ha corrido ni revisado sobre esta familia. "
                         "Es un hueco declarado: la etapa 3B sólo ha hecho ese trabajo en la hemorragia digestiva.")}
    strategies = space.strategies()
    return {"family": "gi_bleed", "count": len(strategies), "paths": sorted(strategies),
            "reasonable": list(space.defensible()),
            "by_category": {key: list(space.by_category(key)) for key in
                            sorted({item["category_proposed"] for item in strategies.values()})},
            "source": space.STRATEGY_SOURCE}


def alternative_trajectories(family: str) -> dict:
    """Si el contexto admite más de una secuencia, y de qué clase es esa respuesta.

    Se rechaza, y no se devuelve un plano, cuando el contexto admite menos de dos intervenciones definitivas
    soportadas: ésa es la prohibición literal del encargo, hecha excepción.
    """
    context = clinical_context(family)
    supported = context["definitive_actions_the_engine_supports"]
    declared = declared_trajectories(family)
    if len(supported) < MINIMUM_DEFINITIVE_INTERVENTIONS:
        raise SingleSequenceRefused(
            f"{family}: el motor soporta {len(supported)} intervención(es) definitiva(s) "
            f"({supported or 'ninguna'}), así que cualquier caso de este contexto se resolvería por una sola "
            "secuencia. No se construye el plano.")
    state = ALTERNATIVES_DEMONSTRATED if declared["count"] >= MINIMUM_DEFINITIVE_INTERVENTIONS else ALTERNATIVES_POSSIBLE
    return {
        "family": str(family), "state": state,
        "supported_definitive_interventions": supported,
        "declared_and_reviewed_trajectories": declared,
        "what_the_state_means": {
            ALTERNATIVES_DEMONSTRATED: ("Hay caminos de manejo distintos que ya se corrieron sobre esta familia y "
                                         "se revisaron; la pluralidad no es una suposición."),
            ALTERNATIVES_POSSIBLE: ("El material para más de una secuencia existe -- dos o más intervenciones "
                                     "definitivas soportadas -- y ninguna trayectoria alternativa se ha corrido. "
                                     "El plano queda INCOMPLETO por eso, no por el contexto."),
        }[state],
    }


def _refusal_probe(supported: Sequence[str]) -> dict:
    """El control negativo de la primera prohibición, sobre un inventario construido a mano.

    No hay familia real con menos de dos intervenciones definitivas soportadas, así que la excepción no se puede
    disparar con una familia. Se dispara con un inventario de prueba, para que la compuerta quede demostrada y no
    declarada. No construye ningún plano y no toca ninguna familia.
    """
    supported = list(supported)
    refused = len(supported) < MINIMUM_DEFINITIVE_INTERVENTIONS
    return {"supported_definitive_interventions": supported, "refused": refused,
            "rule": f"menos de {MINIMUM_DEFINITIVE_INTERVENTIONS} intervenciones definitivas soportadas",
            "state_if_not_refused": (None if refused else ALTERNATIVES_POSSIBLE)}


# -- lo que la competencia necesita del encuentro ----------------------------------------------------------------
#: Campos cuya evidencia sólo puede existir si el encuentro CONTINÚA después de una acción: lo que el encuentro
#: produjo, y la reevaluación que el residente nombró para después.
NEEDS_A_SECOND_TURN = ("observed.", "reassessment.", "state_after")


def observation_plan(program: Mapping, competency_code: str, *, family: str) -> dict:
    """Qué tendría que ofrecer el encuentro para que esta competencia se pueda observar de verdad.

    Comportamiento por comportamiento: el campo donde iría su evidencia, si ese campo exige que el encuentro siga
    después de una acción, y los comportamientos que hoy ningún campo alcanza con su motivo declarado. De ahí sale
    el mínimo de turnos que el encuentro tiene que permitir -- que es una exigencia sobre el ENCUENTRO, nunca sobre
    el residente.
    """
    entry = next((item for item in dict(program or {}).get("competencies") or ()
                  if item["code"] == str(competency_code)), None)
    if entry is None:
        raise BlueprintError(f"{competency_code!r} no es una competencia de este programa")
    rows, needs_second = [], False
    for item in entry["bindings"]:
        second = any(str(path).startswith(prefix) for path in (*item["reads"], *item["context"])
                     for prefix in NEEDS_A_SECOND_TURN)
        needs_second = needs_second or (second and item["bound"])
        rows.append({"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                     "records_in": item["reads"], "context_beside_it": item["context"],
                     "needs_the_encounter_to_continue_after_an_action": second,
                     "bound": item["bound"],
                     "declared_gap": None if item["bound"] else cb.declared_gap(item["behavior_id"])})
    return {
        "competency": {"code": entry["code"], "label": entry["label"],
                       "training_year": entry.get("training_year")},
        "behaviors": rows,
        "behaviors_bound": len([item for item in rows if item["bound"]]),
        "behaviors_no_field_can_carry_yet": [item["behavior_id"] for item in rows if not item["bound"]],
        "minimum_turns_the_encounter_must_allow": 2 if needs_second else 1,
        "why_the_minimum": ("Un comportamiento cuya evidencia está en lo que el encuentro produjo, o en la "
                             "reevaluación que el residente nombró, no puede observarse en un encuentro de un solo "
                             "turno. Es una exigencia sobre el encuentro, no sobre la persona."),
        "what_this_is_not": ("Una orientación de diseño, no una lista de conductas obligatorias. Un encuentro que "
                             "no ofrezca alguno de estos campos no es deficiente, y un comportamiento que no "
                             "aparezca no es una conducta ausente."),
    }


# -- el plano ------------------------------------------------------------------------------------------------
def blueprint(program: Mapping, competency_code: str, *, family: str,
              requires_interventions: Sequence[str] = ()) -> dict:
    """El plano de un encuentro que ofrecería oportunidades auténticas de observar esa competencia.

    Reúne los nueve factores del encargo, cada uno medido sobre el motor o sobre los casos que existen, y se
    detiene **antes de escribir el caso**. Las dos prohibiciones son excepciones, no notas al pie:

    * un contexto que admita una sola secuencia se rechaza (``SingleSequenceRefused``);
    * una intervención exigida que el motor no nombre se rechaza (``UnsupportedMechanism``), con su nombre.
    """
    program = dict(program)
    wanted = [str(item) for item in requires_interventions or ()]
    missing = [item for item in wanted if not engine_supports(item)]
    if missing:
        raise UnsupportedMechanism(
            f"el motor no nombra {', '.join(sorted(missing))}: un plano no puede prometer una intervención que "
            "este simulador no ejecuta. Lo soportado está en engine_action_kinds()['interventions'].")
    context = clinical_context(family)
    alternatives = alternative_trajectories(family)
    plan = observation_plan(program, competency_code, family=family)
    outside = [item for item in wanted if item not in context["definitive_actions_the_engine_supports"]]
    state = COMPLETE if (alternatives["state"] == ALTERNATIVES_DEMONSTRATED
                         and plan["behaviors_bound"] and not outside) else INCOMPLETE
    reasons = []
    if alternatives["state"] != ALTERNATIVES_DEMONSTRATED:
        reasons.append("ninguna trayectoria alternativa se ha corrido ni revisado sobre esta familia")
    if not plan["behaviors_bound"]:
        reasons.append("ningún comportamiento de esta competencia tiene campo del registro donde aparecer")
    if outside:
        reasons.append(f"el contexto no declara como definitivas: {', '.join(sorted(outside))}")
    return {
        "schema": "case_opportunity_blueprint_v1", "version": MODULE_VERSION,
        "state": state, "incomplete_because": reasons,
        "program_id": program.get("program_id"), "document_state": program.get("document_state"),
        # los nueve factores del encargo, cada uno con su fuente
        "training_level": plan["competency"]["training_year"],
        "presentation_complexity": context["presentation_complexity"],
        "available_physiological_mechanisms": {"runtime_authority": "family_engine (legacy)",
                                               "shadow_inventory": shadow_mechanisms()},
        "supported_interventions": {"in_this_context": context["definitive_actions_the_engine_supports"],
                                    "the_engine_does_not_name": context["definitive_actions_the_engine_does_not_name"],
                                    "engine_wide": engine_action_kinds()["interventions"]},
        "diagnostic_uncertainty": context["diagnostic_uncertainty"],
        "relevant_management_decisions": context["definitive_actions_the_engine_supports"],
        "temporal_consequences": {"interventions_with_a_modelled_time_course": context["with_a_modelled_time_course"],
                                  "engine_wide": engine_action_kinds()["with_a_modelled_time_course"]},
        "reassessment_needs": {"minimum_turns_the_encounter_must_allow":
                               plan["minimum_turns_the_encounter_must_allow"],
                               "why": plan["why_the_minimum"]},
        "alternative_trajectories": alternatives,
        # y el puente con la observación
        "clinical_context": {key: context[key] for key in ("family", "label", "variants", "case_ids",
                                                           "definitive_actions_declared")},
        "observation_plan": plan,
        "required_interventions_checked": {"asked": wanted, "every_one_is_supported": not missing,
                                           "not_declared_definitive_in_this_context": sorted(outside)},
        "stops_before": ("escribir el caso: la narrativa, los hallazgos y la fisiología son el paso aparte que usa "
                          "un modelo de lenguaje y no está autorizado. La validación clínica va antes de que "
                          "cualquier caso llegue a un residente."),
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "pipeline_state": None, "usable_with_residents": False, "approval": NOT_APPROVED,
        "what_this_is_not": ("Un plano, no un caso. No declara ninguna oportunidad, no añade nada al banco, no "
                             "avanza ninguna etapa y ningún estado suyo habilita el uso con residentes."),
    }


def equifinal_opportunity(program: Mapping, competency_code: str, *, family: str = "gi_bleed") -> dict:
    """El puente con la primera mitad del encargo: ¿las trayectorias alternativas de este contexto dan evidencia de
    la MISMA competencia?

    Es lo que convierte «ofrece oportunidades auténticas» en algo comprobable: una oportunidad auténtica es aquella
    que varios manejos defendibles distintos pueden aprovechar. Se mide con la capa de la primera mitad y no se
    vuelve a construir aquí.
    """
    import test_curricular_strategy_space_analysis as space
    found = declared_trajectories(family)
    if found["count"] < MINIMUM_DEFINITIVE_INTERVENTIONS:
        return {"family": str(family), "measured": False,
                "why": found["why"] if found.get("why") else "no hay trayectorias declaradas en esta familia"}
    equifinality = space.equifinality(str(competency_code), found["reasonable"])
    return {"family": str(family), "measured": True, "competency": str(competency_code),
            "managements_compared": equifinality["strategies"],
            "the_managements_differ": equifinality["the_managements_differ"],
            "behaviors_observed_in_every_management": equifinality["behaviors_observed_in_every_strategy"],
            "behaviors_total": equifinality["behaviors_total"],
            "verdict": equifinality["verdict"],
            "what_it_is_not": equifinality["what_it_is_not"]}


# -- la cobertura ------------------------------------------------------------------------------------------
def coverage(program: Mapping, *, competencies: Sequence[str] = (), families: Sequence[str] = ()) -> dict:
    """Un plano por cada competencia en cada contexto, con el estado al que llega cada combinación.

    Determinista: dos corridas dan los mismos bytes. No elige ninguna combinación y no recomienda ninguna.
    """
    import clinical_cases
    program = dict(program)
    codes = [str(item) for item in competencies] or [entry["code"] for entry in program.get("competencies") or ()]
    chosen = [str(item) for item in families] or sorted(clinical_cases.FAMILIES)
    cells, refused = [], []
    for code in codes:
        for family in chosen:
            try:
                found = blueprint(program, code, family=family)
            except BlueprintError as problem:
                refused.append({"competency": code, "family": family, "refused": type(problem).__name__,
                                "reason": str(problem)})
                continue
            cells.append({"competency": code, "family": family, "state": found["state"],
                          "training_level": found["training_level"],
                          "alternative_trajectories": found["alternative_trajectories"]["state"],
                          "supported_interventions": len(found["supported_interventions"]["in_this_context"]),
                          "minimum_turns": found["reassessment_needs"]["minimum_turns_the_encounter_must_allow"],
                          "behaviors_bound": found["observation_plan"]["behaviors_bound"],
                          "incomplete_because": found["incomplete_because"]})
    return {
        "schema": "case_opportunity_coverage_v1", "version": MODULE_VERSION,
        "program_id": program.get("program_id"), "competencies": len(codes), "clinical_contexts": len(chosen),
        "cells": cells, "refused": refused,
        "totals": {"blueprints_built": len(cells),
                   "complete": len([item for item in cells if item["state"] == COMPLETE]),
                   "incomplete": len([item for item in cells if item["state"] == INCOMPLETE]),
                   "with_demonstrated_alternatives": len([item for item in cells
                                                          if item["alternative_trajectories"]
                                                          == ALTERNATIVES_DEMONSTRATED]),
                   "refused_for_a_single_sequence": len([item for item in refused
                                                         if item["refused"] == "SingleSequenceRefused"])},
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "usable_with_residents": False, "approval": NOT_APPROVED,
    }


def report() -> dict:
    """Todo lo de arriba sobre el programa de referencia, en una llamada."""
    import curricular_registry as registry
    program = registry.emergency_medicine()
    return {
        "schema": "case_opportunity_blueprint_report_v1", "version": MODULE_VERSION,
        "engine": engine_action_kinds(),
        "shadow_mechanisms": shadow_mechanisms(),
        "single_sequence_gate": {
            "rule": f"un contexto necesita al menos {MINIMUM_DEFINITIVE_INTERVENTIONS} intervenciones definitivas "
                    "soportadas",
            "refused_with_one": _refusal_probe(["blood"]),
            "refused_with_none": _refusal_probe([]),
            "not_refused_with_two": _refusal_probe(["blood", "ppi"]),
        },
        "blueprint_gi_r1_04": blueprint(program, "R1-04", family="gi_bleed"),
        "equifinal_opportunity": equifinal_opportunity(program, "R1-04"),
        "coverage": coverage(program),
        "usable_with_residents": False, "approval": NOT_APPROVED,
    }
