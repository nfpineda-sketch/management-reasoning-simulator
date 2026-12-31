"""PHASE2_AMENDMENT_8: the formal successor stage of PHASE2_AMENDMENT_7 (shadow only, unset by default).

The historical Phase-2 closure (d2cca46, digest 22b90a6f...), PHASE2_AMENDMENT_1 (10b45ce2...), PHASE2_AMENDMENT_2
(a0af7d08...), PHASE2_AMENDMENT_3 (867bac09...), PHASE2_AMENDMENT_4 (a7bdd4ad...), PHASE2_AMENDMENT_5 (4cf26c7d...),
PHASE2_AMENDMENT_6 (ca1481c8...) and PHASE2_AMENDMENT_7 are NOT rewritten here. This stage follows the seventh the
way that one followed the sixth: it DECLARES what it inserted into the common files it changed, so the seventh
amendment's files are rebuilt from the live ones by reversing those insertions and proven by their SHA; the stages
before it are rebuilt from those by their own declared reversals, so the closure and every stage in between keep
reconstructing exactly and every digest recomputes to the value it was certified at. NO digest of any sealed
historical record is recomputed, rewritten or relaxed here, and none was: the closure's ``22b90a6f...`` and the seven
amendments' values are all VERIFIED against, never replaced.

This stage's declared insertions are TWO, in two files, and both are PHYSICS: the profile field in ``derived.py``
with its entry in the parameter registry, and this stage module's name in the decision pack's exclusion list. There
is no mechanism part: nothing about the reconstruction machinery changed.

WHAT THIS STAGE ADDS TO THE PHYSIOLOGY. ``oxygen_cascade.py`` (its own file): the oxygen-delivery cascade to lactate,
read as SEPARATE quantities, plus the one rule the measurement showed is missing. One profile field, ``None`` by
default: ``lactate_clearance_adequacy_rule``. Unset there is no clearance-adequacy reader at all and every committed
behaviour of every family is unchanged.

WHY THIS STAGE EXISTS, measured over complete patients rather than inferred from the code
(``test_gi_oxygen_cascade_analysis.py``, ``docs/PHASE2_AMENDMENT_8_OXYGEN_CASCADE.md``). The faculty asked that the
GI physiology "incorporate oxygen delivery EFFECTIVELY into the causal chain that determines metabolism and the
evolution of the lactate". The first thing measured was whether that chain already exists, and IT DOES: delivery,
demand, extraction reserve, effective deficit, the debt D and the lactate kinetics are all in the certified core and
all execute on the GI profile (``gi_bleed_57m`` untreated, 60 minutes, committed profile: delivery index 1.0000 ->
0.8219, effective deficit 0.0000 -> 0.1781, D 0.000 -> 5.279, lactate 4.4000 -> 4.4455). So this stage DUPLICATES
NOTHING and adds not one field to the state. What the measurement found missing is three things, and only the third
is structural:

1. the ARTERIAL CONTENT of oxygen has no canonical reading -- it is multiplied into ``relative_delivery`` and
   ``gas_exchange_architecture`` records it as "none as a state" -- so the core cannot say whether a delivery that
   fell did so because the pump moved less blood or because the blood carried less oxygen, which in a haemorrhage is
   the whole clinical question;
2. the lactate's PRODUCTION and its CLEARANCE are not separately readable: they are the two terms inside
   ``lactate_after_minute`` and no reader can say how much of a minute was made and how much was cleared;
3. the CLEARANCE DOES NOT KNOW WHETHER THE PATIENT CAN CLEAR. ``excess / tau`` is subtracted every minute whatever
   the oxygen state. Measured with the arrival severity the case's own bands make candidate, the UNTREATED bleeding
   patient's lactate FALLS from 4.400 to 3.790 over 60 minutes while his delivery index falls 0.340 -> 0.229, his
   effective deficit rises 0.150 -> 0.428 and his debt rises 20.0 -> 37.3. The faculty already forbade exactly that,
   in their own words, as ``FD-LAC-06``; today that is an acceptance rule applied from outside the core and nothing
   inside the core makes it true.

WHY THIS STAGE NEEDS NO MAGNITUDE. The two separations are FACTORINGS, each proven against the core's own value bit
for bit (``oxygen_cascade.identity_problems``, 0 problems over the 1530 states of the twenty GI scenario runs). The
rule is BINARY and reads a predicate the certified core already computes: ``effective_oxygen_deficit == 0``, which is
the faculty's own adequacy predicate and the one ``FD-LAC-06`` is written against. ``lactate_clearance_tau_min`` is
READ and unchanged, and the only two values the rule can take are the clearance the core already computes and none.

WHY THE RULE IS DECLARED AND NOT ASSUMED. Whether a shocked patient clears lactate at all is a claim about hepatic
and renal clearance under hypoperfusion, and a PARTIAL clearance -- probably the truer physiology -- would need a
number nobody has identified. So a profile names the rule or none, ``ADEQUACY_GATES_CLEARANCE`` is the one this stage
defines, and ``None`` is the default every committed profile keeps.

WHAT THIS STAGE DOES NOT DO. It does not choose the arrival severity of either GI case: the delivery ratio, the
arrival debt and the arrival reversible excess stay candidate bands with their testigos, none chosen. It does not
adopt a metabolic demand because a probe produced a bigger lactate response -- it MEASURES that the demand of both GI
cases is identified uniquely at 1.0 by the case's own declared characteristics, which is the neutral value, so
nothing changes and 1.6 is refuted rather than rejected by preference. It does not touch ``tau_lactate``,
``debt_to_lactate_gain``, ``debt_per_delivery_deficit`` or ``tau_D``, does not write ``D``, and adds nothing to the
executable core -- ``integration`` does not import the reader.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from . import amendment_7 as a7
from . import derived as _derived
from . import oxygen_cascade as x8
from . import tone_domain as x1

ROOT = a7.ROOT
CORE_DIR = a7.CORE_DIR
REVISION = "PHASE2_AMENDMENT_8"
PREDECESSOR = "PHASE2_AMENDMENT_7"
DECIDED = "2026-12-31"
OWN = ("clinical_core/amendment_8.py", "clinical_core/oxygen_cascade.py")
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_8.json"
#: The digests this stage stands on: immutable, named here to be VERIFIED, never to be replaced. The FIFTH
#: amendment's value and every earlier one are CERTIFIED, each the value its own record carries as
#: ``certified_core_digest``. The SIXTH's and the SEVENTH's are not -- both stages are CANDIDATE -- and the seventh's
#: is named here as the predecessor's value to reconstruct against, not as a certified one. A stage standing on a
#: candidate predecessor cannot be certified before it, and the lineage gate, which requires the ACTIVE core to be a
#: certified member, is what enforces that and is not relaxed here.
AMENDMENT_7_DIGEST = "b941a298bba50b817a307f6ec4eebb98c2778dee30a3523c45aa30a29e882e08"
AMENDMENT_6_DIGEST = a7.AMENDMENT_6_DIGEST
AMENDMENT_5_DIGEST = a7.AMENDMENT_5_DIGEST
AMENDMENT_4_DIGEST = a7.AMENDMENT_4_DIGEST
AMENDMENT_3_DIGEST = a7.AMENDMENT_3_DIGEST
AMENDMENT_2_DIGEST = a7.AMENDMENT_2_DIGEST
AMENDMENT_1_DIGEST = a7.AMENDMENT_1_DIGEST
#: What this stage adds to the EXECUTABLE core: NOTHING. ``integration`` does not import the cascade reader, and the
#: Phase-3 development layer is what reads it. Declared empty on purpose, so a guard that checks the executable set
#: sees that this stage grew the package without growing what the integration step loads.
EXECUTABLE_ADDITIONS = ()
#: What the stage registers, as each stage did: its stage module is not a source of the decision pack. Its PHYSICS
#: file is, because it is physics and the pack's digest must cover it.
TUPLES_ADDED = {"PACK_DIGEST_EXCLUDED": ("clinical_core/amendment_8.py",)}
#: The names this stage adds to the live CoreProfile, which every earlier tree's view leaves out.
NEW_PROFILE_FIELDS = x8.NEW_PROFILE_FIELDS

#: What this stage inserted IN THE PHYSICS, as (live text, text before): reversing them in order gives the seventh
#: amendment's file. Both insertions are physics; this stage has no mechanism part.
PHYSICS_REVERSAL = {
    'clinical_core/decision_pack.py': (
        ('                        "clinical_core/amendment_7.py",\n                        # PHASE2_AMENDMENT_8: su modulo de etapa. Su fisica, `oxygen_cascade.py`, SI es fuente del\n                        # paquete, igual que la de la sexta y la de la septima: es fisica y el digesto debe cubrirla.\n                        "clinical_core/amendment_8.py")', '                        "clinical_core/amendment_7.py")'),
    ),
    'clinical_core/derived.py': (
        ("    arrival_impairment_provenance_rule: str | None = None\n    # PHASE2_AMENDMENT_8: whether lactate CLEARANCE is gated by oxygen adequacy, UNSET (None) by default. Unset there\n    # is no clearance-adequacy reader at all and ``lactate_after_minute`` is exactly what it was. The physics lives in\n    # ``oxygen_cascade.py`` and introduces NO magnitude: the rule is BINARY and reads the certified core's own\n    # adequacy predicate (``effective_oxygen_deficit == 0``), so ``lactate_clearance_tau_min`` is read and unchanged\n    # and the only two values are the clearance the core already computes and none. A PARTIAL clearance under a\n    # deficit would need a number nobody has identified, and this stage does not invent one.\n    lactate_clearance_adequacy_rule: str | None = None\n    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))", '    arrival_impairment_provenance_rule: str | None = None\n    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))'),
        ('    "lactate_clearance_adequacy_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_8): whether lactate CLEARANCE is "\n                                        "gated by oxygen adequacy (ADEQUACY_GATES_CLEARANCE), or None, which is no "\n                                        "reader at all and lactate_after_minute exactly as before. Measured, the "\n                                        "clearance term is subtracted every minute whatever the oxygen state, so a "\n                                        "patient whose extraction is exhausted clears lactate at exactly the rate of "\n                                        "one whose delivery is adequate -- which is the behaviour FD-LAC-06 forbids "\n                                        "from outside the core and nothing inside it prevents. It is a modelling "\n                                        "claim about hepatic and renal clearance under hypoperfusion, so it is "\n                                        "declared by a faculty decision and never assumed. It carries NO magnitude: "\n                                        "the rule is BINARY on the core\'s own adequacy predicate, tau_lactate is read "\n                                        "and unchanged, and a PARTIAL clearance -- probably the truer physiology -- "\n                                        "would need a number nobody has identified"),\n    "arrival_impairment_provenance_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_7): how an ARRIVAL "', '    "arrival_impairment_provenance_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_7): how an ARRIVAL "'),
    ),
}

#: The seventh amendment's own PHYSICS files, by SHA, so the reversal is PROVEN and not asserted.
CORE_AT_AMENDMENT_7_PHYSICS = {
    'clinical_core/decision_pack.py': 'f8221ff6275d5b6b12942568f6dc8ac81999ca06afc6f433359317378b436889',
    'clinical_core/derived.py': '1b9290b5afc0cf27f28ab1820e3a5ff8ab5a4fcc1d1e6758e8b2eb1327a3fb29',
}

#: What this stage inserted. There is no mechanism part, so the two tables are the same thing; the name is kept
#: because every stage's reversal path reads ``REVERSAL`` and a later stage may have both again.
REVERSAL = dict(PHYSICS_REVERSAL)
CORE_AT_AMENDMENT_7 = dict(CORE_AT_AMENDMENT_7_PHYSICS)

_A7_OWN = a7.OWN
#: Files this stage changed that the SEVENTH amendment did not: none. Both PHYSICS files were already that stage's,
#: so its declared reversal already names them and this stage only redirects where that stage reads the live text.
NEW_COMMON = tuple(name for name in REVERSAL if name not in a7.REVERSAL)
#: The real reader of the live package, captured at import, as every stage does.
_REAL_LIVE_CORE_SOURCES = a7._REAL_LIVE_CORE_SOURCES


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
    return not problems and hashlib.sha256(back.encode("utf-8")).hexdigest() == CORE_AT_AMENDMENT_7[relative]


def proofs() -> dict:
    return {relative: proved(relative) for relative in REVERSAL}


def a7_text(relative: str) -> str:
    """The seventh amendment's file: the live one with this stage's declared insertions reversed (proven)."""
    if relative in REVERSAL:
        text = _live(relative)          # one read only: reading it twice is the 2**n of TD-615
        if not proved(relative, text):
            raise AssertionError(f"{relative} is not the seventh amendment's file plus PHASE2_AMENDMENT_8's "
                                 f"insertions")
        return _reverse(relative, text)[0]
    return _live(relative)


def a7_bytes(relative: str) -> bytes:
    return a7_text(relative).encode("utf-8")


def a7_sources(sources: dict) -> dict:
    """A ``path -> sha256`` map of the live package, as the SEVENTH amendment's tree would hold it."""
    out = {k: v for k, v in sources.items() if k not in OWN}
    for relative, sha in CORE_AT_AMENDMENT_7.items():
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


