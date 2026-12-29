"""The PROVENANCE of an arrival consciousness impairment: of what cause is the floor the patient arrived with.

PHASE2_AMENDMENT_7's physics file. Read by the Phase-3 shadow layer; ``integration`` does not import it, and with no
profile naming a provenance rule nothing here runs and every committed behaviour is unchanged.

THE MEASURED PROBLEM. ``systemic_consciousness.primary_neurologic`` is ``max(N, ARRIVAL_FLOOR[level])``: the patient's
primary neurologic channel, and the lower edge of the category the case authored as their arrival. Both are static in
the encounter, and their maximum therefore is too. Measured over complete patients
(``test_consciousness_recovery.py``, ``docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md``): the opioid patient arrives at
level 2 with ``N = 0.0`` and relative delivery 1.0, so his observable impairment is 0.50 -- the floor, not the
physiology -- for all 61 minutes, and giving him the core's OWN naloxone contributor at minute 10 does not move it by
a thousandth. The asthma patient arrives at level 1 and holds 0.25 the same way.

The floor is RIGHT as an initial condition: the case says this patient arrived obtunded, and that is a fact about the
patient. It is WRONG as a permanent floor, because it conflates "arrived this way" with "is this way for good", and
nothing in the core distinguishes an impairment that an antagonist reverses from one that no intervention touches.

WHAT THIS STAGE ADDS, AND WHY IT NEEDS NO MAGNITUDE. It does not change the floor's value and does not add a number:
it PARTITIONS the floor that already exists into named provenances, so that the quantity says of what cause it is.
``ARRIVAL_FLOOR`` is read, never restated, and the partition is exhaustive and disjoint by construction: the parts sum
to the floor exactly. Every class of this stage is a claim about what a chart entry MEANS, not about how much.

WHAT IT DOES NOT DO. It does not discharge anything. Letting a reversible arrival burden relax would need a time
constant, this stage has none, and inventing one to close the mechanism is exactly what the mandate of 2026-12-28
forbids: "No inventes magnitudes para cerrar artificialmente el mecanismo". So the reversible part is NAMED and stays
put, and the discharge is the faculty decision this stage makes nameable instead of taking. It also does not choose
how the contributions compose (today ``max``; ``product``, ``max`` and ``mean`` are the registered candidates and none
is chosen), does not move ``CATEGORY_CUTS``, and does not touch ``N``, whose staticness is correct for the structural
injury that is its only proper tenant.
"""
from __future__ import annotations

from . import systemic_consciousness as _sc

#: The provenance classes of an arrival impairment. Each says what the case's own chart entry MEANS about the cause,
#: and none says how much: the magnitude is the floor that ``ARRIVAL_FLOOR`` already carries.
#:
#: ``STRUCTURAL``      a fixed neurologic lesion: nothing in the encounter reverses it, and ``N`` is exactly its
#:                     channel. Static is CORRECT here and only here.
#: ``PHARMACOLOGICAL`` a drug depressing the sensorium, which a specific antagonist reverses. The most reversible
#:                     cause of the five, and today the one that cannot revert at all.
#: ``SUBSTRATE``       a missing metabolic substrate, which correcting the substrate reverses.
#: ``UNDETERMINED``    the case does not say. The honest default: an undeclared provenance is NOT a structural one,
#:                     and treating it as either reversible or fixed would be inventing the chart entry. The same
#:                     distinction the potassium line keeps between a known value, an unknown one and a normal one.
STRUCTURAL = "STRUCTURAL_NEUROLOGIC_INJURY"
PHARMACOLOGICAL = "PHARMACOLOGICAL_CNS_DEPRESSION"
SUBSTRATE = "METABOLIC_SUBSTRATE_DEFICIT"
UNDETERMINED = "PROVENANCE_NOT_DECLARED_BY_THE_CASE"
PROVENANCES = (STRUCTURAL, PHARMACOLOGICAL, SUBSTRATE, UNDETERMINED)

