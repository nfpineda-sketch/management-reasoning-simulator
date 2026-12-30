"""PHASE2_AMENDMENT_7: the formal successor stage of PHASE2_AMENDMENT_6 (shadow only, unset by default).

The historical Phase-2 closure (d2cca46, digest 22b90a6f...), PHASE2_AMENDMENT_1 (10b45ce2...), PHASE2_AMENDMENT_2
(a0af7d08...), PHASE2_AMENDMENT_3 (867bac09...), PHASE2_AMENDMENT_4 (a7bdd4ad...), PHASE2_AMENDMENT_5 (4cf26c7d...)
and PHASE2_AMENDMENT_6 are NOT rewritten here. This stage follows the sixth the way that one followed the fifth: it
DECLARES what it inserted into the common files it changed, so the sixth amendment's files are rebuilt from the live
ones by reversing those insertions and proven by their SHA; the stages before it are rebuilt from those by their own
declared reversals, so the closure and every stage in between keep reconstructing exactly and every digest recomputes
to the value it was certified at. What it declares comes in two parts, named for what each is and never mixed:
``PHYSICS_REVERSAL``, the two files this stage changed because of the physiology (``derived.py`` and
``decision_pack.py``), and ``MECHANISM_REVERSAL``, the 21 files the single-read repair of ``TD-615`` changed, which
is a change of the RECONSTRUCTION MECHANISM and of nothing else. The reversal path treats both the same way, because
a declared insertion is reversed by what it says and not by why it was made; they stay separable so that a reader can
always ask which is which. NO digest of any sealed historical record is recomputed, rewritten or relaxed here, and
none was: the closure's ``22b90a6f...`` and the six amendments' values are all VERIFIED against, never replaced.

WHAT THIS STAGE ADDS TO THE PHYSIOLOGY. ``arrival_consciousness.py`` (its own file): the PROVENANCE of an arrival
consciousness impairment -- of what cause is the floor the patient arrived with. One profile field, ``None`` by
default: ``arrival_impairment_provenance_rule``. Unset there is no provenance reader at all and every committed
behaviour of every family is unchanged.

WHY THIS STAGE EXISTS, measured over complete patients rather than inferred from the code
(``test_consciousness_recovery.py``, ``docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md``).
``systemic_consciousness.primary_neurologic`` is ``max(N, ARRIVAL_FLOOR[level])`` and both terms are static, so their
maximum is too. The opioid patient arrives at level 2 with ``N = 0.0`` and relative delivery 1.0: his observable
impairment is 0.50 -- the floor, not the physiology -- for all 61 minutes, and giving him the core's OWN naloxone
contributor at minute 10 does not move it by a thousandth. The asthma patient arrives at level 1 and holds 0.25 the
same way. The floor is RIGHT as an initial condition and WRONG as a permanent one, because it conflates "arrived this
way" with "is this way for good", and nothing in the core distinguishes an impairment an antagonist reverses from one
no intervention touches.

WHY THIS STAGE NEEDS NO MAGNITUDE. It does not change the floor's value and adds no number: it PARTITIONS the floor
that ``ARRIVAL_FLOOR`` already carries into named provenances, so the quantity says of what cause it is. The partition
is exhaustive and disjoint by construction and its parts sum to the floor exactly, which a test measures over every
level and every provenance. Each class is a claim about what a chart entry MEANS, not about how much.

WHY THE RULE IS DECLARED AND NOT ASSUMED. Whether an arrival impairment is attributed to the provenance the case
declares is a modelling claim, and an undeclared provenance is NOT a structural one: treating it as either reversible
or fixed would be inventing the chart entry. So a profile names the rule or none, ``DECLARED_PROVENANCE_ATTRIBUTES``
is the one this stage defines, and ``PROVENANCE_NOT_DECLARED_BY_THE_CASE`` is the honest default -- the same
distinction the potassium line keeps between a known value, an unknown one and a normal one.

WHAT THIS STAGE DOES NOT DO. It does not DISCHARGE anything: letting a reversible arrival burden relax needs a time
constant this stage does not have, and inventing one to close the mechanism is what the mandate of 2026-12-28 forbids
in those words. So the reversible part is NAMED and stays put, and the discharge is the faculty decision this stage
makes nameable instead of taking. It does not choose how the contributions compose (today ``max``, with ``product``,
``max`` and ``mean`` registered and none chosen), does not move ``CATEGORY_CUTS``, and does not touch ``N``, whose
staticness is correct for the structural injury that is its only proper tenant. It also declares the FIVE causes the
core must keep separate -- perfusion pressure, regional perfusion, oxygen delivery, metabolic substrate and
pharmacological depression -- with the channel each reaches today, which is a declaration of the measured state and
not a change to it: three of the five share ``F``, the substrate has no channel at all, and the drug depression
shares the static channel of the structural injury. Giving those two a channel of their own is the next step and is
not this one. It adds nothing to the executable core -- ``integration`` does not import the reader.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from . import amendment_6 as a6
from . import arrival_consciousness as x7
from . import derived as _derived
from . import tone_domain as x1

ROOT = a6.ROOT
CORE_DIR = a6.CORE_DIR
REVISION = "PHASE2_AMENDMENT_7"
PREDECESSOR = "PHASE2_AMENDMENT_6"
DECIDED = "2026-12-29"
OWN = ("clinical_core/amendment_7.py", "clinical_core/arrival_consciousness.py")
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_7.json"
#: The digests this stage stands on: immutable, named here to be VERIFIED, never to be replaced. Said exactly: the
#: FIFTH amendment's value and every earlier one are CERTIFIED, each the value its own record carries as
#: ``certified_core_digest``. The SIXTH's is not -- that stage is CANDIDATE, its technical certification was still
#: running when this one opened, and its digest is named here as the predecessor's value to reconstruct against, not
#: as a certified one. A stage standing on a candidate predecessor cannot be certified before it, and the lineage
#: gate, which requires the ACTIVE core to be a certified member, is what enforces that and is not relaxed here.
AMENDMENT_6_DIGEST = "ca1481c80956d0c977effa8e225109770692803f80b4d7fd852b74c8eb2f91bd"
AMENDMENT_5_DIGEST = a6.AMENDMENT_5_DIGEST
AMENDMENT_4_DIGEST = a6.AMENDMENT_4_DIGEST
AMENDMENT_3_DIGEST = a6.AMENDMENT_3_DIGEST
AMENDMENT_2_DIGEST = a6.AMENDMENT_2_DIGEST
AMENDMENT_1_DIGEST = a6.AMENDMENT_1_DIGEST
#: What this stage adds to the EXECUTABLE core: NOTHING. ``integration`` does not import the conduction reader, and
#: the Phase-3 shadow layer is what reads it. Declared empty on purpose, so a guard that checks the executable set
#: sees that this stage grew the package without growing what the integration step loads.
EXECUTABLE_ADDITIONS = ()
#: What the stage registers, as each stage did: its stage module is not a source of the decision pack. Its PHYSICS
#: file is, because it is physics and the pack's digest must cover it.
TUPLES_ADDED = {"PACK_DIGEST_EXCLUDED": ("clinical_core/amendment_7.py",)}
#: The names this stage adds to the live CoreProfile, which every earlier tree's view leaves out.
NEW_PROFILE_FIELDS = x7.NEW_PROFILE_FIELDS

#: What this stage inserted IN THE PHYSICS, as (live text, text before): reversing them in order gives the sixth
#: amendment's file.
PHYSICS_REVERSAL = {
    "clinical_core/decision_pack.py": (('                        "clinical_core/amendment_6.py", "clinical_core/conduction.py",\n                        # PHASE2_AMENDMENT_7: su modulo de etapa. Su fisica, `arrival_consciousness.py`, SI es\n                        # fuente del paquete, igual que la de la sexta: es fisica y el digesto debe cubrirla.\n                        "clinical_core/amendment_7.py")', '                        "clinical_core/amendment_6.py", "clinical_core/conduction.py")'),),
    "clinical_core/derived.py": (('    conduction_block_rule: str | None = None\n    # PHASE2_AMENDMENT_7: how an ARRIVAL consciousness impairment is attributed to a provenance, UNSET (None) by\n    # default. Unset there is no provenance reader at all and ``primary_neurologic`` is exactly what it was. The\n    # physics lives in ``arrival_consciousness.py`` and introduces NO magnitude: it PARTITIONS the arrival floor the\n    # certified amendment already declares, the parts sum to that floor exactly, and nothing discharges -- letting a\n    # reversible arrival burden relax would need a time constant this stage does not have and does not invent.\n    arrival_impairment_provenance_rule: str | None = None\n    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))', '    conduction_block_rule: str | None = None\n    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))'),
                                 ('    "arrival_impairment_provenance_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_7): how an ARRIVAL "\n                                           "consciousness impairment is attributed to a provenance "\n                                           "(DECLARED_PROVENANCE_ATTRIBUTES), or None, which is no reader at all and "\n                                           "primary_neurologic exactly as before. It is a claim about what a chart "\n                                           "entry MEANS -- of what cause the floor the patient arrived with is -- so "\n                                           "it is declared by a faculty decision and never assumed. It carries NO "\n                                           "magnitude: the floor is the certified amendment ARRIVAL_FLOOR, read and "\n                                           "partitioned, and the parts sum to it exactly. Nothing discharges: a "\n                                           "reversible arrival burden is NAMED and stays put, because relaxing it "\n                                           "needs a time constant this stage does not have"),\n    "conduction_block_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_6): whether a DECLARED structural "', '    "conduction_block_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_6): whether a DECLARED structural "')),
}

#: The sixth amendment's own PHYSICS files, by SHA, so the reversal is PROVEN and not asserted.
CORE_AT_AMENDMENT_6_PHYSICS = {
    "clinical_core/decision_pack.py": "8a1dfd22bc9675370005ce3174e1adf58d38fa6088f588baf8019f3441b7a0c4",
    "clinical_core/derived.py": "f8a7a2b49ba812680d66139e92d41c6538839548e63ae78740667d1407cbb014",
}

# -- TD-615: the single-read repair, declared as what it is ---------------------------------------------------------
#
# WHAT THIS IS, said plainly: a change of the RECONSTRUCTION MECHANISM, not of the physiology. Every reconstruction
# layer exposed its text function as ``if not proved(relative): ... return _reverse(relative, _live(relative))[0]``
# -- two disk reads per link -- and ``chain(patch)`` ties each layer's ``_live`` to the next layer's text function, so
# *n* chained links cost 2**n real reads. The repair reads ``_live`` ONCE and passes the text to both consumers, which
# is what the ``text`` parameter of ``proved(relative, text=None)`` was declared for and nobody used. 2**n -> n.
# ``proved()`` and ``_reverse()`` still run on EVERY call, with their SHA-256 comparison against the pinned hash:
# nothing is cached, so nothing can go stale. Measured in ``docs/PHASE8_RECONSTRUCTION_LINEAR.md``.
#
# WHY IT IS DECLARED HERE AND NOT HIDDEN. The repair edits 22 sources of ``clinical_core/``, and the core digest
# covers every source of the package, so an undeclared edit SURVIVES the reversal and changes the digest of every
# reconstructed ancestor tree -- which is exactly what ``test_las_seis_anteriores_se_reconstruyen_desde_la_septima``
# reported (``('amendment_1_verifies', 'digest_recomputes', False)``). Recomputing a sealed historical digest is
# forbidden and was not attempted. The only admissible route is the one every stage already has: DECLARE what was
# inserted, so reconstructing any earlier member reverses it and proves the reversal byte for byte against the hash
# the file had before. That is what this block does.
#
# WHAT IT DOES NOT CHANGE. Not one figure of any patient: an independent probe over the two GI cases with the
# ``committed_default`` profile, 121 derived states x 16 fields each, gives
# ``281501a7db3b8d148e0a775528d90784eb5dc64be4bac9b167bfd6a6fae09626`` with the repair and the SAME value without it.
# No magnitude, no profile field, no reader, no authority: ``EXECUTABLE_ADDITIONS`` stays empty.
#
# WHY THE EDIT IS DECLARED ONCE AND THE FILES LISTED APART. The repair IS the same edit in all of them -- 22 files,
# the same three lines added and the same two removed, with no variation whatsoever (measured: the whole diff of the
# repair collapses to five distinct lines). Writing the pair out 21 times would let one copy drift from the others
# without any guard noticing; declaring it once makes a drift impossible by construction, and the per-file SHA below
# is what proves the reversal landed on the right bytes in each file.
MECHANISM_EDIT = (
    ("        text = _live(relative)          # una sola lectura: leerlo dos veces hacia 2**n\n"
     "        if not proved(relative, text):",
     "        if not proved(relative):"),
    ("        return _reverse(relative, text)[0]",
     "        return _reverse(relative, _live(relative))[0]"),
)
#: The files the repair touched, with the SHA-256 of the text each had BEFORE it -- which is the text the sixth
#: amendment's tree holds, and, for the files that predate the amendments, the closure's text too. This stage's own
#: module took the same repair and is NOT listed: it is in ``OWN``, so no earlier tree contains it at all and there is
#: no "before" of it to reconstruct. ``clinical_core/arrival_consciousness.py``, this stage's physics, was not touched
#: by the repair. Each value was obtained by REVERSING the live text and cross-checked, byte for byte, against the
#: file as it stood at ``01e61a07``, the commit before the repair: 22 of 22 matched.
CORE_AT_AMENDMENT_6_MECHANISM = {
    "clinical_core/amendment_1.py": "cbc3bbd3dc40762884d636975efde63282455acb4dc14d586821572766bc6109",
    "clinical_core/amendment_2.py": "e15c8c802c793297aeab83c6559dcfeeb3d43db26716b8241a479b95e9dc4513",
    "clinical_core/amendment_3.py": "0af93f9a8098d3d045784c10085477972cf7f1f34e6782ce843d76448423bd0f",
    "clinical_core/amendment_4.py": "310d43923cbaab34d1220abd583e66b69b31008e9cd20d88201e758b698a166e",
    "clinical_core/amendment_5.py": "6f814a2ab388a653fc25852b889430e5eb0f11e3e00a9bb203c080855609a660",
    "clinical_core/amendment_6.py": "df8fc6e2d97d76a4d6a68b2ce31038cfc74de56fe0af6ad67e284406732ed792",
    "clinical_core/asthma_distress_migration.py": "feacb1fc6bc5cc29fd76fa4584b22fa16476aec6e685880dab4fd15264b2e168",
    "clinical_core/asthma_migration.py": "ddbbfb562a93595985fe189c2d88e7a05a845ca7cee02282cca90f56dd044ca8",
    "clinical_core/closure_guard.py": "1a088d257c6c37230e38d75e34c289d0e8c06cb158927e0ae51c38a266f4020e",
    "clinical_core/distress_closure.py": "17831ecad1a43acf6364d618938ceca3835347b37b7d8c2593e76909f794740b",
    "clinical_core/distributive_tone.py": "b699ca1d56ee67d8ee412aef2e52b4627a1cf9e11dec301022ea40b2ab3ee82b",
    "clinical_core/edema_migration.py": "7d2bd34a883c0253aed4d254f025b400bf178346e348fd3982986c228ef2b464",
    "clinical_core/embolism_migration.py": "1f67472c5fa7079989973f11cb2df356ef048efa3d64acad97ca02b38650c22f",
    "clinical_core/lung_water_reference.py": "23a6f40d17dcf51bd1fa42ec4dc5151297c4f3a47fed241b2edaec64f069ddff",
    "clinical_core/opioid_migration.py": "272e6aa0327e06d84fe082bb677972db4a8017a001660d0e1d62c441add482b6",
    "clinical_core/oxygenation_link.py": "e6cf3ce8ed5bdce43573ea35dab45df141eb251e744c07f765d43e0e230bc824",
    "clinical_core/respiratory_distress.py": "111b07fc869b4eed143f601db29da76287b95004e066a5a9bc721a798b2a5f2a",
    "clinical_core/respiratory_drive.py": "246f4ad5070fb50a64eec686ee4441e896d79c6d717303e1a43c11f7bf5af21b",
    "clinical_core/respiratory_mechanics.py": "71c991ffc0217e478e2510bdb31849ac3ae82be8dfbb9b53b9d3d27df12b65e7",
    "clinical_core/systemic_stress.py": "572c72d8f225ee86fc4f8e40842de15809b29ef53f77edfe201c49c45dde851e",
    "clinical_core/tone_domain.py": "833d355f3d30ac494045c819693d00a3dc9de858f87a24f568dfe3afeee5463b",
}
#: The mechanism repair as a reversal table, one entry per file, every entry the SAME declared edit.
MECHANISM_REVERSAL = {relative: MECHANISM_EDIT for relative in CORE_AT_AMENDMENT_6_MECHANISM}

#: La reparación de la puerta del LISTADO (``TD-762``), como reversión declarada. No es física: es, como la del
#: mecanismo, un cambio del MECANISMO DE RECONSTRUCCIÓN, y por eso va en su propia tabla y no mezclada con aquélla.
#: Qué cerró, medido: la vista histórica tenía DOS puertas y ninguna llevaba las declaraciones de esta etapa. El mapa
#: de fuentes del congelamiento se construye con ``rglob`` y los envoltorios de ruta sólo ESCONDÍAN los archivos
#: propios de cada etapa, devolviendo rutas llanas, así que los 21 módulos de la reparación del mecanismo se leían con
#: sus bytes VIVOS: el digesto de congelamiento de la etapa de cierre daba ``21605c1b…`` donde el sellado es
#: ``3afa71b2…``. Y ``aN_bytes`` leía de DISCO el archivo que la tabla de su propia etapa no declara, de modo que la
#: guarda en pie del cierre declaraba TOCADOS los 15 archivos de cierre de aquella reparación. Las dos puertas
#: responden ahora por la misma decisión —``_of_this_tree``— y por el texto que la vista ya compone: ninguna etapa
#: revierte más que sus propias inserciones, ninguna alcanza la tabla de otra, y nada se excluyó de ninguna lista.
#: El módulo de esta etapa recibió la misma reparación y no se declara: está en ``OWN``, y ningún árbol anterior lo
#: contiene. Cada par se obtuvo REVIRTIENDO el texto vivo y se cotejó byte a byte contra el archivo tal como estaba
#: en la cabeza anterior: 7 de 7 coincidieron, y los seis declarados vuelven a su SHA de ``CORE_AT_AMENDMENT_6``.
LISTING_REVERSAL = {
    "clinical_core/amendment_1.py": (
        ('''    return p2x1a_text(relative).encode("utf-8")
''',
         '''    return p2x1a_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()
'''),
        ('''class _TreeFile(type(CORE_DIR)):
    """The file this stage changed as the closure left it, for a closed audit that reads it by path.
