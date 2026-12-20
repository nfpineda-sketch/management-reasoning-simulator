"""The GI arrival-severity snapshot CHOSEN for development experiments, with the individual chronotropic reserve.

WHAT THIS IS. One arrival vector per haemorrhage case, picked from the region the repository already measured, plus
the one new patient characteristic PHASE2_AMENDMENT_4 added. It is the answer to D0 (build arrival states coherent
with what each patient shows) and to D1 (a compensatory response that varies between patients), as far as a
DEVELOPMENT candidate can answer them.

WHAT THIS IS NOT. Not a clinical calibration, not an approved parameter, not production, not resident-visible and
not validated. Nothing registered reads this module: the live GI pressure authority does not take an arrival from
here, and the twenty review trajectories on file were not regenerated from it. Wiring it into the live authority is
a separate step and a separate faculty decision. The definitive clinical approval of these magnitudes is, by the
faculty's own words, a later decision.

HOW EACH VALUE WAS PICKED, and by what rule:

  * the four severity values come from ``test_gi_arrival_joint_solve.region``, which ran 162 vectors per case
    against five criteria -- three of ORDER (the treated rate falls below arrival and the untreated rises above it;
    the treated lactate ends below the untreated; the refill time improves with treatment and worsens without it),
    one TOLERANCE the repository itself declares (the arrival rate within 5 /min of the authored one), and one
    PUBLISHED bound (arrival lactate between 4 and 10 mmol/L). Six vectors pass for the 57-year-old man and twelve
    for the 72-year-old woman;
  * among those, the rule is: smallest absolute difference between the computed arrival rate and the authored one,
    then the MIDPOINT of each band whose position is still free. The midpoint is not a preference for the middle:
    it is the only point of a declared band that commits to neither end, and both ends stay available as the
    LOW/HIGH witnesses the region already carries;
  * the chronotropic reserve is a MODELLING DECISION, declared as such: the ceiling of each patient's sinus rate is
    taken as 220 minus their age, a rough published rule that overestimates the spread between individuals and that
    no part of this repository treats as clinical truth. The reserve is that ceiling minus the resting rate the
    vector declares. For the 57-year-old that is 63 /min and for the 72-year-old 48 /min, against the 75 /min the
    family's committed ceiling gives every patient today. It is the mechanism D1 asked for -- a response that varies
    between patients and is NOT the pharmacological blockade -- with a magnitude that is a candidate, not a finding.

WHAT IT CHANGES, measured in ``test_gi_arrival_snapshot_compare``: the four variables that were inert under the
certified arrival (heart rate, respiratory rate, lactate and capillary refill) move, in the direction and with the
treated/untreated separation the criteria asked for. What it does NOT fix is declared there too.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

SNAPSHOT_ID = "GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V1"
STATUS = "CHOSEN_FOR_DEVELOPMENT_EXPERIMENTS"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
DECISION_REFERENCE = "docs/COLA_DECISIONES_AI_ADVISOR.md FD-E4-23 (D0), FD-E4-24 (D1) y FD-A4-01"
CASES = ("gi_bleed_57m", "gi_bleed_72f")

#: The rule the selection followed, written down so the choice can be re-derived instead of trusted.
SELECTION_RULE = (
    "among the vectors that meet every criterion of test_gi_arrival_joint_solve.region: the smallest absolute "
    "difference between the computed arrival rate and the authored one, then the midpoint of each band still free")

#: The chosen vector per case. The severity values are POSITIONS in each case's declared band, resolved by the
#: core's own band definitions, never by a number typed here. The reserve is in beats per minute.
CHOSEN: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "gi_bleed_57m": MappingProxyType({
        "arrival_oxygen_debt": 120.0, "intrinsic_sinus_rate": 100.0,
        "arrival_lactate_excess": "midpoint", "arrival_delivery_ratio": "midpoint",
        "chronotropic_reserve_bpm": 63.0, "age_years": 57, "sinus_rate_ceiling_implied_bpm": 163.0}),
    "gi_bleed_72f": MappingProxyType({
        "arrival_oxygen_debt": 60.0, "intrinsic_sinus_rate": 100.0,
        "arrival_lactate_excess": "midpoint", "arrival_delivery_ratio": "midpoint",
        "chronotropic_reserve_bpm": 48.0, "age_years": 72, "sinus_rate_ceiling_implied_bpm": 148.0}),
})
#: ---------------------------------------------------------------------------------------------------------------
#: V2: THE SAME VECTOR, PLUS THE VOLUME LAYER (encargo del 2026-12-20, D0).
#:
#: V1 queda arriba, intacta y legible: esto es un registro SUCESOR, no una corrección (FD-RECORD-01..04). Lo que
#: agrega son los DOS campos que la revisión de capas encontró vacíos —el déficit de volumen, que la capa 2 no
#: declaraba en absoluto— y nada más: ni cambia los cuatro valores de severidad, ni la reserva, ni la llegada.
#:
#: `preload_fraction` entra en la DINÁMICA (es la posición en la curva de precarga de llegada).
#: `reference_preload_fraction` no entra en la dinámica y no es un olvido: es la referencia euvolémica con la que
#: `clinical_core.derived.arrival_volume_deficit` expresa el déficit en MILILITROS. Sin ella el déficit existe y no
#: se puede decir en mL, que es justamente lo que D0 pedía distinguir.
SNAPSHOT_ID_V2 = "GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V2"
SUPERSEDES = SNAPSHOT_ID
#: Los dos campos nuevos, como POSICIONES de la banda candidata que la propia familia declara.
VOLUME_FIELDS = ("preload_fraction", "reference_preload_fraction")
CHOSEN_V2: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "gi_bleed_57m": MappingProxyType({"preload_fraction": "midpoint", "reference_preload_fraction": "midpoint"}),
    "gi_bleed_72f": MappingProxyType({"preload_fraction": "midpoint", "reference_preload_fraction": "midpoint"}),
})
#: Por qué el punto medio y no otro, y no es la regla de V1 la que decide: lo deciden los cinco criterios de
#: aceptación de `test_gi_volume_deficit.CRITERIA`, escritos antes de mirar los números. El punto medio es el
#: ÚNICO que los cumple los cinco en LOS DOS pacientes.
V2_SELECTION_RULE = (
    "the only band position that meets all five acceptance criteria in BOTH cases: the arrival unchanged, the "
    "untreated course deteriorating, the crystalloid no longer inert, the treated pressure out of the hypertensive "
    "range while the source is uncontrolled, and the transfusion still leading")
V2_REJECTED = MappingProxyType({
    "not_declared_V1": "the defect itself: one litre of saline moves the debt 0.8 of 165 points in both patients, "
                       "which is not a response at all",
    "lower": "the treated patient becomes hypertensive while still bleeding (57m: MAP 112.7 transfused and 130.9 "
             "combined; 72f: 105.3 and 120.1) and the capillary refill goes below normal (1.375 s and 1.885 s)",
    "upper": "it passes for the 57-year-old man and FAILS for the 72-year-old woman, whose litre of saline still "
             "moves the debt only 2.93 points: the crystalloid stays near-inert for her",
})

#: What the family gives every patient today, for the comparison to be a comparison.
FAMILY_RESERVE_TODAY_BPM = 75.0
#: The names that are severity positions and the ones that are the new individual characteristic.
SEVERITY_FIELDS = ("arrival_oxygen_debt", "intrinsic_sinus_rate", "arrival_lactate_excess", "arrival_delivery_ratio")
INDIVIDUAL_FIELDS = ("chronotropic_reserve_bpm",)
#: Recorded beside each value and never used as an input: what the choice is derived from, not what it proves.
PROVENANCE = MappingProxyType({
    "region": "test_gi_arrival_joint_solve.region, 162 vectors per case, five criteria",
    "passing_vectors": MappingProxyType({"gi_bleed_57m": 6, "gi_bleed_72f": 12}),
    "arrival_rate_difference_bpm": MappingProxyType({"gi_bleed_57m": 0.11, "gi_bleed_72f": 0.39}),
    "reserve": "a modelling decision: 220 minus age as the sinus ceiling, minus the resting rate declared here",
})
#: What this snapshot does not claim, in its own words.
NOT_CLAIMED = (
    "no clinical calibration and no approved parameter",
    "no production approval, no resident-visible change and no scoring effect",
    "no authority: nothing registered reads this module and the live pressure authority takes no arrival from it",
    "the twenty review trajectories on file were NOT regenerated from this snapshot",
    "the ceiling rule 220 minus age is rough and is not treated as clinical truth anywhere in this repository",
)


class NotInTheSnapshot(Exception):
    """A case this snapshot does not cover. It fails closed; it never substitutes a vector."""


def severity_of(case_id: str) -> dict:
    """The four severity positions this snapshot declares for a case."""
    if case_id not in CHOSEN:
        raise NotInTheSnapshot(f"{case_id!r} is not one of the two haemorrhage cases this snapshot covers")
    return {name: CHOSEN[case_id][name] for name in SEVERITY_FIELDS}


def volume_of(case_id: str) -> dict:
    """The two volume positions V2 adds. V1 declared none: that was the defect.

    Raises for a case the snapshot does not cover, like every other accessor here: it fails closed.
    """
    if case_id not in CHOSEN_V2:
        raise NotInTheSnapshot(f"{case_id!r} is not one of the two haemorrhage cases this snapshot covers")
    return {name: CHOSEN_V2[case_id][name] for name in VOLUME_FIELDS}


def vector_of(case_id: str, version: str = SNAPSHOT_ID_V2) -> dict:
    """Everything a version of this snapshot declares for a case, V1 and V2 both readable."""
    if version == SNAPSHOT_ID:
        return severity_of(case_id)
    if version == SNAPSHOT_ID_V2:
        return {**severity_of(case_id), **volume_of(case_id)}
    raise NotInTheSnapshot(f"{version!r} is not a version of this snapshot")


def reserve_of(case_id: str) -> float:
    """The individual chronotropic reserve this snapshot declares for a case, in beats per minute."""
    if case_id not in CHOSEN:
        raise NotInTheSnapshot(f"{case_id!r} is not one of the two haemorrhage cases this snapshot covers")
    return float(CHOSEN[case_id]["chronotropic_reserve_bpm"])


def statement() -> dict:
    """What this snapshot is, for a record that has to say it without reading the module."""
    return {"snapshot_id": SNAPSHOT_ID, "status": STATUS, "clinically_approved": CLINICALLY_APPROVED,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER, "cases": list(CASES),
            "selection_rule": SELECTION_RULE,
            "provenance": {name: (dict(value) if isinstance(value, Mapping) else value) for name, value in PROVENANCE.items()},
            "chosen": {case: dict(values) for case, values in CHOSEN.items()},
            "family_reserve_today_bpm": FAMILY_RESERVE_TODAY_BPM, "not_claimed": list(NOT_CLAIMED),
            "decision_reference": DECISION_REFERENCE}
