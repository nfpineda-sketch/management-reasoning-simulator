"""PHASE2_AMENDMENT_9: explicit delivered assisted ventilation, CANDIDATE.

No device setting is interpreted as a delivered breath or a filling pressure.
The typed event is optional; predecessors reconstruct by exact local reversals.
No prior sealed source or record is edited in place.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from . import amendment_8 as a8
from . import tone_domain as x1
from . import state as _state

ROOT = a8.ROOT
CORE_DIR = a8.CORE_DIR
REVISION = "PHASE2_AMENDMENT_9"
PREDECESSOR = "PHASE2_AMENDMENT_8"
DECIDED = "2027-01-02"
OWN = ("clinical_core/amendment_9.py", "clinical_core/ventilation_support.py",
       "clinical_core/interventions/assisted_ventilation.py")
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_9.json"
AMENDMENT_8_DIGEST = "ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b"
AMENDMENT_7_DIGEST = a8.AMENDMENT_7_DIGEST
AMENDMENT_6_DIGEST = a8.AMENDMENT_6_DIGEST
AMENDMENT_5_DIGEST = a8.AMENDMENT_5_DIGEST
AMENDMENT_4_DIGEST = a8.AMENDMENT_4_DIGEST
AMENDMENT_3_DIGEST = a8.AMENDMENT_3_DIGEST
AMENDMENT_2_DIGEST = a8.AMENDMENT_2_DIGEST
AMENDMENT_1_DIGEST = a8.AMENDMENT_1_DIGEST
EXECUTABLE_ADDITIONS = ("clinical_core/ventilation_support.py",)
TUPLES_ADDED = {"PACK_DIGEST_EXCLUDED": ("clinical_core/amendment_9.py",)}
NEW_PROFILE_FIELDS = ()
NEW_STATE_FIELDS = ("assisted_support",)
_STATE_FIELDS = _state.CoreState.__dataclass_fields__

REVERSAL = {'clinical_core/decision_pack.py': (('                        "clinical_core/amendment_7.py",\n'
                                     '                        # PHASE2_AMENDMENT_8: su modulo de etapa. Su '
                                     'fisica, `oxygen_cascade.py`, SI es fuente del\n'
                                     '                        # paquete, igual que la de la sexta y la de la '
                                     'septima: es fisica y el digesto debe cubrirla.\n'
                                     '                        "clinical_core/amendment_8.py",\n'
                                     '                        "clinical_core/amendment_9.py")\n'
                                     '\n'
                                     '\n'
                                     'def pack_sources() -> dict[str, str]:\n',
                                     '                        "clinical_core/amendment_7.py",\n'
                                     '                        # PHASE2_AMENDMENT_8: su modulo de etapa. Su '
                                     'fisica, `oxygen_cascade.py`, SI es fuente del\n'
                                     '                        # paquete, igual que la de la sexta y la de la '
                                     'septima: es fisica y el digesto debe cubrirla.\n'
                                     '                        "clinical_core/amendment_8.py")\n'
                                     '\n'
                                     '\n'
                                     'def pack_sources() -> dict[str, str]:\n'),),
 'clinical_core/derived.py': (('        efficiency = profile.ventilation_efficiency\n'
                               '        resting = arrival_paco2(anchors, profile) * '
                               'arrival_alveolar_ventilation(anchors, profile)\n'
                               '    ventilation = alveolar_ventilation(rate, intrinsic, efficiency, '
                               'demand_ratio)\n'
                               '    if state.assisted_support is not None:\n'
                               "        # The sensed drive remains the patient's spontaneous drive. The\n"
                               '        # total observed breaths and effective alveolar ventilation are the\n'
                               '        # explicit delivered quantities, not an efficiency inferred from RR.\n'
                               '        from .ventilation import effective_ventilation\n'
                               '        rate = state.assisted_support.delivered_rate\n'
                               '        ventilation = '
                               'effective_ventilation(state.assisted_support.ventilation_capacity, demand_ratio)\n'
                               '    paco2 = resting / ventilation if ventilation > 0.0 else None\n'
                               '    return Respiration(intrinsic, burden, hco3, drive, rate, efficiency, '
                               'ventilation, resting,\n'
                               '                       paco2, None if paco2 is None else carbonic_ph(hco3, '
                               'paco2))\n',
                               '        efficiency = profile.ventilation_efficiency\n'
                               '        resting = arrival_paco2(anchors, profile) * '
                               'arrival_alveolar_ventilation(anchors, profile)\n'
                               '    ventilation = alveolar_ventilation(rate, intrinsic, efficiency, '
                               'demand_ratio)\n'
                               '    paco2 = resting / ventilation if ventilation > 0.0 else None\n'
                               '    return Respiration(intrinsic, burden, hco3, drive, rate, efficiency, '
                               'ventilation, resting,\n'
                               '                       paco2, None if paco2 is None else carbonic_ph(hco3, '
                               'paco2))\n'),
                              ('    preload_rel = preload_position(state, anchors, profile) / '
                               'preload_position(state, anchors, profile, volume=0.0)\n'
                               '    afterload = 1.0 / (1.0 + profile.afterload_sensitivity * (state.T - 1.0))\n'
                               '    output_rel = state.P * (state.R.output_factor / anchors.rhythm.output_factor) '
                               '* preload_rel * afterload\n'
                               '    if state.assisted_support is not None:\n'
                               '        if not acid_base_active(profile):\n'
                               '            raise CoreInvariantError("assisted support requires the common '
                               'acid-base pathway")\n'
                               '        # Explicit pressure-gradient ratio at fixed venous resistance. This\n'
                               '        # is a preload/flow response, never a fictitious blood loss or P delta.\n'
                               '        output_rel *= state.assisted_support.relative_venous_return\n'
                               '    pressure_rel = output_rel * state.T\n'
                               '    oxygen = (max(0.0, state.fio2 - profile.room_air_fio2) - max(0.0, '
                               'anchors.fio2 - profile.room_air_fio2))\n'
                               '    spo2 = min(100.0, max(0.0, anchors.spo2 + profile.spo2_per_fio2 * oxygen))\n',
                               '    preload_rel = preload_position(state, anchors, profile) / '
                               'preload_position(state, anchors, profile, volume=0.0)\n'
                               '    afterload = 1.0 / (1.0 + profile.afterload_sensitivity * (state.T - 1.0))\n'
                               '    output_rel = state.P * (state.R.output_factor / anchors.rhythm.output_factor) '
                               '* preload_rel * afterload\n'
                               '    pressure_rel = output_rel * state.T\n'
                               '    oxygen = (max(0.0, state.fio2 - profile.room_air_fio2) - max(0.0, '
                               'anchors.fio2 - profile.room_air_fio2))\n'
                               '    spo2 = min(100.0, max(0.0, anchors.spo2 + profile.spo2_per_fio2 * '
                               'oxygen))\n')),
 'clinical_core/integration.py': (('    from . import interventions, logistics, modules, vascular_support  # '
                                   'noqa: F401\n'
                                   '    data = dict(spec)\n'
                                   '    name = data.pop("type")\n'
                                   '    if name == "assisted_ventilation_candidate":\n'
                                   '        from .interventions import assisted_ventilation  # noqa: F401\n'
                                   '\n'
                                   '    if name not in _REGISTRY:\n'
                                   '        raise ProvenanceError(f"no contributor type {name!r}")\n'
                                   '    cls = _REGISTRY[name]\n',
                                   '    from . import interventions, logistics, modules, vascular_support  # '
                                   'noqa: F401\n'
                                   '    data = dict(spec)\n'
                                   '    name = data.pop("type")\n'
                                   '    if name not in _REGISTRY:\n'
                                   '        raise ProvenanceError(f"no contributor type {name!r}")\n'
                                   '    cls = _REGISTRY[name]\n'),
                                  ('    fio2 = _setting_after(state.fio2, "fio2", settings)\n'
                                   '    terminal = state.terminal_since if state.terminal_since is not None else '
                                   '(None if rhythm.pulse_present else minute)\n'
                                   '    new_internal = state.internal.updated(**internal) if internal else '
                                   'state.internal\n'
                                   '    from .ventilation_support import after_settings\n'
                                   '    assisted_support = after_settings(state.assisted_support, settings, '
                                   'acid_base_enabled=acid_base_active(profile))\n'
                                   '    new_state = state.evolve(minute=minute, R=rhythm, fio2=fio2, '
                                   'terminal_since=terminal, internal=new_internal,\n'
                                   '                             assisted_support=assisted_support,\n'
                                   '                             blood=blood, **values)\n'
                                   '    withdrawn = _no_repayment_across(debt, new_state, anchors, profile, '
                                   'demand)\n'
                                   '    if withdrawn is not None:\n',
                                   '    fio2 = _setting_after(state.fio2, "fio2", settings)\n'
                                   '    terminal = state.terminal_since if state.terminal_since is not None else '
                                   '(None if rhythm.pulse_present else minute)\n'
                                   '    new_internal = state.internal.updated(**internal) if internal else '
                                   'state.internal\n'
                                   '    new_state = state.evolve(minute=minute, R=rhythm, fio2=fio2, '
                                   'terminal_since=terminal, internal=new_internal,\n'
                                   '                             blood=blood, **values)\n'
                                   '    withdrawn = _no_repayment_across(debt, new_state, anchors, profile, '
                                   'demand)\n'
                                   '    if withdrawn is not None:\n'),
                                  ('                          mechanics=tuple(mechanics), '
                                   'distress=tuple(distress), availability=tuple(availability),\n'
                                   '                          systemic_stress=tuple(systemic_stress), '
                                   'vasodilation=tuple(vasodilation),\n'
                                   '                          vasoconstriction=tuple(vasoconstriction))\n'
                                   '    if new_state.assisted_support != after_settings(state.assisted_support, '
                                   'record.settings,\n'
                                   '                                                     '
                                   'acid_base_enabled=acid_base_active(profile)):\n'
                                   '        raise ProvenanceError("assisted support changed outside the recorded '
                                   'source setting")\n'
                                   '    _check_conservation(state, new_state, record)\n'
                                   '    _check_blood(state, new_state, record, anchors, profile)\n'
                                   '    derive(new_state, anchors, profile)   # the observation invariants hold, '
                                   'or this minute fails\n',
                                   '                          mechanics=tuple(mechanics), '
                                   'distress=tuple(distress), availability=tuple(availability),\n'
                                   '                          systemic_stress=tuple(systemic_stress), '
                                   'vasodilation=tuple(vasodilation),\n'
                                   '                          vasoconstriction=tuple(vasoconstriction))\n'
                                   '    _check_conservation(state, new_state, record)\n'
                                   '    _check_blood(state, new_state, record, anchors, profile)\n'
                                   '    derive(new_state, anchors, profile)   # the observation invariants hold, '
                                   'or this minute fails\n')),
 'clinical_core/provenance.py': (('\n'
                                  '\n'
                                  '#: Support settings the core reads but that are not channels (proposal §7.3).\n'
                                  'from .ventilation_support import SETTINGS as ASSISTED_SETTINGS\n'
                                  'SETTINGS = frozenset({"fio2", *ASSISTED_SETTINGS})\n'
                                  '\n'
                                  '\n'
                                  '@dataclass(frozen=True)\n',
                                  '\n'
                                  '\n'
                                  '#: Support settings the core reads but that are not channels (proposal §7.3).\n'
                                  'SETTINGS = frozenset({"fio2"})\n'
                                  '\n'
                                  '\n'
                                  '@dataclass(frozen=True)\n'),),
 'clinical_core/state.py': (('    internal: FrozenRecord = field(default=EMPTY)\n'
                             '    aux: AuxiliaryState = field(default=ARRIVAL_AUXILIARY)\n'
                             '    blood: BloodState = field(default=ARRIVAL_BLOOD)\n'
                             '    # Unsealed next-stage proposal. None serializes as the exact A8 state.\n'
                             '    assisted_support: "VentilationSupport | None" = None\n'
                             '\n'
                             '    def __post_init__(self):\n'
                             '        if isinstance(self.minute, bool) or not isinstance(self.minute, int) or '
                             'self.minute < 0:\n',
                             '    internal: FrozenRecord = field(default=EMPTY)\n'
                             '    aux: AuxiliaryState = field(default=ARRIVAL_AUXILIARY)\n'
                             '    blood: BloodState = field(default=ARRIVAL_BLOOD)\n'
                             '\n'
                             '    def __post_init__(self):\n'
                             '        if isinstance(self.minute, bool) or not isinstance(self.minute, int) or '
                             'self.minute < 0:\n'),
                            ('            raise CoreInvariantError("the core\'s auxiliary state is an '
                             'AuxiliaryState")\n'
                             '        if not isinstance(self.blood, BloodState):\n'
                             '            raise CoreInvariantError("the shared blood state is a BloodState")\n'
                             '        if self.assisted_support is not None:\n'
                             '            from .ventilation_support import VentilationSupport\n'
                             '            if not isinstance(self.assisted_support, VentilationSupport):\n'
                             '                raise CoreInvariantError("assisted support is a typed, explicit '
                             'support setting")\n'
                             '        if any(key.startswith("core_coupling:") for key in self.internal):\n'
                             '            # Before P2D-1 the core kept its memory here; it now lives only in '
                             '``aux``.\n'
                             '            raise CoreInvariantError("internal holds contributors\' records only; '
                             'the core\'s memory is aux")\n',
                             '            raise CoreInvariantError("the core\'s auxiliary state is an '
                             'AuxiliaryState")\n'
                             '        if not isinstance(self.blood, BloodState):\n'
                             '            raise CoreInvariantError("the shared blood state is a BloodState")\n'
                             '        if any(key.startswith("core_coupling:") for key in self.internal):\n'
                             '            # Before P2D-1 the core kept its memory here; it now lives only in '
                             '``aux``.\n'
                             '            raise CoreInvariantError("internal holds contributors\' records only; '
                             'the core\'s memory is aux")\n'),
                            ('        data = {"minute": self.minute, "R": self.R.to_dict(), "fio2": self.fio2,\n'
                             '                "terminal_since": self.terminal_since, "internal": '
                             'self.internal.to_dict(),\n'
                             '                "aux": self.aux.to_dict(), "blood": self.blood.to_dict()}\n'
                             '        if self.assisted_support is not None:\n'
                             '            data["assisted_support"] = self.assisted_support.to_dict()\n'
                             '        for channel in SCALAR_CHANNELS:\n'
                             '            data[_attribute(channel)] = getattr(self, _attribute(channel))\n'
                             '        return data\n',
                             '        data = {"minute": self.minute, "R": self.R.to_dict(), "fio2": self.fio2,\n'
                             '                "terminal_since": self.terminal_since, "internal": '
                             'self.internal.to_dict(),\n'
                             '                "aux": self.aux.to_dict(), "blood": self.blood.to_dict()}\n'
                             '        for channel in SCALAR_CHANNELS:\n'
                             '            data[_attribute(channel)] = getattr(self, _attribute(channel))\n'
                             '        return data\n'),
                            ('        values = dict(data)\n'
                             '        values["R"] = RhythmState.from_dict(values["R"])\n'
                             '        values["internal"] = FrozenRecord(values.get("internal") or {})\n'
                             '        if values.get("assisted_support") is not None:\n'
                             '            from .ventilation_support import VentilationSupport\n'
                             '            values["assisted_support"] = '
                             'VentilationSupport(**values["assisted_support"])\n'
                             '        if "aux" not in values:\n'
                             '            if values.get("minute") != 0:\n'
                             '                raise CoreInvariantError("a state after arrival carries its '
                             'auxiliary state (P2D-1); this one "\n',
                             '        values = dict(data)\n'
                             '        values["R"] = RhythmState.from_dict(values["R"])\n'
                             '        values["internal"] = FrozenRecord(values.get("internal") or {})\n'
                             '        if "aux" not in values:\n'
                             '            if values.get("minute") != 0:\n'
                             '                raise CoreInvariantError("a state after arrival carries its '
                             'auxiliary state (P2D-1); this one "\n'))}

CORE_AT_AMENDMENT_8 = {'clinical_core/decision_pack.py': '6bad82378648ce0c07934c3d285e0bd521dd11cd1ed8aac56af3a1c2218e34ab',
 'clinical_core/derived.py': 'c565f99bfeeef45c696af3923acc1d6e28c7a3c00510121228a4329853c0a6a6',
 'clinical_core/integration.py': '194a0c32f0d9526fbf53fd5022d0edf8c4d2c6d49c4aca2401731418eb9fa9b3',
 'clinical_core/provenance.py': 'c5c9df69157f5dd9a1f718e40ba9bbf1b92cfc52935c4af4517c101cca014070',
 'clinical_core/state.py': '25131908b19baa85ec5f68be663b3127a845d82ece01884e1d301070ed4457f7'}
PHYSICS_REVERSAL = REVERSAL
CORE_AT_AMENDMENT_8_PHYSICS = CORE_AT_AMENDMENT_8

_A8_OWN = a8.OWN
#: Files this stage changed that the EIGHTH amendment did not: none. Both PHYSICS files were already that stage's,
#: so its declared reversal already names them and this stage only redirects where that stage reads the live text.
NEW_COMMON = tuple(name for name in REVERSAL if name not in a8.REVERSAL)
#: The real reader of the live package, captured at import, as every stage does.
_REAL_LIVE_CORE_SOURCES = a8._REAL_LIVE_CORE_SOURCES


def _live_text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _live(relative: str) -> str:
    """Indirect on purpose, as in every stage: a probe replaces this to mutate a protected source."""
    return _live_text(relative)


def _reverse(relative: str, text: str) -> tuple[str, list]:
    problems = []
    for live, before in REVERSAL[relative]:
        if text.count(live) != 1:
            problems.append(f"{relative}: a declared replacement occurs {text.count(live)} times")
            continue
        text = text.replace(live, before)
    return text, problems


def proved(relative: str, text: str | None = None) -> bool:
    back, problems = _reverse(relative, _live(relative) if text is None else text)
    return not problems and hashlib.sha256(back.encode("utf-8")).hexdigest() == CORE_AT_AMENDMENT_8[relative]


def proofs() -> dict:
    return {relative: proved(relative) for relative in REVERSAL}


def a8_text(relative: str) -> str:
    """The eighth amendment's file: the live one with this stage's declared insertions reversed (proven)."""
    if relative in REVERSAL:
        text = _live(relative)          # one read only: reading it twice is the 2**n of TD-615
        if not proved(relative, text):
            raise AssertionError(f"{relative} is not the eighth amendment's file plus PHASE2_AMENDMENT_9's "
                                 f"insertions")
        return _reverse(relative, text)[0]
    return _live(relative)


def a8_bytes(relative: str) -> bytes:
    return a8_text(relative).encode("utf-8")


def a8_sources(sources: dict) -> dict:
    """A ``path -> sha256`` map of the live package, as the EIGHTH amendment's tree would hold it."""
    out = {k: v for k, v in sources.items() if k not in OWN}
    for relative, sha in CORE_AT_AMENDMENT_8.items():
        if relative in out and proved(relative):
            out[relative] = sha
    return out