def amendment_7_digest_now() -> str:
    """The SEVENTH amendment's digest RECOMPUTED from the live tree by reversing this stage's declared insertions."""
    from . import amendment_1 as a1
    return a1.core_digest(a7_sources(live_core_sources()))


def _through(call, *args):
    """Any ancestor's own answer, read THROUGH this stage: install this stage's view on the seventh, then ask it.

    A stage can only undo its own insertions, so an ancestor asked directly would read the live bytes -- which this
    stage changed -- and its reversal would find nothing. The chain is composed, never copied from a constant.
    """
    patcher = x1._Patcher()
    try:
        _install_a7_functions(patcher)
        return call(*args)
    finally:
        patcher.restore()


def amendment_6_digest_now() -> str:
    """The SIXTH amendment's digest, recomputed through this stage and the seventh."""
    return _through(a7.amendment_6_digest_now)


def amendment_5_digest_now() -> str:
    return _through(a7.amendment_5_digest_now)


def amendment_4_digest_now() -> str:
    return _through(a7.amendment_4_digest_now)


def amendment_3_digest_now() -> str:
    return _through(a7.amendment_3_digest_now)


def amendment_2_digest_now() -> str:
    return _through(a7.amendment_2_digest_now)


def _bytes_of(text_of, lower_bytes, relative: str) -> bytes:
    """An ancestor's file in BYTES, with this stage's declared insertions reversed whichever way the caller came.

    The same door the seventh amendment opened for the same reason (``TD-762``): a file this stage declares goes
    through the composed TEXT door, and a file it does not declare goes to the stage below exactly as before.
    """
    return text_of(relative).encode("utf-8") if relative in REVERSAL else _through(lower_bytes, relative)


