"""Typed, immutable state of the common physiologic core (Phase 2, shadow mode only).

Channel definitions follow ``docs/CLINICAL_ENGINE_ARCHITECTURE_PROPOSAL.md`` §7.2. Every
channel is either a multiplier whose arrival value is 1 (T, P) or a deviation from the
patient's authored arrival state, whose arrival value is 0 (V, L, G, W, D, N); the
chemistry values (Hb, glucose, K) are absolute and come from the case. This is the
anchoring rule of §7.4: observables are later derived as authored arrival values plus
mapped deviations, so no channel needs a default the case did not author.

Nothing here formats anything a resident reads. The state is serializable to canonical
JSON and has a stable digest, so a trajectory can be replayed and compared exactly.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field, fields, replace
from enum import Enum
from typing import Any, Iterable, Mapping


class CoreInvariantError(ValueError):
    """A state that cannot exist. The core fails closed instead of carrying it forward."""


class UnresolvedBoundary(CoreInvariantError):
    """The model reached a boundary whose rule is not yet decided (e.g. the arrest threshold).

    No rule is invented: the run stops here, and the message names the boundary (P2D-2).
    """


class Channel(str, Enum):
    """The nine physiological channels and the three chemistry values (proposal §7.2)."""

    V = "V"            # C1 effective circulating volume / preload coordinate, mL-eq deviation from arrival
    T = "T"            # C2 vascular tone, multiplier (arrival = 1)
    P = "P"            # C3 pump performance, multiplier (arrival = 1)
    R = "R"            # C4 rhythm and pulse state: a state machine, changed only by transitions
    L = "L"            # C5 lung water / congestion, index deviation from arrival
    G = "G"            # C6 gas exchange impairment, deviation from arrival
    W = "W"            # C7 ventilation relative to need (drive, mechanics, fatigue), deviation
    D = "D"            # C8 oxygen-delivery debt, deviation from arrival (index-minutes)
    N = "N"            # C9 CNS depression level, deviation from arrival
    HB = "hb"          # C10 haemoglobin, g/dL
    GLUCOSE = "glucose"  # C11 glucose, mg/dL
    K = "k"            # C12 potassium, mmol/L


SCALAR_CHANNELS = tuple(channel for channel in Channel if channel is not Channel.R)

#: What each channel means, in the proposal's own words, and the unit the core keeps it in.
CHANNEL_DEFINITIONS: Mapping[Channel, tuple[str, str, str]] = {
    Channel.V: ("C1", "internal preload coordinate, mL-equivalent deviation from arrival: kappa x the circulating-"
                      "volume deviation of the shared blood state (P2I-2T); not a measured blood volume",
                "Effective circulating volume / preload coordinate (V)"),
    Channel.T: ("C2", "multiplier, arrival = 1", "Vascular tone"),
    Channel.P: ("C3", "multiplier, arrival = 1", "Pump performance"),
    Channel.R: ("C4", "state machine: code, rate, effective-output factor, pulse", "Rhythm and pulse state"),
    Channel.L: ("C5", "index deviation from arrival", "Lung water / congestion"),
    Channel.G: ("C6", "shunt / V-Q impairment deviation from arrival", "Gas exchange"),
    Channel.W: ("C7", "deviation of alveolar ventilation relative to need", "Ventilation"),
    Channel.D: ("C8", "index-minutes accrued; its arrival value is the case's declared arrival debt (0 undeclared)",
                "Oxygen-delivery debt"),
    Channel.N: ("C9", "level deviation from arrival", "CNS depression / neurological state"),
    Channel.HB: ("C10", "g/dL", "Haemoglobin"),
    Channel.GLUCOSE: ("C11", "mg/dL", "Glucose"),
    Channel.K: ("C12", "mmol/L", "Potassium"),
}


class RhythmCode(str, Enum):
    """Rhythm labels the core can hold. Naming them for a resident is the observation layer's job."""

    SINUS = "sinus"
    AF = "af"
    SVT = "svt"
    COMPLETE_AV_BLOCK = "complete_av_block"
    PACED = "paced"
    VT_WITH_PULSE = "vt_with_pulse"
    PULSELESS_VT = "pulseless_vt"
    VF = "vf"
    PEA = "pea"
    ASYSTOLE = "asystole"


#: Proposal §11.4: a missing pulse means exactly one of these rhythms, and these rhythms
#: never have a pulse.
NON_PERFUSING = frozenset({RhythmCode.PULSELESS_VT, RhythmCode.VF, RhythmCode.PEA, RhythmCode.ASYSTOLE})
#: Fibrillation has no organized rate to count; every other rhythm has one.
RATELESS = frozenset({RhythmCode.VF})