def live_core_sources() -> dict:
    return _REAL_LIVE_CORE_SOURCES()


def amended_core_digest_now() -> str:
    """The digest of the amended tree, this stage's files included. Its candidate value is recorded outside the
    package."""
    from . import amendment_1 as a1
    return a1.core_digest(live_core_sources())


def amendment_8_digest_now() -> str:
    """The EIGHTH amendment's digest RECOMPUTED from the live tree by reversing this stage's declared insertions."""
    from . import amendment_1 as a1
    return a1.core_digest(a8_sources(live_core_sources()))


def _through(call, *args):
    """Any ancestor's own answer, read THROUGH this stage: install this stage's view on the eighth, then ask it.

    A stage can only undo its own insertions, so an ancestor asked directly would read the live bytes -- which this
    stage changed -- and its reversal would find nothing. The chain is composed, never copied from a constant.
    """
    patcher = x1._Patcher()
    try:
        _install_a8_functions(patcher)
        return call(*args)
    finally:
        patcher.restore()


def amendment_7_digest_now():
    return _through(a8.amendment_7_digest_now)


def amendment_6_digest_now() -> str:
    """The SEVENTH amendment's digest, recomputed through this stage and the eighth."""
    return _through(a8.amendment_6_digest_now)


def amendment_5_digest_now() -> str:
    return _through(a8.amendment_5_digest_now)


