"""D2: por qué la frecuencia respiratoria va de 26 a 36,5 y de 24 a 33,4, descompuesta en sus términos.

Herramienta, no archivo de pruebas: alcanza el núcleo común, así que se llama ``test_`` para quedar fuera de todo
grafo de alcanzabilidad del runtime. Sus aserciones viven en ``test_phase3_respiratory_decomposition.py``.

LA PREGUNTA. Con la severidad de llegada declarada, la FR del curso TRATADO sube de 26 a 36,47 (varón) y de 24 a
33,38 (mujer) a la vez que el lactato sube. ¿Es una consecuencia plausible del sangrado que sigue, o una
limitación del mecanismo modelado? La única forma honesta de responder es **separar los términos** y medir cuánto
aporta cada uno, porque el núcleo los tiene separados por construcción.

LA ESTRUCTURA QUE EL NÚCLEO DECLARA (``derived.respiratory_rate``), leída y no reescrita aquí:

    impulso_metabólico(L) = techo · (1 − exp(−ganancia · max(0, L − umbral) / techo))
    reparto               = min(impulso_metabólico(L_llegada), max(0, FR_llegada − piso_ventilatorio))
    ventilatorio          = (FR_llegada − reparto) · (1 + max(0, W))
    metabólico            = reparto + (impulso_ahora − impulso_llegada)      si impulso_ahora ≥ impulso_llegada
    FR                    = min(FR_máxima, (1 + min(0, W)) · (ventilatorio + metabólico))

Los tres términos que D2 pide distinguir son exactamente ésos: el **impulso ventilatorio basal**
(``ventilatorio``), el **componente metabólico** (``metabólico``) y los **otros estímulos** (``W``: carga o
depresión del impulso por enfermedad respiratoria, opioide o sistema nervioso central).
"""
from __future__ import annotations

import dataclasses
import math
from typing import Any, Mapping

import test_gi_arrival_severity_survey as survey
import test_gi_arrival_snapshot_compare as compare

CASES = compare.CASES
COURSES = compare.COURSES
MINUTES = compare.MINUTES


def parameters() -> dict:
    """Los cuatro parámetros del término metabólico, y el estado de los otros estímulos, leídos del perfil vivo."""
    p = survey.profile()
    return {"rr_per_lactate": float(p.rr_per_lactate), "rr_metabolic_max": float(p.rr_metabolic_max),
            "rr_ventilatory_floor": float(p.rr_ventilatory_floor), "rr_max": float(p.rr_max),
            "lactate_drive_threshold_mmol_l": float(p.lactate_drive_threshold_mmol_l),
            "respiratory_quotient": p.respiratory_quotient,
            "respiratory_mechanics": bool(p.respiratory_mechanics),
            "distress_to_respiratory_drive_gain": p.distress_to_respiratory_drive_gain}


def metabolic_drive(lactate: float, *, gain: float | None = None, cap: float | None = None,
                    threshold: float | None = None) -> float:
    """El impulso metabólico del núcleo, con sus propios parámetros salvo que se pidan otros (sensibilidad)."""
    p = parameters()
    gain = p["rr_per_lactate"] if gain is None else gain
    cap = p["rr_metabolic_max"] if cap is None else cap
    threshold = p["lactate_drive_threshold_mmol_l"] if threshold is None else threshold
    excess = max(0.0, float(lactate) - threshold)
    return cap * (1.0 - math.exp(-gain * excess / cap))


def decompose(case_id: str, course: str, *, declared: bool) -> list:
    """Los tres términos, minuto a minuto, recalculados con la misma estructura que el núcleo usa."""
    p = parameters()
    anchors = compare.anchors_for(case_id, declared=declared)
    arrival_rr, arrival_lactate = float(anchors.respiratory_rate), float(anchors.lactate)
    arrival_metabolic = metabolic_drive(arrival_lactate)
    share = min(arrival_metabolic, max(0.0, arrival_rr - p["rr_ventilatory_floor"]))
    ventilatory = arrival_rr - share                     # W = 0 en esta familia: ni carga ni depresión del impulso
    out = []
    for row in compare.series(case_id, course, declared=declared):
        now = metabolic_drive(row["lactate"])
        metabolic = share + (now - arrival_metabolic) if now >= arrival_metabolic else share * now / arrival_metabolic
        out.append({"minute": row["minute"], "lactate": row["lactate"], "rr_reported_by_the_core": row["respiratory_rate"],
                    "ventilatory": round(ventilatory, 3), "metabolic": round(metabolic, 3),
                    "other_stimuli_W": 0.0, "rr_rebuilt": round(ventilatory + metabolic, 2),
                    "metabolic_share_of_rr": round(metabolic / max(1e-9, ventilatory + metabolic), 4),
                    "saturation_of_the_metabolic_cap": round(now / p["rr_metabolic_max"], 4)})
    return out


