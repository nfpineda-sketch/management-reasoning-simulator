"""PHASE2_AMENDMENT_4: the formal successor stage of PHASE2_AMENDMENT_3 (shadow only).

The historical Phase-2 closure (d2cca46, digest 22b90a6f...), PHASE2_AMENDMENT_1 (10b45ce2..., certified),
PHASE2_AMENDMENT_2 (a0af7d08..., certified) and PHASE2_AMENDMENT_3 (867bac09..., certified) are NOT rewritten here.
This stage follows the third the way that one followed the second: it DECLARES what it inserted into the three common
files it changed (``state.py``, ``derived.py``, ``decision_pack.py``), so the third amendment's files are rebuilt from
the live ones by reversing those insertions and proven by their SHA; the stages before it are rebuilt from those by
their own declared reversals, so the closure and every stage in between keep reconstructing exactly and every digest
recomputes to the value it was certified at.

WHAT THIS STAGE ADDS TO THE PHYSIOLOGY. ``chronotropic_reserve.py`` (its own file): the CHRONOTROPIC RESERVE as an
INDIVIDUAL PATIENT CHARACTERISTIC -- how far a sympathetic drive can take THIS patient's sinus rate above their own
resting rate -- as the anchor ``chronotropic_reserve_bpm``, ``None`` by default. Undeclared, the family's
``sinus_rate_ceiling_bpm`` stands exactly as before, so every committed behaviour of every family is unchanged bit for
bit. That file states what the reserve is and, as explicitly, what it is NOT: not age, not pharmacological blockade,
not a disease mechanism, not an initial condition of one encounter, and not a knob for one family.

WHY IT IS NOT A CASE PARAMETER. It is a CANDIDATE INPUT, outside ``state.CASE_PARAMETERS`` and outside the migration
registry, on the same terms as the seven candidates before it (acid-base, lung water, mechanics, distress, central
availability, systemic stress, vasodilatory burden). So no case-parameter provenance, no golden record and no decision
pack output changes because of it, and adopting it for a family stays a faculty decision.

NOTHING IS CALIBRATED AND NOTHING IS ATTACHED. No reserve is declared for any case here, no band is approved and no
authority is widened. This stage adds the lever only.

The amended core's own digest lives OUTSIDE this package (the amendment record and the runtime's lineage), because it
covers this file too.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from . import amendment_3 as a3
from . import chronotropic_reserve as x4
from . import state as _state
from . import tone_domain as x1

ROOT = a3.ROOT
CORE_DIR = a3.CORE_DIR
REVISION = "PHASE2_AMENDMENT_4"
PREDECESSOR = "PHASE2_AMENDMENT_3"
DECIDED = "2026-12-19"
OWN = ("clinical_core/amendment_4.py", "clinical_core/chronotropic_reserve.py")
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_4.json"
#: The certified digests this stage stands on: immutable, named here to be VERIFIED, never to be replaced.
AMENDMENT_3_DIGEST = "867bac09e09bb5c04629e73fbbdec0f7e1f100da17ef8966f580ba91067a7c9c"
AMENDMENT_2_DIGEST = a3.AMENDMENT_2_DIGEST
AMENDMENT_1_DIGEST = a3.AMENDMENT_1_DIGEST
#: What this stage adds to the EXECUTABLE core -- the modules ``clinical_core.integration`` actually loads. The Phase-2
#: closure's record names five and is sealed: it is never rewritten, so the growth is declared HERE instead. This is the
#: first stage whose own file is reached by the integration step, because ``derived.py`` imports the reserve to read it;
#: the stages before it added analysis modules that nothing executable imports. A guard that checks the executable set
#: reads the closure's five plus every stage's declared additions, so the record stays exact and the growth stays
#: provenanced.
EXECUTABLE_ADDITIONS = ("clinical_core/chronotropic_reserve.py",)
#: What the stage registers, as each stage did: its stage module is not a source of the decision pack.
TUPLES_ADDED = {"PACK_DIGEST_EXCLUDED": ("clinical_core/amendment_4.py",)}
#: The name this stage adds to the live Anchors, which every earlier tree's view leaves out.
NEW_ANCHOR_FIELD = x4.NEW_ANCHOR

#: What this stage inserted, as (live text, text before): reversing them in order gives the third amendment's file.
REVERSAL = {'clinical_core/decision_pack.py': (('    sympathetic = (sympathetic_increment(state.aux.sympathetic_drive, '
                                     'intrinsic, anchors.beta_blockade, profile,\n'
                                     '                                        anchors.chronotropic_reserve_bpm)\n'
                                     '                   if item.rhythm is RhythmCode.SINUS else 0.0)',
                                     '    sympathetic = (sympathetic_increment(state.aux.sympathetic_drive, '
                                     'intrinsic, anchors.beta_blockade, profile)\n'
                                     '                   if item.rhythm is RhythmCode.SINUS else 0.0)'),
                                    ('                        "clinical_core/amendment_1.py", '
                                     '"clinical_core/amendment_2.py",\n'
                                     '                        "clinical_core/amendment_3.py", '
                                     '"clinical_core/amendment_4.py")',
                                     '                        "clinical_core/amendment_1.py", '
                                     '"clinical_core/amendment_2.py",\n'
                                     '                        "clinical_core/amendment_3.py")')),
 'clinical_core/derived.py': (('def sinus_rate_reserve(base_rate: float, profile: CoreProfile, reserve_bpm: float | '
                               'None = None) -> float:\n'
                               '    """HR_RESERVE (P2I-2AF): how far the sympathetic increment can take a sinus base '
                               'rate, ceiling - base rate.\n'
                               '\n'
                               "    PHASE2_AMENDMENT_4: ``reserve_bpm`` is the PATIENT's own reserve when the case "
                               'declares one. Undeclared (None, the\n'
                               "    default) the family's ceiling stands exactly as before, so no committed "
                               'behaviour moves.\n'
                               '    """\n'
                               '    reserve = _chronotropic.reserve_bpm(base_rate, profile.sinus_rate_ceiling_bpm, '
                               'reserve_bpm)\n'
                               '    if not reserve > 0.0:\n'
                               '        raise CoreInvariantError(f"the sinus base rate {base_rate!r} is not below '
                               'the sinus-rate ceiling "\n'
                               '                                 f"{profile.sinus_rate_ceiling_bpm!r}")\n'
                               '    return reserve',
                               'def sinus_rate_reserve(base_rate: float, profile: CoreProfile) -> float:\n'
                               '    """HR_RESERVE (P2I-2AF): how far the sympathetic increment can take a sinus base '
                               'rate, ceiling - base rate."""\n'
                               '    reserve = profile.sinus_rate_ceiling_bpm - base_rate\n'
                               '    if not reserve > 0.0:\n'
                               '        raise CoreInvariantError(f"the sinus base rate {base_rate!r} is not below '
                               'the sinus-rate ceiling "\n'
                               '                                 f"{profile.sinus_rate_ceiling_bpm!r}")\n'
                               '    return reserve'),
                              ('def sympathetic_increment(drive: float, base_rate: float, beta_blockade: float, '
                               'profile: CoreProfile,\n'
                               '                         reserve_bpm: float | None = None) -> float:',
                               'def sympathetic_increment(drive: float, base_rate: float, beta_blockade: float, '
                               'profile: CoreProfile) -> float:'),
                              ('    reserve = sinus_rate_reserve(base_rate, profile, reserve_bpm)\n'
                               '    return reserve * math.tanh(unconstrained_increment(drive, beta_blockade, '
                               'profile) / reserve)',
                               '    reserve = sinus_rate_reserve(base_rate, profile)\n'
                               '    return reserve * math.tanh(unconstrained_increment(drive, beta_blockade, '
                               'profile) / reserve)'),
                              ('        pulse_rate = rhythm.rate_bpm + '
                               'sympathetic_increment(sympathetic_drive(state, anchors, profile),\n'
                               '                                                             rhythm.rate_bpm, '
                               'anchors.beta_blockade, profile,\n'
                               '                                                             '
                               'anchors.chronotropic_reserve_bpm)',
                               '        pulse_rate = rhythm.rate_bpm + '
                               'sympathetic_increment(sympathetic_drive(state, anchors, profile),\n'
                               '                                                             rhythm.rate_bpm, '
                               'anchors.beta_blockade, profile)'),
                              ('        sinus_rate_reserve(state.R.rate_bpm, profile, '
                               'anchors.chronotropic_reserve_bpm)',
                               '        sinus_rate_reserve(state.R.rate_bpm, profile)'),
                              ('from . import chronotropic_reserve as _chronotropic\n'
                               'from .state import (CASE_PARAMETERS, UNMAPPED, Anchors, AuxiliaryState, BloodState, '
                               'CoreInvariantError, CoreState,',
                               'from .state import (CASE_PARAMETERS, UNMAPPED, Anchors, AuxiliaryState, BloodState, '
                               'CoreInvariantError, CoreState,')),
 'clinical_core/state.py': (('    "physiological_reference": ("intrinsic_sinus_rate", "metabolic_demand_baseline", '
                             '"reference_preload_fraction",\n'
                             '                                "beta_blockade", "pump_reserve", '
                             '"intrinsic_respiratory_rate", "reversible_lung_water",\n'
                             "                                # PHASE2_AMENDMENT_4: the patient's own chronotropic "
                             'reserve, a candidate input.\n'
                             '                                "chronotropic_reserve_bpm"),',
                             '    "physiological_reference": ("intrinsic_sinus_rate", "metabolic_demand_baseline", '
                             '"reference_preload_fraction",\n'
                             '                                "beta_blockade", "pump_reserve", '
                             '"intrinsic_respiratory_rate", "reversible_lung_water"),'),
                            ('    reference_preload_fraction: float | None = None\n'
                             '    # PHASE2_AMENDMENT_4 candidate input, outside the case-parameter / migration '
                             'registry on the same terms as the\n'
                             '    # ones below: ``chronotropic_reserve_bpm`` is how far a sympathetic drive can take '
                             "THIS patient's sinus rate above\n"
                             "    # their own resting rate (None: the family's ceiling stands, so every committed "
                             'behaviour is unchanged). It is an\n'
                             '    # individual patient characteristic: never computed from age, never a substitute '
                             'for beta-blockade, never a\n'
                             '    # disease mechanism and never an initial condition of one encounter.\n'
                             '    chronotropic_reserve_bpm: float | None = None\n'
                             '    # P2K-2 candidate inputs,',
                             '    reference_preload_fraction: float | None = None\n    # P2K-2 candidate inputs,'),
                            ('        if self.chronotropic_reserve_bpm is not None:\n'
                             '            # PHASE2_AMENDMENT_4: a patient with no reserve at all has no sympathetic '
                             'increment available, which is a\n'
                             '            # rhythm statement and not a reserve, so a declared reserve is strictly '
                             'positive.\n'
                             '            value = self.chronotropic_reserve_bpm\n'
                             '            if isinstance(value, bool) or not isinstance(value, (int, float)) or not '
                             'math.isfinite(value) or value <= 0.0:\n'
                             '                raise CoreInvariantError("a declared chronotropic reserve is a finite '
                             'positive number of bpm")\n'
                             '        if not self.metabolic_demand_baseline > 0.0:\n'
                             '            raise CoreInvariantError("the arrival metabolic demand is positive")',
                             '        if not self.metabolic_demand_baseline > 0.0:\n'
                             '            raise CoreInvariantError("the arrival metabolic demand is positive")'),
                            ('            if item.name not in {"case_id", "rhythm", "consciousness_level", '
                             '"declared", "intrinsic_respiratory_rate",\n'
                             '                                 # PHASE2_AMENDMENT_4: undeclared (None) is this '
                             "candidate's default, as above.\n"
                             '                                 "arrival_bicarbonate", "arrival_paco2", '
                             '"chronotropic_reserve_bpm"} \\',
                             '            if item.name not in {"case_id", "rhythm", "consciousness_level", '
                             '"declared", "intrinsic_respiratory_rate",\n'
                             '                                 "arrival_bicarbonate", "arrival_paco2"} \\'))}