def amendment_4_digest_now() -> str:
    return _through(a8.amendment_4_digest_now)


def amendment_3_digest_now() -> str:
    return _through(a8.amendment_3_digest_now)


def amendment_2_digest_now() -> str:
    return _through(a8.amendment_2_digest_now)


def _bytes_of(text_of, lower_bytes, relative: str) -> bytes:
    """An ancestor's file in BYTES, with this stage's declared insertions reversed whichever way the caller came.

    The same door the eighth amendment opened for the same reason (``TD-762``): a file this stage declares goes
    through the composed TEXT door, and a file it does not declare goes to the stage below exactly as before.
    """
    return text_of(relative).encode("utf-8") if relative in REVERSAL else _through(lower_bytes, relative)


def a7_text(relative: str) -> str:
    return _through(a8.a7_text, relative)


def a7_bytes(relative: str) -> bytes:
    return _bytes_of(a7_text, a8.a7_bytes, relative)


def a6_text(relative: str) -> str:
    """The SEVENTH amendment's file, read through this stage."""
    return _through(a8.a6_text, relative)


def a6_bytes(relative: str) -> bytes:
    return _bytes_of(a6_text, a8.a6_bytes, relative)


def a5_text(relative: str) -> str:
    return _through(a8.a5_text, relative)