def arrival_attribution(case_id: str, *, declared: bool) -> dict:
    """Cuánto de la FR DE LLEGADA el modelo atribuye al lactato, que es una afirmación que el caso nunca hizo."""
    p = parameters()
    anchors = compare.anchors_for(case_id, declared=declared)
    arrival_rr, arrival_lactate = float(anchors.respiratory_rate), float(anchors.lactate)
    arrival_metabolic = metabolic_drive(arrival_lactate)
    share = min(arrival_metabolic, max(0.0, arrival_rr - p["rr_ventilatory_floor"]))
    return {"case_id": case_id, "arrival_rr": arrival_rr, "arrival_lactate": arrival_lactate,
            "metabolic_drive_the_arrival_lactate_explains": round(arrival_metabolic, 3),
            "attributed_to_lactate": round(share, 3), "left_as_ventilatory": round(arrival_rr - share, 3),
            "capped_by_the_floor": bool(arrival_metabolic > arrival_rr - p["rr_ventilatory_floor"]),
            "floor": p["rr_ventilatory_floor"]}


#: Variaciones razonables de cada parámetro, para la sensibilidad. No se elige ninguna: se mide el efecto.
SENSITIVITY = {
    "rr_per_lactate": (3.0, 6.0, 9.0, 12.0, 18.0),
    "rr_metabolic_max": (10.0, 15.0, 20.0, 25.0, 30.0),
    "lactate_drive_threshold_mmol_l": (2.0, 2.5, 3.0, 4.0, 5.0),
}


def sensitivity(case_id: str, course: str = "volume_and_blood") -> dict:
    """La FR final con cada variación de cada parámetro, con TODO lo demás igual. Mide; no ajusta."""
    p = parameters()
    anchors = compare.anchors_for(case_id, declared=True)
    arrival_rr, arrival_lactate = float(anchors.respiratory_rate), float(anchors.lactate)
    final_lactate = compare.series(case_id, course, declared=True)[-1]["lactate"]
    out: dict = {"case_id": case_id, "course": course, "arrival_rr": arrival_rr,
                 "final_lactate": final_lactate, "live": {}, "varied": {}}
    for name, points in SENSITIVITY.items():
        rows = []
        for value in points:
            kwargs = {"gain": value} if name == "rr_per_lactate" else (
                {"cap": value} if name == "rr_metabolic_max" else {"threshold": value})
            arrival_metabolic = metabolic_drive(arrival_lactate, **kwargs)
            share = min(arrival_metabolic, max(0.0, arrival_rr - p["rr_ventilatory_floor"]))
            now = metabolic_drive(final_lactate, **kwargs)
            metabolic = share + (now - arrival_metabolic) if now >= arrival_metabolic else share * now / arrival_metabolic
            rows.append({"value": value, "rr_at_120": round(arrival_rr - share + metabolic, 2),
                         "attributed_to_lactate_at_arrival": round(share, 2)})
        out["varied"][name] = rows
        out["live"][name] = p[name]
    return out


def findings() -> dict:
    """Todo lo que esta descomposición midió, con el veredicto que la evidencia sostiene."""
    return {
        "experiment": "GI_RESPIRATORY_DECOMPOSITION_D2",
        "parameters": parameters(),
        "arrival_attribution": {case: arrival_attribution(case, declared=True) for case in CASES},
        "decomposition": {case: {course: decompose(case, course, declared=True) for course in COURSES}
                          for case in CASES},
        "sensitivity": {case: sensitivity(case) for case in CASES},
        "what_drives_it": ("the metabolic term is a direct function of the LACTATE CONCENTRATION; the acid-base "
                           "path of this family is unset (respiratory_quotient is None), so no buffering and no "
                           "PaCO2 feedback stands between the lactate and the ventilation"),
    }
