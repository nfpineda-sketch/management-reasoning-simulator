"""P3-11: the GI acceptance battery as live-shadow evidence, read off the real battery.

Read-only with respect to the encounter, as P3-1 and P3-4 are: the legacy engine stays the only runtime
authority (``runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY`` is False) and nothing here writes a patient
state, a ledger, a score or a trace. What it adds is evidence instead of a promise:

- it plays the repository's own acceptance battery (``pilot_acceptance.battery``), once with the shadow off
  and once in ``shadow_compare``, and compares the authoritative record of each scenario byte for byte. No
  scenario is invented here: the battery's categories and scripts are the ones Phase 0 froze;
- per scenario it reads the live minute digests, replays the scenario's own serialized artifact through
  ``runtime_shadow_families.replay_shadow_encounter`` -- the same primitive the live path uses -- and reports
  whether the two agree digest by digest, not observable by observable;
- it classifies every GI action class the battery exercises as FULLY_MIRRORED, STRUCTURAL_ONLY or
  UNSUPPORTED, so a treatment the core cannot represent is named instead of showing up later as physiology;
- it reports comparability by domain, and every divergence by its declared class. No numeric tolerance is
  defined here, and none is needed: the baseline is the committed golden.

Nothing in this module selects or approves a clinical magnitude: the snapshot is whatever the adapter's own
policy gives (for GI, the committed default profile, which reads no band).
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from functools import lru_cache
from pathlib import Path
from contextlib import contextmanager
from typing import Any, Mapping, Sequence

import runtime_shadow as rs
import runtime_shadow_families as fam

MODULE_VERSION = "P3-11"

#: How a GI action class is represented in the shadow.
FULLY_MIRRORED = "FULLY_MIRRORED"
#: The engine ran it, the core has no physiology for it and Phase 2 declares it non-physiological.
STRUCTURAL_ONLY = "STRUCTURAL_ONLY"
#: The engine ran it, it changes management, and the common mapping has no writer for it.
UNSUPPORTED = "UNSUPPORTED"

#: Comparability of a domain in one minute (P3-11-6).
COMPARABLE = "COMPARABLE"
PARTIALLY_COMPARABLE = "PARTIALLY_COMPARABLE"
NOT_COMPARABLE = "NOT_COMPARABLE"

#: The safety-critical conditions of P3-11-8. A scenario fails if any of them is true.
#:
#: PHASE2_AMENDMENT_5 (2026-12-21), defecto material reparado: ``phase2_digest_changed`` se calculaba como
#: ``not core_lineage_ok()``, que es la compuerta ENTERA y no el digesto del cierre. Con un nucleo activo CANDIDATO
#: -el estado normal y autorizado de una enmienda abierta- la condicion se encendia en los 34 escenarios diciendo que
#: el digesto de la Fase 2 habia cambiado, cuando el veredicto de la misma corrida dice que NO cambio
#: (``historical_closure_verifies`` verdadero, digesto ``22b90a6f...``). Una condicion critica de seguridad que
#: informa una causa demostrablemente falsa es peor que ninguna: manda a buscar una corrupcion del cierre que no
#: ocurrio y tapa el estado real. Ahora cada una de las cuatro condiciones de la compuerta se informa por separado:
#: tres siguen siendo criticas de seguridad -el cierre no verifica, el nucleo activo no es miembro del linaje, el
#: arbol vivo no recomputa al digesto que el linaje declara- y la cuarta, que el miembro activo todavia no esté
#: certificado, es un ESTADO declarado de la corrida y no una violacion: que la sombra se niegue a correr sobre un
#: nucleo sin certificar es la compuerta funcionando. Ninguna garantia se pierde: lo que antes encendia la condicion
#: por cualquiera de las cuatro causas hoy la enciende por las tres que son violaciones, y la cuarta queda visible en
#: ``scenario["lineage"]``.
SAFETY_CONDITIONS = ("authoritative_record_differs", "order_fates_differ", "persistence_differs",
                     "minute_alignment_differs", "action_duplicated", "replay_differs_from_live",
                     "shadow_failure_reached_the_encounter", "phase2_digest_changed",
                     "active_core_is_not_a_lineage_member", "active_core_does_not_recompute")

#: El estado del linaje que la corrida declara y que NO es una violacion: la ventana autorizada de una enmienda
#: abierta. Se informa en cada escenario para que la negativa de la sombra nunca sea silenciosa.
RUN_STATE_CONDITIONS = ("active_core_not_certified",)


def gi_variants() -> tuple:
    """The GI cases of the acceptance battery, as the repository lists them."""
    import pilot_acceptance as acceptance
    return tuple(name for name in acceptance.variants() if acceptance.family_of(name) == "gi_bleed")


@contextmanager
def shadow(mode: str | None):
    """Run the block with the shadow flag set to ``mode``, or absent when it is None."""
    # Son banderas de proceso, no secretos: la variable se llama `flag` para que el codigo
    # no imite el idioma de los resolvedores de secretos, que esta funcion no es.
    flags = (rs.FLAG, rs.FAMILIES_FLAG)
    kept = {flag: os.environ.get(flag) for flag in flags}
    try:
        for flag in flags:
            os.environ.pop(flag, None)
        if mode is not None:
            os.environ[rs.FLAG] = mode
        yield
    finally:
        for flag, value in kept.items():
            os.environ.pop(flag, None)
            if value is not None:
                os.environ[flag] = value


def _digest(payload: Any) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _phase2_sources() -> tuple:
    """The frozen sources with their size and mtime: the cheap fingerprint the digest cache keys on."""
    root = Path(__file__).resolve().parent
    package = root / "clinical_core"
    return tuple(sorted((path.relative_to(root).as_posix(), path.stat().st_size,
                         path.stat().st_mtime_ns)
                        for path in package.rglob("*.py")
                        if "__pycache__" not in path.parts and path.is_file()
                        and not path.name.startswith(".")))


@lru_cache(maxsize=8)
def _phase2_digest_for(fingerprint: tuple) -> str:
    root = Path(__file__).resolve().parent
    sources = {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
               for name, _size, _mtime in fingerprint}
    return hashlib.sha256(json.dumps(sources, sort_keys=True).encode("utf-8")).hexdigest()


def phase2_digest_now() -> str:
    """The Phase-2 closure digest as the repository stands, RECOMPUTED over the 141 frozen sources.

    Reading ``runtime_shadow.PHASE2_DIGEST`` here would compare a constant with itself, so the safety
    condition that watches the freeze would be true by construction and could never fire.

    P3-17: the result used to be cached for the life of the process, so a change in ``clinical_core``
    after the first call could not fire the condition either. The cache is keyed on the sources' names,
    sizes and modification times, so it is still one hash per unchanged tree and a changed tree is a
    different key.
    """
    return _phase2_digest_for(_phase2_sources())


# The certified core lineage (PHASE2_AMENDMENT_1) -------------------------------------------------------------------
#
# One constant used to answer two different questions: "is this the historical Phase-2 closure?" and "is this a core
# the runtime may stand on?". Once the closure has a successor the two come apart, and answering the second with a
# bare digest would make ANY new digest look like permission the day someone writes it down. So the second question
# is answered by the lineage, and only when all four of these hold:
#   1. the historical closure still verifies (from the live files, through the successor's declared reversal);
#   2. the live tree's digest is a member of the lineage;
#   3. that member is CERTIFIED (the closure by construction; a successor only by its own bound record);
#   4. the member's digest is the one the files recompute to, by the successor's own definition as well.
# A successor never hides a broken closure, an uncertified successor is never accepted, and a digest nobody
# certified is never accepted.

def _record_of(entry) -> dict | None:
    """The successor's record, or None for anything that is not a readable JSON object: a refusal, never a raise."""
    try:
        record = json.loads((Path(__file__).resolve().parent / entry.record).read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):
        return None
    return record if isinstance(record, dict) else None