#: The third amendment's own files, by SHA, so the reversal is PROVEN and not asserted.
CORE_AT_AMENDMENT_3 = {'clinical_core/decision_pack.py': '8c774f9b82cac7d8ae8afbb480c680560a05cbf477bd366c717a03c58d99d8e2',
 'clinical_core/derived.py': '459a7a939102888bd7f2acdb9da088f5a67367627b0d062849d75b7da0fb5051',
 'clinical_core/state.py': '9b11f2bbc15535e381a05110ad4a5a8dc9cdc37c52be8e23d6d9152a29b92254'}


_A3_OWN = a3.OWN
_ANCHOR_FIELDS = _state.Anchors.__dataclass_fields__
#: Files this stage changed that the THIRD amendment did not: none. Every file here was already one of that stage's,
#: so its declared reversal needs no widening and this stage only redirects where that stage reads the live text.
NEW_COMMON = tuple(name for name in REVERSAL if name not in a3.REVERSAL)
#: The real reader of the live package, captured at import: patching the third stage's attribute must not make this
#: lambda read itself, which is the recursion the first attempt hit.
_REAL_LIVE_CORE_SOURCES = a3._REAL_LIVE_CORE_SOURCES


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
    return not problems and hashlib.sha256(back.encode("utf-8")).hexdigest() == CORE_AT_AMENDMENT_3[relative]


