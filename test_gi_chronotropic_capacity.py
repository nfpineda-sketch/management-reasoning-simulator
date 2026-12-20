"""D1: la capacidad compensatoria cardíaca, analizada con sus SEIS palancas a la vez.

Herramienta, no archivo de pruebas: alcanza el núcleo común. Sus aserciones viven en
``test_phase3_chronotropic_capacity.py``.

LA PREGUNTA QUE D1 PLANTEA. La reserva cronotrópica por sí sola mueve 1,08 /min a las dos horas: no diferencia a
un paciente de otro. Lo que hay que diferenciar es la CAPACIDAD COMPENSATORIA, y el núcleo la reparte entre seis
palancas que hasta ahora nunca se habían mirado juntas:

  1. ``intrinsic_sinus_rate``            -- la frecuencia de reposo del paciente (ancla);
  2. ``hr_per_sympathetic_drive``        -- la INTENSIDAD de la respuesta simpática (perfil);
  3. ``sympathetic_per_pressure_deficit``-- la SENSIBILIDAD BARORREFLEJA: impulso por unidad de déficit de presión;
  4. ``chronotropic_reserve_bpm``        -- la reserva individual (ancla, PHASE2_AMENDMENT_4);
  5. ``beta_blockade``                   -- la influencia farmacológica (ancla);
  6. ``debt_to_sympathetic_gain``        -- cuánto pesa la DEUDA acumulada sobre el impulso (perfil).

El objetivo NO es asignar una respuesta según la edad. Es poder construir dos pacientes con capacidades distintas
que lleguen pareciéndose y evolucionen distinto, y que la reanimación pueda cambiar esa respuesta sin imponer que
todos reaccionen igual.
"""
from __future__ import annotations

import dataclasses
from typing import Any, Mapping, Sequence

import runtime_arrival_snapshot as snapshot
import test_gi_arrival_severity_survey as survey
import test_gi_arrival_snapshot_compare as compare

CASES = compare.CASES
#: Las palancas del PERFIL y sus variaciones razonables. Las del ancla van aparte, porque son del paciente.
PROFILE_LEVERS = {
    "hr_per_sympathetic_drive": (10.0, 15.0, 20.0, 25.0, 35.0),
    "sympathetic_per_pressure_deficit": (0.5, 1.0, 2.0, 3.0, 4.0),
    "debt_to_sympathetic_gain": (1 / 240, 1 / 180, 1 / 120, 1 / 90, 1 / 60),
}
#: Las palancas del PACIENTE y sus variaciones razonables.
ANCHOR_LEVERS = {
    "intrinsic_sinus_rate": (60.0, 80.0, 90.0, 100.0),
    "chronotropic_reserve_bpm": (20.0, 30.0, 48.0, 63.0, 75.0),
    "beta_blockade": (0.0, 0.25, 0.5, 0.75),
}


def _profile(**changes: Any):
    return dataclasses.replace(survey.profile(), **changes) if changes else survey.profile()


def _anchors(case_id: str, **changes: Any):
    """Las anclas del caso con una o varias palancas movidas.

    Un PARÁMETRO DE CASO que deja de ser neutro tiene que nombrar su fuente, y el núcleo se niega si no lo hace:
    aquí la fuente es ``synthetic_probe``, que es exactamente lo que es. La reserva cronotrópica no es un parámetro
    de caso sino una referencia fisiológica, así que no se marca.
    """
    from clinical_core.state import CASE_PARAMETERS
    base = compare.anchors_for(case_id, declared=True)
    if not changes:
        return base
    declarados = {name: "synthetic_probe" for name in changes if name in CASE_PARAMETERS}
    if declarados:
        return dataclasses.replace(base, **changes, declared={**dict(base.declared), **declarados})
    return dataclasses.replace(base, **changes)


def run(case_id: str, course: str, *, profile_changes: Mapping | None = None,
        anchor_changes: Mapping | None = None) -> list:
    """Un curso bajo una combinación de palancas, leído del integrador del propio núcleo."""
    cc, _, _, _ = survey._core()
    anchors = _anchors(case_id, **dict(anchor_changes or {}))
    profile = _profile(**dict(profile_changes or {}))
    trajectory = cc.run(anchors, survey.course(case_id, course), survey.HORIZON_MIN, profile)
    rows = {int(row.minute): row for row in trajectory.derived()}
    return [{"minute": minute, "hr": round(float(rows[minute].monitor_rate_bpm), 2),
             "lactate": round(float(rows[minute].lactate), 3),
             "crt_s": round(float(rows[minute].crt_s), 3),
             "debt": round(float(trajectory.states[minute].D), 3)}
            for minute in compare.MINUTES if minute in rows]


