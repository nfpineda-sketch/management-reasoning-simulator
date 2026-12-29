"""PHASE2_AMENDMENT_7: the formal successor stage of PHASE2_AMENDMENT_6 (shadow only, unset by default).

The historical Phase-2 closure (d2cca46, digest 22b90a6f...), PHASE2_AMENDMENT_1 (10b45ce2...), PHASE2_AMENDMENT_2
(a0af7d08...), PHASE2_AMENDMENT_3 (867bac09...), PHASE2_AMENDMENT_4 (a7bdd4ad...), PHASE2_AMENDMENT_5 (4cf26c7d...)
and PHASE2_AMENDMENT_6 are NOT rewritten here. This stage follows the sixth the way that one followed the fifth: it
DECLARES what it inserted into the two common files it changed (``derived.py`` and ``decision_pack.py``), so the sixth
amendment's files are rebuilt from the live ones by reversing those insertions and proven by their SHA; the stages
before it are rebuilt from those by their own declared reversals, so the closure and every stage in between keep
reconstructing exactly and every digest recomputes to the value it was certified at.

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

#: What this stage inserted, as (live text, text before): reversing them in order gives the sixth
#: amendment's file.
REVERSAL = {
    "clinical_core/decision_pack.py": (('                        "clinical_core/amendment_6.py", "clinical_core/conduction.py",\n                        # PHASE2_AMENDMENT_7: su modulo de etapa. Su fisica, `arrival_consciousness.py`, SI es\n                        # fuente del paquete, igual que la de la sexta: es fisica y el digesto debe cubrirla.\n                        "clinical_core/amendment_7.py")', '                        "clinical_core/amendment_6.py", "clinical_core/conduction.py")'),),
    "clinical_core/derived.py": (('    conduction_block_rule: str | None = None\n    # PHASE2_AMENDMENT_7: how an ARRIVAL consciousness impairment is attributed to a provenance, UNSET (None) by\n    # default. Unset there is no provenance reader at all and ``primary_neurologic`` is exactly what it was. The\n    # physics lives in ``arrival_consciousness.py`` and introduces NO magnitude: it PARTITIONS the arrival floor the\n    # certified amendment already declares, the parts sum to that floor exactly, and nothing discharges -- letting a\n    # reversible arrival burden relax would need a time constant this stage does not have and does not invent.\n    arrival_impairment_provenance_rule: str | None = None\n    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))', '    conduction_block_rule: str | None = None\n    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))'),
                                 ('    "arrival_impairment_provenance_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_7): how an ARRIVAL "\n                                           "consciousness impairment is attributed to a provenance "\n                                           "(DECLARED_PROVENANCE_ATTRIBUTES), or None, which is no reader at all and "\n                                           "primary_neurologic exactly as before. It is a claim about what a chart "\n                                           "entry MEANS -- of what cause the floor the patient arrived with is -- so "\n                                           "it is declared by a faculty decision and never assumed. It carries NO "\n                                           "magnitude: the floor is the certified amendment ARRIVAL_FLOOR, read and "\n                                           "partitioned, and the parts sum to it exactly. Nothing discharges: a "\n                                           "reversible arrival burden is NAMED and stays put, because relaxing it "\n                                           "needs a time constant this stage does not have"),\n    "conduction_block_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_6): whether a DECLARED structural "', '    "conduction_block_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_6): whether a DECLARED structural "')),
}

#: The sixth amendment's own files, by SHA, so the reversal is PROVEN and not asserted.
CORE_AT_AMENDMENT_6 = {
    "clinical_core/decision_pack.py": "8a1dfd22bc9675370005ce3174e1adf58d38fa6088f588baf8019f3441b7a0c4",
    "clinical_core/derived.py": "f8a7a2b49ba812680d66139e92d41c6538839548e63ae78740667d1407cbb014",
}

_A6_OWN = a6.OWN
#: Files this stage changed that the FIFTH amendment did not: none. Both were already that stage's, so its
#: declared reversal already names them and this stage only redirects where that stage reads the live text.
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
    return a6_text(relative).encode("utf-8") if relative in REVERSAL else (ROOT / relative).read_bytes()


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


def a5_text(relative: str) -> str:
    """The FIFTH amendment's predecessor's file, read through this stage."""
    return _through(a6.a5_text, relative)


def a5_bytes(relative: str) -> bytes:
    return _through(a6.a5_bytes, relative)


def a4_text(relative: str) -> str:
    return _through(a6.a4_text, relative)


def a4_bytes(relative: str) -> bytes:
    return _through(a6.a4_bytes, relative)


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
    """The closure's source map rebuilt from the LIVE hashes, through this stage and every reversal below it."""
    return _through(a6.closure_sources_of, sources)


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


class _A6File:
    """A file this stage changed, as the FIFTH amendment left it, for a reader that reaches it by path."""

    def __init__(self, relative):
        self.relative = relative

    def read_text(self, encoding="utf-8"):
        return a6_text(self.relative)

    def read_bytes(self):
        return a6_bytes(self.relative)

    def relative_to(self, other):
        return (ROOT / self.relative).relative_to(other)

    def __getattr__(self, name):
        return getattr(ROOT / self.relative, name)

    def __fspath__(self):
        return str(ROOT / self.relative)


class _A6Dir(type(CORE_DIR)):
    """The repository or package directory as the FIFTH amendment left it. It IS a ``Path`` on purpose, for the same
    reason the fifth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

    def _own_hidden(self, paths):
        kept = []
        for item in paths:
            try:
                relative = item.relative_to(ROOT).as_posix()
            except ValueError:
                relative = None
            if relative not in OWN:
                kept.append(item)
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
        return _A6File(relative) if relative in REVERSAL else target


def _install_a6_paths(patch) -> None:
    """Every closed module's path attributes, so a reader that reaches the package BY PATH sees the fourth
    amendment's tree: its text for the files this stage changed and its listing without this stage's own files."""
    from . import amendment_1 as a1
    from . import calibration as _calibration
    for module in a1._imported_closed_modules() + [_calibration, a1.bf, a6]:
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
    return _through(a6.a2_bytes, relative)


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