def a5_bytes(relative: str) -> bytes:
    return _bytes_of(a5_text, a8.a5_bytes, relative)


def a4_text(relative: str) -> str:
    return _through(a8.a4_text, relative)


def a4_bytes(relative: str) -> bytes:
    return _bytes_of(a4_text, a8.a4_bytes, relative)


def a2_text(relative: str) -> str:
    return _through(a8.a2_text, relative)


def a2_bytes(relative: str) -> bytes:
    return _bytes_of(a2_text, a8.a2_bytes, relative)


def amendment_7_verifies():
    return _through(a8.amendment_7_verifies)


def amendment_6_verifies() -> dict:
    return _through(a8.amendment_6_verifies)


def amendment_5_verifies() -> dict:
    return _through(a8.amendment_5_verifies)


def amendment_4_verifies() -> dict:
    return _through(a8.amendment_4_verifies)


def amendment_3_verifies() -> dict:
    return _through(a8.amendment_3_verifies)


def amendment_2_verifies() -> dict:
    return _through(a8.amendment_2_verifies)


def amendment_1_verifies() -> dict:
    return _through(a8.amendment_1_verifies)


def closure_sources_of(sources: dict) -> dict:
    """The closure's source map rebuilt from the LIVE hashes, through this stage and every reversal below it.

    This stage substitutes its own declared files in the map FIRST -- the map arrives from the caller, so installing
    the view is not enough -- and only then asks the stage below. Idempotent on purpose, for the same reason the
    eighth amendment's is.
    """
    return _through(a8.closure_sources_of, a8_sources(sources))