def a6_text(relative: str) -> str:
    """The SIXTH amendment's file, read through this stage."""
    return _through(a7.a6_text, relative)


def a6_bytes(relative: str) -> bytes:
    return _bytes_of(a6_text, a7.a6_bytes, relative)


def a5_text(relative: str) -> str:
    return _through(a7.a5_text, relative)


def a5_bytes(relative: str) -> bytes:
    return _bytes_of(a5_text, a7.a5_bytes, relative)


def a4_text(relative: str) -> str:
    return _through(a7.a4_text, relative)


def a4_bytes(relative: str) -> bytes:
    return _bytes_of(a4_text, a7.a4_bytes, relative)


def a2_text(relative: str) -> str:
    return _through(a7.a2_text, relative)


def a2_bytes(relative: str) -> bytes:
    return _bytes_of(a2_text, a7.a2_bytes, relative)


def amendment_6_verifies() -> dict:
    return _through(a7.amendment_6_verifies)


def amendment_5_verifies() -> dict:
    return _through(a7.amendment_5_verifies)


def amendment_4_verifies() -> dict:
    return _through(a7.amendment_4_verifies)


def amendment_3_verifies() -> dict:
    return _through(a7.amendment_3_verifies)


def amendment_2_verifies() -> dict:
    return _through(a7.amendment_2_verifies)


