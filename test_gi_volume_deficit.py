"""D0 y D5 juntos: el déficit de volumen declarado, y lo que arregla.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase3_volume_deficit.py``.

EL DEFECTO. La capa 2 del estado de llegada —pérdida sanguínea y déficit de volumen— sólo tenía hemoglobina. El
núcleo tiene `preload_fraction` y `reference_preload_fraction`, la familia GI les declara banda candidata desde
`gi_reference`, y la instantánea V1 no declaraba ninguna de las dos. Consecuencia medida: el curso sin tratar
apenas se deterioraba, un litro de cristaloide era prácticamente inerte (−0,8 de 165 puntos de deuda) y el
vasopresor le restaba 12,1 puntos de deuda a la transfusión.

QUÉ HACE ESTO. Declara las dos, por POSICIÓN de la banda que la propia familia publica, y mide. No inventa
ninguna constante, no toca `clinical_core/` y no elige por gusto: el punto se elige por los criterios de abajo.

LOS DOS CAMPOS NO HACEN LO MISMO, y es importante no confundirlos:

  * `preload_fraction` entra en la DINÁMICA: es la posición del paciente en la curva de precarga de llegada;
  * `reference_preload_fraction` NO entra en la dinámica, y no es un olvido: es la referencia euvolémica con la
    que `clinical_core.derived.arrival_volume_deficit` expresa el déficit en MILILITROS. Sin ella el déficit
    existe y no se puede decir en mL.
"""
from __future__ import annotations

import dataclasses
from typing import Mapping

import runtime_arrival_snapshot as snapshot
import test_gi_arrival_severity_survey as survey
import test_gi_arrival_snapshot_compare as compare
import test_gi_integral_regeneration as regen

CASES = snapshot.CASES
#: Las posiciones que se comparan. ``None`` es V1: sin declarar, que es el defecto.
POSITIONS = (None, "lower", "midpoint", "upper")
#: Las clases de intervención que importan para D5, y por qué cada una.
CLASSES = {"untreated": "¿se deteriora el que no recibe nada?",
           "crystalloid": "¿el litro de salino deja de ser inerte?",
           "transfusion": "¿la transfusión sigue siendo la que revierte la deuda?",
           "vasopressor": "¿el vasopresor SOLO empeora más cuanto más hipovolémico está el paciente?",
           "combined": "¿cuánto le resta el vasopresor a la transfusión, y de qué depende?"}
HORIZON = survey.HORIZON_MIN
VARIABLES = ("map", "output_rel", "delivery_rel", "hr", "lactate", "crt_s")


class NotPartOfThisStudy(Exception):
    """Un caso o una posición que este estudio no corre. Falla cerrado."""


def anchors_for(case_id: str, position):
    """Las anclas del caso con el déficit de volumen en la posición pedida, o sin declararlo (V1)."""
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} is not one of the two haemorrhage cases")
    if position not in POSITIONS:
        raise NotPartOfThisStudy(f"{position!r} is not one of the band positions this study walks")
    _, _, gi_reference, _ = survey._core()
    values = {name: compare._point(case_id, name, value)
              for name, value in snapshot.severity_of(case_id).items()}
    if position is not None:
        for name in snapshot.VOLUME_FIELDS:
            values[name] = compare._point(case_id, name, position)
    anchors = gi_reference.candidate_anchors(case_id, values)
    return dataclasses.replace(anchors, chronotropic_reserve_bpm=snapshot.reserve_of(case_id))


def millilitres_of_deficit(case_id: str, position) -> float | None:
    """El déficit en mL-equivalentes, que es lo que la referencia euvolémica permite decir. ``None`` sin ella."""
    from clinical_core.derived import arrival_volume_deficit
    return arrival_volume_deficit(anchors_for(case_id, position))


def reading(case_id: str, position, course: str) -> dict:
    """La llegada y los 120 minutos de un curso, con el déficit en esa posición."""
    if course not in CLASSES:
        raise NotPartOfThisStudy(f"{course!r} is not one of the classes this study runs")
    core, _, _, _ = survey._core()
    trajectory = core.run(anchors_for(case_id, position), regen.course(case_id, course), HORIZON, regen.profile())
    rows = {int(row.minute): row for row in trajectory.derived()}
    def at(minute):
        row = rows[minute]
        return {"map": round(float(row.map), 1), "output_rel": round(float(row.output_rel), 4),
                "delivery_rel": round(float(row.delivery_rel), 4), "hr": round(float(row.monitor_rate_bpm), 2),
                "lactate": round(float(row.lactate), 3), "crt_s": round(float(row.crt_s), 3),
                "debt": round(float(trajectory.states[minute].D), 2)}
    return {"case_id": case_id, "position": position, "course": course, "arrival": at(0), "at_120": at(HORIZON)}


#: Los criterios de aceptación, escritos antes de mirar los números y evaluados sobre ellos.
CRITERIA = {
    "arrival_unchanged": "la presentación de llegada no cambia: presión, gasto, entrega y frecuencia idénticas a V1",
    "untreated_deteriorates": "sin tratamiento la presión cae y el relleno capilar empeora respecto de la llegada",
    "crystalloid_is_not_inert": "un litro de salino baja la deuda al menos 5 puntos respecto del curso sin tratar",
    "treated_is_not_hypertensive": "con la fuente sin controlar, la PAM tratada no entra en rango hipertenso "
                                   "(≤100 transfundido, ≤110 con vasopresor) ni el relleno baja de 2 s",
    "transfusion_still_leads": "la transfusión sigue bajando la deuda más que el cristaloide",
}