def _finite(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise CoreInvariantError(f"{name} must be a finite number, not {value!r}")
    return float(value)


@dataclass(frozen=True)
class RhythmState:
    """C4: the rhythm the heart is in, its rate, its effective-output factor and the pulse.

    The combinations the proposal forbids (§11.4) cannot be constructed: a pulseless
    "sinus" rhythm, a rate of 0 that is not asystole, a VF with a counted rate, or a
    non-perfusing rhythm that still produces output all raise ``CoreInvariantError``.
    """

    code: RhythmCode
    rate_bpm: float | None
    output_factor: float
    pulse_present: bool

    def __post_init__(self):
        if not isinstance(self.code, RhythmCode):
            object.__setattr__(self, "code", RhythmCode(self.code))
        if not isinstance(self.pulse_present, bool):
            raise CoreInvariantError("pulse_present must be a bool")
        output = _finite(self.output_factor, "output_factor")
        if not 0.0 <= output <= 1.5:
            raise CoreInvariantError(f"output_factor {output} outside [0, 1.5]")
        if self.code in RATELESS:
            if self.rate_bpm is not None:
                raise CoreInvariantError(f"{self.code.value} has no countable rate")
        else:
            rate = _finite(self.rate_bpm, "rate_bpm")
            if not 0.0 <= rate <= 300.0:
                raise CoreInvariantError(f"rate {rate} outside [0, 300]")
            if (rate == 0.0) != (self.code is RhythmCode.ASYSTOLE):
                raise CoreInvariantError("a rate of 0 is asystole, and asystole has a rate of 0")
        non_perfusing = self.code in NON_PERFUSING
        if non_perfusing == self.pulse_present:
            raise CoreInvariantError(
                f"{self.code.value} with pulse_present={self.pulse_present}: a pulse is present "
                "exactly when the rhythm perfuses")
        if non_perfusing and output != 0.0:
            raise CoreInvariantError(f"{self.code.value} produces no output")
        if not non_perfusing and output <= 0.0:
            raise CoreInvariantError(f"a perfusing {self.code.value} must produce output")

    @property
    def perfusing(self) -> bool:
        return self.pulse_present

    def to_dict(self) -> dict:
        return {"code": self.code.value, "rate_bpm": self.rate_bpm, "output_factor": self.output_factor,
                "pulse_present": self.pulse_present}

    @classmethod
    def from_dict(cls, data: Mapping) -> "RhythmState":
        return cls(RhythmCode(data["code"]), data["rate_bpm"], data["output_factor"], data["pulse_present"])

    @classmethod
    def sinus(cls, rate_bpm: float) -> "RhythmState":
        return cls(RhythmCode.SINUS, rate_bpm, 1.0, True)

    @classmethod
    def asystole(cls) -> "RhythmState":
        return cls(RhythmCode.ASYSTOLE, 0.0, 0.0, False)

    @classmethod
    def vf(cls) -> "RhythmState":
        return cls(RhythmCode.VF, None, 0.0, False)

    @classmethod
    def pea(cls, rate_bpm: float) -> "RhythmState":
        return cls(RhythmCode.PEA, rate_bpm, 0.0, False)


_PRIMITIVE = (str, int, float, bool, type(None))


class FrozenRecord(Mapping):
    """An immutable, ordered, JSON-serializable mapping for a contributor's internal state."""

    __slots__ = ("_items",)

    def __init__(self, data: Mapping | Iterable[tuple[str, Any]] = ()):
        items = data.items() if isinstance(data, Mapping) else data
        frozen = []
        for key, value in items:
            if not isinstance(key, str):
                raise CoreInvariantError(f"internal-state keys are strings, not {key!r}")
            frozen.append((key, _freeze(value)))
        object.__setattr__(self, "_items", tuple(sorted(frozen)))

    def __setattr__(self, name, value):
        raise AttributeError("FrozenRecord is immutable")

    def __reduce__(self):
        # Copies and pickles rebuild the record from its frozen items: never by setting attributes.
        return (FrozenRecord, (self._items,))

    def __getitem__(self, key):
        for item_key, value in self._items:
            if item_key == key:
                return value
        raise KeyError(key)

    def __iter__(self):
        return (key for key, _ in self._items)

    def __len__(self):
        return len(self._items)

    def __eq__(self, other):
        return isinstance(other, FrozenRecord) and self._items == other._items

    def __hash__(self):
        return hash(self._items)

    def __repr__(self):
        return f"FrozenRecord({dict(self._items)!r})"

    def updated(self, **changes) -> "FrozenRecord":
        data = dict(self._items)
        data.update(changes)
        return FrozenRecord(data)

    def to_dict(self) -> dict:
        return {key: _thaw(value) for key, value in self._items}


def _thaw(value):
    if isinstance(value, FrozenRecord):
        return value.to_dict()
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    return value


def _freeze(value):
    if isinstance(value, FrozenRecord):
        return value
    if isinstance(value, Mapping):
        return FrozenRecord(value)
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, float) and not math.isfinite(value):
        raise CoreInvariantError("internal state holds only finite numbers")
    if isinstance(value, _PRIMITIVE):
        return value
    raise CoreInvariantError(f"internal state holds primitives, records and tuples, not {type(value).__name__}")


EMPTY = FrozenRecord()


#: The case parameters (P2C) and their neutral values: what the core assumes when a case does
#: not declare one (``None``: the profile's provisional default).
CASE_PARAMETERS: Mapping[str, Any] = {"beta_blockade": 0.0, "preload_fraction": None, "pump_reserve": 1.0,
                                       "intrinsic_sinus_rate": None, "metabolic_demand_baseline": 1.0,
                                       "arrival_lactate_excess": 0.0, "arrival_oxygen_debt": 0.0,
                                       "arrival_delivery_ratio": 1.0, "reference_preload_fraction": None}

#: The three arrival layers (P2F-1). Every Anchors field belongs to exactly one:
#: - authored_observation: what the resident sees at t = 0 (and the support in place);
#: - physiological_reference: the patient's non-acute reference the core normalizes against;
#: - arrival_dynamic_state: the acute physiology already present when the simulation starts.
#: The arrival observation is never assumed to be the physiological normal: the two differ by
#: the dynamic state. No layer is a new channel.
ARRIVAL_LAYERS: Mapping[str, tuple[str, ...]] = {
    "authored_observation": ("sbp", "dbp", "hr", "spo2", "respiratory_rate", "crt_s", "lactate", "hb", "glucose",
                             "k", "fio2", "rhythm", "consciousness_level"),
    "physiological_reference": ("intrinsic_sinus_rate", "metabolic_demand_baseline", "reference_preload_fraction",
                                "beta_blockade", "pump_reserve", "intrinsic_respiratory_rate", "reversible_lung_water",
                                # PHASE2_AMENDMENT_4: the patient's own chronotropic reserve, a candidate input.
                                "chronotropic_reserve_bpm"),
    "arrival_dynamic_state": ("preload_fraction", "arrival_oxygen_debt", "arrival_lactate_excess",
                              "arrival_delivery_ratio", "arrival_bicarbonate", "arrival_paco2",
                              "arrival_mechanics_efficiency", "arrival_respiratory_distress",
                              "arrival_central_availability", "arrival_systemic_stress",
                              "arrival_vasodilatory_burden"),
}
#: Where a declared case parameter comes from (P2D-8, P2E-6). One that is not declared is
#: "default_unmapped".
DECLARED_SOURCES = frozenset({"explicit_case", "approved_family_default", "synthetic_probe"})
UNMAPPED = "default_unmapped"


