"""D2: la ventilación bajo la vía ácido-base, medida contra la que respondía al lactato.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase3_acid_base_ventilation.py``.

LAS TRES PREGUNTAS que el encargo puso, y nada más:

  1. ¿la ventilación responde a un MECANISMO y no a una concentración de lactato?
  2. ¿qué pasa con la trayectoria tratada, que antes subía de 26 a 36,5?
  3. ¿qué queda del TECHO METABÓLICO después de integrar el mecanismo? (se evalúa DESPUÉS, como se pidió)

Las dos configuraciones que se comparan, sobre el MISMO estado de llegada (el déficit de volumen de D0 en su punto
medio) y el MISMO curso, para que lo que cambie sea la vía y nada más:

    LACTATE     la vía de hoy: el impulso metabólico es función del lactato
    ACID_BASE   P2K-2: carga ácida con dinámica propia, impulso leído de ella, FR desde la intrínseca y el impulso
"""
from __future__ import annotations

import dataclasses
from typing import Mapping

import test_gi_acid_base_candidate as acid
import test_gi_arrival_severity_survey as survey
import test_gi_integral_regeneration as regen
import test_gi_volume_deficit as d0

CASES = d0.CASES
PATHWAYS = ("LACTATE", "ACID_BASE")
COURSES = ("untreated", "crystalloid", "transfusion", "combined")
MINUTES = (0, 15, 30, 60, 90, 120)
POSITION = "midpoint"
#: Lo que cada vía dice que lee, para que la comparación nombre su hipótesis.
READS = {"LACTATE": "the lactate concentration, through rr_per_lactate / rr_metabolic_max / the drive threshold",
         "ACID_BASE": "a metabolic acid burden with its own production and clearance; no RR term reads the lactate"}
#: El techo de hoy y el que pasa a mandar cuando el mecanismo entra. Se miden los dos, DESPUÉS de integrarlo.
CEILINGS = {"LACTATE": "rr_metabolic_max", "ACID_BASE": "rr_drive_saturation"}
CEILING_SWEEP = {"rr_metabolic_max": (10.0, 20.0, 30.0, 45.0),
                 "rr_drive_saturation": (10.0, 20.0, 30.0, 45.0)}


class NotPartOfThisStudy(Exception):
    """Una vía, un caso o un curso que este estudio no corre. Falla cerrado."""


def setup(case_id: str, pathway: str, **profile_changes):
    """Las anclas y el perfil de una vía. La llegada es la misma en las dos: sólo cambia qué lee la ventilación."""
    if pathway not in PATHWAYS:
        raise NotPartOfThisStudy(f"{pathway!r} is not one of the two pathways this study compares")
    anchors = d0.anchors_for(case_id, POSITION)
    profile = regen.profile()
    if pathway == "ACID_BASE":
        anchors = acid.with_respiratory_inputs(anchors, case_id)
        profile = acid.with_acid_base(profile)
    if profile_changes:
        profile = dataclasses.replace(profile, **profile_changes)
    return anchors, profile


def series(case_id: str, pathway: str, course: str, **profile_changes) -> list:
    """La frecuencia respiratoria y el lactato minuto a minuto, con lo que la vía hace visible al lado."""
    if course not in COURSES:
        raise NotPartOfThisStudy(f"{course!r} is not one of the courses this study runs")
    core, _, _, _ = survey._core()
    anchors, profile = setup(case_id, pathway, **profile_changes)
    trajectory = core.run(anchors, regen.course(case_id, course), survey.HORIZON_MIN, profile)
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = []
    for minute in MINUTES:
        row = rows[minute]
        item = {"minute": minute, "respiratory_rate": round(float(row.respiratory_rate), 2),
                "lactate": round(float(row.lactate), 3)}
        if pathway == "ACID_BASE":
            # Lo que la vía nueva hace visible y la de hoy no tiene: carga, bicarbonato, PaCO2 y pH.
            from clinical_core.derived import respiration
            breath = respiration(trajectory.states[minute], anchors, profile)
            item.update({"acid_burden": round(float(breath.acid_burden), 3),
                         "bicarbonate": round(float(breath.bicarbonate), 2),
                         "paco2": None if breath.paco2 is None else round(float(breath.paco2), 1),
                         "ph": None if breath.ph is None else round(float(breath.ph), 3)})
        out.append(item)
    return out


#: Lo que la vía respiratoria NO debe mover: sin la mecánica respiratoria (fuera por D3) la ventilación no
#: retroalimenta la hemodinámica, y hay que comprobarlo en vez de suponerlo.
UNTOUCHED = ("map", "output_rel", "delivery_rel", "monitor_rate_bpm", "lactate", "crt_s")