def amendment_1_verifies() -> dict:
    return _through(a7.amendment_1_verifies)


def closure_sources_of(sources: dict) -> dict:
    """The closure's source map rebuilt from the LIVE hashes, through this stage and every reversal below it.

    This stage substitutes its own declared files in the map FIRST -- the map arrives from the caller, so installing
    the view is not enough -- and only then asks the stage below. Idempotent on purpose, for the same reason the
    seventh amendment's is.
    """
    return _through(a7.closure_sources_of, a7_sources(sources))


class _KeysBack:
    """Devuelve a su sitio las claves que esta etapa quita de un registro vivo, por el camino que todo parcheador
    comparte: reasignar un atributo al valor que tenia antes. Igual que en la septima enmienda, de donde viene."""

    def __init__(self, mapping, removed):
        object.__setattr__(self, "mapping", mapping)
        object.__setattr__(self, "removed", removed)
        object.__setattr__(self, "estado", "entero")

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)
        if name == "estado" and value == "entero":
            self.mapping.update(self.removed)


def _hide_the_profile_fields(patch) -> None:
    """The field this stage adds to ``CoreProfile``, hidden from an earlier tree's view.

    An earlier stage inspecting the profile's shape must not see a field that did not exist in its tree. A profile
    field is also an ENTRY of the parameter registry, and the golden of any earlier stage counts it, so the registry
    is trimmed too -- IN PLACE, on every standing view of it, which is the lesson of ``TD-692``: ``oxygenation_link``
    rebinds ``derived.PARAMETERS`` to a new dict, so trimming only the module's own attribute reaches the end of the
    chain and not the copy a file captured at import time.
    """
    live = _derived.CoreProfile.__dataclass_fields__
    kept = {name: item for name, item in live.items() if name not in NEW_PROFILE_FIELDS}
    patch.setattr(_derived.CoreProfile, "__dataclass_fields__", kept)
    from . import amendment_1 as a1
    from . import amendment_3 as a3
    from . import amendment_7 as _a7
    for module in (a1, a3, _a7):
        if getattr(module, "_PROFILE_FIELDS", None) is not None:
            patch.setattr(module, "_PROFILE_FIELDS", kept)
    vistas, vistos = [], set()
    for module in [m for m in list(a1.sys.modules.values())
                   if str(getattr(m, "__name__", "")).startswith("clinical_core")]:
        for attribute in ("PARAMETERS", "_PARAMETERS"):
            valor = getattr(module, attribute, None)
            if (isinstance(valor, dict) and id(valor) not in vistos
                    and any(n in valor for n in NEW_PROFILE_FIELDS)):
                vistos.add(id(valor))
                vistas.append(valor)
    for vista in vistas:
        quitadas = {name: vista.pop(name) for name in NEW_PROFILE_FIELDS if name in vista}
        if quitadas:
            patch.setattr(_KeysBack(vista, quitadas), "estado", "recortado")
    for module_name, attribute in a1.CLOSED_SNAPSHOTS:
        closed = __import__(f"clinical_core.{module_name}", fromlist=[attribute])
        held = getattr(closed, attribute)
        patch.setattr(closed, attribute, {k: v for k, v in held.items() if k not in NEW_PROFILE_FIELDS})