def _earlier_state_repr(self) -> str:
    # A frozen predecessor hashes reference courses with default=str. The
    # generated repr retains later dataclass fields even when they are UNSET.
    # Restore the A8 state representation, just as A4 restores Anchors.
    shown = ", ".join(f"{name}={getattr(self, name)!r}" for name, field in _STATE_FIELDS.items()
                      if name not in NEW_STATE_FIELDS and field.repr)
    return f"{type(self).__qualname__}({shown})"


def _hide_the_state_fields(patch) -> None:
    patch.setattr(_state.CoreState, "__dataclass_fields__",
                  {name: field for name, field in _STATE_FIELDS.items()
                   if name not in NEW_STATE_FIELDS})
    patch.setattr(_state.CoreState, "__repr__", _earlier_state_repr)


def _widen_a8_view(patch) -> None:
    """Everything the eighth amendment's own view needs to read THROUGH this stage: its text, its source map and its
    listing of the package, plus its own files hidden from the earlier listings."""
    patch.setattr(a8, "OWN", tuple(_A8_OWN) + OWN)
    patch.setattr(a8, "_live", a8_text)
    patch.setattr(a8, "_live_text", a8_text)
    patch.setattr(a8, "_REAL_LIVE_CORE_SOURCES", lambda: a8_sources(_REAL_LIVE_CORE_SOURCES()))
    # No profile field is added. Serialized states omit unset support, but
    # the earlier dataclass shape and repr also belong to the frozen view.
    _hide_the_state_fields(patch)


