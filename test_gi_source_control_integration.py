"""D6: el control de la fuente, integrado y medido, y la dependencia de las reglas logísticas heredadas.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase3_source_control_integration.py``.

LAS DOS PREGUNTAS del encargo, separadas a propósito:

  1. ¿la hemostasia MODIFICA la pérdida sanguínea y permite una recuperación fisiológica cuando las demás
     condiciones lo permiten? Se mide dando el contribuidor de hemostasia al núcleo directamente, en un minuto
     elegido, sobre la fisiología ya reparada (el déficit de volumen de D0 y la vía ácido-base de D2).
  2. ¿de qué depende que la hemostasia LLEGUE a ocurrir? Se mide corriendo el motor heredado, que es quien lo
     decide hoy, y leyendo su propia regla.

Por qué separadas: la primera es del núcleo común y la segunda es del motor heredado. Confundirlas es justamente
lo que escondía el hallazgo de que en la mujer de 72 años la endoscopia **nunca ocurre**.
"""
from __future__ import annotations

from typing import Mapping

import test_gi_acid_base_candidate as acid
import test_gi_consciousness_candidate as cons
import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_response as d4
import test_gi_integral_regeneration as regen
import test_gi_volume_deficit as d0

CASES = d0.CASES
HORIZON = 180
MINUTES = (0, 30, 60, 90, 120, 150, 180)
#: Los minutos de hemostasia que se comparan, y el curso base sobre el que se pone.
HAEMOSTASIS_MINUTES = (30, 60, 90, None)
BASE_COURSE = "transfusion"
#: La orden que pide el control definitivo por la vía que el residente tiene hoy.
CONSULT_ORDER = ("Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. "
                 "Consult gastroenterology for urgent endoscopy.")
#: La regla logística heredada, leída del motor y no escrita aquí.
LEGACY_RULE_FIELDS = ("endoscopy_after_consult_min", "endoscopy_retry_min", "endoscopy_min_sbp",
                      "endoscopy_min_hemoglobin", "bleeding_after_hemostasis")


class NotPartOfThisStudy(Exception):
    """Un caso o un minuto que este estudio no corre. Falla cerrado."""


# -- 1. el núcleo: ¿la hemostasia modifica la pérdida y permite recuperarse? -------------------------------------
def course_with_haemostasis(case_id: str, minute):
    """El curso base más el contribuidor de hemostasia del núcleo en ese minuto. ``None``: sin hemostasia."""
    if minute not in HAEMOSTASIS_MINUTES:
        raise NotPartOfThisStudy(f"{minute!r} is not one of the haemostasis minutes this study compares")
    base = tuple(regen.course(case_id, BASE_COURSE))
    if minute is None:
        return base
    from clinical_core.logistics import EndoscopicHemostasis
    return base + (EndoscopicHemostasis(id="study_endoscopy", completes_at_minute=int(minute)),)


def series(case_id: str, minute) -> list:
    """La trayectoria con la hemostasia en ese minuto, sobre la fisiología ya reparada."""
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} is not one of the two haemorrhage cases")
    core, _, _, _ = survey._core()
    trajectory = core.run(d4.anchors_for(case_id), course_with_haemostasis(case_id, minute), HORIZON, d4.profile())
    rows = {int(row.minute): row for row in trajectory.derived()}
    return [{"minute": m, "map": round(float(rows[m].map), 1), "hb": round(float(trajectory.states[m].hb), 4),
             "volume": round(float(trajectory.states[m].V), 4),
             "delivery_rel": round(float(rows[m].delivery_rel), 4), "debt": round(float(trajectory.states[m].D), 2),
             "lactate": round(float(rows[m].lactate), 3), "crt_s": round(float(rows[m].crt_s), 3),
             "respiratory_rate": round(float(rows[m].respiratory_rate), 2),
             "consciousness_level": int(rows[m].consciousness_level)} for m in MINUTES]


def recovery(case_id: str, minute) -> dict:
    """Lo que la hemostasia cambia: la pérdida de hemoglobina, y si el paciente se RECUPERA en vez de sólo frenar."""
    without = series(case_id, None)
    rows = series(case_id, minute)
    final, start = rows[-1], rows[0]
    # La pérdida después del minuto de la hemostasia, con y sin ella: eso es «modifica la pérdida sanguínea».
    # Se mide en LOS DOS canales por los que la pérdida puede salir: el volumen y la hemoglobina. Importa medir
    # los dos porque sólo uno se mueve, y cuál es el resultado.
    after = [row for row in rows if minute is not None and row["minute"] >= minute]
    after_without = [row for row in without if minute is not None and row["minute"] >= minute]
    def drop(series_rows, name):
        return None if not series_rows else round(series_rows[0][name] - series_rows[-1][name], 4)
    return {"case_id": case_id, "haemostasis_minute": minute, "rows": rows,
            "hb_loss_after_haemostasis": drop(after, "hb"),
            "hb_loss_without_haemostasis": drop(after_without, "hb"),
            "volume_loss_after_haemostasis": drop(after, "volume"),
            "volume_loss_without_haemostasis": drop(after_without, "volume"),
            "map_gain_against_no_haemostasis": round(rows[-1]["map"] - without[-1]["map"], 1),
            "debt_at_180": final["debt"], "debt_at_180_without": without[-1]["debt"],
            "map_at_180": final["map"], "map_at_180_without": without[-1]["map"],
            # «recuperación fisiológica»: la deuda por debajo de la de llegada y la presión por encima
            "debt_below_arrival": final["debt"] < start["debt"],
            "lactate_falling": final["lactate"] < max(row["lactate"] for row in rows),
            "consciousness_preserved": max(row["consciousness_level"] for row in rows) == 0}