def _widen_a7_view(patch) -> None:
    """Everything the seventh amendment's own view needs to read THROUGH this stage: its text, its source map and its
    listing of the package, plus its own files hidden from the earlier listings."""
    patch.setattr(a7, "OWN", tuple(_A7_OWN) + OWN)
    patch.setattr(a7, "_live", a7_text)
    patch.setattr(a7, "_live_text", a7_text)
    patch.setattr(a7, "_REAL_LIVE_CORE_SOURCES", lambda: a7_sources(_REAL_LIVE_CORE_SOURCES()))
    _hide_the_profile_fields(patch)


class _A7File(type(CORE_DIR)):
    """A source of the tree this view rebuilds, as the SEVENTH amendment left it, for a reader that reaches it by
    path. It IS a ``Path`` on purpose (``TD-762``): a wrapper that is not one is silently skipped and the views stop
    composing."""

    @property
    def relative(self):
        return self.relative_to(ROOT).as_posix()

    def read_text(self, encoding="utf-8"):
        return a7_text(self.relative)

    def read_bytes(self):
        return a7_bytes(self.relative)


class _A7Dir(type(CORE_DIR)):
    """The repository or package directory as the SEVENTH amendment left it. It IS a ``Path`` on purpose, for the
    same reason the seventh stage's class is."""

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
                kept.append(_A7File(ROOT / relative) if self._of_this_tree(relative) else item)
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
        return _A7File(ROOT / relative) if self._of_this_tree(relative) else target