class _A8File(type(CORE_DIR)):
    """A source of the tree this view rebuilds, as the EIGHTH amendment left it, for a reader that reaches it by
    path. It IS a ``Path`` on purpose (``TD-762``): a wrapper that is not one is silently skipped and the views stop
    composing."""

    @property
    def relative(self):
        return self.relative_to(ROOT).as_posix()

    def read_text(self, encoding="utf-8"):
        return a8_text(self.relative)

    def read_bytes(self):
        return a8_bytes(self.relative)


class _A8Dir(type(CORE_DIR)):
    """The repository or package directory as the EIGHTH amendment left it. It IS a ``Path`` on purpose, for the
    same reason the eighth stage's class is."""

    def _of_this_tree(self, relative) -> bool:
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)

    def _own_hidden(self, paths):
        kept = []
        for item in paths:
            try:
                relative = item.relative_to(ROOT).as_posix()
            except ValueError:
                relative = None
            if relative not in OWN:
                kept.append(_A8File(ROOT / relative) if self._of_this_tree(relative) else item)
        return iter(kept)

    def glob(self, pattern):
        return self._own_hidden(sorted(super().glob(pattern)))

    def rglob(self, pattern):
        return self._own_hidden(sorted(super().rglob(pattern)))

    def iterdir(self):
        return self._own_hidden(sorted(super().iterdir()))

    def __truediv__(self, name):
        target = super().__truediv__(name)
        try:
            relative = target.relative_to(ROOT).as_posix()
        except ValueError:
            relative = None
        return _A8File(ROOT / relative) if self._of_this_tree(relative) else target