#: Which provenances a specific intervention could reverse, if a discharge existed. A CLAIM about the cause, not a
#: mechanism: this stage implements no discharge, so nothing here moves a patient.
REVERSIBLE_IN_PRINCIPLE = (PHARMACOLOGICAL, SUBSTRATE)
IRREVERSIBLE_IN_THE_ENCOUNTER = (STRUCTURAL,)

#: The rule this stage defines: an arrival impairment is attributed to the provenance the case declares, and to
#: ``UNDETERMINED`` when it declares none. Named so that a profile selects it explicitly; nothing is calibrated.
DECLARED_PROVENANCE_ATTRIBUTES = "ARRIVAL_IMPAIRMENT_ATTRIBUTED_TO_THE_DECLARED_PROVENANCE"
PROVENANCE_RULES = (DECLARED_PROVENANCE_ATTRIBUTES,)

#: The name this stage adds to ``CoreProfile``, ``None`` by default. Unset, there is no provenance reader at all and
#: ``primary_neurologic`` is what it was.
NEW_PROFILE_FIELDS = ("arrival_impairment_provenance_rule",)


def arrival_floor(consciousness_level: int) -> float:
    """The floor the case's authored arrival level puts on the impairment coordinate: READ, never restated.

    It is ``systemic_consciousness.ARRIVAL_FLOOR``, which the certified amendment already declares as the lower edge of
    each observable category. This stage partitions this value and never replaces it.
    """
    floors = _sc.ARRIVAL_FLOOR
    if not isinstance(consciousness_level, int) or not 0 <= consciousness_level < len(floors):
        raise ValueError(f"the arrival consciousness level is one of 0..{len(floors) - 1}: {consciousness_level!r}")
    return floors[consciousness_level]


def partition(consciousness_level: int, *, declared: str | None = None, rule: str | None = None) -> dict:
    """The arrival floor split by provenance: exhaustive, disjoint, and summing to the floor exactly.

    ``declared`` is the case's own chart entry, or ``None`` where the case says nothing. ``rule`` names the attribution
    rule; with ``None`` there is no reader and the whole floor is returned unattributed, which is what an unset profile
    sees. A ``declared`` the stage does not know is refused rather than folded into ``UNDETERMINED``: a chart entry
    nobody modelled is not the same as a chart that says nothing.
    """
    floor = arrival_floor(consciousness_level)
    if rule is None:
        return {"floor": floor, "attributed": False, "parts": {UNDETERMINED: floor},
                "reversible_in_principle": 0.0, "irreversible_in_the_encounter": 0.0, "undetermined": floor}
    if rule not in PROVENANCE_RULES:
        raise ValueError(f"no such arrival provenance rule: {rule!r}")
    if declared is not None and declared not in PROVENANCES:
        raise ValueError(f"the case declares a provenance this stage does not model: {declared!r}")
    where = declared if declared is not None else UNDETERMINED
    parts = {name: (floor if name == where else 0.0) for name in PROVENANCES}
    return {
        "floor": floor, "attributed": True, "rule": rule, "parts": parts,
        "reversible_in_principle": sum(parts[name] for name in REVERSIBLE_IN_PRINCIPLE),
        "irreversible_in_the_encounter": sum(parts[name] for name in IRREVERSIBLE_IN_THE_ENCOUNTER),
        "undetermined": parts[UNDETERMINED],
    }


def what_this_stage_does_not_do() -> dict:
    """Said in the package, so a reader of the core does not have to infer it from an absence."""
    return {
        "no_discharge": ("a reversible arrival burden is NAMED and stays put: discharging it needs a time constant "
                         "this stage does not have, and inventing one is what the mandate forbids"),
        "no_composition_rule": ("how the contributions compose is still `max`, with `product`, `max` and `mean` "
                                "registered as candidates and none chosen"),
        "no_cuts_moved": "CATEGORY_CUTS and ARRIVAL_FLOOR are read and never written",
        "no_new_magnitude": "the floor is the certified amendment's own value, partitioned and not replaced",
        "N_untouched": ("`N` stays static, which is correct for the structural injury that is its only proper "
                        "tenant: this stage does not write it and does not widen it"),
        "nothing_executable": "`integration` does not import this file and no registered adapter declares the rule",
    }