def proofs() -> dict:
    return {relative: proved(relative) for relative in REVERSAL}


def a3_text(relative: str) -> str:
    """The third amendment's file: the live one with this stage's declared insertions reversed (proven)."""
    if relative in REVERSAL:
        text = _live(relative)          # una sola lectura: leerlo dos veces hacia 2**n
        if not proved(relative, text):
            raise AssertionError(f"{relative} is not the third amendment's file plus PHASE2_AMENDMENT_4's insertions")
        return _reverse(relative, text)[0]
    return _live(relative)


def a3_bytes(relative: str) -> bytes:
    return a3_text(relative).encode("utf-8")


def a3_sources(sources: dict) -> dict:
    """A ``path -> sha256`` map of the live package, as the THIRD amendment's tree would hold it."""
    out = {k: v for k, v in sources.items() if k not in OWN}
    for relative, sha in CORE_AT_AMENDMENT_3.items():
        if relative in out and proved(relative):
            out[relative] = sha
    return out


def live_core_sources() -> dict:
    return _REAL_LIVE_CORE_SOURCES()


def amended_core_digest_now() -> str:
    """The digest of the amended tree, this stage's files included. Its certified value is recorded outside the package."""
    from . import amendment_1 as a1
    return a1.core_digest(live_core_sources())


