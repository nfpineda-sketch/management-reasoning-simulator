"""Unsealed common-core candidate: explicit delivered ventilation and filling.

This is a proposal for the next stage, not part of the certified A8 tree.
No medicine-, family-, pressure-setting- or device-specific defaults. The
candidate is the passive, controlled breathing witness: the minute's actual
total delivered rate/volume are given, not inferred from an NIV prescription.
Its venous-flow approximation holds regional resistance fixed; explicit
measured pressure gradients before/under support modify filling response,
not blood volume, haemoglobin, pump performance or vascular tone.

There is no CO2 store/time constant or LV-unloading/recruitment/sedation rule.
We reuse the common core's steady-state ventilation/gas relation and let the
existing minute integrator propagate oxygen delivery, debt and reflex effects.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
import math


@dataclass(frozen=True)
class VentilationSupport:
    source_key: str
    delivered_rate: float
    tidal_ml: float
    dead_space_ml: float
    reference_alveolar_l_min: float
    baseline_gradient_mmhg: float
    supported_gradient_mmhg: float

    def __post_init__(self):
        numbers = tuple(v for k, v in asdict(self).items() if k != "source_key")
        if (not isinstance(self.source_key, str) or not self.source_key.startswith("intervention:")
                or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in numbers)
                or min(self.delivered_rate, self.tidal_ml, self.reference_alveolar_l_min,
                       self.baseline_gradient_mmhg, self.supported_gradient_mmhg) <= 0
                or not 0 <= self.dead_space_ml < self.tidal_ml):
            raise ValueError("ASSISTED_SUPPORT_REQUIRES_EXPLICIT_DELIVERED_BREATHS_AND_POSITIVE_PRESSURE_GRADIENTS")

    @property
    def alveolar_l_min(self):
        return self.delivered_rate * (self.tidal_ml - self.dead_space_ml) / 1000

    @property
    def ventilation_capacity(self):
        return self.alveolar_l_min / self.reference_alveolar_l_min

    @property
    def relative_venous_return(self):
        return self.supported_gradient_mmhg / self.baseline_gradient_mmhg

    def to_dict(self):
        return asdict(self)


FIELDS = tuple(k for k in VentilationSupport.__dataclass_fields__ if k != "source_key")
ACTIVE = "assisted_active"
FIELDS_BY_SETTING = {"assisted_" + field: field for field in FIELDS}
SETTINGS = frozenset({ACTIVE, *FIELDS_BY_SETTING})


def after_settings(current, settings, *, acid_base_enabled):
    """Set or withdraw the *complete* support event atomically and by source.

    A simultaneous or stale withdrawal cannot change a later order's support.
    No declaration, no support. The change records travel in MinuteRecord.
    """
    relevant = [s for s in settings if s.setting in SETTINGS]
    if not relevant:
        return current
    if not acid_base_enabled:
        raise ValueError("ASSISTED_SUPPORT_REQUIRES_ACID_BASE")
    sources = {s.source.key for s in relevant}
    values = {s.setting: s.value for s in relevant}
    if (len(sources) != 1 or len(values) != len(relevant)
            or not all(s.source.kind.value == "intervention" for s in relevant)):
        raise ValueError("ASSISTED_SUPPORT_AMBIGUOUS_AT_BOUNDARY")
    source = next(iter(sources))
    stopping = values == {ACTIVE: 0.0}
    if stopping:
        if current is None or current.source_key != source:
            raise ValueError("ASSISTED_SUPPORT_WITHDRAWAL_DOES_NOT_OWN_ACTIVE_SUPPORT")
    elif set(values) != SETTINGS or values[ACTIVE] != 1.0:
        raise ValueError("ASSISTED_SUPPORT_REQUIRES_COMPLETE_SETTING_EVENT")
    # The same event specifies FiO2, including withdrawal. Another oxygen
    # source at this boundary would make the delivered gas indeterminate.
    oxygen = [s for s in settings if s.setting == "fio2"]
    if (len(oxygen) != 1 or oxygen[0].source.key != source or
            not .21 <= oxygen[0].value <= 1.0):
        raise ValueError("ASSISTED_SUPPORT_REQUIRES_UNAMBIGUOUS_FIO2")
    if stopping:
        return None
    return VentilationSupport(source, **{field: values[key] for key, field in FIELDS_BY_SETTING.items()})