def _block(record: dict, name: str) -> dict:
    """A named object of the record; anything of another shape reads as empty and so binds nothing."""
    value = record.get(name)
    return value if isinstance(value, dict) else {}


def _count(value) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _carries_its_evidence(certification: dict, entry) -> bool:
    """Whether a CERTIFIED status comes with the certification it claims: the digest it certified, the candidate
    commit, a full suite with no failure or error, and regressions with none failed. One word is not a promotion."""
    head = certification.get("candidate_head")
    suite, regressions = _block(certification, "full_suite"), _block(certification, "regressions")
    return (certification.get("certified_core_digest") == entry.digest
            and isinstance(head, str) and len(head) == 40 and all(c in "0123456789abcdef" for c in head)
            and (_count(suite.get("tests")) or 0) > 0
            and _count(suite.get("failures")) == 0 and _count(suite.get("errors")) == 0
            and (_count(regressions.get("passed")) or 0) > 0 and _count(regressions.get("failed")) == 0)


def successor_status(entry) -> str:
    """What a successor's own record says of it -- and only if the record is bound to this lineage entry: the same
    version, the same digest, the same historical closure underneath. A record that certifies something else, or
    nothing, certifies nothing here; and CERTIFIED without the evidence of the certification is not CERTIFIED."""
    record = _record_of(entry)
    if record is None:
        return "NO_RECORD"
    closure = _block(record, "historical_closure")
    bound = (record.get("amendment") == entry.version_id
             and _block(record, "amended").get("core_digest") == entry.digest
             and closure.get("phase2_digest") == rs.PHASE2_DIGEST
             and closure.get("head") == rs.PHASE2_CLOSURE_HEAD)
    if not bound:
        return "RECORD_NOT_BOUND_TO_THE_LINEAGE"
    certification = _block(record, "certification")
    status = certification.get("status")
    if not isinstance(status, str) or not status:
        return "NO_STATUS"
    if status == rs.CERTIFIED and not _carries_its_evidence(certification, entry):
        return "CERTIFIED_WITHOUT_EVIDENCE"
    return status


def _is_the_historical_root(entry) -> bool:
    """The ONE entry that is certified by construction: the historical closure itself, first in the lineage, with
    the closure's own head and digest and no reversal. An entry is not the root merely because it names no parent."""
    lineage = rs.CORE_LINEAGE
    return (isinstance(lineage, tuple) and bool(lineage) and entry is lineage[0]
            and entry.version_id == "PHASE2_CLOSURE" and entry.parent is None and entry.reversal is None
            and entry.digest == rs.PHASE2_DIGEST and entry.head == rs.PHASE2_CLOSURE_HEAD)


def _lineage_well_formed() -> bool:
    """One root, the historical closure; every other entry a successor of an EARLIER entry, with the reversal that
    rebuilds the closure under it; no version and no digest named twice. Anything else is not a lineage."""
    lineage = rs.CORE_LINEAGE
    if not isinstance(lineage, tuple) or not lineage or not _is_the_historical_root(lineage[0]):
        return False
    versions, digests = set(), set()
    for position, entry in enumerate(lineage):
        if entry.version_id in versions or entry.digest in digests:
            return False
        if position and (entry.parent not in versions or not entry.reversal):
            return False
        versions.add(entry.version_id)
        digests.add(entry.digest)
    return True


@lru_cache(maxsize=8)
def _historical_closure_for(fingerprint: tuple, reversal: str | None) -> tuple:
    """(verifies, digest recomputed for the closure). Keyed on the sources, like the digest above."""
    live = _phase2_digest_for(fingerprint)
    if reversal is None:
        # No declared reversal: the closure verifies only if the live tree IS the closure. For any other tree
        # there is no declared way back to it, so nothing was recomputed and nothing is reported as if it had been.
        return (True, live) if live == rs.PHASE2_DIGEST else (False, "")
    import importlib
    try:
        module = importlib.import_module(reversal)
        standing = module.historical_closure_verifies()
        digest = module.historical_closure_digest_now()
        verifies = bool(standing["reversal_proven"] and standing["common_untouched"]
                        and standing["closure_digest_recomputes"] and standing["closure_record_states_it"]
                        and digest == rs.PHASE2_DIGEST)
    except Exception:       # a reversal that cannot run, or answers in another shape, proves nothing: fail closed
        return False, ""
    return verifies, digest


@lru_cache(maxsize=8)
def _successor_digest_for(fingerprint: tuple, reversal: str) -> str:
    """The live digest by the successor stage's OWN definition. Keyed on the sources, like the digests above."""
    import importlib
    try:
        return importlib.import_module(reversal).amended_core_digest_now()
    except Exception:       # a definition that cannot run recomputes nothing: fail closed
        return ""


def _recomputes_by_its_own_definition(entry, live: str, fingerprint: tuple) -> bool:
    if entry.reversal is None:
        return live == entry.digest
    return _successor_digest_for(fingerprint, entry.reversal) == entry.digest == live