def amendment_3_digest_now() -> str:
    """The THIRD amendment's digest RECOMPUTED from the live tree by reversing this stage's declared insertions."""
    from . import amendment_1 as a1
    return a1.core_digest(a3_sources(live_core_sources()))


def amendment_2_digest_now() -> str:
    """The SECOND amendment's digest recomputed from the live tree THROUGH this stage and the third one.

    The dormant pair's snapshot record names the second amendment immutably, so a binding that stands on a later
    core has to show that the member the record names still rebuilds from the live bytes. One stage can only undo
    its own insertions, so this asks the third amendment for its own answer while it reads this stage's reversed
    tree: the chain is composed, never copied from a constant.
    """
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.amendment_2_digest_now()
    finally:
        patcher.restore()


def a2_text(relative: str) -> str:
    """The SECOND amendment's file, read THROUGH this stage and the third.

    The hole this closes. A stage can only undo its own insertions, so an ancestor asked for its text directly reads
    the live bytes -- which this stage changed -- and its reversal finds the third amendment's lines where its own
    should be. Every reader that reaches an ancestor by a FIXTURE already composes (``chain``, ``tree``, the per-stage
    trees); a reader that asks for one FILE did not, because this stage had no text accessor below its own. It has one
    now, and it composes the same way the digests do: this stage's view installed, then that stage's own answer.
    """
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.a2_text(relative)
    finally:
        patcher.restore()


def a2_bytes(relative: str) -> bytes:
    """The SECOND amendment's file as bytes, read through this stage and the third."""
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.a2_bytes(relative)
    finally:
        patcher.restore()


def a1_text(relative: str) -> str:
    """The FIRST amendment's file, read through this stage, the third and the second."""
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.a1_text(relative)
    finally:
        patcher.restore()


def amendment_2_verifies() -> dict:
    """The SECOND amendment's own verdict, recomputed THROUGH this stage. Composed, never copied."""
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.amendment_2_verifies()
    finally:
        patcher.restore()


def amendment_1_verifies() -> dict:
    """The FIRST amendment's own verdict, recomputed through this stage and the third."""
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.amendment_1_verifies()
    finally:
        patcher.restore()


