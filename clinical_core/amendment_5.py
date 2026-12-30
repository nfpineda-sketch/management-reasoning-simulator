"""PHASE2_AMENDMENT_5: the formal successor stage of PHASE2_AMENDMENT_4 (shadow only, unset by default).

The historical Phase-2 closure (d2cca46, digest 22b90a6f...), PHASE2_AMENDMENT_1 (10b45ce2..., certified),
PHASE2_AMENDMENT_2 (a0af7d08..., certified), PHASE2_AMENDMENT_3 (867bac09..., certified) and PHASE2_AMENDMENT_4
(a7bdd4ad..., certified) are NOT rewritten here. This stage follows the fourth the way that one followed the third:
it DECLARES what it inserted into the two common files it changed (``derived.py`` and ``decision_pack.py``), so the
fourth amendment's files are rebuilt from the live ones by reversing those insertions and proven by their SHA; the
stages before it are rebuilt from those by their own declared reversals, so the closure and every stage in between
keep reconstructing exactly and every digest recomputes to the value it was certified at.

WHAT THIS STAGE ADDS TO THE PHYSIOLOGY. ``cerebral_substrate.py`` (its own file): the CEREBRAL SUBSTRATE reader --
glucose to a reversible systemic burden, with the shape the hypoxaemic drive mapping already has -- and the RULE that
combines two burdens on the same reversible coordinate when a patient has both a delivery deficit and a substrate
one. Three profile fields, all ``None`` by default: ``cerebral_glucose_mapping``, ``cerebral_glucose_gain`` and
``reversible_load_rule``. Unset there is no substrate reader and no rule, so the reversible coordinate is fed by the
delivery pathway alone and **every committed behaviour of every family is unchanged**.

WHY THE RULE IS DECLARED AND NOT ASSUMED. Taking the worst insult, adding both bounded at 1, or giving the delivery
priority are three different clinical claims, and on the same patient they are two observable categories apart. So a
profile names one or none, and MAXIMUM is the initial candidate the faculty decision adopted for comparison
(FD-A5-02); nothing is calibrated and nothing is approved.

WHY IT IS NOT A CASE PARAMETER. The three fields are PROFILE fields, like every candidate region before them
(acid-base, lung water, mechanics, distress, central availability, systemic stress, vasodilatory burden, common
vasoconstrictor tone). No case-parameter provenance, no golden record and no decision-pack output changes because of
them, and adopting a mapping for a family stays a faculty decision.

NOTHING EXECUTABLE READS IT YET. ``clinical_core.integration`` does not import ``cerebral_substrate``: the Phase-3
development layer does, in the shadow, to measure what promoting it would mean. That is how the Amendment-2 region
arrived too. ``EXECUTABLE_ADDITIONS`` is therefore empty, and that is a statement, not an omission.

The amended core's own digest lives OUTSIDE this package (the amendment record and the runtime's lineage), because it
covers this file too.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from . import amendment_4 as a4
from . import cerebral_substrate as x5
from . import derived as _derived
from . import tone_domain as x1

ROOT = a4.ROOT
CORE_DIR = a4.CORE_DIR
REVISION = "PHASE2_AMENDMENT_5"
PREDECESSOR = "PHASE2_AMENDMENT_4"
DECIDED = "2026-12-21"
OWN = ("clinical_core/amendment_5.py", "clinical_core/cerebral_substrate.py")
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_5.json"
#: The certified digests this stage stands on: immutable, named here to be VERIFIED, never to be replaced.
AMENDMENT_4_DIGEST = "a7bdd4ada7c2056a737ef7f1c39ae51b890c637ecd43b260c65aa37035b69cf0"
AMENDMENT_3_DIGEST = a4.AMENDMENT_3_DIGEST
AMENDMENT_2_DIGEST = a4.AMENDMENT_2_DIGEST
AMENDMENT_1_DIGEST = a4.AMENDMENT_1_DIGEST
#: What this stage adds to the EXECUTABLE core: NOTHING. ``integration`` does not import the substrate reader, and the
#: Phase-3 shadow layer is what reads it. Declared empty on purpose, so a guard that checks the executable set sees
#: that this stage grew the package without growing what the integration step loads.
EXECUTABLE_ADDITIONS = ()
#: What the stage registers, as each stage did: its stage module is not a source of the decision pack. Its PHYSICS file
#: is, because it is physics and the pack's digest must cover it.
TUPLES_ADDED = {"PACK_DIGEST_EXCLUDED": ("clinical_core/amendment_5.py",)}
#: The names this stage adds to the live CoreProfile, which every earlier tree's view leaves out.
NEW_PROFILE_FIELDS = x5.NEW_PROFILE_FIELDS

#: What this stage inserted, as (live text, text before): reversing them in order gives the fourth amendment's file.
REVERSAL = {'clinical_core/decision_pack.py': (('                        "clinical_core/amendment_3.py", '
                                     '"clinical_core/amendment_4.py",\n'
                                     '                        # PHASE2_AMENDMENT_5: su módulo de etapa y su física. '
                                     'La física queda fuera porque NADA\n'
                                     '                        # ejecutable la importa -- `integration` no la carga y '
                                     'la lee la capa de desarrollo de la\n'
                                     '                        # Fase 3 --, así que no puede cambiar ninguna tabla de '
                                     'este paquete; y el registro del\n'
                                     '                        # paquete está pinchado por bytes en el índice '
                                     'histórico, de modo que no se regenera.\n'
                                     '                        "clinical_core/amendment_5.py", '
                                     '"clinical_core/cerebral_substrate.py")',
                                     '                        "clinical_core/amendment_3.py", '
                                     '"clinical_core/amendment_4.py")'),),
 'clinical_core/derived.py': (('    vasoconstrictor_support_to_tone_gain: float | None = None\n'
                               '    # PHASE2_AMENDMENT_5: the CEREBRAL SUBSTRATE reader and the rule that combines '
                               'two burdens on the SAME reversible\n'
                               '    # coordinate, all three UNSET (None) by default. Unset there is no substrate '
                               'reader and no rule, so the reversible\n'
                               '    # coordinate is fed by the delivery pathway alone and every committed behaviour '
                               'of every family is unchanged. The\n'
                               '    # mapping has the shape the hypoxaemic one already has (linear between its '
                               'points, held outside them) and the\n'
                               '    # physics lives in ``cerebral_substrate.py``; nothing here relates a number to a '
                               'clinical category.\n'
                               '    cerebral_glucose_mapping: tuple[tuple[float, float], ...] | None = None\n'
                               '    cerebral_glucose_gain: float | None = None\n'
                               '    reversible_load_rule: str | None = None\n'
                               '    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))',
                               '    vasoconstrictor_support_to_tone_gain: float | None = None\n'
                               '    pressure_levels: tuple[tuple[float, int], ...] = ((80.0, 1), (65.0, 2))'),
                              ('    "cerebral_glucose_mapping": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_5): glucose '
                               '(mg/dL) to a reversible systemic "\n'
                               '                                              "burden, as points read downwards and '
                               'held outside them, the same shape "\n'
                               '                                              "the hypoxaemic drive mapping has for '
                               'saturation; None by default (no "\n'
                               '                                              "substrate reader at all). No point is '
                               'chosen and none is approved: it "\n'
                               '                                              "is the lever, not a calibration, and '
                               'it never maps a number to a "\n'
                               '                                              "clinical category"),\n'
                               '    "cerebral_glucose_gain": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_5): the weight '
                               'on that mapping\'s signal; None by "\n'
                               '                                           "default. A mapping without a gain, or a '
                               'gain without a mapping, is a "\n'
                               '                                           "declaration half made and reads as no '
                               'reader"),\n'
                               '    "reversible_load_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_5): how two '
                               'burdens on the SAME reversible "\n'
                               '                                          "coordinate combine -- MAXIMUM, '
                               'BOUNDED_SUM or OXYGEN_PRIORITY -- when a "\n'
                               '                                          "patient has both a delivery deficit and a '
                               'substrate deficit. None by "\n'
                               '                                          "default, which is the delivery pathway '
                               'alone, exactly as before this "\n'
                               '                                          "stage. The three are measurably different '
                               '(two observable categories apart "\n'
                               '                                          "on the same patient), so the rule is '
                               'declared by a faculty decision and "\n'
                               '                                          "never assumed; MAXIMUM is the initial '
                               'candidate and none is approved"),\n'
                               '    "systemic_stress_to_sympathetic_gain": (PROVISIONAL, "UNSET (P2V-1): sympathetic '
                               'drive per unit of the common "',
                               '    "systemic_stress_to_sympathetic_gain": (PROVISIONAL, "UNSET (P2V-1): sympathetic '
                               'drive per unit of the common "'))}

#: The fourth amendment's own files, by SHA, so the reversal is PROVEN and not asserted.
CORE_AT_AMENDMENT_4 = {
    'clinical_core/decision_pack.py': 'b0c4a035a580157cad1f5074c20478a0d5a034c69255535cd49a8d7c244f3ec1',
    'clinical_core/derived.py': '2469a96112d0283214f1f493546c2de8d989d013dc81def63dc3864b70569f27',
}

_A4_OWN = a4.OWN
#: Files this stage changed that the FOURTH amendment did not: none. Both were already that stage's, so its declared
#: reversal already names them and this stage only redirects where that stage reads the live text.
NEW_COMMON = tuple(name for name in REVERSAL if name not in a4.REVERSAL)
#: The real reader of the live package, captured at import, as every stage does.
_REAL_LIVE_CORE_SOURCES = a4._REAL_LIVE_CORE_SOURCES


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
    return not problems and hashlib.sha256(back.encode("utf-8")).hexdigest() == CORE_AT_AMENDMENT_4[relative]


def proofs() -> dict:
    return {relative: proved(relative) for relative in REVERSAL}


def a4_text(relative: str) -> str:
    """The fourth amendment's file: the live one with this stage's declared insertions reversed (proven)."""
    if relative in REVERSAL:
        text = _live(relative)          # una sola lectura: leerlo dos veces hacia 2**n
        if not proved(relative, text):
            raise AssertionError(f"{relative} is not the fourth amendment's file plus PHASE2_AMENDMENT_5's insertions")
        return _reverse(relative, text)[0]
    return _live(relative)


def a4_bytes(relative: str) -> bytes:
    return a4_text(relative).encode("utf-8")


def a4_sources(sources: dict) -> dict:
    """A ``path -> sha256`` map of the live package, as the FOURTH amendment's tree would hold it."""
    out = {k: v for k, v in sources.items() if k not in OWN}
    for relative, sha in CORE_AT_AMENDMENT_4.items():
        if relative in out and proved(relative):
            out[relative] = sha
    return out