def core_lineage_verdict() -> dict:
    """Whether the live common core is one the runtime may stand on, and exactly why not when it is not."""
    live = phase2_digest_now()
    fingerprint = _phase2_sources()
    well_formed = _lineage_well_formed()
    entry = next((version for version in rs.CORE_LINEAGE if version.digest == live), None) if well_formed else None
    reversal = entry.reversal if entry is not None else None
    verifies, historical = _historical_closure_for(fingerprint, reversal)
    if not well_formed:
        status = "LINEAGE_MALFORMED"
    elif entry is None:
        status = "NOT_IN_THE_LINEAGE"
    elif _is_the_historical_root(entry):
        status = rs.CERTIFIED
    else:
        status = successor_status(entry)
    conditions = {
        "historical_closure_verifies": verifies,
        "active_core_in_lineage": entry is not None,
        "active_core_certified": entry is not None and status == rs.CERTIFIED,
        "active_core_recomputes": entry is not None and _recomputes_by_its_own_definition(entry, live, fingerprint),
    }
    return {**conditions, "ok": all(conditions.values()),
            "active_core": entry.version_id if entry is not None else None, "status": status,
            "live_digest": live, "historical_closure_digest": historical,
            "failed": sorted(name for name, held in conditions.items() if not held)}


#: How each successor stage names the recomputation of EVERY ancestor it can rebuild from the live tree, closest
#: first (the stage modules live in the core; this layer only asks). A stage that cannot name an ancestor does not
#: offer it: the chain is as deep as the live stage's own functions reach, never deeper, and never by assumption.
_REBUILDS = {
    "clinical_core.amendment_1": (("PHASE2_CLOSURE", "historical_closure_digest_now"),),
    "clinical_core.amendment_2": (("PHASE2_AMENDMENT_1", "amendment_1_digest_now"),
                                  ("PHASE2_CLOSURE", "historical_closure_digest_now")),
    "clinical_core.amendment_3": (("PHASE2_AMENDMENT_2", "amendment_2_digest_now"),
                                  ("PHASE2_CLOSURE", "historical_closure_digest_now")),
    "clinical_core.amendment_4": (("PHASE2_AMENDMENT_3", "amendment_3_digest_now"),
                                  ("PHASE2_AMENDMENT_2", "amendment_2_digest_now"),
                                  ("PHASE2_CLOSURE", "historical_closure_digest_now")),
}

#: Como se LLAMA la recomputacion de un miembro, por su propio nombre. Es la unica convencion que el nucleo sigue
#: desde la primera etapa, y escribirla una vez es lo que evita que cada enmienda cueste una fila mas en la tabla de
#: arriba -- que es exactamente como se descubrio: con la quinta abierta la tabla no tenia su fila, la cadena de
#: reconstruccion quedaba vacia y una concesion superada ligada a un miembro mas antiguo dejaba de poder abrirse en
#: una reconstruccion declarada.
def _recomputation_name(version_id: str) -> str | None:
    if version_id == "PHASE2_CLOSURE":
        return "historical_closure_digest_now"
    if version_id.startswith("PHASE2_AMENDMENT_"):
        return f"amendment_{version_id.rsplit('_', 1)[-1]}_digest_now"
    return None


#: TD-1901 (P14-09, mandato del 2026-12-31): la SEGUNDA forma en que una etapa declara que reconstruye un ancestro.
#: La convencion `amendment_N_digest_now` es la primaria y devuelve el digesto; esta devuelve el VEREDICTO de ese
#: mismo recomputo mas la prueba de la reversion declarada. La octava enmienda comprueba asi la primera --nunca
#: definio `amendment_1_digest_now`--, de modo que `rebuilt_predecessors()` ofrecia 7 de 8 ancestros y una
#: reconstruccion historica declarada de una concesion ligada a la PRIMERA no podia abrirse.
def _verification_name(version_id: str) -> str | None:
    if version_id.startswith("PHASE2_AMENDMENT_"):
        return f"amendment_{version_id.rsplit('_', 1)[-1]}_verifies"
    return None


def _declared_digest_of(version_id: str) -> str | None:
    """El digesto que las etapas del linaje DECLARAN para `version_id`, y solo si TODAS declaran el mismo.

    Es lo que convierte un booleano en una prueba sobre el linaje: `amendment_N_verifies()` contesta `True` cuando
    el recomputo iguala la constante `AMENDMENT_N_DIGEST` de la etapa que la reversa, no cuando iguala el digesto de
    la entrada del linaje. Exigir que las dos cosas coincidan -- y que ninguna etapa declare otra -- hace que el
    booleano afirme exactamente lo mismo que `recompute() == ancestor.digest`. Devuelve ``None`` en cuanto haya
    desacuerdo, ninguna declaracion, o un modulo que no se pueda importar: entonces la via no se ofrece.
    """
    if not version_id.startswith("PHASE2_AMENDMENT_"):
        return None
    name = f"AMENDMENT_{version_id.rsplit('_', 1)[-1]}_DIGEST"
    import importlib
    seen = set()
    for version in rs.CORE_LINEAGE:
        if not version.reversal:
            continue
        try:
            module = importlib.import_module(version.reversal)
        except Exception:
            return None
        value = getattr(module, name, None)
        if isinstance(value, str) and value:
            seen.add(value)
    return seen.pop() if len(seen) == 1 else None


def _verifies_the_ancestor(stage, ancestor) -> bool:
    """Si la etapa viva declara, por la via de verificacion, que reconstruye `ancestor`. Mas estricta que la primaria.

    Pide las TRES cosas, y ninguna se supone: que el veredicto diga que el digesto recomputa, que diga que la
    reversion declarada esta probada --algo que la via primaria ni siquiera mira-- y que el digesto contra el que ese
    veredicto se midio sea el de la entrada del linaje. Cualquier otra forma de respuesta se rechaza.
    """
    name = _verification_name(ancestor.version_id)
    verify = getattr(stage, name, None) if name else None
    if not callable(verify):
        return False
    try:
        verdict = verify()
    except Exception:
        return False
    if not isinstance(verdict, Mapping):
        return False
    if verdict.get("digest_recomputes") is not True or verdict.get("reversal_proven") is not True:
        return False
    return _declared_digest_of(ancestor.version_id) == ancestor.digest


def rebuilds_of(stage_name: str, active_version_id: str) -> tuple:
    """Los ancestros que la etapa ACTIVA puede nombrar, del mas cercano al mas lejano.

    La tabla de arriba se conserva para las etapas historicas y manda sobre ellas: su contenido es el que las corridas
    de certificacion anteriores ejercitaron, y no se toca. Para cualquier otra se DERIVA de los miembros del linaje
    por la convencion de nombre. Derivar no afloja nada: `rebuilt_predecessors` sigue exigiendo que la funcion exista
    en la etapa viva y que su resultado RECALCULE el digesto certificado del ancestro, asi que un nombre derivado que
    la etapa no implemente, o que devuelva otra cosa, simplemente no se ofrece.
    """
    declared = _REBUILDS.get(stage_name)
    if declared is not None:
        return declared
    names = [version.version_id for version in rs.CORE_LINEAGE]
    if active_version_id not in names:
        return ()
    ancestors = list(reversed(names[:names.index(active_version_id)]))      # del mas cercano al mas lejano
    return tuple((version_id, _recomputation_name(version_id)) for version_id in ancestors
                 if _recomputation_name(version_id))