''',
         '''class _TreeFile:
    """The file this stage changed as the closure left it, for a closed audit that reads it by path."""
'''),
        ('''    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()
''',
         '''    def __init__(self, relative):
        self.relative = relative
'''),
        ('''        return p2x1a_bytes(self.relative)

''',
         '''        return p2x1a_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)

'''),
        ('''
    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in _NEW_FILES)

    def _as_this_tree_holds_it(self, paths):
        kept = []
        for item in paths:
            relative = item.relative_to(ROOT).as_posix()
            kept.append(_TreeFile(ROOT / relative) if self._of_this_tree(relative) else item)
        return iter(kept)

    def __truediv__(self, name):
''',
         '''
    def __truediv__(self, name):
'''),
        ('''        if self._of_this_tree(relative):
            return _TreeFile(ROOT / relative)
''',
         '''        if relative in REVERSAL:
            return _TreeFile(relative)
'''),
        ('''        return self._as_this_tree_holds_it(_old_only(sorted(self.path.glob(pattern))))
''',
         '''        return iter(_old_only(sorted(self.path.glob(pattern))))
'''),
        ('''        return self._as_this_tree_holds_it(_old_only(sorted(self.path.rglob(pattern))))
''',
         '''        return iter(_old_only(sorted(self.path.rglob(pattern))))