def _install_a7_paths(patch) -> None:
    """Every closed module's path attributes, so a reader that reaches the package BY PATH sees the seventh
    amendment's tree: its text for the files this stage changed and its listing without this stage's own files.

    ``amendment_1`` is in the list for the reason the seventh stage found by measurement: the closure's standing
    guard ``amendment_1.common_untouched()`` reads each closure source through ``amendment_1.ROOT``, and no stage
    wraps that attribute by itself.
    """
    from . import amendment_1 as a1
    from . import calibration as _calibration
    for module in a1._imported_closed_modules() + [_calibration, a1.bf, a1, a7]:
        for attribute in a1._PATH_ATTRIBUTES:
            value = getattr(module, attribute, None)
            if isinstance(value, Path):
                patch.setattr(module, attribute, _A7Dir(value))


def _install_a7_functions(patch) -> None:
    """The seventh amendment's own functions reading its own tree, by text and by path. Everything that stage then
    does to the sixth, the fifth and every one below composes on top of this, unchanged."""
    _widen_a7_view(patch)
    _install_a7_paths(patch)


def historical_closure_verifies() -> dict:
    """The closure's own verdict, recomputed through this stage and every one below it."""
    return _through(a7.historical_closure_verifies)


def historical_closure_digest_now() -> str:
    return _through(a7.historical_closure_digest_now)


def amendment_7_verifies() -> dict:
    """This stage's own verdict about its predecessor: the SEVENTH amendment's digest, recomputed from the live tree."""
    recomputed = amendment_7_digest_now()
    return {"member": PREDECESSOR, "certified": AMENDMENT_7_DIGEST, "recomputed": recomputed,
            "verifies": recomputed == AMENDMENT_7_DIGEST, "reversal_proved": proofs()}


def chain(patch) -> None:
    """For the closed packages' test fixtures: the Phase-2 closure's view, read through this stage."""
    _widen_a7_view(patch)
    _install_a7_paths(patch)
    a7.chain(patch)


def tree(patch) -> None:
    """The whole closure tree for the closed packages' own analysis and tests, read through this stage."""
    _widen_a7_view(patch)
    _install_a7_paths(patch)
    a7.tree(patch)