def _install_a8_paths(patch) -> None:
    """Every closed module's path attributes, so a reader that reaches the package BY PATH sees the eighth
    amendment's tree: its text for the files this stage changed and its listing without this stage's own files.

    ``amendment_1`` is in the list for the reason the eighth stage found by measurement: the closure's standing
    guard ``amendment_1.common_untouched()`` reads each closure source through ``amendment_1.ROOT``, and no stage
    wraps that attribute by itself.
    """
    from . import amendment_1 as a1
    from . import calibration as _calibration
    for module in a1._imported_closed_modules() + [_calibration, a1.bf, a1, a8]:
        for attribute in a1._PATH_ATTRIBUTES:
            value = getattr(module, attribute, None)
            if isinstance(value, Path):
                patch.setattr(module, attribute, _A8Dir(value))


def _install_a8_functions(patch) -> None:
    """The eighth amendment's own functions reading its own tree, by text and by path. Everything that stage then
    does to the seventh, the fifth and every one below composes on top of this, unchanged."""
    _widen_a8_view(patch)
    _install_a8_paths(patch)


def historical_closure_verifies() -> dict:
    """The closure's own verdict, recomputed through this stage and every one below it."""
    return _through(a8.historical_closure_verifies)


def historical_closure_digest_now() -> str:
    return _through(a8.historical_closure_digest_now)