def reading(case_id: str, *, profile_changes: Mapping | None = None, anchor_changes: Mapping | None = None) -> dict:
    """Las tres cifras con que se juzga una capacidad compensatoria: llegada, deterioro y respuesta al tratamiento."""
    treated = run(case_id, "volume_and_blood", profile_changes=profile_changes, anchor_changes=anchor_changes)
    untreated = run(case_id, "untreated", profile_changes=profile_changes, anchor_changes=anchor_changes)
    return {"arrival_hr": treated[0]["hr"], "treated_hr_at_120": treated[-1]["hr"],
            "untreated_hr_at_120": untreated[-1]["hr"],
            "rise_without_treatment": round(untreated[-1]["hr"] - untreated[0]["hr"], 2),
            "fall_with_treatment": round(treated[0]["hr"] - treated[-1]["hr"], 2),
            "separation_bpm": round(untreated[-1]["hr"] - treated[-1]["hr"], 2),
            "arrival_difference_from_the_authored": round(treated[0]["hr"] - survey.AUTHORED_ARRIVAL_HR[case_id], 2)}


def sweep(case_id: str) -> dict:
    """Cada palanca, una a una, con todo lo demás en su valor vivo. Mide el efecto; no elige ninguno."""
    out: dict = {"case_id": case_id, "live": reading(case_id), "profile": {}, "anchor": {}}
    for name, points in PROFILE_LEVERS.items():
        out["profile"][name] = [{"value": round(value, 6), **reading(case_id, profile_changes={name: value})}
                                for value in points]
    for name, points in ANCHOR_LEVERS.items():
        out["anchor"][name] = [{"value": value, **reading(case_id, anchor_changes={name: value})}
                               for value in points]
    return out


#: Dos fenotipos compensatorios DECLARADOS, construidos con las palancas, no con la edad. Ninguno está aprobado.
PHENOTYPES: Mapping[str, Mapping[str, Any]] = {
    "PRESERVED_COMPENSATION": {
        "means": "responds to the pressure deficit and to the accumulated debt, and the response has room to grow",
        "profile": {"hr_per_sympathetic_drive": 25.0, "sympathetic_per_pressure_deficit": 2.0},
        "anchor": {"chronotropic_reserve_bpm": 63.0, "beta_blockade": 0.0}},
    "BLUNTED_COMPENSATION": {
        "means": "the same insult produces far less tachycardia: a weaker response, a lower ceiling, and a "
                 "pharmacological brake. This is what 'deceptively stable' has to mean to be worth modelling",
        "profile": {"hr_per_sympathetic_drive": 10.0, "sympathetic_per_pressure_deficit": 0.5},
        "anchor": {"chronotropic_reserve_bpm": 30.0, "beta_blockade": 0.5}},
}


def phenotype(case_id: str, name: str) -> dict:
    """Un fenotipo completo sobre un caso: lo que lo distingue y cómo responde a la reanimación."""
    if name not in PHENOTYPES:
        raise KeyError(name)
    row = PHENOTYPES[name]
    read = reading(case_id, profile_changes=row["profile"], anchor_changes=row["anchor"])
    return {"case_id": case_id, "phenotype": name, "means": row["means"],
            "levers": {"profile": dict(row["profile"]), "anchor": dict(row["anchor"])}, **read}


def phenotypes(case_id: str) -> dict:
    """Los dos fenotipos sobre el mismo caso, y en qué se diferencian de verdad."""
    preserved = phenotype(case_id, "PRESERVED_COMPENSATION")
    blunted = phenotype(case_id, "BLUNTED_COMPENSATION")
    return {"case_id": case_id, "PRESERVED_COMPENSATION": preserved, "BLUNTED_COMPENSATION": blunted,
            "difference": {
                "arrival_hr": round(preserved["arrival_hr"] - blunted["arrival_hr"], 2),
                "untreated_hr_at_120": round(preserved["untreated_hr_at_120"] - blunted["untreated_hr_at_120"], 2),
                "rise_without_treatment": round(preserved["rise_without_treatment"] - blunted["rise_without_treatment"], 2),
                "fall_with_treatment": round(preserved["fall_with_treatment"] - blunted["fall_with_treatment"], 2),
                "separation_bpm": round(preserved["separation_bpm"] - blunted["separation_bpm"], 2)}}


def findings() -> dict:
    return {"experiment": "GI_CHRONOTROPIC_CAPACITY_D1", "snapshot": snapshot.SNAPSHOT_ID,
            "sweep": {case: sweep(case) for case in CASES},
            "phenotypes": {case: phenotypes(case) for case in CASES},
            "what_is_not_claimed": ("no phenotype is approved, no lever is calibrated, and nothing is assigned by "
                                    "age: the two phenotypes are built from the levers and are candidates")}