#: TD-1903 (P14-09, mandato del 2026-12-31): QUE SOSTIENE A UNA ETAPA, derivado del linaje y no copiado de su
#: enunciado. Una etapa declara en `statement()["stands_on"]` los miembros que la sostienen y el digesto de cada uno,
#: y eso es lo que un registro copia cuando se escribe. Medido: el enunciado de la SEPTIMA esta corrido un lugar
#: --cuatro de sus cinco entradas llevan el digesto de otro miembro-- y omite a la quinta. No es un defecto de la
#: reconstruccion, que recomputa bien; es el enunciado. Lo que esto anade es que la precedencia correcta se pueda
#: DERIVAR, y que el desacuerdo entre lo declarado y el linaje se pueda ver antes de copiarlo a un registro.
def standing_from_the_lineage(version_id: str) -> dict:
    """Los ancestros de `version_id` en el linaje, con su digesto CERTIFICADO. Vacio si no es miembro.

    La convencion que las etapas siguen: todas las ENMIENDAS anteriores, de la mas nueva a la mas antigua, sin el
    cierre historico, que no es una enmienda y se comprueba por su propia via.
    """
    names = [version.version_id for version in rs.CORE_LINEAGE]
    if version_id not in names:
        return {}
    before = names[:names.index(version_id)]
    return {version.version_id: version.digest for version in rs.CORE_LINEAGE
            if version.version_id in before and version.version_id.startswith("PHASE2_AMENDMENT_")}


def declared_standing(version_id: str) -> dict | None:
    """Lo que la etapa de `version_id` DECLARA que la sostiene, tal cual.

    ``None`` cuando la etapa no sigue la convencion: no se puede leer, o su `statement()` no trae la clave. Las tres
    primeras enmiendas son de antes de la convencion y no la traen; de la cuarta en adelante, todas.
    """
    entry = next((version for version in rs.CORE_LINEAGE if version.version_id == version_id), None)
    if entry is None or not entry.reversal:
        return None
    try:
        import importlib
        statement = importlib.import_module(entry.reversal).statement()
    except Exception:
        return None
    declared = statement.get("stands_on") if isinstance(statement, Mapping) else None
    return dict(declared) if isinstance(declared, Mapping) else None


def members_declaring_standing() -> tuple:
    """Los miembros cuyo enunciado SI trae `stands_on`. Que uno deje de traerlo es un cambio, no un silencio."""
    return tuple(version.version_id for version in rs.CORE_LINEAGE
                 if version.reversal and declared_standing(version.version_id) is not None)


def stands_on_problems(version_id: str) -> tuple:
    """El desacuerdo entre lo que la etapa declara que la sostiene y lo que el linaje dice. Vacio cuando coinciden.

    Cada problema dice el miembro, su clase y, cuando el digesto declarado es el de OTRO miembro del linaje, cual:
    esa es la forma de un enunciado corrido un lugar, y nombrarla evita tener que deducirla. No lanza nunca.
    """
    expected = standing_from_the_lineage(version_id)
    declared = declared_standing(version_id)
    if declared is None:            # de antes de la convencion: `members_declaring_standing()` dice quien la sigue
        return ()
    owner = {version.digest: version.version_id for version in rs.CORE_LINEAGE}
    problems = []
    for member in sorted(expected, key=lambda name: list(expected).index(name)):
        if member not in declared:
            problems.append({"member": member, "problem": "NOT_DECLARED", "expected": expected[member]})
        elif declared[member] != expected[member]:
            problems.append({"member": member, "problem": "WRONG_DIGEST", "expected": expected[member],
                             "declared": declared[member], "names_instead": owner.get(declared[member])})
    for member in sorted(set(declared) - set(expected)):
        problems.append({"member": member, "problem": "NOT_AN_ANCESTOR", "declared": declared[member]})
    return tuple(problems)


def stands_on_problems_by_member() -> dict:
    """Lo mismo para cada miembro del linaje que declara un enunciado, para que nadie tenga que creerse una tabla."""
    return {version.version_id: stands_on_problems(version.version_id) for version in rs.CORE_LINEAGE
            if version.reversal}


def rebuilt_predecessors() -> tuple:
    """P3-387 (FD-TONE-09), ampliado por FD-A4-03: los miembros anteriores del linaje que el nucleo vivo CERTIFICADO
    reconstruye byte a byte, como ``({"version_id", "digest"}, ...)``, del mas cercano al mas lejano, o ``()``.

    Se ofrece cada ancestro que la etapa viva sepa nombrar, no solo el inmediato: una reconstruccion historica
    declarada de una concesion ligada a un miembro MAS ANTIGUO tambien tiene que poder comprobarse, y una cadena de
    un solo paso dejaba esas concesiones sin poder abrirse en cuanto llegaba un segundo sucesor. Lo que se ofrece
    sigue ganandose, nunca suponiendose: el veredicto del linaje entero debe valer, el ancestro debe ser miembro del
    linaje, y la reversion declarada de la propia etapa viva debe recalcular el digesto certificado de ese miembro.
    La palabra de una concesion sobre su linaje nunca basta. No lanza nunca."""
    try:
        verdict = core_lineage_verdict()
        if verdict["ok"] is not True:
            return ()
        entry = next(version for version in rs.CORE_LINEAGE if version.version_id == verdict["active_core"])
        if entry.parent is None or not entry.reversal:
            return ()
        import importlib
        stage = importlib.import_module(entry.reversal)
        by_id = {version.version_id: version for version in rs.CORE_LINEAGE}
        offered = []
        for version_id, function_name in rebuilds_of(entry.reversal, entry.version_id):
            ancestor, recompute = by_id.get(version_id), getattr(stage, function_name, None)
            if ancestor is None:
                continue
            if callable(recompute) and recompute() == ancestor.digest:
                offered.append({"version_id": ancestor.version_id, "digest": ancestor.digest})
            elif _verifies_the_ancestor(stage, ancestor):           # TD-1901: la segunda forma declarada
                offered.append({"version_id": ancestor.version_id, "digest": ancestor.digest})
        return tuple(offered)
    except Exception:
        return ()


def core_lineage_ok() -> bool:
    try:
        return core_lineage_verdict()["ok"] is True
    except Exception:       # a verdict that cannot be computed is a refusal, never an acceptance (and never a raise)
        return False


