"""Explicit synthetic delivered-breath witness for the unsealed proposal."""
from dataclasses import dataclass

from ..integration import Contribution, Contributor, register
from ..provenance import SettingChange, SourceKind
from ..ventilation_support import ACTIVE, FIELDS_BY_SETTING, VentilationSupport
from .timing import check_window


@register
@dataclass(frozen=True)
class AssistedVentilation(Contributor):
    kind = SourceKind.INTERVENTION
    type_name = "assisted_ventilation_candidate"
    id: str
    start_minute: int
    fio2: float
    delivered_rate: float
    tidal_ml: float
    dead_space_ml: float
    reference_alveolar_l_min: float
    baseline_gradient_mmhg: float
    supported_gradient_mmhg: float
    stop_minute: int | None = None
    post_stop_fio2: float | None = None

    def __post_init__(self):
        check_window(self.start_minute, self.stop_minute, whole_start=True)
        if (self.stop_minute is not None and
                (self.stop_minute <= self.start_minute or self.post_stop_fio2 is None)):
            raise ValueError("ASSISTED_SUPPORT_WITHDRAWAL_REQUIRES_TIME_AND_EXPLICIT_FIO2")
        if self.stop_minute is None and self.post_stop_fio2 is not None:
            raise ValueError("ASSISTED_SUPPORT_WITHDRAWAL_WITHOUT_TIME")
        for value in (self.fio2, self.post_stop_fio2):
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or not .21 <= value <= 1):
                raise ValueError("ASSISTED_SUPPORT_FIO2_INVALID")
        if self.fio2 is None:
            raise ValueError("ASSISTED_SUPPORT_FIO2_REQUIRED")
        VentilationSupport(self.source.key, **{field: getattr(self, field) for field in FIELDS_BY_SETTING.values()})

    def contribute(self, state, minute, signals, anchors, profile):
        changes = {}
        if minute == self.start_minute + 1:
            changes = {ACTIVE: 1.0, "fio2": self.fio2,
                       **{key: getattr(self, field) for key, field in FIELDS_BY_SETTING.items()}}
        elif self.stop_minute is not None and minute == self.stop_minute + 1:
            changes = {ACTIVE: 0.0, "fio2": self.post_stop_fio2}
        return Contribution(settings=tuple(SettingChange(key, value, self.source, minute,
                            "explicit delivered/support witness") for key, value in changes.items()))