def closure_sources_of(sources: dict) -> dict:
    """The closure's source map rebuilt from the LIVE hashes, through this stage and every reversal below it."""
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.closure_sources_of(sources)
    finally:
        patcher.restore()


def amendment_3_verifies() -> dict:
    return {"digest_recomputes": amendment_3_digest_now() == AMENDMENT_3_DIGEST,
            "reversal_proven": all(proofs().values())}


def _earlier_repr(self) -> str:
    """The anchors' ``repr`` as every earlier tree's dataclass generated it: the same text, without this stage's field.

    Why this is not optional, and why hiding the field from ``__dataclass_fields__`` is not enough. A dataclass's
    generated ``__repr__`` is a FUNCTION BUILT AT CLASS CREATION from the fields it had then: it does not consult
    ``__dataclass_fields__`` at call time, so patching that mapping hides the field from ``fields()`` and leaves the
    repr naming it. And a closed probe (P2X-1's X12) hashes the courses with ``default=str``, so the representation is
    part of what the closure froze -- which is exactly what PHASE2_AMENDMENT_1 said when it installed the same thing
    for ``CoreProfile``. Without this, the nine reference course digests move under a stage whose physiology is inert,
    and the closure's own record stops reproducing on its tree.
    """
    shown = ", ".join(f"{name}={getattr(self, name)!r}" for name, field in _ANCHOR_FIELDS.items()
                      if name != NEW_ANCHOR_FIELD and field.repr)
    return f"{type(self).__qualname__}({shown})"


def _hide_the_anchor_field(patch) -> None:
    """The anchors as every earlier tree had them: without this stage's individual patient characteristic, in the
    field list AND in the representation (see ``_earlier_repr``: the two are separate, and a frozen digest reads the
    second)."""
    patch.setattr(_state.Anchors, "__dataclass_fields__",
                  {k: v for k, v in _ANCHOR_FIELDS.items() if k != NEW_ANCHOR_FIELD})
    patch.setattr(_state.Anchors, "__repr__", _earlier_repr)


def _widen_a3_view(patch) -> None:
    """Everything the third amendment's own view needs to read THROUGH this stage.

    That stage reverses its own insertions from whatever its readers return, so every reader it has must hand it the
    THIRD amendment's text, not the live one: otherwise its anchors are the live lines, which this stage changed, and
    its reversal finds nothing. The same for its source map and its listing of the package.
    """
    patch.setattr(a3, "OWN", tuple(_A3_OWN) + OWN)
    patch.setattr(a3, "_live", a3_text)
    patch.setattr(a3, "_live_text", a3_text)
    patch.setattr(a3, "_REAL_LIVE_CORE_SOURCES", lambda: a3_sources(_REAL_LIVE_CORE_SOURCES()))
    _hide_the_anchor_field(patch)


class _A3File(type(CORE_DIR)):
    """A file this stage changed, as the THIRD amendment left it, for a reader that reaches it by path.

    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()

    def read_text(self, encoding="utf-8"):
        return a3_text(self.relative)

    def read_bytes(self):
        return a3_bytes(self.relative)


class _A3Dir(type(CORE_DIR)):
    """The repository or package directory as the THIRD amendment left it: its text of the files this stage changed,
    and its listings without this stage's own two files.

    It IS a ``Path`` on purpose. The earlier stages install their own views by replacing attributes whose value is a
    ``Path`` instance; a wrapper that is not one is silently skipped, and then the two views do NOT compose -- the
    listing ends up filtered by only one of them and the freeze digests of the earlier trees stop recomputing. That
    was a declared limit of this amendment until this class became a ``Path`` subclass: now the earlier stage wraps
    THIS object, its own filter composes on top of ours, and each stage hides exactly its own files.
    """

    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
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
                kept.append(_A3File(ROOT / relative) if self._of_this_tree(relative) else item)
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
        return _A3File(ROOT / relative) if self._of_this_tree(relative) else target


def _install_a3_paths(patch) -> None:
    """Every closed module's path attributes, so a reader that reaches the package BY PATH sees the third amendment's
    tree: its text for the files this stage changed and its listing without this stage's own files."""
    from . import amendment_1 as a1
    from . import calibration as _calibration
    for module in a1._imported_closed_modules() + [_calibration, a1.bf, a3]:
        for attribute in a1._PATH_ATTRIBUTES:
            value = getattr(module, attribute, None)
            if isinstance(value, Path):
                patch.setattr(module, attribute, _A3Dir(value))


