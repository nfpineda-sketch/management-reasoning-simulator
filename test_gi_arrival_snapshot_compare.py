"""What the chosen arrival snapshot CHANGES, measured against the certified arrival on the same two cases.

It is a tool, not a test file: it reaches the common core and the legacy adapter, so it is named ``test_`` to stay
out of every reachability graph of the runtime, exactly like the survey and the joint solve it builds on. Its own
assertions live in ``test_phase3_arrival_snapshot.py``.

It answers three questions with numbers, and nothing else:

  1. what the four inert variables do once the arrival severity is declared (they were frozen at their arrival
     value for the whole encounter, which is the finding that opened D0);
  2. what the individual chronotropic reserve adds on top of the severity, isolated: the same vector run with the
     family's committed ceiling and with the patient's own;
  3. what the snapshot does NOT fix, which is as much of the result as what it does.

It regenerates the PHYSIOLOGY of the twenty review trajectories -- the two canonical courses of each case, which is
what every one of the twenty is built on -- in the core's own integrator. It does NOT regenerate the twenty review
screens: those come from the live development authority, which takes no arrival from this snapshot, and wiring it
there is a separate step and a separate faculty decision.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import runtime_arrival_snapshot as snapshot
import test_gi_arrival_severity_survey as survey

CASES = snapshot.CASES
COURSES = ("untreated", "volume_and_blood")
MINUTES = (0, 15, 30, 60, 90, 120)
VARIABLES = ("hr", "respiratory_rate", "lactate", "crt_s")


class NotPartOfTheComparison(Exception):
    """A case or course this comparison does not run. It fails closed; it never substitutes one."""


def _bands(case_id: str):
    _, _, gi_reference, _ = survey._core()
    return gi_reference.case_bands(case_id)


def _point(case_id: str, name: str, value: Any) -> float:
    """A band position resolved by the core's own band, or a number taken as it is."""
    if isinstance(value, str):
        return float(getattr(_bands(case_id)[name], value))
    return float(value)


def anchors_for(case_id: str, *, declared: bool, reserve: float | None = None):
    """The case's anchors: as the certified mapping builds them, or with this snapshot's severity declared.

    ``reserve`` None under ``declared`` means the snapshot's own reserve; a number overrides it, which is how the
    reserve's effect is isolated from the severity's.
    """
    if case_id not in CASES:
        raise NotPartOfTheComparison(f"{case_id!r} is not one of the two haemorrhage cases")
    _, _, gi_reference, _ = survey._core()
    if not declared:
        return gi_reference.canonical_anchors(case_id)
    values = {name: _point(case_id, name, value) for name, value in snapshot.severity_of(case_id).items()}
    anchors = gi_reference.candidate_anchors(case_id, values)
    wanted = snapshot.reserve_of(case_id) if reserve is None else reserve
    if wanted is None:
        return anchors
    # The reserve is NOT a case parameter and is not marked as declared: it is a physiological reference, which is
    # the layer PHASE2_AMENDMENT_4 put it in, and the core refuses a case parameter it does not know by that name.
    import dataclasses
    return dataclasses.replace(anchors, chronotropic_reserve_bpm=float(wanted))


def series(case_id: str, course: str, *, declared: bool, reserve: float | None = None) -> list:
    """One course under one arrival, read from the core's own integrator at the reported minutes."""
    if course not in COURSES:
        raise NotPartOfTheComparison(f"{course!r} is not one of the courses this comparison runs")
    cc, _, _, _ = survey._core()
    anchors = anchors_for(case_id, declared=declared, reserve=reserve)
    trajectory = cc.run(anchors, survey.course(case_id, course), survey.HORIZON_MIN, survey.profile())
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = []
    for minute in MINUTES:
        row = rows.get(minute)
        if row is None:
            continue
        out.append({"minute": minute, "hr": round(float(row.monitor_rate_bpm), 2),
                    "respiratory_rate": round(float(row.respiratory_rate), 2),
                    "lactate": round(float(row.lactate), 3), "crt_s": round(float(row.crt_s), 3),
                    "consciousness_level": int(row.consciousness_level),
                    "delivery_rel": round(float(row.delivery_rel), 4)})
    return out


