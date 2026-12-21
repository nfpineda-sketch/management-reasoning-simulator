"""PHASE2_AMENDMENT_5: the CEREBRAL SUBSTRATE reader and the reversible-load rule, both UNSET by default.

WHAT THIS FILE IS. The common core reads oxygen delivery and, through it, hypoperfusion, anaemia and hypoxaemia: three
mechanisms that meet in one final common pathway. It does not read SUBSTRATE. A brain starved of glucose with
pressure, saturation, haemoglobin and lactate all normal is a picture the core cannot produce today, and the third
clinical family (hypoglycaemia) is built on exactly that picture.

This stage adds the lever and nothing else:

    * ``cerebral_glucose_mapping`` + ``cerebral_glucose_gain``: glucose (mg/dL) to a reversible systemic burden, the
      same SHAPE the hypoxaemic drive mapping already has for saturation -- linear between its points, held outside
      them. ``None`` by default, which is no reader at all.
    * ``reversible_load_rule``: how two burdens on the SAME reversible coordinate combine when a patient has both.
      ``None`` by default, which is exactly today's behaviour (the delivery pathway alone).

WHY A RULE AND NOT AN ADDITION. Two burdens on one coordinate are not two coordinates. Adding them is a clinical
claim ("a hypoglycaemia on a badly perfused brain is worse than either alone"), taking the worst is another ("the
coordinate has one value and the strongest insult sets it") and giving the delivery priority is a third. They are
measurably different -- on the same patient they differ by two observable categories -- so the rule is DECLARED, not
assumed, and the faculty decision names which one a profile runs.

WHAT IT IS NOT. Not a relation between a number and a clinical category: the burden feeds the SAME reversible
coordinate every other cause feeds, integrates with the same time constants and becomes a category once, at the end,
through ``systemic_consciousness.category_index``. Not an ordinal arithmetic: nothing here adds categories. Not a
second mechanism for one family: any family that moves ``state.glucose`` gets it. Not calibrated: no mapping, gain or
rule is approved, and with the three fields unset every committed behaviour of every family is unchanged.

NOTHING EXECUTABLE READS THIS YET. The integration step does not import it: the Phase-3 development layer does, in
the shadow, to measure what promoting it would mean. That is the same way the Amendment-2 region arrived.
"""
from __future__ import annotations

import math

#: The three ways two burdens on one reversible coordinate can combine. A profile declares one or none.
MAXIMUM = "MAXIMUM"
BOUNDED_SUM = "BOUNDED_SUM"
OXYGEN_PRIORITY = "OXYGEN_PRIORITY"
REVERSIBLE_RULES = (MAXIMUM, BOUNDED_SUM, OXYGEN_PRIORITY)
RULE_MEANING = {
    MAXIMUM: "the coordinate has one value and the strongest insult sets it: insults are not added",
    BOUNDED_SUM: "both insults accumulate, bounded at 1: the second one makes the first worse",
    OXYGEN_PRIORITY: "delivery rules while there is a deficit; the substrate counts only when there is none",
}
#: The names this stage adds to ``CoreProfile``. Named here so a guard can check them without importing derived.
NEW_PROFILE_FIELDS = ("cerebral_glucose_mapping", "cerebral_glucose_gain", "reversible_load_rule")
LAYER = "common reversible coordinate: one more source, and how sources combine"
CONTRACT = ("unset (None) there is no substrate reader and no combination rule, so the reversible coordinate is fed "
            "by the delivery pathway alone, exactly as before this stage")


class SubstrateError(ValueError):
    """A mapping, gain or rule this stage does not represent. Fails closed: nothing is guessed."""


