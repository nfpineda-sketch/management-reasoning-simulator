"""PHASE2_AMENDMENT_4: the chronotropic reserve as an INDIVIDUAL PATIENT CHARACTERISTIC (shadow only).

WHAT IT IS. How far a sympathetic drive can take THIS patient's sinus rate above THIS patient's own resting rate, in
beats per minute. It is the saturating bound of the sympathetic increment, which is what the core has always had; what
this stage changes is WHOSE it is. Until now the bound was ``CoreProfile.sinus_rate_ceiling_bpm``, a FAMILY parameter:
every patient of a family saturated toward the same absolute rate. A reserve is the same physiology expressed as a
patient's own capacity, so it composes with ``intrinsic_sinus_rate`` instead of competing with it.

WHAT IT IS NOT.

* It is NOT age. No function here reads a date, a birth year or a decade, and none ever may: a reserve is declared per
  patient from that patient's own physiology, not computed from how old they are. Two patients of the same age may
  carry different reserves and the model must be able to say so.
* It is NOT pharmacological blockade. ``beta_blockade`` scales the increment a drive ASKS for; the reserve bounds how
  far any increment can go. A patient on a beta blocker with a normal reserve and a patient with a reduced reserve on
  no drug are different patients, and they were indistinguishable before this stage.
* It is NOT a disease mechanism and NOT an initial condition. It belongs to the patient, not to the encounter: it is
  the same on arrival and two hours later, whatever the disease is doing.
* It is NOT a tuning knob for one family. It is universal: every family's anchors carry it, and none has to.

WHERE IT BELONGS. The ``physiological_reference`` arrival layer -- the patient's non-acute reference the core
normalizes against -- beside the intrinsic sinus rate, the metabolic demand baseline and the pump reserve. It is a
CANDIDATE INPUT, outside ``state.CASE_PARAMETERS`` and outside the migration registry, on the same terms as the
acid-base, lung-water, mechanics, distress, central-availability, systemic-stress and vasodilatory candidates before
it: no case-parameter provenance, no golden record and no decision pack changes because of it.

OFF BY DEFAULT. ``None`` means the case declares no reserve of its own and the family's ceiling stands exactly as it
did. Every committed behaviour of every family is therefore unchanged bit for bit, which is what makes this stage
certifiable and what lets every earlier member of the lineage keep reconstructing.

NOTHING IS CALIBRATED. No value is chosen here, no band is approved, and no reserve is attached to any case. This
stage adds the lever; declaring a value for a patient is a faculty decision.
"""
from __future__ import annotations

import math

#: The anchor this stage adds, outside CASE_PARAMETERS until the faculty adopts this physiology.
NEW_ANCHOR = "chronotropic_reserve_bpm"
CANDIDATE_INPUTS = (NEW_ANCHOR,)
#: The layer it belongs to: the patient's non-acute reference, never an observation and never acute state.
LAYER = "physiological_reference"
STAGE = "PHASE2_AMENDMENT_4"
#: What a declared reserve must satisfy. Checked in ``state.Anchors``; repeated here as the statement of the contract.
CONTRACT = ("a declared chronotropic reserve is a finite number of beats per minute, strictly positive: a patient with "
            "no reserve at all has no sympathetic increment available, which is a rhythm statement and not a reserve")


def is_declared(value) -> bool:
    """Whether a case declares a reserve of its own. ``None`` is the undeclared default, never 0."""
    return value is not None


def valid(value) -> bool:
    """The contract, as a predicate: undeclared, or a finite strictly positive number of bpm."""
    if not is_declared(value):
        return True
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value) and value > 0.0


def reserve_bpm(base_rate: float, ceiling_bpm: float, declared) -> float:
    """The reserve a sinus base rate actually has: the patient's own when declared, else the family's ceiling less it.

    The two are the same physiology read from different ends, and the family's ceiling is the fallback, so a case that
    declares nothing behaves exactly as it did before this stage.
    """
    return float(declared) if is_declared(declared) else ceiling_bpm - base_rate