def _movement(rows: Sequence[Mapping], name: str) -> dict:
    values = [row[name] for row in rows]
    return {"arrival": values[0], "last": values[-1], "lowest": min(values), "highest": max(values),
            "moves": max(values) != min(values), "span": round(max(values) - min(values), 3)}


def comparison(case_id: str) -> dict:
    """The same two courses under the certified arrival and under the snapshot, variable by variable."""
    out: dict = {"case_id": case_id, "authored_arrival_hr": survey.AUTHORED_ARRIVAL_HR[case_id],
                 "vector": dict(snapshot.CHOSEN[case_id]), "courses": {}}
    for course in COURSES:
        certified = series(case_id, course, declared=False)
        declared = series(case_id, course, declared=True)
        out["courses"][course] = {
            "certified": {name: _movement(certified, name) for name in VARIABLES},
            "declared": {name: _movement(declared, name) for name in VARIABLES},
            "series_certified": certified, "series_declared": declared}
    treated = out["courses"]["volume_and_blood"]["series_declared"]
    untreated = out["courses"]["untreated"]["series_declared"]
    out["separation_at_120_min"] = {
        name: round(untreated[-1][name] - treated[-1][name], 3) for name in VARIABLES}
    out["inert_under_the_certified_arrival"] = sorted(
        name for name in VARIABLES
        if not out["courses"]["untreated"]["certified"][name]["moves"]
        and not out["courses"]["volume_and_blood"]["certified"][name]["moves"])
    out["moves_under_the_snapshot"] = sorted(
        name for name in VARIABLES if out["courses"]["untreated"]["declared"][name]["moves"])
    return out


def reserve_effect(case_id: str) -> dict:
    """The individual reserve isolated: the SAME severity with the family's ceiling and with the patient's own."""
    family = series(case_id, "untreated", declared=True, reserve=None)
    own = series(case_id, "untreated", declared=True)
    with_family_ceiling = series(case_id, "untreated", declared=True,
                                 reserve=snapshot.FAMILY_RESERVE_TODAY_BPM)
    del family
    return {"case_id": case_id, "reserve_bpm": snapshot.reserve_of(case_id),
            "family_reserve_bpm": snapshot.FAMILY_RESERVE_TODAY_BPM,
            "untreated_hr_with_the_family_reserve": with_family_ceiling[-1]["hr"],
            "untreated_hr_with_the_patients_reserve": own[-1]["hr"],
            "difference_bpm": round(own[-1]["hr"] - with_family_ceiling[-1]["hr"], 2),
            "arrival_hr_with_the_family_reserve": with_family_ceiling[0]["hr"],
            "arrival_hr_with_the_patients_reserve": own[0]["hr"]}


#: Reservas que el barrido recorre, en latidos por minuto. Incluyen la de la familia (75), las dos elegidas (63 y
#: 48) y valores mas bajos, para ver DONDE la reserva empieza a morder en vez de suponerlo.
RESERVE_SWEEP_BPM = (10.0, 15.0, 20.0, 30.0, 40.0, 48.0, 63.0, 75.0)


def reserve_sweep(case_id: str) -> list:
    """La frecuencia a las dos horas sin tratar, para cada reserva del barrido, con la MISMA severidad declarada.

    Es la pregunta que el incremento simpatico del nucleo plantea: vale ``reserva * tanh(impulso / reserva)``, de
    modo que mientras el impulso quede muy por debajo de la reserva la tangente hiperbolica es casi lineal y la
    reserva no cambia nada. Donde empieza a cambiar algo es un numero, no una opinion."""
    out = []
    for reserve in RESERVE_SWEEP_BPM:
        rows = series(case_id, "untreated", declared=True, reserve=reserve)
        tratado = series(case_id, "volume_and_blood", declared=True, reserve=reserve)
        out.append({"reserve_bpm": reserve, "arrival_hr": rows[0]["hr"], "untreated_hr_at_120": rows[-1]["hr"],
                    "treated_hr_at_120": tratado[-1]["hr"],
                    "separation_bpm": round(rows[-1]["hr"] - tratado[-1]["hr"], 2)})
    return out