@dataclass(frozen=True)
class Anchors:
    """The authored arrival state a case gives the core (§7.4).

    The authored arrival values have no default. ``consciousness_level`` uses the engine's
    existing ladder: 0 alert, 1 drowsy, 2 obtunded, 3 unresponsive.

    The case declarations after them default to neutral, meaning "not declared":
    - ``beta_blockade`` (0 none, 1 complete) blunts the chronotropic response to sympathetic
      drive (proposal §7.3: "modulated by beta-blockade, a case parameter");
    - ``preload_fraction`` is where arrival sits on the preload curve, as a share of the
      output preload alone could reach (0 empty, 1 the plateau); ``None`` takes the profile's
      provisional default (KD-S4). A low value is a preload-dependent patient;
    - ``pump_reserve`` (0 none, 1 normal) is how much excess preload the pump can take before
      it congests the lungs (KD-S4);
    - ``intrinsic_sinus_rate`` (bpm) is the sinus rate without sympathetic drive (P2E-1). The
      observed arrival HR is that rate plus the arrival sympathetic contribution. ``None``
      reads the arrival HR as intrinsic (no sympathetic share at arrival).
    - ``metabolic_demand_baseline`` is the patient's resting oxygen consumption demand relative
      to normal resting consumption (a VO2 demand index; P2E-2, P2F-1, P2I-2P). 1, the neutral
      value, is normal; above 1 only with explicit hypermetabolic evidence. It is not a free
      parameter for lactate.
    - ``arrival_lactate_excess`` (mmol/L) is the share of the arrival lactate that can clear:
      the arrival lactate less its clearance baseline (P2E-2). 0, the neutral value, reads the
      arrival lactate as the baseline, so the core never clears lactate below arrival.
    - ``arrival_oxygen_debt`` (index-minutes) is the debt D already accrued before arrival
      (P2F-3). It is the arrival value of D; 0, the neutral value, is no pre-arrival debt.
    - ``arrival_delivery_ratio`` is the oxygen delivery at arrival relative to the patient's
      normal resting delivery (a DO2 index; P2F-1, P2F-6, P2I-2P). 1, the neutral value, reads
      arrival delivery as normal. Below 1 is a reduced delivery; whether it is a deficit depends
      on the extraction reserve (``derived.effective_oxygen_deficit``): with the neutral reserve
      of 1 any value below 1 is one, as before P2I-2P, and normal and critical delivery coincide.
      Only its product with the reserve reaches D, so the GI band (0.6-1.0, "at or below
      adequacy", i.e. in units of the critical delivery) keeps its dynamics under a reserve r only
      when read as ratio / r (P2I-2P).
    - ``reference_preload_fraction`` is where the euvolemic patient would sit on the preload
      curve (physiological reference, P2F-1). With it the arrival volume deficit is explicit;
      no mechanism reads it yet. ``None`` leaves the deficit undeclared.

    Which layer each field belongs to is ``ARRIVAL_LAYERS``.

    ``declared`` names the source of every case parameter that is declared (P2D-8):
    ``explicit_case`` (the case states it), ``approved_family_default`` (the family's approved
    default) or ``synthetic_probe`` (a test or a Level-2 probe).
    A value other than the neutral one must be declared: none is ever inferred silently.
    """

    case_id: str
    sbp: float
    dbp: float
    hr: float
    spo2: float
    respiratory_rate: float
    crt_s: float
    lactate: float
    hb: float
    glucose: float
    k: float
    fio2: float
    rhythm: RhythmState
    consciousness_level: int
    beta_blockade: float = 0.0
    preload_fraction: float | None = None
    pump_reserve: float = 1.0
    intrinsic_sinus_rate: float | None = None
    metabolic_demand_baseline: float = 1.0
    arrival_lactate_excess: float = 0.0
    arrival_oxygen_debt: float = 0.0
    arrival_delivery_ratio: float = 1.0
    reference_preload_fraction: float | None = None
    # PHASE2_AMENDMENT_4 candidate input, outside the case-parameter / migration registry on the same terms as the
    # ones below: ``chronotropic_reserve_bpm`` is how far a sympathetic drive can take THIS patient's sinus rate above
    # their own resting rate (None: the family's ceiling stands, so every committed behaviour is unchanged). It is an
    # individual patient characteristic: never computed from age, never a substitute for beta-blockade, never a
    # disease mechanism and never an initial condition of one encounter.
    chronotropic_reserve_bpm: float | None = None
    # P2K-2 candidate inputs, read only by the acid-base physiology (off by default) and outside the case-parameter /
    # migration registry until the faculty adopts that physiology: ``intrinsic_respiratory_rate`` (bpm) is the RR
    # without respiratory drive (None: the arrival RR is read as intrinsic); ``arrival_bicarbonate`` (mEq/L) and
    # ``arrival_paco2`` (mmHg) are the arrival blood gas as the case bank holds it (None: the profile's provisional
    # references). The arrival metabolic acid burden is read from the bicarbonate, never from the lactate.
    intrinsic_respiratory_rate: float | None = None
    arrival_bicarbonate: float | None = None
    arrival_paco2: float | None = None
    # P2O-3 candidate input, read only by the lung-water coupling L -> G (off by default) and outside the case-parameter /
    # migration registry until the faculty adopts that physiology, as P2K-2's: ``reversible_lung_water`` (L_rev) is how far
    # below arrival the case's lung water can reversibly go (L is arrival-relative, so L_rev <= 0). Gas exchange is
    # credited for lung water below arrival only down to it; L itself has no floor there. 0, the default, credits nothing
    # below arrival (P2O-1). No value other than 0 is approved: a case or family reference, never inferred.
    reversible_lung_water: float = 0.0
    # P2S-2 candidate input, read only by the common respiratory mechanics candidate (off by default) and outside the
    # case-parameter / migration registry until the faculty adopts that physiology, as P2K-2's: the arrival respiratory
    # mechanics efficiency, a case / family latent arrival state (never read from the disease label), above 0 with no
    # upper bound. 1, the default, is the structural reference; no other value is approved.
    arrival_mechanics_efficiency: float = 1.0
    # P2T-1 candidate input, read only by the respiratory distress readers (both UNSET by default) and outside the
    # case-parameter / migration registry, as P2S-2's: the arrival respiratory distress, a case / family latent arrival
    # state constrained by independent authored respiratory evidence (never read from the disease label, the RR or the
    # HR), at or above 0 with no upper bound. 0, the default, is none; no other value is approved.
    arrival_respiratory_distress: float = 0.0
    # P2U-1 candidate input, read only by the P2K-2 drive composition (the acid-base physiology on) and outside the
    # case-parameter / migration registry, as P2S-2's and P2T-1's: the arrival central respiratory drive availability, a
    # case / family latent arrival state (never read from the disease label), 0 (no spontaneous drive) to 1 (no central
    # depression). 1, the default, is none; no other value is approved.
    arrival_central_availability: float = 1.0
    # P2V-1 candidate input, read only by the systemic-stress reader of the sympathetic target (UNSET by default) and
    # outside the case-parameter / migration registry, as P2S-2's, P2T-1's and P2U-1's: the arrival non-respiratory
    # sympathetic / adrenergic activation, a case / family latent arrival state constrained by independent authored
    # evidence (measured hypoglycaemia, diaphoresis / tremor, severe pain, fever, agitation, ischaemic descriptors),
    # never inverted from the HR residual. At or above 0 with no upper bound; 0, the default, is none.
    arrival_systemic_stress: float = 0.0
    # P2W-1 candidate input, read only by the vasodilatory reader of the common tone target (UNSET by default) and
    # outside the case-parameter / migration registry, as P2S-2's, P2T-1's, P2U-1's and P2V-1's: the arrival primary
    # loss of vascular tone, a case / family latent arrival state constrained by independent authored evidence (warm
    # or flushed peripheries with a low pressure, a filled capillary refill, preserved or raised flow), never inverted
    # from the MAP residual. At or above 0 with no upper bound; 0, the default, is none.
    arrival_vasodilatory_burden: float = 0.0
    declared: FrozenRecord = field(default=EMPTY)

    def __post_init__(self):
        if not self.case_id:
            raise CoreInvariantError("anchors name their case")
        if not isinstance(self.declared, FrozenRecord):
            object.__setattr__(self, "declared", FrozenRecord(self.declared))
        for item in fields(self):
            if item.name not in {"case_id", "rhythm", "consciousness_level", "declared", "intrinsic_respiratory_rate",
                                 # PHASE2_AMENDMENT_4: undeclared (None) is this candidate's default, as above.
                                 "arrival_bicarbonate", "arrival_paco2", "chronotropic_reserve_bpm"} \
                    and not (CASE_PARAMETERS.get(item.name, 0.0) is None and getattr(self, item.name) is None):
                _finite(getattr(self, item.name), item.name)
        for name, source in self.declared.items():
            if name not in CASE_PARAMETERS or source not in DECLARED_SOURCES:
                raise CoreInvariantError(f"case parameter {name!r} declared from {source!r}: expected one of "
                                         f"{sorted(CASE_PARAMETERS)} from one of {sorted(DECLARED_SOURCES)}")
        for name in self.declared:
            if getattr(self, name) is None:
                raise CoreInvariantError(f"case parameter {name} is declared but has no value")
        for name, neutral in CASE_PARAMETERS.items():
            if getattr(self, name) != neutral and name not in self.declared:
                raise CoreInvariantError(f"case parameter {name} = {getattr(self, name)!r} is not the neutral value "
                                         "and names no source (explicit_case, approved_family_default or "
                                         "synthetic_probe)")
        if not 0.0 <= self.beta_blockade <= 1.0:
            raise CoreInvariantError("beta-blockade is between 0 (none) and 1 (complete)")
        if self.preload_fraction is not None and not 0.0 < self.preload_fraction < 1.0:
            raise CoreInvariantError("the arrival preload fraction is strictly between 0 and 1")
        if not 0.0 <= self.pump_reserve <= 1.0:
            raise CoreInvariantError("pump reserve is between 0 (none) and 1 (normal)")
        if self.intrinsic_sinus_rate is not None:
            if self.rhythm.code is not RhythmCode.SINUS or self.rhythm.rate_bpm != self.hr:
                raise CoreInvariantError("an intrinsic sinus rate needs a sinus arrival at the observed HR")
            if not 0.0 < self.intrinsic_sinus_rate <= self.hr:
                raise CoreInvariantError("the intrinsic sinus rate is positive and not above the observed arrival "
                                         "HR: the sympathetic contribution is never negative")
            if self.beta_blockade >= 1.0 and self.intrinsic_sinus_rate < self.hr:
                raise CoreInvariantError("under complete beta-blockade no sympathetic contribution can raise the "
                                         "rate above its intrinsic value")
        if self.chronotropic_reserve_bpm is not None:
            # PHASE2_AMENDMENT_4: a patient with no reserve at all has no sympathetic increment available, which is a
            # rhythm statement and not a reserve, so a declared reserve is strictly positive.
            value = self.chronotropic_reserve_bpm
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0.0:
                raise CoreInvariantError("a declared chronotropic reserve is a finite positive number of bpm")
        if not self.metabolic_demand_baseline > 0.0:
            raise CoreInvariantError("the arrival metabolic demand is positive")
        if not 0.0 <= self.arrival_lactate_excess <= self.lactate:
            raise CoreInvariantError("the clearable arrival lactate is between 0 and the arrival lactate")
        if self.arrival_oxygen_debt < 0.0:
            raise CoreInvariantError("the arrival oxygen debt is never negative")
        if not self.arrival_delivery_ratio > 0.0:
            raise CoreInvariantError("the arrival oxygen delivery ratio is positive")
        if self.reference_preload_fraction is not None and not 0.0 < self.reference_preload_fraction < 1.0:
            raise CoreInvariantError("the reference preload fraction is strictly between 0 and 1")
        if not self.reversible_lung_water <= 0.0:
            raise CoreInvariantError("the reversible lung water is at or below arrival (L_rev <= 0, P2O-3)")
        if not self.arrival_mechanics_efficiency > 0.0:
            raise CoreInvariantError("the arrival respiratory mechanics efficiency is above 0 (P2S-2)")
        if isinstance(self.arrival_respiratory_distress, bool) or not isinstance(self.arrival_respiratory_distress,
                                                                                (int, float)) \
                or not math.isfinite(self.arrival_respiratory_distress) or self.arrival_respiratory_distress < 0.0:
            raise CoreInvariantError("the arrival respiratory distress is finite and at or above 0 (P2T-1)")
        if isinstance(self.arrival_central_availability, bool) or not isinstance(self.arrival_central_availability,
                                                                                (int, float)) \
                or not 0.0 <= self.arrival_central_availability <= 1.0:
            raise CoreInvariantError("the arrival central drive availability is between 0 and 1 (P2U-1)")
        if isinstance(self.arrival_systemic_stress, bool) or not isinstance(self.arrival_systemic_stress, (int, float)) \
                or not math.isfinite(self.arrival_systemic_stress) or self.arrival_systemic_stress < 0.0:
            raise CoreInvariantError("the arrival systemic stress is finite and at or above 0 (P2V-1)")
        if isinstance(self.arrival_vasodilatory_burden, bool) \
                or not isinstance(self.arrival_vasodilatory_burden, (int, float)) \
                or not math.isfinite(self.arrival_vasodilatory_burden) or self.arrival_vasodilatory_burden < 0.0:
            raise CoreInvariantError("the arrival vasodilatory burden is finite and at or above 0 (P2W-1)")
        for name in ("intrinsic_respiratory_rate", "arrival_bicarbonate", "arrival_paco2"):
            if getattr(self, name) is not None and not (math.isfinite(getattr(self, name)) and getattr(self, name) > 0.0):
                raise CoreInvariantError(f"{name} is finite and positive when declared (P2K-2)")
        if not isinstance(self.rhythm, RhythmState):
            raise CoreInvariantError("the arrival rhythm is a RhythmState")
        if not self.rhythm.pulse_present:
            # Every deviation is read against arrival; an arrival in arrest has no output to read
            # against, and resuscitation is not modelled (proposal Appendix A5).
            raise CoreInvariantError("the core does not start an encounter in arrest")
        if not (self.hb > 0 and self.spo2 > 0 and self.sbp > self.dbp >= 0 and self.hr > 0):
            raise CoreInvariantError("arrival Hb, SpO2 and HR are positive and systolic exceeds diastolic")
        if self.consciousness_level not in (0, 1, 2, 3):
            raise CoreInvariantError("consciousness level is 0-3")
        if not 0.21 <= self.fio2 <= 1.0:
            raise CoreInvariantError("FiO2 is between 0.21 and 1.0")

    def to_dict(self) -> dict:
        data = {item.name: getattr(self, item.name) for item in fields(self)}
        data["rhythm"] = self.rhythm.to_dict()
        data["declared"] = self.declared.to_dict()
        return data

    @classmethod
    def from_dict(cls, data: Mapping) -> "Anchors":
        values = dict(data)
        values["rhythm"] = RhythmState.from_dict(values["rhythm"])
        values["declared"] = FrozenRecord(values.get("declared") or {})
        return cls(**values)