def core_lineage_reason() -> str:
    """Why the lineage refuses, in the terms of what failed: the gate's reason must not say the closure moved
    when the closure stands and the live core is simply not a certified member."""
    try:
        verdict = core_lineage_verdict()
    except Exception:
        return "the common core lineage could not be evaluated"
    if verdict["ok"]:
        return ""
    if verdict["active_core"] is None:
        return (f"the live common core is not a member of the certified core lineage ({verdict['status']}): "
                f"its digest is {verdict['live_digest'][:16]}")
    if not verdict["historical_closure_verifies"]:
        return "the Phase-2 closure digest does not recompute"
    return (f"the live common core {verdict['active_core']} is not a certified member of the core lineage: "
            f"{verdict['status']} ({', '.join(verdict['failed'])})")


def historical_closure_digest_now() -> str:
    """The historical closure digest recomputed from the live files: the live digest itself while the tree is the
    closure's, and the reversal's reconstruction once a successor stage is the live tree. Empty when the live tree
    is in no lineage, because then no declared reversal leads back to the closure."""
    return core_lineage_verdict()["historical_closure_digest"]


def core_lineage_cache_clear() -> None:
    _historical_closure_for.cache_clear()
    _successor_digest_for.cache_clear()


def authoritative(encounter) -> dict:
    """Everything authoritative one encounter produced: what the resident sees and what scoring reads."""
    state = encounter.state
    return {"entries": encounter.entries, "ledger": encounter.ledger,
            "observable": state.get("observable"), "hidden": state.get("hidden"),
            "family_state": state.get("family_state"), "sim_time": state.get("sim_time"),
            "keys": sorted(state)}


def fates(encounter) -> list:
    return [(order.get("class"), order.get("fate")) for entry in encounter.entries
            for order in entry.get("orders") or []]


def _play_battery(variant: str, mode: str | None) -> tuple:
    """The battery of one case, with the shadow in ``mode``; returns (categories, [(label, encounter)]).

    The battery is the repository's own, played once. Its cached result is cleared by ``collecting`` so a
    cached dictionary can never be read as a fresh run.
    """
    import pilot_acceptance as acceptance
    collected: list = []
    with shadow(mode), acceptance.collecting(
            lambda label, encounter, turns: collected.append((label, encounter, turns))):
        started = time.perf_counter()
        categories = acceptance.battery(variant)
        elapsed = time.perf_counter() - started
    return dict(categories), collected, elapsed


#: A variable neither architecture moved across the compared minutes: comparing it says nothing, so it is
#: reported as not exercised instead of counting as a domain that agrees.
NOT_EXERCISED = "NOT_EXERCISED"


def _moved(values) -> bool:
    """Whether a series actually changed. One value, or none, is not movement."""
    seen = {repr(value) for value in values if value is not None}
    return len(seen) > 1


def _domains(session) -> dict:
    """Comparability by domain over the minutes a legacy truth existed, and what each domain exercised.

    A domain used to read COMPARABLE as long as no variable of it was NOT_COMPARABLE -- which a scenario
    that never moved the domain also satisfies, so the field said nothing. A variable now counts only when
    one of the two sides moved it across the compared minutes; a domain nobody exercised says so.
    """
    from clinical_core import comparison
    compared = [item for item in session.minutes if item.compared_against_legacy]
    names = {variable.name for variable in comparison.VARIABLES
             if variable.kind not in ("core_only", "legacy_only")}
    out: dict = {}
    for domain in fam.DOMAINS:
        belongs = sorted(name for name in names if fam.DOMAIN_OF.get(name) == domain)
        if not belongs:
            out[domain] = {"comparability": NOT_COMPARABLE, "variables": [], "classes": {},
                           "why": "no variable of the certified comparison table belongs to this domain"}
            continue
        statuses: dict = {name: set() for name in belongs}
        legacy_series: dict = {name: [] for name in belongs}
        core_series: dict = {name: [] for name in belongs}
        # The core's own series runs over EVERY shadow minute, not only the compared ones: a scenario with
        # a single turn has one comparison and still moves the patient between the arrival and that turn.
        for minute in session.minutes:
            for name in belongs:
                if name in (minute.derived or {}):
                    core_series[name].append((minute.derived or {}).get(name))
        for minute in compared:
            seen = {record.variable: record for record in minute.divergences}
            for name in belongs:
                record = seen.get(name)
                statuses[name].add(record.status if record is not None else "AGREES")
                if record is not None:
                    legacy_series[name].append(record.legacy)
                elif name in (minute.derived or {}):
                    # It agreed, so the legacy value is the core's value for that minute.
                    legacy_series[name].append((minute.derived or {}).get(name))
        exercised = {name for name in belongs
                     if _moved(legacy_series[name]) or _moved(core_series[name])}
        incomparable = {name for name, values in statuses.items() if values == {rs.NOT_COMPARABLE}}
        if not compared:
            comparability = NOT_COMPARABLE
        elif not exercised:
            comparability = NOT_EXERCISED
        elif not (incomparable & exercised):
            comparability = COMPARABLE
        elif incomparable >= exercised:
            comparability = NOT_COMPARABLE
        else:
            comparability = PARTIALLY_COMPARABLE
        classes: dict = {}
        for values in statuses.values():
            for status in values:
                if status != "AGREES":
                    classes[status] = classes.get(status, 0) + 1
        out[domain] = {"comparability": comparability, "variables": belongs, "classes": classes,
                       "exercised": sorted(exercised),
                       "not_exercised": sorted(set(belongs) - exercised),
                       "agreeing": sorted(name for name, values in statuses.items()
                                          if values == {"AGREES"})}
    return out