def untouched(case_id: str, course: str = "transfusion") -> dict:
    """Las variables que la vía respiratoria no debe mover, en las dos vías, minuto a minuto."""
    core, _, _, _ = survey._core()
    out: dict = {"case_id": case_id, "course": course, "pathways": {}}
    for pathway in PATHWAYS:
        anchors, profile = setup(case_id, pathway)
        trajectory = core.run(anchors, regen.course(case_id, course), survey.HORIZON_MIN, profile)
        rows = {int(row.minute): row for row in trajectory.derived()}
        out["pathways"][pathway] = [{"minute": minute,
                                     **{name: round(float(getattr(rows[minute], name)), 4) for name in UNTOUCHED}}
                                    for minute in MINUTES]
    same = out["pathways"]["LACTATE"] == out["pathways"]["ACID_BASE"]
    out["identical"] = same
    out["says"] = ("without the respiratory mechanics the ventilation feeds nothing back: the haemodynamics are the "
                   "same in both pathways" if same else "the ventilation moved something it should not have")
    return out


def comparison(case_id: str) -> dict:
    """Las dos vías sobre los cuatro cursos, con lo que separa al tratado del no tratado en cada una."""
    out: dict = {"case_id": case_id, "pathways": {}}
    for pathway in PATHWAYS:
        courses = {course: series(case_id, pathway, course) for course in COURSES}
        untreated, treated = courses["untreated"][-1], courses["transfusion"][-1]
        out["pathways"][pathway] = {
            "reads": READS[pathway], "courses": courses,
            "arrival_rr": courses["untreated"][0]["respiratory_rate"],
            "untreated_rr_at_120": untreated["respiratory_rate"],
            "treated_rr_at_120": treated["respiratory_rate"],
            # Lo que el defecto medía: cuánto separa la FR al tratado del no tratado, y hacia dónde va el tratado
            "separation_rr": round(untreated["respiratory_rate"] - treated["respiratory_rate"], 2),
            "treated_rr_change_from_arrival": round(treated["respiratory_rate"]
                                                    - courses["transfusion"][0]["respiratory_rate"], 2),
            "lactate_spread": round(untreated["lactate"] - treated["lactate"], 3)}
    return out


def ceiling_after_the_mechanism(case_id: str) -> dict:
    """La tercera pregunta, y se responde DESPUÉS de integrar: ¿qué techo manda ahora?

    Se barre el techo de cada vía sobre la FR a los 120 minutos del curso tratado. Un techo que no mueve la FR en
    una vía deja de ser una palanca de esa vía, y eso es un resultado, no una ausencia de resultado.
    """
    out: dict = {"case_id": case_id, "swept": {}}
    for pathway in PATHWAYS:
        name = CEILINGS[pathway]
        rows = []
        for value in CEILING_SWEEP[name]:
            rate = series(case_id, pathway, "transfusion", **{name: value})[-1]["respiratory_rate"]
            rows.append({"value": value, "treated_rr_at_120": rate})
        spread = round(max(r["treated_rr_at_120"] for r in rows) - min(r["treated_rr_at_120"] for r in rows), 2)
        out["swept"][pathway] = {"ceiling": name, "rows": rows, "spread_rr": spread,
                                 "still_a_lever": spread > 0.5}
        # Y el cruce que importa: el techo de la vía VIEJA, barrido con la vía NUEVA encendida.
        if pathway == "ACID_BASE":
            cross = []
            for value in CEILING_SWEEP["rr_metabolic_max"]:
                rate = series(case_id, "ACID_BASE", "transfusion", rr_metabolic_max=value)[-1]["respiratory_rate"]
                cross.append({"value": value, "treated_rr_at_120": rate})
            spread = round(max(r["treated_rr_at_120"] for r in cross) - min(r["treated_rr_at_120"] for r in cross), 2)
            out["swept"]["ACID_BASE_with_the_old_ceiling"] = {
                "ceiling": "rr_metabolic_max", "rows": cross, "spread_rr": spread, "still_a_lever": spread > 0.5,
                "says": "the old metabolic cap, swept with the mechanism on: if it moves nothing it is retired in fact"}
    return out


def findings() -> dict:
    return {"study": "GI_ACID_BASE_VENTILATION_D2", "candidate": acid.statement(),
            "arrival_position_of_the_volume_deficit": POSITION,
            "comparison": {case: comparison(case) for case in CASES},
            "ceiling_after_the_mechanism": {case: ceiling_after_the_mechanism(case) for case in CASES},
            "untouched": {case: untouched(case) for case in CASES},
            "not_claimed": acid.statement()["not_claimed"]}