#: The common core's auxiliary dynamic state (P2D-1), by field: what it remembers.
#: It is neither a channel (V..K) nor a derived observable: it is memory the core needs to derive
#: observables and responses over time. Only the integrator changes it, each change recorded with
#: its source (``provenance.AuxiliaryChange``). It is never shown to a resident.
AUXILIARY_FIELDS: Mapping[str, str] = {
    "lactate_excess_mmol_l": "lactate above its clearance baseline that D has produced, or the case declares at "
                             "arrival, and clearance has not yet removed (KD-S1, P2E-2)",
    "sympathetic_drive": "the common sympathetic drive the core holds (KD-S2)",
    "oxygen_demand": "metabolic oxygen demand over the last minute, in units of arrival oxygen delivery: the case's "
                     "baseline times the modifiers the sources declared for that minute (P2E-2)",
    "collapse_burden": "severity x duration of critically low output accumulated toward the terminal-collapse "
                       "criterion (P2E-3); 0 while the collapse rule is off",
    "metabolic_acid_burden": "metabolic acid / bicarbonate-deficit burden (mEq/L): the arrival burden the case's "
                             "bicarbonate declares, plus what the effective oxygen deficit produced, less first-order "
                             "clearance (P2K-2); not lactate, D or pH; constant while the acid-base physiology is off",
    "mechanics_efficiency": "the common respiratory mechanics efficiency (P2S-2): the effective alveolar ventilation one "
                            "breath at the intrinsic-RR frequency moves, relative to the structural reference 1, above "
                            "0 with no upper bound; the case's latent arrival value times every family change since "
                            "(provenance.MechanicsChange); not drive, central depression, RR, G or L; 1 and constant "
                            "while the mechanics candidate is off",
    "respiratory_distress": "the common respiratory distress (P2T-1): non-chemical respiratory afferent / distress "
                            "activation, the mismatch between respiratory demand and the respiratory system's ability to "
                            "meet it plus respiratory / pulmonary afferent stress the gases do not carry; at or above 0 "
                            "with no upper bound, 0 none; the case's latent arrival value plus every family change since "
                            "(provenance.DistressChange); not SpO2, PaCO2, pH, RR, the work-of-breathing observable, the "
                            "mechanics efficiency, G, L, the oxygen deficit, D, shock, pain, anxiety, systemic stress or "
                            "central depression; 0 and constant while both of its readers are UNSET",
    "central_availability": "the common central respiratory drive availability (P2U-1): the share of the excitatory "
                            "respiratory drive the central machinery expresses, 0 (no spontaneous drive) to 1 (no central "
                            "depression), multiplying the profile's structural value; the case's latent arrival value plus "
                            "every family change since (provenance.AvailabilityChange); not the drive, RR, W, PaCO2, "
                            "SpO2, mechanics, distress, consciousness or N; 1 and constant unless a family writes it",
    "systemic_stress": "the common systemic stress (P2V-1): non-respiratory central / adrenergic stress activation "
                       "(hypoglycaemic counter-regulation, ischaemic / coronary stress, severe pain, fever or "
                       "inflammatory stress, authored agitation), at or above 0 with no upper bound, 0 none; the case's "
                       "latent arrival value plus every family change since (provenance.SystemicStressChange); it "
                       "raises the sympathetic HR target only, through its own UNSET gain, upstream of the common "
                       "saturation and the beta-blockade. Not the respiratory distress (that is respiratory afferent "
                       "activation), not the oxygen deficit, D, the baroreflex, hypoxaemia, hypercapnia, the "
                       "respiratory drive, RR, pain, temperature or glucose themselves, and never a residual solved "
                       "from the observed HR; 0 and constant unless a family writes it",
    "vasodilatory_burden": "the common vasodilatory burden (P2W-1): the primary loss of vascular tone a disease "
                           "process causes (anaphylactic or septic vasodilation, a vasodilator drug), at or above 0 "
                           "with no upper bound, 0 none; the case's latent arrival value plus every family change "
                           "since (provenance.VasodilationChange); it lowers the common vascular tone target only, "
                           "through its own UNSET gain, as a factor normalized at arrival, so the arrival tone stays "
                           "1 exactly. Not the compensatory tone response (that answers the oxygen deficit), not T "
                           "itself (the core stays T's only writer), not the volume, the pump, the deficit, D, the "
                           "baroreflex or the systemic stress, and never a residual solved from the observed MAP; 0 "
                           "and constant unless a family writes it",
}