'''),
    ),
    "clinical_core/amendment_2.py": (
        ('''    return a1_text(relative).encode("utf-8")
''',
         '''    return a1_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()
'''),
        ('''class _A1File(type(CORE_DIR)):
    """A file this stage changed, as the FIRST amendment left it, for an audit that reads it by path.
''',
         '''class _A1File:
    """A file this stage changed, as the FIRST amendment left it, for an audit that reads it by path."""
'''),
        ('''    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()
''',
         '''    def __init__(self, relative):
        self.relative = relative
'''),
        ('''        return a1_bytes(self.relative)

''',
         '''        return a1_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)

'''),
        ('''
    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)

    def __truediv__(self, name):
''',
         '''
    def __truediv__(self, name):
'''),
        ('''        if self._of_this_tree(relative):
            return _A1File(ROOT / relative)
''',
         '''        if relative in REVERSAL:
            return _A1File(relative)
'''),
        ('''        kept = []
        for item in paths:
            relative = item.relative_to(ROOT).as_posix()
            if relative not in OWN:
                kept.append(_A1File(ROOT / relative) if self._of_this_tree(relative) else item)
        return iter(kept)
''',
         '''        return iter([p for p in paths if p.relative_to(ROOT).as_posix() not in OWN])
'''),
    ),
    "clinical_core/amendment_3.py": (
        ('''    return a2_text(relative).encode("utf-8")
''',
         '''    return a2_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()
'''),
        ('''class _A2File(type(CORE_DIR)):
    """A file this stage changed, as the SECOND amendment left it, for an audit that reads it by path.