#: Variaciones RAZONABLES de cada valor de severidad, para medir la robustez del candidato elegido. La deuda se
#: mueve un 20 % arriba y abajo; las posiciones de banda, a la posición vecina.
ROBUSTNESS = {
    "arrival_oxygen_debt": ("-20%", "+20%"),
    "arrival_lactate_excess": ("lower", "upper"),
    "arrival_delivery_ratio": ("lower", "upper"),
    "intrinsic_sinus_rate": ("-10", "+10"),
}


def _perturbed(case_id: str, name: str, how: str) -> dict:
    valores = dict(snapshot.severity_of(case_id))
    base = valores[name]
    if how.endswith("%"):
        valores[name] = float(_point(case_id, name, base)) * (1.0 + float(how[:-1]) / 100.0)
    elif how.startswith(("-", "+")) and how[1:].isdigit():
        valores[name] = float(_point(case_id, name, base)) + float(how)
    else:
        valores[name] = how
    return valores


def robustness(case_id: str, course: str = "volume_and_blood") -> dict:
    """Cuánto se mueven las cuatro variables cuando cada valor de severidad se mueve lo razonable, de a uno.

    Es la pregunta de D0 sobre robustez: un candidato robusto es aquel cuyas salidas NO se desarman cuando un
    parámetro se mueve dentro de lo que su propia banda admite. Mide; no elige.
    """
    import dataclasses
    cc, _, gi_reference, _ = survey._core()
    base = series(case_id, course, declared=True)[-1]
    out: dict = {"case_id": case_id, "course": course, "base": {name: base[name] for name in VARIABLES}, "varied": {}}
    for name, hows in ROBUSTNESS.items():
        filas = []
        for how in hows:
            valores = {k: _point(case_id, k, v) for k, v in _perturbed(case_id, name, how).items()}
            anchors = gi_reference.candidate_anchors(case_id, valores)
            anchors = dataclasses.replace(anchors, chronotropic_reserve_bpm=snapshot.reserve_of(case_id))
            trayectoria = cc.run(anchors, survey.course(case_id, course), survey.HORIZON_MIN, survey.profile())
            fila = [r for r in trayectoria.derived() if int(r.minute) == survey.HORIZON_MIN][0]
            valores_finales = {"hr": round(float(fila.monitor_rate_bpm), 2),
                               "respiratory_rate": round(float(fila.respiratory_rate), 2),
                               "lactate": round(float(fila.lactate), 3), "crt_s": round(float(fila.crt_s), 3)}
            filas.append({"how": how, **valores_finales,
                          "change": {k: round(valores_finales[k] - base[k], 3) for k in VARIABLES}})
        out["varied"][name] = filas
    peor = {k: max(abs(f["change"][k]) for filas in out["varied"].values() for f in filas) for k in VARIABLES}
    out["largest_absolute_change"] = peor
    return out


def findings() -> dict:
    """Everything this comparison measured, in one object, with what it does not claim beside it."""
    comparisons = {case: comparison(case) for case in CASES}
    return {"experiment": "GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V1_COMPARISON", "snapshot": snapshot.statement(),
            "comparison": comparisons, "reserve_effect": {case: reserve_effect(case) for case in CASES},
            "reserve_sweep": {case: reserve_sweep(case) for case in CASES},
            "robustness": {case: robustness(case) for case in CASES},
            "regenerated": "the two canonical courses of each case, in the core's own integrator",
            "not_regenerated": "the twenty review screens: they come from the live development authority, which "
                               "takes no arrival from this snapshot",
            "not_claimed": list(snapshot.NOT_CLAIMED)}