@dataclass(frozen=True)
class AuxiliaryState:
    """Typed, serializable memory owned by the common core (P2D-1); see ``AUXILIARY_FIELDS``."""

    lactate_excess_mmol_l: float = 0.0
    sympathetic_drive: float = 0.0
    oxygen_demand: float = 1.0
    collapse_burden: float = 0.0
    metabolic_acid_burden: float = 0.0
    mechanics_efficiency: float = 1.0
    respiratory_distress: float = 0.0
    central_availability: float = 1.0
    systemic_stress: float = 0.0
    vasodilatory_burden: float = 0.0
    # PHASE2_AMENDMENT_2: the reversible systemic encephalopathy burden F, a share of the maximal impairment in [0, 1]. None
    # is NOT TRACKED (every committed profile), and then the state serializes exactly as it did: this field is not one of
    # AUXILIARY_FIELDS, so no digest of a state that does not carry it changes. It is distinct from D, from N and from
    # the collapse burden, and only a profile that declares the amendment writes it.
    systemic_encephalopathy_burden: float | None = None
    # PHASE2_AMENDMENT_3: the common exogenous vasoconstrictor support, at or above 0 (0 none), in half-maximal units of
    # its tone effect. None is NOT TRACKED (every profile whose reader is UNSET), and then the state serializes exactly
    # as it did: this field is not one of AUXILIARY_FIELDS. It is not T (the core stays T's only writer), not the
    # vasodilatory burden with its sign changed, not volume and not pump; only vasoconstriction changes write it.
    vasoconstrictor_support: float | None = None

    def __post_init__(self):
        for name in AUXILIARY_FIELDS:
            _finite(getattr(self, name), name)
        if self.systemic_encephalopathy_burden is not None:
            _finite(self.systemic_encephalopathy_burden, "systemic_encephalopathy_burden")
            if not 0.0 <= self.systemic_encephalopathy_burden <= 1.0:
                raise CoreInvariantError("the systemic encephalopathy burden is a share between 0 and 1")
        if self.vasoconstrictor_support is not None:
            _finite(self.vasoconstrictor_support, "vasoconstrictor_support")
            if self.vasoconstrictor_support < 0.0:
                raise CoreInvariantError("the vasoconstrictor support is never negative")
        if self.sympathetic_drive < 0:
            # P2D-3: withdrawal of drive lets the rate fall back to the intrinsic rate, never below.
            raise CoreInvariantError("the sympathetic drive is never negative")
        if self.oxygen_demand <= 0:
            raise CoreInvariantError("oxygen demand is positive")
        if self.collapse_burden < 0:
            raise CoreInvariantError("the collapse burden is never negative")
        if self.lactate_excess_mmol_l < 0:
            # P2E-2: D is never negative, so nothing takes lactate below its clearance baseline.
            raise CoreInvariantError("the lactate above its clearance baseline is never negative")
        if self.metabolic_acid_burden < 0:
            # P2K-2: the burden is a bicarbonate deficit; clearance takes it to 0, never below.
            raise CoreInvariantError("the metabolic acid burden is never negative")
        if not self.mechanics_efficiency > 0:
            # P2S-2: the domain is above 0 only; 1 is the structural reference, not a ceiling.
            raise CoreInvariantError("the respiratory mechanics efficiency is above 0")
        if self.respiratory_distress < 0:
            # P2T-1: 0 is none; there is no ceiling (no clinical upper bound is chosen).
            raise CoreInvariantError("the respiratory distress is never negative")
        if not 0.0 <= self.central_availability <= 1.0:
            # P2U-1: 0 is no spontaneous drive, 1 no central depression; nothing is above 1.
            raise CoreInvariantError("the central drive availability is between 0 and 1")
        if self.systemic_stress < 0:
            # P2V-1: 0 is none; there is no ceiling (no clinical upper bound is chosen).
            raise CoreInvariantError("the systemic stress is never negative")
        if self.vasodilatory_burden < 0:
            # P2W-1: 0 is none; there is no ceiling (the tone factor stays positive at any burden, and T's own guard
            # fails closed where a burden would take the target below it).
            raise CoreInvariantError("the vasodilatory burden is never negative")

    def to_dict(self) -> dict:
        data = {name: getattr(self, name) for name in AUXILIARY_FIELDS}
        if self.systemic_encephalopathy_burden is not None:
            data["systemic_encephalopathy_burden"] = self.systemic_encephalopathy_burden
        if self.vasoconstrictor_support is not None:
            data["vasoconstrictor_support"] = self.vasoconstrictor_support
        return data

    @classmethod
    def from_dict(cls, data: Mapping) -> "AuxiliaryState":
        optional = {"systemic_encephalopathy_burden", "vasoconstrictor_support"}
        if not set(AUXILIARY_FIELDS) <= set(data) <= set(AUXILIARY_FIELDS) | optional:
            raise CoreInvariantError(f"auxiliary state names exactly {sorted(AUXILIARY_FIELDS)} (and, only where it is "
                                     f"tracked, {sorted(optional)}), not {sorted(data)}")
        return cls(**{name: data[name] for name in set(data)})


