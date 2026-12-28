"""PHASE2_AMENDMENT_6: structural conduction block -- the reader, UNSET by default.

WHAT THIS ADDS, and why it is the smallest of the three the faculty decision of 2026-12-28 authorised. A declared
structural block of the conduction system is not a drug effect and not an electrolyte effect: it is an anatomical
interruption, and no amount of correcting the potassium or stopping the beta blocker reopens it. The core could
already HOLD that state -- ``RhythmCode.COMPLETE_AV_BLOCK`` exists, and ``collapse_architecture`` already declares a
complete block as ``RhythmState(COMPLETE_AV_BLOCK, 30.0, 0.5, True)`` -- but nothing could DERIVE it: the rhythm came
from the arrival anchors and only the collapse rule ever replaced it. A patient whose chart said "third-degree AV
block" therefore ran with whatever rhythm the anchors carried, and the block was a label rather than a cause.

WHY IT NEEDS NO MAGNITUDE, which is why it can be promoted while the membrane cannot. There are exactly two numbers
in a complete block's rhythm and this stage invents neither:

* the ESCAPE RATE is the patient's own. A third-degree block's escape is a property of where the escape focus sits in
  that patient, which is a case fact, not a common parameter. When the case declares it, it is used verbatim; when it
  does not, the already-declared reference rate of ``collapse_architecture.AVB`` is used and the reading says so.
* the OUTPUT FACTOR is ``collapse_architecture.AVB.output_factor``, which the certified core already declares and
  which this stage READS rather than restates. Changing it would be changing the certified core, and this stage does
  not.

So the whole stage is: a declared block means the conduction is interrupted -- impairment 1.0, by definition and not
by a chosen curve -- and the rhythm that follows is the one the core already describes.

WHAT UNSET MEANS. ``conduction_block_rule`` is ``None`` by default. Unset, this reader is not consulted at all, the
rhythm comes from the anchors exactly as before, and EVERY committed behaviour of EVERY family is unchanged. One rule
name is defined, ``DECLARED_BLOCK_GOVERNS``, and declaring it is a faculty decision.

WHAT THIS STAGE DOES NOT DO. It does not model second-degree block, does not model the progression from one degree to
another, does not model pacing capture, and does not decide whether a block is reversible: those need magnitudes or a
course, and this stage has neither. It also does not touch the potassium pathway -- the two live readings of how
hyperkalaemia impairs conduction are still unreconciled, so the MEMBRANE is not promoted here. A block and a
potassium are different causes of the same observable, and only the first one is settled.
"""
from __future__ import annotations

from . import collapse_architecture as _collapse
from .state import CoreInvariantError, RhythmCode, RhythmState

#: The one rule name this stage defines. Unset (None) the reader is not consulted.
DECLARED_BLOCK_GOVERNS = "DECLARED_BLOCK_GOVERNS"
BLOCK_RULES = (DECLARED_BLOCK_GOVERNS,)

#: The field this stage adds to the live CoreProfile. ``None`` by default: see the module docstring.
NEW_PROFILE_FIELDS = ("conduction_block_rule",)

#: The complete block the certified core ALREADY declares. Read, never restated: the escape rate it carries is the
#: fallback for a case that declares none, and its output factor is the one this stage uses, unchanged.
REFERENCE_BLOCK = _collapse.AVB

#: Impairment of a declared structural block. 1.0 is not a parameter: an interrupted conduction system conducts
#: nothing, which is what the word means. 0.0 is "no block declared", not "conduction proven intact".
STRUCTURAL_BLOCK_DECLARED = 1.0
STRUCTURAL_BLOCK_NOT_DECLARED = 0.0

PROVENANCE = {
    "structural_impairment": "BY_DEFINITION_NOT_A_CHOSEN_MAGNITUDE",
    "escape_rate": "THE_PATIENT_OWN_WHEN_DECLARED_ELSE_THE_ALREADY_DECLARED_REFERENCE",
    "output_factor": "READ_FROM_collapse_architecture_AVB_UNCHANGED",
    "rule": "DECLARED_BY_A_FACULTY_DECISION_UNSET_BY_DEFAULT",
}


def structural_impairment(block_is_declared: bool) -> float:
    """1.0 when the case declares a structural block, 0.0 when it does not.

    0.0 means "this case declares no block", NOT "conduction is intact": a potassium or a drug can impair conduction
    with no structural block at all, and those are other causes read elsewhere. Keeping that distinction is the same
    one the family layer keeps between an unknown value and a normal one.
    """
    return STRUCTURAL_BLOCK_DECLARED if bool(block_is_declared) else STRUCTURAL_BLOCK_NOT_DECLARED


def escape_rate_bpm(declared_escape_bpm: float | None = None) -> dict:
    """The escape rate, and where it came from. The patient's own always wins over the reference."""
    if declared_escape_bpm is None:
        return {"rate_bpm": float(REFERENCE_BLOCK.rate_bpm), "source": "the already-declared reference block",
                "is_the_patient_own": False}
    rate = float(declared_escape_bpm)
    if not rate > 0.0:
        raise CoreInvariantError(f"a declared escape rate must be positive: {declared_escape_bpm!r}")
    return {"rate_bpm": rate, "source": "declared by this patient", "is_the_patient_own": True}


def rhythm_under_block(*, block_is_declared: bool, declared_escape_bpm: float | None = None,
                       rule: str | None = None) -> dict:
    """The rhythm a declared structural block implies, or nothing at all when the rule is unset.

    Returns ``consulted: False`` and no rhythm when the rule is ``None``, which is the default and the committed
    behaviour: the caller then keeps the rhythm it already had. Fails closed on a rule it does not know.
    """
    if rule is None:
        return {"consulted": False, "rhythm": None, "impairment": None,
                "why": "conduction_block_rule is unset: the rhythm comes from the anchors, exactly as before"}
    if rule not in BLOCK_RULES:
        raise CoreInvariantError(f"{rule!r} is not a conduction block rule this stage defines: {BLOCK_RULES}")
    impairment = structural_impairment(block_is_declared)
    if impairment == STRUCTURAL_BLOCK_NOT_DECLARED:
        return {"consulted": True, "rhythm": None, "impairment": impairment,
                "why": "this case declares no structural block: the rhythm comes from the anchors"}
    escape = escape_rate_bpm(declared_escape_bpm)
    return {
        "consulted": True,
        "impairment": impairment,
        "rhythm": RhythmState(RhythmCode.COMPLETE_AV_BLOCK, escape["rate_bpm"],
                              float(REFERENCE_BLOCK.output_factor), True),
        "escape": escape,
        "output_factor_from": "collapse_architecture.AVB, unchanged",
        "why": "a declared structural block interrupts conduction: the escape rhythm is what the patient is left with",
    }


def what_this_stage_does_not_do() -> tuple:
    return (
        "second-degree block, and the progression from one degree to another: both need a course this stage has not",
        "pacing capture, and whether a block is reversible: both need magnitudes this stage does not invent",
        "the potassium pathway: its two live readings are still unreconciled, so the membrane is NOT promoted here",
        "any change at all while conduction_block_rule is None, which is the default",
    )