def amendment_7_tree(patch) -> None:
    """The tree as the SEVENTH amendment left it, for that amendment's own tests: its files by text and by path, its
    digest by its own definition, its listings without this stage's files, and its shape (without this stage's
    profile field). This is the PREDECESSOR's tree, which is what this stage alone knows how to rebuild."""
    _widen_a7_view(patch)
    _install_a7_paths(patch)


def amendment_6_tree(patch) -> None:
    """The tree as the SIXTH amendment left it, read THROUGH this stage and the seventh: a stage only knows how to
    undo ITS OWN insertions, so the seventh's view composes on top of this one's."""
    _install_a7_functions(patch)
    a7.amendment_6_tree(patch)


def amendment_5_tree(patch) -> None:
    _install_a7_functions(patch)
    a7.amendment_5_tree(patch)


def amendment_4_tree(patch) -> None:
    _install_a7_functions(patch)
    a7.amendment_4_tree(patch)


def amendment_3_tree(patch) -> None:
    _install_a7_functions(patch)
    a7.amendment_3_tree(patch)


def amendment_2_tree(patch) -> None:
    _install_a7_functions(patch)
    a7.amendment_2_tree(patch)


def amendment_1_tree(patch) -> None:
    _install_a7_functions(patch)
    a7.amendment_1_tree(patch)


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
            "stands_on": {"PHASE2_AMENDMENT_7": AMENDMENT_7_DIGEST, "PHASE2_AMENDMENT_6": AMENDMENT_6_DIGEST,
                          "PHASE2_AMENDMENT_5": AMENDMENT_5_DIGEST, "PHASE2_AMENDMENT_4": AMENDMENT_4_DIGEST,
                          "PHASE2_AMENDMENT_3": AMENDMENT_3_DIGEST, "PHASE2_AMENDMENT_2": AMENDMENT_2_DIGEST,
                          "PHASE2_AMENDMENT_1": AMENDMENT_1_DIGEST},
            "adds": {"profile_fields": list(NEW_PROFILE_FIELDS), "default": None,
                     "rules": list(x8.CLEARANCE_RULES),
                     "cascade_quantities": list(x8.CASCADE_QUANTITIES),
                     "separated_here": list(x8.SEPARATED_HERE),
                     "conserved_quantities": list(x8.CONSERVED_QUANTITIES),
                     "identified_at_arrival": list(x8.IDENTIFIED_AT_ARRIVAL),
                     "region_at_arrival": list(x8.REGION_AT_ARRIVAL),
                     "state_fields_added": [],
                     "tau_lactate": {"read_from": "clinical_core/derived.py CoreProfile.lactate_clearance_tau_min, "
                                                  "unchanged", "gated_not_replaced": True}},
            "magnitudes_introduced": [],
            "changes_no_committed_behaviour": ("unset (None) there is no clearance-adequacy reader, so "
                                               "lactate_after_minute is exactly what it was before this stage"),
            "is_not": ["a new quantity of the state: not one field is added to CoreState or AuxiliaryState",
                       "a partial clearance: the rule is binary and a partial factor is a magnitude nobody has "
                       "identified",
                       "a choice of arrival severity: the delivery ratio, the arrival debt and the arrival "
                       "reversible excess stay regions with their testigos, none chosen",
                       "a choice of metabolic demand: 1.0 is what the cases' own declared characteristics identify, "
                       "measured, and it is the neutral value",
                       "a reduction of the lactate to a cardiac-output deficit: flow is one of three factors of "
                       "delivery and the demand side is its own quantity throughout",
                       "a mechanism of one family", "a calibration", "read by the integration step"],
            "does_not_do": list(x8.what_this_stage_does_not_do()),
            "reversal_proved": proofs(), "tuples_added": {k: list(v) for k, v in TUPLES_ADDED.items()},
            "executable_additions": list(EXECUTABLE_ADDITIONS),
            "calibrated": False, "approved": False}