ARRIVAL_AUXILIARY = AuxiliaryState()


#: The shared haemorrhage / circulating-blood state (P2I-2T), by field: what has entered or left
#: the circulation since arrival, by process. Every field is cumulative, so none ever falls.
#: Volumes are mL-equivalent of circulating volume, read against the profile's arrival circulating
#: volume (a provisional normalization, not a measured litre); red cells are in units of the
#: arrival red-cell content (arrival = 1). Only the integrator changes it, each change a
#: ``provenance.BloodChange`` that names its process and its source. It is never shown to a resident.
BLOOD_FIELDS: Mapping[str, str] = {
    "shed_ml": "whole blood lost since arrival, from every haemorrhage source",
    "shed_red_cells": "red-cell content lost with that blood, at the composition the blood had when it left",
    "crystalloid_in_ml": "crystalloid that entered the circulation (each order's intravascular share)",
    "crystalloid_out_ml": "crystalloid that redistributed out of the circulation again",
    "transfused_ml": "circulating volume that packed red cells added",
    "transfused_red_cells": "red-cell content that packed red cells added",
    "refill_ml": "plasma refilled into the circulation from the interstitium (it carries no red cells)",
}
#: What moved V and Hb outside the blood state since arrival: declared probes (scripted events) and the
#: integrator's bounds. They keep the identities V = kappa x C + outside_v and Hb = composition +
#: outside_hb checkable every minute, also after a resume; with no probe and no bound acting both are 0.
BLOOD_OFFSETS: Mapping[str, str] = {
    "outside_v": "V moved by declared probes and bounds, outside the blood state (V units)",
    "outside_hb": "Hb moved by declared probes and bounds, outside the blood state (g/dL)",
}
#: Floating-point noise only, as the integrator's conservation tolerance; not a clinical tolerance.
_BLOOD_TOLERANCE = 1e-9