def _install_a3_functions(patch) -> None:
    """The third amendment's own functions reading the THIRD amendment's tree, by text and by path. Everything that
    stage then does to the second amendment, to the first and to the closure composes on top of this, unchanged.

    This stage needs no widening of that stage's reversal: the three files it changed are three the third amendment
    also changed, so its reversal already names them, and ``NEW_COMMON`` is empty because this stage adds no common
    source -- its two files are its own and are excluded from the closure's set.
    """
    _widen_a3_view(patch)
    _install_a3_paths(patch)


def historical_closure_verifies() -> dict:
    """The four things that together mean the historical closure still stands under this stage. It answers, and never
    raises, with the same keys the runtime's lineage gate reads from every successor."""
    patcher = x1._Patcher()
    try:
        own = proofs()                       # read on the LIVE text, before the third amendment's view is installed
        _install_a3_functions(patcher)
        standing = a3.historical_closure_verifies()
    except Exception:
        return {"reversal_proven": False, "common_untouched": False, "touched": [], "closure_digest_recomputes": False,
                "closure_record_states_it": False}
    finally:
        patcher.restore()
    return {"reversal_proven": all(own.values()) and bool(standing["reversal_proven"]),
            "common_untouched": bool(standing["common_untouched"]),
            "touched": list(standing["touched"]),
            "closure_digest_recomputes": bool(standing["closure_digest_recomputes"]),
            "closure_record_states_it": bool(standing["closure_record_states_it"])}


def historical_closure_digest_now() -> str:
    """The closure digest RECOMPUTED from the live tree through the four reversals."""
    patcher = x1._Patcher()
    try:
        _install_a3_functions(patcher)
        return a3.historical_closure_digest_now()
    finally:
        patcher.restore()


def chain(patch) -> None:
    """For the closed packages' test fixtures: the Phase-2 closure's view, read through this stage."""
    _widen_a3_view(patch)
    _install_a3_paths(patch)
    a3.chain(patch)


def tree(patch) -> None:
    """The whole closure tree for the closed packages' own analysis and tests, read through this stage."""
    _widen_a3_view(patch)
    _install_a3_paths(patch)
    a3.tree(patch)


def amendment_3_tree(patch) -> None:
    """The tree as the THIRD amendment left it, for that amendment's own tests: its files by text and by path, its
    digest by its own definition, its listings without this stage's files, and its shape (without this stage's anchor)."""
    _widen_a3_view(patch)
    _install_a3_paths(patch)


def amendment_2_tree(patch) -> None:
    """The tree as the SECOND amendment left it, for that amendment's own tests, read THROUGH this stage: this stage's
    view of the third amendment's tree first, and then that amendment's own view of the second."""
    _install_a3_functions(patch)
    a3.amendment_2_tree(patch)


def amendment_1_tree(patch) -> None:
    """The tree as the FIRST amendment left it, for that amendment's own tests, read THROUGH this stage and the third."""
    _install_a3_functions(patch)
    a3.amendment_1_tree(patch)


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
    """What this stage is, for its record: read, never written from the record."""
    return {"revision": REVISION, "predecessor": PREDECESSOR, "decided": DECIDED, "own": list(OWN),
            "stands_on": {"PHASE2_AMENDMENT_3": AMENDMENT_3_DIGEST, "PHASE2_AMENDMENT_2": AMENDMENT_2_DIGEST,
                          "PHASE2_AMENDMENT_1": AMENDMENT_1_DIGEST},
            "adds": {"anchor": NEW_ANCHOR_FIELD, "layer": x4.LAYER, "default": None,
                     "candidate_input_outside_case_parameters": NEW_ANCHOR_FIELD not in _state.CASE_PARAMETERS,
                     "contract": x4.CONTRACT},
            "changes_no_committed_behaviour": "undeclared (None) the family ceiling stands exactly as before",
            "is_not": ["age", "pharmacological blockade", "a disease mechanism",
                       "an initial condition of one encounter", "a parameter of one family"],
            "reversal_proved": proofs(), "tuples_added": {k: list(v) for k, v in TUPLES_ADDED.items()},
            "executable_additions": list(EXECUTABLE_ADDITIONS),
            "calibrated": False, "approved": False}