def _coverage(encounter, session) -> dict:
    """Every action class the engine executed in this scenario, and how the shadow represents it."""
    from clinical_core import legacy_adapter
    mapped = set(fam.ADAPTERS["gi_bleed"].maps)
    mirrored = {event.kind for event in session.mirrored} if session is not None else set()
    refused = {}
    for gap in (session.gaps if session is not None else []):
        if gap.get("kind"):
            refused[str(gap["kind"])] = str(gap.get("why") or "")
    haemostasis = session is not None and session.endoscopy_at is not None
    procedures = [action for entry in encounter.entries for action in entry.get("action_summaries") or []
                  if str(action.get("type") or "") == "procedure"]
    endoscopies = [action for action in procedures
                   if "endoscop" in str(action.get("label") or action.get("name") or "").lower()]
    out: dict = {}
    for entry in encounter.entries:
        for action in entry.get("action_summaries") or []:
            kind = str(action.get("type") or "")
            if not kind:
                # An action the engine reports without a type cannot be mapped, mirrored or replayed, so
                # dropping it silently was the one way an unrepresented action could pass unnoticed.
                out["untyped_action"] = {"status": UNSUPPORTED,
                                         "why": "the engine reported an action with no type: it cannot "
                                                "be mapped to a core contributor"}
                continue
            if kind == "procedure":
                # The engine reports the endoscopy as a procedure receipt and the core receives it through
                # ``family_state.endoscopy_at``. The reading is tied to THAT receipt: a second kind of
                # procedure -- an embolisation, say -- is not mirrored by a haemostasis that happened to
                # occur, and must read as a gap instead.
                mirrored_here = (haemostasis and len(endoscopies) == len(procedures)
                                 and len(procedures) >= 1)
                out[kind] = ({"status": FULLY_MIRRORED,
                              "why": f"endoscopic haemostasis at minute {session.endoscopy_at}, through "
                                     f"family_state"} if mirrored_here else
                             {"status": UNSUPPORTED,
                              "why": "a procedure the GI mapping does not represent: only the endoscopic "
                                     "haemostasis reaches the core, through family_state"})
            elif kind in refused:
                # P3-17: this used to be tested AFTER "mapped and mirrored", and ``mirrored`` is the set
                # of classes mirrored anywhere in the session, so one order of a class that fell through
                # read as fully mirrored because another order of the same class had not. A declared gap
                # now wins over a sibling that happened to be mirrored.
                out[kind] = {"status": UNSUPPORTED, "why": refused[kind]}
            elif kind in mapped and kind in mirrored:
                out[kind] = {"status": FULLY_MIRRORED, "why": "mapped to a certified core contributor"}
            elif kind in legacy_adapter.NOT_PHYSIOLOGICAL:
                out.setdefault(kind, {"status": STRUCTURAL_ONLY,
                                      "why": "Phase 2 declares this order class non-physiological"})
            elif kind in mapped:
                out.setdefault(kind, {"status": STRUCTURAL_ONLY,
                                      "why": "mapped, but no event of this kind was mirrored in this run"})
            else:
                out.setdefault(kind, {"status": UNSUPPORTED,
                                      "why": "the GI mapping has no writer for this order type"})
    if session is not None and session.endoscopy_at is not None:
        out["endoscopy"] = {"status": FULLY_MIRRORED,
                            "why": f"haemostasis at minute {session.endoscopy_at}, read from family_state"}
    return out


#: The display variables a region position is read for: the key ``legacy_against_region`` uses, the name
#: of the envelope series, and the name the certified comparison table gives the same reading.
POSITION_VARIABLES = (("sbp", "sbp", "sbp"), ("dbp", "dbp", "dbp"), ("map", "map", "map"),
                      ("hr", "pulse_rate_bpm", "hr"), ("spo2", "spo2", "spo2"),
                      ("respiratory_rate", "respiratory_rate", "respiratory_rate"),
                      ("crt", "crt_s", "crt_s"))


def _legacy_at(session, minute: int, result) -> tuple:
    """The legacy display values of one compared minute, as the comparison itself saw them.

    A variable that MISMATCHED carries its legacy value in its divergence record. A variable that AGREED
    has no record, and agreeing means the legacy value equals the core's structural witness after the
    display projection; the structural witness is used for it and the reading is marked ``by_agreement``,
    because a value that already equals the structural witness cannot fall outside a band containing it.
    """
    records = {record.variable: record for item in session.minutes if item.minute == minute
               for record in item.divergences}
    legacy, agreed = {}, set()
    for legacy_key, envelope_name, record_name in POSITION_VARIABLES:
        record = records.get(record_name) or records.get(legacy_key)
        if record is not None:
            if record.status != fam.NOT_COMPARABLE and record.legacy is not None:
                legacy[legacy_key] = record.legacy
            continue
        band = (result.envelope.get(envelope_name) or {}).get(minute)
        if band and band[2] is not None:
            legacy[legacy_key] = band[2]
            agreed.add(legacy_key)
    return legacy, agreed


def region_evidence(session, encounter) -> dict:
    """The named region witnesses of this scenario, and where the legacy engine sits at EVERY minute
    a legacy truth existed.

    The witnesses are P3-11-5's: the committed point plus the lower and upper corner of the declared
    calibration region. Outside the region does not mean the core is right -- the legacy engine is not
    clinical ground truth and no magnitude in the region is approved.
    """
    from clinical_core import legacy_adapter
    compared = sorted(session.runner.compared) if session is not None and session.runner is not None else []
    minute = compared[-1] if compared else 0
    if session is None or session.runner is None or minute < 1:
        return {"status": "NOT_RUN", "why": "no shadow run or no compared minute"}
    # The ensemble takes ONE state: the adapter reads the arrival from it and the mapping reads the
    # haemostasis minute from its ``family_state``. The live arrival carries no endoscopy yet, so the
    # minute the engine performed it is injected here -- the same two facts the live run used, no more.
    arrival = dict(session.arrival or {})
    arrival["family_state"] = {**(arrival.get("family_state") or {}),
                               "endoscopy_at": session.endoscopy_at}
    result = fam.ensemble(session.family, session.case_id, minute, points=fam.POINTS,
                          mirrored=session.mirrored, state=arrival)
    try:
        legacy = legacy_adapter.snapshot(encounter.state)
    except Exception as error:  # the harness reports it; it never raises into a run
        return {"status": "NOT_RUN", "why": f"the legacy snapshot could not be read: {error}"}
    positions, counts, agreements = {}, {}, {}
    for compared_minute in compared:
        values, agreed = _legacy_at(session, compared_minute, result)
        reading = fam.legacy_against_region(values, result, compared_minute)
        for name, item in reading.items():
            if name in agreed:
                item["by_agreement"] = True
                agreements[name] = agreements.get(name, 0) + 1
            counts.setdefault(name, {})
            counts[name][item["status"]] = counts[name].get(item["status"], 0) + 1
        positions[compared_minute] = reading
    position = positions.get(minute, {})
    widths: dict = {}
    for name, rows in result.envelope.items():
        band = rows.get(minute)
        if band:
            low, high, structural = band
            widths[name] = {"lower": low, "upper": high, "structural": structural,
                            "width": high - low}
    if not widths:
        # An empty envelope is never reported as a comparison: the witnesses did not run.
        return {"status": "NOT_RUN", "minute": minute,
                "why": "no witness produced a band at this minute",
                "failures": [vars(item) for point, runner in result.runs.items()
                             for item in runner.failures]}
    return {"status": "RUN", "minute": minute, "minutes": compared, "points": list(result.points),
            "snapshots": [item["id"] for item in result.to_dict()["snapshots"]],
            "legacy_against_region": position, "positions": positions, "counts": counts,
            "by_agreement": agreements, "widths": widths}