@dataclass(frozen=True)
class BloodState:
    """Typed, serializable shared blood state owned by the common core (P2I-2T); see ``BLOOD_FIELDS``.

    One haemorrhage process takes whole blood -- volume and red cells together -- out of it;
    crystalloid, packed red cells and plasma refill put volume (and, for red cells, content) in.
    From it the core derives the circulating-volume deviation (``volume_ml``), which V maps by
    one explicit conversion, and the red-cell content (``red_cells``), which with the volume
    gives haemoglobin as a concentration (``derived.blood_haemoglobin``). ``BLOOD_OFFSETS``
    account for what probes and bounds moved outside it.
    """

    shed_ml: float = 0.0
    shed_red_cells: float = 0.0
    crystalloid_in_ml: float = 0.0
    crystalloid_out_ml: float = 0.0
    transfused_ml: float = 0.0
    transfused_red_cells: float = 0.0
    refill_ml: float = 0.0
    outside_v: float = 0.0
    outside_hb: float = 0.0

    def __post_init__(self):
        for name in BLOOD_FIELDS:
            if _finite(getattr(self, name), name) < 0:
                raise CoreInvariantError(f"the cumulative {name} is never negative")
        for name in BLOOD_OFFSETS:
            _finite(getattr(self, name), name)
        if self.crystalloid_out_ml > self.crystalloid_in_ml + _BLOOD_TOLERANCE * max(1.0, self.crystalloid_in_ml):
            raise CoreInvariantError("no more crystalloid leaves the circulation than entered it")
        if self.red_cells <= 0:
            raise CoreInvariantError("the circulation keeps some red-cell content")

    @property
    def volume_ml(self) -> float:
        """Circulating-volume deviation from arrival (mL-equivalent): what entered less what left."""
        return math.fsum((-self.shed_ml, self.crystalloid_in_ml, -self.crystalloid_out_ml, self.transfused_ml,
                          self.refill_ml))

    @property
    def red_cells(self) -> float:
        """Red-cell content in units of the arrival content (arrival = 1)."""
        return math.fsum((1.0, -self.shed_red_cells, self.transfused_red_cells))

    def to_dict(self) -> dict:
        return {name: getattr(self, name) for name in (*BLOOD_FIELDS, *BLOOD_OFFSETS)}

    @classmethod
    def from_dict(cls, data: Mapping) -> "BloodState":
        names = (*BLOOD_FIELDS, *BLOOD_OFFSETS)
        if set(data) != set(names):
            raise CoreInvariantError(f"the blood state names exactly {sorted(names)}, not {sorted(data)}")
        return cls(**{name: data[name] for name in names})


ARRIVAL_BLOOD = BloodState()