# -- the five causes, and where each one writes today ------------------------------------------------------------

#: The five independent causes of consciousness impairment the common core must keep SEPARATE (mandate of 2026-12-29,
#: point 2: "preservando la separación entre presión, perfusión, entrega de oxígeno, sustrato metabólico y depresión
#: farmacológica"). For each: the core channel it reaches today, and whether that channel can revert in an encounter.
#:
#: This is a DECLARATION of the measured state, not a change to it. Nothing here writes a channel, and the two causes
#: whose channel is wrong for them are named as such instead of being quietly folded into the one that exists.
PRESSURE = "PERFUSION_PRESSURE"
PERFUSION = "REGIONAL_PERFUSION"
DELIVERY = "OXYGEN_DELIVERY"
SUBSTRATE_SUPPLY = "METABOLIC_SUBSTRATE_SUPPLY"
DRUG_DEPRESSION = "PHARMACOLOGICAL_DEPRESSION"
CAUSES = (PRESSURE, PERFUSION, DELIVERY, SUBSTRATE_SUPPLY, DRUG_DEPRESSION)

#: Where each cause reaches the core today, measured. ``channel`` is the core field it moves, or ``None`` where no
#: field of the core carries it; ``reverts`` says whether that channel can fall again within the encounter.
CAUSE_CHANNELS = {
    PRESSURE: {"channel": "F", "field": "systemic_encephalopathy_burden", "reverts": True,
               "note": "reaches F through the delivery coordinate, which the perfusion pressure feeds upstream"},
    PERFUSION: {"channel": "F", "field": "systemic_encephalopathy_burden", "reverts": True,
                "note": "the collapse conjunction reads it as its own coordinate; consciousness reads it only "
                        "through the same F"},
    DELIVERY: {"channel": "F", "field": "systemic_encephalopathy_burden", "reverts": True,
               "note": "the signal that drives F, and the only one of the five with a channel that is properly its "
                       "own: `burden_after` relaxes it in both directions"},
    SUBSTRATE_SUPPLY: {"channel": None, "field": None, "reverts": False,
                       "note": "NO channel: no field of the certified core carries a metabolic substrate, so a "
                               "hypoglycaemic encephalopathy has nowhere to be held and the shadow layer maps it "
                               "outside the core"},
    DRUG_DEPRESSION: {"channel": "N", "field": "state.N", "reverts": False,
                      "note": "reaches N, which is STATIC in the encounter, so the most reversible of the five is "
                              "the only one that cannot revert: measured on the opioid patient, whose own naloxone "
                              "moves his consciousness by nothing"},
}

#: The two causes whose channel today is WRONG for what they are, and why. Named here so a reader of the core finds
#: the defect declared rather than inferring it from an absence. Fixing either needs a decision this stage does not
#: take: a channel of its own for the substrate, and a reversible tenant for the drug depression.
CHANNELS_THAT_DO_NOT_FIT = {
    SUBSTRATE_SUPPLY: "has no channel at all",
    DRUG_DEPRESSION: "shares the static channel of the structural injury, which is correct only for the injury",
}


def causes_that_can_revert() -> tuple:
    """The causes whose channel can fall again inside the encounter, measured from ``CAUSE_CHANNELS``, not listed."""
    return tuple(name for name in CAUSES if CAUSE_CHANNELS[name]["reverts"])


def causes_without_a_channel_of_their_own() -> tuple:
    """The causes the core cannot hold as themselves: no field, or a field that belongs to a different cause."""
    return tuple(name for name in CAUSES if name in CHANNELS_THAT_DO_NOT_FIT)