def amendment_8_verifies() -> dict:
    """This stage's own verdict about its predecessor: the EIGHTH amendment's digest, recomputed from the live tree."""
    recomputed = amendment_8_digest_now()
    return {"member": PREDECESSOR, "certified": AMENDMENT_8_DIGEST, "recomputed": recomputed,
            "verifies": recomputed == AMENDMENT_8_DIGEST, "reversal_proved": proofs()}


def chain(patch) -> None:
    """For the closed packages' test fixtures: the Phase-2 closure's view, read through this stage."""
    _widen_a8_view(patch)
    _install_a8_paths(patch)
    a8.chain(patch)


def tree(patch) -> None:
    """The whole closure tree for the closed packages' own analysis and tests, read through this stage."""
    _widen_a8_view(patch)
    _install_a8_paths(patch)
    a8.tree(patch)


def amendment_8_tree(patch) -> None:
    """The tree as the EIGHTH amendment left it, for that amendment's own tests: its files by text and by path, its
    digest by its own definition, its listings without this stage's files, and its shape (without this stage's
    profile field). This is the PREDECESSOR's tree, which is what this stage alone knows how to rebuild."""
    _widen_a8_view(patch)
    _install_a8_paths(patch)


def amendment_7_tree(patch) -> None:
    _install_a8_functions(patch)
    a8.amendment_7_tree(patch)


def amendment_6_tree(patch) -> None:
    """The tree as the SEVENTH amendment left it, read THROUGH this stage and the eighth: a stage only knows how to
    undo ITS OWN insertions, so the eighth's view composes on top of this one's."""
    _install_a8_functions(patch)
    a8.amendment_6_tree(patch)


def amendment_5_tree(patch) -> None:
    _install_a8_functions(patch)
    a8.amendment_5_tree(patch)


def amendment_4_tree(patch) -> None:
    _install_a8_functions(patch)
    a8.amendment_4_tree(patch)


def amendment_3_tree(patch) -> None:
    _install_a8_functions(patch)
    a8.amendment_3_tree(patch)


def amendment_2_tree(patch) -> None:
    _install_a8_functions(patch)
    a8.amendment_2_tree(patch)


def amendment_1_tree(patch) -> None:
    _install_a8_functions(patch)
    a8.amendment_1_tree(patch)


class closure_view:
    """The whole closure tree while a historical verification runs, outside a test (no monkeypatch there)."""

    def __enter__(self):
        self.patch = x1._Patcher()
        try:
            tree(self.patch)
        except BaseException:
            self.patch.restore()
            raise
        return self

    def __exit__(self, *exc):
        self.patch.restore()
        return False



def statement() -> dict:
    return {"revision": REVISION, "predecessor": PREDECESSOR, "decided": DECIDED,
            "own": list(OWN), "stands_on": {f"PHASE2_AMENDMENT_{i}": globals()[f"AMENDMENT_{i}_DIGEST"]
                                          for i in range(1, 9)},
            "adds": {"profile_fields": [], "state_fields_added": list(NEW_STATE_FIELDS),
                     "default": None, "source_owned_complete_settings": True},
            "magnitudes_introduced": [], "reversal_proved": proofs(),
            "tuples_added": {k: list(v) for k, v in TUPLES_ADDED.items()},
            "executable_additions": list(EXECUTABLE_ADDITIONS),
            "calibrated": False, "approved": False}