def criteria_for(case_id: str, position) -> dict:
    """Cada criterio, con el número que lo cumple o lo incumple al lado. Nunca un veredicto sin su medida."""
    v1 = {course: reading(case_id, None, course) for course in CLASSES}
    here = {course: reading(case_id, position, course) for course in CLASSES}
    untreated, crystalloid = here["untreated"], here["crystalloid"]
    transfusion, combined = here["transfusion"], here["combined"]
    found = {
        "arrival_unchanged": (all(here[course]["arrival"][name] == v1[course]["arrival"][name]
                                  for course in CLASSES for name in VARIABLES),
                              {name: untreated["arrival"][name] for name in ("map", "output_rel", "hr")}),
        "untreated_deteriorates": (untreated["at_120"]["map"] < untreated["arrival"]["map"]
                                   and untreated["at_120"]["crt_s"] > untreated["arrival"]["crt_s"],
                                   {"map": untreated["at_120"]["map"] - untreated["arrival"]["map"],
                                    "crt_s": round(untreated["at_120"]["crt_s"] - untreated["arrival"]["crt_s"], 3)}),
        "crystalloid_is_not_inert": (untreated["at_120"]["debt"] - crystalloid["at_120"]["debt"] >= 5.0,
                                     {"debt_against_untreated":
                                      round(crystalloid["at_120"]["debt"] - untreated["at_120"]["debt"], 2)}),
        "treated_is_not_hypertensive": (transfusion["at_120"]["map"] <= 100.0 and combined["at_120"]["map"] <= 110.0
                                        and min(transfusion["at_120"]["crt_s"], combined["at_120"]["crt_s"]) >= 2.0,
                                        {"transfused_map": transfusion["at_120"]["map"],
                                         "combined_map": combined["at_120"]["map"],
                                         "lowest_crt_s": min(transfusion["at_120"]["crt_s"],
                                                             combined["at_120"]["crt_s"])}),
        "transfusion_still_leads": (transfusion["at_120"]["debt"] < crystalloid["at_120"]["debt"],
                                    {"transfused_debt": transfusion["at_120"]["debt"],
                                     "crystalloid_debt": crystalloid["at_120"]["debt"]}),
    }
    return {"case_id": case_id, "position": position,
            "criteria": {name: {"met": met, "measured": measured, "says": CRITERIA[name]}
                         for name, (met, measured) in found.items()},
            "all_met": all(met for met, _ in found.values())}


def vasopressor_cost(case_id: str, position) -> dict:
    """D5: cuánta deuda le CUESTA el vasopresor a la transfusión, en esta posición de volumen.

    La pregunta de D5 no es si cuesta, sino **de qué depende**. Por eso se mide posición por posición en vez de
    declarar una relación universal.
    """
    untreated = reading(case_id, position, "untreated")["at_120"]
    alone = reading(case_id, position, "vasopressor")["at_120"]
    transfusion = reading(case_id, position, "transfusion")["at_120"]
    combined = reading(case_id, position, "combined")["at_120"]
    return {"case_id": case_id, "position": position,
            # (a) añadido SOBRE la reanimación: cuánto cuesta en deuda y cuánto gana en presión
            "debt_cost_of_adding_the_vasopressor": round(combined["debt"] - transfusion["debt"], 2),
            "map_gain_of_adding_the_vasopressor": round(combined["map"] - transfusion["map"], 1),
            "transfused_debt": transfusion["debt"], "combined_debt": combined["debt"],
            # (b) SOLO, contra no hacer nada: la enseñanza clásica, que debe empeorar con la hipovolemia
            "debt_cost_of_the_vasopressor_alone": round(alone["debt"] - untreated["debt"], 2),
            "map_gain_of_the_vasopressor_alone": round(alone["map"] - untreated["map"], 1),
            "crt_cost_of_the_vasopressor_alone": round(alone["crt_s"] - untreated["crt_s"], 3)}


def findings() -> dict:
    return {
        "study": "GI_VOLUME_DEFICIT_D0_D5",
        "snapshot": snapshot.SNAPSHOT_ID_V2, "supersedes": snapshot.SUPERSEDES,
        "chosen": {case: snapshot.volume_of(case) for case in CASES},
        "selection_rule": snapshot.V2_SELECTION_RULE, "rejected": dict(snapshot.V2_REJECTED),
        "millilitres_of_deficit": {case: {str(position): millilitres_of_deficit(case, position)
                                          for position in POSITIONS} for case in CASES},
        "criteria": {case: {str(position): criteria_for(case, position) for position in POSITIONS}
                     for case in CASES},
        "vasopressor_cost": {case: {str(position): vasopressor_cost(case, position) for position in POSITIONS}
                             for case in CASES},
        "not_claimed": ("no clinical calibration, no approved parameter, no authority and no resident-visible "
                        "change: the band positions are the family's own published candidates"),
    }