''',
         '''class _A2File:
    """A file this stage changed, as the SECOND amendment left it, for an audit that reads it by path."""
'''),
        ('''    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()
''',
         '''    def __init__(self, relative):
        self.relative = relative
'''),
        ('''        return a2_bytes(self.relative)

''',
         '''        return a2_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)

'''),
        ('''
    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)

    def __truediv__(self, name):
''',
         '''
    def __truediv__(self, name):
'''),
        ('''        if self._of_this_tree(relative):
            return _A2File(ROOT / relative)
''',
         '''        if relative in REVERSAL:
            return _A2File(relative)
'''),
        ('''        kept = []
        for item in paths:
            relative = item.relative_to(ROOT).as_posix()
            if relative not in OWN:
                kept.append(_A2File(ROOT / relative) if self._of_this_tree(relative) else item)
        return iter(kept)
''',
         '''        return iter([p for p in paths if p.relative_to(ROOT).as_posix() not in OWN])
'''),
    ),
    "clinical_core/amendment_4.py": (
        ('''    return a3_text(relative).encode("utf-8")
''',
         '''    return a3_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()
'''),
        ('''class _A3File(type(CORE_DIR)):
    """A file this stage changed, as the THIRD amendment left it, for a reader that reaches it by path.
''',
         '''class _A3File:
    """A file this stage changed, as the THIRD amendment left it, for a reader that reaches it by path."""
'''),
        ('''    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()
''',
         '''    def __init__(self, relative):
        self.relative = relative
'''),
        ('''        return a3_bytes(self.relative)

''',
         '''        return a3_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)

'''),
        ('''
    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)

    def _own_hidden(self, paths):
''',
         '''
    def _own_hidden(self, paths):
'''),
        ('''                kept.append(_A3File(ROOT / relative) if self._of_this_tree(relative) else item)
''',
         '''                kept.append(item)
'''),
        ('''        return _A3File(ROOT / relative) if self._of_this_tree(relative) else target
''',
         '''        return _A3File(relative) if relative in REVERSAL else target
'''),
    ),
    "clinical_core/amendment_5.py": (
        ('''    return a4_text(relative).encode("utf-8")
''',
         '''    return a4_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()
'''),
        ('''class _A4File(type(CORE_DIR)):
    """A file this stage changed, as the FOURTH amendment left it, for a reader that reaches it by path.
''',
         '''class _A4File:
    """A file this stage changed, as the FOURTH amendment left it, for a reader that reaches it by path."""
'''),
        ('''    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()
''',
         '''    def __init__(self, relative):
        self.relative = relative
'''),
        ('''        return a4_bytes(self.relative)


class _A4Dir(type(CORE_DIR)):
''',
         '''        return a4_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)


class _A4Dir(type(CORE_DIR)):
'''),
        ('''    reason the fourth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)

''',
         '''    reason the fourth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

'''),
        ('''                kept.append(_A4File(ROOT / relative) if self._of_this_tree(relative) else item)
''',
         '''                kept.append(item)
'''),
        ('''        return _A4File(ROOT / relative) if self._of_this_tree(relative) else target
''',
         '''        return _A4File(relative) if relative in REVERSAL else target
'''),
    ),
    "clinical_core/amendment_6.py": (
        ('''    return a5_text(relative).encode("utf-8")
''',
         '''    return a5_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()
'''),
        ('''class _A5File(type(CORE_DIR)):
    """A file this stage changed, as the FIFTH amendment left it, for a reader that reaches it by path.
''',
         '''class _A5File:
    """A file this stage changed, as the FIFTH amendment left it, for a reader that reaches it by path."""
'''),
        ('''    It IS a ``Path`` on purpose (``TD-762``), like the directory wrapper below: this view answers now for EVERY
    source of the tree it rebuilds and not only for the files THIS stage declared, so a reader that LISTS the
    package gets one of these for all of them -- and a wrapper that is not a ``Path`` has no ``str()``, no ordering
    and none of the path operations those readers already do (``relative_to``, ``parts``, ``open``). Nothing is
    stored: the relative name is derived from the path, so a derived path (``.parent``, ``/``) stays coherent.
    """

    @property
    def relative(self):
        """The name this view answers by, derived from the path instead of stored."""
        return self.relative_to(ROOT).as_posix()
''',
         '''    def __init__(self, relative):
        self.relative = relative
