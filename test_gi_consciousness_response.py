"""D4: la consciencia común bajo deterioro, reanimación y soporte vasopresor.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase3_consciousness_response.py``.

LAS TRES CONDICIONES que el encargo nombró, cada una como un curso que ya existe:

    DETERIORO    `untreated`: la hemorragia sigue y nadie hace nada
    REANIMACIÓN  `transfusion`: dos unidades de glóbulos rojos
    VASOPRESOR   `vasopressor`: norepinefrina sola, sin volumen ni transporte

y, además, `combined`, que es la reanimación con el vasopresor encima.

LA CONFIGURACIÓN se arma sobre lo ya resuelto: el déficit de volumen de D0 en su punto medio y la vía ácido-base de
D2, para que la consciencia se lea sobre la fisiología reparada y no sobre la anterior.
"""
from __future__ import annotations

from typing import Mapping

import test_gi_acid_base_candidate as acid
import test_gi_consciousness_candidate as cons
import test_gi_arrival_severity_survey as survey
import test_gi_integral_regeneration as regen
import test_gi_volume_deficit as d0

CASES = d0.CASES
#: Las condiciones, con la pregunta que cada una responde.
CONDITIONS = {
    "untreated": "DETERIORO: ¿la consciencia se deteriora cuando la hemorragia sigue y nadie actúa?",
    "transfusion": "REANIMACIÓN: ¿la reanimación la preserva?",
    "vasopressor": "VASOPRESOR: ¿qué pasa con la consciencia cuando sube la presión y no la perfusión?",
    "combined": "REANIMACIÓN CON VASOPRESOR ENCIMA: ¿el vasopresor le quita lo ganado?",
}
MINUTES = (0, 15, 30, 45, 60, 90, 120)
POSITION = d0.POSITION if hasattr(d0, "POSITION") else "midpoint"


class NotPartOfThisStudy(Exception):
    """Una condición o un caso que este estudio no corre. Falla cerrado."""


def profile(*, consciousness: bool = True, tone: bool = True, acid_base: bool = True):
    """El perfil del estudio: el comprometido de la familia más lo que se le declare, en ese orden.

    Se parte del perfil comprometido y no de la copia con soporte de tono, porque esa copia la construye un
    adaptador que rechaza a propósito la Enmienda 2 (``test_gi_consciousness_candidate.OPENS``). El campo del tono se declara
    aquí, con el valor de la instantánea ratificada.
    """
    import runtime_shadow_families as rsf
    made = rsf.ADAPTERS["gi_bleed"].profile("upper")  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680
    if consciousness:
        made = cons.with_consciousness(made)
    if tone:
        made = cons.with_tone(made)
    if acid_base:
        made = acid.with_acid_base(made)
    return made


def anchors_for(case_id: str):
    """Las anclas de lo ya resuelto: el déficit de volumen de D0 y los insumos respiratorios de D2."""
    return acid.with_respiratory_inputs(d0.anchors_for(case_id, POSITION), case_id)


def series(case_id: str, condition: str, **profile_flags) -> list:
    """La consciencia y la presión minuto a minuto: las dos juntas, porque la comparación entre ellas es el punto."""
    if condition not in CONDITIONS:
        raise NotPartOfThisStudy(f"{condition!r} is not one of the conditions this study runs")
    core, _, _, _ = survey._core()
    trajectory = core.run(anchors_for(case_id), regen.course(case_id, condition), survey.HORIZON_MIN,
                          profile(**profile_flags))
    rows = {int(row.minute): row for row in trajectory.derived()}
    return [{"minute": minute, "consciousness_level": int(rows[minute].consciousness_level),
             "map": round(float(rows[minute].map), 1), "delivery_rel": round(float(rows[minute].delivery_rel), 4),
             "debt": round(float(trajectory.states[minute].D), 2)} for minute in MINUTES]


def reading(case_id: str, condition: str) -> dict:
    rows = series(case_id, condition)
    worst = max(row["consciousness_level"] for row in rows)
    return {"case_id": case_id, "condition": condition, "asks": CONDITIONS[condition], "rows": rows,
            "arrival_level": rows[0]["consciousness_level"], "level_at_120": rows[-1]["consciousness_level"],
            "worst_level": worst, "moved": worst != rows[0]["consciousness_level"],
            "map_at_120": rows[-1]["map"]}


def the_vasopressor_paradox(case_id: str) -> dict:
    """El cruce que importa: el vasopresor sube la presión respecto de no hacer nada y la consciencia EMPEORA.

    No se mide la dirección sola: se mide cuánta presión gana y cuántos niveles pierde, porque es la magnitud la
    que dice si el modelo enseña algo o sólo se mueve.
    """
    untreated = reading(case_id, "untreated")
    alone = reading(case_id, "vasopressor")
    return {"case_id": case_id,
            "map_gain_against_untreated": round(alone["map_at_120"] - untreated["map_at_120"], 1),
            "consciousness_cost_against_untreated": alone["level_at_120"] - untreated["level_at_120"],
            "untreated_level_at_120": untreated["level_at_120"], "vasopressor_level_at_120": alone["level_at_120"],
            "holds": (alone["map_at_120"] > untreated["map_at_120"]
                      and alone["level_at_120"] > untreated["level_at_120"])}


def the_pressure_is_untouched(case_id: str, condition: str = "untreated") -> dict:
    """Declarar la consciencia no debe mover la hemodinámica: se comprueba, no se supone."""
    with_it = [{k: v for k, v in row.items() if k != "consciousness_level"}
               for row in series(case_id, condition)]
    without = [{k: v for k, v in row.items() if k != "consciousness_level"}
               for row in series(case_id, condition, consciousness=False)]
    return {"case_id": case_id, "condition": condition, "identical": with_it == without}


def findings() -> dict:
    return {"study": "GI_CONSCIOUSNESS_RESPONSE_D4", "candidate": cons.statement(),
            "conditions": {case: {condition: reading(case, condition) for condition in CONDITIONS}
                           for case in CASES},
            "vasopressor_paradox": {case: the_vasopressor_paradox(case) for case in CASES},
            "pressure_untouched": {case: the_pressure_is_untouched(case) for case in CASES},
            "not_claimed": cons.statement()["not_claimed"]}