# -- 2. el motor heredado: ¿de qué depende que la hemostasia LLEGUE a ocurrir? ------------------------------------
def legacy_rule() -> dict:
    """La regla tal como el motor heredado la declara. Se lee; no se cambia."""
    import family_engine
    rule = family_engine.GI_BLEED
    return {name: rule[name] for name in LEGACY_RULE_FIELDS}


def legacy_attempt(case_id: str, horizon: int = HORIZON) -> dict:
    """Qué hace el motor heredado con la MISMA orden de interconsulta, y por qué."""
    _, _, _, legacy_adapter = survey._core()
    run = legacy_adapter.run_legacy(case_id, {0: CONSULT_ORDER}, horizon)
    family = run.final_state["family_state"]
    rule = legacy_rule()
    at = family.get("endoscopy_at")
    snapshots = run.snapshots
    checks = []
    for minute in range(rule["endoscopy_after_consult_min"], min(horizon, len(snapshots) - 1) + 1,
                        rule["endoscopy_retry_min"]):
        row = snapshots[minute]
        checks.append({"minute": minute, "sbp": row.get("sbp"),
                       "hemoglobin": round(float(row.get("hemoglobin", 0.0)), 3),
                       "sbp_ok": row.get("sbp", 0) >= rule["endoscopy_min_sbp"],
                       "hb_ok": float(row.get("hemoglobin", 0.0)) >= rule["endoscopy_min_hemoglobin"]})
    return {"case_id": case_id, "order": CONSULT_ORDER, "rule": rule, "endoscopy_at": at,
            "happened": at is not None, "retry_at": family.get("endoscopy_retry_at"),
            "final_hemoglobin": round(float(family.get("hemoglobin", 0.0)), 3), "checks": checks,
            "contributors": [type(item).__name__
                             for item in legacy_adapter.contributors_from_legacy(run)]}


def the_dependence(case_id: str) -> dict:
    """La revisión que D6 pidió: de qué depende, con el número que lo decide."""
    attempt = legacy_attempt(case_id)
    rule = attempt["rule"]
    first = attempt["checks"][0] if attempt["checks"] else None
    margin = None if first is None else round(first["hemoglobin"] - rule["endoscopy_min_hemoglobin"], 3)
    return {"case_id": case_id, "happened": attempt["happened"], "endoscopy_at": attempt["endoscopy_at"],
            "first_check": first, "haemoglobin_margin_at_the_first_check": margin,
            "decided_by": ("the legacy engine's own SBP and haemoglobin at a 15-minute re-check, never the common "
                           "core's physiology"),
            "circular_when_it_fails": (not attempt["happened"] and first is not None and not first["hb_ok"]
                                       and first["sbp_ok"]),
            "says": ("the patient cannot have the endoscopy because the haemoglobin is below the threshold, and the "
                     "haemoglobin keeps falling because the source is not controlled: the rule locks itself"
                     if not attempt["happened"] else "the rule let the endoscopy happen")}


def findings() -> dict:
    return {"study": "GI_SOURCE_CONTROL_INTEGRATION_D6",
            "core_recovery": {case: {str(minute): recovery(case, minute) for minute in HAEMOSTASIS_MINUTES
                                     if minute is not None} for case in CASES},
            "legacy_dependence": {case: the_dependence(case) for case in CASES},
            "legacy_rule": legacy_rule(),
            "which_channel_moves": ("the volume channel: stopping the loss raises the preload and the pressure. The "
                                    "haemoglobin channel does not move, and that is D7's declared limitation, not a "
                                    "failure of the haemostasis: at 2.5 mL/min the blood loss barely moves the Hb"),
            "what_was_not_changed": ("family_engine.GI_BLEED was read and NOT modified: it is the live runtime "
                                    "authority and its thresholds are clinical parameters, which this mandate does "
                                    "not authorize changing"),
            "not_claimed": ("no clinical calibration, no approved parameter, no authority and no resident-visible "
                            "change")}