'''),
        ('''        return a5_bytes(self.relative)


class _A5Dir(type(CORE_DIR)):
''',
         '''        return a5_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)


class _A5Dir(type(CORE_DIR)):
'''),
        ('''    reason the fifth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

    def _of_this_tree(self, relative) -> bool:
        """A SOURCE of the tree this view rebuilds, not only a file THIS stage declared (``TD-762``).

        Both doors below used to answer ``relative in REVERSAL``, so a module a LATER stage changed came back as
        the live path and a reader that LISTED the package got its live bytes. A stage still reverses only its OWN
        insertions: a module it did not declare is answered through the text door this view composes.
        """
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)

''',
         '''    reason the fifth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

'''),
        ('''                kept.append(_A5File(ROOT / relative) if self._of_this_tree(relative) else item)
''',
         '''                kept.append(item)
'''),
        ('''        return _A5File(ROOT / relative) if self._of_this_tree(relative) else target
''',
         '''        return _A5File(relative) if relative in REVERSAL else target
'''),
    ),
}

#: What this stage inserted, physics and mechanism together. The two parts stay separable on purpose -- a reader must
#: be able to ask which of these files this stage changed BECAUSE OF THE PHYSIOLOGY (two) and which because of the
#: reconstruction mechanism (21) -- and the reversal path treats them identically, because a declared insertion is
#: reversed by what it says, not by why it was made.
REVERSAL = {relative: (PHYSICS_REVERSAL.get(relative, ()) + MECHANISM_REVERSAL.get(relative, ())
                       + LISTING_REVERSAL.get(relative, ()))
            for relative in dict.fromkeys(tuple(PHYSICS_REVERSAL) + tuple(MECHANISM_REVERSAL)
                                          + tuple(LISTING_REVERSAL))}
#: The sixth amendment's own files, by SHA, so the reversal is PROVEN and not asserted.
CORE_AT_AMENDMENT_6 = {**CORE_AT_AMENDMENT_6_PHYSICS, **CORE_AT_AMENDMENT_6_MECHANISM}

_A6_OWN = a6.OWN
#: Files this stage changed that the SIXTH amendment did not: the 21 of the mechanism repair. The two PHYSICS files
#: were already that stage's, so its declared reversal already names them and this stage only redirects where that
#: stage reads the live text; the 21 are new to this stage's table because the repair is new, and each one is
#: reversed and proven here before any earlier stage is asked anything.
NEW_COMMON = tuple(name for name in REVERSAL if name not in a6.REVERSAL)
#: The real reader of the live package, captured at import, as every stage does.
_REAL_LIVE_CORE_SOURCES = a6._REAL_LIVE_CORE_SOURCES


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
    return not problems and hashlib.sha256(back.encode("utf-8")).hexdigest() == CORE_AT_AMENDMENT_6[relative]


def proofs() -> dict:
    return {relative: proved(relative) for relative in REVERSAL}


def a6_text(relative: str) -> str:
    """The fourth amendment's file: the live one with this stage's declared insertions reversed (proven)."""
    if relative in REVERSAL:
        text = _live(relative)          # una sola lectura: leerlo dos veces hacia 2**n
        if not proved(relative, text):
            raise AssertionError(f"{relative} is not the fifth amendment's file plus PHASE2_AMENDMENT_5's insertions")
        return _reverse(relative, text)[0]
    return _live(relative)


def a6_bytes(relative: str) -> bytes:
    return a6_text(relative).encode("utf-8")


def a6_sources(sources: dict) -> dict:
    """A ``path -> sha256`` map of the live package, as the FIFTH amendment's tree would hold it."""
    out = {k: v for k, v in sources.items() if k not in OWN}
    for relative, sha in CORE_AT_AMENDMENT_6.items():
        if relative in out and proved(relative):
            out[relative] = sha
    return out


def live_core_sources() -> dict:
    return _REAL_LIVE_CORE_SOURCES()


def amended_core_digest_now() -> str:
    """The digest of the amended tree, this stage's files included. Its candidate value is recorded outside the package."""
    from . import amendment_1 as a1
    return a1.core_digest(live_core_sources())


def amendment_6_digest_now() -> str:
    """The FIFTH amendment's digest RECOMPUTED from the live tree by reversing this stage's declared insertions."""
    from . import amendment_1 as a1
    return a1.core_digest(a6_sources(live_core_sources()))


def _through(call, *args):
    """Any ancestor's own answer, read THROUGH this stage: install this stage's view on the fourth, then ask it.

    A stage can only undo its own insertions, so an ancestor asked directly would read the live bytes -- which this
    stage changed -- and its reversal would find nothing. The chain is composed, never copied from a constant.
    """
    patcher = x1._Patcher()
    try:
        _install_a6_functions(patcher)
        return call(*args)
    finally:
        patcher.restore()


def amendment_5_digest_now() -> str:
    """The FIFTH amendment's digest, recomputed through this stage and the sixth."""
    return _through(a6.amendment_5_digest_now)


def amendment_4_digest_now() -> str:
    """The FOURTH amendment's digest, recomputed through this stage, the sixth and the fifth."""
    return _through(a6.amendment_4_digest_now)


def amendment_3_digest_now() -> str:
    """The THIRD amendment's digest, recomputed through this stage and every reversal below it."""
    return _through(a6.amendment_3_digest_now)


def _bytes_of(text_of, lower_bytes, relative: str) -> bytes:
    """An ancestor's file in BYTES, with this stage's declared insertions reversed whichever way the caller came.

    Why this exists, measured and not inferred. Every ancestor's ``aN_bytes`` has the same shape --
    ``aN_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()`` -- so a file
    that stage did not declare is read from DISK, through its ``ROOT``. Each stage wraps the ROOT of the stage just
    below it (``_A6Dir`` here, ``_A5Dir`` there, ...), and the wrapper answers only for the files ITS OWN table
    declares; a deeper stage then rebuilds that attribute from the path string, so a wrapper two rungs up is not
    carried down. That was never visible while every declaration was confined to files the predecessor already
    owned. The mechanism repair declares 21 files that the sixth amendment did NOT own, and with it ``a4_bytes``
    was measured returning the LIVE bytes of ``tone_domain.py`` while ``a4_text`` returned the sixth amendment's --
    the same file, two answers, by which door you came in.

    The answer is not to reach down and patch a deeper stage: a stage may only undo its OWN insertions, and the
    chain composes rather than being skipped (``TD-577``). It is to make the BYTES door go through the same
    composed TEXT door for the files THIS stage declares, which is what every stage's own ``aN_bytes`` already does
    for its own table. Nothing below is touched, nothing is cached, and for a file this stage did not declare the
    call goes to the lower stage exactly as before.
    """
    return text_of(relative).encode("utf-8") if relative in REVERSAL else _through(lower_bytes, relative)


def a5_text(relative: str) -> str:
    """The FIFTH amendment's predecessor's file, read through this stage."""
    return _through(a6.a5_text, relative)


def a5_bytes(relative: str) -> bytes:
    return _bytes_of(a5_text, a6.a5_bytes, relative)


def a4_text(relative: str) -> str:
    return _through(a6.a4_text, relative)


def a4_bytes(relative: str) -> bytes:
    return _bytes_of(a4_text, a6.a4_bytes, relative)


def a2_text(relative: str) -> str:
    return _through(a6.a2_text, relative)


def amendment_5_verifies() -> dict:
    return _through(a6.amendment_5_verifies) if hasattr(a6, "amendment_5_verifies") else {}


def amendment_4_verifies() -> dict:
    return _through(a6.amendment_4_verifies)


def amendment_3_verifies() -> dict:
    return _through(a6.amendment_3_verifies)


def amendment_1_verifies() -> dict:
    return _through(a6.amendment_1_verifies)


def closure_sources_of(sources: dict) -> dict:
    """The closure's source map rebuilt from the LIVE hashes, through this stage and every reversal below it.

    The map arrives from the caller, so installing the view is NOT enough: the view redirects the readers that FETCH
    the live hashes themselves, and a map handed in was read before any of that. This stage substitutes its own
    declared files in it FIRST -- which is what every stage's ``aN_sources`` does to the map it builds -- and only
    then asks the stage below. Idempotent on purpose: a map that already came through here drops nothing twice and
    substitutes the same hashes again, so a caller cannot get a different answer by composing it twice.

    Measured, which is how this was found and not by reading the code: handed the live map, this function returned
    ``c890c0fbb943…`` where the closure is ``22b90a6f7f38…``, because a3, a2 and a1 substitute only the files in
    THEIR tables and the 21 of the mechanism repair are in none of them, so their live, repaired hashes went
    straight through. With this stage's substitution applied first it returns the closure's own digest.
    """
    return _through(a6.closure_sources_of, a6_sources(sources))


class _KeysBack:
    """Devuelve a su sitio las claves que esta etapa quita de un registro vivo, por el camino que todo parcheador
    comparte: reasignar un atributo al valor que tenia antes.

    Nace con ``estado = "entero"``. El parcheador anota ese valor y pone ``"recortado"``; al restaurar reasigna
    ``"entero"``, y es ahi donde las claves vuelven. No hace falta que el parcheador sepa nada de diccionarios.
    """

    def __init__(self, mapping, removed):
        object.__setattr__(self, "mapping", mapping)
        object.__setattr__(self, "removed", removed)
        object.__setattr__(self, "estado", "entero")

    def __setattr__(self, name, value):
        object.__setattr__(self, name, value)
        if name == "estado" and value == "entero":
            self.mapping.update(self.removed)


def _hide_the_profile_fields(patch) -> None:
    """The three fields this stage adds to ``CoreProfile``, hidden from an earlier tree's view.

    An earlier stage inspecting the profile's shape must not see fields that did not exist in its tree. The same
    problem the fifth amendment had with the anchor it added, and the same answer: hide exactly this stage's names.
    """
    live = _derived.CoreProfile.__dataclass_fields__
    kept = {name: item for name, item in live.items() if name not in NEW_PROFILE_FIELDS}
    patch.setattr(_derived.CoreProfile, "__dataclass_fields__", kept)
    # Las etapas no COPIAN ese listado: lo REFERENCIAN (`_PROFILE_FIELDS = CoreProfile.__dataclass_fields__`). Si solo
    # se cambia el atributo de la clase, cada alias sigue apuntando al diccionario vivo y la vista queda incoherente:
    # el mismo listado dice dos cosas segun por donde se lo pida. Se reapunta cada alias al MISMO objeto, con lo que la
    # identidad se conserva y una etapa anterior que componga encima calcula su propio recorte sobre este.
    # Esta etapa no guarda alias propio a proposito: lo lee cuando lo necesita, que es un alias menos que
    # reapuntar -- y el aislamiento del paquete no admite `sys` aqui.
    from . import amendment_1 as a1
    from . import amendment_3 as a3
    from . import amendment_6 as a6
    # Los módulos que GUARDAN un alias del listado, que es un hecho del paquete y NO una posición de la cadena: la
    # primera y la tercera son las que agregaron campos de perfil antes, y la quinta es la predecesora de ésta. El
    # `getattr` de abajo resuelve al que no lo tenga, así que nombrarlos de más no rompe nada y nombrarlos de menos
    # dejaría un alias sin recortar, que es el defecto que esta etapa habría heredado de un renombrado mecánico.
    for module in (a1, a3, a6):
        if getattr(module, "_PROFILE_FIELDS", None) is not None:
            patch.setattr(module, "_PROFILE_FIELDS", kept)
    # Un campo del perfil no es solo una forma: tambien es una ENTRADA del registro de parametros, y el golden de
    # cualquier etapa anterior la cuenta. La tercera enmienda es la unica otra que agrego campos de perfil y hace las
    # dos cosas (`_without_the_third_names`); esta hace lo mismo con sus tres nombres, sobre cada registro vivo del
    # paquete y sobre cada instantanea cerrada de ese registro.
    # El registro vivo se recorta EN SU SITIO, no se reapunta. La forma del perfil de arriba se oculta poniendo
    # `__dataclass_fields__` en la CLASE, asi que la ve cualquiera que tenga una referencia a `CoreProfile`, la haya
    # tomado cuando la haya tomado. Reapuntar el registro, en cambio, solo lo ve quien lo pida por el modulo: un
    # archivo que hizo `from clinical_core.derived import PARAMETERS` al importarse se queda con el diccionario de
    # antes. Entonces la misma vista dice dos cosas -- el perfil con tres campos menos y el registro con los tres
    # todavia dentro -- y una etapa anterior que compare las dos cosas falla.
    #
    # Medido el 2026-12-21, y es por donde se encontro: `test_clinical_core_acid_base.py` compara
    # `set(PARAMETERS) == {f.name for f in fields(CoreProfile)}` con las dos referencias tomadas al importarse, bajo
    # la fixture de modulo que encadena esta etapa, y daba los tres nombres de esta enmienda de sobra en el registro.
    #
    # Lo que la medicion mostro, y que no se ve leyendo el codigo: `clinical_core.oxygenation_link.chain` REAPUNTA
    # `derived.PARAMETERS` a un diccionario nuevo, asi que desde ese eslabon en adelante el registro del modulo y el
    # que tiene en la mano quien lo importo al arrancar YA NO SON EL MISMO OBJETO. Esta etapa corre despues, de modo
    # que recortar `_derived.PARAMETERS` -- reapuntandolo o borrandole las claves -- toca la copia del final de la
    # cadena y no la que el archivo de prueba compara. Por eso no basta con el registro vivo.
    #
    # Se recortan EN SU SITIO todas las vistas del registro que el paquete tenga en pie, buscadas por NOMBRE DEL
    # ATRIBUTO mas CONTENIDO y deduplicadas por identidad. Medido al final de la cadena el 2026-12-21, las vistas
    # vivas son cinco y las que llevan estos tres nombres son tres: el registro original de 76 entradas, que
    # `clinical_core.amendment_1._PARAMETERS` conserva y que es EL MISMO OBJETO que importo el archivo de prueba, y
    # dos vistas de 73 en `clinical_core.PARAMETERS` y `clinical_core.shadow.PARAMETERS`. Las otras dos no se tocan
    # y no hace falta excluirlas a mano: la del final de la cadena ya no los lleva, y la de
    # `collapse_architecture` es otro registro, de ocho entradas. `MonkeyPatch.delitem` las repone al salir del contexto, igual que repone el atributo de
    # la clase, que es lo que hace que la forma del perfil si llegue a todos los lectores. Buscar por el NOMBRE del
    # atributo dejaria fuera los alias (`_PARAMETERS` en el modulo de la primera enmienda es el mismo objeto), y
    # buscar solo el vivo deja fuera al lector de fuera del paquete: las dos cosas se han medido hoy.
    #
    # Una copia de verdad -- alguien que hiciera `dict(PARAMETERS)` y la guardara -- sigue siendo otra cosa, y para
    # eso esta la guarda `test_every_import_time_copy_of_a_live_listing_is_declared_by_the_stage`.
    vistas, vistos = [], set()
    for module in [m for m in list(a1.sys.modules.values())
                   if str(getattr(m, "__name__", "")).startswith("clinical_core")]:
        for attribute in ("PARAMETERS", "_PARAMETERS"):
            valor = getattr(module, attribute, None)
            # El nombre acota QUE es un registro de parametros y el contenido acota CUAL: `collapse_architecture`
            # tiene su propio `PARAMETERS`, de ocho entradas y de otra cosa, y no lleva ninguno de estos tres.
            # Buscar sólo por contenido, sin el nombre, toca diccionarios que no son registros y rompe 34 guardias
            # de linaje: medido el 2026-12-21, antes de acotarlo así.
            if (isinstance(valor, dict) and id(valor) not in vistos
                    and any(n in valor for n in NEW_PROFILE_FIELDS)):
                vistos.add(id(valor))
                vistas.append(valor)
    for vista in vistas:
        quitadas = {name: vista.pop(name) for name in NEW_PROFILE_FIELDS if name in vista}
        if quitadas:
            # El parcheador de dentro del paquete (`_Patcher`) sólo sabe reponer ATRIBUTOS: no tiene `delitem`, y
            # tampoco se le puede añadir, porque vive en una fuente del cierre que debe reconstruirse byte a byte.
            # Asi que el retorno de las claves se cuelga del unico camino que los dos parcheadores comparten:
            # guardan el valor anterior de un atributo y lo vuelven a asignar al salir. El testigo nace entero,
            # se le pone `recortado` por el parcheador -- que anota `entero` como valor anterior -- y la reposicion
            # vuelve a asignarle `entero`, que es cuando devuelve las claves a su diccionario.
            patch.setattr(_KeysBack(vista, quitadas), "estado", "recortado")
    for module_name, attribute in a1.CLOSED_SNAPSHOTS:
        closed = __import__(f"clinical_core.{module_name}", fromlist=[attribute])
        held = getattr(closed, attribute)
        patch.setattr(closed, attribute, {k: v for k, v in held.items() if k not in NEW_PROFILE_FIELDS})


def _widen_a6_view(patch) -> None:
    """Everything the fifth amendment's own view needs to read THROUGH this stage: its text, its source map and its
    listing of the package, plus its own files hidden from the earlier listings."""
    patch.setattr(a6, "OWN", tuple(_A6_OWN) + OWN)
    patch.setattr(a6, "_live", a6_text)
    patch.setattr(a6, "_live_text", a6_text)
    patch.setattr(a6, "_REAL_LIVE_CORE_SOURCES", lambda: a6_sources(_REAL_LIVE_CORE_SOURCES()))
    _hide_the_profile_fields(patch)


class _A6File(type(CORE_DIR)):
    """A file this stage changed, as the FIFTH amendment left it, for a reader that reaches it by path.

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
        return a6_text(self.relative)

    def read_bytes(self):
        return a6_bytes(self.relative)


class _A6Dir(type(CORE_DIR)):
    """The repository or package directory as the FIFTH amendment left it. It IS a ``Path`` on purpose, for the same
    reason the fifth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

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
                kept.append(_A6File(ROOT / relative) if self._of_this_tree(relative) else item)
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
        return _A6File(ROOT / relative) if self._of_this_tree(relative) else target


def _install_a6_paths(patch) -> None:
    """Every closed module's path attributes, so a reader that reaches the package BY PATH sees the fourth
    amendment's tree: its text for the files this stage changed and its listing without this stage's own files.

    ``amendment_1`` is in the list for a reason this stage is the first to have, and it was found by MEASUREMENT, not
    by reading the code. The closure's standing guard is ``amendment_1.common_untouched()``: every closure source
    this stage's predecessors did not declare must still be, byte for byte, what the closure record says -- and it
    reads each one through ``amendment_1.ROOT``. No stage wraps that attribute: the second amendment's closure view
    puts back the FIRST amendment's own reader and unwraps only the CLOSED modules' paths, and no later stage names
    the first amendment among the modules whose paths it redirects. That was harmless while every declaration lived
    in files the predecessor already owned, because then the guard's own filter excluded them. The mechanism repair
    declares 21 files the sixth amendment did not own, 15 of them sources of the closure itself, so the guard read
    the LIVE, repaired bytes and reported them as touched -- correctly, and with the right remedy: give it this
    stage's own proven reversal, which is what ``_A6File`` hands back. Measured before and after: ``touched`` went
    from those 15 files to none, with the closure digest recomputing in both readings.

    What this does NOT do: it does not reach into a deeper stage's view. ``_A6Dir`` answers only for the files THIS
    stage's table declares, with this stage's reversal, proven by SHA on every call; every other path goes through
    untouched. The stages between keep their own wrappers, which they install after this one and which replace it
    where they reach -- the second amendment through the sixth each wrap the ROOT of the stage just below them, so
    naming them here would change nothing and they are not named.
    """
    from . import amendment_1 as a1
    from . import calibration as _calibration
    for module in a1._imported_closed_modules() + [_calibration, a1.bf, a1, a6]:
        for attribute in a1._PATH_ATTRIBUTES:
            value = getattr(module, attribute, None)
            if isinstance(value, Path):
                patch.setattr(module, attribute, _A6Dir(value))


def _install_a6_functions(patch) -> None:
    """The fourth amendment's own functions reading the FIFTH amendment's tree, by text and by path. Everything that
    stage then does to the third, the second, the first and the closure composes on top of this, unchanged."""
    _widen_a6_view(patch)
    _install_a6_paths(patch)


def historical_closure_verifies() -> dict:
    """The closure's own verdict, recomputed through this stage and every one below it."""
    return _through(a6.historical_closure_verifies)


def historical_closure_digest_now() -> str:
    return _through(a6.historical_closure_digest_now)


def amendment_6_verifies() -> dict:
    """This stage's own verdict about its predecessor: the SIXTH amendment's digest, recomputed from the live tree.

    Hasta aquí se llamaba `amendment_5_verifies` y PISABA al delegado de más arriba, que es el que recompone el
    veredicto de la quinta a través de la sexta: la etapa respondía por su predecesora cuando le preguntaban por la
    anterior a ella. El nombre va por el miembro del que habla.
    """
    recomputed = amendment_6_digest_now()
    return {"member": PREDECESSOR, "certified": AMENDMENT_6_DIGEST, "recomputed": recomputed,
            "verifies": recomputed == AMENDMENT_6_DIGEST, "reversal_proved": proofs()}


def chain(patch) -> None:
    """For the closed packages' test fixtures: the Phase-2 closure's view, read through this stage."""
    _widen_a6_view(patch)
    _install_a6_paths(patch)
    a6.chain(patch)


def tree(patch) -> None:
    """The whole closure tree for the closed packages' own analysis and tests, read through this stage."""
    _widen_a6_view(patch)
    _install_a6_paths(patch)
    a6.tree(patch)


def amendment_6_tree(patch) -> None:
    """The tree as the SIXTH amendment left it, for that amendment's own tests: its files by text and by path, its
    digest by its own definition, its listings without this stage's files, and its shape (without this stage's
    profile fields). This is the PREDECESSOR's tree, which is what this stage alone knows how to rebuild."""
    _widen_a6_view(patch)
    _install_a6_paths(patch)


def amendment_5_tree(patch) -> None:
    """The tree as the FIFTH amendment left it, read THROUGH this stage and the sixth: a stage only knows how to
    undo ITS OWN insertions, so the sixth's view composes on top of this one's."""
    _install_a6_functions(patch)
    a6.amendment_5_tree(patch)


def amendment_4_tree(patch) -> None:
    """The tree as the FOURTH amendment left it, read THROUGH this stage and the ones below it."""
    _install_a6_functions(patch)
    a6.amendment_4_tree(patch)


def amendment_3_tree(patch) -> None:
    _install_a6_functions(patch)
    a6.amendment_3_tree(patch)


def amendment_1_tree(patch) -> None:
    _install_a6_functions(patch)
    a6.amendment_1_tree(patch)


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

# -- the deepest rung: what the shift cannot derive, asked of the fifth amendment the same way as everything else ----
def a2_text(relative: str) -> str:
    """The SECOND amendment's file, read through this stage and every one below it."""
    return _through(a6.a2_text, relative)


def a2_bytes(relative: str) -> bytes:
    return _bytes_of(a2_text, a6.a2_bytes, relative)


def amendment_2_digest_now() -> str:
    """The SECOND amendment's digest, recomputed through this stage, the fifth, the fourth and the third."""
    return _through(a6.amendment_2_digest_now)


def amendment_2_verifies() -> dict:
    return _through(a6.amendment_2_verifies)


def amendment_2_tree(patch) -> None:
    _install_a6_functions(patch)
    a6.amendment_2_tree(patch)


def statement() -> dict:
    """What this stage is, for its record: read, never written from the record."""
    return {"revision": REVISION, "predecessor": PREDECESSOR, "decided": DECIDED, "own": list(OWN),
            "stands_on": {"PHASE2_AMENDMENT_6": AMENDMENT_6_DIGEST, "PHASE2_AMENDMENT_4": AMENDMENT_5_DIGEST,
                          "PHASE2_AMENDMENT_3": AMENDMENT_4_DIGEST, "PHASE2_AMENDMENT_2": AMENDMENT_3_DIGEST,
                          "PHASE2_AMENDMENT_1": AMENDMENT_2_DIGEST},
            "adds": {"profile_fields": list(NEW_PROFILE_FIELDS), "default": None,
                     "rules": list(x7.PROVENANCE_RULES), "provenances": list(x7.PROVENANCES),
                     "reversible_in_principle": list(x7.REVERSIBLE_IN_PRINCIPLE),
                     "irreversible_in_the_encounter": list(x7.IRREVERSIBLE_IN_THE_ENCOUNTER),
                     "causes_kept_separate": list(x7.CAUSES),
                     "causes_without_a_channel_of_their_own": list(x7.causes_without_a_channel_of_their_own()),
                     "arrival_floor": {"read_from": "clinical_core/systemic_consciousness.py ARRIVAL_FLOOR, "
                                                    "unchanged", "partitioned_not_replaced": True}},
            "magnitudes_introduced": [],
            "changes_no_committed_behaviour": ("unset (None) there is no provenance reader, so primary_neurologic is "
                                               "exactly what it was before this stage"),
            "is_not": ["a discharge: a reversible arrival burden is named and stays put",
                       "a composition rule: today max, with product, max and mean registered and none chosen",
                       "a channel for the substrate or for the drug depression, which is the next step",
                       "a change to N, whose staticness is correct for the structural injury",
                       "a mechanism of one family", "a calibration", "read by the integration step"],
            "does_not_do": list(x7.what_this_stage_does_not_do()),
            "reversal_proved": proofs(), "tuples_added": {k: list(v) for k, v in TUPLES_ADDED.items()},
            "executable_additions": list(EXECUTABLE_ADDITIONS),
            "calibrated": False, "approved": False}