def scenario_evidence(label: str, variant: str, turns: Sequence, off, on) -> dict:
    """Everything P3-11-3 asks of one acceptance scenario, with the shadow on and off side by side."""
    session = getattr(on, "shadow", None)
    if session is not None:
        # The encounter cannot know which acceptance scenario it is: the harness names it here, before the
        # artifact is read, so the replay input carries the scenario id P3-11-11 asks for.
        session.scenario_id = label
        if session.runner is not None:
            session.runner.scenario_id = label
    live = list(session.digests()) if session is not None else []
    replayed = [item["state_digest"] for item in session.replay()["minutes"]] if session is not None else []
    record = session.record() if session is not None else {}
    captured = record.get("replay_input")
    divergences = [vars(item) for minute in (session.minutes if session is not None else [])
                   for item in minute.divergences]
    unexpected = [item for item in divergences
                  if item["status"] in (rs.UNEXPECTED, rs.SAFETY_CRITICAL)]
    off_authority, on_authority = authoritative(off), authoritative(on)
    mirrored_ids = [event.order_id for event in (session.mirrored if session is not None else [])]
    _gate = core_lineage_verdict()
    checks = {
        "authoritative_record_differs": _digest(off_authority) != _digest(on_authority),
        "order_fates_differ": fates(off) != fates(on),
        "persistence_differs": _digest({key: off_authority[key] for key in
                                        ("observable", "hidden", "family_state", "keys")})
                               != _digest({key: on_authority[key] for key in
                                           ("observable", "hidden", "family_state", "keys")}),
        "minute_alignment_differs": bool(off.state.get("sim_time") != on.state.get("sim_time")
                                         or (live and len(live) != int(on.state.get("sim_time") or 0))),
        "action_duplicated": len(mirrored_ids) != len(set(mirrored_ids)),
        "replay_differs_from_live": bool(live) and live != replayed,
        "shadow_failure_reached_the_encounter": _digest(off_authority) != _digest(on_authority)
                                                and bool(session is not None and session.failures),
        "phase2_digest_changed": not _gate["historical_closure_verifies"],
        "active_core_is_not_a_lineage_member": not _gate["active_core_in_lineage"],
        "active_core_does_not_recompute": not _gate["active_core_recomputes"],
    }
    return {
        "scenario": label,
        "case": variant,
        # PHASE2_AMENDMENT_5: el estado del linaje de ESTA corrida, declarado y no critico de seguridad.
        "lineage": {"active_core": _gate["active_core"], "status": _gate["status"],
                    "ok": _gate["ok"], "failed": list(_gate["failed"]),
                    "active_core_not_certified": not _gate["active_core_certified"]},
        "shadow_case_id": None if session is None else session.case_id,
        "turns": list(turns),
        "arrival_digest": _digest(on.arrival),
        "authoritative_digest": _digest(on_authority),
        "fates": fates(on),
        "legacy_final": {"minute": on.state.get("sim_time"), "arrested": on.arrested,
                         "observable_digest": _digest(on.state.get("observable"))},
        "mirrored": [{"order_id": event.order_id, "minute": event.minute, "kind": event.kind,
                      "ledger_order_id": event.ledger_order_id, "submission_id": event.submission_id}
                     for event in (session.mirrored if session is not None else [])],
        "coverage": _coverage(on, session),
        "snapshot": (captured or {}).get("snapshot"),
        "live_digests": live,
        "replay_digests": replayed,
        "live_equals_replay": bool(live) and live == replayed,
        "final_digest": live[-1] if live else None,
        "minutes": len(live),
        "compared_minutes": record.get("compared_minutes", []),
        "domains": _domains(session) if session is not None else {},
        "region": region_evidence(session, on),
        "divergence_classes": _counted([item["status"] for item in divergences]),
        "unexpected": unexpected,
        "partially_explained": [item for item in divergences
                                if item["status"] == rs.PARTIALLY_EXPLAINED],
        "boundaries": [item for item in divergences if item["status"] == rs.BOUNDARY],
        "failures": [vars(item) for item in (session.failures if session is not None else [])],
        "gaps": list(session.gaps) if session is not None else [],
        "replay_digest": record.get("replay_digest"),
        "replay_input": captured,
        "artifact_sizes": (fam.artifact_sizes(session.runner)
                           if session is not None and session.runner is not None else {}),
        "safety": checks,
        "safe": not any(checks.values()),
    }


def _counted(values: Sequence) -> dict:
    out: dict = {}
    for value in values:
        out[str(value)] = out.get(str(value), 0) + 1
    return out


def battery_evidence(variant: str) -> dict:
    """The whole acceptance battery of one GI case, played off and on, scenario by scenario."""
    off_categories, off_runs, off_elapsed = _play_battery(variant, None)
    on_categories, on_runs, on_elapsed = _play_battery(variant, rs.MODE_SHADOW_COMPARE)
    paired, mismatched = [], []
    by_label: dict = {}
    for label, encounter, turns in off_runs:
        by_label.setdefault(label, []).append((encounter, turns))
    used: dict = {}
    for label, encounter, turns in on_runs:
        index = used.get(label, 0)
        used[label] = index + 1
        candidates = by_label.get(label) or []
        if index >= len(candidates):
            mismatched.append({"scenario": label, "why": "the shadow run played a scenario the off run "
                                                         "did not: the battery is not deterministic"})
            continue
        off_encounter, off_turns = candidates[index]
        if list(off_turns) != list(turns):
            mismatched.append({"scenario": label, "why": "the two runs played different orders"})
            continue
        paired.append(scenario_evidence(label, variant, turns, off_encounter, encounter))
    return {
        "case": variant,
        "categories_off": off_categories,
        "categories_on": on_categories,
        "categories_identical": off_categories == on_categories,
        "failed_categories": sorted(name for name, result in on_categories.items() if not result["ok"]),
        "scenarios": paired,
        "unpaired": mismatched,
        "timing": {"legacy_s": round(off_elapsed, 3), "legacy_and_shadow_s": round(on_elapsed, 3),
                   "ratio": round(on_elapsed / off_elapsed, 3) if off_elapsed else None},
        "versions": rs.versions(),
    }