@dataclass(frozen=True)
class CoreState:
    """The whole physiological state at the end of ``minute`` (0 = arrival).

    ``internal`` holds each contributor's own state under its source key ("kind:id");
    only that contributor's contribution can replace it. ``aux`` is the core's own memory
    (``AuxiliaryState``), which only the integrator changes. ``fio2`` is a support setting,
    not a channel: proposal §7.3 makes SpO2 a function of G, L, W and FiO2. ``blood`` is the
    shared blood state (``BloodState``, P2I-2T), which only the integrator changes.
    ``terminal_since`` is the minute the rhythm stopped perfusing; resuscitation is not
    modelled (proposal Appendix A5), so it is never cleared.
    """

    minute: int
    V: float
    T: float
    P: float
    R: RhythmState
    L: float
    G: float
    W: float
    D: float
    N: float
    hb: float
    glucose: float
    k: float
    fio2: float
    terminal_since: int | None = None
    internal: FrozenRecord = field(default=EMPTY)
    aux: AuxiliaryState = field(default=ARRIVAL_AUXILIARY)
    blood: BloodState = field(default=ARRIVAL_BLOOD)
    # Unsealed next-stage proposal. None serializes as the exact A8 state.
    assisted_support: "VentilationSupport | None" = None

    def __post_init__(self):
        if isinstance(self.minute, bool) or not isinstance(self.minute, int) or self.minute < 0:
            raise CoreInvariantError("minute is a non-negative integer")
        for channel in SCALAR_CHANNELS:
            _finite(getattr(self, _attribute(channel)), channel.value)
        if not isinstance(self.R, RhythmState):
            raise CoreInvariantError("R is a RhythmState")
        if not 0.21 <= _finite(self.fio2, "fio2") <= 1.0:
            raise CoreInvariantError("FiO2 is between 0.21 and 1.0")
        if self.T <= 0 or self.P <= 0:
            raise CoreInvariantError("tone and pump multipliers stay positive")
        if self.D < 0:
            raise CoreInvariantError("the oxygen-delivery debt is never negative (P2E-2)")
        if (self.terminal_since is None) != self.R.pulse_present:
            raise CoreInvariantError("terminal_since is set exactly when there is no pulse")
        if self.terminal_since is not None and not 0 <= self.terminal_since <= self.minute:
            raise CoreInvariantError("terminal_since lies within the encounter")
        if not isinstance(self.internal, FrozenRecord):
            raise CoreInvariantError("internal state is a FrozenRecord")
        if not isinstance(self.aux, AuxiliaryState):
            raise CoreInvariantError("the core's auxiliary state is an AuxiliaryState")
        if not isinstance(self.blood, BloodState):
            raise CoreInvariantError("the shared blood state is a BloodState")
        if self.assisted_support is not None:
            from .ventilation_support import VentilationSupport
            if not isinstance(self.assisted_support, VentilationSupport):
                raise CoreInvariantError("assisted support is a typed, explicit support setting")
        if any(key.startswith("core_coupling:") for key in self.internal):
            # Before P2D-1 the core kept its memory here; it now lives only in ``aux``.
            raise CoreInvariantError("internal holds contributors' records only; the core's memory is aux")

    def value(self, channel: Channel) -> float:
        if channel is Channel.R:
            raise CoreInvariantError("R is a state machine; read state.R")
        return getattr(self, _attribute(channel))

    def internal_for(self, key: str) -> FrozenRecord:
        value = self.internal.get(key, EMPTY)
        return value if isinstance(value, FrozenRecord) else EMPTY

    def evolve(self, **changes) -> "CoreState":
        return replace(self, **changes)

    def to_dict(self) -> dict:
        data = {"minute": self.minute, "R": self.R.to_dict(), "fio2": self.fio2,
                "terminal_since": self.terminal_since, "internal": self.internal.to_dict(),
                "aux": self.aux.to_dict(), "blood": self.blood.to_dict()}
        if self.assisted_support is not None:
            data["assisted_support"] = self.assisted_support.to_dict()
        for channel in SCALAR_CHANNELS:
            data[_attribute(channel)] = getattr(self, _attribute(channel))
        return data

    @classmethod
    def from_dict(cls, data: Mapping) -> "CoreState":
        values = dict(data)
        values["R"] = RhythmState.from_dict(values["R"])
        values["internal"] = FrozenRecord(values.get("internal") or {})
        if values.get("assisted_support") is not None:
            from .ventilation_support import VentilationSupport
            values["assisted_support"] = VentilationSupport(**values["assisted_support"])
        if "aux" not in values:
            if values.get("minute") != 0:
                raise CoreInvariantError("a state after arrival carries its auxiliary state (P2D-1); this one "
                                         "does not, so it cannot be resumed")
            values["aux"] = ARRIVAL_AUXILIARY
        else:
            values["aux"] = AuxiliaryState.from_dict(values["aux"])
        if "blood" not in values:
            if values.get("minute") != 0:
                raise CoreInvariantError("a state after arrival carries its shared blood state (P2I-2T); this one "
                                         "does not, so it cannot be resumed")
            values["blood"] = ARRIVAL_BLOOD
        else:
            values["blood"] = BloodState.from_dict(values["blood"])
        return cls(**values)

    def digest(self) -> str:
        return digest(self.to_dict())


def _attribute(channel: Channel) -> str:
    return channel.value


def declares_arrival_references(anchors: Anchors) -> bool:
    """Whether the case declares a reference state that moves arrival off the anchored defaults (P2E).

    Such an arrival is built only by ``derived.arrival_state``, which needs the profile.
    """
    return ((anchors.intrinsic_sinus_rate is not None and anchors.intrinsic_sinus_rate != anchors.hr)
            or anchors.metabolic_demand_baseline != 1.0 or anchors.arrival_lactate_excess != 0.0
            or anchors.arrival_oxygen_debt != 0.0)


def anchored_state(anchors: Anchors) -> CoreState:
    """The anchored defaults: every deviation channel at 0, both multipliers at 1, chemistry as authored."""
    return CoreState(minute=0, V=0.0, T=1.0, P=1.0, R=anchors.rhythm, L=0.0, G=0.0, W=0.0, D=0.0,
                     N=0.0, hb=anchors.hb, glucose=anchors.glucose, k=anchors.k, fio2=anchors.fio2)


def initial_state(anchors: Anchors) -> CoreState:
    """Arrival for a case that declares no reference state: the anchored defaults.

    A case that declares an intrinsic sinus rate, a demand baseline or a clearable arrival
    lactate (P2E) is refused here: its arrival is ``derived.arrival_state(anchors, profile)``.
    """
    if declares_arrival_references(anchors):
        raise CoreInvariantError(f"{anchors.case_id}: the case declares arrival reference states; its arrival is "
                                 "derived.arrival_state(anchors, profile), not initial_state")
    return anchored_state(anchors)


def canonical_json(data: Any) -> str:
    """One text for one value: sorted keys, no whitespace, floats as Python repr."""
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data: Any) -> str:
    return hashlib.sha256(canonical_json(data).encode("utf-8")).hexdigest()