def check_mapping(mapping) -> tuple:
    """A mapping is a non-empty tuple of (mg/dL, burden) points, strictly descending in glucose, burdens in [0, 1]."""
    if mapping is None:
        return ()
    try:
        points = tuple((float(glucose), float(burden)) for glucose, burden in mapping)
    except (TypeError, ValueError) as error:
        raise SubstrateError(f"a cerebral glucose mapping is a sequence of (mg/dL, burden) pairs: {error}") from error
    if not points:
        raise SubstrateError("a declared cerebral glucose mapping has at least one point")
    for glucose, burden in points:
        if not math.isfinite(glucose) or glucose <= 0.0:
            raise SubstrateError(f"a glucose point is a finite positive number of mg/dL, not {glucose!r}")
        if not math.isfinite(burden) or not 0.0 <= burden <= 1.0:
            raise SubstrateError(f"a mapped burden is a share in [0, 1], not {burden!r}")
    for (high, at_high), (low, at_low) in zip(points, points[1:]):
        if not low < high:
            raise SubstrateError("the mapping reads downwards: each point is at a LOWER glucose than the one before")
        if at_low < at_high:
            raise SubstrateError("a lower glucose never maps to a smaller burden: the mapping is monotonic")
    return points


def check_gain(gain) -> float:
    if gain is None:
        return 0.0
    if isinstance(gain, bool) or not isinstance(gain, (int, float)) or not math.isfinite(float(gain)) or gain < 0.0:
        raise SubstrateError(f"a cerebral glucose gain is a finite non-negative number, not {gain!r}")
    return float(gain)


def check_rule(rule) -> str | None:
    if rule is None:
        return None
    if rule not in REVERSIBLE_RULES:
        raise SubstrateError(f"{rule!r} is not one of the declared rules: {list(REVERSIBLE_RULES)}")
    return rule


def substrate_burden(glucose_mg_dl: float, mapping, gain) -> float:
    """The reversible burden a glucose produces: the gain times the mapping's normalised signal, bounded at 1.

    Unset (no mapping or no gain) it is 0.0: no reader, no burden. Above the first point it is 0, below the last it
    HOLDS instead of extrapolating -- the same way the hypoxaemic mapping holds -- because a mapping states what it
    was given and nothing more.
    """
    points = check_mapping(mapping)
    weight = check_gain(gain)
    if not points or weight == 0.0:
        return 0.0
    value = float(glucose_mg_dl)
    if not math.isfinite(value) or value < 0.0:
        raise SubstrateError(f"a glucose is a finite non-negative number of mg/dL, not {glucose_mg_dl!r}")
    if value >= points[0][0]:
        signal = points[0][1]
    elif value <= points[-1][0]:
        signal = points[-1][1]
    else:
        signal = points[-1][1]
        for (high, at_high), (low, at_low) in zip(points, points[1:]):
            if value >= low:
                signal = at_low + (at_high - at_low) * (value - low) / (high - low)
                break
    return min(1.0, weight * float(signal))


def combine_reversible(delivery: float, substrate: float, rule) -> float:
    """Two burdens on the SAME reversible coordinate, by the rule the profile declares.

    Unset (None) the substrate does not enter at all, which is today's behaviour: the delivery pathway alone. Both
    inputs are shares in [0, 1] and so is the result; nothing here knows what a category is.
    """
    chosen = check_rule(rule)
    for name, value in (("delivery", delivery), ("substrate", substrate)):
        number = float(value)
        if not math.isfinite(number) or not 0.0 <= number <= 1.0:
            raise SubstrateError(f"the {name} burden is a share in [0, 1], not {value!r}")
    first, second = float(delivery), float(substrate)
    if chosen is None:
        return first
    if chosen == MAXIMUM:
        return max(first, second)
    if chosen == BOUNDED_SUM:
        return min(1.0, first + second)
    return first if first > 0.0 else second


def reader_active(profile) -> bool:
    """Whether a profile declares the substrate reader at all. Both halves are needed: a mapping without a gain, or a
    gain without a mapping, is a declaration half made and reads as no reader."""
    mapping = getattr(profile, "cerebral_glucose_mapping", None)
    gain = getattr(profile, "cerebral_glucose_gain", None)
    return bool(mapping) and bool(check_gain(gain))


def statement() -> dict:
    return {"fields": list(NEW_PROFILE_FIELDS), "rules": dict(RULE_MEANING), "layer": LAYER, "contract": CONTRACT,
            "default": None, "calibrated": False, "approved": False,
            "read_by_the_integration_step": False}