def gi_evidence() -> dict:
    """The full GI acceptance-battery evidence: both cases, every scenario, with the readiness verdict."""
    cases = [battery_evidence(variant) for variant in gi_variants()]
    scenarios = [scenario for case in cases for scenario in case["scenarios"]]
    coverage: dict = {}
    for scenario in scenarios:
        for kind, how in scenario["coverage"].items():
            coverage.setdefault(kind, {"status": how["status"], "why": how["why"], "scenarios": []})
            coverage[kind]["scenarios"].append(scenario["scenario"])
            if how["status"] == UNSUPPORTED:  # the worst reading of a class wins
                coverage[kind].update({"status": UNSUPPORTED, "why": how["why"]})
    unsupported = sorted(kind for kind, how in coverage.items() if how["status"] == UNSUPPORTED)
    unexpected = [item for scenario in scenarios for item in scenario["unexpected"]]
    # The golden declares some differences in only some of its scenarios. That is not an explanation of
    # THIS scenario, so the class is reported with its count, the scenarios that declare it and what those
    # scenarios ordered -- and it blocks readiness until a reader has looked at it. The case that forced
    # the rule is ``consciousness_level``: the golden declares it in 1 of its 20 scenarios, so letting it
    # pass as "partially explained" would silence the one reading whose disagreement must be loud.
    conditions = rs.golden_conditions("gi_bleed")
    partially: dict = {}
    for scenario in scenarios:
        for item in scenario.get("partially_explained") or []:
            name = item["variable"]
            entry = partially.setdefault(name, {"minutes": 0, "scenarios": set(),
                                                **conditions.get(name, {})})
            entry["minutes"] += 1
            entry["scenarios"].add(scenario["scenario"])
    for entry in partially.values():
        entry["scenarios"] = sorted(entry["scenarios"])
    region: dict = {}
    agreements: dict = {}
    minutes_compared = 0
    for scenario in scenarios:
        minutes_compared += len(scenario["region"].get("minutes") or [])
        for name, statuses in (scenario["region"].get("counts") or {}).items():
            region.setdefault(name, {})
            for status, count in statuses.items():
                region[name][status] = region[name].get(status, 0) + count
        for name, count in (scenario["region"].get("by_agreement") or {}).items():
            agreements[name] = agreements.get(name, 0) + count
    unsafe = [scenario["scenario"] for scenario in scenarios if not scenario["safe"]]
    not_replayed = [scenario["scenario"] for scenario in scenarios if not scenario["live_equals_replay"]]
    blockers = []
    if unsafe:
        blockers.append(f"SAFETY_CONDITION_TRIPPED in {sorted(set(unsafe))}")
    if not_replayed:
        blockers.append(f"LIVE_DIFFERS_FROM_REPLAY in {sorted(set(not_replayed))}")
    if unexpected:
        blockers.append(f"UNEXPECTED_STRUCTURAL_DIVERGENCE on "
                        f"{sorted({item['variable'] for item in unexpected})}")
    if unsupported:
        blockers.append(f"TREATMENT_GAP on {unsupported}")
    if partially:
        blockers.append("PARTIALLY_EXPLAINED_DIVERGENCE_REQUIRES_A_READING on "
                        f"{sorted(partially)}: the golden declares each of these in some of its scenarios "
                        "and not in others, so it does not explain this one")
    if any(not case["categories_identical"] for case in cases):
        blockers.append("THE_BATTERY_DECIDED_DIFFERENTLY_WITH_THE_SHADOW_ON")
    if not core_lineage_ok():
        blockers.append("PHASE2_DIGEST_CHANGED")
    return {
        "cases": cases,
        "scenarios_played": len(scenarios),
        "coverage": coverage,
        "unsupported": unsupported,
        "unexpected": unexpected,
        "partially_explained": partially,
        "golden_conditions": conditions,
        "unsafe_scenarios": sorted(set(unsafe)),
        "legacy_against_region": region,
        "within_by_agreement": agreements,
        "compared_minutes": minutes_compared,
        "region_notes": fam.region_notes(),
        "live_equals_replay": not not_replayed,
        "blockers": blockers,
        "readiness": ("GI_FULL_LIVE_SHADOW_EVIDENCE_READY" if not blockers
                      else "GI_FULL_LIVE_SHADOW_EVIDENCE_NOT_READY"),
        "versions": rs.versions(),
    }


def scenario_matrix(evidence: Mapping | None = None) -> list:
    """The P3-11-19 matrix: one row per scenario, with nothing summarized away."""
    data = evidence if evidence is not None else gi_evidence()
    rows = []
    for case in data["cases"]:
        for scenario in case["scenarios"]:
            rows.append({
                "scenario": scenario["scenario"],
                "case": scenario["case"],
                "actions": sorted(scenario["coverage"]),
                "snapshots": [(scenario["snapshot"] or {}).get("id")],
                "live_equals_replay": scenario["live_equals_replay"],
                "authority_unchanged": not scenario["safety"]["authoritative_record_differs"],
                "comparable_domains": sorted(name for name, item in scenario["domains"].items()
                                             if item["comparability"] == COMPARABLE),
                "partially_comparable": sorted(name for name, item in scenario["domains"].items()
                                               if item["comparability"] == PARTIALLY_COMPARABLE),
                "divergence_classes": scenario["divergence_classes"],
                "boundaries": len(scenario["boundaries"]),
                "shadow_failures": [item["classification"] for item in scenario["failures"]],
                "gaps": sorted({str(gap.get("kind")) for gap in scenario["gaps"]}),
                "unexpected": len(scenario["unexpected"]),
                "replay_artifact_valid": bool(scenario["replay_digest"]) and scenario["live_equals_replay"],
            })
    return rows


def replay_from_json(scenario: Mapping) -> dict:
    """Rebuild a scenario's shadow trajectory from its serialized artifact alone (P3-11-12).

    The artifact goes through ``json.dumps``/``json.loads`` first, so nothing in memory can help it.
    """
    payload = json.loads(json.dumps(scenario["replay_input"], default=str)) \
        if "replay_input" in scenario else None
    if payload is None:
        return {"ok": False, "why": "the scenario carries no replay artifact"}
    replayed = fam.replay_shadow_encounter(payload)
    digests = [item["state_digest"] for item in replayed["results"]][1:]
    return {"ok": digests == list(scenario["live_digests"]), "digests": digests,
            "final_digest": replayed["final_digest"], "minutes": replayed["minutes"]}


def artifact_totals(evidence: Mapping | None = None) -> dict:
    """What a full battery of shadow evidence costs to keep (P3-11-18). Faculty and research only."""
    data = evidence if evidence is not None else gi_evidence()
    minimal = verbose = replay = 0
    scenarios = 0
    for case in data["cases"]:
        for scenario in case["scenarios"]:
            scenarios += 1
            sizes = scenario.get("artifact_sizes") or {}
            replay += int(sizes.get("replay_input_bytes") or 0)
            minimal += int(sizes.get("minimal_trace_bytes") or 0)
            verbose += int(sizes.get("verbose_trace_bytes") or 0)
    return {"scenarios": scenarios, "replay_input_bytes": replay,
            "minimal_trace_bytes": minimal, "verbose_trace_bytes": verbose,
            "retention_default": "minimal trace plus the replay input: the verbose trace is reproducible "
                                 "from the input, so keeping it is a convenience, not a record"}