def live_core_sources() -> dict:
    return _REAL_LIVE_CORE_SOURCES()


def amended_core_digest_now() -> str:
    """The digest of the amended tree, this stage's files included. Its candidate value is recorded outside the package."""
    from . import amendment_1 as a1
    return a1.core_digest(live_core_sources())


def amendment_4_digest_now() -> str:
    """The FOURTH amendment's digest RECOMPUTED from the live tree by reversing this stage's declared insertions."""
    from . import amendment_1 as a1
    return a1.core_digest(a4_sources(live_core_sources()))


def _through(call, *args):
    """Any ancestor's own answer, read THROUGH this stage: install this stage's view on the fourth, then ask it.

    A stage can only undo its own insertions, so an ancestor asked directly would read the live bytes -- which this
    stage changed -- and its reversal would find nothing. The chain is composed, never copied from a constant.
    """
    patcher = x1._Patcher()
    try:
        _install_a4_functions(patcher)
        return call(*args)
    finally:
        patcher.restore()


def amendment_3_digest_now() -> str:
    """The THIRD amendment's digest, recomputed through this stage and the fourth."""
    return _through(a4.amendment_3_digest_now)


def amendment_2_digest_now() -> str:
    """The SECOND amendment's digest, recomputed through this stage, the fourth and the third."""
    return _through(a4.amendment_2_digest_now)


def a3_text(relative: str) -> str:
    """The FOURTH amendment's predecessor's file, read through this stage."""
    return _through(a4.a3_text, relative)


def a3_bytes(relative: str) -> bytes:
    return _through(a4.a3_bytes, relative)


def a2_text(relative: str) -> str:
    return _through(a4.a2_text, relative)


def a2_bytes(relative: str) -> bytes:
    return _through(a4.a2_bytes, relative)


def a1_text(relative: str) -> str:
    return _through(a4.a1_text, relative)


def amendment_3_verifies() -> dict:
    return _through(a4.amendment_3_verifies) if hasattr(a4, "amendment_3_verifies") else {}


def amendment_2_verifies() -> dict:
    return _through(a4.amendment_2_verifies)


def amendment_1_verifies() -> dict:
    return _through(a4.amendment_1_verifies)


def closure_sources_of(sources: dict) -> dict:
    """The closure's source map rebuilt from the LIVE hashes, through this stage and every reversal below it."""
    return _through(a4.closure_sources_of, sources)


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
    problem the fourth amendment had with the anchor it added, and the same answer: hide exactly this stage's names.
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
    for module in (a1, a3):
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


def _widen_a4_view(patch) -> None:
    """Everything the fourth amendment's own view needs to read THROUGH this stage: its text, its source map and its
    listing of the package, plus its own files hidden from the earlier listings."""
    patch.setattr(a4, "OWN", tuple(_A4_OWN) + OWN)
    patch.setattr(a4, "_live", a4_text)
    patch.setattr(a4, "_live_text", a4_text)
    patch.setattr(a4, "_REAL_LIVE_CORE_SOURCES", lambda: a4_sources(_REAL_LIVE_CORE_SOURCES()))
    _hide_the_profile_fields(patch)


class _A4File(type(CORE_DIR)):
    """A file this stage changed, as the FOURTH amendment left it, for a reader that reaches it by path.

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
        return a4_text(self.relative)

    def read_bytes(self):
        return a4_bytes(self.relative)


class _A4Dir(type(CORE_DIR)):
    """The repository or package directory as the FOURTH amendment left it. It IS a ``Path`` on purpose, for the same
    reason the fourth stage's class is: a wrapper that is not one is silently skipped and the views stop composing."""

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
                kept.append(_A4File(ROOT / relative) if self._of_this_tree(relative) else item)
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
        return _A4File(ROOT / relative) if self._of_this_tree(relative) else target


def _install_a4_paths(patch) -> None:
    """Every closed module's path attributes, so a reader that reaches the package BY PATH sees the fourth
    amendment's tree: its text for the files this stage changed and its listing without this stage's own files."""
    from . import amendment_1 as a1
    from . import calibration as _calibration
    for module in a1._imported_closed_modules() + [_calibration, a1.bf, a4]:
        for attribute in a1._PATH_ATTRIBUTES:
            value = getattr(module, attribute, None)
            if isinstance(value, Path):
                patch.setattr(module, attribute, _A4Dir(value))


def _install_a4_functions(patch) -> None:
    """The fourth amendment's own functions reading the FOURTH amendment's tree, by text and by path. Everything that
    stage then does to the third, the second, the first and the closure composes on top of this, unchanged."""
    _widen_a4_view(patch)
    _install_a4_paths(patch)


def historical_closure_verifies() -> dict:
    """The closure's own verdict, recomputed through this stage and every one below it."""
    return _through(a4.historical_closure_verifies)


def historical_closure_digest_now() -> str:
    return _through(a4.historical_closure_digest_now)


def amendment_4_verifies() -> dict:
    """This stage's own verdict about its predecessor: the fourth amendment's digest, recomputed from the live tree."""
    recomputed = amendment_4_digest_now()
    return {"member": PREDECESSOR, "certified": AMENDMENT_4_DIGEST, "recomputed": recomputed,
            "verifies": recomputed == AMENDMENT_4_DIGEST, "reversal_proved": proofs()}


def chain(patch) -> None:
    """For the closed packages' test fixtures: the Phase-2 closure's view, read through this stage."""
    _widen_a4_view(patch)
    _install_a4_paths(patch)
    a4.chain(patch)


def tree(patch) -> None:
    """The whole closure tree for the closed packages' own analysis and tests, read through this stage."""
    _widen_a4_view(patch)
    _install_a4_paths(patch)
    a4.tree(patch)


def amendment_4_tree(patch) -> None:
    """The tree as the FOURTH amendment left it, for that amendment's own tests: its files by text and by path, its
    digest by its own definition, its listings without this stage's files, and its shape (without this stage's
    profile fields)."""
    _widen_a4_view(patch)
    _install_a4_paths(patch)


def amendment_3_tree(patch) -> None:
    """The tree as the THIRD amendment left it, read THROUGH this stage and the fourth."""
    _install_a4_functions(patch)
    a4.amendment_3_tree(patch)


def amendment_2_tree(patch) -> None:
    _install_a4_functions(patch)
    a4.amendment_2_tree(patch)


def amendment_1_tree(patch) -> None:
    _install_a4_functions(patch)
    a4.amendment_1_tree(patch)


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
            "stands_on": {"PHASE2_AMENDMENT_4": AMENDMENT_4_DIGEST, "PHASE2_AMENDMENT_3": AMENDMENT_3_DIGEST,
                          "PHASE2_AMENDMENT_2": AMENDMENT_2_DIGEST, "PHASE2_AMENDMENT_1": AMENDMENT_1_DIGEST},
            "adds": {"profile_fields": list(NEW_PROFILE_FIELDS), "layer": x5.LAYER, "default": None,
                     "rules": list(x5.REVERSIBLE_RULES), "initial_candidate_rule": x5.MAXIMUM,
                     "contract": x5.CONTRACT},
            "changes_no_committed_behaviour": ("unset (None) there is no substrate reader and no combination rule, so "
                                               "the reversible coordinate is fed by the delivery pathway alone"),
            "is_not": ["a relation between a number and a clinical category", "ordinal arithmetic",
                       "a mechanism of one family", "a calibration", "read by the integration step"],
            "reversal_proved": proofs(), "tuples_added": {k: list(v) for k, v in TUPLES_ADDED.items()},
            "executable_additions": list(EXECUTABLE_ADDITIONS),
            "calibrated": False, "approved": False}
